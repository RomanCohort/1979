# -*- coding: utf-8 -*-
"""Exploration - 探索系统：区域/物品/NPC/事件

每个城市5-10个探索区域，通用模板+特殊地点。
"""

import random


class ExploreArea:
    """探索区域：城市内的具体地点。"""

    def __init__(self, name: str, danger_level: int, possible_items: list,
                 possible_npcs: list, possible_events: list, description: str,
                 is_safe_camp: bool = False):
        self.name = name
        self.danger_level = danger_level  # 1-5
        self.possible_items = possible_items  # 可能找到的物品
        self.possible_npcs = possible_npcs  # 可能遇到的NPC
        self.possible_events = possible_events  # 可能触发的事件
        self.description = description
        self.is_safe_camp = is_safe_camp  # 是否安全营地
        self.explored = False  # 是否已探索
        self._rng = random.Random()

    def explore(self, weather_modifier: float = 1.0) -> dict:
        """执行探索。返回探索结果。"""
        if self.explored and self.is_safe_camp:
            return {'success': True, 'items': [], 'npcs': [], 'events': ['安全营地休息'], 'description': self.description}

        # 安全营地特殊处理：直接返回休息事件
        if self.is_safe_camp:
            return {'success': True, 'items': [], 'npcs': [], 'events': ['安全营地休息'], 'description': self.description}

        result = {
            'success': True,
            'items': [],
            'npcs': [],
            'events': [],
            'description': self.description,
        }

        # 危险度影响探索成功率
        danger_threshold = self.danger_level / 5.0
        dangerous_events = [e for e in self.possible_events if e in ('战斗', '遭遇', '伏击')]
        safe_events = [e for e in self.possible_events if e not in ('战斗', '伏击')]

        if self._rng.random() < danger_threshold * (1 - weather_modifier * 0.3):
            # 遇到危险事件
            if dangerous_events:
                event = self._rng.choice(dangerous_events)
                result['events'].append(event)
            elif safe_events:
                result['events'].append(self._rng.choice(safe_events))
            result['danger'] = True
        else:
            # 正常探索
            if safe_events:
                result['events'].append(self._rng.choice(safe_events))

        # 物品发现
        if self.possible_items:
            # 危险度越高，物品越稀有
            find_chance = 0.6 - self.danger_level * 0.08
            if self._rng.random() < find_chance:
                item = self._rng.choice(self.possible_items)
                result['items'].append(item)

        # NPC遭遇
        if self.possible_npcs:
            npc_chance = 0.4 - self.danger_level * 0.05
            if self._rng.random() < npc_chance:
                npc = self._rng.choice(self.possible_npcs)
                result['npcs'].append(npc)

        return result

    def __repr__(self) -> str:
        return f"<ExploreArea name={self.name} danger={self.danger_level} safe={self.is_safe_camp}>"


