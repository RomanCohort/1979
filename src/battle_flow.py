# -*- coding: utf-8 -*-
"""BattleFlow - 战斗流程入口

把 Combat 类包装成 demo.py 能调用的交互式战斗系统。
"""

from typing import List, Dict, Optional
import random
from src.combat import Combat
from src.player import Player
from src.lingmuxue import Lingmuxue
from src.weapons import WEAPON_CATALOG, type56_half
from src.dialogue_bridge import DialogueBridge
from src.airstrike import AirstrikeManager


class BattleFlow:
    """战斗流程控制器"""

    def __init__(self, player: Player, ling: Lingmuxue, enemies: List, terrain: Dict, bridge=None):
        self.player = player
        self.ling = ling
        self.enemies = enemies
        self.terrain = terrain
        self.combat = Combat(player, ling, enemies, terrain)
        self.battle_log = []
        self.bridge = bridge or DialogueBridge()
        self.airstrike = AirstrikeManager(active=False)
        self.battle_state = {}

    def activate_airstrike(self):
        """沈阳→长春段战斗时调用，激活空袭机制"""
        self.airstrike.activate()

    def start_battle(self) -> Dict:
        """启动战斗，返回战斗结果"""
        # 战斗开始 HUD
        start_msg = self.combat.start()
        self.battle_log.append(start_msg)
        print(start_msg)

        # 主战斗循环
        while True:
            # 玩家回合
            result = self._player_turn()
            if result == 'flee':
                battle_result = self.combat.post_battle('flee')
                self._show_battle_summary('flee', battle_result)
                return battle_result

            # 检查胜负
            result = self.combat.check_victory()
            if result != 'continue':
                break

            # 回合结束结算
            events = self.combat.end_of_turn()
            for event in events:
                print(event)
                self.battle_log.append(event)

            # 空袭预警（沈阳→长春段）
            if self.airstrike.roll_warning():
                print("\n" + self.airstrike.status_line())
                print("⚠ 天空传来轰鸣——空袭预警！")

            # 敌人回合
            self._enemy_turn()

            # 再次检查胜负
            result = self.combat.check_victory()
            if result != 'continue':
                break

            self.combat.turn += 1

        # 战斗结算
        battle_result = self.combat.post_battle(result)
        self._show_battle_summary(result, battle_result)
        return battle_result

    def run_auto(self) -> Dict:
        """自动战斗模式（无交互，自动决策 + bridge 对话）"""
        # 战斗开始 HUD
        start_msg = self.combat.start()
        self.battle_log.append(start_msg)
        print(start_msg)

        # 主战斗循环
        while True:
            # 玩家自动阶段
            result = self._auto_player_phase()
            if result == 'flee':
                battle_result = self.combat.post_battle('flee')
                self._show_battle_summary('flee', battle_result)
                return battle_result

            # 检查胜负
            result = self.combat.check_victory()
            if result != 'continue':
                break

            # 回合结束结算
            events = self.combat.end_of_turn()
            for event in events:
                print(event)
                self.battle_log.append(event)

            # 空袭预警（沈阳→长春段）
            if self.airstrike.roll_warning():
                print("\n" + self.airstrike.status_line())
                print("⚠ 天空传来轰鸣——空袭预警！")

            # 敌人自动阶段
            self._auto_enemy_phase()

            # 再次检查胜负
            result = self.combat.check_victory()
            if result != 'continue':
                break

            self.combat.turn += 1

        # 战斗结算
        battle_result = self.combat.post_battle(result)
        self._show_battle_summary(result, battle_result)
        return battle_result

    def _player_turn(self):
        """玩家回合"""
        # 重置 AP
        self.player.ap = 3
        self.ling.ap = 3

        print(f"\n=== 第{self.combat.turn}回合 - 玩家阶段 ===")
        print(self.combat.battle_hud())

        # 玩家行动循环（直到 AP 用完）
        while self.player.ap > 0 or self.ling.ap > 0:
            # 显示当前可用行动
            print("\n可用行动：")
            print("  [shoot] 射击 (2AP) - 需要目标")
            print("  [aim] 瞄准 (1AP) - 需要目标")
            print("  [move] 移动 (1AP)")
            print("  [reload] 换弹 (1AP)")
            print("  [cover] 掩体 (1AP)")
            print("  [heal] 治疗 (2AP) - 需要目标")
            print("  [negotiate] 谈判 (1AP) - 仅对活着的敌人")
            if self.airstrike.warning:
                print("  [flee] 撤离战场（趁空袭预警窗口）- 3AP")
            else:
                print("  [flee] 逃跑 (3AP)")
            print("  [end] 结束回合")

            action = input("\n选择行动: ").strip().lower()

            if action == 'end':
                break

            # 空袭撤离：趁预警窗口撤离战场
            if action == 'flee' and self.airstrike.warning:
                self.airstrike.apply_enemy_retreat_pressure(self.combat)
                print("\n你趁空袭预警窗口撤离战场，敌军士气大乱放弃追击。")
                return 'flee'

            # 选择行动者
            actor = self._select_actor()
            if not actor:
                continue

            # 执行行动
            self._execute_player_action(actor, action)

    def _select_actor(self):
        """选择行动者"""
        actors = []
        if self.player.hp > 0 and self.player.ap > 0:
            actors.append(('player', self.player))
        if self.ling.hp > 0 and self.ling.ap > 0:
            actors.append(('ling', self.ling))

        if not actors:
            return None

        if len(actors) == 1:
            return actors[0][1]

        print("\n选择行动者：")
        for key, actor in actors:
            print(f"  [{key}] {actor.name} (AP: {actor.ap})")

        choice = input("选择: ").strip().lower()
        return next((actor for key, actor in actors if key == choice), None)

    def _execute_player_action(self, actor, action: str):
        """执行玩家行动"""
        kwargs = {}

        # 需要目标的行动
        if action in ['shoot', 'aim', 'heal']:
            target = self._select_target(action)
            if not target:
                print("未选择目标")
                return
            kwargs['target'] = target

        # 特殊参数
        if action == 'shoot':
            kwargs['weapon'] = self._get_weapon(actor)
            kwargs['body_part'] = self._select_body_part()
        elif action == 'cover':
            kwargs['cover_type'] = self._select_cover()
        elif action == 'heal':
            kwargs['amount'] = 20
        elif action == 'negotiate':
            enemy = self._select_negotiate_target()
            if enemy:
                kwargs['enemy'] = enemy
                kwargs['trust'] = self.ling.trust
                kwargs['language_level'] = 0  # TODO: 接入凌暮雪的语言能力

        # 执行行动
        result = self.combat.execute_action(actor, action, **kwargs)

        # 战斗对话触发
        self._maybe_trigger_battle_dialogue(actor, action, result)

        print(f"\n{result}")
        self.battle_log.append(str(result))

    def _select_target(self, action: str):
        """选择目标"""
        if action == 'heal':
            # 治疗只能选友方
            targets = []
            if self.player.hp > 0:
                targets.append(('player', self.player))
            if self.ling.hp > 0:
                targets.append(('ling', self.ling))
        else:
            # 射击/瞄准选敌人
            targets = [(f'enemy{i}', e) for i, e in enumerate(self.enemies) if e.alive]

        if not targets:
            print("没有可用目标")
            return None

        print("\n选择目标：")
        for key, target in targets:
            print(f"  [{key}] {target.name} (HP: {target.hp})")

        choice = input("选择: ").strip()
        return next((target for key, target in targets if key == choice), None)

    def _get_weapon(self, actor) -> object:
        """获取真实武器（基于 actor 持有）"""
        # TODO: demo.py 应该在这里传入武器列表
        # 这里先 fallback 到 56半
        return type56_half

    def _select_body_part(self):
        """选择射击部位"""
        print("\n射击部位：")
        print("  [head] 头部 (伤害×2.5)")
        print("  [torso] 躯干 (伤害×1.2)")
        print("  [limbs] 四肢 (伤害×0.6)")
        choice = input("选择: ").strip().lower()
        return choice if choice in ['head', 'torso', 'limbs'] else 'torso'

    def _select_cover(self):
        """选择掩体"""
        print("\n掩体类型：")
        print("  [tree] 树木")
        print("  [rock] 岩石")
        print("  [wall] 墙壁")
        print("  [vehicle] 车辆")
        choice = input("选择: ").strip().lower()
        return choice if choice in ['tree', 'rock', 'wall', 'vehicle'] else 'none'

    def _select_negotiate_target(self):
        """选择谈判目标"""
        targets = [(f'enemy{i}', e) for i, e in enumerate(self.enemies)
                   if e.alive and not e.surrendered]

        if not targets:
            print("没有可谈判的目标")
            return None

        print("\n选择谈判目标：")
        for key, target in targets:
            print(f"  [{key}] {target.name} (HP: {target.hp})")

        choice = input("选择: ").strip()
        return next((target for key, target in targets if key == choice), None)

    def _enemy_turn(self):
        """敌人回合"""
        print(f"\n=== 第{self.combat.turn}回合 - 敌人阶段 ===")

        # 空袭扫射：上回合触发的预警在本回合执行
        if self.airstrike.strike_pending:
            strike_result = self.airstrike.execute_strike(self.combat)
            print(f"空袭扫射！玩家受{strike_result['player_dmg']}伤害，凌暮雪受{strike_result['ling_dmg']}伤害")
            if strike_result['enemies_killed']:
                print(f"苏军外敌军被扫射：{', '.join(strike_result['enemies_killed'])}")
            self.airstrike.consume_warning()

        for enemy in self.enemies:
            if not enemy.alive or enemy.surrendered:
                continue

            # 敌人 AI 决策
            action = enemy.ai_behavior({})
            print(f"\n{enemy.name} 选择: {action}")

            # 执行敌人行动
            if action == 'shoot':
                target = self.player if random.random() < 0.5 else self.ling
                if target.hp <= 0:
                    target = self.ling if target == self.player else self.player
                if target.hp > 0:
                    weapon = self._get_enemy_weapon(enemy)
                    result = self.combat.execute_action(enemy, 'shoot', target=target, weapon=weapon)

                    # 敌人开火 → trigger ling dialogue
                    self._maybe_trigger_firing_dialogue(enemy, target)

                    print(result)

            elif action == 'aim':
                target = self.player if random.random() < 0.5 else self.ling
                self.combat.execute_action(enemy, 'aim', target=target)

            elif action == 'cover':
                self.combat.execute_action(enemy, 'cover', cover_type='rock')

            elif action == 'flee':
                result = self.combat.execute_action(enemy, 'flee')
                print(result)

    def _auto_player_phase(self):
        """玩家自动决策阶段"""
        # 重置 AP
        self.player.ap = 3
        self.ling.ap = 3

        print(f"\n=== 第{self.combat.turn}回合 - 玩家阶段 (自动) ===")
        print(self.combat.battle_hud())

        # 空袭来了就跑
        if self.airstrike.warning:
            print("\n空袭预警！自动决策优先撤离战场。")
            self.airstrike.apply_enemy_retreat_pressure(self.combat)
            return 'flee'

        # 自动决策循环（直至 AP 用完或战斗结束）
        while self.player.ap > 0 or self.ling.ap > 0:
            # 投降判定（player.hp <= 30）
            if self.player.hp <= 30:
                print("\n你决定投降...")
                self.combat.execute_action(self.player, 'negotiate', enemy=self._select_negotiate_target(), trust=self.ling.trust, language_level=0)
                break

            # 玩家回合逻辑
            if self.player.ap >= 2 and self.ling.hp > 0:
                # 寻找活着的敌人
                target = None
                for enemy in self.enemies:
                    if enemy.alive and not enemy.surrendered:
                        target = enemy
                        break

                if target:
                    weapon = self._get_weapon(self.player)
                    body_part = 'torso' if random.random() < 0.5 else 'head'

                    result = self.combat.execute_action(self.player, 'shoot', target=target,
                                                        weapon=weapon, body_part=body_part)
                    print(f"玩家射击 {target.name}: {result}")
                else:
                    print("没有目标可射击")
                    break

                # 检查玩家是否还活着
                if self.player.hp <= 0:
                    break

            # 凌暮雪回合逻辑
            if self.ling.ap >= 2 and self.ling.hp > 0:
                target = None
                for enemy in self.enemies:
                    if enemy.alive and not enemy.surrendered:
                        target = enemy
                        break

                if target:
                    weapon = self._get_weapon(self.ling)  # 目前都是56半
                    result = self.combat.execute_action(self.ling, 'shoot', target=target,
                                                        weapon=weapon, body_part='torso')
                    print(f"凌暮雪射击 {target.name}: {result}")
                else:
                    print("没有目标可射击")
                    break

            # 每回合结算（移动一步）
            if self.player.ap >= 1:
                self.combat.execute_action(self.player, 'move', distance=1)
                print("你向前移动了一格")

            # AP/HP 不足以继续
            if (self.player.ap < 2 and self.ling.ap < 2) or (self.player.hp <= 10 or self.ling.hp <= 10):
                break

    def _auto_enemy_phase(self):
        """敌人自动阶段（复用 _enemy_turn）"""
        self._enemy_turn()

    def _get_enemy_weapon(self, enemy):
        """获取敌人武器（简化版）"""
        class EnemyWeapon:
            def __init__(self):
                self.accuracy = 0.6
                self.damage = 12
                self.current_distance = 50
        return EnemyWeapon()

    def _show_battle_summary(self, result: str, battle_result: Dict):
        """显示战斗总结"""
        print("\n" + "=" * 50)
        if result == 'victory':
            print("战斗胜利！")
            print(f"战利品: {battle_result['loot']}")
            print(f"俘虏: {len(battle_result['prisoners'])}人")
        else:
            print("战斗失败...")
        print(f"总回合数: {battle_result['turns_taken']}")
        print("=" * 50)

        # 胜利/失败时刻触发 ling 对话
        self._maybe_trigger_outcome_dialogue(result)

    # ---------- 战斗对话触发（bridge 调用） ----------
    def _maybe_trigger_firing_dialogue(self, attacker, target):
        """敌人开火 → trigger ling dialogue（如果 ling alive）"""
        target_name = target.name
        if not self.bridge:
            return

        if attacker.type in ('现役解放军', '民兵', '流民', '土匪', '罪犯', '特务', '苏军', '野兽'):
            context = {
                'battle_phase': 'enemy_shoot',
                'actor_type': attacker.type,
                'target_name': target_name,
                'turn': self.combat.turn,
            }
            reply = self.bridge.talk("你害怕吗", context=context)
            if reply:
                print(f"\n凌暮雪: {reply}")

    def _maybe_trigger_outcome_dialogue(self, result: str):
        """战斗结束 → trigger ling dialogue（胜利/失败/投降）"""
        if not self.bridge:
            return

        if result == 'victory':
            context = {'battle_phase': 'victory', 'turn': self.combat.turn}
            reply = self.bridge.talk("我们打赢了", context=context)
            if reply:
                print(f"\n凌暮雪: {reply}")
        elif result == 'defeat':
            context = {'battle_phase': 'defeat', 'turn': self.combat.turn}
            reply = self.bridge.talk("我们输了，怎么办", context=context)
            if reply:
                print(f"\n凌暮雪: {reply}")

    def _maybe_trigger_battle_dialogue(self, actor, action: str, result: Dict):
        """行动执行后 → trigger ling dialogue"""
        if not self.bridge:
            return

        # 玩家受伤
        if actor.id == 'player' and result.get('hit') and result.get('damage', 0) > 0:
            if self.player.hp > 40:  # 只是轻微受伤
                return  # skip to avoid spam

            context = {
                'battle_phase': 'player_hurt',
                'damage': result['damage'],
                'hp_ratio': self.player.hp / self.player.max_hp,
                'turn': self.combat.turn,
            }
            reply = self.bridge.talk("你受伤了", context=context)
            if reply:
                print(f"\n凌暮雪: {reply}")

        # 凌暮雪受伤（从 result 里推断，因为 execute_action 未返回是否 hit）
        if actor.id == 'lingmuxue' or result.get('actor') == 'lingmuxue':
            target_name = result.get('target', 'enemy').name
            context = {
                'battle_phase': 'ally_wounded',
                'target_name': target_name,
                'turn': self.combat.turn,
            }
            reply = self.bridge.talk(target_name + "被打了", context=context)
            if reply:
                print(f"\n凌暮雪: {reply}")
