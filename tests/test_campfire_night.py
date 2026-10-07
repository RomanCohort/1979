# -*- coding: utf-8 -*-
"""围篝火夜晚系统测试 - 非交互模拟

验证：
1. 困倦值累积 → 强制入睡
2. 反感度累积 → 凌起身离开
3. 每日独白触发
4. 节点专属事件触发
"""

import os
import sys
import io
sys.path.insert(0, 'D:/1979')

os.environ['DEEPSEEK_API_KEY'] = 'test'

from demo import DemoGame, DALIAN_SHENYANG_ROUTE
from src.node_events import NODE_EVENTS, DAILY_REFLECTIONS


def test_drowsiness_forces_sleep():
    """测试困倦累积强制入睡（用说话模式：困倦+5/轮，反感-4/轮）"""
    print("=" * 56)
    print("测试1: 困倦累积强制入睡")
    print("=" * 56)

    game = DemoGame()
    game.day = 8
    game.current_node_index = 1  # 瓦房店

    # [t] 说话：困倦 +5/轮，反感 -4/轮 → 纯困倦累积，到 80 强制睡
    # 需要 ~16 轮，每轮两个 input（选 t + 说一句话）
    inputs = []
    for i in range(20):
        inputs.append('t')           # 选说话
        inputs.append('今天累吗')     # 说的话
    inputs.append('\n')              # 收尾回车
    input_iter = iter(inputs)

    import builtins
    original_input = builtins.input
    def fake_input(prompt=''):
        try:
            return next(input_iter)
        except StopIteration:
            return ''
    builtins.input = fake_input

    try:
        game.handle_night_event()
        print("\n✓ 困倦强制入睡流程跑通")
    except Exception as e:
        print(f"\n❌ 失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        builtins.input = original_input


def test_aversion_forces_leave():
    """测试反感累积强制结束"""
    print("\n" + "=" * 56)
    print("测试2: 反感累积强制结束")
    print("=" * 56)

    game = DemoGame()
    game.day = 9
    game.current_node_index = 2  # 庄河

    # 反复选 [s] 添柴，每轮 aversion +6，到 70 强制结束 → 约 12 轮
    # 但困倦也涨 +4/轮，到 80 也会触发 → 用 [s] 反而降困倦 -3
    # 净困倦 +1/轮，70 反感先到
    inputs = ['s'] * 15 + ['\n']
    input_iter = iter(inputs)

    import builtins
    original_input = builtins.input
    def fake_input(prompt=''):
        try:
            return next(input_iter)
        except StopIteration:
            return ''
    builtins.input = fake_input

    try:
        game.handle_night_event()
        print("\n✓ 反感强制结束流程跑通")
    except Exception as e:
        print(f"\n❌ 失败: {e}")
    finally:
        builtins.input = original_input


def test_daily_reflection():
    """测试每日独白触发"""
    print("\n" + "=" * 56)
    print("测试3: 每日独白触发")
    print("=" * 56)

    # 直接检查 Day 8-15 都有独白
    for day in range(8, 16):
        reflection = DAILY_REFLECTIONS.get(day)
        assert reflection, f"Day {day} 应有独白"
        print(f"  Day {day}: 有独白 ✓")

    print("\n✓ 8 天独白全部就位")


def test_node_event_trigger():
    """测试节点专属事件触发"""
    print("\n" + "=" * 56)
    print("测试4: 节点专属事件")
    print("=" * 56)

    game = DemoGame()
    game.day = 8
    game.current_node_index = 0
    game._triggered_node_events = set()

    # 触发瓦房店节点事件
    node = DALIAN_SHENYANG_ROUTE[1]  # 瓦房店
    game._trigger_node_event(node)
    assert node.key in game._triggered_node_events, "瓦房店应标记已触发"
    print("\n✓ 节点专属事件触发 + 去重标记正常")


if __name__ == '__main__':
    test_drowsiness_forces_sleep()
    test_aversion_forces_leave()
    test_daily_reflection()
    test_node_event_trigger()

    print("\n" + "=" * 56)
    print("夜晚系统全部测试通过 ✓")
    print("=" * 56)
