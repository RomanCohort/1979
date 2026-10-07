#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1979 demo Bridge 集成测试 - 非交互脚本

测试场景：到达瓦房店 → 选 e 探索 → 看 bridge 触发 → 物品掉落 + 凌暮雪搭话

绕过 demo.py 的 input() 卡顿，实例化 DemoGame 后直接调用内部方法。
"""

import sys
import os
import random

# 修复 Windows 终端编码
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

sys.path.insert(0, 'D:/1979')

from src.dialogue_bridge import DialogueBridge

# 实例化游戏（不调 run()，避免交互）
import demo
game = demo.DemoGame()

print("=" * 56)
print("1979 Demo Bridge 集成测试")
print("=" * 56)
print(f"bridge.api_key set: {bool(game.bridge.api_key)}")
print(f"player.name: {game.player.name}")

# 设环境变量（让 bridge 真的调 LLM）
print("\n注意：要测真实 LLM，需先 set DEEPSEEK_API_KEY=sk-xxx")

# 模拟 Day 8 到达瓦房店的情境
game.day = 8
game.current_node_index = 1  # 瓦房店
game.ling.trust = 60
game.vehicle.fuel = 80.0

print("\n" + "=" * 56)
print("场景1：路上事件 - 流民家庭")
print("=" * 56)
event_name = 'refugee_family'
event_desc = '前方路边，一个流民家庭在逃难。孩子发烧了，母亲哭着求助。'
choice_text = '同意带他们'

print(f"事件：{event_name}")
print(f"情境：{event_desc}")
print(f"玩家选择：{choice_text}")

# 调用 bridge 反应
game._trigger_road_event_reply(event_name, event_desc, choice_text)
print(f"\n[信任度] {game.ling.trust:.1f}")

print("\n" + "=" * 56)
print("场景2：探索瓦房店节点")
print("=" * 56)

# 取瓦房店节点
wafangdian = demo.DALIAN_SHENYANG_ROUTE[1]
print(f"节点：{wafangdian.name}")
print(f"可探索区域：{', '.join(wafangdian.areas)}")

# 调用探索（会随机选区域 + 掉落 + bridge）
game.explore_node(wafangdian)

print("\n" + "=" * 56)
print("场景3：夜晚事件 - 平静的夜晚")
print("=" * 56)
game._trigger_night_reply("quiet_night", "夜晚很安静。凌暮雪坐在火堆旁，没有说话。")

print("\n" + "=" * 56)
print("场景4：手动对话 - 直球重击（信任70+）")
print("=" * 56)
game.ling.trust = 75
context = {
    'weather': game.world.weather,
    'distance': 440 - demo.DALIAN_SHENYANG_ROUTE[game.current_node_index].distance,
    'day': game.day,
    'trust': game.ling.trust,
    'time_phase': game.world.time_phase,
}
reply = game.ling.talk("没事，就是想你了。", bridge=game.bridge, context=context)
print(f"凌暮雪：{reply}")

print("\n" + "=" * 56)
print("测试完成")
print("=" * 56)
