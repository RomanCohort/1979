# -*- coding: utf-8 -*-
"""World - 世界状态：距离条/时间/季节/势力/天气

1979年12月，严冬，零下30度。从大连往哈尔滨方向迁徙。
七种东北冬天天气 + 马尔可夫转移矩阵 + 策略修正 + 事件钩子。
"""

import random


# ---------- 天气定义 ----------
# 七种东北冬天天气。每种携带：温度区间(昼/夜)、油耗倍率、威胁描述。
WEATHER_TABLE = {
    "晴": {
        "day_temp": -18, "night_temp": -35,
        "fuel_mult": 1.0,
        "threat": "视野清晰，可赶路",
    },
    "雪": {
        "day_temp": -22, "night_temp": -30,
        "fuel_mult": 1.15,
        "threat": "积雪压路/射击精度下降",
    },
    "暴风雪": {
        "day_temp": -28, "night_temp": -38,
        "fuel_mult": 1.4,
        "threat": "探索效率减半/可能被困",
    },
    "白毛风": {
        "day_temp": -35, "night_temp": -45,
        "fuel_mult": 1.4,
        "threat": "禁止前进/冻伤风险极高",
    },
    "冻雨": {
        "day_temp": -8, "night_temp": -15,
        "fuel_mult": 1.2,
        "threat": "车体结冰/车损概率上升",
    },
    "灰霾": {
        "day_temp": -15, "night_temp": -25,
        "fuel_mult": 1.0,
        "threat": "能见度低/精神持续磨损",
    },
    "尘暴": {
        "day_temp": -20, "night_temp": -30,
        "fuel_mult": 1.1,
        "threat": "辐射尘埃/咳嗽损耗",
    },
}

# 转移矩阵：行=当前天气，列=次日天气。每天第一次推进时按此抽样。
TRANSITIONS = {
    "晴":    {"雪": 0.50, "灰霾": 0.30, "晴": 0.20},
    "雪":    {"暴风雪": 0.40, "晴": 0.30, "雪": 0.20, "冻雨": 0.10},
    "暴风雪": {"白毛风": 0.25, "雪": 0.50, "暴风雪": 0.25},
    "白毛风": {"雪": 0.60, "晴": 0.40},
    "冻雨":   {"雪": 0.50, "晴": 0.30, "冻雨": 0.20},
    "灰霾":   {"晴": 0.25, "雪": 0.30, "尘暴": 0.15, "灰霾": 0.30},
    "尘暴":   {"灰霾": 0.45, "雪": 0.35, "尘暴": 0.20},
}

# 初始天气概率分布（序章设定：默认从雪开始，详见 INITIAL_WEATHER）。
INITIAL_DIST = {
    "晴": 0.15, "雪": 0.30, "暴风雪": 0.20, "白毛风": 0.08,
    "冻雨": 0.10, "灰霾": 0.12, "尘暴": 0.05,
}


def _sample_transition(current: str, rng: random.Random) -> str:
    """按转移矩阵抽样次日天气。"""
    dist = TRANSITIONS[current]
    r = rng.random()
    acc = 0.0
    for w, p in dist.items():
        acc += p
        if r <= acc:
            return w
    # 浮点兜底
    return next(reversed(list(dist)))


