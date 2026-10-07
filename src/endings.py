# -*- coding: utf-8 -*-
"""
1979 游戏结局系统

四维描述叠加式结局 + 被击败结局系统。
"""

FATHER_FATE = {
    'alive': "你们在北大荒找到了凌学文。他还活着，在劳改营劈柴。凌暮雪喊他爸，他扔下斧子，看着女儿，说：'你怎么来了。'",
    'dead': "解放军告诉你，凌学文在北大荒核爆中死了。凌暮雪听完沉默。她从包里拿出普希金诗集，翻到某一页，念给你听。念完，她把诗集放在副驾驶。",
    'unknown': "你们始终没有找到凌学文的下落。凌暮雪偶尔会在深夜念一句俄语——你听不懂。",
}

PLAYER_FATE = {
    'alive': "你活下来了。在副驾驶上看着前方的路。",
    'dead': "你死在路上。副驾驶空了，军官证坐在那里。",
    'sacrifice': "你挡在她前面中弹。她尖叫着开枪杀死了敌人。你倒在她怀里，说：'去找你爸……北大荒……'她哭着点头。你闭上了眼。",
}

LINGMUXUE_FATE = {
    'with_you': "凌暮雪坐在副驾驶，跟你一起。",
    'left': "第X天深夜，凌暮雪无声离开了。副驾驶空了。半瓶水还在你这边。",
    'dead': "凌暮雪死在你前面。她的半瓶水被你带走了。",
    'alone': "凌暮雪独自抵达目的地。她安顿下来，找了份工作。她再也没有唱过歌。",
}

DESTINATION = {
    'pyongyang': "你们越过边境，抵达平壤。朝鲜边防看着你们的解放牌卡车，沉默。",
    'vladivostok': "你们抵达海参崴——那片核爆的盲区。苏军残部还在巡逻，但你们已经不是敌人了。",
    'harbin': "你们留在哈尔滨。城市废墟里，有人开始重建。",
    'sakhalin': "你们渡过海峡，抵达库页。岛上只有风，和白桦林。",
    'beijing': "你们一路南下，抵达北京。解放军检查了你们的军官证，放行。",
    'shenyang': "你们抵达沈阳。沈阳军区收编了你们。解放牌卡车停在铁西的废墟旁，凌暮雪握着你的手。",
    'changchun': "你们抵达长春。解放牌卡车停在伪满皇宫的红墙外。凌暮雪手里攥着那封看不懂的信，风把她的头发吹乱了。她没回头看你，但她的另一只手，紧紧攥着你的袖口。",
}

ENHANCEMENTS = [
    {
        'condition': lambda s: s['father_fate'] == 'alive' and s['player_fate'] == 'sacrifice',
        'text': "凌学文站在白桦林里，看着女儿。'他叫什么？'她念出你的名字。老人沉默。'他是个好人。'你们在坟前站了很久。",
    },
    {
        'condition': lambda s: s['player_fate'] == 'sacrifice' and s.get('affection', 0) >= 100,
        'text': "你倒在她怀里。她的眼泪落在你的脸上。",
    },
    {
        'condition': lambda s: s['father_fate'] == 'dead' and s['player_fate'] == 'alive' and s['lingmuxue_fate'] == 'with_you',
        'text': "凌暮雪把普希金诗集放在副驾驶——你的位置。'他不在了。但你还在。'她看着你。'够了吗？'你说：'够了。'",
    },
    {
        'condition': lambda s: s['father_fate'] == 'dead' and s['player_fate'] == 'sacrifice' and s['lingmuxue_fate'] == 'alone',
        'text': "她把你的军官证插在坟前。'你叫什么？'她念出你的名字。然后她独自北上，在北大荒找到了父亲的坟。",
    },
    {
        'condition': lambda s: s['player_fate'] == 'alive' and s['lingmuxue_fate'] == 'left',
        'text': "她关上了门。'回去吧。我们回不去了。'你站在门外，听不到她的声音。",
    },
    {
        'condition': lambda s: s.get('affection', 0) >= 100 and s['player_fate'] == 'alive' and s['lingmuxue_fate'] == 'with_you',
        'text': "她拿出父亲的信：'照顾好她。我把我这辈子最骄傲的东西，交给你了。'你们三个，一辆卡车，一片白桦林。",
    },
    {
        'condition': lambda s: s.get('affection', 0) >= 100 and s['player_fate'] == 'alive' and s['lingmuxue_fate'] == 'left',
        'text': "她走了。副驾驶空了。你活了，但她不在了。这是最残忍的结局——你活下来了，但活着比死更疼。",
    },
    {
        'condition': lambda s: s['father_fate'] == 'unknown' and s['player_fate'] == 'alive' and s['lingmuxue_fate'] == 'with_you' and s['destination'] == 'vladivostok',
        'text': "你们在海参崴定居。凌暮雪偶尔会在深夜念一句俄语——你听不懂，但你知道那是给父亲听的。",
    },
    {
        'condition': lambda s: s.get('cruelty_score', 0) >= 3,
        'text': "你们抵达目的地。当地人不跟你们说话。他们知道你们是谁——杀俘虏的人。你们活下来了，但没有人愿意跟你们说话。",
    },
    {
        'condition': lambda s: s.get('trust', 0) >= 80 and s.get('spoke_russian', False),
        'text': "她给你讲了她父亲教她的第一首诗。你听不懂俄语，但你知道那是'我曾经爱过你'。",
    },
]

