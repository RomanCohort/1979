#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""凌暮雪主动事件池：让她从数值容器变成行动者。

三件她会在夜里偷偷做的事：
1. 偷偷发报机联系导师（舅舅）—— 30% 被苏军巡逻发现，玩家要救/不救
2. 半夜偷偷修车 —— 省玩家 5L 油，她 fatigue +15、HP -3
3. 藏半块压缩饼干塞给你 —— 你 hunger -10，她 hunger +10，intimacy +3

调用方：game._settle_day 里 random.random() < 0.25 触发，
从池里随机选一条，让玩家做"接住/拒绝/不知情"的微决策。
"""

import random


class LingProactiveEvent:
    """凌暮雪主动事件"""

    # 事件池：每条包含 trigger/description/options
    POOL = [
        {
            'key': 'secret_radio',
            'description': (
                "夜里你被一阵细微的电流声吵醒。凌暮雪蹲在发报机旁，"
                "耳机压在耳朵上，手指在键钮上轻轻敲。她没发现你醒了。"
                "——她在联系导师（她舅舅）。"
            ),
            'choices': [
                {
                    'label': '装睡，假装没看见',
                    'effects': {
                        'ling_trust': +10,
                        'ling_intimacy': +5,
                        'morale': -5,
                        'note': '她偷偷回头看你，确认你睡着，才松了口气。第二天她看你的眼神不太一样。'
                    }
                },
                {
                    'label': '帮她望风',
                    'effects': {
                        'ling_trust': +15,
                        'ling_intimacy': +8,
                        'player_hp': -5,
                        'morale': +5,
                        'note': '你替她守在门口。她发完报，回头看你，嘴唇动了动，没说话。'
                    }
                },
                {
                    'label': '叫住她，别发了',
                    'effects': {
                        'ling_trust': -15,
                        'ling_intimacy': -3,
                        'morale': -10,
                        'note': '她手抖了一下，电键发出一声杂音。她沉默了很久，没解释为什么联系舅舅。'
                    }
                },
            ],
        },
        {
            'key': 'night_repair',
            'description': (
                "半夜油箱下传来金属碰撞声。你爬出去，看见凌暮雪裹着棉袄，"
                "趴在卡车底盘下拧螺丝。她冻得手指发红，但动作没停。"
                "——她在偷偷帮你修车。"
            ),
            'choices': [
                {
                    'label': '默默递工具，陪她修',
                    'effects': {
                        'vehicle_fuel': +5,
                        'ling_intimacy': +6,
                        'ling_hp': -3,
                        'ling_fatigue': +15,
                        'note': '她没抬头，但把扳手往你这边挪了挪。两个人修到天蒙蒙亮。'
                    }
                },
                {
                    'label': '强行拉她回去睡觉',
                    'effects': {
                        'ling_trust': +5,
                        'ling_intimacy': +4,
                        'ling_hp': 0,
                        'note': '她挣扎了一下，最后被你拽回帐篷。她小声说「……明天还要赶路」。'
                    }
                },
                {
                    'label': '不知道，继续睡',
                    'effects': {
                        'vehicle_fuel': +5,
                        'ling_hp': -3,
                        'ling_fatigue': +15,
                        'ling_intimacy': +2,
                        'note': '第二天油表多了 5L，她手指上有几道新伤，但什么都没说。'
                    }
                },
            ],
        },
        {
            'key': 'hidden_biscuit',
            'description': (
                "早上你在背包夹层里摸到半块压缩饼干，用油纸包着，"
                "还带着体温。抬头，凌暮雪正假装在整理地图，耳根有点红。"
                "——她把自己的口粮藏了半块给你。"
            ),
            'choices': [
                {
                    'label': '掰一半分给她',
                    'effects': {
                        'player_hunger': -10,
                        'ling_hunger': -5,
                        'ling_intimacy': +3,
                        'ling_trust': +3,
                        'note': '她摇头不要，你硬塞回去。她咬了一小口，低头笑了，没让你看见。'
                    }
                },
                {
                    'label': '自己吃了，假装没发现',
                    'effects': {
                        'player_hunger': -10,
                        'ling_hunger': +10,
                        'ling_intimacy': +3,
                        'note': '你嚼着饼干，她偷偷瞥了你一眼，看你吃下去了，肩膀松下来。'
                    }
                },
                {
                    'label': '当面问她「你还没吃吧？」',
                    'effects': {
                        'ling_intimacy': +2,
                        'ling_trust': +5,
                        'player_hunger': -10,
                        'ling_hunger': -10,
                        'note': '她愣住，耳根红透，「……我、我吃过了」——你知道她在骗你。'
                    }
                },
            ],
        },
    ]

    @classmethod
    def pick_random(cls) -> dict:
        """从池里随机选一条事件"""
        return random.choice(cls.POOL)

    @classmethod
    def get_event(cls, key: str) -> dict:
        """按 key 取特定事件"""
        for e in cls.POOL:
            if e['key'] == key:
                return e
        raise KeyError(f"未知主动事件: {key}")

    @staticmethod
    def should_trigger() -> bool:
        """25% 概率触发"""
        return random.random() < 0.25