# ---------- 通用探索模板 ----------
GENERIC_AREA_TEMPLATES = {
    'factory': {
        'danger': 3,
        'items': ['零件', '柴油', '工具', '轮胎', '钢板', '轴承'],
        'npcs': ['流民', '工人'],
        'events': ['探索', '遭遇'],
        'desc': '废弃工厂',
    },
    'residential': {
        'danger': 1,
        'items': ['食物', '水', '衣物', '医疗物资', '罐头', '棉被'],
        'npcs': ['流民', '老人'],
        'events': ['探索', '对话'],
        'desc': '居民区废墟',
    },
    'warzone': {
        'danger': 5,
        'items': ['弹药', '武器', '医疗包', '军粮'],
        'npcs': ['土匪', '解放军', '苏军', '造反派'],
        'events': ['战斗', '遭遇'],
        'desc': '交火区',
    },
    'warehouse': {
        'danger': 3,
        'items': ['大量食物', '柴油', '物资', '工具', '轮胎'],
        'npcs': ['土匪', '流民'],
        'events': ['探索', '遭遇'],
        'desc': '仓库废墟',
    },
    'school': {
        'danger': 1,
        'items': ['书籍', '医疗物资', '文具', '地图'],
        'npcs': ['学生流民', '教师'],
        'events': ['探索', '对话'],
        'desc': '学校废墟',
    },
    'hospital': {
        'danger': 2,
        'items': ['医疗物资', '药品', '绷带', '手术器械'],
        'npcs': ['流民', '医生'],
        'events': ['探索', '对话'],
        'desc': '医院废墟',
    },
    'gas_station': {
        'danger': 2,
        'items': ['柴油', '汽油', '工具', '零食'],
        'npcs': ['流民'],
        'events': ['探索'],
        'desc': '加油站废墟',
    },
    'police_station': {
        'danger': 4,
        'items': ['弹药', '武器', '情报', '防弹衣'],
        'npcs': ['解放军', '警察', '特务'],
        'events': ['战斗', '遭遇'],
        'desc': '警察局废墟',
    },
    'train_station': {
        'danger': 3,
        'items': ['食物', '情报', '工具', '零件'],
        'npcs': ['流民', '商人', '解放军'],
        'events': ['探索', '遭遇', '交易'],
        'desc': '火车站废墟',
    },
    'market': {
        'danger': 2,
        'items': ['食物', '水', '衣物', '工具'],
        'npcs': ['商人', '流民', '特务'],
        'events': ['交易', '探索', '对话'],
        'desc': '市场废墟',
    },
}


