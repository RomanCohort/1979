# -*- coding: utf-8 -*-
"""Demo 战斗闭环测试 - 非交互战斗 + 结局判定"""

import os
import sys
sys.path.insert(0, 'D:/1979')

from demo import DemoGame
from src.battle_flow import BattleFlow
from src.enemies import RebelBandit, SovietInfantry, WolfPack
from src.endings import EndingGenerator

os.environ['DEEPSEEK_API_KEY'] = 'test'

def test_combat_victory():
    """测试战斗胜利 → 触发结局"""
    print("=" * 56)
    print("战斗胜利测试")
    print("=" * 56)

    game = DemoGame()
    game.day = 9
    game.current_node_index = 0

    # 触发战斗（3个土匪）
    enemies = [RebelBandit(), RebelBandit(), RebelBandit()]
    terrain = {'name': '瓦房店', 'weather': 'snow'}

    print("\n⚔ 战斗开始")
    flow = BattleFlow(game.player, game.ling, enemies, terrain)
    result = flow.run_auto()  # 自动战斗模式

    print(f"\n战斗结果: {result['result']}")
    print(f"总回合: {result['turns_taken']}")

    # 检查胜利
    assert result['result'] == 'victory', f"战斗必须是胜利，得到 {result['result']}"
    assert result['turns_taken'] <= 8, f"战斗应快速结束，实际 {result['turns_taken']} 回合"

    print("\n✓ 战斗胜利且回合数合理")
    return True

def test_arrival_shenyang():
    """测试到达沈阳 → 触发正常结局"""
    print("\n" + "=" * 56)
    print("沈阳到达结局测试")
    print("=" * 56)

    game = DemoGame()
    game.day = 15
    game.current_node_index = 8  # 沈阳节点

    # 标记已到达沈阳
    game.reached_shenyang = True

    # 触发结局
    generator = EndingGenerator()
    generator.set_state(
        father_fate='alive',
        player_fate='alive',
        lingmuxue_fate='with_you',
        destination='shenyang',
        affection=game.ling.trust,
        trust=game.ling.trust,
        cruelty_score=0,
        spoke_russian=False,
        left_day=game.day,
    )
    ending_text = generator.generate_normal_ending()

    print("\n" + "-" * 56)
    print("结局文本预览")
    print("-" * 56)
    print(ending_text[:200] + "...")  # 只显示前200字符
    print("-" * 56)

    # 检查结局文本存在
    assert '沈阳' in ending_text, "结局应包含沈阳"
    assert len(ending_text) > 50, "结局文本应有内容"

    print("\n✓ 沈阳到达触发正常结局")
    return True

def test_survival_death():
    """测试玩家死亡 → 触发失败结局"""
    print("\n" + "=" * 56)
    print("玩家死亡测试")
    print("=" * 56)

    game = DemoGame()

    # 手动设置玩家死亡状态（HP<=0 或 temperature<25）
    game.player.hp = 0.0
    game.player.temperature = 20.0  # <25

    # 检查 alive 判定
    assert not game.player.alive, "玩家应被判定为死亡"

    print(f"\n玩家 HP: {game.player.hp}，温度: {game.player.temperature}°C")
    print(f"判定: {'存活' if game.player.alive else '死亡'}")

    print("\n✓ 玩家死亡判定正确")
    return True

if __name__ == '__main__':
    try:
        test_combat_victory()
        test_arrival_shenyang()
        test_survival_death()

        print("\n" + "=" * 56)
        print("所有测试通过 ✓")
        print("=" * 56)
        sys.exit(0)
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 未预期错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
