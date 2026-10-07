"""
敌方载具系统 - 12种载具实现
"""
import random
from typing import List, Dict, Optional, Tuple


class EnemyVehicle:
    """敌方载具基类"""

    def __init__(self, vtype: str, name: str, hp_range: Tuple[int, int],
                 armor_reduction: float, weapons: List[Dict], speed: int,
                 weak_points: List[str], crew: int, drop_table: List[Dict]):
        self.type = vtype
        self.name = name
        self.hp = random.randint(*hp_range)
        self.max_hp = self.hp
        self.armor_reduction = armor_reduction  # 0-1.0减伤比例
        self.weapons = weapons
        self.speed = speed  # km/h
        self.weak_points = weak_points
        self.crew = crew
        self.drop_table = drop_table
        self.destroyed = False
        self.moving = True
        self.on_fire = False
        self.position = (0, 0)

    def take_damage(self, damage: int, target_part: str = None) -> Dict:
        """受到伤害"""
        if self.destroyed:
            return {'damage': 0, 'destroyed': False}

        # 应用装甲减伤
        actual_damage = int(damage * (1 - self.armor_reduction))
        actual_damage = max(1, actual_damage)

        # 弱点攻击加成
        if target_part and target_part in self.weak_points:
            actual_damage = int(actual_damage * 1.5)

        self.hp -= actual_damage

        result = {'damage': actual_damage, 'destroyed': False}

        if self.hp <= 0:
            self.hp = 0
            self.destroyed = True
            result['destroyed'] = True
            result['message'] = f'{self.name}被摧毁！'
        elif self.hp < self.max_hp * 0.3:
            # 低血量可能起火
            if random.random() < 0.3:
                self.on_fire = True
                result['on_fire'] = True
                result['message'] = f'{self.name}起火了！'

        return result

    def attack(self, target) -> Dict:
        """载具攻击"""
        if not self.weapons or self.destroyed:
            return {'hit': False, 'reason': '无法攻击'}

        weapon = random.choice(self.weapons)
        hit_chance = weapon.get('accuracy', 0.6)

        if random.random() < hit_chance:
            damage = weapon.get('damage', 10)
            return {'hit': True, 'damage': damage, 'weapon': weapon['name']}
        return {'hit': False, 'reason': '未命中'}

    def check_weak_point_hit(self, attack_location: str) -> bool:
        """检查是否击中弱点"""
        return attack_location in self.weak_points

    def crew_escape(self) -> bool:
        """车组逃生（50%概率）"""
        if self.destroyed:
            return random.random() < 0.5
        return False

    def get_status(self) -> str:
        """获取载具状态"""
        status = f"{self.name}: HP {self.hp}/{self.max_hp}"
        if self.destroyed:
            status += " [已摧毁]"
        if self.on_fire:
            status += " [起火]"
        if not self.moving:
            status += " [停止]"
        return status


class VehicleCombat:
    """载具战系统"""

    VEHICLE_WEAK_POINTS = {
        'tire': {'effect': 'speed-50%', 'chance_to_stop': 0.3},
        'engine': {'effect': 'stopped', 'chance_to_stop': 1.0},
        'fuel_tank': {'effect': 'explode_destroyed', 'chance_to_stop': 1.0},
        'track': {'effect': 'stopped', 'chance_to_stop': 1.0},
        'side_armor': {'effect': 'armor_reduction_halved', 'chance_to_stop': 0.0},
    }

    ANTI_VEHICLE_WEAPONS = {
        '56_half': {'damage_to_vehicle': 5, 'note': '只能打人'},
        '56_smg': {'damage_to_vehicle': 8, 'note': '只能打人'},
        'rpg7': {'damage_to_vehicle': 200},
        'grenade': {'damage_to_vehicle': 50},
        'molotov': {'damage_to_vehicle': 40, 'effect': 'fuel_tank_fire'},
        'anti_tank_mine': {'damage_to_vehicle': 500},
    }

    def attack_vehicle(self, attacker, vehicle: EnemyVehicle, weapon: str, target_part: str) -> Dict:
        """攻击载具"""
        base_damage = self.ANTI_VEHICLE_WEAPONS.get(weapon, {}).get('damage_to_vehicle', 0)

        if base_damage == 0:
            return {'success': False, 'reason': f'{weapon}对载具无效'}

        # 弱点攻击判定
        is_weak_point = vehicle.check_weak_point_hit(target_part)
        if is_weak_point:
            base_damage = int(base_damage * 1.5)

        result = vehicle.take_damage(base_damage, target_part)

        # 特殊效果
        weapon_info = self.ANTI_VEHICLE_WEAPONS.get(weapon, {})
        if 'effect' in weapon_info:
            effect = weapon_info['effect']
            if effect == 'fuel_tank_fire':
                vehicle.on_fire = True

        return {
            'success': True,
            'damage': result['damage'],
            'destroyed': result['destroyed'],
            'weak_point_hit': is_weak_point
        }

    def check_vehicle_destroyed(self, vehicle: EnemyVehicle) -> bool:
        """检查载具是否被毁"""
        return vehicle.destroyed

    def capture_vehicle(self, vehicle: EnemyVehicle) -> Tuple[bool, str]:
        """抢夺载具（需击败车组）"""
        if vehicle.destroyed:
            return False, '载具已被摧毁，无法抢夺'

        if vehicle.crew > 0:
            # 需要先击败车组
            return False, f'仍有{vehicle.crew}名车组成员抵抗'

        return True, f'成功抢夺{vehicle.name}'


