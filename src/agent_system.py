# -*- coding: utf-8 -*-
"""AgentSystem - 特工委托系统

六国特工：
- 总参二局 (china) - 友军，提供解放军/父亲线索
- KGB (soviet) - 敌对，提供苏军特种部队情报，难度最高
- CIA (usa) - 中立，提供战场情报和报酬
- 军统残部 (taiwan) - 提供撤退路线情报
- 日特 (japan) - 提供苏军部署情报
- 朝特 (korea) - 提供跨境路线情报

每个特工有 2-3 个委托任务，完成后：
- 提升该特工关系（调 harbin_state.agent_relations）
- 提供情报碎片（调 harbin_state.add_father_clue）
- 提供报酬（物资/情报/工具）

委托完成后不可重复。
"""
import random
from typing import List, Dict, Optional


class AgentQuest:
    """单个委托任务"""
    def __init__(self, quest_id: str, name: str, description: str,
                 quest_type: str,  # 'combat'/'stealth'/'trade'/'escort'/'intel'/'rescue'
                 relation_delta: float,
                 clue_delta: int = 0,
                 reward: Dict = None,  # {'ammo': 20, 'fuel': 10, ...}
                 requires: Dict = None):  # {'radio_skill': 50, ...}
        self.quest_id = quest_id
        self.name = name
        self.description = description
        self.quest_type = quest_type
        self.relation_delta = relation_delta
        self.clue_delta = clue_delta
        self.reward = reward or {}
        self.requires = requires or {}
        self.completed = False


class Agent:
    """单个特工"""
    def __init__(self, key: str, name: str, description: str, quests: List[AgentQuest]):
        self.key = key
        self.name = name
        self.description = description
        self.quests = quests
        self.met = False  # 是否已见面

    def available_quests(self) -> List[AgentQuest]:
        return [q for q in self.quests if not q.completed]


