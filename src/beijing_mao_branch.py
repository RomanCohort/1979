#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""南下北京·毛派分支状态管理

最"殉道"的分支——玩家和凌暮雪南下北京，知道可能面临受审/死亡，
但凌暮雪选择'就算是受审，我也要和你一起死'。

解锁条件：
- 哈尔滨造反派被肃清（rebel_territory < 20 in HarbinState）
- 总参二局任务完成（china agent relation >= 70）
- 触发"发现造反派阴谋"事件
- 亲密度 >= 80（最高要求）
- 信任度 >= 80（最高要求）

路线：哈尔滨 → 沈阳 → 天津 → 北京（约 1200km）

主要敌人：
- 造反派伏击小队
- 造反派绑架凌暮雪的尝试
- 常规路敌（土匪、苏军侦察等）
"""


class BeijingMaoBranch:
    """南下北京·毛派分支状态"""

    def __init__(self):
        self.conspiracy_evidence = 0      # 阴谋证据数量
        self.kidnap_attempts = 0          # 绑架尝试次数
        self.kidnap_prevented = 0         # 成功阻止的绑架次数
        self.kidnap_success = 0           # 绑架成功次数（凌暮雪被掳走）
        self.days_on_road = 0             # 路上天数

    def can_unlock(self, harbin_rebel_territory, china_relation, ling_trust, ling_intimacy, conspiracy_discovered):
        """检查是否解锁北京毛派分支"""
        return (
            harbin_rebel_territory < 20 and
            china_relation >= 70 and
            ling_trust >= 80 and
            ling_intimacy >= 80 and
            conspiracy_discovered
        )

    def check_kidnap_attempt(self, game) -> bool:
        """检查是否有绑架尝试
        每2天有40%概率发生绑架尝试
        """
        import random
        if self.days_on_road % 2 == 0:
            return random.random() < 0.40
        return False

    def apply_kidnap_attempt(self, game, prevented: bool):
        """应用绑架尝试后果"""
        self.kidnap_attempts += 1
        if prevented:
            self.kidnap_prevented += 1
            print("造反派试图绑架凌暮雪，但你成功阻止了！")
            print("凌暮雪：'……谢谢你。'")
        else:
            self.kidnap_success += 1
            print("造反派成功绑架了凌暮雪！你必须去营救！")
            # 触发营救任务

    def add_conspiracy_evidence(self):
        """添加阴谋证据"""
        self.conspiracy_evidence += 1
        print(f"你发现了造反派阴谋的新证据。（{self.conspiracy_evidence} 份）")

    def advance_day(self):
        """推进路上天数"""
        self.days_on_road += 1