# ==================== 流民/土匪载具（3种） ====================

class ModifiedTruck(EnemyVehicle):
    """改装卡车（可抢夺）"""
    def __init__(self):
        super().__init__(
            vtype='ModifiedTruck',
            name='改装卡车',
            hp_range=(200, 300),
            armor_reduction=0.10,
            weapons=[
                {'name': '车顶56冲', 'damage': 20, 'accuracy': 0.65}
            ],
            speed=60,
            weak_points=['tire', 'engine', 'fuel_tank'],
            crew=random.randint(2, 4),
            drop_table=[
                {'name': '改装卡车', 'type': 'vehicle', 'chance': 1.0},
                {'name': '56冲', 'type': 'weapon', 'chance': 0.6},
                {'name': '汽油', 'min': 20, 'max': 50, 'type': 'fuel', 'chance': 0.8}
            ]
        )


class Tractor(EnemyVehicle):
    """拖拉机（慢，可抢夺）"""
    def __init__(self):
        super().__init__(
            vtype='Tractor',
            name='拖拉机',
            hp_range=(150, 200),
            armor_reduction=0.0,
            weapons=[],
            speed=20,
            weak_points=['track', 'engine'],
            crew=1,
            drop_table=[
                {'name': '拖拉机', 'type': 'vehicle', 'chance': 1.0},
                {'name': '柴油', 'min': 10, 'max': 30, 'type': 'fuel', 'chance': 0.7}
            ]
        )

    def attack(self, target) -> Dict:
        """冲撞攻击"""
        return {
            'hit': True,
            'damage': 15,
            'weapon': '冲撞',
            'note': '拖拉机只能冲撞'
        }


class FarmVehicle(EnemyVehicle):
    """农用车辆（小型，可抢夺）"""
    def __init__(self):
        super().__init__(
            vtype='FarmVehicle',
            name='农用车辆',
            hp_range=(80, 120),
            armor_reduction=0.0,
            weapons=[
                {'name': '54手枪', 'damage': 15, 'accuracy': 0.6},
                {'name': '猎枪', 'damage': 20, 'accuracy': 0.55}
            ],
            speed=50,
            weak_points=['tire', 'engine', 'fuel_tank'],
            crew=random.randint(1, 2),
            drop_table=[
                {'name': '农用车辆', 'type': 'vehicle', 'chance': 1.0},
                {'name': '54手枪', 'type': 'weapon', 'chance': 0.5},
                {'name': '农具', 'type': 'tool', 'chance': 0.6}
            ]
        )


# ==================== 苏军载具（4种） ====================

class BTR60(EnemyVehicle):
    """BTR-60装甲车（击败获BTR载具升级）"""
    def __init__(self):
        super().__init__(
            vtype='BTR60',
            name='BTR-60',
            hp_range=(500, 700),
            armor_reduction=0.60,
            weapons=[
                {'name': '14.5mm机关枪', 'damage': 35, 'accuracy': 0.7},
                {'name': 'AK74', 'damage': 22, 'accuracy': 0.75},
                {'name': 'RPG-7', 'damage': 80, 'accuracy': 0.6}
            ],
            speed=80,
            weak_points=['side_armor', 'track', 'engine'],
            crew=random.randint(3, 5),
            drop_table=[
                {'name': 'BTR-60', 'type': 'vehicle_upgrade', 'chance': 1.0},
                {'name': '14.5mm弹药', 'min': 50, 'max': 150, 'type': 'ammo', 'chance': 0.9},
                {'name': 'RPG-7火箭弹', 'min': 2, 'max': 5, 'type': 'ammo', 'chance': 0.5}
            ]
        )


