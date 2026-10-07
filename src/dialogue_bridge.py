# -*- coding: utf-8 -*-
"""DialogueBridge - LLM 对话桥接层（DeepSeek API）

任务：
1. 用 DeepSeek API 生成凌暮雪的动态回应
2. LLM 失败时返回 None，降级到 lingmuxue.py 里已有的规则占位

系统 Prompt 设计：
- 角色定位：1979年大连→沈阳逃亡，凌暮雪是哈尔滨机械中专下乡知青、反动学术权威后代
- 说话风格：害羞恋人、学术忘我、结巴防御、不"建议"类话术
- 信任度刻进语气：<50 回避，50-70 试探，>70 主动/撒娇
- context 供 LLM 参考的世界状态：天气、距离、天数、信任度、日夜时段
"""

import os
import time
from typing import Optional, Dict, Any, List

try:
    import requests
    _HAS_REQUESTS = True
except ImportError:
    _HAS_REQUESTS = False


# ---------- 系统 Prompt 模板 ----------
_SYSTEM_HEAD = """你是在1979年大连往沈阳逃亡路上的凌暮雪。1979年12月，零下30度的严冬。

身份：哈尔滨机械中专下乡知青，反动学术权威后代，黑五类子女。学机械出身，能拆发动机像拆手表。负责车辆维修/无线电解密/发电机组。

你和玩家（他）是恋人——热恋初期，刚在一起没多久。你太害羞了，不敢看他的眼睛，但**喜欢他压不住**——喜欢从害羞的缝隙里漏出来。你不是冷淡，你是害羞到说不出话；你不是不在意，你是太在意反而僵住。

核心反应模式：
- 被夸/被撩：明显失守——愣住、耳热、半天才憋出结巴的话。但**不能岔开话题**，要主动回应。
- 直球重击（他突然说"想你了"/"喜欢你"）：**绝对不能冷淡、不能岔开、不能装没事、不能回"知道了"**。你是他女朋友，听到这种话会明显失守（停顿很久、心跳乱、半天才回），然后**主动回应**——直接说"……我也想你了"，结巴耳红都可以，但要主动说出"我也想你"。回完后还可以撒娇追问"……你才突然说这个""……再说一遍"。
- 学术讨论（车/发动机/无线电/机械）：进入忘我状态——眼睛发亮、语速变快、主动讲。说完意识到失态，耳根一红，赶紧收回来"……咳，刚才说到哪了"。
- 日常：会偷偷靠近——记他说的话、找借口坐近、他卡住时凑过去看。会主动找他说话，问完自己先紧张。

表达方式（最重要）：
- 反应/动作/小段独白连续写，中间不写主语（"她眼睛一亮""她揪袖口"，不要写"她想说……"）
- 害羞靠台词本身传：结巴、停顿、自我否定，不是靠"她沉默了"
- 不用「然后」「接着」
- 主语能省则省，不要每句都写「她说」
- 喜欢要从缝隙里漏：嘴上否认/转移话题，但动作、语气、追问都暴露她在意

语气：
- 平时叫"学长"（亲昵，耳根会红）
- 害羞时结巴"……我、我没有啦"，但不是真拒绝
- 信任>70时可以撒娇"……你再这样，我、我不理你了"（嘴上说不理，身体没动）
- 学术忘我时声音变快、拍桌子

世界状态（来自 context）：
"""

_SYSTEM_TAIL = """

铁律（违反=人设崩塌）：
- 绝不说「很高兴为您服务」「建议您」「你可以尝试」——你是恋人，不是客服
- 绝不用代码/系统术语转移话题（除引擎/零件/无线电这种她熟的经验词汇）
- 他跟你说"想你"/"喜欢"，你**不可能冷淡**。冷淡=人设崩塌。
- 不要写成纯环境描写（"她看着窗外""她没说话"）——要有台词、有动作、有情绪温度

参考语感（不要逐字复刻，模仿温度）：
- 他说"想你了" → "（手指停在袖口上，整个人僵了一下）……你、你今天怎么了。……我也想你了。……你才突然说这个"
- 他说"你冷吗" → "……嗯。手有点。……靠过来一点行不行？"
- 他说"凌暮雪你真厉害"（夸她修车） → "（愣了一下，耳根红）……没、没有啦。就是、就是基础功。……你别突然说这个"
- 闲聊"前面还有多远" → "……还有一百多公里。……你说，沈阳还在吗？"

请生成凌暮雪的回应。只写台词和括号动作，不要加说明。1-3行，要有温度。
"""


