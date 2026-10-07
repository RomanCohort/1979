#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1979 游戏 Demo - 大连→沈阳段

整合系统：
- Day 1-7: 核爆→山洞→探索→给枪→出发
- Day 8-15: 大连→沈阳（随机事件系统）
  - 9个节点：大连山洞→瓦房店→庄河→盖州→营口→海城→鞍山→辽阳→沈阳
  - 随机事件：路上事件（流民/土匪/解放军/苏军）
  - 随机探索：每个节点有探索区域
  - 随机夜晚：扎营事件
  - 天气系统：暴风雪/晴天/雪天

运行：python demo.py
"""

import sys
import os
import random

# 修复 Windows 终端编码（UTF-8 输出）
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

# 添加 src 到路径
sys.path.insert(0, 'D:/1979')

from src.player import Player
from src.lingmuxue import Lingmuxue
from src.vehicle import Vehicle
from src.world import World
from src.radio import Radio
from src.inventory import Inventory
from src.dialogue_bridge import DialogueBridge
from src.save_manager import SaveManager
from src.node_events import NODE_EVENTS, DAILY_REFLECTIONS
from src.world import WEATHER_TABLE
from src.airstrike import AirstrikeManager
from src.harbin_state import HarbinState
from src.agent_system import AgentSystem
from src.skill_check import SkillCheck
from src.vladivostok_branch import VladivostokBranch
from src.pyongy_branch import PyongyangBranch
from src.sakhalin_branch import SakhalinBranch
from src.beijing_mao_branch import BeijingMaoBranch
from src.beijing_rebel_branch import BeijingRebelBranch
from src.harbin_stay_branch import HarbinStayBranch
from src.japan_usa_branch import JapanUSABranch
from src.feedback_interpreter import FeedbackInterpreter
from src.day_cycle import DayCycle
from src.lingmuxue_proactive import LingProactiveEvent


class RouteNode:
    """路线节点"""
    def __init__(self, name, distance, danger, areas, key=None):
        self.name = name
        self.distance = distance  # 距离起点km
        self.danger = danger  # 危险等级 1-5
        self.areas = areas  # 可探索区域
        self.key = key or name  # 节点标识（用于匹配专属事件）


# 大连→沈阳路线定义
DALIAN_SHENYANG_ROUTE = [
    RouteNode('大连山洞', 0, 1, ['山洞内部', '山洞外'], 'dalian_cave'),
    RouteNode('瓦房店', 45, 2, ['瓦房店工厂', '居民区', '加油站'], 'wafangdian'),
    RouteNode('庄河', 105, 2, ['庄河工厂', '居民区', '市场'], 'zhuanghe'),
    RouteNode('盖州', 160, 3, ['盖州工厂', '居民区', '医院', '市场'], 'gaizhou'),
    RouteNode('营口', 220, 4, ['港口仓库', '居民区', '市场', '政府区'], 'yingkou'),
    RouteNode('海城', 275, 3, ['海城工厂', '居民区', '学校'], 'haicheng'),
    RouteNode('鞍山', 325, 4, ['鞍钢工厂', '居民区', '军事基地'], 'anshan'),
    RouteNode('辽阳', 370, 3, ['辽阳工厂', '居民区', '河边'], 'liaoyang'),
    RouteNode('沈阳', 440, 5, ['沈阳站', '铁西工厂', '居民区', '政府区', '军事基地'], 'shenyang'),
]

# 沈阳→长春路线定义
SHENYANG_CHANGCHUN_ROUTE = [
    RouteNode('沈阳', 440, 5, ['沈阳站', '铁西工厂', '居民区', '政府区', '军事基地'], 'shenyang'),
    RouteNode('铁岭', 520, 4, ['铁岭城区', '郊区', '公路'], 'tieling'),
    RouteNode('四平', 640, 4, ['四平市区', '兵营', '解放战役遗址'], 'siping'),
    RouteNode('公主岭', 740, 3, ['公主岭镇', '郊区', '公路'], 'gongzhuling'),
    RouteNode('长春', 780, 5, ['长春火车站', '伪满皇宫', '第一汽车制造厂', '街道'], 'changchun'),
]

# 长春→哈尔滨路线定义
CHANGCHUN_HARBIN_ROUTE = [
    RouteNode('长春', 780, 5, ['长春火车站', '伪满皇宫', '第一汽车制造厂', '街道'], 'changchun'),
    RouteNode('德惠', 840, 4, ['德惠火车站', '郊区', '公路'], 'dehui'),
    RouteNode('陶赖昭', 900, 4, ['陶赖昭镇', '郊区', '公路'], 'taolaizhao'),
    RouteNode('双城', 960, 4, ['双城镇', '郊区', '公路'], 'shuangcheng'),
    RouteNode('哈尔滨', 1060, 5, ['哈尔滨站', '道里区', '南岗区', '道外区'], 'harbin'),
]

# 哈尔滨→平壤路线（平壤分支）
HARBIN_PYONGYANG_ROUTE = [
    RouteNode('哈尔滨', 1060, 5, ['哈尔滨站', '道里区'], 'harbin'),
    RouteNode('长春', 780, 4, ['长春火车站', '第一汽车制造厂'], 'changchun'),
    RouteNode('沈阳', 440, 4, ['沈阳站', '铁西工厂'], 'shenyang'),
    RouteNode('丹东', 220, 5, ['丹东边境', '鸭绿江'], 'dandong'),
    RouteNode('新义州', 150, 4, ['新义州边境', '朝鲜哨所'], 'sinuiju'),
    RouteNode('平壤', 0, 5, ['平壤市区', '补给站'], 'pyongyang'),
]

# 南下北京·毛派路线
BEIJING_MAO_ROUTE = [
    RouteNode('哈尔滨', 1060, 4, ['哈尔滨站', '道里区'], 'harbin_south'),
    RouteNode('沈阳', 780, 3, ['沈阳站', '铁西工厂'], 'shenyang_south'),
    RouteNode('天津', 300, 4, ['天津站', '港口'], 'tianjin'),
    RouteNode('北京', 0, 5, ['北京站', '中南海外围'], 'beijing'),
]

# 南下北京·造反派路线
BEIJING_REBEL_ROUTE = [
    RouteNode('哈尔滨', 1060, 3, ['哈尔滨站', '道里区'], 'harbin_rebel'),
    RouteNode('沈阳', 780, 2, ['沈阳站', '铁西工厂'], 'shenyang_rebel'),
    RouteNode('天津', 300, 3, ['天津站', '港口'], 'tianjin_rebel'),
    RouteNode('北京', 0, 5, ['北京站', '中南海外围'], 'beijing_rebel'),
]

# 库页岛路线（西伯利亚→渡海→库页岛）
SAKHALIN_ROUTE = [
    RouteNode('西伯利亚起点', 0, 3, ['森林', '冻土'], 'siberia_start'),
    RouteNode('西伯利亚深处', 300, 4, ['针叶林', '河流'], 'siberia_deep'),
    RouteNode('海峡起点', 600, 4, ['海岸', '港口遗迹'], 'strait_start'),
    RouteNode('鞑靼海峡', 700, 5, ['海面', '风暴区'], 'tatar_strait'),
    RouteNode('库页岛', 800, 5, ['库页岛北岸', '废弃哨所'], 'sakhalin'),
]

# 海参崴路线（最残酷分支：信任崩塌，队友叛变）
VLADIVOSTOK_ROUTE = [
    RouteNode('海参崴外围', 0, 3, ['森林', '废弃村庄'], 'vladivostok_outskirts'),
    RouteNode('海参崴近郊', 100, 4, ['郊区', '公路'], 'vladivostok_suburbs'),
    RouteNode('海参崴市区', 200, 5, ['城区', '港口'], 'vladivostok_city'),
]


class RoadEvent:
    """路上随机事件"""

    EVENTS = {
        'refugee_family': {
            'name': '流民家庭',
            'description': '前方路边，一个流民家庭在逃难。孩子发烧了，母亲哭着求助。',
            'choices': [
                ('同意带他们', {'food': -5, 'water': -3, 'trust': 5, 'moral': 10}),
                ('给食物不给搭车', {'food': -2, 'trust': 2, 'moral': 5}),
                ('拒绝', {'trust': -2, 'moral': -10}),
            ],
            'lingmuxue_reaction': '……你做得对。',
        },
        'bandit_roadblock': {
            'name': '土匪路障',
            'description': '前方有土匪设的路障，3个人拿着猎枪。',
            'choices': [
                ('谈判', {'trust': 3, 'success_rate': 0.6}),
                ('开枪', {'combat': True, 'ammo': -10}),
                ('交出一半物资', {'food': -3, 'diesel': -5}),
                ('绕路', {'diesel': -3, 'time': 2}),
            ],
            'lingmuxue_reaction': '……小心点。',
        },
        'soviet_scout': {
            'name': '苏军侦察兵',
            'description': '远处有两辆UAZ-469吉普，插着苏军旗帜。4个苏军士兵，装备AK74。',
            'choices': [
                ('隐藏', {'success_rate': 0.8}),
                ('凌暮雪用俄语', {'success_rate': 0.4, 'requires_russian_lv2': True}),
                ('开枪', {'combat': True, 'difficulty': 'hard'}),
                ('绕路', {'diesel': -5, 'time': 1}),
            ],
            'lingmuxue_reaction': '……我可以试试。',
        },
        'pla_checkpoint': {
            'name': '解放军检查站',
            'description': '前方有解放军设的检查站。5个人，装备56半和56冲。',
            'choices': [
                ('出示军官证', {'trust': -2, 'success_rate': 0.9}),
                ('逃跑', {'diesel': -5, 'success_rate': 0.3}),
                ('绕路', {'diesel': -5, 'time': 1}),
            ],
            'lingmuxue_reaction': '……小心点。他们是解放军。',
        },
    }

    @staticmethod
    def generate_random_event(danger_level):
        """根据危险等级生成随机事件"""
        # 危险越高，越可能遇到战斗事件
        if danger_level >= 4:
            events = ['bandit_roadblock', 'soviet_scout', 'pla_checkpoint', 'refugee_family']
        elif danger_level >= 3:
            events = ['bandit_roadblock', 'refugee_family', 'pla_checkpoint']
        else:
            events = ['refugee_family']

        return random.choice(events)


class NightEvent:
    """夜晚随机事件"""

    EVENTS = {
        'quiet_night': {
            'name': '平静的夜晚',
            'description': '夜晚很安静。凌暮雪坐在火堆旁，没有说话。',
            'effect': {'morale': 5},
        },
        'lingmuxue_study': {
            'name': '凌暮雪学医',
            'description': '凌暮雪在翻《赤脚医生手册》。',
            'choices': [
                ('教她', {'lingmuxue_medical': 1, 'trust': 3}),
                ('让她自己看', {'lingmuxue_medical': 0.5}),
            ],
            'lingmuxue_dialogue': '……这个，是什么意思？',
        },
        'lingmuxue_intimate': {
            'name': '亲密时刻',
            'description': '月光照在她脸上。她的眼睛很亮。',
            'choices': [
                ('握住她的手', {'trust': 5, 'romance': 10}),
                ('靠过去', {'trust': 3, 'romance': 5}),
                ('说话', {'trust': 2}),
            ],
            'lingmuxue_dialogue': '……你冷吗？',
        },
        'animal_attack': {
            'name': '野兽袭击',
            'description': '夜晚，一群野狗围住了营地。',
            'choices': [
                ('开枪驱赶', {'ammo': -5}),
                ('火把驱赶', {'success_rate': 0.7}),
                ('等它们离开', {'time': 1}),
            ],
        },
    }

    @staticmethod
    def generate_random_night_event(trust_level):
        """根据信任度生成夜晚事件"""
        if trust_level >= 70:
            events = ['lingmuxue_intimate', 'lingmuxue_study', 'quiet_night']
        elif trust_level >= 50:
            events = ['lingmuxue_study', 'quiet_night', 'animal_attack']
        else:
            events = ['quiet_night', 'animal_attack']

        return random.choice(events)


class DemoGame:
    """Demo游戏主类"""

    def __init__(self):
        self.player = Player()
        self.ling = Lingmuxue()
        self.vehicle = Vehicle()
        self.world = World()
        self.inventory = Inventory()
        self.day = 1
        self.current_node_index = 0
        self.ammo_count = 30
        self.player_has_gun = False
        # 对话桥接层：LLM 动态生成凌暮雪回应，无 key 时自动降级到规则占位
        self.bridge = DialogueBridge()
        if self.bridge.api_key:
            print("[系统] DeepSeek LLM 已接入，凌暮雪可以动态对话。")
        else:
            print("[系统] 未设置 DEEPSEEK_API_KEY，凌暮雪走规则占位。")
        # 存档系统
        self.save_system = SaveManager()

    def quick_save(self, slot: str = 'auto') -> str:
        """快捷存档"""
        path = self.save_system.save(self, slot)
        print(f"[存档] 已保存到 {slot}（Day {self.day}，节点 {self.current_node_index}）")
        return path

    def quick_load(self, slot: str = 'auto') -> bool:
        """快捷读档"""
        ok = self.save_system.load(self, slot)
        return ok

    def run(self):
        """运行游戏"""
        self.show_intro()
        self.ask_name()

        # Day 1-7: 已完成
        self.run_day1_to_7()

        # Day 8-15: 大连→沈阳
        self.run_day8_to_15()

        # Day 16-22: 沈阳→长春
        self.run_shenyang_to_changchun()

        # Day 23-30: 长春→哈尔滨
        self.run_changchun_to_harbin()

        # 确保哈尔滨状态已初始化（用于分支解锁条件检查）
        if not hasattr(self, 'harbin'):
            self.harbin = HarbinState()
            self.agents = AgentSystem()

        # 分支选择
        branch = self._show_branch_selection()

        # 路由到对应分支
        if branch == 'pyongyang':
            self._run_pyongyang()
        elif branch == 'sakhalin':
            self._run_sakhalin()
        elif branch == 'vladivostok':
            self._run_vladivostok()
        elif branch == 'beijing_mao':
            self._run_beijing_mao()
        elif branch == 'beijing_rebel':
            self._run_beijing_rebel()
        elif branch == 'harbin_stay':
            self._run_harbin_stay()
        elif branch == 'japan_usa':
            self._run_japan_usa()

        print("\n" + "=" * 56)
        print("游戏结束")
        print("=" * 56)

    def show_intro(self):
        print("=" * 56)
        print("                   1 9 7 9")
        print("=" * 56)
        print()
        print("1979年12月。苏军入侵阿富汗。")
        print("中苏边境紧张骤升，苏方先发制人，对东北军政目标战术核打击。")
        print("中国反击。全面核交换。")
        print()
        print("你是沈阳军区通讯团学员兵，党员。")
        print("核爆时你正在前线实习，部队被打散。")
        print("你带着一杆56半、一辆解放牌卡车，和一个人——")
        print()
        print("凌暮雪。哈尔滨机械中专下乡知青。反动学术权威的后代。")
        print("在1979年，你和她站在一起本身就是政治禁忌。")
        print("但末日，把这层禁忌撕开了一道口子。")
        print()
        print("你们要从大连往北，开到哈尔滨。")
        print("1000公里。严冬。零下30度。多方势力围追堵截。")
        print()
        print("=" * 56)
        print()

    def ask_name(self):
        while True:
            name = input("请输入你的姓名：").strip()
            if name:
                self.player.name = name
                print(f"\n欢迎，{name}。沈阳军区通讯团学员兵，党员。")
                print("核战失散。不是逃兵。")
                print()
                break
            print("姓名不能为空。")

    def run_day1_to_7(self):
        """Day 1-7: 核爆→山洞→探索→给枪→出发"""
        print("\n" + "=" * 56)
        print("第1天 · 核爆日")
        print("=" * 56)

        print("\n刺耳的警报声。窗外，远处城市方向升起一朵巨大的蘑菇云。")
        print("凌暮雪冲进宿舍：'快跑！去山洞！我爸说过的那个山洞！'")
        print("\n你们逃往大连郊区的山洞……")
        input("\n按回车继续...")

        print("\n山洞里，有一辆解放牌卡车和一杆56半步枪。")
        print("凌暮雪打开箱子，犹豫了一下，抱枪在怀里。")

        # 初始化物资
        self.inventory.add('diesel_20L', 5)  # 100L柴油
        self.inventory.add('canned_meat', 6)
        self.inventory.add('flour_bag', 3)
        self.inventory.add('blanket', 2)

        print("\n你：给我吧。我学过。")
        print("凌暮雪：（沉默）……先放我这。")
        trust_feedback = FeedbackInterpreter.interpret_trust_change(-2, self.ling.trust)
        self.ling.trust -= 2
        if trust_feedback:
            print(f"  {trust_feedback}")

        input("\n按回车进入第2-6天...")

        # Day 2-6: 简化处理
        print("\n第2-6天：你们在山洞附近探索，积累物资。")
        print("（简化处理：自动获得一些物资）")
        self.inventory.add('diesel_20L', 3)  # 额外60L
        self.inventory.add('canned_meat', 5)

        # Day 3: 暴风雪
        print("\n第3天：暴风雪来袭。")
        print("凌暮雪主动靠过来取暖。")
        trust_feedback = FeedbackInterpreter.interpret_trust_change(5, self.ling.trust)
        self.ling.trust += 5
        if trust_feedback:
            print(f"  {trust_feedback}")

        # Day 5: 父亲故事
        print("\n第5天：深夜，凌暮雪讲述父亲的故事。")
        print("'我爸……他是大连理工机械系教授，1950年代留苏的。'")
        trust_feedback = FeedbackInterpreter.interpret_trust_change(8, self.ling.trust)
        self.ling.trust += 8
        if trust_feedback:
            print(f"  {trust_feedback}")

        # Day 6: 给枪
        print("\n第6天：遭遇土匪！")
        print("凌暮雪犹豫很久，把56半递给你。")
        print("凌暮雪：'……枪，你拿着。'")
        print("凌暮雪：'……别对着我。'")
        trust_feedback = FeedbackInterpreter.interpret_trust_change(5, self.ling.trust)
        self.ling.trust += 5
        if trust_feedback:
            print(f"  {trust_feedback}")
        self.player_has_gun = True

        # Day 7: 出发
        print("\n第7天：辐射平息。")
        print("凌暮雪：'……我们走吧。'")
        print("\n你们开车离开山洞，开始正式逃亡。")
        input("\n按回车进入第8天...")

    def run_day8_to_15(self):
        """Day 8-15: 大连→沈阳（三时段制改造版）
        一天三时段：晨/午/夜
        - 晨：赶路/搜索/休息
        - 午：赶路/搜救/扎营/电台
        - 夜：谈话/修车/警戒
        三时段全部走完 → 结算日 → day += 1
        """
        print("\n" + "=" * 56)
        print("第8天 · 正式逃亡开始")
        print("=" * 56)

        # 初始化 pending_changes（跨时段累积）
        self._pending_changes = {}

        day_cycle = DayCycle()

        while self.current_node_index < len(DALIAN_SHENYANG_ROUTE) - 1:
            current_node = DALIAN_SHENYANG_ROUTE[self.current_node_index]
            next_node = DALIAN_SHENYANG_ROUTE[self.current_node_index + 1]
            distance_to_next = next_node.distance - current_node.distance

            print(f"\n{'=' * 56}")
            print(f"第{self.day}天 · {current_node.name}")
            print(f"下一站：{next_node.name}（{distance_to_next}km，危险 {next_node.danger}/5）")
            print(f"{'=' * 56}")

            # 重置一天
            day_cycle.reset_for_new_day()
            self._pending_changes.clear()

            # 三时段循环
            while not day_cycle.done:
                phase_name = day_cycle.phase
                phase_display = {'morning': '晨', 'afternoon': '午', 'night': '夜'}
                print(f"\n【{phase_display.get(phase_name, phase_name)}】")
                print(f"当前位置：{current_node.name} | 柴油 {self.vehicle.fuel:.1f}L | 距沈阳 {440 - current_node.distance:.0f}km")

                actions = day_cycle.get_available_actions(self)
                for i, (key, label, _) in enumerate(actions, 1):
                    print(f"  [{i}] {label}")

                # [s] 查看状态始终可用
                print(f"  [s] 查看状态（含分支解锁进度）")

                choice = input("\n选择: ").strip()

                # 特殊：查看状态
                if choice.lower() == 's':
                    self.show_status()
                    # 显示分支解锁进度
                    progress = self.get_unlock_progress(self)
                    print("\n【分支解锁进度】")
                    for branch_name, params in progress.items():
                        line_parts = []
                        for param, val in params.items():
                            if param in ('nato_locked', 'nato_unlocked', 'always_available', 'conspiracy'):
                                continue
                            if isinstance(val, tuple) and len(val) == 2:
                                current, required = val
                                mark = "✓" if current >= required else "✗"
                                line_parts.append(f"{param} {current:.0f}/{required} {mark}")
                        if line_parts:
                            print(f"  {branch_name}：{', '.join(line_parts)}")
                    continue  # 不推进时段

                # 选择时段 action
                if choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(actions):
                        action_key, action_label, action_fn = actions[idx]
                        result = action_fn(self)

                        # 显示即时反馈
                        self._show_immediate_feedback(self._pending_changes)

                        # 处理 action 结果
                        if result['type'] == 'travel':
                            # 赶路：累积距离
                            traveled = result.get('distance', 0)
                            fuel_cost = result.get('fuel_cost', 0)
                            print(f"  赶路 {traveled}km，消耗柴油 {fuel_cost}L")
                            if result.get('event_triggered'):
                                # 触发路上事件（简化：复用 handle_road_event）
                                self.handle_road_event(next_node.danger)

                        elif result['type'] == 'search_success':
                            items = result.get('items', [])
                            if items:
                                print(f"  找到：{', '.join(items)}")
                            else:
                                print("  什么都没找到。")

                        elif result['type'] == 'search_enemy':
                            damage = result.get('damage', 0)
                            print(f"  遇敌！HP -{damage}")

                        elif result['type'] == 'rest':
                            hp_restored = result.get('hp_restored', 0)
                            print(f"  休息恢复 HP +{hp_restored}")

                        elif result['type'] == 'rescue_success':
                            fuel_loss = result.get('fuel_loss', 0)
                            print(f"  救下一名幸存者，消耗燃油 {fuel_loss}L")

                        elif result['type'] == 'rescue_failed':
                            print(f"  {result.get('note', '没找到幸存者')}")

                        elif result['type'] == 'camp_morning':
                            print(f"  提前扎营")

                        elif result['type'] == 'radio_bad_news':
                            print(f"  {result.get('news', '听到一些消息')}")

                        elif result['type'] == 'radio_music':
                            music = result.get('music', '音乐')
                            print(f"  听到{music}，精神+2")

                        elif result['type'] == 'talk':
                            intimacy_gain = result.get('intimacy_gain', 0)
                            print(f"  篝火谈话，亲密度 +{intimacy_gain}")

                        elif result['type'] == 'repair_fuel':
                            print(f"  修车，燃油 +5L")

                        elif result['type'] == 'repair_hull':
                            print(f"  修车，车况恢复")

                        elif result['type'] == 'watch':
                            print(f"  守夜，无事发生")

                        # 推进时段
                        day_cycle.advance_phase()
                        continue

                print("（无效选项）")

            # 三时段走完 → 结算日
            self._settle_day()
            self.day += 1

            # 检查是否推进到下一节点（根据 traveled）
            if self.world.traveled >= next_node.distance:
                print(f"\n你们到达了{next_node.name}。")
                # 触发节点专属事件
                self._trigger_node_event(next_node)
                self.current_node_index += 1

                # 检查是否到沈阳
                if self.current_node_index >= len(DALIAN_SHENYANG_ROUTE) - 1:
                    print("\n" + "=" * 56)
                    print("你们到达了沈阳。")
                    print("=" * 56)
                    self._trigger_shenyang_transit()
                    return

            # 继续下一天循环
            input("\n按回车进入下一天...")

    # 备份旧版 run_day8_to_15（legacy）
    def _run_day8_to_15_legacy(self):
        """旧版四选项循环（[e]/[t]/[s]/[n]），已被三时段制取代，保留作为参考/回退。"""
        pass

    def _show_immediate_feedback(self, pending_changes: dict = None):
        """即时数值反馈条
        显示每个决策后立刻的数值变化，不等叙事文字完。
        pending_changes: {key: delta} 字典
        """
        if pending_changes is None:
            return

        # 构造反馈行
        feedback_parts = []
        for key, delta in pending_changes.items():
            if key == 'diesel':
                feedback_parts.append(f"柴油 {delta:+.0f}L")
            elif key == 'fuel':
                feedback_parts.append(f"燃油 {delta:+.0f}L")
            elif key == 'hp':
                feedback_parts.append(f"HP {delta:+.0f}")
            elif key == 'trust':
                feedback_parts.append(f"信任度 {delta:+.0f}")
            elif key == 'intimacy':
                feedback_parts.append(f"亲密度 {delta:+.0f}")
            elif key == 'morale':
                feedback_parts.append(f"精神 {delta:+.0f}")
            elif key == 'hull':
                feedback_parts.append(f"车况 {delta:+.0f}%")
            elif key == 'hunger' or key == 'thirst':
                continue  # 不在即时反馈条显示

        if not feedback_parts:
            return

        feedback_line = " → " + " | ".join(feedback_parts)
        print(feedback_line)

        # 叙事文字作为补充（调用 FeedbackInterpreter）
        if any(k in pending_changes for k in ['trust', 'intimacy', 'morale']):
            narrative = self._interpret_changes_to_narrative(pending_changes)
            if narrative:
                print(f"→ {narrative}")

        # 清空 pending changes
        self._pending_changes.clear()

    def _interpret_changes_to_narrative(self, changes: dict) -> str:
        """根据数值变化返回凌暮雪的叙事反应"""
        feedback_parts = []

        if 'trust' in changes:
            trust_delta = changes['trust']
            if trust_delta > 0:
                if trust_delta >= 15:
                    feedback_parts.append("她看着你的眼神里有了一些不一样的东西")
                elif trust_delta >= 8:
                    feedback_parts.append("她轻轻点头，似乎更信任你了")
                else:
                    feedback_parts.append("她微微放松了一些")

        if 'intimacy' in changes:
            intimacy_delta = changes['intimacy']
            if intimacy_delta > 0:
                if intimacy_delta >= 15:
                    feedback_parts.append("她靠近了你一些，距离没那么远了")
                elif intimacy_delta >= 8:
                    feedback_parts.append("她的手指轻轻碰到了你的")
                else:
                    feedback_parts.append("她笑了一下，很轻")

        if 'morale' in changes:
            morale_delta = changes['morale']
            if morale_delta > 0:
                if morale_delta >= 8:
                    feedback_parts.append("你感到一阵安心")
                elif morale_delta >= 5:
                    feedback_parts.append("你深吸了一口气")

        if not feedback_parts:
            return ""

        # 简单组合：只返回第一句最有叙事性的
        import random
        return random.choice(feedback_parts)

    def get_unlock_progress(self, game) -> dict:
        """返回各分支解锁进度：{branch: {param: (current, required)}}
        用于在 [s] 查看状态时显示解锁进度条。
        """
        progress = {}

        ling_intimacy = getattr(game.ling, 'intimacy', 0)
        ling_trust = getattr(game.ling, 'trust', 0)

        # 提取 harbin 状态（不存在则用默认值）
        if hasattr(game, 'harbin'):
            agent = game.harbin.agent_relations if hasattr(game.harbin, 'agent_relations') else {}
            rebel_territory = getattr(game.harbin, 'rebel_territory', 10)
            pla_strength = getattr(game.harbin, 'pla_strength', 30)
            soviet_pressure = getattr(game.harbin, 'soviet_pressure', 30)
        else:
            agent = {}
            rebel_territory = 10
            pla_strength = 30
            soviet_pressure = 30

        # 平壤分支
        pyongyang_branch = {
            'trust': (ling_trust, 70),
            'korea': (agent.get('korea', 30), 65),
        }
        progress['平壤'] = pyongyang_branch

        # 库页岛分支
        korea_rel = agent.get('korea', 30)
        japan_rel = agent.get('japan', 30)
        usa_rel = agent.get('usa', 30)
        sakhalin_can = (
            (korea_rel >= 65 or japan_rel >= 65 or usa_rel >= 65)
            and ling_intimacy >= 70 and ling_trust >= 40
        )
        progress['库页岛'] = {
            'intimacy': (ling_intimacy, 70),
            'trust': (ling_trust, 40),
        }
        if sakhalin_can:
            progress['库页岛']['nato_unlocked'] = True
        else:
            progress['库页岛']['nato_locked'] = True

        # 海参崴分支
        soviet_rel = agent.get('soviet', 30)
        china_rel = agent.get('china', 30)
        vladivostok_branch = {
            'soviet': (soviet_rel, 65),
            'china': (china_rel, 40),
            'trust': (ling_trust, 20),
            'intimacy': (ling_intimacy, 30),
        }
        progress['海参崴'] = vladivostok_branch

        # 北京毛派分支
        beijing_mao_branch = {
            'rebel_territory': (rebel_territory, 20),
            'china': (china_rel, 70),
            'trust': (ling_trust, 80),
            'intimacy': (ling_intimacy, 80),
            'conspiracy': (getattr(game, 'conspiracy_discovered', False), True),
        }
        progress['北京毛派'] = beijing_mao_branch

        # 北京造反派分支
        beijing_rebel_branch = {
            'rebel_relation_estimate': (100 - soviet_pressure, 70),
            'pla_strength': (pla_strength, 20),
            'soviet_pressure': (soviet_pressure, 30),
        }
        progress['北京造反派'] = beijing_rebel_branch

        # 日本/美国分支
        visa = getattr(game, 'visa_obtained', False)
        japan_usa_branch = {
            'intimacy': (ling_intimacy, 70),
            'taiwan': (agent.get('taiwan', 30), 65),
            'visa': (visa, True),
        }
        progress['日本/美国'] = japan_usa_branch

        # 留在哈尔滨（始终可进入）
        progress['留在哈尔滨'] = {
            'always_available': True
        }

        return progress

    def _settle_day(self):
        """结算日：消耗资源、触发凌暮雪主动事件
        每天结束时调用，消耗燃油+食物，检查 HP/士气，随机 25% 触发主动事件。
        """
        # 初始化 pending changes 字典
        if not hasattr(self, '_pending_changes'):
            self._pending_changes = {}

        # 消耗资源
        fuel_cost = random.randint(15, 25)  # 假设三人+车辆
        if self.vehicle.fuel >= fuel_cost:
            self.vehicle.fuel -= fuel_cost
            self._pending_changes['fuel'] = -fuel_cost

        # 简单饥饿消耗：假设一天消耗 10-20 HP 的饥饿感
        if self.player.hunger > 0:
            hunger_loss = random.randint(10, 20)
            self.player.hunger = max(0, self.player.hunger - hunger_loss)
            self._pending_changes['hunger'] = -hunger_loss

        # 凌暮雪疲劳
        self.ling.fatigue += 10
        if self.ling.fatigue >= 100:
            self.ling.fatigue = 100

        # 检查 HP 下限
        if self.ling.hp <= 0:
            self.ling.hp = 1
        if self.player.hp <= 0:
            self.player.hp = 1

        # 检查士气下限
        if self.player.morale < 0:
            self.player.morale = 0
        if self.ling.morale < 10:
            self.ling.morale = 10

        # 触发凌暮雪主动事件（25% 概率）
        if LingProactiveEvent.should_trigger():
            print("\n" + "=" * 56)
            print("【凌暮雪的主动行为】")
            print("=" * 56)
            event = LingProactiveEvent.pick_random()
            print(f"\n{event['description']}")

            # 显示选项
            for i, choice in enumerate(event['choices'], 1):
                print(f"  [{i}] {choice['label']}")
                if 'effects' in choice:
                    num_effects = [(k, v) for k, v in choice['effects'].items() if isinstance(v, (int, float))]
                    if num_effects:
                        effect_str = ", ".join(f"{k} {v:+.0f}" for k, v in num_effects)
                        print(f"      → {effect_str}")
                if 'note' in choice:
                    print(f"      备注：{choice['note']}")
                # 每个选项之间空一行方便选择
                print()

            # 让玩家选
            choice_idx = input("\n选择（输入编号）: ").strip()
            if choice_idx.isdigit():
                idx = int(choice_idx) - 1
                if 0 <= idx < len(event['choices']):
                    chosen = event['choices'][idx]
                    if 'effects' in chosen:
                        for k, v in chosen['effects'].items():
                            if k == 'ling_trust':
                                self.ling.trust = min(100, max(0, self.ling.trust + v))
                                self._pending_changes['trust'] = v
                            elif k == 'ling_intimacy':
                                self.ling.intimacy = min(100, max(0, self.ling.intimacy + v))
                                self._pending_changes['intimacy'] = v
                            elif k == 'player_hp':
                                self.player.hp = max(0, min(self.player.max_hp, self.player.hp + v))
                                if v < 0:
                                    self._pending_changes['hp'] = v
                            elif k == 'ling_hp':
                                self.ling.hp = max(0, min(self.ling.max_hp, self.ling.hp + v))
                                if v < 0:
                                    self._pending_changes['hp'] = v
                            elif k == 'morale':
                                self.player.morale = min(100, max(0, self.player.morale + v))
                                self._pending_changes['morale'] = v
                                self.ling.morale = min(100, max(0, self.ling.morale + v))
                            elif k == 'ling_fatigue':
                                self.ling.fatigue = min(100, self.ling.fatigue + v)
                            elif k == 'vehicle_fuel':
                                self.vehicle.fuel = min(self.vehicle.max_fuel, self.vehicle.fuel + v)
                                self._pending_changes['fuel'] = v
                            elif k == 'ling_hunger':
                                self.ling.hunger = max(0, self.ling.hunger - v)
                                self._pending_changes['hunger'] = -v
                            elif k == 'player_hunger':
                                self.player.hunger = max(0, self.player.hunger - v)
                                self._pending_changes['hunger'] = -v

        print("\n" + "=" * 56)
        print(f"第{self.day}天 · 结算")
        print("=" * 56)
        print("——今日资源消耗完毕——")
        print("明日继续冒险。")

    def handle_road_event(self, danger_level):
        """处理路上事件"""
        event_key = RoadEvent.generate_random_event(danger_level)
        event = RoadEvent.EVENTS[event_key]

        print(f"\n⚠ 路上事件：{event['name']}")
        print(event['description'])

        print("\n选择：")
        for i, (choice_text, _) in enumerate(event['choices'], 1):
            print(f"  [{i}] {choice_text}")

        choice_idx = input("\n输入选项编号: ").strip()
        if choice_idx.isdigit():
            choice_idx = int(choice_idx) - 1
            if 0 <= choice_idx < len(event['choices']):
                choice_text, effects = event['choices'][choice_idx]
                print(f"\n你选择：{choice_text}")

                # 战斗触发：选了带 combat:True 的选项 → 进入 BattleFlow
                if effects.get('combat'):
                    self._trigger_combat(event_key, effects.get('difficulty', 'normal'))

                # 应用效果
                if 'trust' in effects:
                    self.ling.trust += effects['trust']
                    feedback = FeedbackInterpreter.interpret_trust_change(effects['trust'], self.ling.trust)
                    if feedback:
                        print(f"  {feedback}")
                if 'food' in effects:
                    print(f"  食物变化：{effects['food']:+.0f}")
                if 'diesel' in effects:
                    self.vehicle.fuel += effects['diesel']
                    print(f"  柴油变化：{effects['diesel']:+.0f}L")
                if 'ammo' in effects:
                    self.ammo_count += effects['ammo']
                    print(f"  弹药变化：{effects['ammo']:+.0f}")

                # 显示凌暮雪反应（规则占位）
                if 'lingmuxue_reaction' in event:
                    print(f"\n凌暮雪：'{event['lingmuxue_reaction']}'")

                # Bridge 动态回应：对玩家的选择做出反应
                self._trigger_road_event_reply(event['name'], event['description'], choice_text)

    def _trigger_node_event(self, node):
        """触发节点专属剧情事件（位置驱动，每个节点多条事件随机抽一条）

        NODE_EVENTS[node.key] 是事件列表，每次从未触发的里随机抽一条；
        全部触发过则重置该节点的记录，允许循环重玩。
        """
        if not hasattr(self, '_triggered_node_events'):
            self._triggered_node_events = {}  # key -> set of triggered event indices

        events = NODE_EVENTS.get(node.key)
        if not events:
            return
        # 兼容：若旧存档里是单条 dict，统一成列表
        if isinstance(events, dict):
            events = [events]

        triggered_set = self._triggered_node_events.setdefault(node.key, set())
        # 全抽完 → 重置，允许重复
        if len(triggered_set) >= len(events):
            triggered_set.clear()

        # 从未触发的索引里随机抽一条
        available = [i for i in range(len(events)) if i not in triggered_set]
        idx = random.choice(available)
        triggered_set.add(idx)
        node_event = events[idx]

        if not node_event.get('description'):
            return

        print("\n" + "-" * 56)
        print(f"【专属事件】{node_event['name']}")
        print("-" * 56)
        print(node_event['description'])

        # 调用 bridge 生成凌暮雪对话，失败降级到 lingmuxue_reaction
        context = {
            'node_key': node.key,
            'location_name': node.name,
            'event_name': node_event['name'],
            'day': self.day,
            'distance': 780 - node.distance if node.distance > 440 else 440 - node.distance,
            'trust': self.ling.trust,
            'weather': self.world.weather,
            'time_phase': self.world.time_phase,
        }
        reply = self.bridge.talk(
            f"我们到{node.name}了。{node_event['description']}",
            context=context,
        )
        if reply:
            print(f"\n凌暮雪：{reply}")
        elif node_event.get('lingmuxue_reaction'):
            print(f"\n凌暮雪：{node_event['lingmuxue_reaction']}")

        print("-" * 56)

    def _trigger_combat(self, event_key, difficulty='normal'):
        """触发战斗：根据事件生成敌人，进入 BattleFlow。"""
        from src.battle_flow import BattleFlow
        from src.enemies import RebelBandit, SovietInfantry, WolfPack

        # 根据事件生成敌人
        enemies = []
        if event_key == 'bandit_roadblock':
            count = 3 if difficulty != 'hard' else 4
            for _ in range(count):
                enemies.append(RebelBandit())
        elif event_key == 'soviet_scout':
            count = 4 if difficulty != 'hard' else 5
            for _ in range(count):
                enemies.append(SovietInfantry())
        elif event_key == 'animal_attack':
            for _ in range(random.randint(3, 5)):
                enemies.append(WolfPack())
        else:
            # 默认：2个土匪
            for _ in range(2):
                enemies.append(RebelBandit())

        # 构造地形（带天气）
        terrain = {
            'name': DALIAN_SHENYANG_ROUTE[self.current_node_index].name,
            'weather': self._weather_for_combat(),
        }

        print(f"\n⚔ 战斗触发！遭遇 {len(enemies)} 个敌人。")
        print(f"地形：{terrain['name']}，天气：{terrain['weather']}")

        # 启动战斗
        flow = BattleFlow(self.player, self.ling, enemies, terrain)
        result = flow.start_battle()

        # 战斗后处理：HP 同步、弹药消耗、信任度变化
        if result['result'] == 'victory':
            print("\n战斗胜利！")
            trust_feedback = FeedbackInterpreter.interpret_trust_change(3, self.ling.trust)
            self.ling.trust += 3  # 一起战斗过，信任+3
            if trust_feedback:
                print(f"  {trust_feedback}")
            # 战利品
            for loot_item in result.get('loot', []):
                loot_name = loot_item.get('name', '未知物资')
                print(f"  拾得：{loot_name}")
        else:
            print("\n战斗失败，你们受了伤。")
            trust_feedback = FeedbackInterpreter.interpret_trust_change(-2, self.ling.trust)
            self.ling.trust -= 2
            if trust_feedback:
                print(f"  {trust_feedback}")

        # 检查玩家是否存活（温度消耗）
        if not self.player.alive:
            print("\n" + "=" * 56)
            print("你牺牲了。")
            print("=" * 56)
            print("\n最后的选择：")
            if self.ling.left_silently:
                print("凌暮雪不再说话。她把车开走了。")
            else:
                print(f"凌暮雪哭着说：「学长，对不起……我没办法救你了。」")
            input("\n按回车退出游戏...")
            return  # 退出 run_day8_to_15，游戏结束

    def _weather_for_combat(self):
        """把世界天气映射成战斗系统天气键。"""
        mapping = {
            '晴': 'clear', '雪': 'snow', '暴风雪': 'blizzard',
            '白毛风': 'whiteout', '冻雨': 'snow', '灰霾': 'clear', '尘暴': 'clear'
        }
        return mapping.get(self.world.weather, 'snow')

    def _trigger_road_event_reply(self, event_name, event_desc, choice_text):
        """路上事件后，凌暮雪对玩家选择做出动态回应。

        优先走 Bridge（LLM），失败降级到 road_chatter 占位规则。
        """
        # 拼成"情境描述"喂给 Bridge，让凌暮雪对选择做出反应
        situation = f"路上刚发生「{event_name}」事件。{event_desc} 玩家选择了「{choice_text}」。"
        context = {
            'weather': self.world.weather,
            'distance': 440 - DALIAN_SHENYANG_ROUTE[self.current_node_index].distance,
            'day': self.day,
            'trust': self.ling.trust,
            'time_phase': self.world.time_phase,
        }
        reply = self.bridge.talk(situation, context=context)
        if reply:
            print(f"\n凌暮雪：{reply}")
        else:
            # 降级：用 road_chatter 的占位规则
            chatter = self.ling.road_chatter(self.world, self.vehicle, self.player, bridge=None)
            print(f"\n凌暮雪：{chatter}")

    def explore_node(self, node):
        """探索节点"""
        print(f"\n探索{node.name}...")
        print(f"可探索区域：{', '.join(node.areas)}")

        # 随机选择一个区域
        area = random.choice(node.areas)
        print(f"你选择探索：{area}")

        # 随机获得物资
        loot = []
        if random.random() < 0.7:
            loot.append('diesel_20L')
            self.inventory.add('diesel_20L', random.randint(1, 3))
        if random.random() < 0.5:
            loot.append('canned_meat')
            self.inventory.add('canned_meat', random.randint(1, 3))
        if random.random() < 0.3:
            loot.append('blanket')
            self.inventory.add('blanket', 1)
        if random.random() < 0.2:
            loot.append('medical')
            self.inventory.add('bandage', random.randint(1, 2))

        if loot:
            print(f"\n获得：{', '.join(loot)}")
        else:
            print("\n什么都没找到。")

        # Bridge 触发：探索后的反思
        self._trigger_explore_reply(node.name, area)

    def _trigger_explore_reply(self, node_name, area):
        """探索后，凌暮雪对刚才的探索做出动态回应。"""
        situation = f"你们刚在{node_name}的{area}探索了一圈，整理了一下手上的物资。"
        context = {
            'weather': self.world.weather,
            'distance': 440 - DALIAN_SHENYANG_ROUTE[self.current_node_index].distance,
            'day': self.day,
            'trust': self.ling.trust,
            'time_phase': self.world.time_phase,
        }
        reply = self.bridge.talk(situation, context=context)
        if reply:
            print(f"\n凌暮雪：{reply}")
        else:
            print("\n凌暮雪：（她看着手中的物资，没说话。）")

    def _trigger_night_reply(self, event_name, event_desc):
        """夜晚事件后，凌暮雪的额外搭话。"""
        situation = f"夜晚扎营，发生了「{event_name}」事件。{event_desc}"
        context = {
            'weather': self.world.weather,
            'distance': 440 - DALIAN_SHENYANG_ROUTE[self.current_node_index].distance,
            'day': self.day,
            'trust': self.ling.trust,
            'time_phase': '夜',
        }
        reply = self.bridge.talk(situation, context=context)
        if reply:
            print(f"\n凌暮雪：{reply}")
        else:
            print("\n（火堆噼啪响着，她靠在车门上没说话。）")

    def handle_night_event(self):
        """夜晚：围篝火自由谈话。

        重写为开放式对话循环：
        - 玩家可反复跟凌暮雪说话
        - 凌的"困倦值"随时间和沉默累积，到阈值强制入睡
        - 凌的"反感度"随玩家选择冷场/冒犯累加，到阈值她会冷下来结束
        - 这两个值不进存档（单晚即清）
        """
        # 当晚情绪状态（每晚重置）
        drowsiness = 0       # 困倦值 0-100，到80强制睡
        aversion = 0         # 反感度 0-100，到70强制结束

        # 1. 夜晚开场：氛围 + 凌暮雪坐到火堆旁
        print("\n" + "=" * 56)
        print(f"第{self.day}天 · 夜晚 · 扎营")
        print("=" * 56)

        # 用 world 天气/时段生成开场氛围
        weather = self.world.weather
        time_phase = self.world.time_phase
        node_name = DALIAN_SHENYANG_ROUTE[self.current_node_index].name

        # 开场氛围（基于天气）
        if weather in ('暴风雪', '白毛风'):
            print(f"\n风把帐篷压得低低的。火堆刚生起来，又被吹歪。{node_name}的夜里只有风声。")
        elif weather == '雪':
            print(f"\n雪压在松枝上，时不时掉一坨。火堆噼啪响。{node_name}的夜很静。")
        else:
            print(f"\n火堆烧得正旺。{node_name}的夜空，没星星，也没月亮。")

        # 凌暮雪坐过来
        if self.ling.left_silently:
            print("\n副驾驶是空的。她的半瓶水还在你这边。")
            print("你一个人坐着。火堆烧到天亮。")
            input("\n按回车度过这一夜...")
            return

        print("\n凌暮雪抱着膝盖坐到火堆旁。她往火里添了一根柴，没看你。")

        # 每日傍晚心情独白（基于 day 数，方案C核心）
        reflection = DAILY_REFLECTIONS.get(self.day)
        if reflection:
            print(reflection)

        # 凌暮雪开场搭话（基于节点专属事件 + 状态）
        opener = self._night_opener(node_name)
        if opener:
            print(f"\n凌暮雪：{opener}")

        # 2. 自由谈话循环
        round_count = 0
        while True:
            round_count += 1

            # 阈值检查：困倦达上限 → 她撑不住睡着
            if drowsiness >= 80:
                print("\n她的头一点一点的。火堆烧得矮了。")
                print("你也撑不住了。")
                break
            # 反感达上限 → 她起身离开火堆
            if aversion >= 70:
                print("\n她没接话。火光照着她的侧脸，她扭开了。")
                print("她钻进副驾驶，把车门带上了。")
                print("夜就这么过去了。")
                break

            print(f"\n〔困倦:{drowsiness:3d}/100 · 心情:{100-aversion:3d}/100〕")

            print("\n[围篝火] 你可以：")
            print("  [t] 跟凌暮雪说话")
            print("  [s] 添柴/拨火（不说话）")
            print("  [q] 钻进睡袋结束这一夜")

            choice = input("\n选择: ").strip().lower()

            if choice == 'q':
                print("\n你钻进睡袋。她在火堆旁又坐了一会儿。")
                break

            if choice == 's':
                # 添柴：纯沉默 → 困倦自然累积（熬夜），但小动作抵消一部分
                # 净困倦 +2，反感 +6（被冷落）
                drowsiness += 2
                aversion += 6
                print("\n你拨了拨火。火星飞起来，又落下去。")
                print("她看了你一眼，又看回火堆。")
                continue

            if choice == 't':
                # 自由对话：玩家随便说，凌通过 bridge 回应
                player_input = input("\n你：").strip()
                if not player_input:
                    print("你张了张嘴，没说出来。")
                    aversion += 4
                    drowsiness += 2
                    continue

                # 上下文喂给 bridge
                context = {
                    'scene': 'campfire_night',
                    'node_name': node_name,
                    'day': self.day,
                    'weather': weather,
                    'time_phase': time_phase,
                    'trust': self.ling.trust,
                    'drowsiness': drowsiness,
                    'aversion': aversion,
                    'round': round_count,
                }
                reply = self.bridge.talk(player_input, context=context)
                if reply:
                    print(f"\n凌暮雪：{reply}")
                else:
                    # 降级到 lingmuxue.talk 占位规则
                    fallback = self.ling.talk(player_input, bridge=None, context=context)
                    print(f"\n凌暮雪：{fallback}")

                # 说话比沉默累：困倦 +5
                drowsiness += 5
                # 对话本身降反感（被回应了）
                aversion = max(0, aversion - 4)
                continue

            # 无效选项 → 沉默累积困倦
            print("（无效选项）")
            drowsiness += 3

        # 3. 夜晚收尾：休息效果
        print("\n" + "-" * 56)
        if drowsiness >= 80 or drowsiness >= 60:
            # 睡得还行
            self.player.fatigue = max(0, self.player.fatigue - 25)
            self.ling.fatigue = max(0, self.ling.fatigue - 25)
            morale_feedback = FeedbackInterpreter.interpret_morale_change(3, self.ling.morale)
            self.ling.morale = min(100, self.ling.morale + 3)
            print("你们睡了。睡得还行。")
            if morale_feedback:
                print(f"  {morale_feedback}")
        else:
            # 睡得不好
            self.player.fatigue = max(0, self.player.fatigue - 8)
            morale_feedback = FeedbackInterpreter.interpret_morale_change(-2, self.ling.morale)
            self.ling.morale = max(0, self.ling.morale - 2)
            if morale_feedback:
                print(f"  {morale_feedback}")
            print("夜太短。你们没怎么睡。")

        if aversion >= 60:
            trust_feedback = FeedbackInterpreter.interpret_trust_change(-3, self.ling.trust)
            self.ling.trust = max(0, self.ling.trust - 3)
            if trust_feedback:
                print(f"  {trust_feedback}")
            print("凌暮雪没跟你道晚安。")
        else:
            trust_feedback = FeedbackInterpreter.interpret_trust_change(1, self.ling.trust)
            self.ling.trust = min(100, self.ling.trust + 1)
            if trust_feedback:
                print(f"  {trust_feedback}")
            print(f"\n凌暮雪：'……晚安。'")
        print("-" * 56)
        input("\n按回车迎接天亮...")

    def _night_opener(self, node_name: str):
        """夜晚开场：基于当前节点生成凌暮雪的开场搭话。
        优先 bridge，降级到 lingmuxue.road_chatter 占位。
        """
        context = {
            'scene': 'campfire_night_opener',
            'node_name': node_name,
            'day': self.day,
            'weather': self.world.weather,
            'trust': self.ling.trust,
            'time_phase': self.world.time_phase,
        }
        opener_prompt = f"在{node_name}过夜。你坐在火堆旁，刚生起火。"
        try:
            reply = self.bridge.talk(opener_prompt, context=context)
            if reply:
                return reply
        except Exception:
            pass
        # 降级
        return self.ling.road_chatter(self.world, self.vehicle, self.player, bridge=None)

    def show_status(self):
        """显示状态"""
        print("\n" + "=" * 56)
        print("【详细状态】")
        print("=" * 56)
        print(f"\n玩家：{self.player.name}")
        print(f"  HP: {self.player.hp:.0f}")
        print(f"  体温: {self.player.temperature:.1f}°C")
        print(f"  饥饿: {self.player.hunger:.0f}")
        print(f"  口渴: {self.player.thirst:.0f}")
        print(f"  精神: {self.player.morale:.0f}")

        print(f"\n凌暮雪：")
        print(f"  HP: {self.ling.hp:.0f}")
        print(f"  信任度: {self.ling.trust:.0f}")
        print(f"  精神: {self.ling.morale:.0f}")

        print(f"\n解放牌卡车：")
        print(f"  车况: {self.vehicle.hull:.0f}%")
        print(f"  柴油: {self.vehicle.fuel:.1f}L")

        print(f"\n位置：{DALIAN_SHENYANG_ROUTE[self.current_node_index].name}")
        print(f"距离沈阳：{440 - DALIAN_SHENYANG_ROUTE[self.current_node_index].distance:.0f}km")

        print(f"\n弹药: {self.ammo_count}")
        print(f"有枪: {'是' if self.player_has_gun else '否'}")

        print(f"\n{self.inventory.status_line()}")

    def handle_talk(self):
        """手动对话：玩家主动跟凌暮雪说话。"""
        if self.ling.left_silently:
            print("\n（副驾驶空着。她的半瓶水还在你这边。）")
            return

        # 如果是手动对话，玩家说的话是临时输入
        player_input = input("\n跟凌暮雪说话: ").strip()
        if not player_input:
            print("你没有说话。")
            return

        # 优先使用 Bridge 动态生成回应
        context = {
            'weather': self.world.weather,
            'distance': 440 - DALIAN_SHENYANG_ROUTE[self.current_node_index].distance,
            'day': self.day,
            'trust': self.ling.trust,
            'time_phase': self.world.time_phase,
        }
        reply = self.ling.talk(player_input, bridge=self.bridge, context=context)
        print(f"\n凌暮雪：{reply}")

    def _trigger_shenyang_transit(self):
        """沈阳中转过场：阶段性结局文本 + 继续北上选项"""
        print("\n" + "=" * 56)
        print("【中转结局·沈阳】")
        print("=" * 56)
        print("\n你们停在铁西的废墟旁。解放牌卡车引擎还在响。")
        print("凌暮雪没下车。她握着你的手，手心冰凉。")
        print("远处，沈阳军区的岗楼还站着。")
        print("\n'……到了。'她说。")
        print("'……但这不是终点。'")
        print("\n你看着北方的路。长春。你父亲在那里。")
        print("\n[1] 继续北上长春")
        print("[2] 在沈阳停留（休整一晚）")

        choice = input("\n选择: ").strip()
        if choice == '2':
            print("\n你们在沈阳住了一晚。")
            self.player.fatigue = max(0, self.player.fatigue - 30)
            self.ling.fatigue = max(0, self.ling.fatigue - 30)
            self.vehicle.fuel = min(self.vehicle.max_fuel, self.vehicle.fuel + 50)
            print("疲劳恢复，油补满。")

        print("\n" + "=" * 56)
        print("第二天，你们继续北上。")
        print("=" * 56)

    def run_shenyang_to_changchun(self):
        """Day 16-22: 沈阳→长春"""
        print("\n" + "=" * 56)
        print("第16天 · 沈阳→长春段开始")
        print("=" * 56)

        # 制空权丢失开场
        print("\n天空中传来引擎轰鸣。你抬头——一架Su-25低空掠过，刺破云层。")
        print("无线电里再没有我方飞机的声音。")
        print("从今天起，制空权丢失。苏军彻底控制了天空。")
        self.world.air_superiority_lost = True
        self.day = 16

        while self.current_node_index < len(SHENYANG_CHANGCHUN_ROUTE) - 1:
            current_node = SHENYANG_CHANGCHUN_ROUTE[self.current_node_index]
            next_node = SHENYANG_CHANGCHUN_ROUTE[self.current_node_index + 1]
            distance = next_node.distance - current_node.distance

            print(f"\n{'=' * 56}")
            print(f"第{self.day}天 · {current_node.name}")
            print(f"下一站：{next_node.name}（{distance}km，危险 {next_node.danger}/5）")
            print(f"{'=' * 56}")

            # 节点内选择循环：直到选 [n] 成功前进才跳出
            advanced = False
            while not advanced:
                print(f"\n当前位置：{current_node.name} | 柴油 {self.vehicle.fuel:.1f}L | 距长春 {780 - current_node.distance:.0f}km")
                print("  [e] 探索（收集物资，花时间，不前进）")
                print("  [t] 跟凌暮雪说话")
                print("  [s] 查看状态")
                print("  [a] 查看天空")
                print("  [n] 继续前进到下一站")

                choice = input("\n选择: ").strip().lower()

                if choice == 'e':
                    self.explore_node(current_node)
                    # 探索花时间，推进到夜晚
                    self.handle_night_event()
                    self.day += 1
                    input("\n按回车继续...")
                elif choice == 't':
                    self.handle_talk()
                    input("\n按回车继续...")
                elif choice == 's':
                    self.show_status()
                elif choice == 'a':
                    self._check_sky()
                elif choice == 'n':
                    fuel_cost = distance * 0.5  # 0.5L/km
                    if self.vehicle.fuel < fuel_cost:
                        print(f"\n⚠ 柴油不足（需要 {fuel_cost:.1f}L，剩 {self.vehicle.fuel:.1f}L）")
                        print("先探索（e）找柴油。")
                        continue
                    # 检查天气禁行
                    mods = self.world.advance_modifiers()
                    if not mods["can_advance"]:
                        print(f"\n⚠ {self.world.weather}禁行：{WEATHER_TABLE[self.world.weather]['threat']}")
                        print("只能等天气转好或探索。")
                        self.handle_night_event()
                        self.day += 1
                        input("\n按回车继续...")
                        continue
                    # 前进：扣油 + 路上事件 + 推进距离 + 推进时间 + 夜晚
                    print(f"\n你踩下油门。解放牌卡车驶入风雪，消耗柴油 {fuel_cost:.1f}L。")
                    self.vehicle.fuel -= fuel_cost
                    # 路上事件（60%概率）
                    if random.random() < 0.6:
                        self.handle_road_event(next_node.danger)
                    # 空袭触发（制空权丢失后30%概率）
                    if self.world.air_superiority_lost and random.random() < 0.3:
                        self._trigger_road_airstrike()
                    # 前进距离
                    result = self.world.advance_km(distance)
                    print(f"你们到达了{next_node.name}。")

                    # 节点专属剧情锚点
                    self._trigger_node_event(next_node)
                    self.current_node_index += 1
                    # 推进时间到夜晚
                    self.world.advance_time(3)
                    self.handle_night_event()
                    self.day += 1

                    # 四平节点额外触发骑兵伏击
                    if next_node.key == 'siping':
                        self._trigger_cavalry_ambush()

                    # 检查是否到长春
                    if self.world.arrived or self.current_node_index >= len(SHENYANG_CHANGCHUN_ROUTE) - 1:
                        self._trigger_changchun_ending()
                        return

                    input("\n按回车进入下一阶段...")
                    advanced = True
                else:
                    print("（无效选项）")

    def _check_sky(self):
        """查看天空选项"""
        if self.world.air_superiority_lost:
            print("\n你抬头看天。云层很低，偶尔有Su-25的剪影掠过。")
            print("凌暮雪也抬头看了一眼：'……它们还在上面。'")
        else:
            print("\n天空很干净，只有云。暂时安全。")

    def _trigger_road_airstrike(self):
        """路上空袭事件（非战斗）"""
        print("\n" + "=" * 56)
        print("【空袭警报】")
        print("=" * 56)
        print("天空中传来引擎轰鸣。Su-25 正在低空接近！")
        print("你只有几秒钟做出反应……")

        print("\n[1] 盖帆布伪装（车损-15%，油损-5L）")
        print("[2] 弃车藏林（车损-5%，油损-15L，HP 0-3）")
        print("[3] 硬冲（车损-30%，油损-20L，HP 3-8，30%死亡）")

        choice = input("\n选择: ").strip()

        if choice == '1':
            self.vehicle.hull -= 0.15
            self.vehicle.fuel -= 5
            print("\n你盖紧帆布，锁死刹车。Su-25 低空掠过，火箭弹在后方爆炸。")
        elif choice == '2':
            self.vehicle.hull -= 0.05
            self.vehicle.fuel -= 15
            dmg = random.randint(0, 3)
            self.player.take_damage(dmg, kind='空袭弹片')
            print(f"\n你弃车藏林。轮胎被击中。你受了{dmg}点伤。")
        elif choice == '3':
            self.vehicle.hull -= 0.30
            self.vehicle.fuel -= 20
            dmg = random.randint(3, 8)
            self.player.take_damage(dmg, kind='空袭弹片')
            if random.random() < 0.3:
                print(f"\n你硬冲。挡风玻璃碎裂。你受了{dmg}点伤。")
                print("……你倒下了。")
                self.player.hp = 0
            else:
                print(f"\n你硬冲。受了{dmg}点伤，但活下来了。")

        print(f"车况: {self.vehicle.hull*100:.0f}% | 油箱: {self.vehicle.fuel:.1f}L | HP: {self.player.hp:.0f}")

    def _trigger_cavalry_ambush(self):
        """骑兵伏击苏军车队事件（第三方，非战斗）"""
        print("\n" + "=" * 56)
        print("【骑兵伏击】")
        print("=" * 56)
        print("你在公路上看见一片黑压压的骑兵队伍——头戴红五星，腰跨马刀。")
        print("他们埋伏在树林边缘，等待目标。远处，一辆苏军BTR-60开过来。")
        print("\n一个解放军少尉向你招手。'要不要帮忙？'")

        print("\n[1] 协助伏击（信任度↑，骑兵赠物资）")
        print("[2] 旁观（无变化）")
        print("[3] 趁乱捡装备（获苏军物资，信任度微降）")
        print("[4] 绕路（时间延迟 day+1）")

        choice = input("\n选择: ").strip()

        if choice == '1':
            trust_feedback = FeedbackInterpreter.interpret_trust_change(5, self.ling.trust)
            self.ling.trust += 5
            print("\n你协助骑兵伏击。苏军车队被歼灭。")
            if trust_feedback:
                print(f"  {trust_feedback}")
            print("骑兵少尉赠你一些物资。")
            self.vehicle.fuel += 20
            trust_feedback2 = FeedbackInterpreter.interpret_trust_change(3, self.ling.trust)
            self.ling.trust += 3
            if trust_feedback2:
                print(f"  {trust_feedback2}")
            self.world.father_clue_found = True  # 解锁父亲线索
            print("'听说长春第一机床厂那边有个人在找你女儿。'他说。")
        elif choice == '2':
            print("\n你在旁边看着。骑兵伏击成功。")
        elif choice == '3':
            self.vehicle.fuel += 30
            trust_feedback = FeedbackInterpreter.interpret_trust_change(-2, self.ling.trust)
            self.ling.trust -= 2
            if trust_feedback:
                print(f"  {trust_feedback}")
            print("\n你趁乱捡了些苏军物资。骑兵少尉看了你一眼，没说什么。")
        elif choice == '4':
            self.day += 1
            print("\n你绕路走了一天。")

    def run_changchun_to_harbin(self):
        """Day 23-30: 长春→哈尔滨"""
        print("\n" + "=" * 56)
        print("第23天 · 长春→哈尔滨段开始")
        print("=" * 56)

        # 长春出发
        print("\n你们从长春出发，继续北上。")
        print("凌暮雪握着你的手，声音很轻：")
        print("'……他在哈尔滨。我们必须找到他。'")

        while self.current_node_index < len(CHANGCHUN_HARBIN_ROUTE) - 1:
            current_node = CHANGCHUN_HARBIN_ROUTE[self.current_node_index]
            next_node = CHANGCHUN_HARBIN_ROUTE[self.current_node_index + 1]
            distance = next_node.distance - current_node.distance

            print(f"\n{'=' * 56}")
            print(f"第{self.day}天 · {current_node.name}")
            print(f"下一站：{next_node.name}（{distance}km，危险 {next_node.danger}/5）")
            print(f"{'=' * 56}")

            # 节点内选择循环：直到选 [n] 成功前进才跳出
            advanced = False
            while not advanced:
                print(f"\n当前位置：{current_node.name} | 柴油 {self.vehicle.fuel:.1f}L | 距哈尔滨 {1060 - current_node.distance:.0f}km")
                print("  [e] 探索（收集物资，花时间，不前进）")
                print("  [t] 跟凌暮雪说话")
                print("  [s] 查看状态")
                print("  [a] 查看天空")
                print("  [n] 继续前进到下一站")

                choice = input("\n选择: ").strip().lower()

                if choice == 'e':
                    self.explore_node(current_node)
                    # 探索花时间，推进到夜晚
                    self.handle_night_event()
                    self.day += 1
                    input("\n按回车继续...")
                elif choice == 't':
                    self.handle_talk()
                    input("\n按回车继续...")
                elif choice == 's':
                    self.show_status()
                elif choice == 'a':
                    self._check_sky()
                elif choice == 'n':
                    fuel_cost = distance * 0.5  # 0.5L/km
                    if self.vehicle.fuel < fuel_cost:
                        print(f"\n⚠ 柴油不足（需要 {fuel_cost:.1f}L，剩 {self.vehicle.fuel:.1f}L）")
                        print("先探索（e）找柴油。")
                        continue
                    # 检查天气禁行
                    mods = self.world.advance_modifiers()
                    if not mods["can_advance"]:
                        print(f"\n⚠ {self.world.weather}禁行：{WEATHER_TABLE[self.world.weather]['threat']}")
                        print("只能等天气转好或探索。")
                        self.handle_night_event()
                        self.day += 1
                        input("\n按回车继续...")
                        continue
                    # 前进：扣油 + 路上事件 + 推进距离 + 推进时间 + 夜晚
                    print(f"\n你踩下油门。解放牌卡车驶入风雪，消耗柴油 {fuel_cost:.1f}L。")
                    self.vehicle.fuel -= fuel_cost
                    # 路上事件（60%概率）
                    if random.random() < 0.6:
                        self.handle_road_event(next_node.danger)
                    # 空袭触发（制空权丢失后30%概率）
                    if self.world.air_superiority_lost and random.random() < 0.3:
                        self._trigger_road_airstrike()
                    # 前进距离
                    result = self.world.advance_km(distance)
                    print(f"你们到达了{next_node.name}。")

                    # 节点专属剧情锚点
                    self._trigger_node_event(next_node)
                    self.current_node_index += 1
                    # 推进时间到夜晚
                    self.world.advance_time(3)
                    self.handle_night_event()
                    self.day += 1

                    # 到达哈尔滨时触发围城阶段
                    if next_node.key == 'harbin':
                        print("\n" + "=" * 56)
                        print("你们到达哈尔滨郊外。")
                        print("=" * 56)
                        print("\n城市被炮火摧毁。远处传来枪声和爆炸声。")
                        print("凌暮雪握紧你的手：")
                        print("'……他在里面。我们必须进去。'")
                        print("\n哈尔滨围城阶段开始。")
                        self.run_harbin_siege()
                        return

                    input("\n按回车进入下一阶段...")
                    advanced = True
                else:
                    print("（无效选项）")

    def _show_branch_selection(self):
        """显示分支选择界面"""
        print("\n" + "=" * 56)
        print("【命运抉择】")
        print("=" * 56)
        print("\n哈尔滨围城结束。你必须做出选择——接下来去哪里？")

        available_branches = []
        branch_num = 1

        # 1. 平壤分支
        pb = PyongyangBranch()
        korea_rel = self.harbin.agent_relations.get('korea', 0)
        if pb.can_unlock(self.ling.trust, korea_rel, True):
            print(f"  [{branch_num}] 平壤（朝鲜） - 中朝补给线，韩国特种部队威胁")
            available_branches.append('pyongyang')
            branch_num += 1
        else:
            print("  [锁] 平壤（需要：朝鲜特工关系≥65 + 信任度≥70）")

        # 2. 库页岛分支
        sb = SakhalinBranch()
        ling_intimacy = getattr(self.ling, 'intimacy', 0)
        japan_rel = self.harbin.agent_relations.get('japan', 0)
        cia_rel = self.harbin.agent_relations.get('cia', 0)
        if sb.can_unlock(ling_intimacy, self.ling.trust, japan_rel, cia_rel):
            print(f"  [{branch_num}] 库页岛 - 渡海生存，亲密度考验")
            available_branches.append('sakhalin')
            branch_num += 1
        else:
            print("  [锁] 库页岛（需要：日本/CIA关系≥65 + 亲密度≥70 + 信任度≥40）")

        # 3. 海参崴分支
        vb = VladivostokBranch()
        soviet_rel = self.harbin.agent_relations.get('soviet', 0)
        china_rel = self.harbin.agent_relations.get('china', 0)
        if vb.can_unlock(soviet_rel, china_rel, self.ling.trust, ling_intimacy):
            print(f"  [{branch_num}] 海参崴 - KGB线，安全期后解放军追捕")
            available_branches.append('vladivostok')
            branch_num += 1
        else:
            print("  [锁] 海参崴（需要：KGB关系≥65 + 解放军关系<40）")

        # 4. 北京·毛派分支
        bm = BeijingMaoBranch()
        conspiracy_discovered = getattr(self.harbin, 'conspiracy_discovered', False)
        if bm.can_unlock(self.harbin.rebel_territory, china_rel, self.ling.trust, ling_intimacy, conspiracy_discovered):
            print(f"  [{branch_num}] 北京·毛派 - 殉道线，'就算是受审，我也要和你一起死'")
            available_branches.append('beijing_mao')
            branch_num += 1
        else:
            print("  [锁] 北京·毛派（需要：造反派地盘<20 + 总参二局≥70 + 双≥80）")

        # 5. 北京·造反派分支
        br = BeijingRebelBranch()
        rebel_rel = self.harbin.agent_relations.get('rebel', 0)
        if br.can_unlock(rebel_rel, self.harbin.pla_strength, self.harbin.soviet_pressure):
            print(f"  [{branch_num}] 北京·造反派 - 伪军线，'表忠心大会'")
            available_branches.append('beijing_rebel')
            branch_num += 1
        else:
            print("  [锁] 北京·造反派（需要：造反派关系≥70 + PLA战力<20 + 苏军压力<30）")

        # 6. 留在哈尔滨分支（始终可用）
        print(f"  [{branch_num}] 留在哈尔滨 - 100天围城生存")
        available_branches.append('harbin_stay')
        branch_num += 1

        # 7. 日本/美国分支
        ju = JapanUSABranch()
        visa_obtained = getattr(self, 'visa_obtained', False)
        taiwan_rel = self.harbin.agent_relations.get('taiwan', 0)
        usa_rel = self.harbin.agent_relations.get('usa', 0)
        if ju.can_unlock(ling_intimacy, taiwan_rel, usa_rel, japan_rel, visa_obtained):
            print(f"  [{branch_num}] 日本/美国 - 出国线，技能决定结局")
            available_branches.append('japan_usa')
            branch_num += 1
        else:
            print("  [锁] 日本/美国（需要：签证 + 亲密度≥80 + 台/美/日≥65）")

        print("\n" + "=" * 56)

        # 玩家选择
        while True:
            choice = input("\n选择分支编号: ").strip()
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(available_branches):
                    return available_branches[idx]
            print("无效选择，请重新输入。")

    def _run_pyongyang(self):
        """平壤分支"""
        from src.pyongy_branch import PyongyangBranch
        from src.feedback_interpreter import FeedbackInterpreter

        self.pyongyang = PyongyangBranch()

        print("\n" + "=" * 56)
        print("【平壤分支 - 中朝特别补给线】")
        print("=" * 56)
        print("\n你经哈尔滨离开中国，南下朝鲜平壤。")
        print("你的身份是中朝特别补给线的一员。")
        print("危险：苏军空天军战略轰炸、红海军导弹、韩国特种部队。")
        print("\n凌暮雪看着窗外飞过的云层：'……但我们真的能活下来吗？'")
        print("你握住她的手：'无论去哪里，我都会保护你。'")

        self.pyongyang.supplies_protected = 0

        while self.pyongyang.supplies_protected < self.pyongyang.supplies_total:
            # 推进一次补给任务
            self.pyongyang.supplies_protected += 1

            print("\n" + "=" * 56)
            print(f"【补给任务 {self.pyongyang.supplies_protected}/{self.pyongyang.supplies_total}】")
            print("=" * 56)

            # 随机检查是否有轰炸或导弹
            apply_damage = True

            # 战略轰炸概率 30%
            bombing_chance = random.random()
            if bombing_chance < 0.30:
                print("\n【预警】雷达显示苏军战略轰炸机群正在接近...")
                can_avoid = self.pyongyang.check_bombing(self.player)

                print("\n  [1] 准确判断轰炸路线，提前规避")
                print("  [2] 侦察不够仔细，无法预判")

                choice = input("\n选择: ").strip()

                if choice == '1' and can_avoid:
                    self.pyongyang.apply_bombing_damage(self, avoided=True)
                    feedback = FeedbackInterpreter.interpret_morale_change(8, self.player.morale)
                    print(feedback)
                else:
                    self.pyongyang.apply_bombing_damage(self, avoided=False)
                    feedback = FeedbackInterpreter.interpret_morale_change(-8, self.player.morale)
                    print(feedback)
                apply_damage = False

            # 导弹概率 20%
            missile_chance = random.random()
            if not apply_damage and missile_chance < 0.20:
                print("\n【预警】红海军导弹来袭...")
                can_avoid = self.pyongyang.check_missile(self.player)

                print("\n  [1] 破解制导信号，成功规避")
                print("  [2] 信号加密太强，无法破解")

                choice = input("\n选择: ").strip()

                if choice == '1' and can_avoid:
                    self.pyongyang.apply_missile_damage(self, avoided=True)
                    feedback = FeedbackInterpreter.interpret_morale_change(10, self.player.morale)
                    print(feedback)
                else:
                    self.pyongyang.apply_missile_damage(self, avoided=False)
                    feedback = FeedbackInterpreter.interpret_morale_change(-15, self.player.morale)
                    print(feedback)

            # 如果没有被轰炸/导弹，补给任务算完成
            if apply_damage:
                feedback = FeedbackInterpreter.interpret_trust_change(3, self.ling.trust)
                print(feedback)
                feedback = FeedbackInterpreter.interpret_intimacy_change(3, self.ling.intimacy)
                print(feedback)

            # 检查凌暮雪状态
            if self.ling.hp <= 0:
                print("\n【结局 - 抛弃】")
                print("途中心力交瘁，凌暮雪选择了……")
                print("你活下来了，但你失去了一切。")
                return

            if self.player.hp <= 0:
                print("\n【结局 - 牺牲】")
                print("你倒在了补给线上。凌暮雪……不知所踪。")
                return

            # 进入下一轮前询问是否继续
            if self.pyongyang.supplies_protected < self.pyongyang.supplies_total:
                input("按回车继续下一轮补给...")

        # 所有补给完成，到达平壤
        print("\n" + "=" * 56)
        print("【结局 - 平壤终点】")
        print("=" * 56)
        print("\n你们终于到达了平壤。")
        print(f"成功运输了 {self.pyloomberg.supplies_protected} 批补给。")

        # 判定结局
        if self.player.professional_level >= 5 or self.ling.professional_level >= 5:
            ending = """【专业专家结局】

