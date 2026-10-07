#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一天三时段制：晨/午/夜"""

import random


class DayCycle:
    """一天三时段制：晨/午/夜"""

    def __init__(self):
        self.phase = 'morning'  # morning/afternoon/night
        self.done = False  # 一天全部时段走完后标记

    def advance_phase(self) -> str:
        """推进时段，返回下一时段名"""
        if self.phase == 'morning':
            self.phase = 'afternoon'
            self.done = False
        elif self.phase == 'afternoon':
            self.phase = 'night'
            self.done = False
        else:
            self.phase = 'morning'  # 回到早晨（重置一天）
            self.done = True
        return self.phase

    def reset_for_new_day(self):
        """重置到新一天的早晨"""
        self.phase = 'morning'
        self.done = False

    def get_available_actions(self, game) -> list:
        """返回当前时段可用选项"""
        # 暴风雪天气：不能赶路
        can_travel = True
        if hasattr(game, 'world') and hasattr(game.world, 'weather'):
            can_travel = game.world.weather != 'blizzard'

        if self.phase == 'morning':
            return [
                ('travel', '赶路', self._travel_action),
                ('search', '搜索物资', self._search_action),
                ('rest', '休息恢复', self._rest_action),
            ]
        elif self.phase == 'afternoon':
            if can_travel:
                actions = [
                    ('travel', '赶路', self._travel_action),
                    ('rescue', '搜救幸存者', self._rescue_action),
                ]
            else:
                actions = [
                    ('rescue', '搜救幸存者', self._rescue_action),
                ]
            actions.extend([
                ('camp', '提前扎营', self._camp_action),
                ('radio', '监听电台', self._radio_action),
            ])
            return actions
        else:  # night
            return [
                ('talk', '篝火谈话', self._talk_action),
                ('repair', '修车', self._repair_action),
                ('watch', '警戒守夜', self._watch_action),
            ]

    def _travel_action(self, game) -> dict:
        """赶路：推进距离，消耗燃油，可能触发路上事件"""
        fuel_cost = random.randint(5, 10)
        distance = random.randint(30, 60)
        game.vehicle.fuel -= fuel_cost
        game.world.traveled += distance

        # 40% 触发路上事件
        event_triggered = random.random() < 0.4

        return {
            'type': 'travel',
            'fuel_cost': fuel_cost,
            'distance': distance,
            'event_triggered': event_triggered
        }

    def _search_action(self, game) -> dict:
        """搜索：获得物资，消耗时间，可能遇敌"""
        # 搜索有风险，可能被打
        roll = random.random()

        if roll < 0.3:
            # 不敌：受到物理伤害
            damage = random.randint(5, 10)
            if hasattr(game.player, 'hp'):
                game.player.hp -= damage
            return {
                'type': 'search_enemy',
                'found': False,
                'damage': damage
            }
        else:
            # 成功：获得物资
            items = []

            # 水的概率高
            if random.random() < 0.6:
                water_amt = random.randint(1, 2)
                game.inventory.add('water_clean_1L', water_amt)
                items.append(f"水 {water_amt}L")

            # 食物的概率中等：用压缩饼干和罐头
            if random.random() < 0.5:
                food_choice = random.choice([
                    ('compressed_biscuit', random.randint(1, 2)),
                    ('canned_meat', random.randint(1, 2))
                ])
                game.inventory.add(food_choice[0], food_choice[1])
                items.append(f"{game.inventory.get(food_choice[0]).name} ×{food_choice[1]}")

            # 药品的概率低
            if random.random() < 0.2:
                med_choice = random.choice([('bandage', random.randint(1, 2)), ('painkiller', 1)])
                game.inventory.add(med_choice[0], med_choice[1])
                items.append(f"{game.inventory.get(med_choice[0]).name} ×{med_choice[1]}")

            return {
                'type': 'search_success',
                'found': True,
                'items': items
            }

    def _rest_action(self, game) -> dict:
        """休息：恢复 HP，消耗时间"""
        if hasattr(game.player, 'hp'):
            hp_restored = random.randint(5, 10)
            game.player.hp = min(100, game.player.hp + hp_restored)

        return {
            'type': 'rest',
            'hp_restored': hp_restored
        }

    def _rescue_action(self, game) -> dict:
        """搜救幸存者：可能有收益也可能惨一点（增加趣味性）"""
        roll = random.random()

        if roll < 0.3:
            # 找到幸存者，但我们要救他 => 燃油消耗增加但增加人物
            fuel_loss = random.randint(10, 15)
            if hasattr(game.vehicle, 'fuel') and game.vehicle.fuel > 0:
                game.vehicle.fuel -= fuel_loss

            # 从库存消耗食物喂幸存者
            rescue_food = 0
            if game.inventory.has('compressed_biscuit', 1):
                game.inventory.remove('compressed_biscuit', 1)
                rescue_food = 1

            return {
                'type': 'rescue_success',
                'fuel_loss': fuel_loss,
                'rescue_food': rescue_food
            }
        else:
            # 白跑一趟
            return {
                'type': 'rescue_failed',
                'note': '没找到任何值得救的人'
            }

    def _camp_action(self, game) -> dict:
        """提前扎营：节省燃料，但减少探索"""
        # 提前扎营地提示少探索，这里简化为不做任何事情
        return {
            'type': 'camp_morning',
            'note': '提前扎营，今天减少探索'
        }

    def _radio_action(self, game) -> dict:
        """监听电台：可能获得信息，也可能占用时间"""
        roll = random.random()

        if roll < 0.4:
            # 获得有用信息：某个分支解锁条件变高
            return {
                'type': 'radio_bad_news',
                'news': '听到广播，当前局势更严峻了'
            }
        else:
            # 播放点音乐放松心情
            music = random.choice(['老式摇滚', '古典乐', '流行歌曲'])
            if hasattr(game.player, 'morale'):
                game.player.morale = min(100, game.player.morale + 2)

            return {
                'type': 'radio_music',
                'music': music
            }

    def _talk_action(self, game) -> dict:
        """篝火谈话：增加凌暮雪的亲密度/信任度"""
        if hasattr(game.ling, 'intimacy'):
            # 谈话自然增加亲密度
            intimacy_gain = random.randint(1, 3)
            game.ling.intimacy = min(100, game.ling.intimacy + intimacy_gain)

        return {
            'type': 'talk',
            'intimacy_gain': intimacy_gain
        }

    def _repair_action(self, game) -> dict:
        """修车：修复车辆属性"""
        repair_type = random.choice(['fuel', 'hull'])

        if repair_type == 'fuel':
            if hasattr(game.vehicle, 'fuel'):
                game.vehicle.fuel = min(game.vehicle.max_fuel, game.vehicle.fuel + 5)
            return {
                'type': 'repair_fuel',
                'fuel_restored': 5
            }
        else:
            # 车身修复
            if hasattr(game.vehicle, 'hull'):
                game.vehicle.hull = min(game.vehicle.max_hull, game.vehicle.hull + 0.03)
            return {
                'type': 'repair_hull',
                'note': '车辆性能有所恢复'
            }

    def _watch_action(self, game) -> dict:
        """警戒守夜：没有实际数值变化，主要是剧情设定"""
        return {
            'type': 'watch',
            'note': '你守了一夜，什么都没发生'
        }
