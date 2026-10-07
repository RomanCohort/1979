# -*- coding: utf-8 -*-
"""Vehicle - 载具（解放牌卡车 + 后续可能抢的 BTR 等）

当前只实现解放牌卡车，后续扩展多车型时继承或策略切换。
"""


class Vehicle:
    """载具状态封装。

    属性：
        fuel: 燃料（升）。初始 200L 左右。
        hull: 车身耐久 0.0~1.0。1.0 是完好，0.0 是报废。
        max_fuel: 油箱容量。
        max_hull: 车身最大耐久。
        name: 载具名称（默认 "解放牌卡车 A-01"）。
    """

    # 每前进 10km 油耗（升），探索不耗
    FUEL_PER_10KM = 6.0
    # 每前进 10km 车身损耗（系数）
    HULL_DECAY_PER_10KM = 0.005
    # 油耗随机波动幅度（±）
    FUEL_RNG = 0.8

    def __init__(
        self,
        name: str = "解放牌卡车 A-01",
        fuel: float = 200.0,
        hull: float = 0.92,
        max_fuel: float = 240.0,
        max_hull: float = 1.0,
    ) -> None:
        self.name = name
        self.fuel = fuel
        self.hull = hull
        self.max_fuel = max_fuel
        self.max_hull = max_hull

    # ---------- 状态查询 ----------
    @property
    def alive(self) -> bool:
        """车还能开吗？燃料 > 0 且 车身 > 0。"""
        return self.fuel > 0.05 and self.hull > 0.05

    @property
    def fuel_ratio(self) -> float:
        return max(0.0, min(1.0, self.fuel / self.max_fuel))

    @property
    def hull_ratio(self) -> float:
        return max(0.0, min(1.0, self.hull / self.max_hull))

    # ---------- 行为 ----------
    def advance(self, km: float) -> dict:
        """前进 km 公里。

        返回事件 dict，键：
            fuel_used: 本次油耗
            hull_lost: 本次车损
            events: list[str]，异常事件描述（发动机冒烟、轮胎爆了 等）
        """
        import random

        if not self.alive:
            return {"fuel_used": 0.0, "hull_lost": 0.0, "events": ["车已报废，无法前进。"]}

        # 油耗：基础 + 随机波动；车身越差油耗越高
        base_fuel = self.FUEL_PER_10KM * (km / 10.0)
        rand_factor = 1.0 + random.uniform(-self.FUEL_RNG, self.FUEL_RNG) / 10.0
        health_penalty = 1.0 + max(0.0, (0.5 - self.hull_ratio)) * 0.4  # 低于 50% 车开始费油
        fuel_used = base_fuel * rand_factor * health_penalty

        # 车身损耗：基础 + 随机（可能遇到颠簸）
        base_hull = self.HULL_DECAY_PER_10KM * (km / 10.0)
        hull_lost = base_hull * (1.0 + random.uniform(0.0, 0.5))

        events = []
        self.fuel = max(0.0, self.fuel - fuel_used)
        self.hull = max(0.0, self.hull - hull_lost)

        # 异常事件判定（概率）
        if self.fuel <= 0.05:
            events.append("油箱见底，发动机开始咳嗽。")
        if self.hull < 0.3 and random.random() < 0.2:
            events.append("前轮爆了，车身剧烈抖动。")
        if self.hull < 0.5 and random.random() < 0.15:
            events.append("发动机冒出一股青烟。")

        return {
            "fuel_used": fuel_used,
            "hull_lost": hull_lost,
            "events": events,
        }

    def explore_tick(self) -> dict:
        """探索一轮的车况变化（车停着，几乎不变，但严寒可能冻坏零件）。"""
        import random

        events = []
        if random.random() < 0.08:  # 8% 概率冻坏一个零件
            self.hull = max(0.0, self.hull - 0.01)
            events.append("严寒夜里，一个零件被冻裂了。")
        return {"events": events}

    def refuel(self, liters: float) -> float:
        added = min(liters, self.max_fuel - self.fuel)
        self.fuel += added
        return added

    def repair(self, amount: float) -> float:
        added = min(amount, self.max_hull - self.hull)
        self.hull += added
        return added

    # ---------- 显示 ----------
    def status_line(self) -> str:
        fuel_bar = "█" * int(self.fuel_ratio * 8) + "░" * (8 - int(self.fuel_ratio * 8))
        hull_bar = "█" * int(self.hull_ratio * 8) + "░" * (8 - int(self.hull_ratio * 8))
        return (
            f"{self.name}\n"
            f"  燃料 [{fuel_bar}] {self.fuel:5.1f}/{self.max_fuel:.0f}L\n"
            f"  车况 [{hull_bar}] {self.hull*100:5.1f}%"
        )

    def __repr__(self) -> str:
        return f"<Vehicle {self.name!r} fuel={self.fuel:.1f} hull={self.hull:.2f}>"