你们在平壤站稳了脚跟，凭借你的专业技能和凌暮雪的技术支持，你们很快被情报机构赏识。

十年后，你在国际媒体上看到了两个人——一个是某国首屈一指的算法经济学家，另一个是某顶级 AI 企业的CTO。

你们都活下来了。而且，都很厉害。

凌暮雪拍着你的肩膀，笑着说：「……学长，你真的很棒。」

（完）"""
        elif self.player.professional_level >= 3 and self.ling.professional_level >= 3:
            ending = """【工程师结局】

你们在平壤留下了足迹。虽然算不上惊天动地，但你们都活下来了。

凌暮雪：「……至少我们还在一起，对吧？」

（完）"""
        else:
            ending = """【流浪结局】

平壤并不是终点，而是另一段逃离的开始。

两人身上穷得只剩下钱。凌暮雪拉着你的手，笑着说：「那就……去哪里都好。」

（完）"""

        print(ending)

    def _run_sakhalin(self):
        """库页岛分支"""
        from src.sakhalin_branch import SakhalinBranch
        from src.feedback_interpreter import FeedbackInterpreter

        self.sakhalin = SakhalinBranch()

        print("\n" + "=" * 56)
        print("【库页岛分支 - 渡海生存】")
        print("=" * 56)
        print("\n你决定前往库页岛，穿越西伯利亚的冻土和鞑靼海峡的风暴。")
        print("凌暮雪握紧你的手：'……只要能和你在一起，哪里都可以。'")

        # 渡海准备
        print("\n【渡海准备】你们开始准备渡海的物资。")
        print("需要的：燃油、食物、御寒装备、船只。")
        input("\n按回车开始渡海...")

        # 渡海主循环
        while self.sakhalin.sea_crossing_progress < 100:
            # 每回合推进渡海进度
            progress_gain = random.randint(10, 20)
            self.sakhalin.sea_crossing_progress = min(100, self.sakhalin.sea_crossing_progress + progress_gain)
            print(f"\n【渡海进度】{self.sakhalin.sea_crossing_progress}/100")

            # 1. 渡海士气流失
            ok, fail_msg = self.sakhalin.apply_sea_crossing_morale_loss(self)
            if not ok:
                print(f"\n【结局 - 精神崩溃】{fail_msg}")
                print("渡海失败。你们没能到达库页岛。")
                return

            # 2. 暴风雪事件 25% 概率
            if random.random() < 0.25:
                print("\n【事件】天空暗了下来，暴风雪来袭...")
                survived = self.sakhalin.check_storm_survival(self)
                print("  [1] 全力抵御暴风雪")
                print("  [2] 躲避等待暴风雪过去")
                choice = input("\n选择: ").strip()
                if choice == '1':
                    self.sakhalin.apply_storm_damage(self, survived=survived)
                    feedback = FeedbackInterpreter.interpret_morale_change(-5 if not survived else 5, self.player.morale)
                    print(feedback)
                else:
                    print("你们躲在船舱里，等暴风雪过去。")
                    self.sakhalin.apply_storm_damage(self, survived=True)

            # 3. 苏联巡逻 20% 概率
            if random.random() < 0.20:
                print("\n【事件】远处出现苏联边防军的巡逻队...")
                can_avoid = self.sakhalin.check_patrol_avoid(self.player)
                print("  [1] 谈判或潜行规避")
                print("  [2] 直接暴露")
                choice = input("\n选择: ").strip()
                if choice == '1' and can_avoid:
                    self.sakhalin.apply_patrol_consequence(self, avoided=True)
                    feedback = FeedbackInterpreter.interpret_trust_change(2, self.ling.trust)
                    print(feedback)
                else:
                    self.sakhalin.apply_patrol_consequence(self, avoided=False)
                    feedback = FeedbackInterpreter.interpret_morale_change(-8, self.player.morale)
                    print(feedback)

            # 4. 玩家可主动支持凌暮雪
            if self.ling.morale < 50:
                print("\n凌暮雪的精神值很低，她需要你的支持。")
                print("  [1] 主动安慰凌暮雪")
                print("  [2] 让她自己冷静一下")
                choice = input("\n选择: ").strip()
                if choice == '1':
                    if self.sakhalin.player_support_ling(self):
                        feedback = FeedbackInterpreter.interpret_intimacy_change(5, self.ling.intimacy)
                        print(feedback)

            # 5. 凌暮雪自动支持玩家（基于亲密度）
            self.sakhalin.ling_auto_support(self)

            # 检查死亡
            if self.player.hp <= 0 or self.ling.hp <= 0:
                print("\n【结局 - 渡海身亡】")
                print("渡海途中，有人倒下了。库页岛还在远方。")
                return

            input("\n按回车继续渡海...")

        # 渡海完成
        self.sakhalin.sea_crossing_complete = True
        print("\n" + "=" * 56)
        print("【结局 - 抵达库页岛】")
        print("=" * 56)
        print("\n你们终于看到了库页岛的海岸线。")
        print("凌暮雪靠在你肩上：'……学长，我们到了。'")
        print("在这片陌生的土地上，你们开始了新的生活。")
        print(f"渡海统计：抵御暴风雪 {self.sakhalin.storm_survived} 次，"
              f"规避巡逻 {self.sakhalin.patrol_avoided} 次，"
              f"互相支持 {self.sakhalin.support_count} 次。")
        print("\n你们活下来了。")

    def _run_vladivostok(self):
        """海参崴分支"""
        from src.vladivostok_branch import VladivostokBranch
        from src.feedback_interpreter import FeedbackInterpreter

        self.vladivostok = VladivostokBranch()

        print("\n" + "=" * 56)
        print("【海参崴分支 - KGB线】")
        print("=" * 56)
        print("\n你选择前往海参崴。KGB给了你暂时的庇护。")
        print("但你知道，这只是暴风雨前的宁静...")
        print("\n凌暮雪警惕地看着四周：'……这里真的安全吗？'")
        print("你拍拍她的手：'暂时安全。先休整一下。'")

        # 安全区
        while self.vladivostok.day_in_safe_zone < 7:
            self.vladivostok.advance_safe_zone()

            print("\n" + "=" * 56)
            print(f"【安全期 Day {self.vladivostok.day_in_safe_zone}/7】")
            print("=" * 56)

            # 休整选项
            print("你在海参崴休整，补充物资。")
            print("凌暮雪：'……我们还能逃出去吗？'")
            feedback = FeedbackInterpreter.interpret_intimacy_change(2, self.ling.intimacy)
            print(feedback)

            if self.vladivostok.day_in_safe_zone == 6:
                input("\n按回车进入最后一天安全期...")

        # 追捕期开始
        self.vladivostok.increase_hunt_intensity()
        print("\n" + "=" * 56)
        print("【追捕期 - Day 8】")
        print("=" * 56)
        print("⚠ 解放军发现了你的身份。追捕开始！")
        print("道路被封锁，所有人都会被追捕。")

        while True:
            # 1. 推进追捕强度
            if random.random() < 0.3:
                self.vladivostok.increase_hunt_intensity()
                print(f"\n追捕强度提升：{self.vladivostok.hunt_intensity}/100")

            # 2. 伏击事件 40% 概率
            if random.random() < 0.40:
                print("\n【事件】解放在军游击队伏击了你们！")
                can_escape = self.vladivostok.check_ambush(self.player)
                print("  [1] 冲出伏击圈")
                print("  [2] 躲藏躲避")
                choice = input("\n选择: ").strip()
                if choice == '1' and can_escape:
                    self.vladivostok.apply_ambush_consequence(self, escaped=True)
                    feedback = FeedbackInterpreter.interpret_morale_change(5, self.player.morale)
                    print(feedback)
                else:
                    self.vladivostok.apply_ambush_consequence(self, escaped=False)
                    feedback = FeedbackInterpreter.interpret_morale_change(-10, self.player.morale)
                    print(feedback)

            # 3. 队友叛变（追捕强度 > 40 时）
            if (self.vladivostok.hunt_intensity > 40 and
                    not self.vladivostok.hunt_started and
                    random.random() < 0.3):
                self.vladivostok.check_teammate_defection(self)

            # 4. 检查胜利条件
            if self.vladivostok.hunt_intensity >= 100:
                print("\n【结局 - 彻底暴露】")
                print("解放军已经全面追捕你们，无处可逃。")
                print("最终，你们被游击队包围……")
                return

            # 5. 检查生存
            if self.player.hp <= 0 or self.ling.hp <= 0:
                print("\n【结局 - 被追捕击杀】")
                print("追捕中，有人倒下了。")
                return

            self.vladivostok.day_in_safe_zone += 1
            input("\n按回车继续...")

    def _run_beijing_mao(self):
        """北京·毛派分支"""
        from src.beijing_mao_branch import BeijingMaoBranch
        from src.feedback_interpreter import FeedbackInterpreter

        self.beijing_mao = BeijingMaoBranch()

        print("\n" + "=" * 56)
        print("【北京·毛派分支 - 殉道线】")
        print("=" * 56)
        print("\n你决定南下北京，揭露造反派的阴谋。")
        print("凌暮雪看着你：'就算是受审，我也要和你一起死。'")
        print("\n你们踏上了南下北京的旅途。")

        # 路上推演
        while True:
            self.beijing_mao.advance_day()

            print("\n" + "=" * 56)
            print(f"【南下北京 - Day {self.beijing_mao.days_on_road}】")
            print("=" * 56)

            # 1. 绑架尝试（每2天40%概率）
            if self.beijing_mao.check_kidnap_attempt(self):
                print("\n【事件】前方出现造反派的小队！")
                print("他们正盯着凌暮雪，似乎想绑架她……")
                print("  [1] 护住凌暮雪，与造反派交战")
                print("  [2] 制造混乱，掩护凌暮雪逃跑")
                print("  [3] 交出让路，保凌暮雪安全")
                choice = input("\n选择: ").strip()

                if choice == '1':
                    # 战斗护人
                    self.beijing_mao.apply_kidnap_attempt(self, prevented=True)
                    feedback = FeedbackInterpreter.interpret_trust_change(10, self.ling.trust)
                    print(feedback)
                    feedback = FeedbackInterpreter.interpret_intimacy_change(8, self.ling.intimacy)
                    print(feedback)
                    print("凌暮雪：'……谢谢你救我。邪恶的人居然会为了她做到这一步。'")
                elif choice == '2':
                    # 制造混乱
                    success = random.random() < 0.8
                    self.beijing_mao.apply_kidnap_attempt(self, prevented=success)
                    if success:
                        feedback = FeedbackInterpreter.interpret_intimacy_change(6, self.ling.intimacy)
                        print(feedback)
                        feedback = FeedbackInterpreter.interpret_morale_change(5, self.player.morale)
                        print(feedback)
                    else:
                        feedback = FeedbackInterpreter.interpret_trust_change(-5, self.ling.trust)
                        print(feedback)
                        self.player.take_damage(15, kind='造反派伏击')
                else:
                    # 交走访路
                    self.beijing_mao.apply_kidnap_attempt(self, prevented=False)
                    feedback = FeedbackInterpreter.interpret_morale_change(-8, self.player.morale)
                    print(feedback)
                    self.player.take_damage(20, kind='造反派射击')
                    print("你放他们过路，凌暮雪被绑走了……")

            # 2. 发现证据（30%概率）
            if random.random() < 0.30:
                self.beijing_mao.add_conspiracy_evidence()
                feedback = FeedbackInterpreter.interpret_trust_change(5, self.ling.trust)
                print(feedback)
                print("凌暮雪：'……果然有问题。'")

            # 3. 检查凌暮雪被绑架状态
            if self.beijing_mao.kidnap_success > 0:
                print("\n【警报】凌暮雪被绑架了！你必须去救她！")
                input("\n按回车开始营救……")
                # 营救逻辑
                print("你在废墟中找到了凌暮雪。她被困在地下室里。")
                print("她看着你，眼里满是失望和恐惧。")
                self.beijing_mao.kidnap_success = 0  # 重置
                feedback = FeedbackInterpreter.interpret_intimacy_change(-10, self.ling.intimacy)
                print(feedback)
                print("凌暮雪：'……你为什么还要救我？'")

            # 4. 检查失去条件
            if self.ling.hp <= 0:
                print("\n【结局 - 殉道中的背叛】")
                print("凌暮雪死了。你继续南下北京，但她的灵魂已经不在了。")
                return

            if self.player.hp <= 0:
                print("\n【结局 - 牺牲】")
                print("你倒在了去北京的路上。凌暮雪……不知所踪。")
                return

            # 5. 到达北京
            if self.beijing_mao.days_on_road >= 6:  # 哈尔滨到北京约5-6天
                break

            input("\n按回车继续……")

        # 到达北京
        print("\n" + "=" * 56)
        print("【结局 - 北京·殉道】")
        print("=" * 56)
        print("\n你终于到达了北京。")
        print(f"路上发现了 {self.beijing_mao.conspiracy_evidence} 份造反派阴谋的证据。")
        print(f"阻止了 {self.beijing_mao.kidnap_prevented} 次绑架尝试。")

        # 判定结局
        ending = """你揭露了造反派的阴谋，国务院下命逮捕了他们。

