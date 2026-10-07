# -*- coding: utf-8 -*-
"""AirstrikeManager - 空袭环境机制（沈阳→长春段）

空中单位 Su-25/Mi-24 只作为事件和环境，不做敌人类。
制空权丢失后，地面战斗中随机出现空袭预警，玩家可趁预警窗口撤离。
空袭对除苏军外所有单位致命攻击；苏军单位（enemy.type 含'苏军'）免疫。
"""
import random


class AirstrikeManager:
    def __init__(self, active: bool = False):
        self.active = active            # 制空权丢失后激活
        self.warning = False            # 本回合是否触发轰鸣预警
        self.strike_pending = False     # 下一回合是否执行扫射

    def activate(self):
        """制空权丢失时调用"""
        self.active = True

    def roll_warning(self) -> bool:
        """每回合结算后调用。active 时 25% 概率触发轰鸣预警。
        预警后下一回合执行扫射。返回是否触发预警。"""
        if not self.active:
            return False
        self.warning = random.random() < 0.25
        self.strike_pending = self.warning
        return self.warning

    def consume_warning(self):
        """玩家本回合看到预警后调用，清除 warning 标志（strike_pending 保留）"""
        self.warning = False

    def execute_strike(self, combat) -> dict:
        """执行空袭扫射。对除苏军外所有单位致命攻击。

        Args:
            combat: Combat 实例，访问 combat.allies 和 combat.enemies
        Returns:
            dict: {player_dmg, ling_dmg, enemies_killed: [names], soviet_immune: [names]}
        """
        player_dmg = random.randint(60, 90)
        ling_dmg = random.randint(60, 90)

        # 玩家和凌暮雪受伤害
        if len(combat.allies) >= 1:
            combat.allies[0].hp -= player_dmg
        if len(combat.allies) >= 2:
            combat.allies[1].hp -= ling_dmg

        enemies_killed = []
        soviet_immune = []

        for enemy in combat.enemies:
            # 跳过已死亡的敌人
            if hasattr(enemy, 'alive') and not enemy.alive:
                continue
            if hasattr(enemy, 'hp') and enemy.hp <= 0:
                continue

            enemy_type = getattr(enemy, 'type', '')
            enemy_name = getattr(enemy, 'name', str(enemy))

            if '苏军' in enemy_type:
                soviet_immune.append(enemy_name)
            else:
                enemies_killed.append(enemy_name)
                enemy.hp = 0
                # Enemy.alive 是普通属性可写，但要 try/except 保护
                try:
                    if hasattr(enemy, 'alive'):
                        enemy.alive = False
                except Exception:
                    pass

        self.strike_pending = False

        return {
            'player_dmg': player_dmg,
            'ling_dmg': ling_dmg,
            'enemies_killed': enemies_killed,
            'soviet_immune': soviet_immune,
        }

    def apply_enemy_retreat_pressure(self, combat):
        """空袭预警时调用：敌人因空袭威胁撤退意愿提高。
        遍历活着的非苏军敌人，morale 大幅下降（-30），促使它们逃跑/投降。
        苏军单位不受影响（他们有空中支援）。
        """
        for enemy in combat.enemies:
            if not hasattr(enemy, 'alive') or not enemy.alive:
                continue
            if hasattr(enemy, 'hp') and enemy.hp <= 0:
                continue

            enemy_type = getattr(enemy, 'type', '')
            if '苏军' not in enemy_type:
                if hasattr(enemy, 'morale'):
                    enemy.morale = max(0, enemy.morale - 30)

    def status_line(self) -> str:
        """返回当前空袭状态行，供战斗 HUD 显示"""
        if not self.active:
            return ""
        parts = ["〔空袭威胁:激活〕"]
        if self.warning:
            parts.append("⚠天空传来轰鸣——空袭预警！")
        elif self.strike_pending:
            parts.append("⚠下回合空袭扫射！")
        return " ".join(parts) if len(parts) > 1 else parts[0]
