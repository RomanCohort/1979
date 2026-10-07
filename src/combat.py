"""
战斗主逻辑 - 回合制3AP系统
"""
import random
from typing import List, Dict, Optional, Tuple


class EnemyMorale:
    """敌人士气系统"""
    INITIAL_MORALE = {
        '流民': 40, '土匪': 50, '苏军残部': 70,
        '解放军残部': 80, '特务': 60, '野兽': 999
    }

    def __init__(self):
        self.morale_levels = {}  # enemy_id -> current_morale

    def tick_morale(self, enemy, events: List[str]) -> int:
        """每回合更新士气，返回变化值"""
        if enemy.type == '野兽':
            return 0

        change = 0
        base_morale = self.INITIAL_MORALE.get(enemy.type, 50)

        for event in events:
            if event.startswith('ally_killed'):
                change -= 15
            elif event.startswith('ally_wounded'):
                change -= 10
            elif event.startswith('ally_hit'):
                change -= 5
            elif event.startswith('player_show_heavy_weapon'):
                change -= 20
            elif event.startswith('player_shout_surrender'):
                enemy_type = event.split(':')[1] if ':' in event else None
                shout_effects = {
                    '流民': -10, '土匪': -10, '苏军残部': -5,
                    '解放军残部': -10, '特务': 0
                }
                change += shout_effects.get(enemy_type, -5)
            elif event == 'ally_fled':
                change -= 10
            elif event == 'bad_weather':
                change -= 5
            elif event == 'player_advantage':
                change -= 8
            elif event == 'player_killed_prisoner':
                change += 20  # 残忍名声反效果

        current = self.morale_levels.get(enemy.id, base_morale)
        new_morale = max(0, min(100, current + change))
        self.morale_levels[enemy.id] = new_morale
        return change

    def check_flee(self, enemy) -> bool:
        """士气50-30时30%概率逃跑"""
        morale = self.morale_levels.get(enemy.id, getattr(enemy, 'morale', self.INITIAL_MORALE.get(enemy.type, 50)))
        if 30 <= morale < 50:
            return random.random() < 0.3
        return False

    def check_surrender(self, enemy) -> bool:
        """士气30-10时40%投降，<10必降"""
        morale = self.morale_levels.get(enemy.id, getattr(enemy, 'morale', self.INITIAL_MORALE.get(enemy.type, 50)))
        if morale < 10:
            return True
        elif 10 <= morale < 30:
            return random.random() < 0.4
        return False


SHOUT_OPTIONS = {
    'surrender': ('投降不杀！', {'流民': -10, '土匪': -10, '苏军残部': -5, '解放军残部': -10, '特务': 0}, True),
    'chinese': ('我们是中国人！', {'解放军残部': -15}, 'player_is_chinese'),
    'civilians': ('我们也是老百姓！', {'流民': -15, '土匪': -10}, None),
    'russian_disarm': ('Пожалуйста, положите оружие!', {'苏军残部': -20}, 'lingmuxue_russian_lv2'),
    'retreat': ('别打了，我们走！', {'all': -5}, 'expose_retreat_intent'),
}