DEFEAT_ENDINGS = {
    'refugee': {
        'title': '饥民的盛宴',
        'text': "你倒在雪地里。他们围上来，不是看你的尸体，是看你的车。凌暮雪在副驾驶里尖叫，但没人理她——他们只想打开后斗。罐头被翻出来。冻梨被抢走。最后有人发现了你的军官证。'……他是当兵的？'他们沉默了。然后继续抢物资。凌暮雪被拖下车。你听不到她最后的喊声——你已经听不到了。",
    },
    'bandit': {
        'title': '红袖章的审判',
        'text': "土匪头子翻你的口袋，找到了军官证。'党员？学员兵？还是个勾搭黑五类狗崽子的。'他看向凌暮雪。'反动学术权威的闺女？好啊，阶级敌人。'凌暮雪被按在地上。他们开始念毛主席语录，一边念一边打她。'打倒反动学术权威！打倒黑五类！'你想爬起来，但身体不动。最后他们把她拖走了。你听到她喊你的名字，喊了很久。然后雪把她盖住了。",
    },
    'soviet': {
        'title': '冰原上的俄语',
        'text': "你倒下的时候，苏军士兵走过来。他看到凌暮雪，犹豫了一下。凌暮雪用俄语说了一句话——你听不懂。那个士兵愣住了。'你……你会俄语？'他放下了枪。他把她带走了。不是抓，是带。你躺在雪里，看着他们走向远处的BTR。她回头看了你一眼。那一眼里没有恨，只有——解脱。她不需要再逃了。她回到了她父亲的世界。",
    },
    'pla': {
        'title': '同志的枪决',
        'text': "'站住！哪个单位的？'你出示军官证。他们看了凌暮雪一眼。'她是谁？''我……我女朋友。''成分？'凌暮雪沉默。'查！'他们查出了她是黑五类子女。'党员学员兵，勾结反动学术权威后代，叛党！'你想解释，但枪已经响了。凌暮雪被按在车前。'你这个阶级敌人的帮凶，必须接受审判。'她没有哭。她只是看着你，看着你的尸体。然后她说：'我是反动学术权威的女儿。我认。'枪又响了。",
    },
    'spy': {
        'title': '档案的最后一页',
        'text': "特务翻你的口袋，找到了军官证、电台备件、地图。'通讯团学员兵？有意思。'他看向凌暮雪。'大连理工机械系？留苏教授的女儿？'他笑了。'带走。克格勃会对她很感兴趣。'凌暮雪被押上他们的车。她最后看了你一眼。那个眼神里没有悲伤。只有一种你从未见过的——清醒。她早就知道会有这一天。她父亲让她学俄语，不只是为了念诗。\n\n后记：多年后，一份解密档案里出现了一个代号'蓝色鸢尾'的苏联间谍。照片上的女人，眼神很冷。",
    },
    'bear': {
        'title': '冬眠',
        'text': "你倒下。熊没有立刻走。它嗅了嗅你，然后嗅了嗅车。凌暮雪在车里，一动不动。熊没有发现她。它拖走了你的尸体。凌暮雪在车里坐了一夜。第二天早上，她把车开走了。她没有回头。她到了哈尔滨。她活了下来。但她再也没有唱过《山楂树》。",
    },
    'wolf': {
        'title': '冬夜的歌',
        'text': "狼群围上来。凌暮雪在车里，关紧了门。她透过车窗看着你被撕咬。她开始唱歌。'我的心上人……坐在我身旁……'她唱到'心上人'的时候，回头看了副驾驶一眼。副驾驶是空的。你在外面。她继续唱。'哦，那可爱的山楂树……你为何要发愁……'狼群散去后，她打开车门，把你剩下的东西收进车里。她把你的军官证放在副驾驶。然后她开车走了。",
    },
    'cold': {
        'title': '最后的暖',
        'text': "你太冷了。凌暮雪把所有能盖的东西都盖在你身上。毛毯、棉衣、她的身体。她抱紧你，想用自己的体温暖你。但你还是在变冷。'你别睡……你别睡……'她的声音越来越远。最后你听到的，是她在你耳边唱的《莫斯科郊外的晚上》。'深夜花园里，四处悄悄……'你睡着了。你没有再醒来。她抱着你，坐了一整夜。第二天，她把你的尸体留在车里，独自走出了白桦林。",
    },
}