class AgentSystem:
    """特工委托系统主类"""
    def __init__(self):
        self.agents = {}  # key -> Agent
        self._build_agents()

    def _build_agents(self):
        """构建六国特工及其委托"""
        # 总参二局 (china) - 友军，最友好
        self.agents['china'] = Agent(
            key='china',
            name='总参二局',
            description='代号"北斗"。解放军总参二局驻哈尔滨情报站。态度谨慎但友善——你是沈阳军区通讯兵，党员，他们是自己人。',
            quests=[
                AgentQuest(
                    quest_id='china_1',
                    name='解放军据点联络',
                    description='与道里区解放军残部取得联络，传递总参二局指令。',
                    quest_type='escort',
                    relation_delta=15,
                    clue_delta=1,
                    reward={'ammo': 20, 'food': 5},
                ),
                AgentQuest(
                    quest_id='china_2',
                    name='造反派据点侦察',
                    description='潜入南岗区造反派据点，侦察兵力部署和父亲线索。',
                    quest_type='stealth',
                    relation_delta=12,
                    clue_delta=1,
                    requires={'military_skill': 40},
                ),
                AgentQuest(
                    quest_id='china_3',
                    name='护送解放军伤员',
                    description='护送一批解放军伤员从道外区撤至安全区。',
                    quest_type='escort',
                    relation_delta=10,
                    clue_delta=0,
                    reward={'fuel': 15, 'ammo': 10},
                ),
            ],
        )

        # KGB (soviet) - 敌对，最难，但能拿到苏军特种部队情报
        self.agents['soviet'] = Agent(
            key='soviet',
            name='克格勃 KGB',
            description='代号"北极"。KGB 驻哈尔滨情报官。警惕、冷硬，但如果你有苏军物资交换，他会听。',
            quests=[
                AgentQuest(
                    quest_id='soviet_1',
                    name='情报交换',
                    description='用苏军俘虏或缴获物资交换父亲位置情报。',
                    quest_type='trade',
                    relation_delta=20,
                    clue_delta=1,
                    requires={'russian_skill': 30},
                    reward={'intel': '苏军特种部队部署'},
                ),
                AgentQuest(
                    quest_id='soviet_2',
                    name='协助苏军特种部队行动',
                    description='配合苏军特种部队一次针对造反派的突袭。',
                    quest_type='combat',
                    relation_delta=25,
                    clue_delta=1,
                    requires={'russian_skill': 50, 'military_skill': 50},
                ),
                AgentQuest(
                    quest_id='soviet_3',
                    name='策反苏军低级军官',
                    description='策反一名厌战的苏军中尉，获取父亲确切位置。',
                    quest_type='intel',
                    relation_delta=15,
                    clue_delta=1,
                    requires={'russian_skill': 60},
                ),
            ],
        )

        # CIA (usa)
        self.agents['usa'] = Agent(
            key='usa',
            name='CIA',
            description='代号"自由鹰"。CIA 驻哈尔滨特工，穿得像流民。提供战场情报和报酬，但要求你帮他收集苏军部署情报。',
            quests=[
                AgentQuest(
                    quest_id='usa_1',
                    name='苏军部署侦察',
                    description='用望远镜记录苏军装甲集群在动力区的部署，向 CIA 报告。',
                    quest_type='stealth',
                    relation_delta=15,
                    clue_delta=0,
                    reward={'ammo': 30, 'fuel': 20},
                ),
                AgentQuest(
                    quest_id='usa_2',
                    name='护送 CIA 情报员',
                    description='护送 CIA 情报员通过造反派控制区，抵达安全屋。',
                    quest_type='escort',
                    relation_delta=18,
                    clue_delta=1,
                    reward={'ammo': 25, 'food': 10},
                ),
                AgentQuest(
                    quest_id='usa_3',
                    name='获取苏军通讯密码本',
                    description='潜入苏军指挥部，获取通讯密码本。',
                    quest_type='stealth',
                    relation_delta=20,
                    clue_delta=1,
                    requires={'military_skill': 60, 'radio_skill': 50},
                ),
            ],
        )

        # 军统残部 (taiwan)
        self.agents['taiwan'] = Agent(
            key='taiwan',
            name='军统残部',
            description='代号"孤雁"。军统残部在哈尔滨的地下组织。提供撤退路线情报，但要求你帮他们救出被困的同志。',
            quests=[
                AgentQuest(
                    quest_id='taiwan_1',
                    name='营救军统同志',
                    description='从造反派据点救出一名被困的军统特工。',
                    quest_type='rescue',
                    relation_delta=18,
                    clue_delta=0,
                    reward={'ammo': 15, 'fuel': 10},
                ),
                AgentQuest(
                    quest_id='taiwan_2',
                    name='建立撤退路线',
                    description='在道外区建立一条秘密撤退路线，供军统残部使用。',
                    quest_type='stealth',
                    relation_delta=15,
                    clue_delta=1,
                    reward={'intel': '撤退路线图'},
                ),
                AgentQuest(
                    quest_id='taiwan_3',
                    name='窃取造反派名册',
                    description='潜入造反派总部，窃取成员名册。',
                    quest_type='stealth',
                    relation_delta=20,
                    clue_delta=1,
                    requires={'military_skill': 45},
                ),
            ],
        )

        # 日特 (japan)
        self.agents['japan'] = Agent(
            key='japan',
            name='日本特务',
            description='代号"樱"。日本残余特务组织在哈尔滨的分支。提供苏军部署情报，但要求你帮他们获取战略物资。',
            quests=[
                AgentQuest(
                    quest_id='japan_1',
                    name='获取战略物资',
                    description='从苏军补给站获取一批战略物资（燃油、弹药），交给日特。',
                    quest_type='combat',
                    relation_delta=15,
                    clue_delta=0,
                    reward={'ammo': 20},
                ),
                AgentQuest(
                    quest_id='japan_2',
                    name='苏军部署情报',
                    description='侦察苏军在香坊区的装甲集群部署，绘制详细地图。',
                    quest_type='stealth',
                    relation_delta=18,
                    clue_delta=1,
                    requires={'military_skill': 40},
                ),
                AgentQuest(
                    quest_id='japan_3',
                    name='刺杀造反派头目',
                    description='暗杀一名造反派头目，削弱造反派势力。',
                    quest_type='combat',
                    relation_delta=20,
                    clue_delta=1,
                    requires={'military_skill': 60},
                ),
            ],
        )

        # 朝特 (korea)
        self.agents['korea'] = Agent(
            key='korea',
            name='朝鲜特工',
            description='代号"白头"。朝鲜特工在哈尔滨的联络站。提供跨境路线情报，但要求你帮他们传递情报。',
            quests=[
                AgentQuest(
                    quest_id='korea_1',
                    name='传递情报',
                    description='将一份情报从道里区传递至香坊区朝鲜联络站。',
                    quest_type='escort',
                    relation_delta=12,
                    clue_delta=0,
                    reward={'ammo': 10, 'food': 5},
                ),
                AgentQuest(
                    quest_id='korea_2',
                    name='跨境路线侦察',
                    description='侦察哈尔滨至朝鲜的跨境路线，绘制地图。',
                    quest_type='stealth',
                    relation_delta=18,
                    clue_delta=1,
                    requires={'military_skill': 35},
                    reward={'intel': '跨境路线图'},
                ),
                AgentQuest(
                    quest_id='korea_3',
                    name='营救朝鲜战士',
                    description='从苏军战俘营救出一名朝鲜战士。',
                    quest_type='rescue',
                    relation_delta=20,
                    clue_delta=1,
                    requires={'military_skill': 50},
                ),
            ],
        )

    def get_agent(self, key: str) -> Optional[Agent]:
        return self.agents.get(key)

    def all_agents(self) -> List[Agent]:
        return list(self.agents.values())

    def available_quests_for_agent(self, agent_key: str) -> List[AgentQuest]:
        agent = self.agents.get(agent_key)
        if not agent:
            return []
        return agent.available_quests()

    def can_accept_quest(self, quest: AgentQuest, player) -> tuple:
        """检查玩家能否接受委托。返回 (能否接受, 原因)"""
        if quest.completed:
            return False, "此委托已完成。"
        for skill, threshold in quest.requires.items():
            player_skill = getattr(player, skill, 0)
            if player_skill < threshold:
                return False, f"需要 {skill} ≥ {threshold}（当前 {player_skill}）。"
        return True, ""

    def complete_quest(self, agent_key: str, quest_id: str, harbin_state, player) -> dict:
        """完成委托。返回结果。"""
        agent = self.agents.get(agent_key)
        if not agent:
            return {'success': False, 'message': f"未知特工: {agent_key}"}

        quest = next((q for q in agent.quests if q.quest_id == quest_id), None)
        if not quest:
            return {'success': False, 'message': f"未知委托: {quest_id}"}
        if quest.completed:
            return {'success': False, 'message': "此委托已完成。"}

        # 技能检定
        can, reason = self.can_accept_quest(quest, player)
        if not can:
            return {'success': False, 'message': reason}

        # 执行委托
        quest.completed = True
        messages = [f"✓ 委托完成：{quest.name}"]

        # 调整特工关系
        relation_msg = harbin_state.adjust_agent_relation(agent_key, quest.relation_delta)
        messages.append(relation_msg)

        # 提供父亲线索
        if quest.clue_delta > 0:
            for _ in range(quest.clue_delta):
                clue_msg = harbin_state.add_father_clue(agent_key)
                messages.append(clue_msg)

        # 发放报酬
        if quest.reward:
            reward_items = []
            for k, v in quest.reward.items():
                if k in ('ammo', 'fuel', 'food'):
                    if k == 'ammo':
                        player.ammo_count = getattr(player, 'ammo_count', 0) + v
                        reward_items.append(f"弹药 +{v}")
                    elif k == 'fuel':
                        if hasattr(player, 'vehicle'):
                            player.vehicle.fuel += v
                            reward_items.append(f"燃油 +{v}L")
                    elif k == 'food':
                        reward_items.append(f"食物 +{v}")
                elif k == 'intel':
                    reward_items.append(f"情报: {v}")
            if reward_items:
                messages.append(f"报酬: {', '.join(reward_items)}")

        return {'success': True, 'messages': messages}
