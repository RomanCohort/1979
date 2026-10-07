# -*- coding: utf-8 -*-
"""DialogueBridge - character_chat 对话桥接层

封装 character_chat 的调用，为 1979 游戏提供简洁的对话生成接口。
"""

import os
import sys
from pathlib import Path
from typing import Optional

# character_chat 的 src/ 路径（从 D:/1979 运行时需要）
CHARACTER_CHAT_SRC = "D:/character_chat/src"
CHARACTER_CHAT_CONFIG = "D:/character_chat/config/config.yaml"
CHARACTER_CHAT_CHAR_DIR = "D:/character_chat/config/characters"
CHARACTER_CHAT_DATA = "D:/character_chat/src/character_chat/data"


class DialogueBridge:
    """对话桥接层：封装 character_chat 调用。

    将 character_chat 的 Cli 类包装成 1979 游戏可用的简洁接口。
    提供 talk() 生成动态对话，recall/store_memory 操作记忆库。
    当 character_chat 不可用时自动降级到硬编码文本。
    """

    # 关键剧情硬编码台词（不可替换）
    KEY_PLOT_LINES = {
        "别对着我": "……枪，你拿着。\n……别对着我。",
        "快跑山洞": "快跑！去山洞！我爸说过的那个山洞！",
        "枪先放我这": "（沉默）……先放我这。",
        "我们走吧": "……我们走吧。",
    }

    # 降级台词池（按场景分类）
    FALLBACK_LINES = {
        "greeting": [
            "……嗯。",
            "她没立刻接话。",
            "……你想说什么？",
        ],
        "affection": [
            "……你别突然说这个。",
            "……你认真的？",
            "她没接话，但也没移开视线。",
        ],
        "mechanical": [
            "……发动机是冻着了，不是坏。等我敲两下。",
            "活塞销磨损得厉害，先凑合开，到了再换。",
            "……曲轴间隙大了一点，我听着声音就知道。",
        ],
        "cold": [
            "……靠过来一点。",
            "……手有点冷。",
            "她把外套裹紧了些。",
        ],
        "hungry": [
            "……我那半块饼，你吃。我不饿。",
            "……你吃吧，我不饿。",
        ],
        "harbin": [
            "……先到哈尔滨再说。后面的事，到了再说。",
            "……到了哈尔滨，就好了。",
        ],
        "default": [
            "……嗯。",
            "她盯着窗外的白桦林，没回头。",
            "驾驶室里只有发动机的声音。",
            "……车还要开多久？",
            "她转头看你一眼，又看回前路。",
        ],
    }

    def __init__(self, character_name: str = "凌暮雪") -> None:
        """初始化 DialogueBridge。

        Args:
            character_name: 角色名，默认"凌暮雪"。
        """
        self.character_name = character_name
        self._cli = None  # character_chat.Cli 实例（懒加载）
        self._init_error: Optional[str] = None
        self._dialogue_count = 0

    def _ensure_cli(self) -> bool:
        """懒加载 character_chat.Cli 实例。

        Returns:
            True if successfully initialized, False otherwise.
        """
        if self._cli is not None:
            return True

        try:
            # 将 character_chat 加入 sys.path
            if CHARACTER_CHAT_SRC not in sys.path:
                sys.path.insert(0, CHARACTER_CHAT_SRC)

            from character_chat.cli import Cli
            from character_chat.config import load_config

            # 加载配置
            config = load_config(CHARACTER_CHAT_CONFIG)
            self._cli = Cli(
                character_name=self.character_name,
                config_path=CHARACTER_CHAT_CONFIG,
                neural_enabled=False,
            )
            return True

        except Exception as e:
            self._init_error = str(e)
            return False

    def talk(self, player_input: str, context: Optional[dict] = None) -> str:
        """生成凌暮雪的回应。

        Args:
            player_input: 玩家说的话。
            context: 上下文字典，可包含：
                - day: 当前天数
                - trust: 信任度
                - location: 当前位置
                - weather: 天气
                - recent_event: 最近事件
                - player_has_gun: 玩家是否有枪
                - phase: 剧情阶段 (day1/exploration/day6_give_gun/day7_depart)

        Returns:
            凌暮雪的回应文本。
        """
        self._dialogue_count += 1
        text = (player_input or "").strip()

        # 1. 检查是否是关键剧情台词（必须精确匹配）
        plot_response = self._check_key_plot(text, context)
        if plot_response:
            return plot_response

        # 2. 尝试调用 character_chat 动态生成
        try:
            if self._ensure_cli():
                # 构建带上下文的用户输入
                enriched_input = self._build_enriched_input(text, context)
                reply = self._cli.send(enriched_input)
                return reply
        except Exception:
            # 降级到硬编码
            pass

        # 3. 降级到硬编码文本
        return self._fallback_response(text, context)

    def _check_key_plot(self, player_input: str, context: Optional[dict]) -> Optional[str]:
        """检查是否触发关键剧情硬编码台词。

        Returns:
            硬编码台词，如果不触发则返回 None。
        """
        text = (player_input or "").strip()

        # 剧情阶段触发
        if context:
            phase = context.get("phase", "")
            if phase == "day1_give_gun" and "枪" in text:
                return self.KEY_PLOT_LINES.get("枪先放我这")
            if phase == "day6_give_gun" and any(k in text for k in ("枪", "给你", "拿着")):
                return self.KEY_PLOT_LINES.get("别对着我")
            if phase == "day7_depart" and any(k in text for k in ("走", "出发", "离开")):
                return self.KEY_PLOT_LINES.get("我们走吧")

        # 关键词精确触发
        if "别对着我" in text:
            return self.KEY_PLOT_LINES.get("别对着我")
        if "山洞" in text and "跑" in text:
            return self.KEY_PLOT_LINES.get("快跑山洞")

        return None

    def _build_enriched_input(self, player_input: str, context: Optional[dict]) -> str:
        """将游戏上下文注入到用户输入中，让 LLM 知道当前状态。

        Args:
            player_input: 原始玩家输入。
            context: 上下文字典。

        Returns:
            带上下文前缀的增强输入。
        """
        if not context:
            return player_input

        parts = []
        day = context.get("day")
        if day is not None:
            parts.append(f"第{day}天")

        location = context.get("location")
        if location:
            parts.append(f"地点：{location}")

        trust = context.get("trust")
        if trust is not None:
            parts.append(f"信任度：{trust:.0f}/100")

        weather = context.get("weather")
        if weather:
            parts.append(f"天气：{weather}")

        recent = context.get("recent_event")
        if recent:
            parts.append(f"最近事件：{recent}")

        if not parts:
            return player_input

        context_str = " | ".join(parts)
        return f"[{context_str}] {player_input}"

    def _fallback_response(self, player_input: str, context: Optional[dict]) -> str:
        """降级到硬编码文本。

        根据玩家输入和上下文选择最相关的降级台词。
        """
        import random

        text = (player_input or "").strip().lower()

        # 情感关键词匹配
        if any(k in text for k in ("想你", "喜欢你", "爱你")):
            return random.choice(self.FALLBACK_LINES["affection"])
        if any(k in text for k in ("车", "修", "发动机", "零件")):
            return random.choice(self.FALLBACK_LINES["mechanical"])
        if "冷" in text:
            return random.choice(self.FALLBACK_LINES["cold"])
        if "饿" in text:
            return random.choice(self.FALLBACK_LINES["hungry"])
        if any(k in text for k in ("哈尔滨", "去哪", "走哪")):
            return random.choice(self.FALLBACK_LINES["harbin"])

        # 默认兜底
        return random.choice(self.FALLBACK_LINES["default"])

    def recall_memory(self, query: str, top_k: int = 3) -> list:
        """回忆相关记忆。

        Args:
            query: 搜索关键词。
            top_k: 返回记忆数量。

        Returns:
            记忆字符串列表。
        """
        try:
            if self._ensure_cli() and hasattr(self._cli, "memory"):
                return self._cli.memory.recall(query, top_k=top_k)
        except Exception:
            pass
        return []

    def store_memory(self, content: str, importance: str = "normal") -> bool:
        """存入记忆。

        Args:
            content: 要存入的内容。
            importance: 重要程度 (low/normal/high)。

        Returns:
            是否成功存入。
        """
        try:
            if self._ensure_cli() and hasattr(self._cli, "memory"):
                from character_chat.memory.schema import MemoryImportance
                imp = MemoryImportance(importance) if importance in ("low", "normal", "high") else MemoryImportance.NORMAL
                self._cli.memory.short_term.add(
                    content=content,
                    importance=imp,
                )
                return True
        except Exception:
            pass
        return False

    def get_init_status(self) -> dict:
        """获取初始化状态信息（调试用）。"""
        return {
            "initialized": self._cli is not None,
            "error": self._init_error,
            "character": self.character_name,
            "dialogue_count": self._dialogue_count,
        }