class UAZ469(EnemyVehicle):
    """UAZ-469吉普（速度快无装甲）"""
    def __init__(self):
        super().__init__(
            vtype='UAZ469',
            name='UAZ-469',
            hp_range=(150, 200),
            armor_reduction=0.0,
            weapons=[
                {'name': 'AK74', 'damage': 22, 'accuracy': 0.75},
                {'name': '马卡洛夫', 'damage': 12, 'accuracy': 0.65}
            ],
            speed=100,
            weak_points=['tire', 'engine', 'fuel_tank'],
            crew=random.randint(2, 3),
            drop_table=[
                {'name': 'UAZ-469', 'type': 'vehicle', 'chance': 1.0},
                {'name': 'AK74', 'type': 'weapon', 'chance': 0.7},
                {'name': '汽油', 'min': 20, 'max': 40, 'type': 'fuel', 'chance': 0.8}
            ]
        )


class ZIL131(EnemyVehicle):
    """ZIL-131卡车（载重量大）"""
    def __init__(self):
        super().__init__(
            vtype='ZIL131',
            name='ZIL-131',
            hp_range=(250, 350),
            armor_reduction=0.0,
            weapons=[
                {'name': 'AK74', 'damage': 22, 'accuracy': 0.75}
            ],
            speed=60,
            weak_points=['tire', 'engine', 'fuel_tank'],
            crew=random.randint(2, 4),
            drop_table=[
                {'name': 'ZIL-131', 'type': 'vehicle', 'chance': 1.0},
                {'name': '军用物资', 'min': 5, 'max': 15, 'type': 'supply', 'chance': 0.8},
                {'name': '汽油', 'min': 30, 'max': 60, 'type': 'fuel', 'chance': 0.9}
            ]
        )


class T62(EnemyVehicle):
    """T-62坦克（几乎不可能击败）"""
    def __init__(self):
        super().__init__(
            vtype='T62',
            name='T-62',
            hp_range=(1000, 1200),
            armor_reduction=0.90,
            weapons=[
                {'name': '115mm主炮', 'damage': 150, 'accuracy': 0.6},
                {'name': '7.62mm同轴机枪', 'damage': 20, 'accuracy': 0.7}
            ],
            speed=50,
            weak_points=['side_armor', 'track', 'engine'],
            crew=random.randint(4, 5),
            drop_table=[
                {'name': 'T-62坦克', 'type': 'heavy_vehicle', 'chance': 0.3},
                {'name': '115mm炮弹', 'min': 10, 'max': 30, 'type': 'ammo', 'chance': 0.7}
            ]
        )


# ==================== 解放军载具（3种）- 1979真实装备 ====================

class CA10(EnemyVehicle):
    """解放牌CA-10军车（政治敏感）"""
    def __init__(self):
        super().__init__(
            vtype='CA10',
            name='解放牌CA-10',
            hp_range=(200, 300),
            armor_reduction=0.0,
            weapons=[
                {'name': '56半', 'damage': 25, 'accuracy': 0.8},
                {'name': '56冲', 'damage': 20, 'accuracy': 0.75}
            ],
            speed=60,
            weak_points=['tire', 'engine', 'fuel_tank'],
            crew=random.randint(2, 4),
            drop_table=[
                {'name': 'CA-10军车', 'type': 'vehicle', 'chance': 1.0},
                {'name': '56半', 'type': 'weapon', 'chance': 0.6},
                {'name': '军用物资', 'min': 3, 'max': 10, 'type': 'supply', 'chance': 0.7},
                {'name': '政治文件', 'min': 1, 'max': 3, 'type': 'document', 'chance': 0.5}
            ]
        )