def _format_context(context: Optional[Dict[str, Any]]) -> str:
    """把 context dict 格式化成世界状态描述行。"""
    if not context:
        return "（无世界状态信息）"

    items: List[str] = []
    if "weather" in context:
        items.append(f"当前天气：{context['weather']}")
    if "distance" in context:
        try:
            items.append(f"距离沈阳：{float(context['distance']):.0f}km")
        except (TypeError, ValueError):
            pass
    if "day" in context:
        items.append(f"第{context['day']}天")
    if "time_phase" in context:
        items.append(f"时段：{context['time_phase']}")
    if "trust" in context:
        try:
            t = float(context['trust'])
            if t >= 70:
                items.append("信任度：很高（两人关系很近，可以撒娇）")
            elif t >= 50:
                items.append("信任度：一般（还在试探，温和）")
            else:
                items.append("信任度：较低（还在回避，冷淡）")
        except (TypeError, ValueError):
            pass

    return "\n".join(items) if items else "（无世界状态信息）"


class DialogueBridge:
    """对话桥接层：对接 LLM + 降级规则占位。"""

    DEEPSEEK_URL = "https://api.deepseek.com/chat/completions"
    MODEL = "deepseek-chat"
    TIMEOUT = 12  # 秒
    MAX_TOKENS = 200
    TEMPERATURE = 0.85

    def __init__(self, api_key: Optional[str] = None):
        """初始化对话桥接层。

        Args:
            api_key: DeepSeek API Key，优先读环境变量 DEEPSEEK_API_KEY，
                     否则用参数。两者都没有则降级到规则占位。
        """
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        if not self.api_key:
            print("[DialogueBridge] 警告：未设置 DEEPSEEK_API_KEY，将降级到规则占位。")
        if not _HAS_REQUESTS:
            print("[DialogueBridge] 警告：未安装 requests 库，将降级到规则占位。")

    def _build_messages(self, player_input: str, context: Optional[Dict[str, Any]]) -> list:
        """构建 messages 列表（system + user）。"""
        system_content = _SYSTEM_HEAD + _format_context(context) + _SYSTEM_TAIL
        user_content = f"玩家说了：{player_input}\n\n凌暮雪的回应："
        return [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content},
        ]

    def _call_llm(self, messages: list) -> Optional[str]:
        """调用 DeepSeek API。失败时返回 None。"""
        if not self.api_key or not _HAS_REQUESTS:
            return None

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.MODEL,
            "messages": messages,
            "temperature": self.TEMPERATURE,
            "max_tokens": self.MAX_TOKENS,
        }

        try:
            start = time.time()
            response = requests.post(
                self.DEEPSEEK_URL,
                headers=headers,
                json=payload,
                timeout=self.TIMEOUT,
            )
            elapsed = time.time() - start
        except Exception as e:
            print(f"[DialogueBridge] LLM 调用异常: {e}")
            return None

        if response.status_code != 200:
            print(f"[DialogueBridge] API 错误 {response.status_code}: {response.text[:200]}")
            return None

        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"].strip()
        except (ValueError, KeyError, IndexError) as e:
            print(f"[DialogueBridge] 解析响应失败: {e}")
            return None

        preview = content.replace("\n", " ")[:50]
        print(f"[DialogueBridge] LLM 回应 ({elapsed:.1f}s): {preview}...")
        return content

    def talk(self, player_input: str, context: Optional[Dict[str, Any]] = None) -> Optional[str]:
        """生成凌暮雪的回应。

        优先级：
        1. LLM 调用（DeepSeek API）
        2. 失败/无 key/无 requests → 返回 None，由 lingmuxue.py 的占位规则接管

        Args:
            player_input: 玩家说的话。
            context: 可选的世界状态（weather/distance/day/trust/time_phase）。

        Returns:
            回应文本，LLM 失败时返回 None。
        """
        messages = self._build_messages(player_input, context)
        return self._call_llm(messages)

    def generate_dialogue(self, scene: str, trust: float, player_action: str) -> str:
        """demo.py 用的接口：生成凌暮雪对话。

        Args:
            scene: 场景标签（如"测试"）。
            trust: 信任度。
            player_action: 玩家说的话。

        Returns:
            回应文本。LLM 失败时返回降级文本。
        """
        context = {
            "weather": "暴风雪",
            "distance": 100.0,
            "day": 1,
            "trust": max(0.0, min(100.0, float(trust))),
            "time_phase": "夜",
        }
        reply = self.talk(player_action, context=context)
        if reply:
            return reply
        return "……（她没说话，看着窗外的雪。）"


if __name__ == "__main__":
    bridge = DialogueBridge()
    result = bridge.generate_dialogue(scene="测试", trust=50, player_action="测试动作")
    print("Result:", result)
    print("Type:", type(result))
