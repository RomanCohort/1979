#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""平壤分支状态管理

负责平壤路线的专属状态、事件触发和伤害计算。
"""


class PyongyangBranch:
    """平壤分支状态"""

    def __init__(self):
        self.supplies_protected = 0  # 保护的补给物资数量
        self.supplies_total = 5      # 总补给任务数
        self.bombing_avoided = 0     # 成功规避的战略轰炸次数
        self.missile_avoided = 0     # 成功规避的导弹次数
        self.bombing_hit = 0         # 被战略轰炸击中次数
        self.missile_hit = 0         # 被导弹击中次数
        self.ling_kidnapped = False   # 凌暮雪是否被绑架
        self.ling_rescued = False    # 凌暮雪是否被营救

    def can_unlock(self, ling_trust, korea_relation, harbin_escaped):
        """检查是否解锁平壤分支"""
        return (
            harbin_escaped and
            korea_relation >= 65 and
            ling_trust >= 70
        )

    def check_bombing(self, player) -> bool:
        """检查是否能规避战略轰炸
        需要 military_skill >= 60 侦察 + radio_skill >= 70 破解
        返回 True 表示成功规避
        """
        military = getattr(player, 'military_skill', 0)
        radio = getattr(player, 'radio_skill', 0)

        if military >= 60 and radio >= 70:
            return True
        return False

    def check_missile(self, player) -> bool:
        """检查是否能规避导弹
        同战略轰炸要求
        """
        return self.check_bombing(player)

    def apply_bombing_damage(self, game, avoided: bool):
        """应用战略轰炸伤害"""
        if avoided:
            self.bombing_avoided += 1
            print("你成功侦察到轰炸机群，提前规避！")
        else:
            self.bombing_hit += 1
            print("苏军战略轰炸！补给车队遭受重大损失！")
            game.vehicle.hull -= 0.40  # 车损40%
            game.player.take_damage(20, kind='轰炸弹片')

    def apply_missile_damage(self, game, avoided: bool):
        """应用导弹伤害"""
        if avoided:
            self.missile_avoided += 1
            print("你破解了导弹制导信号，成功规避！")
        else:
            self.missile_hit += 1
            print("红海军导弹来袭！补给车队被击中！")
            game.vehicle.hull -= 0.50  # 车损50%
            game.player.take_damage(30, kind='导弹爆炸')