class Type63(EnemyVehicle):
    """63式装甲输送车"""
    def __init__(self):
        super().__init__(
            vtype='Type63',
            name='63式装甲输送车',
            hp_range=(350, 450),
            armor_reduction=0.40,
            weapons=[
                {'name': '12.7mm机枪', 'damage': 30, 'accuracy': 0.7},
                {'name': '56冲', 'damage': 20, 'accuracy': 0.75}
            ],
            speed=60,
            weak_points=['side_armor', 'track'],
            crew=random.randint(3, 5),
            drop_table=[
                {'name': '63式装甲车', 'type': 'vehicle', 'chance': 1.0},
                {'name': '12.7mm弹药', 'min': 50, 'max': 150, 'type': 'ammo', 'chance': 0.8},
                {'name': '56冲', 'type': 'weapon', 'chance': 0.6}
            ]
        )


class BJ212(EnemyVehicle):
    """BJ212吉普（侦察/指挥车速度快）"""
    def __init__(self):
        super().__init__(
            vtype='BJ212',
            name='BJ212吉普',
            hp_range=(150, 200),
            armor_reduction=0.0,
            weapons=[
                {'name': '56半', 'damage': 25, 'accuracy': 0.8},
                {'name': '54手枪', 'damage': 15, 'accuracy': 0.65}
            ],
            speed=90,
            weak_points=['tire', 'engine', 'fuel_tank'],
            crew=random.randint(2, 3),
            drop_table=[
                {'name': 'BJ212', 'type': 'vehicle', 'chance': 1.0},
                {'name': '56半', 'type': 'weapon', 'chance': 0.6},
                {'name': '地图', 'min': 1, 'max': 2, 'type': 'intel', 'chance': 0.7}
            ]
        )


# ==================== 特务载具（1种） ====================

class DisguisedCivilian(EnemyVehicle):
    """伪装民用车辆（无法抢夺，自毁）"""
    def __init__(self):
        super().__init__(
            vtype='DisguisedCivilian',
            name='伪装民用车辆',
            hp_range=(150, 250),
            armor_reduction=0.0,
            weapons=[
                {'name': '消音手枪', 'damage': 18, 'accuracy': 0.75, 'hidden': True},
                {'name': '冲锋枪', 'damage': 22, 'accuracy': 0.7, 'hidden': True}
            ],
            speed=80,
            weak_points=['tire', 'engine', 'fuel_tank'],
            crew=random.randint(2, 3),
            drop_table=[]  # 无法抢夺
        )
        self.self_destructed = False

    def self_destruct(self) -> bool:
        """自毁机制"""
        if self.hp < self.max_hp * 0.3:
            if random.random() < 0.5:
                self.self_destructed = True
                self.destroyed = True
                return True
        return False


# ==================== 空中载具（1种） ====================

class Mi8(EnemyVehicle):
    """米-8直升机（需防空武器）"""
    def __init__(self):
        super().__init__(
            vtype='Mi8',
            name='米-8直升机',
            hp_range=(300, 400),
            armor_reduction=0.30,
            weapons=[
                {'name': '机枪', 'damage': 25, 'accuracy': 0.65},
                {'name': '火箭弹', 'damage': 60, 'accuracy': 0.5}
            ],
            speed=200,
            weak_points=['rotor', 'engine', 'fuel_tank'],
            crew=random.randint(2, 3),
            drop_table=[
                {'name': '直升机残骸', 'type': 'scrap', 'chance': 0.5}
            ]
        )
        self.is_airborne = True

    def requires_anti_air(self) -> bool:
        """需要防空武器"""
        return True

    def crash(self) -> Dict:
        """坠毁"""
        self.destroyed = True
        self.is_airborne = False
        return {
            'destroyed': True,
            'message': '米-8直升机坠毁！',
            'casualties': self.crew
        }


# ==================== 工厂函数 ====================

VEHICLE_CLASSES = {
    'ModifiedTruck': ModifiedTruck,
    'Tractor': Tractor,
    'FarmVehicle': FarmVehicle,
    'BTR60': BTR60,
    'UAZ469': UAZ469,
    'ZIL131': ZIL131,
    'T62': T62,
    'CA10': CA10,
    'Type63': Type63,
    'BJ212': BJ212,
    'DisguisedCivilian': DisguisedCivilian,
    'Mi8': Mi8,
}


def create_vehicle(vehicle_type: str, **kwargs) -> EnemyVehicle:
    """创建载具实例"""
    if vehicle_type in VEHICLE_CLASSES:
        return VEHICLE_CLASSES[vehicle_type](**kwargs)
    raise ValueError(f"未知载具类型: {vehicle_type}")


def get_all_vehicle_types() -> List[str]:
    """获取所有载具类型列表"""
    return list(VEHICLE_CLASSES.keys())
