"""
敌方载具系统测试
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from enemy_vehicles import (
    create_vehicle, get_all_vehicle_types, VehicleCombat, EnemyVehicle,
    ModifiedTruck, Tractor, FarmVehicle,
    BTR60, UAZ469, ZIL131, T62,
    CA10, Type63, BJ212,
    DisguisedCivilian, Mi8
)


def test_all_vehicles_can_be_created():
    """测试所有12种载具都能创建"""
    print("=== 测试12种载具创建 ===")

    vehicle_types = get_all_vehicle_types()
    assert len(vehicle_types) == 12, f"应有12种载具，实际{len(vehicle_types)}"
    print(f"[OK] 载具类型总数: {len(vehicle_types)}")

    for vtype in vehicle_types:
        try:
            vehicle = create_vehicle(vtype)
            assert vehicle is not None
            assert hasattr(vehicle, 'hp')
            assert hasattr(vehicle, 'speed')
            assert hasattr(vehicle, 'weak_points')
            assert hasattr(vehicle, 'crew')
            print(f"  [OK] {vtype}: HP={vehicle.hp}, Speed={vehicle.speed}km/h, Crew={vehicle.crew}")
        except Exception as e:
            print(f"  [FAIL] {vtype} 创建失败: {e}")
            raise

    print()


def test_civilian_bandit_vehicles():
    """测试流民/土匪载具3种"""
    print("=== 测试流民/土匪载具（3种） ===")

    # 改装卡车
    truck = ModifiedTruck()
    assert 200 <= truck.hp <= 300
    assert truck.armor_reduction == 0.10
    assert truck.speed == 60
    assert 'tire' in truck.weak_points
    assert 'engine' in truck.weak_points
    assert 'fuel_tank' in truck.weak_points
    print(f"[OK] ModifiedTruck: HP={truck.hp}, Armor=10%, Speed={truck.speed}")

    # 拖拉机
    tractor = Tractor()
    assert 150 <= tractor.hp <= 200
    assert tractor.armor_reduction == 0.0
    assert tractor.speed == 20
    assert 'track' in tractor.weak_points
    # 拖拉机只能冲撞
    result = tractor.attack(None)
    assert result['weapon'] == '冲撞'
    print(f"[OK] Tractor: HP={tractor.hp}, Speed={tractor.speed}, 冲撞攻击")

    # 农用车辆
    farm = FarmVehicle()
    assert 80 <= farm.hp <= 120
    assert farm.armor_reduction == 0.0
    assert farm.speed == 50
    has_pistol = any(w['name'] == '54手枪' for w in farm.weapons)
    assert has_pistol
    print(f"[OK] FarmVehicle: HP={farm.hp}, Speed={farm.speed}, 有54手枪")

    print()


def test_soviet_vehicles():
    """测试苏军载具4种"""
    print("=== 测试苏军载具（4种） ===")

    # BTR-60
    btr = BTR60()
    assert 500 <= btr.hp <= 700
    assert btr.armor_reduction == 0.60
    assert btr.speed == 80
    assert 'side_armor' in btr.weak_points
    assert 'track' in btr.weak_points
    has_heavy_gun = any(w['name'] == '14.5mm机关枪' for w in btr.weapons)
    assert has_heavy_gun
    print(f"[OK] BTR-60: HP={btr.hp}, Armor=60%, Speed={btr.speed}, 有14.5mm机枪")

    # UAZ-469
    uaz = UAZ469()
    assert 150 <= uaz.hp <= 200
    assert uaz.armor_reduction == 0.0
    assert uaz.speed == 100
    assert uaz.crew >= 2
    print(f"[OK] UAZ-469: HP={uaz.hp}, Speed={uaz.speed}km/h (最快)")

    # ZIL-131
    zil = ZIL131()
    assert 250 <= zil.hp <= 350
    assert zil.armor_reduction == 0.0
    assert zil.speed == 60
    print(f"[OK] ZIL-131: HP={zil.hp}, Speed={zil.speed}")

    # T-62坦克
    t62 = T62()
    assert 1000 <= t62.hp <= 1200
    assert t62.armor_reduction == 0.90
    assert t62.speed == 50
    has_main_gun = any(w['name'] == '115mm主炮' for w in t62.weapons)
    assert has_main_gun
    print(f"[OK] T-62: HP={t62.hp}, Armor=90% (几乎不可击败), 115mm主炮")

    print()


def test_pla_vehicles():
    """测试解放军载具3种"""
    print("=== 测试解放军载具（3种） ===")

    # CA-10
    ca10 = CA10()
    assert 200 <= ca10.hp <= 300
    assert ca10.armor_reduction == 0.0
    assert ca10.speed == 60
    has_type56 = any('56' in w['name'] for w in ca10.weapons)
    assert has_type56
    print(f"[OK] CA-10: HP={ca10.hp}, Speed={ca10.speed}")

    # 63式装甲车
    type63 = Type63()
    assert 350 <= type63.hp <= 450
    assert type63.armor_reduction == 0.40
    assert type63.speed == 60
    assert 'side_armor' in type63.weak_points
    assert 'track' in type63.weak_points
    has_hmg = any(w['name'] == '12.7mm机枪' for w in type63.weapons)
    assert has_hmg
    print(f"[OK] Type63: HP={type63.hp}, Armor=40%, 12.7mm机枪")

    # BJ212
    bj212 = BJ212()
    assert 150 <= bj212.hp <= 200
    assert bj212.armor_reduction == 0.0
    assert bj212.speed == 90
    print(f"[OK] BJ212: HP={bj212.hp}, Speed={bj212.speed}km/h (侦察车)")

    print()


def test_special_vehicles():
    """测试特务和空中载具"""
    print("=== 测试特殊载具（2种） ===")

    # 伪装民用车辆
    disguised = DisguisedCivilian()
    assert 150 <= disguised.hp <= 250
    assert disguised.armor_reduction == 0.0
    assert disguised.speed == 80
    has_silenced = any(w.get('hidden') for w in disguised.weapons)
    assert has_silenced
    # 无法抢夺
    success, msg = VehicleCombat().capture_vehicle(disguised)
    assert success == False or '仍有' in msg  # 有车组时无法抢夺
    print(f"[OK] DisguisedCivilian: HP={disguised.hp}, 隐藏武器={has_silenced}")

    # 自毁机制
    disguised.hp = 50  # 低于30%
    for _ in range(10):  # 多次测试概率
        disguised.self_destruct()
    # 不要求必触发自毁（50%概率）
    print(f"[OK] DisguisedCivilian: 自毁机制存在")

    # 米-8直升机
    mi8 = Mi8()
    assert 300 <= mi8.hp <= 400
    assert mi8.armor_reduction == 0.30
    assert mi8.speed == 200
    assert mi8.is_airborne == True
    assert mi8.requires_anti_air() == True
    has_rockets = any(w['name'] == '火箭弹' for w in mi8.weapons)
    assert has_rockets
    print(f"[OK] Mi8: HP={mi8.hp}, Speed={mi8.speed}km/h (飞行), 有火箭弹")

    # 坠毁
    result = mi8.crash()
    assert result['destroyed'] == True
    assert mi8.destroyed == True
    assert mi8.is_airborne == False
    print(f"[OK] Mi8: 坠毁机制正常")

    print()


def test_weak_points_system():
    """测试弱点系统"""
    print("=== 测试弱点系统 ===")

    combat = VehicleCombat()

    # 定义弱点效果
    weak_points = combat.VEHICLE_WEAK_POINTS
    assert 'tire' in weak_points
    assert 'engine' in weak_points
    assert 'fuel_tank' in weak_points
    assert 'track' in weak_points
    assert 'side_armor' in weak_points
    print(f"[OK] 弱点定义完整: {list(weak_points.keys())}")

    # 轮胎效果
    assert weak_points['tire']['effect'] == 'speed-50%'
    assert weak_points['tire']['chance_to_stop'] == 0.3
    print(f"[OK] tire: speed-50%, stop_chance=30%")

    # 发动机效果
    assert weak_points['engine']['effect'] == 'stopped'
    assert weak_points['engine']['chance_to_stop'] == 1.0
    print(f"[OK] engine: stopped, stop_chance=100%")

    # 油箱效果
    assert weak_points['fuel_tank']['effect'] == 'explode_destroyed'
    assert weak_points['fuel_tank']['chance_to_stop'] == 1.0
    print(f"[OK] fuel_tank: explode_destroyed")

    # 履带效果
    assert weak_points['track']['effect'] == 'stopped'
    assert weak_points['track']['chance_to_stop'] == 1.0
    print(f"[OK] track: stopped")

    # 侧甲效果
    assert weak_points['side_armor']['effect'] == 'armor_reduction_halved'
    assert weak_points['side_armor']['chance_to_stop'] == 0.0
    print(f"[OK] side_armor: armor_reduction_halved")

    print()


def test_anti_vehicle_weapons():
    """测试反载具武器"""
    print("=== 测试反载具武器 ===")

    combat = VehicleCombat()
    weapons = combat.ANTI_VEHICLE_WEAPONS

    # 无效武器
    assert weapons['56_half']['damage_to_vehicle'] == 5
    assert weapons['56_half']['note'] == '只能打人'
    print(f"[OK] 56半: damage=5 (对人)")

    assert weapons['56_smg']['damage_to_vehicle'] == 8
    assert weapons['56_smg']['note'] == '只能打人'
    print(f"[OK] 56冲: damage=8 (对人)")

    # 有效武器
    assert weapons['rpg7']['damage_to_vehicle'] == 200
    print(f"[OK] RPG-7: damage=200")

    assert weapons['grenade']['damage_to_vehicle'] == 50
    print(f"[OK] 手榴弹: damage=50")

    assert weapons['molotov']['damage_to_vehicle'] == 40
    assert weapons['molotov']['effect'] == 'fuel_tank_fire'
    print(f"[OK] 燃烧瓶: damage=40, 效果=起火")

    assert weapons['anti_tank_mine']['damage_to_vehicle'] == 500
    print(f"[OK] 反坦克地雷: damage=500")

    print()


def test_attack_vehicle():
    """测试攻击载具"""
    print("=== 测试攻击载具 ===")

    combat = VehicleCombat()
    vehicle = BTR60()
    initial_hp = vehicle.hp

    # RPG-7攻击
    result = combat.attack_vehicle(None, vehicle, 'rpg7', 'side_armor')
    assert result['success'] == True
    assert result['damage'] > 0
    assert result['weak_point_hit'] == True  # side_armor是弱点
    assert vehicle.hp < initial_hp
    print(f"[OK] RPG-7攻击BTR侧甲: damage={result['damage']}, 弱点命中={result['weak_point_hit']}")

    # 低效武器攻击 (damage很小)
    result = combat.attack_vehicle(None, vehicle, '56_half', 'front')
    assert result['success'] == True  # 仍然成功但伤害低
    assert result['damage'] < 20  # 伤害远低于RPG
    print(f"[OK] 56半对载具低效: damage={result['damage']}")

    # 普通部位攻击
    hp_before = vehicle.hp
    result = combat.attack_vehicle(None, vehicle, 'rpg7', 'front')
    assert result['weak_point_hit'] == False
    print(f"[OK] 正面攻击: damage={result['damage']}, 非弱点")

    print()


def test_vehicle_damage_and_destruction():
    """测试载具伤害和摧毁"""
    print("=== 测试载具伤害和摧毁 ===")

    vehicle = FarmVehicle()
    initial_hp = vehicle.hp

    # 受到伤害
    result = vehicle.take_damage(20, 'tire')
    assert result['damage'] > 0
    assert vehicle.hp < initial_hp
    print(f"[OK] 受到20点伤害: HP {initial_hp}->{vehicle.hp}")

    # 弱点攻击加成
    vehicle2 = FarmVehicle()
    hp_before = vehicle2.hp
    result_normal = vehicle2.take_damage(20, 'body')
    hp_after_normal = vehicle2.hp

    vehicle3 = FarmVehicle()
    result_weak = vehicle3.take_damage(20, 'engine')
    assert result_weak['damage'] > result_normal['damage']
    print(f"[OK] 弱点攻击伤害更高: {result_weak['damage']} vs {result_normal['damage']}")

    # 摧毁
    vehicle.hp = 10
    result = vehicle.take_damage(100, 'engine')
    assert result['destroyed'] == True
    assert vehicle.destroyed == True
    assert vehicle.hp == 0
    print(f"[OK] 载具摧毁: destroyed=True, HP=0")

    # 已摧毁载具不受伤害
    result = vehicle.take_damage(10, 'body')
    assert result['damage'] == 0
    print(f"[OK] 已摧毁载具不受伤害")

    print()


def test_crew_escape():
    """测试车组逃生"""
    print("=== 测试车组逃生 ===")

    vehicle = BTR60()
    vehicle.crew = 3

    # 未摧毁时不能逃生
    assert vehicle.crew_escape() == False
    print(f"[OK] 完好载具无法逃生")

    # 摧毁时50%概率逃生
    vehicle.destroyed = True
    escape_count = sum(1 for _ in range(100) if vehicle.crew_escape())
    print(f"[OK] 摧毁后逃生率: {escape_count}% (期望~50%)")

    print()


def test_capture_vehicle():
    """测试抢夺载具"""
    print("=== 测试抢夺载具 ===")

    combat = VehicleCombat()

    # 有车组时无法抢夺
    vehicle = ModifiedTruck()
    success, msg = combat.capture_vehicle(vehicle)
    assert success == False
    print(f"[OK] 有车组时无法抢夺: {msg}")

    # 无车组时可抢夺
    vehicle.crew = 0
    success, msg = combat.capture_vehicle(vehicle)
    assert success == True
    assert '成功抢夺' in msg
    print(f"[OK] 无车组时可抢夺: {msg}")

    # 已摧毁载具无法抢夺
    vehicle.destroyed = True
    success, msg = combat.capture_vehicle(vehicle)
    assert success == False
    assert '已被摧毁' in msg
    print(f"[OK] 已摧毁载具无法抢夺")

    print()


def test_vehicle_status():
    """测试载具状态显示"""
    print("=== 测试载具状态显示 ===")

    vehicle = BTR60()
    status = vehicle.get_status()
    assert vehicle.name in status
    assert 'HP' in status
    print(f"[OK] 正常状态: {status}")

    # 起火状态
    vehicle.on_fire = True
    status = vehicle.get_status()
    assert '[起火]' in status
    print(f"[OK] 起火状态: {status}")

    # 停止状态
    vehicle.on_fire = False
    vehicle.moving = False
    status = vehicle.get_status()
    assert '[停止]' in status
    print(f"[OK] 停止状态: {status}")

    # 摧毁状态
    vehicle.destroyed = True
    status = vehicle.get_status()
    assert '[已摧毁]' in status
    print(f"[OK] 摧毁状态: {status}")

    print()


def test_vehicle_attack():
    """测试载具攻击"""
    print("=== 测试载具攻击 ===")

    vehicle = BTR60()

    # 正常攻击
    result = vehicle.attack(None)
    assert 'hit' in result
    assert 'damage' in result or 'reason' in result
    if result['hit']:
        print(f"[OK] 载具攻击命中: damage={result['damage']}, weapon={result['weapon']}")
    else:
        print(f"[OK] 载具攻击未命中: {result['reason']}")

    # 已摧毁载具无法攻击
    vehicle.destroyed = True
    result = vehicle.attack(None)
    assert result['hit'] == False
    print(f"[OK] 已摧毁载具无法攻击")

    # 无武器载具
    tractor = Tractor()
    result = tractor.attack(None)
    assert result['weapon'] == '冲撞'
    print(f"[OK] 拖拉机冲撞攻击: damage={result['damage']}")

    print()


def run_all_tests():
    """运行所有载具测试"""
    print("=" * 60)
    print("敌方载具系统测试套件 - 12种载具")
    print("=" * 60)
    print()

    try:
        test_all_vehicles_can_be_created()
        test_civilian_bandit_vehicles()
        test_soviet_vehicles()
        test_pla_vehicles()
        test_special_vehicles()
        test_weak_points_system()
        test_anti_vehicle_weapons()
        test_attack_vehicle()
        test_vehicle_damage_and_destruction()
        test_crew_escape()
        test_capture_vehicle()
        test_vehicle_status()
        test_vehicle_attack()

        print("=" * 60)
        print("[PASS] 所有载具测试通过！")
        print("=" * 60)
        return True
    except AssertionError as e:
        print(f"\n[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\n[FAIL] 测试错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    run_all_tests()