class Negotiation:
    """谈判系统"""
    BASE_SUCCESS = {
        '流民': 0.50, '土匪': 0.40, '苏军残部': 0.30,
        '解放军残部': 0.60, '特务': 0.20
    }

    def calc_success(self, enemy_type: str, trust: int, language_level: int,
                     identity: str, weapon_state: str, numbers_ratio: float) -> float:
        """谈判成功率计算"""
        rate = self.BASE_SUCCESS.get(enemy_type, 0.30)

        # 信任修正
        rate *= (1 + (trust - 50) / 100)

        # 语言修正
        if language_level >= 2:
            rate *= 1.3

        # 身份修正
        if identity == 'officer_certificate' and enemy_type == '解放军残部':
            rate *= 1.3
        elif identity == 'black_five' and enemy_type == '解放军残部':
            rate *= 0.7

        # 武器状态修正
        weapon_modifiers = {'heavy': 0.7, 'normal': 1.0, 'light': 1.2}
        rate *= weapon_modifiers.get(weapon_state, 1.0)

        # 人数比修正（玩家优势）
        if numbers_ratio > 1.5:
            rate *= 1.2
        elif numbers_ratio < 0.7:
            rate *= 0.8

        return max(0.0, min(1.0, rate))

    def negotiate(self, options: Dict) -> Tuple[bool, str]:
        """执行谈判，返回(成功与否, 结果描述)"""
        enemy_type = options.get('enemy_type', '流民')
        action = options.get('action', 'explain')

        base_rate = self.calc_success(
            enemy_type=enemy_type,
            trust=options.get('trust', 50),
            language_level=options.get('language_level', 0),
            identity=options.get('identity', 'normal'),
            weapon_state=options.get('weapon_state', 'normal'),
            numbers_ratio=options.get('numbers_ratio', 1.0)
        )

        # 行动修正
        if action == 'explain':
            final_rate = base_rate
            desc = '耐心解释来意'
        elif action == 'threaten':
            final_rate = base_rate * 0.6
            desc = '武力威胁'
        elif action == 'bribe':
            final_rate = min(1.0, base_rate * 1.4)
            desc = '给予物资利诱'
        elif action == 'russian_talk':
            if enemy_type == '苏军残部':
                final_rate = min(1.0, base_rate * 1.5)
                desc = '用俄语交涉'
            else:
                final_rate = base_rate * 0.5
                desc = '尝试俄语沟通（对方听不懂）'
        else:
            final_rate = base_rate
            desc = '尝试沟通'

        success = random.random() < final_rate
        result_msg = f"{desc} - {'成功' if success else '失败'}"
        return success, result_msg


