#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""南下北京·造反派分支状态管理

最黑暗的分支——玩家作为造反派合作者，帮助苏军攻占北京。
必须在表忠心大会上揪斗凌暮雪（否则玩家死亡），导致凌暮雪自尽。
所有非苏方队友离去。战斗反而最简单（苏军支援）。

解锁条件：
- 造反派关系 >= 70
- 哈尔滨击败解放军（PLA 战力 < 20）
- 与苏军谈和（soviet_pressure < 30）

路线：哈尔滨 → 沈阳 → 天津 → 北京（与毛派相同路线）

主要事件：
1. 表忠心大会（必须揪斗凌暮雪，否则玩家死亡）
2. 凌暮雪自尽事件
3. 队友离弃事件
4. 苏军支援战斗

敌人：解放军、民兵、炮击
盟友：苏联空军、苏军装甲
"""


class BeijingRebelBranch:
    """南下北京·造反派分支状态"""

    def __init__(self):
        self.loyalty_test_passed = False   # 是否通过忠心测试
        self.ling_denounced = False        # 是否揪斗了凌暮雪
        self.ling_dead = False             # 凌暮雪是否死亡
        self.teammates_abandoned = False   # 队友是否离弃
        self.days_on_road = 0              # 路上天数
        self.soviet_support_level = 0      # 苏军支援等级

    def can_unlock(self, rebel_relation, pla_strength, soviet_pressure):
        """检查是否解锁北京造反派分支"""
        return (
            rebel_relation >= 70 and
            pla_strength < 20 and
            soviet_pressure < 30
        )

    def trigger_loyalty_test(self, game) -> dict:
        """触发忠心测试
        返回：{must_denounce: bool, consequence_if_refuse: str}
        """
        return {
            'must_denounce': True,
            'consequence_if_refuse': '玩家死亡（造反派处决）',
            'consequence_if_accept': '凌暮雪自尽，队友离弃'
        }

    def apply_denouncement(self, game):
        """应用揪斗凌暮雪的后果"""
        self.ling_denounced = True
        self.ling_dead = True  # 凌暮雪自尽
        self.teammates_abandoned = True  # 队友离弃

        print("\n" + "=" * 56)
        print("【表忠心大会】")
        print("=" * 56)
        print("你站在台上，凌暮雪被押到台前。")
        print("造反派头目说：'揪斗她，证明你的忠诚。'")
        print()
        print("你：'凌暮雪……她是反动学术权威的女儿……'")
        print()
        print("凌暮雪看着你，眼里没有愤怒，只有失望。")
        print("她说：'……学长，我没想到你会这样。'")
        print()
        print("当晚，凌暮雪在囚禁中自尽。")
        print("所有非苏方背景的队友离你而去。")
        print()
        print("你活下来了。但你失去了一切。")
        print("=" * 56)

    def advance_day(self):
        """推进路上天数"""
        self.days_on_road += 1

    def check_teammate_abandonment(self, game):
        """检查队友是否离弃"""
        if self.ling_denounced and not self.teammates_abandoned:
            self.teammates_abandoned = True
            print("\n你的队友们看着你，眼里充满失望。")
            print("他们一个接一个地离开。")
            print("最后只剩下苏方背景的队友。")

    def add_soviet_support(self, level: int = 1):
        """增加苏军支援等级"""
        self.soviet_support_level += level
        print(f"苏军支援等级提升：{self.soviet_support_level}")

    def get_combat_modifier(self) -> float:
        """获取战斗修正（苏军支援使战斗更简单）"""
        # 苏军支援降低敌人战力
        return 1.0 - (self.soviet_support_level * 0.15)
