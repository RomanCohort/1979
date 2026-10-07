# -*- coding: utf-8 -*-
"""HarbinState - 哈尔滨围城战略状态

哈尔滨被苏军包围，城内四方混战：
- 解放军（与父亲民兵联合）
- 父亲的小股民兵自卫部队
- 苏军（围城主力）
- 造反派（围困父亲，可能策动叛乱）

玩家不通过战斗，而通过情报（KGB/CIA/总参二局/造反派）影响战局。

三个硬约束（任一失败 → 坏结局）：
1. PLA 战力 < 20  → 解放军被苏军击溃
2. 造反派地盘 > 75 → 造反派失控
3. 任一特工关系 < 5 → 特工敌对，封锁密道/追杀

每日 tick 自动推演战局变化。
"""
import random


# 六国特工及其密道难度（关系达标阈值）
# 阈值越高 = 越难达成
AGENT_TUNNEL_THRESHOLD = {
    'china':  60,   # 总参二局（自家，相对友好）
    'soviet': 80,   # KGB（敌对阵营，最难，但能拿到苏军特种部队情报）
    'usa':    70,   # CIA
    'taiwan': 70,   # 军统残部
    'japan':  65,   # 日特
    'korea':  65,   # 朝特
}

AGENT_NAMES = {
    'china':  '总参二局',
    'soviet': '克格勃 KGB',
    'usa':    'CIA',
    'taiwan': '军统残部',
    'japan':  '日本特务',
    'korea':  '朝鲜特工',
}


