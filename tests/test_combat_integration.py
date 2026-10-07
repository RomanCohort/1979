# -*- coding: utf-8 -*-
"""战斗系统端到端测试 - 非交互

直接驱动 Combat 底层，验证完整战斗闭环（不走 BattleFlow 的交互 input）。
"""

import sys
sys.path.insert(0, 'D:/1979')

from src.combat import Combat
from src.player import Player
from src.lingmuxue import Lingmuxue
from src.enemies import RebelBandit


class FakeWeapon:
    """测试用武器"""
    def __init__(self, acc=0.85, dmg=25):
        self.accuracy = acc
        self.damage = dmg
        self.current_distance = 50


def run_combat_test():
    print("=" * 56)
    print("战斗系统端到端测试（非交互）")
    print("=" * 56)

    player = Player('测试玩家')
    ling = Lingmuxue()
    enemies = [RebelBandit(), RebelBandit()]
    terrain = {'name': '瓦房店', 'weather': 'snow'}

    combat = Combat(player, ling, enemies, terrain)
    start_msg = combat.start()
    print(start_msg)

    # 模拟8回合战斗（确保能分出胜负）
    for turn in range(1, 9):
        print(f"\n--- 回合 {turn} ---")
        combat.turn = turn

        # 重置玩家 AP
        player.ap = 3
        ling.ap = 3

        # 玩家行动：射击活着的敌人
        alive_enemies = [e for e in enemies if e.alive]
        if alive_enemies:
            target = alive_enemies[0]
            r = combat.execute_action(player, 'shoot', target=target,
                                       weapon=FakeWeapon(acc=0.9, dmg=25), body_part='torso')
            print(f"玩家射击 {target.name}: {r}")

        # 凌暮雪行动：射击另一个活着的敌人
        alive_enemies = [e for e in enemies if e.alive]
        if len(alive_enemies) >= 2:
            target = alive_enemies[1]
            r = combat.execute_action(ling, 'shoot', target=target,
                                       weapon=FakeWeapon(acc=0.8, dmg=22), body_part='head')
            print(f"凌暮雪射击 {target.name}: {r}")

        # 检查胜负
        result = combat.check_victory()
        if result != 'continue':
            print(f"\n战斗结束: {result}")
            break

        # 回合结算（士气/逃跑/投降 + 敌人AP重置）
        events = combat.end_of_turn()
        for event in events:
            print(f"  [结算] {event}")

        # 敌人行动：射击玩家
        for enemy in enemies:
            if not enemy.alive or enemy.surrendered or enemy.fled:
                continue
            r = combat.execute_action(enemy, 'shoot', target=player,
                                       weapon=FakeWeapon(acc=0.45, dmg=10))
            print(f"{enemy.name} 射击玩家: {r}")

        # 再次检查
        result = combat.check_victory()
        if result != 'continue':
            print(f"\n战斗结束: {result}")
            break

    # 最终结算
    battle_result = combat.post_battle(result)

    print("\n" + "=" * 56)
    print("战斗结果")
    print("=" * 56)
    print(f"结果: {battle_result['result']}")
    print(f"玩家 HP: {player.hp:.1f}/{player.max_hp}")
    print(f"凌暮雪 HP: {ling.hp:.1f}/{ling.max_hp}")
    print(f"战利品: {battle_result['loot']}")
    print(f"俘虏: {len(battle_result['prisoners'])} 人")
    print(f"总回合: {battle_result['turns_taken']}")

    # 断言
    assert battle_result['result'] in ['victory', 'defeat']
    assert player.hp >= 0
    print("\n[OK] 战斗系统测试通过")


if __name__ == '__main__':
    run_combat_test()