class EndingGenerator:
    """结局生成器：四维基础结局 + 增强叠加 + 被击败结局。"""

    def __init__(self):
        self.father_fate = 'unknown'
        self.player_fate = 'alive'
        self.lingmuxue_fate = 'with_you'
        self.destination = 'harbin'
        self.affection = 50
        self.trust = 38
        self.cruelty_score = 0
        self.spoke_russian = False
        self.left_day = None

    def set_state(self, **kwargs):
        """设置结局状态。"""
        for k, v in kwargs.items():
            setattr(self, k, v)

    def generate_normal_ending(self) -> str:
        """生成正常结局（四维拼接+增强叠加）。"""
        state = {
            'father_fate': self.father_fate,
            'player_fate': self.player_fate,
            'lingmuxue_fate': self.lingmuxue_fate,
            'destination': self.destination,
            'affection': self.affection,
            'trust': self.trust,
            'cruelty_score': self.cruelty_score,
            'spoke_russian': self.spoke_russian,
        }

        # 基础四段
        parts = [
            FATHER_FATE[self.father_fate],
            PLAYER_FATE[self.player_fate],
            LINGMUXUE_FATE[self.lingmuxue_fate].replace(
                '第X天', f'第{self.left_day}天'
            ) if self.left_day else LINGMUXUE_FATE[self.lingmuxue_fate].replace(
                '第X天', '某一天'
            ),
            DESTINATION[self.destination],
        ]

        # 增强叠加（最多3段）
        enhancements = []
        for enh in ENHANCEMENTS:
            if enh['condition'](state):
                enhancements.append(enh['text'])
                if len(enhancements) >= 3:
                    break

        text = '\n\n'.join(parts)
        if enhancements:
            text += '\n\n' + '\n\n'.join(enhancements)

        return text

    def generate_defeat_ending(self, enemy_type: str) -> str:
        """生成被击败结局。"""
        ending = DEFEAT_ENDINGS.get(enemy_type, DEFEAT_ENDINGS['refugee'])
        return f"【{ending['title']}】\n\n{ending['text']}"

    def get_ending_title(self) -> str:
        """根据组合返回结局标题。"""
        if (self.player_fate == 'alive'
                and self.lingmuxue_fate == 'with_you'
                and self.father_fate == 'alive'):
            return '蓝色鸢尾'
        elif self.player_fate == 'alive' and self.lingmuxue_fate == 'left':
            return '无声的告别'
        elif self.player_fate == 'sacrifice' and self.lingmuxue_fate == 'alone':
            return '白桦林'
        elif self.player_fate == 'dead' and self.lingmuxue_fate == 'alone':
            return '独自的旅程'
        elif (self.father_fate == 'dead'
              and self.lingmuxue_fate == 'with_you'):
            return '她父亲的信'
        elif (self.player_fate == 'alive'
              and self.lingmuxue_fate == 'with_you'
              and self.father_fate == 'dead'):
            return '她父亲的信'
        else:
            return '1979的冬天'