但造反派头目在审判前自杀了。没人知道他藏在哪里。

最终，你和凌暮雪被捕了。他们把你放在公众审判台上。

你看着下面的人群，凌暮雪站在你身边。她很平静。

法律庭上说：「犯人，你有权保持沉默。」

你站了起来。

「我没什么好说的。」你说。

「我是清白的。我知道造反派做了什么。我有证据。」

但没有人信你。凌暮雪低下了头。

（完）"""
        print(ending)

        # 父亲的宽大结局（如果活着）
        if self.world.father_alive:
            print("\n【特殊结局片段】")
            print("\n在狱中，有人给你带来消息。")
            print("你父亲为你承担了所有罪名。")
            print("法院说因为证据不足，释放了你们俩。")
            print("\n凌暮雪靠在幼儿园的窗前，看着你回家。")
            print("她说：「……至少我们还在一起，对吧？」")
            print("\n" + "=" * 56)

    def _run_beijing_rebel(self):
        """北京·造反派分支"""
        from src.beijing_rebel_branch import BeijingRebelBranch
        from src.feedback_interpreter import FeedbackInterpreter

        self.beijing_rebel = BeijingRebelBranch()

        print("\n" + "=" * 56)
        print("【北京·造反派分支 - 伪军线】")
        print("=" * 56)
        print("\n你选择和造反派合作。这是一条黑暗的路。")
        print("凌暮雪看着你，眼里充满困惑和恐惧：'……真的要这样吗？'")
        print("\n你握住她的手：'……这是唯一的出路。'")

        self.beijing_rebel.days_on_road = 0

        # 路上天推演
        while True:
            self.beijing_rebel.advance_day()

            print("\n" + "=" * 56)
            print(f"【南下北京 - Day {self.beijing_rebel.days_on_road}】")
            print("=" * 56)

            # 1. 队友离弃检测（必须先揪斗凌暮雪才会触发）
            if (not self.beijing_rebel.loyalty_test_passed and
                    random.random() < 0.20):
                print("\n【事件】你的队友们在讨论，似乎在等……")
                print("他们在等你做出选择。")
                print("  [1] 同意去表忠心大会")
                print("  [2] 拒绝去，独自离开")
                choice = input("\n选择: ").strip()
                if choice == '1':
                    # 触发忠心测试
                    result = self.beijing_rebel.trigger_loyalty_test(self)
                    print(f"\n造反派头目说：'{result['consequence_if_refuse']}'")
                    print("\n你站在原地，沉默了很久。")
                    print("凌暮雪看着你，眼神越来越失望。")
                    print("  [1] 只能接受，大家都指望你")
                    print("  [2] 拒绝，不让他们看笑话")
                    choice2 = input("\n选择: ").strip()
                    if choice2 == '1':
                        self.beijing_rebel.loyalty_test_passed = True
                        self.beijing_rebel.apply_denouncement(self)
                        # 揪斗后的直接后果已在 apply_denouncement 打印
                        print("\n你活下来了。但你很清楚接下来会发生什么。")
                        break
                    else:
                        print("\n你拒绝了。造反派当场宣布处决你。")
                        print("你……死了。")
                        return
                else:
                    print("\n你拒绝去，但这是背叛造反派的表现？")
                    print("他们还算客气，放你走了。")
                    print("但你现在成了无依无靠的流浪者。")
                    return

            # 2. 战斗事件（苏军支援，战斗简单）
            if random.random() < 0.40:
                print("\n【事件】解放军游击队追击过来！")
                print("但这次，远处传来了坦克的轰鸣声……")
                print("苏军装甲部队支援到了！")
                self.beijing_rebel.add_soviet_support(level=1)
                modifier = self.beijing_rebel.get_combat_modifier()
                print(f"\n苏军支援使战斗变得容易：战力修正为 {modifier*100:.0f}%")
                feedback = FeedbackInterpreter.interpret_trust_change(8, self.ling.trust)
                print(feedback)
                feedback = FeedbackInterpreter.interpret_morale_change(10, self.player.morale)
                print(feedback)
                print("凌暮雪看着远处的苏军坦克，有些不安：'……他们真的站在我们这一边吗？'")

            # 3. 检查死亡
            if self.player.hp <= 0 or self.ling.hp <= 0:
                print("\n【结局 - 死亡】")
                print("战斗中，有人倒下了。")
                return

            # 4. 到达北京
            if self.beijing_rebel.days_on_road >= 6:
                break

            input("\n按回车继续...")

        # 到达北京
        print("\n" + "=" * 56)
        print("【结局 - 北京·伪军】")
        print("=" * 56)
        print("\n你们作为造反派伪军，与苏军一起攻占了北京。")
        print(f"进行了 {self.beijing_rebel.soviet_support_level} 轮苏军支援。")

        if self.beijing_rebel.ling_denounced:
            print("\n【最黑暗的结局】")
            print("你活下来了。但凌暮雪……已经不在了。")
            print("她选择了自尽，不再是你的负担，也不再是被你伤害的人。")
            print("你站在金碧辉煌的宫殿里，身边是苏军将领。")
            print("你望着窗外，城市燃烧着。")
            print("你想起了凌暮雪最后的一句话……")
            print("""「社长，我们当年在实验室度过的日子，你还好吗？」

