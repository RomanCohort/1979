#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""自动化测试：验证大连→沈阳段三时段制能否跑通"""

import sys
import random

# 修复编码
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

sys.path.insert(0, 'D:/1979')

# 模拟输入：每轮选择第一个选项，[s] 查状态选一次
TEST_INPUTS = [
    '1',  # morning: 第一个选项
    '1',  # afternoon: 第一个选项
    '1',  # night: 第一个选项
    # 结算日可能触发凌暮雪主动事件，给个选项
    '1',  # 主动事件选第一项
    # 第二天
    '1', '1', '1', '1',
    # 第三天
    '1', '1', '1', '1',
    # 第四天
    's',  # 查看状态（验证分支解锁进度显示）
    '1', '1', '1', '1',
    # 继续几天
    '1', '1', '1', '1',
    '1', '1', '1', '1',
    '1', '1', '1', '1',
    '1', '1', '1', '1',
    '1', '1', '1', '1',
]

input_idx = 0

def fake_input(prompt=''):
    """替代 input()，从预定义列表读取"""
    global input_idx
    if input_idx < len(TEST_INPUTS):
        choice = TEST_INPUTS[input_idx]
        input_idx += 1
        print(f"{prompt}{choice}")  # 显示模拟输入
        return choice
    else:
        # 超出预定义输入，退出
        print(f"\n[测试结束] 已用完所有预定义输入（{len(TEST_INPUTS)} 个）")
        sys.exit(0)

# 替换 input
import builtins
builtins.input = fake_input

# 运行游戏
print("=" * 56)
print("自动化测试：大连→沈阳段三时段制")
print("=" * 56)
print(f"预定义输入数量: {len(TEST_INPUTS)}")
print("=" * 56)

random.seed(42)  # 固定随机种子，让测试可复现

from demo import DemoGame

try:
    game = DemoGame()
    print(f"\n游戏初始化成功，当前节点: {game.current_node_index}")
    print(f"Day: {game.day}, Fuel: {game.vehicle.fuel:.1f}L")

    # 直接进入大连→沈阳段（跳过前面）
    game.day = 8
    game.current_node_index = 0

    print(f"\n开始测试 run_day8_to_15...")
    game.run_day8_to_15()

except SystemExit as e:
    print(f"\n[测试正常退出] exit code: {e.code}")

except KeyboardInterrupt:
    print("\n[测试被用户中断]")

except Exception as e:
    print(f"\n[测试异常] {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

finally:
    print("\n" + "=" * 56)
    print("测试结束")
    print("=" * 56)
    print(f"实际消耗输入数量: {input_idx}/{len(TEST_INPUTS)}")
    if 'game' in locals():
        print(f"最终状态: Day {game.day}, 节点 {game.current_node_index}")
        print(f"Fuel: {game.vehicle.fuel:.1f}L, Player HP: {game.player.hp:.0f}")