# ---------- 城市探索区域 ----------
CITY_EXPLORE_AREAS = {
    '大连': [
        ExploreArea('大连理工大学', 2, ['书籍', '无线电教材', '地图'], ['学生流民', '教师'],
                    ['探索', '对话'], '学校废墟，图书馆还残留一些书籍'),
        ExploreArea('星海广场', 3, ['食物', '流民'], ['流民', '商人'],
                    ['遭遇', '交易'], '海边废墟，偶有流民聚集'),
        ExploreArea('老虎滩', 3, ['柴油', '弹药', '工具'], [],
                    ['探索'], '港口废墟，可能有物资'),
        ExploreArea('父亲的山洞', 1, ['解放牌卡车', '56半', '物资', '柴油'], [],
                    ['序章剧情'], '父亲留的车/枪，安全地点', is_safe_camp=True),
        ExploreArea('中山广场', 4, ['情报', '物资'], ['解放军', '商人', '特务'],
                    ['检查站', '交易'], '城市中心，解放军检查站'),
        ExploreArea('大连港', 3, ['柴油', '零件', '工具'], ['流民', '工人'],
                    ['探索', '遭遇'], '港口工业区，可能有柴油'),
        ExploreArea('西岗区', 1, ['食物', '水', '衣物'], ['流民', '老人'],
                    ['探索', '对话'], '居民区，偶有流民'),
        ExploreArea('沙河口区', 2, ['食物', '医疗物资'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '沈阳': [
        ExploreArea('沈阳故宫', 2, ['情报', '书籍', '地图'], [],
                    ['探索'], '历史遗迹，安静但可能有情报'),
        ExploreArea('北陵', 2, ['物资', '食物'], ['流民'],
                    ['探索', '扎营'], '公园废墟，可以扎营'),
        ExploreArea('沈阳站', 4, ['情报', '工具', '零件'], ['解放军', '特务', '商人'],
                    ['交易', '情报', '遭遇'], '交通枢纽，各方势力汇聚'),
        ExploreArea('铁西区工业废墟', 3, ['零件', '柴油', '工具', '钢板'], ['流民', '工人'],
                    ['探索', '遭遇'], '工业遗迹，物资丰富但有土匪'),
        ExploreArea('中街', 4, ['食物', '衣物', '情报'], ['商人', '特务', '流民'],
                    ['交易', '探索'], '商业街废墟，黑市交易点'),
        ExploreArea('沈阳兵工厂', 5, ['弹药', '武器', '零件', '钢板'], ['解放军', '土匪'],
                    ['战斗', '探索'], '兵工厂废墟，物资极丰富但危险'),
        ExploreArea('皇姑区', 1, ['食物', '水', '医疗物资'], ['流民', '老人'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('大东区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '长春': [
        ExploreArea('长春电影制片厂', 2, ['书籍', '工具', '情报'], ['流民', '教师'],
                    ['探索', '对话'], '电影厂废墟，文化气息尚存'),
        ExploreArea('南湖公园', 2, ['食物', '水'], ['流民'],
                    ['探索', '扎营'], '公园废墟，可以扎营'),
        ExploreArea('长春站', 4, ['情报', '工具', '零件'], ['解放军', '商人', '特务'],
                    ['交易', '情报'], '交通枢纽'),
        ExploreArea('第一汽车制造厂', 3, ['零件', '柴油', '工具', '轮胎'], ['工人', '流民'],
                    ['探索', '遭遇'], '汽车厂废墟，零件丰富'),
        ExploreArea('重庆路', 3, ['食物', '衣物', '情报'], ['商人', '流民'],
                    ['交易', '探索'], '商业街废墟'),
        ExploreArea('伪满皇宫', 2, ['情报', '书籍', '地图'], [],
                    ['探索'], '历史遗迹，安静'),
        ExploreArea('朝阳区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
    ],
    '哈尔滨': [
        ExploreArea('哈尔滨工业大学', 2, ['书籍', '无线电教材', '地图', '工具'], ['学生流民', '教师'],
                    ['探索', '对话'], '学校废墟，凌暮雪的母校附近'),
        ExploreArea('中央大街', 3, ['食物', '衣物', '情报'], ['商人', '流民', '特务'],
                    ['交易', '探索'], '商业街废墟，黑市交易点'),
        ExploreArea('哈尔滨站', 4, ['情报', '工具', '零件'], ['解放军', '商人', '特务'],
                    ['交易', '情报', '遭遇'], '交通枢纽，各方势力汇聚'),
        ExploreArea('松花江畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '江边废墟，安静'),
        ExploreArea('太阳岛', 2, ['食物', '水', '物资'], ['流民'],
                    ['探索', '扎营'], '岛上废墟，可以扎营'),
        ExploreArea('平房区', 3, ['情报', '弹药', '武器'], ['解放军', '土匪'],
                    ['战斗', '探索'], '731遗址附近，危险但有情报'),
        ExploreArea('道里区', 1, ['食物', '水', '医疗物资'], ['流民', '老人'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('道外区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '牡丹江': [
        ExploreArea('镜泊湖', 2, ['食物', '水'], ['流民'],
                    ['探索', '扎营'], '湖边废墟，可以扎营'),
        ExploreArea('牡丹江站', 3, ['情报', '工具'], ['解放军', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('人民公园', 1, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '公园废墟，安静'),
        ExploreArea('牡丹江造纸厂', 3, ['工具', '柴油', '零件'], ['工人', '流民'],
                    ['探索'], '工厂废墟'),
        ExploreArea('东安区', 2, ['食物', '衣物'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '绥芬河': [
        ExploreArea('绥芬河口岸', 5, ['情报', '弹药', '武器', '柴油'], ['苏军', '解放军'],
                    ['战斗', '遭遇'], '边境口岸，苏军重兵把守'),
        ExploreArea('绥芬河站', 3, ['情报', '工具'], ['苏军', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('市中心', 3, ['食物', '衣物'], ['流民', '苏军'],
                    ['探索', '遭遇'], '市区废墟'),
        ExploreArea('边境哨所', 4, ['弹药', '情报'], ['苏军'],
                    ['战斗', '探索'], '边境哨所，极度危险'),
        ExploreArea('居民区', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '居民区废墟'),
    ],
    '黑河': [
        ExploreArea('黑河口岸', 5, ['情报', '弹药', '武器'], ['苏军', '解放军'],
                    ['战斗', '遭遇'], '边境口岸，苏军重兵把守'),
        ExploreArea('黑龙江畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '江边废墟'),
        ExploreArea('黑河站', 3, ['情报', '工具'], ['苏军', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('市中心', 3, ['食物', '衣物'], ['流民', '苏军'],
                    ['探索', '遭遇'], '市区废墟'),
        ExploreArea('居民区', 2, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区废墟'),
    ],
    '齐齐哈尔': [
        ExploreArea('扎龙自然保护区', 2, ['食物', '水'], ['流民'],
                    ['探索', '扎营'], '湿地废墟，可以扎营'),
        ExploreArea('齐齐哈尔站', 3, ['情报', '工具'], ['流民', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('北满特钢', 3, ['零件', '柴油', '工具', '钢板'], ['工人', '流民'],
                    ['探索'], '钢厂废墟，物资丰富'),
        ExploreArea('龙沙公园', 1, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '公园废墟'),
        ExploreArea('建华区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
    ],
    '佳木斯': [
        ExploreArea('佳木斯站', 3, ['情报', '工具'], ['解放军', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('松花江畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '江边废墟'),
        ExploreArea('佳木斯大学', 2, ['书籍', '地图'], ['学生流民', '教师'],
                    ['探索', '对话'], '学校废墟'),
        ExploreArea('造纸厂', 3, ['工具', '柴油'], ['工人', '流民'],
                    ['探索'], '工厂废墟'),
        ExploreArea('向阳区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
    ],
    '丹东': [
        ExploreArea('鸭绿江畔', 3, ['情报', '食物'], ['解放军', '流民'],
                    ['探索', '对话'], '江边废墟，对岸是朝鲜'),
        ExploreArea('丹东站', 3, ['情报', '工具'], ['解放军', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('抗美援朝纪念馆', 2, ['书籍', '情报', '地图'], [],
                    ['探索'], '历史遗迹'),
        ExploreArea('锦江山公园', 2, ['食物', '水'], ['流民'],
                    ['探索', '扎营'], '公园废墟'),
        ExploreArea('元宝区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
    ],
    '锦州': [
        ExploreArea('锦州站', 3, ['情报', '工具'], ['解放军', '商人'],
                    ['交易', '情报'], '火车站废墟，辽沈战役旧址'),
        ExploreArea('辽沈战役纪念馆', 2, ['书籍', '情报', '弹药'], [],
                    ['探索'], '历史遗迹，可能有弹药'),
        ExploreArea('小凌河畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '河边废墟'),
        ExploreArea('古塔区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('凌河区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '赤峰': [
        ExploreArea('赤峰站', 3, ['情报', '工具'], ['造反派', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('红山公园', 2, ['食物', '水'], ['流民'],
                    ['探索', '扎营'], '公园废墟'),
        ExploreArea('红山区', 2, ['食物', '衣物'], ['流民', '造反派'],
                    ['探索', '遭遇'], '居民区废墟'),
        ExploreArea('松山区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('元宝山', 3, ['工具', '柴油'], ['造反派', '流民'],
                    ['探索', '遭遇'], '山区废墟'),
    ],
    '通辽': [
        ExploreArea('通辽站', 3, ['情报', '工具'], ['土匪', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('西拉木伦河畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '河边废墟'),
        ExploreArea('科尔沁区', 2, ['食物', '衣物'], ['流民', '土匪'],
                    ['探索', '遭遇'], '居民区废墟'),
        ExploreArea('永清区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('草原哨所', 4, ['弹药', '情报'], ['土匪'],
                    ['战斗', '探索'], '草原哨所，土匪出没'),
    ],
    '四平': [
        ExploreArea('四平站', 3, ['情报', '工具'], ['解放军', '商人'],
                    ['交易', '情报'], '火车站废墟，四平战役旧址'),
        ExploreArea('四平战役纪念馆', 2, ['书籍', '情报', '弹药'], [],
                    ['探索'], '历史遗迹'),
        ExploreArea('铁东区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
        ExploreArea('铁西区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('南湖公园', 2, ['食物', '水'], ['流民'],
                    ['探索', '扎营'], '公园废墟'),
    ],
    '延吉': [
        ExploreArea('延吉站', 3, ['情报', '工具'], ['解放军', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('布尔哈通河畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '河边废墟'),
        ExploreArea('延吉大学', 2, ['书籍', '地图'], ['学生流民'],
                    ['探索', '对话'], '学校废墟'),
        ExploreArea('帽儿山', 2, ['食物', '水'], ['流民'],
                    ['探索', '扎营'], '山区废墟，可以扎营'),
        ExploreArea('进学区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
    ],
    '大庆': [
        ExploreArea('大庆油田', 4, ['柴油', '汽油', '零件', '工具'], ['工人', '流民'],
                    ['探索', '遭遇'], '油田废墟，柴油极丰富但危险'),
        ExploreArea('大庆站', 3, ['情报', '工具'], ['流民', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('萨尔图区', 2, ['食物', '柴油'], ['流民', '工人'],
                    ['探索'], '居民区废墟'),
        ExploreArea('让胡路区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('龙凤区', 2, ['柴油', '工具'], ['工人'],
                    ['探索'], '工业区废墟'),
    ],
    '伊春': [
        ExploreArea('伊春站', 3, ['情报', '工具'], ['流民', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('小兴安岭', 2, ['食物', '水', '木材'], ['流民'],
                    ['探索', '扎营'], '林区废墟，可以扎营'),
        ExploreArea('伊春林区', 3, ['木材', '工具', '柴油'], ['工人', '流民'],
                    ['探索'], '林场废墟'),
        ExploreArea('伊春区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('乌马河区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '鹤岗': [
        ExploreArea('鹤岗站', 3, ['情报', '工具'], ['流民', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('鹤岗煤矿', 4, ['柴油', '工具', '零件'], ['工人', '流民'],
                    ['探索', '遭遇'], '煤矿废墟，物资丰富'),
        ExploreArea('黑龙江畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '江边废墟'),
        ExploreArea('向阳区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('工农区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '鸡西': [
        ExploreArea('鸡西站', 3, ['情报', '工具'], ['流民', '商人'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('鸡西煤矿', 4, ['柴油', '工具', '零件'], ['工人', '流民'],
                    ['探索', '遭遇'], '煤矿废墟'),
        ExploreArea('兴凯湖畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '湖边废墟'),
        ExploreArea('鸡冠区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('恒山区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '双鸭山': [
        ExploreArea('双鸭山站', 3, ['情报', '工具'], ['流民'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('双鸭山煤矿', 4, ['柴油', '工具'], ['工人', '流民'],
                    ['探索', '遭遇'], '煤矿废墟'),
        ExploreArea('安邦河畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '河边废墟'),
        ExploreArea('尖山区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('岭东区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
    '七台河': [
        ExploreArea('七台河站', 3, ['情报', '工具'], ['流民'],
                    ['交易', '情报'], '火车站废墟'),
        ExploreArea('七台河煤矿', 4, ['柴油', '工具'], ['工人', '流民'],
                    ['探索', '遭遇'], '煤矿废墟'),
        ExploreArea('倭肯河畔', 2, ['食物', '水'], ['流民'],
                    ['探索', '对话'], '河边废墟'),
        ExploreArea('桃山区', 1, ['食物', '水', '医疗物资'], ['流民'],
                    ['探索', '对话'], '居民区'),
        ExploreArea('新兴区', 2, ['食物', '工具'], ['流民'],
                    ['探索'], '居民区废墟'),
    ],
}


class ExplorationSystem:
    """探索系统：管理所有城市的探索区域。"""

    def __init__(self):
        self.city_areas: dict = {}  # {city_name: [ExploreArea]}
        self._init_areas()

    def _init_areas(self):
        """初始化所有城市的探索区域。"""
        # 复制预定义城市区域
        for city, areas in CITY_EXPLORE_AREAS.items():
            self.city_areas[city] = list(areas)

        # 为其他城市生成通用区域
        generic_cities = [
            '铁岭', '开原', '辽阳', '抚顺', '本溪', '营口', '盘锦', '葫芦岛',
            '朝阳', '阜新', '鞍山', '瓦房店', '庄河', '东港', '凤城', '宽甸',
            '白城', '松原', '通化', '白山', '珲春', '图们', '敦化', '蛟河',
            '舒兰', '榆树', '德惠', '农安', '大安', '洮南', '镇赉', '嫩江',
            '讷河', '克山', '拜泉', '依安', '富裕', '甘南', '龙江', '泰来',
            '双城', '阿城', '宾县', '方正', '依兰', '勃利', '林口', '海林',
            '宁安', '穆棱', '东宁', '密山', '虎林', '饶河', '同江', '富锦',
            '宝清', '集贤', '友谊', '桦川', '桦南', '汤原', '萝北', '绥滨',
            '嘉荫', '逊克', '孙吴', '呼玛', '塔河', '漠河',
        ]
        for city in generic_cities:
            if city not in self.city_areas:
                self.city_areas[city] = self._generate_generic_areas(city)

    def _generate_generic_areas(self, city: str) -> list:
        """为城市生成通用探索区域。"""
        areas = []
        # 火车站
        areas.append(ExploreArea(
            f'{city}站', 3, ['情报', '工具', '零件'], ['流民', '商人'],
            ['交易', '情报'], f'{city}火车站废墟'
        ))
        # 居民区
        areas.append(ExploreArea(
            f'{city}居民区', 1, ['食物', '水', '医疗物资', '衣物'], ['流民', '老人'],
            ['探索', '对话'], f'{city}居民区废墟'
        ))
        # 工厂
        areas.append(ExploreArea(
            f'{city}工厂', 3, ['零件', '柴油', '工具'], ['工人', '流民'],
            ['探索', '遭遇'], f'{city}工厂废墟'
        ))
        # 河边/公园
        areas.append(ExploreArea(
            f'{city}公园', 1, ['食物', '水'], ['流民'],
            ['探索', '扎营'], f'{city}公园废墟，可以扎营'
        ))
        # 市场
        areas.append(ExploreArea(
            f'{city}市场', 2, ['食物', '衣物', '工具'], ['商人', '流民'],
            ['交易', '探索'], f'{city}市场废墟'
        ))
        return areas

    def get_areas(self, city: str) -> list:
        """获取某城市的所有探索区域。"""
        return self.city_areas.get(city, [])

    def get_area_by_name(self, city: str, area_name: str) -> ExploreArea:
        """按名称获取探索区域。"""
        for area in self.city_areas.get(city, []):
            if area.name == area_name:
                return area
        return None

    def explore_area(self, city: str, area_name: str, weather_modifier: float = 1.0) -> dict:
        """探索某区域。"""
        area = self.get_area_by_name(city, area_name)
        if not area:
            return {'success': False, 'error': f'未找到区域：{area_name}'}
        result = area.explore(weather_modifier)
        result['area_name'] = area_name
        result['city'] = city
        return result

    def get_all_cities(self) -> list:
        """获取所有有探索区域的城市。"""
        return list(self.city_areas.keys())

    def __repr__(self) -> str:
        total = sum(len(areas) for areas in self.city_areas.values())
        return f"<ExplorationSystem cities={len(self.city_areas)} areas={total}>"
