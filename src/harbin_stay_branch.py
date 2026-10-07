# -*- coding: utf-8 -*-
"""Harbin Stay Branch - 留在哈尔滨分支状态

这是最简单的分支——没有解锁要求，纯粹的战斗生存。
玩家在哈尔滨围城中生存100天，每天面临战斗，100天后中苏议和，游戏结束。

解锁条件：无（任何状态都可进入）

核心机制：
- 100天倒计时
- 每日战斗事件
- 补给管理（食物、弹药、药品）
- 防御工事
- 伤亡统计
- 议和结局
"""

import random


class HarbinStayBranch:
    """留在哈尔滨分支状态"""

    def __init__(self):
        self.days_survived = 0           # 已生存天数 (0-100)
        self.days_total = 100            # 总天数
        self.supplies = {
            'food': 100,                 # 食物
            'ammo': 100,                 # 弹药
            'medicine': 50,              # 药品
        }
        self.casualties = {
            'player_wounds': 0,          # 玩家受伤次数
            'ling_wounds': 0,            # 凌暮雪受伤次数
            'allies_killed': 0,          # 盟友阵亡数
            'enemies_killed': 0,         # 敌人击杀数
        }
        self.defensive_position = 50     # 防御工事强度 0-100
        self.morale = 80                 # 士气 0-100

    def can_enter(self):
        """检查是否可进入留在哈尔滨分支（始终可进入）"""
        return True

    def advance_day(self, game):
        """推进一天

        Args:
            game: 游戏实例

        Returns:
            tuple: (是否达成议和, 消息)
        """
        self.days_survived += 1

        # 每日补给消耗
        self.supplies['food'] = max(0, self.supplies['food'] - 5)
        self.supplies['ammo'] = max(0, self.supplies['ammo'] - 10)

        # 补给不足影响士气
        if self.supplies['food'] <= 0:
            self.morale = max(0, self.morale - 10)
            print("⚠ 食物耗尽！士气大幅下降。")
        if self.supplies['ammo'] <= 0:
            self.morale = max(0, self.morale - 15)
            print("⚠ 弹药耗尽！防御能力大幅下降。")

        # 防御工事自然损耗
        self.defensive_position = max(0, self.defensive_position - 2)

        # 检查是否达成议和条件
        if self.days_survived >= self.days_total:
            return True, "中苏议和达成！围城结束。"

        return False, None

    def daily_combat_event(self, game):
        """生成每日战斗事件

        Args:
            game: 游戏实例

        Returns:
            dict: 战斗事件信息
        """
        events = [
            {
                'name': '苏军小规模进攻',
                'description': '苏军步兵发起小规模进攻，试图突破防线。',
                'severity': 'light',
            },
            {
                'name': '造反派渗透',
                'description': '造反派试图渗透防线，需要警惕。',
                'severity': 'medium',
            },
            {
                'name': '炮击',
                'description': '苏军炮击开始，寻找掩体！',
                'severity': 'heavy',
            },
            {
                'name': '侦察行动',
                'description': '需要派出侦察兵探查敌情。',
                'severity': 'light',
            },
            {
                'name': '补给搜寻',
                'description': '派出小队搜寻补给物资。',
                'severity': 'light',
            },
        ]

        # 根据天数增加难度
        if self.days_survived > 50:
            events.extend([
                {
                    'name': '苏军大规模进攻',
                    'description': '苏军发起大规模进攻，坦克和步兵协同！',
                    'severity': 'critical',
                },
            ])

        event = random.choice(events)
        print(f"\n【第{self.days_survived}天】{event['name']}")
        print(event['description'])

        return event

    def apply_combat_result(self, game, event, success: bool):
        """应用战斗结果

        Args:
            game: 游戏实例
            event: 战斗事件
            success: 是否成功
        """
        if success:
            self.casualties['enemies_killed'] += random.randint(5, 15)
            self.defensive_position = min(100, self.defensive_position + 5)
            self.morale = min(100, self.morale + 3)
            print("✓ 成功击退敌人！")
        else:
            self.defensive_position = max(0, self.defensive_position - 15)
            self.morale = max(0, self.morale - 10)

            # 受伤判定
            if random.random() < 0.3:
                self.casualties['player_wounds'] += 1
                game.player.take_damage(15, kind='战斗受伤')
                print("⚠ 你受伤了！")
            if random.random() < 0.2:
                self.casualties['ling_wounds'] += 1
                game.ling.take_damage(10, kind='战斗受伤')
                print("⚠ 凌暮雪受伤了！")

            print("✗ 防线受到压力。")

    def check_defeat(self, game):
        """检查是否战败

        Args:
            game: 游戏实例

        Returns:
            tuple: (是否战败, 消息)
        """
        # 防御工事完全崩溃
        if self.defensive_position <= 0:
            return True, "防线崩溃！敌人突破防线。"

        # 士气完全崩溃
        if self.morale <= 0:
            return True, "士气崩溃！部队无法继续战斗。"

        # 玩家或凌暮雪死亡
        if game.player.hp <= 0:
            return True, "你阵亡了。"
        if game.ling.hp <= 0:
            return True, "凌暮雪阵亡了。"

        return False, None

    def get_status_summary(self):
        """获取状态摘要

        Returns:
            str: 状态摘要字符串
        """
        return f"""
【哈尔滨围城 - 第{self.days_survived}/{self.days_total}天】
防御工事: {self.defensive_position}/100
士气: {self.morale}/100
补给:
  食物: {self.supplies['food']}
  弹药: {self.supplies['ammo']}
  药品: {self.supplies['medicine']}
伤亡:
  受伤: 你{self.casualties['player_wounds']}次, 凌暮雪{self.casualties['ling_wounds']}次
  击杀: {self.casualties['enemies_killed']}人
"""
