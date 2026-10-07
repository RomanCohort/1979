"""武器系统测试"""

import sys
sys.path.insert(0, "D:/1979/src")

from weapons import Weapon, AmmoInventory, WEAPON_CATALOG, weapon_status_line


def test_weapon_fire():
    """测试武器射击"""
    w = Weapon("test_rifle", "测试步枪", "7.62x39", 10, "internal", 10, 3.5, 0.8, 25)

    # 正常射击
    success, msg = w.fire(1)
    assert success == True
    assert w.current_ammo == 9

    # 多发射击
    success, msg = w.fire(5)
    assert success == True
    assert w.current_ammo == 4

    print("[PASS] test_weapon_fire")


def test_weapon_empty_magazine():
    """测试空弹匣"""
    w = Weapon("test_pistol", "测试手枪", "9x18", 8, "detachable", 0, 0.8, 0.7, 15)

    success, msg = w.fire(1)
    assert success == False
    assert "没子弹" in msg

    print("[PASS] test_weapon_empty_magazine")


def test_weapon_misfire_states():
    """测试枪支状态影响哑火率"""
    # 完好武器
    w_good = Weapon("w1", "完好枪", "7.62x39", 10, "internal", 10, 3.5, 0.8, 25, "完好")
    assert w_good.misfire_chance == 0.0
    assert w_good.can_fire() == True

    # 磨损武器
    w_worn = Weapon("w2", "磨损枪", "7.62x39", 10, "internal", 10, 3.5, 0.8, 25, "磨损")
    assert w_worn.misfire_chance == 0.05

    # 冻卡武器
    w_frozen = Weapon("w3", "冻卡枪", "7.62x39", 10, "internal", 10, 3.5, 0.8, 25, "冻卡")
    assert w_frozen.misfire_chance == 0.30

    # 受潮武器
    w_wet = Weapon("w4", "受潮枪", "7.62x39", 10, "internal", 10, 3.5, 0.8, 25, "受潮")
    assert w_wet.misfire_chance == 0.30

    # 损坏武器
    w_broken = Weapon("w5", "损坏枪", "7.62x39", 10, "internal", 10, 3.5, 0.8, 25, "损坏")
    assert w_broken.misfire_chance == 1.0
    assert w_broken.can_fire() == False

    print("[PASS] test_weapon_misfire_states")


def test_weapon_reload():
    """测试装填"""
    w = Weapon("test_rifle", "测试步枪", "7.62x39", 10, "internal", 3, 3.5, 0.8, 25)

    # 装填部分弹药
    loaded = w.reload_weapon(5)
    assert loaded == 5
    assert w.current_ammo == 8

    # 装填超过弹匣容量
    loaded = w.reload_weapon(10)
    assert loaded == 2  # 只需要2发就满了
    assert w.current_ammo == 10

    print("[PASS] test_weapon_reload")


def test_weapon_maintenance():
    """测试武器保养"""
    w = Weapon("test_rifle", "测试步枪", "7.62x39", 10, "internal", 10, 3.5, 0.8, 25, "磨损")
    w.shots_fired = 100

    w.maintain()
    assert w.state == "完好"
    assert w.shots_fired == 0

    print("[PASS] test_weapon_maintenance")


def test_ammo_inventory():
    """测试弹药库存管理"""
    ammo = AmmoInventory()

    # 添加弹药
    assert ammo.add("7.62x39", 100) == True
    assert ammo.get("7.62x39") == 100

    # 使用弹药
    assert ammo.use("7.62x39", 30) == True
    assert ammo.get("7.62x39") == 70

    # 使用超过现有数量
    assert ammo.use("7.62x39", 100) == False
    assert ammo.get("7.62x39") == 70  # 不变

    # 不存在的口径
    assert ammo.add("nonexistent", 10) == False

    print("[PASS] test_ammo_inventory")


def test_caliber_compatibility():
    """测试口径不通用（ak74不能用7.62x39弹）"""
    ak74 = WEAPON_CATALOG["ak74"]
    type56_half = WEAPON_CATALOG["type56_half"]

    # AK74使用5.45x39，56半使用7.62x39
    assert ak74.caliber == "5.45x39"
    assert type56_half.caliber == "7.62x39"
    assert ak74.caliber != type56_half.caliber

    # 弹药库存应该分开管理
    ammo = AmmoInventory()
    ammo.add("5.45x39", 50)
    ammo.add("7.62x39", 50)

    assert ammo.get("5.45x39") == 50
    assert ammo.get("7.62x39") == 50

    # AK74只能用5.45x39
    assert ammo.use(ak74.caliber, 10) == True
    assert ammo.get("5.45x39") == 40

    # 56半只能用7.62x39
    assert ammo.use(type56_half.caliber, 10) == True
    assert ammo.get("7.62x39") == 40

    print("[PASS] test_caliber_compatibility")


def test_all_weapons_in_catalog():
    """测试所有枪支在WEAPON_CATALOG中"""
    from weapons import (
        type56_half, type54_pistol, makarov, type56_smg, ppsh,
        type56_assault, ak74, ak74u, svd, mosin, shotgun_double,
        flare_gun, rpg7, sks
    )

    weapons_to_check = [
        type56_half, type54_pistol, makarov, type56_smg, ppsh,
        type56_assault, ak74, ak74u, svd, mosin, shotgun_double,
        flare_gun, rpg7, sks
    ]

    for w in weapons_to_check:
        assert w.id in WEAPON_CATALOG, f"{w.id} not in WEAPON_CATALOG"
        assert WEAPON_CATALOG[w.id] is w, f"{w.id} mismatch"

    print(f"[PASS] test_all_weapons_in_catalog ({len(weapons_to_check)} weapons)")


def test_weapon_status_line():
    """测试状态行输出"""
    ammo = AmmoInventory()
    ammo.add("7.62x39", 18)
    ammo.add("26.5mm", 2)

    w = WEAPON_CATALOG["type56_half"]
    status = weapon_status_line(w, ammo)

    assert "56式半自动步枪" in status
    assert "7.62x39" in status
    assert "完好" in status

    ammo_status = ammo.status_line()
    assert "7.62x39" in ammo_status
    assert "26.5mm" in ammo_status

    print("[PASS] test_weapon_status_line")
    print(f"  Weapon: {status}")
    first_line = ammo_status.split('\n')[0]
    print(f"  Ammo: {first_line}")


def test_shotgun_double():
    """测试双管猎枪"""
    w = WEAPON_CATALOG["shotgun_double"]
    assert w.magazine_size == 2
    assert w.magazine_type == "internal"
    assert w.caliber == "12_gauge"

    print("[PASS] test_shotgun_double")


def test_rpg7():
    """测试RPG-7"""
    w = WEAPON_CATALOG["rpg7"]
    assert w.magazine_type == "reload"
    assert w.caliber == "40mm_rpg"
    assert w.damage == 60

    print("[PASS] test_rpg7")


if __name__ == "__main__":
    test_weapon_fire()
    test_weapon_empty_magazine()
    test_weapon_misfire_states()
    test_weapon_reload()
    test_weapon_maintenance()
    test_ammo_inventory()
    test_caliber_compatibility()
    test_all_weapons_in_catalog()
    test_weapon_status_line()
    test_shotgun_double()
    test_rpg7()
    print("\n[OK] All weapons tests passed!")