class HarbinState:
    """哈尔滨围城战略状态"""

    def __init__(self):
        # 战略态势 0-100
        self.pla_strength = 55       # 解放军战力（<20 失败）
        self.rebel_territory = 35    # 造反派地盘（>75 失败）
        self.soviet_pressure = 50    # 苏军压力（影响 PLA 消耗）

        # 父亲状态
        self.father_location_known = False   # 是否已定位父亲
        self.father_rescued = False          # 是否已营救
        self.father_alive = True             # 父亲是否还活着
        self.father_clues = 0                # 已收集的父亲线索碎片数
        self.father_clues_needed = 3         # 定位所需线索数

        # 六国特工关系
        self.agent_relations = {
            'china':  45,
            'soviet': 15,   # 敌对起步
            'usa':    30,
            'taiwan': 25,
            'japan':  20,
            'korea':  30,
        }

        # 密道（撤离路径）
        self.secret_tunnel = None    # 国家 key 或 None
        self.tunnel_unlocked = set() # 已解锁的国家

        # 时间
        self.day_in_harbin = 0
        self.max_days = 15           # 最多在哈尔滨待 15 天

        # 营救路径进度（潜行/谈判/强攻/苏军协助）
        self.rescue_path = None      # 'stealth'/'negotiate'/'assault'/'soviet_assist'

    # ---------- 每日战略 tick ----------
    def daily_tick(self) -> list:
        """每日推演战局。返回当日战报事件列表。"""
        self.day_in_harbin += 1
        events = []

        # 1. PLA 与苏军消耗
        # PLA 每日根据苏军压力损耗
        pla_loss = random.uniform(2, 5) * (self.soviet_pressure / 50.0)
        self.pla_strength = max(0, self.pla_strength - pla_loss)

        # 2. 造反派扩张（除非被压制）
        # rebel_territory 越高，扩张越快（正反馈）
        rebel_growth = random.uniform(1, 4) * (self.rebel_territory / 40.0 + 0.5)
        self.rebel_territory = min(100, self.rebel_territory + rebel_growth)

        # 3. 苏军压力波动
        self.soviet_pressure = max(20, min(90,
            self.soviet_pressure + random.uniform(-3, 3)))

        # 4. 特工关系自然衰减（缓慢）
        for k in self.agent_relations:
            if self.agent_relations[k] > 50:
                self.agent_relations[k] -= random.uniform(0, 1.5)

        # 5. 父亲存活检查（若造反派地盘过高，父亲有死亡风险）
        if not self.father_rescued and self.rebel_territory > 60:
            if random.random() < 0.08 * (self.rebel_territory - 60) / 15:
                self.father_alive = False
                events.append("【噩耗】造反派扩大攻势，父亲据点失守……")

        # 6. 战报
        events.append(f"战报 Day {self.day_in_harbin}："
                      f"解放军战力 {self.pla_strength:.0f}，"
                      f"造反派地盘 {self.rebel_territory:.0f}，"
                      f"苏军压力 {self.soviet_pressure:.0f}")
        return events

    # ---------- 玩家通过情报影响战局 ----------
    def apply_intel(self, intel_type: str, magnitude: float = 10.0):
        """应用情报影响战局。

        Args:
            intel_type: 情报来源类型
                - 'pla_reinforce'   提升解放军战力（来自总参二局/解放军情报）
                - 'rebel_suppress'  压制造反派（来自造反派内部情报/反间）
                - 'soviet_weakness' 苏军弱点（来自KGB/CIA，降低苏军压力）
                - 'soviet_strengthen' 苏军增援情报（误报会加强苏军压力）
            magnitude: 影响幅度
        Returns:
            描述文本
        """
        if intel_type == 'pla_reinforce':
            self.pla_strength = min(100, self.pla_strength + magnitude)
            return f"情报显示解放军获得增援机会，战力 +{magnitude:.0f}"
        elif intel_type == 'rebel_suppress':
            self.rebel_territory = max(0, self.rebel_territory - magnitude)
            return f"造反派据点被瓦解，地盘 -{magnitude:.0f}"
        elif intel_type == 'soviet_weakness':
            self.soviet_pressure = max(20, self.soviet_pressure - magnitude)
            return f"苏军补给线被破坏，压力 -{magnitude:.0f}"
        elif intel_type == 'soviet_strengthen':
            self.soviet_pressure = min(90, self.soviet_pressure + magnitude)
            return f"（误报）苏军增援抵达，压力 +{magnitude:.0f}"
        return "无效情报"

    def add_father_clue(self, source: str = '') -> str:
        """收集父亲线索碎片"""
        if self.father_location_known:
            return "已定位父亲，无需更多线索。"
        self.father_clues += 1
        if self.father_clues >= self.father_clues_needed:
            self.father_location_known = True
            return f"线索拼合完成！父亲位置已锁定——被造反派围困在动力区老厂区。"
        return f"获得父亲线索（{source}）。已有 {self.father_clues}/{self.father_clues_needed}。"

    # ---------- 特工关系 ----------
    def adjust_agent_relation(self, agent_key: str, delta: float) -> str:
        """调整特工关系"""
        if agent_key not in self.agent_relations:
            return "未知特工"
        old = self.agent_relations[agent_key]
        self.agent_relations[agent_key] = max(0, min(100, old + delta))
        new = self.agent_relations[agent_key]

        # 检查是否解锁密道
        threshold = AGENT_TUNNEL_THRESHOLD.get(agent_key, 70)
        if new >= threshold and agent_key not in self.tunnel_unlocked:
            self.tunnel_unlocked.add(agent_key)
            self.secret_tunnel = agent_key
            return (f"{AGENT_NAMES[agent_key]} 关系 {old:.0f}→{new:.0f}。"
                    f"密道已解锁！可通过 {AGENT_NAMES[agent_key]} 的密道撤离哈尔滨。")
        return f"{AGENT_NAMES[agent_key]} 关系 {old:.0f}→{new:.0f}。"

    def get_agent_relation(self, agent_key: str) -> float:
        return self.agent_relations.get(agent_key, 0)

    # ---------- 硬约束检查 ----------
    def check_failure(self) -> tuple:
        """检查失败条件。返回 (是否失败, 原因)"""
        if self.pla_strength < 20:
            return True, "解放军战力崩溃，苏军占领哈尔滨。"
        if self.rebel_territory > 75:
            return True, "造反派失控，城市陷入无政府混乱。"
        # 特工关系过差（<5 视为敌对）
        for k, v in self.agent_relations.items():
            if v < 5:
                return True, f"{AGENT_NAMES[k]} 视你为敌人，全城追杀。"
        if self.day_in_harbin > self.max_days:
            return True, "在哈尔滨滞留过久，苏军完成合围，无路可退。"
        return False, ""

    # ---------- 营救条件检查 ----------
    def can_stealth_rescue(self, player) -> tuple:
        """潜行营救：要求顶级无线电+军事技能"""
        radio_skill = getattr(player, 'radio_skill', 0)      # 0-100
        military_skill = getattr(player, 'military_skill', 0)
        if radio_skill >= 80 and military_skill >= 80:
            return True, "无线电与军事技能达标，可执行潜行营救。"
        return False, (f"潜行营救需要顶级无线电({radio_skill})与军事技能({military_skill})，"
                       f"均需 ≥80。")

    def can_negotiate_rescue(self, player) -> tuple:
        """谈判营救：要求多技能 + 造反派被压制"""
        # 造反派必须被有效压制
        if self.rebel_territory > 40:
            return False, f"造反派地盘 {self.rebel_territory:.0f} 过大，谈判无意义（需≤40）。"
        # 多技能检定
        speech = getattr(player, 'speech_skill', 0)
        russian = getattr(player, 'russian_skill', 0)
        politics = getattr(player, 'politics_skill', 0)
        required = ['speech_skill', 'russian_skill', 'politics_skill']
        missing = []
        scores = {'speech_skill': speech, 'russian_skill': russian, 'politics_skill': politics}
        for sk in required:
            if scores[sk] < 60:
                missing.append(f"{sk}({scores[sk]})")
        if missing:
            return False, "谈判营救需要多技能达标(≥60)：" + "、".join(missing)
        return True, "技能达标且造反派被压制，可执行谈判营救。"

    def can_soviet_assist_rescue(self) -> tuple:
        """苏军协助营救：要求 KGB 关系极高"""
        kgb = self.agent_relations.get('soviet', 0)
        if kgb >= 70:
            return True, "KGB 关系足够，苏军特种部队可协助营救父亲。"
        return False, f"需要 KGB 关系 ≥70（当前 {kgb:.0f}）。"

    def can_assault_rescue(self, player) -> tuple:
        """强攻营救：纯战斗，代价大"""
        military_skill = getattr(player, 'military_skill', 0)
        if self.pla_strength < 40:
            return False, "解放军战力不足以支撑强攻（需≥40）。"
        if military_skill < 50:
            return False, f"军事技能不足（{military_skill}，需≥50）。"
        return True, "可执行强攻营救，但代价惨重。"

    # ---------- 状态显示 ----------
    def status_line(self) -> str:
        lines = ["=" * 56, "【哈尔滨战局】", "=" * 56]
        lines.append(f"Day {self.day_in_harbin}/{self.max_days}")
        lines.append(f"解放军战力: {self._bar(self.pla_strength)} {self.pla_strength:.0f}/100")
        lines.append(f"造反派地盘: {self._bar(self.rebel_territory)} {self.rebel_territory:.0f}/100")
        lines.append(f"苏军压力:   {self._bar(self.soviet_pressure)} {self.soviet_pressure:.0f}/100")
        lines.append("")
        lines.append("【特工关系】")
        for k, name in AGENT_NAMES.items():
            v = self.agent_relations[k]
            thresh = AGENT_TUNNEL_THRESHOLD[k]
            unlocked = "✓密道" if k in self.tunnel_unlocked else f"(需{thresh})"
            lines.append(f"  {name}: {v:.0f}/100 {unlocked}")
        lines.append("")
        if self.father_location_known:
            lines.append("父亲位置: 已锁定（动力区老厂区）")
        else:
            lines.append(f"父亲线索: {self.father_clues}/{self.father_clues_needed}（未定位）")
        if self.father_rescued:
            lines.append("父亲状态: 已营救")
        elif self.father_alive:
            lines.append("父亲状态: 困守中（存活）")
        else:
            lines.append("父亲状态: 已牺牲")
        if self.secret_tunnel:
            lines.append(f"撤离密道: {AGENT_NAMES[self.secret_tunnel]}")
        else:
            lines.append("撤离密道: 未解锁")
        lines.append("=" * 56)
        return "\n".join(lines)

    def _bar(self, value: float, width: int = 10) -> str:
        filled = int(value / 100 * width)
        return "█" * filled + "░" * (width - filled)
