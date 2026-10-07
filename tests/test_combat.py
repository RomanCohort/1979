"""
战斗系统测试
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from combat import Combat, EnemyMorale, Negotiation
from enemies import create_enemy


class MockPlayer:
    """模拟玩家对象"""
    def __init__(self, name="测试玩家"):
        self.name = name
        self.hp = 100
        self.max_hp = 100
        self.ap = 3
        self.id = "player_001"
        self.state = 'normal'


class MockWeapon:
    """模拟武器对象"""
    def __init__(self, name="56半", damage=25, accuracy=0.8):
        self.name = name
        self.damage = damage
        self.accuracy = accuracy


def test_ap_consumption():
    """测试AP消耗"""
    print("=== 测试AP消耗 ===")
    player = MockPlayer()
    enemy = create_enemy('PeasantRefugee')
    combat = Combat(player, None, [enemy], {'weather': 'clear'})

    # 射击消耗2AP
    weapon = MockWeapon()
    result = combat.execute_action(player, 'shoot', target=enemy, weapon=weapon)
    assert player.ap == 1, f"射击后AP应为1，实际为{player.ap}"
    print(f"[OK] 射击消耗2AP: {player.ap}/3")

    # 瞄准消耗1AP
    result = combat.execute_action(player, 'aim', target=enemy)
    assert player.ap == 0, f"瞄准后AP应为0，实际为{player.ap}"
    print(f"[OK] 瞄准消耗1AP: {player.ap}/3")

    # AP不足
    result = combat.execute_action(player, 'shoot', target=enemy, weapon=weapon)
    assert result['success'] == False, "AP不足时应失败"
    print(f"[OK] AP不足时无法行动")
    print()


def test_hit_calculation():
    """测试命中计算"""
    print("=== 测试命中判定 ===")
    player = MockPlayer()
    enemy = create_enemy('PeasantRefugee')
    weapon = MockWeapon()

    combat = Combat(player, None, [enemy], {'weather': 'clear'})

    # 多次测试命中率统计
    hits = 0
    trials = 100
    for _ in range(trials):
        if combat.hit_check(player, enemy, weapon):
            hits += 1

    hit_rate = hits / trials
    print(f"[OK] 基础命中率测试 ({hit_rate:.2%})")

    # 测试掩体影响
    combat.cover_positions[enemy.id] = 'wall'
    hits_with_cover = 0
    for _ in range(trials):
        if combat.hit_check(player, enemy, weapon):
            hits_with_cover += 1

    cover_rate = hits_with_cover / trials
    print(f"[OK] 掩体后命中率: {cover_rate:.2%} (应低于基础)")
    assert cover_rate < hit_rate, "掩体应降低命中率"
    print()


def test_damage_calculation():
    """测试伤害计算"""
    print("=== 测试伤害计算 ===")
    weapon = MockWeapon(damage=20)

    player = MockPlayer()
    enemy = create_enemy('PeasantRefugee')
    combat = Combat(player, None, [enemy], {'weather': 'clear'})

    # 头部伤害（2倍）
    dmg_head = combat.damage_calc(weapon, 'head', 'none')
    assert dmg_head == 40, f"头部伤害应为40，实际为{dmg_head}"
    print(f"[OK] 头部伤害: {dmg_head} (2倍)")

    # 躯干伤害（1倍）
    dmg_torso = combat.damage_calc(weapon, 'torso', 'none')
    assert dmg_torso == 20, f"躯干伤害应为20，实际为{dmg_torso}"
    print(f"[OK] 躯干伤害: {dmg_torso}")

    # 四肢伤害（0.5倍）
    dmg_limbs = combat.damage_calc(weapon, 'limbs', 'none')
    assert dmg_limbs == 10, f"四肢伤害应为10，实际为{dmg_limbs}"
    print(f"[OK] 四肢伤害: {dmg_limbs} (0.5倍)")

    # 护甲减伤
    dmg_vest = combat.damage_calc(weapon, 'torso', 'vest')
    assert dmg_vest < dmg_torso, f"防弹衣应减伤，实际{dmg_vest} vs {dmg_torso}"
    print(f"[OK] 防弹衣减伤: {dmg_torso} -> {dmg_vest}")
    print()


def test_victory_conditions():
    """测试胜负判定"""
    print("=== 测试胜负判定 ===")
    player = MockPlayer()
    enemy = create_enemy('PeasantRefugee')

    # 继续状态
    combat = Combat(player, None, [enemy], {'weather': 'clear'})
    result = combat.check_victory()
    assert result == 'continue', f"应有敌人存活，实际为{result}"
    print(f"[OK] 有敌人时: continue")

    # 胜利状态
    enemy.alive = False
    result = combat.check_victory()
    assert result == 'victory', f"应胜利，实际为{result}"
    print(f"[OK] 无敌人在场: victory")

    # 失败状态
    player.hp = 0
    enemy.alive = True
    result = combat.check_victory()
    assert result == 'defeat', f"应失败，实际为{result}"
    print(f"[OK] 玩家死亡: defeat")
    print()


def test_morale_system():
    """测试士气系统"""
    print("=== 测试士气系统 ===")
    morale_sys = EnemyMorale()

    # 流民初始士气
    enemy = create_enemy('PeasantRefugee')
    assert morale_sys.INITIAL_MORALE['流民'] == 40
    print(f"[OK] 流民初始士气: 40")

    # 盟友阵亡士气下降
    events = ['ally_killed']
    change = morale_sys.tick_morale(enemy, events)
    assert change < 0, f"盟友阵亡应降低士气，变化: {change}"
    print(f"[OK] 盟友阵亡士气变化: {change}")

    # 逃跑检查（士气50-30）
    enemy.morale = 40
    # 多次测试概率
    flee_count = 0
    for _ in range(100):
        if morale_sys.check_flee(enemy):
            flee_count += 1
    print(f"[OK] 士气40时逃跑概率: {flee_count}% (期望~30%)")

    # 投降检查（士气<10必降）
    enemy.morale = 5
    assert morale_sys.check_surrender(enemy) == True
    print(f"[OK] 士气5时必投降")

    # 士气30-10时40%投降
    enemy.morale = 20
    surrender_count = 0
    for _ in range(100):
        if morale_sys.check_surrender(enemy):
            surrender_count += 1
    print(f"[OK] 士气20时投降概率: {surrender_count}% (期望~40%)")
    print()


def test_negotiation():
    """测试谈判系统"""
    print("=== 测试谈判系统 ===")
    negotiation = Negotiation()

    # 基础成功率
    rate = negotiation.calc_success('流民', 50, 0, 'normal', 'normal', 1.0)
    assert rate == 0.50, f"流民基础成功率应为0.50，实际{rate}"
    print(f"[OK] 流民基础成功率: {rate:.0%}")

    # 语言等级修正
    rate_lv2 = negotiation.calc_success('苏军残部', 50, 2, 'normal', 'normal', 1.0)
    assert rate_lv2 > 0.30, f"俄语Lv2应提高成功率"
    print(f"[OK] 俄语Lv2对苏军成功率: {rate_lv2:.0%}")

    # 身份修正（军官证）
    rate_officer = negotiation.calc_success('解放军残部', 50, 0, 'officer_certificate', 'normal', 1.0)
    assert rate_officer > 0.60, f"军官证应提高对解放军成功率"
    print(f"[OK] 军官证对解放军成功率: {rate_officer:.0%}")

    # 武器状态修正
    rate_heavy = negotiation.calc_success('土匪', 50, 0, 'normal', 'heavy', 1.0)
    assert rate_heavy < 0.40, f"重型武器应降低谈判成功率"
    print(f"[OK] 重型武器对土匪成功率: {rate_heavy:.0%}")

    # 实际谈判
    success, msg = negotiation.negotiate({
        'enemy_type': '流民',
        'action': 'explain',
        'trust': 50,
        'language_level': 0,
        'identity': 'normal',
        'weapon_state': 'normal',
        'numbers_ratio': 1.0
    })
    print(f"[OK] 谈判执行: {msg}")
    print()


def test_combat_actions():
    """测试战斗行动"""
    print("=== 测试战斗行动 ===")
    player = MockPlayer()
    lingmuxue = MockPlayer("凌暮雪")
    enemy = create_enemy('PeasantRefugee')
    weapon = MockWeapon()

    combat = Combat(player, lingmuxue, [enemy], {'weather': 'clear', 'name': '测试地形'})

    # 战斗开始
    hud = combat.start()
    assert '战斗开始' in hud
    print(f"[OK] 战斗开始HUD生成")

    # 瞄准行动 (1AP)
    result = combat.execute_action(player, 'aim', target=enemy)
    assert result['success'] == True
    assert enemy.id in combat.aimed_targets
    print(f"[OK] 瞄准行动: {result['message']}")

    # 重置AP进行测试
    player.ap = 3

    # 移动行动 (1AP)
    result = combat.execute_action(player, 'move', distance=3)
    assert result['success'] == True
    print(f"[OK] 移动行动: {result['message']}")

    # 换弹行动 (1AP)
    result = combat.execute_action(player, 'reload')
    assert result['success'] == True
    print(f"[OK] 换弹行动: {result['message']}")

    player.ap = 3

    # 进入掩体 (1AP)
    result = combat.execute_action(player, 'cover', cover_type='wall')
    assert result['success'] == True
    assert combat.cover_positions[player.id] == 'wall'
    print(f"[OK] 掩体行动: {result['message']}")

    # 回合结算
    events = combat.end_of_turn()
    assert combat.turn == 1
    print(f"[OK] 回合结算完成")
    print()


def test_battle_hud():
    """测试战斗HUD"""
    print("=== 测试战斗HUD ===")
    player = MockPlayer()
    lingmuxue = MockPlayer("凌暮雪")
    enemy1 = create_enemy('PeasantRefugee')
    enemy2 = create_enemy('RebelBandit')

    combat = Combat(player, lingmuxue, [enemy1, enemy2], {'weather': 'snow', 'name': '雪地'})
    combat.start()

    hud = combat.battle_hud()
    assert '第1回合' in hud
    assert player.name in hud
    assert lingmuxue.name in hud
    print(hud)
    print()


def test_shout_system():
    """测试喊话系统"""
    print("=== 测试喊话系统 ===")
    from combat import SHOUT_OPTIONS

    # 验证所有喊话选项
    for key, (text, effects, condition) in SHOUT_OPTIONS.items():
        assert isinstance(text, str)
        assert isinstance(effects, dict)
        print(f"[OK] {key}: '{text}'")

    # 测试投降喊话效果
    surrender_text, effects, once = SHOUT_OPTIONS['surrender']
    assert effects['流民'] == -10
    assert effects['特务'] == 0
    print(f"[OK] 投降喊话效果验证通过")
    print()


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("战斗系统测试套件")
    print("=" * 60)
    print()

    try:
        test_ap_consumption()
        test_hit_calculation()
        test_damage_calculation()
        test_victory_conditions()
        test_morale_system()
        test_negotiation()
        test_combat_actions()
        test_battle_hud()
        test_shout_system()

        print("=" * 60)
        print("[PASS] 所有测试通过！")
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
