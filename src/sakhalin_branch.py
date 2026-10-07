# -*- coding: utf-8 -*-
"""Sakhalin Branch - 库页岛分支状态

库页岛路线（西伯利亚 -> 渡海 -> 库页岛）的分支状态管理。
解锁条件：亲密度 >= 70 + 信任度 >= 40 + 日本/CIA关系 >= 65
"""


class SakhalinBranch:
    """库页岛分支状态"""

    def __init__(self):
        self.sea_crossing_progress = 0      # 渡海进度 0-100
        self.sea_crossing_complete = False  # 是否完成渡海
        self.storm_survived = 0             # 成功抵御的暴风雪次数
        self.storm_hit = 0                  # 被暴风雪击中次数
        self.patrol_avoided = 0             # 成功规避的巡逻次数
        self.patrol_encountered = 0         # 遭遇的巡逻次数
        self.support_count = 0              # 互相支持次数

    def can_unlock(self, ling_intimacy, ling_trust, japan_relation, cia_relation):
        """检查是否解锁库页岛分支
        要求：亲密度高（>=70）+ 信任度一般（>=40）+ 日本或CIA关系达标
        """
        nato_unlocked = japan_relation >= 65 or cia_relation >= 65
        return (
            nato_unlocked and
            ling_intimacy >= 70 and
            ling_trust >= 40
        )

    def check_storm_survival(self, game) -> bool:
        """检查是否能抵御暴风雪
        需要 vehicle.hull > 0.5 且燃油足够
        """
        return game.vehicle.hull > 0.5 and game.vehicle.fuel > 20

    def apply_storm_damage(self, game, survived: bool):
        """应用暴风雪伤害"""
        if survived:
            self.storm_survived += 1
            print("你们成功抵御了暴风雪！")
        else:
            self.storm_hit += 1
            print("暴风雪来袭！船体受损！")
            game.vehicle.hull -= 0.30
            game.player.take_damage(15, kind='严寒')
            game.ling.take_damage(10, kind='严寒')

    def check_patrol_avoid(self, player) -> bool:
        """检查是否能规避巡逻
        需要 speech_skill >= 50（谈判）或 military_skill >= 60（潜行）
        """
        speech = getattr(player, 'speech_skill', 0)
        military = getattr(player, 'military_skill', 0)
        return speech >= 50 or military >= 60

    def apply_patrol_consequence(self, game, avoided: bool):
        """应用巡逻遭遇后果"""
        if avoided:
            self.patrol_avoided += 1
            print("你成功规避了苏联巡逻队。")
        else:
            self.patrol_encountered += 1
            print("苏联边防军发现了你们！")
            # 可能触发战斗或谈判

    def apply_sea_crossing_morale_loss(self, game):
        """渡海期间每回合精神消耗"""
        import random
        # 基础消耗
        player_loss = random.randint(5, 10)
        ling_loss = random.randint(5, 10)

        # 亲密度影响消耗
        intimacy = getattr(game.ling, 'intimacy', 0)
        if intimacy > 70:
            # 高亲密度减少消耗
            player_loss = max(3, player_loss - 3)
            ling_loss = max(3, ling_loss - 3)

        game.player.morale = max(0, game.player.morale - player_loss)
        game.ling.morale = max(0, game.ling.morale - ling_loss)

        print(f"渡海艰难：你失去 {player_loss} 精神值，凌暮雪失去 {ling_loss} 精神值")
        print(f"当前状态：你 {game.player.morale}/100，凌暮雪 {game.ling.morale}/100")

        # 检查崩溃
        if game.player.morale <= 0:
            return False, "你精神崩溃了，无法继续航行。"
        if game.ling.morale <= 0:
            return False, "凌暮雪精神崩溃了，她再也撑不下去了。"

        return True, None

    def player_support_ling(self, game) -> bool:
        """玩家主动支持凌暮雪"""
        speech = getattr(game.player, 'speech_skill', 0)
        military = getattr(game.player, 'military_skill', 0)

        # 需要口才或军事技能
        if speech < 50 and military < 60:
            print("你的口才和军事技能都不足以有效安慰凌暮雪。")
            return False

        import random
        success_chance = 0.5
        if speech >= 50:
            success_chance += 0.2
        if military >= 60:
            success_chance += 0.1

        if random.random() < success_chance:
            # 成功安慰
            restore = random.randint(10, 20)
            game.ling.morale = min(100, game.ling.morale + restore)
            print(f"你成功安慰了凌暮雪，恢复了 {restore} 点精神值。")
            print(f"凌暮雪看着你：'……谢谢你。有你在，我能撑下去。'")
            self.support_count += 1
            return True
        else:
            print("你试图安慰凌暮雪，但没能让她振作起来。")
            return False

    def ling_auto_support(self, game):
        """凌暮雪自动支持玩家（基于亲密度）"""
        intimacy = getattr(game.ling, 'intimacy', 0)

        # 亲密度 >= 60 时会自动支持
        if intimacy >= 60:
            import random
            restore = random.randint(8, 15)
            game.player.morale = min(100, game.player.morale + restore)
            print(f"凌暮雪握住你的手，你感到一阵温暖，恢复了 {restore} 点精神值。")
            if random.random() < 0.3:
                print(f"凌暮雪：'……学长，我们一定能到。我相信你。'")
            self.support_count += 1
