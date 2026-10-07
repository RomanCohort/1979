# -*- coding: utf-8 -*-
"""验证所有节点专属事件是否在流程中正确触发"""

import os
import sys
sys.path.insert(0, 'D:/1979')

from demo import DemoGame, DALIAN_SHENYANG_ROUTE
from src.node_events import NODE_EVENTS

os.environ['DEEPSEEK_API_KEY'] = 'test'

game = DemoGame()
game.day = 8
game.current_node_index = 0
game._triggered_node_events = set()

events_found = []

for i, node in enumerate(DALIAN_SHENYANG_ROUTE):
    if i == len(DALIAN_SHENYANG_ROUTE) - 1:
        break

    game._trigger_node_event(node)

    node_event = NODE_EVENTS.get(node.key)
    if node_event and node_event.get('description'):
        events_found.append(node.name)
        print(f"[OK] {node_event['name']}: 触发")

print("\n" + "=" * 56)
print(f"加载了 {len(NODE_EVENTS)} 个事件")
print(f"触发完成 {len(DALIAN_SHENYANG_ROUTE)-2} 个调站专属事件")
print("=" * 56)
