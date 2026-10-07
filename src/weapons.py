"""武器系统 - 口径管理+枪支状态（东北苏联特化）"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Weapon:
    """武器定义"""
    id: str
    name: str
    caliber: str  # 口径
    magazine_size: int  # 弹匣容量
    magazine_type: str  # "internal"/"detachable"/"drum"/"reload"
    current_ammo: int  # 当前弹药
    weight: float  # kg
    accuracy: float  # 0-1
    damage: float
    state: str = "完好"  # "完好"/"磨损"/"冻卡"/"受潮"/"损坏"
    source: str = "player"  # "player"/"soviet"/"chinese"/"craft"
    shots_fired: int = 0  # 已射击次数（用于磨损计算）

    @property
    def misfire_chance(self) -> float:
        """哑火率计算"""
        base = 0.0
        if self.state == "磨损":
            base += 0.05
        elif self.state == "冻卡":
            base += 0.30  # 首发射击需拉栓解冻
        elif self.state == "受潮":
            base += 0.30
        elif self.state == "损坏":
            base = 1.0  # 完全不能用
        return min(base, 1.0)

    def can_fire(self) -> bool:
        """是否可以射击"""
        if self.state == "损坏":
            return False
        if self.current_ammo <= 0:
            return False
        return True

    def fire(self, rounds: int = 1) -> tuple[bool, str]:
        """
        射击
        Returns:
            (是否成功, 消息)
        """
        if not self.can_fire():
            if self.state == "损坏":
                return False, f"{self.name}已损坏，无法射击！"
            if self.current_ammo <= 0:
                return False, f"{self.name}没子弹了！"

        # 检查哑火
        import random
        for _ in range(rounds):
            if random.random() < self.misfire_chance:
                if self.state == "冻卡":
                    return False, f"{self.name}冻卡了！需要拉栓解冻才能射击！"
                elif self.state == "受潮":
                    return False, f"{self.name}受潮哑火了！"
                else:
                    return False, f"{self.name}哑火了！"

        actual_rounds = min(rounds, self.current_ammo)
        self.current_ammo -= actual_rounds
        self.shots_fired += actual_rounds

        # 磨损检测（射击>50发未保养）
        if self.shots_fired > 50 and self.state == "完好":
            self.state = "磨损"

        return True, f"{self.name}射击{actual_rounds}发"

    def reload_weapon(self, ammo_available: int) -> int:
        """
        装填弹药
        Args:
            ammo_available: 可用弹药数量
        Returns:
            实际装填数量
        """
        needed = self.magazine_size - self.current_ammo
        actual = min(needed, ammo_available)
        self.current_ammo += actual
        return actual

    def maintain(self):
        """保养武器，重置磨损计数"""
        if self.state == "磨损":
            self.state = "完好"
        self.shots_fired = 0


# ============================================================================
# WEAPON CATALOG（枪支目录）
# ============================================================================

# --- 玩家初始 ---
type56_half = Weapon("type56_half", "56式半自动步枪", "7.62x39", 10, "internal", 30, 3.85, 0.85, 25, "完好", "chinese")

# --- 手枪 ---
type54_pistol = Weapon("type54_pistol", "54式手枪", "7.62x25", 8, "detachable", 0, 0.84, 0.70, 15, "完好", "chinese")
makarov = Weapon("makarov", "马卡洛夫手枪", "9x18", 8, "detachable", 0, 0.73, 0.65, 12, "完好", "soviet")

# --- 冲锋枪 ---
type56_smg = Weapon("type56_smg", "56式冲锋枪", "7.62x25", 30, "detachable", 0, 3.5, 0.55, 18, "完好", "chinese")
ppsh = Weapon("ppsh", "50式冲锋枪(波波莎)", "7.62x25", 35, "drum", 0, 3.6, 0.50, 20, "完好", "soviet")
type56_assault = Weapon("type56_assault", "56式突击步枪", "7.62x39", 30, "detachable", 0, 3.9, 0.75, 28, "完好", "chinese")
ak74 = Weapon("ak74", "AK74", "5.45x39", 30, "detachable", 0, 3.3, 0.80, 30, "完好", "soviet")
ak74u = Weapon("ak74u", "AK74U", "5.45x39", 30, "detachable", 0, 2.7, 0.70, 28, "完好", "soviet")

# --- 狙击 ---
svd = Weapon("svd", "SVD狙击步枪", "7.62x54R", 10, "detachable", 0, 4.3, 0.95, 40, "完好", "soviet")
mosin = Weapon("mosin", "莫辛-纳甘步枪", "7.62x54R", 5, "internal", 0, 4.0, 0.90, 35, "完好", "soviet")

# --- 特殊 ---
shotgun_double = Weapon("shotgun_double", "猎枪(双管)", "12_gauge", 2, "internal", 0, 3.2, 0.40, 35, "完好", "chinese")
flare_gun = Weapon("flare_gun", "信号枪", "26.5mm", 1, "internal", 0, 0.8, 0.50, 5, "完好", "soviet")
rpg7 = Weapon("rpg7", "RPG-7火箭筒", "40mm_rpg", 1, "reload", 0, 6.3, 0.85, 60, "完好", "soviet")
sks = Weapon("sks", "SKS半自动", "7.62x39", 10, "internal", 0, 3.85, 0.80, 25, "完好", "soviet")


WEAPON_CATALOG: dict[str, Weapon] = {}
for _weapon in [
    type56_half, type54_pistol, makarov, type56_smg, ppsh, type56_assault,
    ak74, ak74u, svd, mosin, shotgun_double, flare_gun, rpg7, sks,
]:
    WEAPON_CATALOG[_weapon.id] = _weapon


class AmmoInventory:
    """弹药库存管理（按口径分开管理）"""

    def __init__(self):
        self.by_caliber: dict[str, int] = {
            "7.62x39": 0,     # 56半/56突/SKS
            "7.62x25": 0,     # 54手枪/56冲/50冲
            "9x18": 0,        # 马卡洛夫
            "7.62x54R": 0,    # SVD/莫辛
            "5.45x39": 0,     # AK74/AK74U
            "12_gauge": 0,    # 霰弹枪
            "26.5mm": 0,      # 信号弹
            "40mm_rpg": 0,    # RPG火箭弹
        }

    def add(self, caliber: str, qty: int) -> bool:
        """添加弹药"""
        if caliber not in self.by_caliber:
            return False
        if qty <= 0:
            return False
        self.by_caliber[caliber] += qty
        return True

    def use(self, caliber: str, qty: int) -> bool:
        """使用弹药"""
        if caliber not in self.by_caliber:
            return False
        if qty <= 0:
            return False
        if self.by_caliber[caliber] < qty:
            return False
        self.by_caliber[caliber] -= qty
        return True

    def get(self, caliber: str) -> int:
        """获取某口径弹药数量"""
        return self.by_caliber.get(caliber, 0)

    def status_line(self) -> str:
        """弹药库存状态行"""
        lines = ["【弹药库存】"]
        caliber_names = {
            "7.62x39": "7.62x39",
            "7.62x25": "7.62x25",
            "9x18": "9x18",
            "7.62x54R": "7.62x54R",
            "5.45x39": "5.45x39",
            "12_gauge": "12号霰弹",
            "26.5mm": "26.5mm信号弹",
            "40mm_rpg": "40mm火箭弹",
        }
        parts = []
        for cal, name in caliber_names.items():
            qty = self.by_caliber.get(cal, 0)
            parts.append(f"{name}:{qty}发")
        # 每4个一行
        for i in range(0, len(parts), 4):
            lines.append("  " + "  ".join(parts[i:i+4]))
        return "\n".join(lines)


def weapon_status_line(weapon: Weapon, ammo_inv: AmmoInventory) -> str:
    """
    生成武器状态行
    格式：【武器】56式半自动步枪 (7.62x39, 30发) - 完好
    """
    status = f"【武器】{weapon.name} ({weapon.caliber}, {weapon.current_ammo}发) - {weapon.state}"
    if weapon.misfire_chance > 0:
        status += f" [哑火率:{weapon.misfire_chance*100:.0f}%]"
    return status
