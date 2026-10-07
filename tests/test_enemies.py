"""
敌人系统测试
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from enemies import (
    create_enemy, get_all_enemy_types,
    PeasantRefugee, WorkerRefugee, StudentRefugee,
    RebelBandit, ExConvictBandit, OpportunistBandit,
    SovietInfantry, SovietCrew, SovietSniper, SovietOfficer,
    PLARegular, PLAMilitia, PLARouted,
    KGB, CIA, KMT,
    WolfPack, Roe, Bear, WildBoar
)


def test_all_enemies_can_be_created():
    """测试所有20种敌人都能创建"""
    print("=== 测试20种敌人创建 ===")

    enemy_types = get_all_enemy_types()
    assert len(enemy_types) == 20, f"应有20种敌人，实际{len(enemy_types)}"
    print(f"[OK] 敌人类型总数: {len(enemy_types)}")

    for enemy_type in enemy_types:
        try:
            enemy = create_enemy(enemy_type)
            assert enemy is not None
            assert hasattr(enemy, 'hp')
            assert hasattr(enemy, 'morale')
            assert hasattr(enemy, 'weapons')
            print(f"  [OK] {enemy_type}: HP={enemy.hp}, Morale={enemy.morale}")
        except Exception as e:
            print(f"  [FAIL] {enemy_type} 创建失败: {e}")
            raise

    print()


def test_peasant_refugees():
    """测试流民3种"""
    print("=== 测试流民（3种） ===")

    # 农民难民
    enemy = PeasantRefugee()
    assert 30 <= enemy.hp <= 40
    assert enemy.morale == 35
    assert enemy.negotiation_base == 0.60
    assert enemy.behavior == 'cowardly'
    print(f"[OK] PeasantRefugee: HP={enemy.hp}, Morale={enemy.morale}")

    # 工人难民
    enemy = WorkerRefugee()
    assert 40 <= enemy.hp <= 50
    assert enemy.morale == 45
    assert enemy.negotiation_base == 0.45
    print(f"[OK] WorkerRefugee: HP={enemy.hp}, Morale={enemy.morale}")

    # 学生难民
    enemy = StudentRefugee()
    assert 25 <= enemy.hp <= 35
    assert enemy.morale == 50
    assert enemy.negotiation_base == 0.55
    assert enemy.can_become_ally() == False  # 未投降前不能成为队友
    print(f"[OK] StudentRefugee: HP={enemy.hp}, Morale={enemy.morale}")

    print()


def test_bandits():
    """测试土匪3种"""
    print("=== 测试土匪（3种） ===")

    # 造反派
    enemy = RebelBandit()
    assert 50 <= enemy.hp <= 60
    assert enemy.morale == 55
    assert enemy.negotiation_base == 0.35
    modifier = enemy.negotiate_modifier({'use_mao_quote': True})
    assert modifier == 0.20
    print(f"[OK] RebelBandit: HP={enemy.hp}, 语录加成={modifier}")

    # 劳改犯
    enemy = ExConvictBandit()
    assert 60 <= enemy.hp <= 70
    assert enemy.morale == 60
    assert enemy.negotiation_base == 0.25
    # 死战不降
    assert enemy.surrender_check(5) == False
    assert enemy.surrender_check(1) == False
    print(f"[OK] ExConvictBandit: HP={enemy.hp}, 死战不降")

    # 投机分子
    enemy = OpportunistBandit()
    assert 50 <= enemy.hp <= 60
    assert enemy.morale == 50
    assert enemy.negotiation_base == 0.40
    modifier = enemy.negotiate_modifier({'action': 'bribe'})
    assert modifier == 0.30
    print(f"[OK] OpportunistBandit: HP={enemy.hp}, 利诱加成={modifier}")

    print()


def test_soviet_forces():
    """测试苏军残部4种"""
    print("=== 测试苏军残部（4种） ===")

    # 步兵
    enemy = SovietInfantry()
    assert 70 <= enemy.hp <= 80
    assert enemy.morale == 70
    bonus = enemy.language_bonus(2)
    assert bonus == 0.30
    bonus_none = enemy.language_bonus(0)
    assert bonus_none == 0.0
    print(f"[OK] SovietInfantry: HP={enemy.hp}, 俄语Lv2加成={bonus}")

    # 车组
    enemy = SovietCrew()
    assert 80 <= enemy.hp <= 100
    assert enemy.morale == 75
    print(f"[OK] SovietCrew: HP={enemy.hp}, Morale={enemy.morale}")

    # 狙击手
    enemy = SovietSniper()
    assert enemy.hp == 60
    assert enemy.morale == 80
    damage, note = enemy.special_attack(None)
    # 40%概率造成30伤害
    print(f"[OK] SovietSniper: HP={enemy.hp}, 特殊攻击={damage if damage else note}")

    # 军官
    enemy = SovietOfficer()
    assert 80 <= enemy.hp <= 100
    assert enemy.morale == 85
    # 模拟死亡效果
    other_enemy = SovietInfantry()
    other_enemy.morale = 70
    combat_state = {'enemies': [other_enemy]}
    effects = enemy.on_death_effect(combat_state)
    assert len(effects) > 0
    assert other_enemy.morale < 70  # 士气下降
    print(f"[OK] SovietOfficer: HP={enemy.hp}, 死亡效果: {effects[0]}")

    print()


def test_pla_forces():
    """测试解放军残部3种"""
    print("=== 测试解放军残部（3种） ===")

    # 正规军
    enemy = PLARegular()
    assert 80 <= enemy.hp <= 100
    assert enemy.morale == 85
    assert enemy.negotiation_base == 0.60
    mod_officer = enemy.identity_modifier('officer_certificate')
    assert mod_officer == 0.30
    print(f"[OK] PLARegular: HP={enemy.hp}, 军官证修正={mod_officer}")

    # 民兵
    enemy = PLAMilitia()
    assert 60 <= enemy.hp <= 80
    assert enemy.morale == 65
    assert enemy.negotiation_base == 0.50
    print(f"[OK] PLAMilitia: HP={enemy.hp}, Morale={enemy.morale}")

    # 溃兵
    enemy = PLARouted()
    assert 70 <= enemy.hp <= 90
    assert enemy.morale == 40
    assert enemy.negotiation_base == 0.35
    # 可救赎检查
    enemy.surrendered = True
    enemy.morale = 30
    assert enemy.can_join_player() == True
    print(f"[OK] PLARouted: HP={enemy.hp}, 可救赎")

    print()


def test_spies():
    """测试特务3种"""
    print("=== 测试特务（3种） ===")

    # KGB
    enemy = KGB()
    assert 70 <= enemy.hp <= 80
    assert enemy.morale == 70
    assert enemy.negotiation_base == 0.15
    has_poison = any(w['name'] == '毒药' for w in enemy.weapons)
    assert has_poison
    print(f"[OK] KGB: HP={enemy.hp}, 有毒药={has_poison}")

    # CIA
    enemy = CIA()
    assert 60 <= enemy.hp <= 70
    assert enemy.morale == 60
    assert enemy.negotiation_base == 0.10
    print(f"[OK] CIA: HP={enemy.hp}, Morale={enemy.morale}")

    # KMT
    enemy = KMT()
    assert 60 <= enemy.hp <= 70
    assert enemy.morale == 65
    assert enemy.negotiation_base == 0.12
    print(f"[OK] KMT: HP={enemy.hp}, Morale={enemy.morale}")

    print()


def test_beasts():
    """测试野兽4种"""
    print("=== 测试野兽（4种） ===")

    # 狼群
    wolf = WolfPack(pack_size=4)
    assert 20 <= wolf.hp <= 30
    assert wolf.morale == 999  # 野兽不屈服
    assert wolf.count == 4
    assert wolf.is_night() == True
    can_repel = wolf.can_be_repelled(has_fire=True)
    print(f"[OK] WolfPack: HP={wolf.hp}, 数量={wolf.count}, 可驱赶={can_repel}")

    # 狍子
    roe = Roe(count=2)
    assert 15 <= roe.hp <= 20
    assert roe.count == 2
    assert roe.ai_behavior({}) == 'flee'  # 总是逃跑
    print(f"[OK] Roe: HP={roe.hp}, 数量={roe.count}, 行为=逃跑")

    # 熊
    bear = Bear()
    assert 80 <= bear.hp <= 100
    assert bear.morale == 999
    bite_damage = bear.weapons[0]['damage']
    assert bite_damage == 15
    print(f"[OK] Bear: HP={bear.hp}, 咬伤={bite_damage}")

    # 野猪
    boar = WildBoar(group_size=4)
    assert 50 <= boar.hp <= 70
    assert boar.group_size == 4
    charge_damage = boar.weapons[0]['damage']
    assert charge_damage == 10
    print(f"[OK] WildBoar: HP={boar.hp}, 数量={boar.count}, 冲撞={charge_damage}")

    print()


def test_ai_behavior():
    """测试AI行为决策"""
    print("=== 测试AI行为决策 ===")

    # 侵略性敌人
    bandit = RebelBandit()
    assert bandit.ai_behavior({}) == 'shoot'
    print(f"[OK] 侵略性敌人行为: shoot")

    # 防御性敌人
    worker = WorkerRefugee()
    assert worker.ai_behavior({}) == 'defensive' or worker.ai_behavior({}) == 'cover'
    print(f"[OK] 防御性敌人行为: {worker.ai_behavior({})}")

    # 战术性敌人
    soviet = SovietInfantry()
    assert soviet.ai_behavior({}) == 'tactical' or soviet.ai_behavior({}) == 'aim'
    print(f"[OK] 战术性敌人行为: {soviet.ai_behavior({})}")

    # 胆小敌人（低血量逃跑）
    peasant = PeasantRefugee()
    peasant.hp = 10  # 低于30%
    peasant.morale = 30
    action = peasant.ai_behavior({})
    assert action == 'flee' or action == 'shoot'
    print(f"[OK] 胆小敌人行为: {action}")

    print()


def test_drop_loot():
    """测试掉落物品"""
    print("=== 测试掉落物品 ===")

    enemy = SovietInfantry()
    loot = enemy.drop_loot()

    # 活着的敌人不掉落（除非投降）
    assert len(loot) == 0
    print(f"[OK] 活着敌人无掉落")

    # 死亡敌人掉落
    enemy.alive = False
    loot = enemy.drop_loot()
    assert len(loot) > 0
    for item in loot:
        assert 'name' in item
        assert 'quantity' in item
        print(f"  掉落: {item['name']} x{item['quantity']}")

    print()


def test_take_damage():
    """测试受到伤害"""
    print("=== 测试受到伤害 ===")

    enemy = SovietInfantry()
    initial_hp = enemy.hp
    initial_morale = enemy.morale

    # 躯干伤害
    damage = enemy.take_damage(20, 'torso')
    assert enemy.hp < initial_hp
    assert enemy.morale < initial_morale  # 士气下降
    print(f"[OK] 受到20点躯干伤害: HP {initial_hp}->{enemy.hp}, Morale {initial_morale}->{enemy.morale}")

    # 头部伤害（2倍）
    hp_before_head = enemy.hp
    damage = enemy.take_damage(20, 'head')
    assert damage > 20  # 部位修正
    print(f"[OK] 受到头部伤害: {damage}点")

    # 致死伤害
    enemy.hp = 10
    enemy.take_damage(100, 'head')
    assert enemy.hp == 0
    assert enemy.alive == False
    print(f"[OK] 致死伤害后: HP={enemy.hp}, Alive={enemy.alive}")

    print()


def test_surrender_and_flee():
    """测试投降和逃跑"""
    print("=== 测试投降和逃跑 ===")

    enemy = SovietInfantry()

    # 士气>30时不投降
    enemy.morale = 40
    assert enemy.surrender_check(40) == False
    print(f"[OK] 士气40时不投降")

    # 士气20时40%概率投降
    enemy.morale = 20
    surrender_count = sum(1 for _ in range(100) if enemy.surrender_check(20))
    print(f"[OK] 士气20时投降率: {surrender_count}% (期望~40%)")

    # 士气5时必降
    enemy.morale = 5
    enemy.surrendered = False
    result = enemy.surrender_check(5)
    assert result == True
    assert enemy.surrendered == True
    print(f"[OK] 士气5时必投降")

    # 士气40时30%概率逃跑
    enemy2 = SovietInfantry()
    enemy2.morale = 40
    flee_count = sum(1 for _ in range(100) if enemy2.flee_check(40))
    print(f"[OK] 士气40时逃跑率: {flee_count}% (期望~30%)")

    print()


def run_all_tests():
    """运行所有敌人测试"""
    print("=" * 60)
    print("敌人系统测试套件 - 20种子类型")
    print("=" * 60)
    print()

    try:
        test_all_enemies_can_be_created()
        test_peasant_refugees()
        test_bandits()
        test_soviet_forces()
        test_pla_forces()
        test_spies()
        test_beasts()
        test_ai_behavior()
        test_drop_loot()
        test_take_damage()
        test_surrender_and_flee()

        print("=" * 60)
        print("[PASS] 所有敌人测试通过！")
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