class World:
    """世界状态封装。

    属性：
        distance_to_harbin: 距哈尔滨剩余公里数。
        traveled: 已行驶公里。
        day: 第几天。
        time_phase: "晨/午/黄昏/夜/深夜"。
        season: "严冬"。
        temperature: 摄氏度。
        weather: 当前天气（七种之一）。
        fuel_on_route: 沿途已消耗燃料（统计用）。
    """

    # 大连到哈尔滨约 950km。游戏里用 1000 整数便于显示
    INITIAL_DISTANCE = 1000.0

    TIME_PHASES = ["晨", "午", "黄昏", "夜", "深夜"]

    # 序章设定：开局即大雪纷飞。
    INITIAL_WEATHER = "雪"

    def __init__(self) -> None:
        self.distance_to_harbin = self.INITIAL_DISTANCE
        self.traveled = 0.0
        self.day = 1
        self._phase_idx = 0  # 晨
        self.season = "严冬"
        self.weather = self.INITIAL_WEATHER
        self.temperature = self._temp_for_phase()
        self.fuel_on_route = 0.0
        # 一天内是否已抽过新天气（每天第一次推进时抽，避免重复）
        self._weather_rolled_today = True  # 初始天气视作已抽
        self._rng = random.Random()
        # 沈阳→长春段新增状态
        self.air_superiority_lost = False  # 制空权丢失（Day 16 后激活）
        self.father_clue_found = False     # 公主岭发现父亲线索

    # ---------- 内部工具 ----------
    def _temp_for_phase(self) -> float:
        """根据当前天气与时段计算温度。"""
        entry = WEATHER_TABLE[self.weather]
        if self.time_phase in ("夜", "深夜"):
            return float(entry["night_temp"])
        return float(entry["day_temp"])

    def _is_night(self) -> bool:
        return self.time_phase in ("夜", "深夜")

    # ---------- 时间 ----------
    @property
    def time_phase(self) -> str:
        return self.TIME_PHASES[self._phase_idx]

    def advance_time(self, steps: int = 1) -> None:
        """时间推进若干格。5 格 = 一天。每天首次推进时按转移矩阵抽新天气。"""
        for _ in range(steps):
            self._phase_idx += 1
            if self._phase_idx >= len(self.TIME_PHASES):
                self._phase_idx = 0
                self.day += 1
                self._weather_rolled_today = False
            # 当天第一次推进时抽新天气
            if not self._weather_rolled_today:
                self.weather = _sample_transition(self.weather, self._rng)
                self._weather_rolled_today = True
        self.temperature = self._temp_for_phase()

    # ---------- 移动 ----------
    def advance_km(self, km: float):
        """前进 km 公里。

        白毛风/白毛风条件下禁止前进，返回 {"ok": False, "reason": ...}；
        正常前进返回 {"ok": True, "km": km}。game.py 可据此提示玩家。
        """
        mods = self.advance_modifiers()
        if not mods["can_advance"]:
            return {"ok": False, "reason": f"{self.weather}禁行：{WEATHER_TABLE[self.weather]['threat']}"}
        self.distance_to_harbin = max(0.0, self.distance_to_harbin - km)
        self.traveled += km
        return {"ok": True, "km": km}

    @property
    def arrived(self) -> bool:
        return self.distance_to_harbin <= 0.5

    # ---------- 策略修正 ----------
    def advance_modifiers(self) -> dict:
        """返回当前天气对行动的策略修正。

        键：
            fuel_mult: 油耗倍率（含天气基础+白毛风取暖加成）
            hull_decay_mult: 车损倍率（冻雨×3）
            exploration_efficiency: 探索效率（暴风雪0.5/白毛风0）
            radio_quality: 无线电质量（晴1.0/灰霾0.4/尘暴0.2/其余0.7）
            can_advance: 是否允许前进（白毛风False）
        """
        entry = WEATHER_TABLE[self.weather]
        w = self.weather

        # 油耗：天气基础倍率；白毛风额外×3取暖保暖
        fuel_mult = entry["fuel_mult"]
        if w == "白毛风":
            fuel_mult *= 3.0

        # 车损：冻雨×3，其余×1
        if w == "冻雨":
            hull_decay_mult = 3.0
        else:
            hull_decay_mult = 1.0

        # 探索效率
        if w == "白毛风":
            exploration_efficiency = 0.0
        elif w == "暴风雪":
            exploration_efficiency = 0.5
        else:
            exploration_efficiency = 1.0

        # 无线电
        if w == "晴":
            radio_quality = 1.0
        elif w == "灰霾":
            radio_quality = 0.4
        elif w == "尘暴":
            radio_quality = 0.2
        else:
            radio_quality = 0.7

        can_advance = (w != "白毛风")

        return {
            "fuel_mult": fuel_mult,
            "hull_decay_mult": hull_decay_mult,
            "exploration_efficiency": exploration_efficiency,
            "radio_quality": radio_quality,
            "can_advance": can_advance,
        }

    # ---------- 事件钩子 ----------
    def tick_events(self, player, lingmuxue, vehicle) -> list:
        """按当前天气触发一轮（每小时量级）被动事件。

        player/lingmuxue/vehicle 均为可选对象；只要其上有对应属性即应用，
        缺失属性静默跳过，保证 game.py 在尚未实现全部字段时也能调用。
        返回本轮触发的事件描述列表（可能为空）。
        """
        events: list = []
        w = self.weather

        if w == "白毛风":
            # 燃料消耗×3（保暖），冻伤概率3%
            fuel_cost = getattr(vehicle, "fuel", None)
            if fuel_cost is not None:
                # 标准每小时0.5L，白毛风×3=1.5L
                burn = 1.5
                if hasattr(vehicle, "consume_fuel"):
                    try:
                        vehicle.consume_fuel(burn)
                    except TypeError:
                        vehicle.fuel = max(0.0, getattr(vehicle, "fuel", 0.0) - burn)
                else:
                    vehicle.fuel = max(0.0, fuel_cost - burn)
                self.fuel_on_route += burn
                events.append(f"白毛风取暖：燃料-{burn:.1f}L")
            # 冻伤
            if self._rng.random() < 0.03:
                hp = getattr(player, "hp", None)
                if hp is not None:
                    if hasattr(player, "damage"):
                        try:
                            player.damage(1)
                        except TypeError:
                            player.hp = max(0, hp - 1)
                    else:
                        player.hp = max(0, hp - 1)
                    events.append("冻伤：HP-1")
                else:
                    events.append("冻伤风险（无HP字段可扣）")

        elif w == "尘暴":
            # 辐射+5/小时，咳嗽HP-1/小时
            rad = getattr(player, "radiation", None)
            if rad is not None:
                player.radiation = rad + 5
                events.append("尘暴辐射：辐射+5")
            else:
                events.append("尘暴辐射（无radiation字段）")
            hp = getattr(player, "hp", None)
            if hp is not None:
                if hasattr(player, "damage"):
                    try:
                        player.damage(1)
                    except TypeError:
                        player.hp = max(0, hp - 1)
                else:
                    player.hp = max(0, hp - 1)
                events.append("尘暴咳嗽：HP-1")

        elif w == "灰霾":
            # 精神-5/天（按时间相位折算：一格≈1/5天，故每格-1）
            san = getattr(player, "sanity", None) or getattr(player, "spirit", None)
            if san is not None:
                # 推进一格即扣一格的份额
                delta = 1  # 5格×1=5/天
                if hasattr(player, "spirit"):
                    player.spirit = max(0, san - delta)
                else:
                    player.sanity = max(0, san - delta)
                events.append("灰霾压抑：精神-1")
            else:
                events.append("灰霾压抑（无精神字段）")

        elif w == "暴风雪":
            # 可能被困：原地耗燃料0.5L/小时取暖
            if self._rng.random() < 0.5:
                fuel_cost = getattr(vehicle, "fuel", None)
                if fuel_cost is not None:
                    burn = 0.5
                    if hasattr(vehicle, "consume_fuel"):
                        try:
                            vehicle.consume_fuel(burn)
                        except TypeError:
                            vehicle.fuel = max(0.0, getattr(vehicle, "fuel", 0.0) - burn)
                    else:
                        vehicle.fuel = max(0.0, fuel_cost - burn)
                    self.fuel_on_route += burn
                    events.append(f"暴风雪被困：取暖燃料-{burn:.1f}L")

        elif w == "冻雨":
            # 车损概率×3 由 advance_modifiers 体现，这里只播报描述
            if self._rng.random() < 0.15:  # 15% 实际触发一次车损事件
                hull = getattr(vehicle, "hull", None)
                if hull is not None:
                    if hasattr(vehicle, "damage_hull"):
                        try:
                            vehicle.damage_hull(1)
                        except TypeError:
                            vehicle.hull = max(0, hull - 1)
                    else:
                        vehicle.hull = max(0, hull - 1)
                    events.append("冻雨结冰：车体损耗HP-1")

        elif w == "雪":
            # 射击精度下降由战斗层处理，这里不扣血，仅在能见度极差时提示
            pass

        return events

    # ---------- 显示 ----------
    def status_line(self) -> str:
        threat = WEATHER_TABLE[self.weather]["threat"]
        return (
            f"第 {self.day} 天 · {self.time_phase} · {self.season} · "
            f"{self.weather}（{threat}）· {self.temperature:.0f}°C\n"
            f"距哈尔滨 {self.distance_to_harbin:5.1f}km · 已行驶 {self.traveled:.1f}km"
        )

    def __repr__(self) -> str:
        return (
            f"<World day={self.day} phase={self.time_phase} "
            f"to_harbin={self.distance_to_harbin:.1f} weather={self.weather} "
            f"temp={self.temperature:.0f}°C>"
        )