class Combat:
    """战斗主类"""

    ACTION_COSTS = {
        'shoot': 2, 'aim': 1, 'move': 1, 'reload': 1, 'cover': 1,
        'heal': 2, 'repair': 2, 'command': 1, 'negotiate': 1, 'flee': 3
    }

    BODY_PART_MODIFIERS = {
        'head': 2.0, 'torso': 1.0, 'limbs': 0.5
    }

    COVER_VALUES = {
        'tree': 0.4, 'rock': 0.5, 'wall': 0.7,
        'vehicle': 0.8, 'sandbag': 0.6, 'none': 0.0
    }

    WEATHER_MODIFIERS = {
        'clear': 1.0, 'snow': 0.9, 'blizzard': 0.7, 'whiteout': 0.5
    }

    STATE_MODIFIERS = {
        'normal': 1.0, 'injured': 0.8, 'fatigue': 0.7, 'hallucination': 0.3
    }

    def __init__(self, player, lingmuxue, enemies, terrain):
        self.turn = 0
        self.allies = [player, lingmuxue]
        self.enemies = enemies
        self.terrain = terrain
        self.log = []
        self.active = False
        self.morale_system = EnemyMorale()
        self.negotiation = Negotiation()

        # 战斗状态
        self.aimed_targets = set()  # 已瞄准的目标ID集合
        self.cover_positions = {}  # entity -> cover_type
        self.weather = terrain.get('weather', 'clear')

    def start(self) -> str:
        """战斗开始，返回初始HUD"""
        self.active = True
        self.turn = 1
        hud = "=== 战斗开始 ===\n"
        hud += f"地形: {self.terrain.get('name', '未知')}\n"
        hud += f"天气: {self.weather}\n"
        hud += f"敌方数量: {len(self.enemies)}\n"
        hud += self.battle_hud()
        self.log.append("战斗开始")
        return hud

    def execute_action(self, actor, action: str, target=None, **kwargs) -> Dict:
        """执行一个行动"""
        ap_cost = self.ACTION_COSTS.get(action, 1)

        if actor.ap < ap_cost:
            return {'success': False, 'reason': 'AP不足'}

        actor.ap -= ap_cost
        result = {'success': True, 'action': action, 'ap_spent': ap_cost}

        if action == 'shoot':
            result.update(self._action_shoot(actor, target, kwargs))
        elif action == 'aim':
            result.update(self._action_aim(actor, target))
        elif action == 'move':
            result.update(self._action_move(actor, kwargs.get('distance', 1)))
        elif action == 'reload':
            result.update(self._action_reload(actor))
        elif action == 'cover':
            result.update(self._action_cover(actor, kwargs.get('cover_type', 'none')))
        elif action == 'heal':
            result.update(self._action_heal(actor, target, kwargs))
        elif action == 'repair':
            result.update(self._action_repair(actor, target, kwargs))
        elif action == 'command':
            result.update(self._action_command(actor, target, kwargs))
        elif action == 'negotiate':
            result.update(self._action_negotiate(actor, kwargs))
        elif action == 'flee':
            result.update(self._action_flee(actor))

        self.log.append(f"{actor.name}执行{action}")
        return result

    def _action_shoot(self, attacker, target, kwargs) -> Dict:
        """射击行动"""
        weapon = kwargs.get('weapon')
        if not weapon:
            return {'hit': False, 'reason': '无武器'}

        hit = self.hit_check(attacker, target, weapon)
        if hit:
            body_part = kwargs.get('body_part', 'torso')
            armor = getattr(target, 'armor', 'none')
            damage = self.damage_calc(weapon, body_part, armor)
            target.hp -= damage
            # HP 归零 → 标记死亡。Enemy.alive 是普通属性可写；
            # Player/Lingmuxue.alive 是派生 property（只读），靠 hp<=0 判定即可。
            if target.hp <= 0:
                target.hp = 0
                try:
                    target.alive = False
                except AttributeError:
                    pass  # 只读 property，跳过
            return {'hit': True, 'damage': damage, 'body_part': body_part}
        return {'hit': False, 'reason': '未命中'}

    def _action_aim(self, actor, target) -> Dict:
        """瞄准行动"""
        if target:
            self.aimed_targets.add(target.id)
            return {'message': f'{actor.name}瞄准了{target.name}'}
        return {'message': f'{actor.name}进入瞄准状态'}

    def _action_move(self, actor, distance: int) -> Dict:
        """移动行动"""
        return {'message': f'{actor.name}移动了{distance}格'}

    def _action_reload(self, actor) -> Dict:
        """换弹行动"""
        return {'message': f'{actor.name}重新装填'}

    def _action_cover(self, actor, cover_type: str) -> Dict:
        """进入掩体"""
        self.cover_positions[actor.id] = cover_type
        return {'message': f'{actor.name}进入{cover_type}掩体'}

    def _action_heal(self, healer, target, kwargs) -> Dict:
        """医疗行动"""
        heal_amount = kwargs.get('amount', 10)
        target.hp = min(getattr(target, 'max_hp', 100), target.hp + heal_amount)
        return {'message': f'{healer.name}治疗了{target.name}，恢复{heal_amount}HP'}

    def _action_repair(self, repairer, vehicle, kwargs) -> Dict:
        """修车行动"""
        repair_amount = kwargs.get('amount', 10)
        vehicle.hp = min(getattr(vehicle, 'max_hp', 100), vehicle.hp + repair_amount)
        return {'message': f'{repairer.name}修理了载具'}

    def _action_command(self, commander, target, kwargs) -> Dict:
        """指挥行动"""
        return {'message': f'{commander.name}指挥{target.name}执行行动'}

    def _action_negotiate(self, actor, kwargs) -> Dict:
        """谈判行动"""
        enemy = kwargs.get('enemy')
        if not enemy:
            return {'success': False, 'reason': '无谈判对象'}

        success, msg = self.negotiation.negotiate({
            'enemy_type': enemy.type,
            'action': kwargs.get('action', 'explain'),
            'trust': kwargs.get('trust', 50),
            'language_level': kwargs.get('language_level', 0),
            'identity': kwargs.get('identity', 'normal'),
            'weapon_state': kwargs.get('weapon_state', 'normal'),
            'numbers_ratio': kwargs.get('numbers_ratio', 1.0)
        })

        if success:
            enemy.surrendered = True
            return {'success': True, 'message': f'谈判成功，{enemy.name}投降'}
        return {'success': False, 'message': msg}

    def _action_flee(self, actor) -> Dict:
        """逃跑行动"""
        # 简化版：50%基础成功率
        success = random.random() < 0.5
        if success:
            return {'success': True, 'message': '成功撤离战场'}
        else:
            damage = random.randint(5, 15)
            actor.hp -= damage
            return {'success': False, 'message': f'逃跑失败，受到{damage}点伤害'}

    def hit_check(self, attacker, target, weapon) -> bool:
        """命中判定"""
        hit_rate = weapon.accuracy if hasattr(weapon, 'accuracy') else 0.7

        # 距离修正
        distance = getattr(weapon, 'current_distance', 50)
        if distance <= 50:
            distance_mod = 1.0
        elif distance <= 100:
            distance_mod = 0.8
        else:
            distance_mod = 0.5

        # 掩体修正
        cover_type = self.cover_positions.get(target.id, 'none')
        cover_mod = self.COVER_VALUES.get(cover_type, 0.0)
        cover_modifier = 1.0 - cover_mod * 0.7  # 全掩体减70%命中

        # 天气修正
        weather_mod = self.WEATHER_MODIFIERS.get(self.weather, 1.0)

        # 状态修正
        state = getattr(attacker, 'state', 'normal')
        state_mod = self.STATE_MODIFIERS.get(state, 1.0)

        # 瞄准修正
        aim_mod = 1.3 if attacker.id in self.aimed_targets else 1.0

        final_rate = hit_rate * distance_mod * cover_modifier * weather_mod * state_mod * aim_mod
        return random.random() < final_rate

    def damage_calc(self, weapon, hit_location: str, armor: str) -> int:
        """伤害计算"""
        base_damage = weapon.damage if hasattr(weapon, 'damage') else 10

        # 部位修正
        location_mod = self.BODY_PART_MODIFIERS.get(hit_location, 1.0)

        # 护甲修正
        armor_modifiers = {'padded_coat': 0.95, 'coat': 0.90, 'vest': 0.70, 'none': 1.0}
        armor_mod = armor_modifiers.get(armor, 1.0)

        damage = int(base_damage * location_mod * armor_mod)
        return max(1, damage)

    def end_of_turn(self) -> List[str]:
        """回合结算"""
        events = []

        # 检查所有敌人状态
        for enemy in self.enemies:
            if not enemy.alive or enemy.surrendered or enemy.fled:
                continue

            # 更新士气
            self.morale_system.tick_morale(enemy, events)

            # 检查逃跑/投降
            if self.morale_system.check_flee(enemy):
                enemy.fled = True
                events.append(f'{enemy.name}逃跑了')
            elif self.morale_system.check_surrender(enemy):
                enemy.surrendered = True
                events.append(f'{enemy.name}投降了')

            # 重置敌人 AP（下一回合）
            enemy.ap = 3

        # 重置瞄准状态
        self.aimed_targets.clear()

        return events

    def check_victory(self) -> str:
        """胜利/失败判定"""
        allies_alive = sum(1 for a in self.allies if a is not None and a.hp > 0)
        enemies_active = sum(1 for e in self.enemies if e.alive and not e.surrendered and not e.fled)

        if allies_alive == 0:
            return 'defeat'
        elif enemies_active == 0:
            return 'victory'
        else:
            return 'continue'

    def battle_hud(self) -> str:
        """返回当前战斗HUD字符串"""
        hud = f"\n--- 第{self.turn}回合 ---\n"

        hud += "【我方】\n"
        for ally in self.allies:
            if ally.hp > 0:
                hud += f"  {ally.name}: HP {ally.hp}/{ally.max_hp}, AP {ally.ap}/3\n"

        hud += "\n【敌方】\n"
        for enemy in self.enemies:
            if enemy.alive and not enemy.surrendered and not enemy.fled:
                status = ''
                if enemy.surrendered:
                    status = '[已投降]'
                elif enemy.fled:
                    status = '[已逃跑]'
                hud += f"  {enemy.name}: HP {enemy.hp}/{enemy.max_hp} {status}\n"

        return hud

    def post_battle(self, result: str) -> Dict:
        """战斗后处理"""
        loot = []
        prisoners = []

        for enemy in self.enemies:
            if enemy.surrendered:
                prisoners.append(enemy)
            elif not enemy.alive:
                loot.extend(enemy.drop_loot())

        return {
            'result': result,
            'loot': loot,
            'prisoners': prisoners,
            'turns_taken': self.turn
        }
