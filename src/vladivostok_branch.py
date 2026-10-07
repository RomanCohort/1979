# -*- coding: utf-8 -*-
"""Vladivostok Branch - 海参崴分支状态管理

最残酷的分支——信任崩塌，队友叛变，从安全区变成猎场。

解锁条件：
- KGB任务完成（soviet 关系 >= 65）
- 解放军关系不能太好（china 关系 < 40）
- 信任度要求最低（ling.trust >= 20）
- 亲密度要求最低（ling.intimacy >= 30）

阶段：
1. 安全期（Day 1-7）：无苏军威胁，可以休整
2. 追捕期（Day 8+）：解放军发现你的身份，开始全面追杀

敌人：
- 解放军游击小队（伏击）
- 解放军骑兵（追击）
- 炮击覆盖（环境灾害）
- 叛变队友（之前有解放军背景的队友归队，反过来打你）
"""


class VladivostokBranch:
    """海参崴分支状态"""

    def __init__(self):
        self.day_in_safe_zone = 0      # 安全期天数
        self.hunt_started = False       # 是否开始追捕
        self.hunt_intensity = 0         # 追捕强度 0-100
        self.teammates_defected = 0     # 叛变队友数量
        self.ambush_survived = 0        # 成功逃脱的伏击次数
        self.ambush_caught = 0          # 被伏击击中次数

    def can_unlock(self, soviet_relation, china_relation, ling_trust, ling_intimacy):
        """检查是否解锁海参崴分支

        Args:
            soviet_relation: KGB关系 (0-100)
            china_relation: 解放军关系 (0-100)
            ling_trust: 凌暮雪信任度 (0-100)
            ling_intimacy: 凌暮雪亲密度 (0-100)

        Returns:
            bool: 是否满足解锁条件
        """
        return (
            soviet_relation >= 65 and
            china_relation < 40 and
            ling_trust >= 20 and
            ling_intimacy >= 30
        )

    def advance_safe_zone(self):
        """推进安全期

        每天调用一次。第7天后自动触发追捕开始。
        """
        self.day_in_safe_zone += 1
        if self.day_in_safe_zone >= 7 and not self.hunt_started:
            self.hunt_started = True
            self.hunt_intensity = 20
            print("\n⚠ 解放军发现了你的身份。追捕开始！")

    def increase_hunt_intensity(self):
        """增加追捕强度

        每次推进或特定事件后调用，追捕强度随时间上升。
        """
        self.hunt_intensity = min(100, self.hunt_intensity + 10)

    def check_ambush(self, player) -> bool:
        """检查是否能逃脱伏击

        需要 military_skill >= 60（侦察/潜行能力）

        Args:
            player: 玩家对象，需有 military_skill 属性

        Returns:
            bool: True 表示成功逃脱，False 表示被击中
        """
        military = getattr(player, 'military_skill', 0)
        return military >= 60

    def apply_ambush_consequence(self, game, escaped: bool):
        """应用伏击后果

        Args:
            game: 游戏实例，用于访问 player 和 vehicle
            escaped: 是否成功逃脱
        """
        if escaped:
            self.ambush_survived += 1
            print("你成功逃脱了解放军的伏击！")
        else:
            self.ambush_caught += 1
            print("解放军伏击！你被击中了！")
            game.player.take_damage(25, kind='游击队射击')
            game.vehicle.hull -= 0.20

    def check_teammate_defection(self, game):
        """检查队友叛变

        追捕开始后，如果有解放军背景的队友，30%概率叛变。
        叛变会增加追捕强度。

        Args:
            game: 游戏实例
        """
        if self.hunt_started and self.teammates_defected == 0:
            import random
            if random.random() < 0.3:  # 30% 概率
                self.teammates_defected += 1
                print("\n⚠ 你的队友叛变了！他归队解放军，现在反过来追捕你。")
                self.hunt_intensity += 20