「……学长，我羡慕那时的我们。那时候，我们还相信彼此。」

「如果你能重来一次，你会做出不同的选择吗？」

「……如果给我一次机会，我一定不会那样做。」
""")
            print("但时间不能重来。")
        else:
            print("\n【结局 - 无奈妥协】")
            print("你活下来了。凌暮雪也活下来了。")
            print("但她的心已经冷了。")
            print("她的一句话让你终身难忘：'……我宁愿和你一起死。'")
            print("你选择了活下来，但她选择了放弃。")

        print("\n" + "=" * 56)

    def _run_harbin_stay(self):
        """留在哈尔滨分支"""
        from src.harbin_stay_branch import HarbinStayBranch
        self.harbin_stay = HarbinStayBranch()

        print("\n" + "=" * 56)
        print("【留在哈尔滨 - 100天围城生存】")
        print("=" * 56)
        print("\n你决定留在哈尔滨。这座城市已经被炮火摧毁，但你选择坚守。")
        print("每天都是战斗，每天都要面对死亡。")
        print("只要活过100天，中苏就会议和。")

        while True:
            # 推进一天
            peace_reached, peace_msg = self.harbin_stay.advance_day(self)

            if peace_reached:
                print(f"\n{peace_msg}")
                print("\n" + "=" * 56)
                print("【结局 - 坚守哈尔滨】")
                print("=" * 56)
                print(f"\n你们在哈尔滨坚守了{self.harbin_stay.days_survived}天。")
                print(self.harbin_stay.get_status_summary())
                print("\n中苏达成议和协议。战争结束了。")
                print("虽然城市已成废墟，但你们活下来了。")
                print("凌暮雪：'……学长，我们做到了。'")
                break

            # 生成战斗事件
            event = self.harbin_stay.daily_combat_event(self)

            # 玩家选择应对方式
            print("\n[应对选择]")
            print("  [1] 正面迎战（风险高，奖励高）")
            print("  [2] 防守反击（平衡）")
            print("  [3] 固守阵地（风险低，奖励低）")

            choice = input("\n选择: ").strip()

            # 简化的战斗判定
            import random
            success_chance = 0.6
            if choice == '1':
                success_chance = 0.5
            elif choice == '2':
                success_chance = 0.6
            elif choice == '3':
                success_chance = 0.7

            success = random.random() < success_chance
            self.harbin_stay.apply_combat_result(self, event, success)

            # 检查战败
            defeated, reason = self.harbin_stay.check_defeat(self)
            if defeated:
                print(f"\n【战败】{reason}")
                print("\n哈尔滨围城以失败告终。")
                break

            self.day += 1
            input("\n按回车继续...")

        print("\n" + "=" * 56)
        # _run_harbin_stay 不打印"游戏结束"，由 run() 统一处理

    def _run_japan_usa(self):
        """日本/美国分支"""
        from src.japan_usa_branch import JapanUSABranch
        self.japan_usa = JapanUSABranch()

        print("\n" + "=" * 56)
        print("【日本/美国分支 - 出国线】")
        print("=" * 56)

        # 确定目的地
        japan_rel = self.harbin.agent_relations.get('japan', 0)
        usa_rel = self.harbin.agent_relations.get('usa', 0)
        taiwan_rel = self.harbin.agent_relations.get('taiwan', 0)

        if japan_rel >= 65:
            destination = '日本'
        elif usa_rel >= 65:
            destination = '美国'
        else:
            destination = '台湾'

        self.japan_usa.destination = destination

        print(f"\n你们成功获得了前往{destination}的签证。")
        print("凌暮雪收拾好行李，最后一次回望这片土地。")
        print(f"凌暮雪：'……再见了，{destination}会是我们的新家吗？'")

        # 判定结局
        ending_text = self.japan_usa.determine_ending(self)
        print(f"\n{ending_text}")

        # 显示完整结局
        print(self.japan_usa.get_ending_text())

        # _run_japan_usa 不打印"游戏结束"，由 run() 统一处理

    def _try_obtain_visa(self):
        """尝试获取签证"""
        if not hasattr(self, 'visa_obtained'):
            self.visa_obtained = False

        if self.visa_obtained:
            print("你已经有签证了。")
            return

        # 通过特工获取签证
        print("\n[签证获取]")
        print("  [1] 通过日本特工获取签证（需要 japan 关系≥60）")
        print("  [2] 通过美国特工获取签证（需要 cia/usa 关系≥60）")
        print("  [3] 通过台湾特工获取签证（需要 taiwan 关系≥60）")
        print("  [4] 取消")

        choice = input("\n选择: ").strip()

        japan_rel = self.harbin.agent_relations.get('japan', 0)
        cia_rel = self.harbin.agent_relations.get('cia', 0)
        usa_rel = self.harbin.agent_relations.get('usa', 0)
        taiwan_rel = self.harbin.agent_relations.get('taiwan', 0)

        if choice == '1' and japan_rel >= 60:
            self.visa_obtained = True
            old_rel = self.harbin.agent_relations.get('japan', 0)
            self.harbin.adjust_agent_relation('japan', -10)  # 消耗关系
            print("✓ 获得日本签证！")
            feedback = FeedbackInterpreter.interpret_agent_relation_change('日本', -10)
            if feedback:
                print(f"  {feedback}")
        elif choice == '2' and (cia_rel >= 60 or usa_rel >= 60):
            self.visa_obtained = True
            if cia_rel >= 60:
                self.harbin.adjust_agent_relation('cia', -10)
                feedback = FeedbackInterpreter.interpret_agent_relation_change('CIA', -10)
                if feedback:
                    print(f"  {feedback}")
            else:
                self.harbin.adjust_agent_relation('usa', -10)
                feedback = FeedbackInterpreter.interpret_agent_relation_change('美国', -10)
                if feedback:
                    print(f"  {feedback}")
            print("✓ 获得美国签证！")
        elif choice == '3' and taiwan_rel >= 60:
            self.visa_obtained = True
            self.harbin.adjust_agent_relation('taiwan', -10)
            print("✓ 获得台湾签证！")
            feedback = FeedbackInterpreter.interpret_agent_relation_change('台湾', -10)
            if feedback:
                print(f"  {feedback}")
        else:
            print("无法获取签证（关系不足或取消）。")

    def _discover_conspiracy(self):
        """发现造反派阴谋"""
        if not hasattr(self.harbin, 'conspiracy_discovered'):
            self.harbin.conspiracy_discovered = False

        if self.harbin.conspiracy_discovered:
            print("你已经发现了造反派阴谋。")
            return

        # 需要通过总参二局获取情报
        china_rel = self.harbin.agent_relations.get('china', 0)
        if china_rel >= 50:
            print("\n【发现造反派阴谋】")
            print("总参二局传来情报：造反派正在策划在北京发动政变！")
            print("他们计划推翻现有政权，建立新的统治体系。")
            self.harbin.conspiracy_discovered = True
            print("✓ 已发现造反派阴谋。")
        else:
            print("\n需要总参二局关系≥50 才能获取情报。")

    def run_harbin_siege(self):
        """Day 31+: 哈尔滨围城"""
        self.harbin = HarbinState()
        self.agents = AgentSystem()

        print("\n" + "=" * 56)
        print(f"第{self.day}天 · 哈尔滨围城")
        print("=" * 56)
        print("\n你们进入了哈尔滨。")
        print("城市被炮火摧毁。解放军在抵抗，苏军在围城，造反派在扩张。")
        print("父亲被造反派围困在动力区老厂区。你必须找到他。")

        while True:
            # 显示战略状态
            print(self.harbin.status_line())

            # 检查失败条件
            failed, reason = self.harbin.check_failure()
            if failed:
                print(f"\n【失败】{reason}")
                return

            # 玩家选择
            print("\n[行动选择]")
            print("  [v] 查看战局")
            print("  [d] 前往城区（道里/南岗/道外/香坊/动力）")
            print("  [a] 会见特工")
            print("  [r] 营救父亲（需先定位）")
            print("  [s] 查看状态")
            print("  [visa] 获取签证")
            print("  [intel] 搜集情报")
            print("  [q] 撤退（通过密道撤离）")

            choice = input("\n选择: ").strip().lower()

            if choice == 'v':
                self._show_battle_status()
            elif choice == 'd':
                self._visit_harbin_district()
                # 每日 tick
                events = self.harbin.daily_tick()
                for e in events:
                    print(e)
            elif choice == 'a':
                self._meet_agent()
                events = self.harbin.daily_tick()
                for e in events:
                    print(e)
            elif choice == 'r':
                if not self.harbin.father_location_known:
                    print("\n父亲位置未知。先通过特工或事件收集线索。")
                else:
                    self._execute_rescue()
                    return  # 营救后结束
            elif choice == 's':
                self._show_siege_status()
            elif choice == 'visa':
                self._try_obtain_visa()
            elif choice == 'intel':
                self._discover_conspiracy()
            elif choice == 'q':
                if self.harbin.secret_tunnel:
                    print(f"\n你通过 {self.harbin.secret_tunnel} 的密道撤离哈尔滨。")
                    return
                else:
                    print("\n没有可用的密道。先完成特工委托解锁。")
            else:
                print("（无效选项）")

            self.day += 1
            input("\n按回车继续...")

    def _show_battle_status(self):
        print("\n" + "=" * 56)
        print("【哈尔滨战局】")
        print("=" * 56)
        print(f"解放军战力: {self.harbin.pla_strength:.0f}/100")
        print(f"造反派地盘: {self.harbin.rebel_territory:.0f}/100")
        print(f"苏军压力: {self.harbin.soviet_pressure:.0f}/100")
        print(f"\n父亲线索: {self.harbin.father_clues}/{self.harbin.father_clues_needed}")
        if self.harbin.secret_tunnel:
            print(f"密道: {self.harbin.secret_tunnel}")

    def _visit_harbin_district(self):
        districts = ['daoli', 'nangang', 'daowai', 'xiangfang', 'dongli']
        names = {'daoli': '道里', 'nangang': '南岗', 'daowai': '道外', 'xiangfang': '香坊', 'dongli': '动力'}

        print("\n选择城区：")
        for i, k in enumerate(districts, 1):
            print(f"  [{i}] {names[k]}")

        choice = input("\n选择: ").strip()
        if not choice.isdigit():
            return

        idx = int(choice) - 1
        if idx < 0 or idx >= len(districts):
            return

        district_key = districts[idx]
        events = NODE_EVENTS.get(district_key, [])
        if not events:
            print("\n这个城区没有事件。")
            return

        # 随机抽一条事件
        event = random.choice(events)
        print(f"\n【{event['name']}】")
        print(event.get('description', ''))
        print(f"\n凌暮雪：{event.get('lingmuxue_reaction', '……')}")

        # 应用战略效果
        if 'strategic_effects' in event:
            effects = event['strategic_effects']
            if 'pla_strength' in effects:
                self.harbin.pla_strength = max(0, min(100, self.harbin.pla_strength + effects['pla_strength']))
            if 'rebel_territory' in effects:
                self.harbin.rebel_territory = max(0, min(100, self.harbin.rebel_territory + effects['rebel_territory']))
            if 'soviet_pressure' in effects:
                self.harbin.soviet_pressure = max(0, min(100, self.harbin.soviet_pressure + effects['soviet_pressure']))
            if 'agent_relations' in effects:
                for k, v in effects['agent_relations'].items():
                    old_relation = self.harbin.agent_relations.get(k, 0)
                    self.harbin.adjust_agent_relation(k, v)
                    feedback = FeedbackInterpreter.interpret_agent_relation_change(k, v)
                    if feedback:
                        print(f"  {feedback}")

        # 父亲线索
        if event.get('father_clue'):
            clue_msg = self.harbin.add_father_clue(district_key)
            print(f"\n{clue_msg}")

        input("\n按回车继续...")

    def _meet_agent(self):
        print("\n选择特工：")
        for i, (k, agent) in enumerate(self.agents.agents.items(), 1):
            relation = self.harbin.agent_relations[k]
            print(f"  [{i}] {agent.name} (关系: {relation:.0f})")

        choice = input("\n选择: ").strip()
        if not choice.isdigit():
            return

        idx = int(choice) - 1
        agent_keys = list(self.agents.agents.keys())
        if idx < 0 or idx >= len(agent_keys):
            return

        agent_key = agent_keys[idx]
        agent = self.agents.agents[agent_key]

        print(f"\n【{agent.name}】")
        print(agent.description)

        available = self.agents.available_quests_for_agent(agent_key)
        if not available:
            print("\n没有可用的委托。")
            return

        print("\n可用委托：")
        for i, quest in enumerate(available, 1):
            print(f"  [{i}] {quest.name} ({quest.quest_type}, 关系+{quest.relation_delta})")

        choice = input("\n选择: ").strip()
        if not choice.isdigit():
            return

        quest_idx = int(choice) - 1
        if quest_idx < 0 or quest_idx >= len(available):
            return

        quest = available[quest_idx]

        # 检查技能要求
        can, reason = self.agents.can_accept_quest(quest, self.player)
        if not can:
            print(f"\n无法接受：{reason}")
            return

        # 完成委托
        result = self.agents.complete_quest(agent_key, quest.quest_id, self.harbin, self.player)
        for msg in result['messages']:
            print(msg)

        input("\n按回车继续...")

    def _execute_rescue(self):
        print("\n选择营救方式：")
        options = SkillCheck.list_rescue_options(self.player, self.harbin)

        for i, opt in enumerate(options, 1):
            status = '✓' if opt['available'] else '✗'
            print(f"  [{i}] {status} {opt['name']} - {opt['reason']}")

        choice = input("\n选择: ").strip()
        if not choice.isdigit():
            return

        idx = int(choice) - 1
        if idx < 0 or idx >= len(options):
            return

        opt = options[idx]
        if not opt['available']:
            print(f"\n无法执行：{opt['reason']}")
            return

        path = opt['path']
        print(f"\n执行 {opt['name']}...")

        # 简化：根据路径设置结果
        if path == 'stealth':
            print("你利用无线电技能和军事技能，潜入动力区老厂区。")
            print("在造反派的包围圈中，你找到了父亲。")
            self.harbin.father_rescued = True
        elif path == 'negotiate':
            print("你用口才说服造反派头目，释放父亲。")
            self.harbin.father_rescued = True
        elif path == 'soviet_assist':
            print("KGB 关系足够。苏军特种部队协助你营救父亲。")
            self.harbin.father_rescued = True
        elif path == 'assault':
            print("你和解放军强攻造反派据点，救出父亲。")
            print("代价惨重，但成功了。")
            self.harbin.father_rescued = True
            self.harbin.pla_strength -= 20

        print("\n营救成功！")

    def _show_siege_status(self):
        print("\n" + "=" * 56)
        print("【围城状态】")
        print("=" * 56)
        print(self.harbin.status_line())
        print(f"\n玩家技能: {SkillCheck.player_skills_line(self.player)}")

        print("\n【营救路径】")
        options = SkillCheck.list_rescue_options(self.player, self.harbin)
        for opt in options:
            status = '✓' if opt['available'] else '✗'
            print(f"  {status} {opt['name']} - {opt['reason']}")

    def _trigger_changchun_ending(self):
        """长春到达：触发结局"""
        print("\n" + "=" * 56)
        print("你们抵达长春。")
        print("=" * 56)

        from src.endings import EndingGenerator
        generator = EndingGenerator()
        generator.set_state(
            father_fate='unknown',  # 父亲命运悬念
            player_fate='alive',
            lingmuxue_fate='with_you' if not self.ling.left_silently else 'left',
            destination='changchun',
            affection=self.ling.trust,
            trust=self.ling.trust,
            cruelty_score=0,
            spoke_russian=getattr(self.world, 'spoke_russian', False),
            left_day=self.day,
        )
        ending_text = generator.generate_normal_ending()
        print("\n" + "-" * 56)
        print("结局")
        print("-" * 56)
        print(ending_text)
        print("-" * 56)

        print("\n" + "=" * 56)
        print("1979 · 完")
        print("=" * 56)


if __name__ == '__main__':
    game = DemoGame()
    game.run()
