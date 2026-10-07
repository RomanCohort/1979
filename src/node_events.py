# -*- coding: utf-8 -*-
"""节点专属剧情事件

每个节点一段故事锚点，基于地理位置和历史背景：
- 大连山洞：核爆逃亡
- 瓦房店：凌暮雪父亲留苏时代的实习工厂
- 庄河：辽东山区猎人部落弃车事件
- 盖州：地震受灾村庄避难
- 营口：废弃港口漂来的尸体
- 海城：宋氏鞠躬事件
- 鞍山：鞍钢废墟里的战友（可选）
- 辽阳：辽河冰面裂开
- 沈阳：最终抵达、meln公司收编

每个事件包含：
- description: 事件描述
- lingmuxue_reaction: 凌暮雪的默认话语（第一位priority层）
- bridge_trigger: 是否触发 bridge 对话
"""

NODE_EVENTS = {
    # ... existing events ...

    # 平壤分支节点事件
    'dandong': [
        {
            'name': '丹东·边境检查',
            'description': '鸭绿江边境。朝鲜哨兵检查你的补给车队。"物资没问题。人可以过去。"',
            'lingmuxue_reaction': '……真的要进入朝鲜吗？',
        },
        {
            'name': '丹东·韩国特种部队踪迹',
            'description': '在边境附近发现韩国特种部队的足迹。"他们在附近活动。小心。"',
            'lingmuxue_reaction': '……韩国特种部队？他们是来抓我的吗？',
        },
        {
            'name': '丹东·边境贸易',
            'description': '边境上有几个朝鲜商人在交易。他们提供一些基本物资，但价格昂贵。',
            'lingmuxue_reaction': '……我们需要补给，但别被盯上。',
        },
        {
            'name': '丹东·渡口',
            'description': '鸭绿江上的浮桥摇摇欲坠。江水冰冷刺骨。对面就是朝鲜领土。',
            'lingmuxue_reaction': '……过了这条江，就没有回头路了。',
        },
        {
            'name': '丹东·苏军侦察机',
            'description': '天空中传来引擎声。一架苏军侦察机低空掠过，似乎在搜索什么。',
            'lingmuxue_reaction': '……他们发现了我们？还是只是在巡逻？',
        },
    ],
    'sinuiju': [
        {
            'name': '新义州·朝鲜补给站',
            'description': '朝鲜补给站。"你们是中国的补给队？我们是朝鲜的接收方。物资交给我们。"',
            'lingmuxue_reaction': '……这里就是朝鲜了。一切都很陌生。',
        },
        {
            'name': '新义州·战略轰炸预警',
            'description': '无线电里传来预警："苏军轰炸机群正在接近！立即规避！"',
            'lingmuxue_reaction': '……轰炸机？我们必须躲起来！',
            'requires': {'radio_skill': 70},  # 需要提前破解预警
        },
        {
            'name': '新义州·朝鲜人民军',
            'description': '一队朝鲜人民军士兵在巡逻。他们的装备简陋，但纪律严明。',
            'lingmuxue_reaction': '……他们是友军。但看起来并不欢迎我们。',
        },
        {
            'name': '新义州·难民潮',
            'description': '大量朝鲜难民涌向南方。他们说北方有战斗。',
            'lingmuxue_reaction': '……战争已经蔓延到这里了。',
        },
        {
            'name': '新义州·秘密通道',
            'description': '一个朝鲜老人悄悄告诉你："有一条地下通道可以避开苏军检查。"',
            'lingmuxue_reaction': '……他可信吗？但我们没有太多选择。',
        },
        {
            'name': '新义州·导弹基地',
            'description': '远处有一个大型导弹基地。苏军的红旗标志清晰可见。',
            'lingmuxue_reaction': '……那是红海军的导弹阵地。我们必须绕开。',
        },
    ],
    'pyongyang': [
        {
            'name': '平壤·抵达',
            'description': '你们抵达平壤。补给任务完成。',
            'lingmuxue_reaction': '……终于到了。但我不想留在这里。',
        },
        {
            'name': '平壤·韩国特种部队袭击',
            'description': '韩国特种部队突袭补给站！他们的目标是……凌暮雪！',
            'lingmuxue_reaction': '……他们来抓我了！',
            'is_major_event': True,
            'ling_kidnap_attempt': True,  # 触发绑架战斗
        },
        {
            'name': '平壤·朝鲜政府',
            'description': '朝鲜政府官员接见了你们。"感谢中国的援助。但局势很复杂。"',
            'lingmuxue_reaction': '……他们知道我是谁吗？',
        },
        {
            'name': '平壤·地下抵抗组织',
            'description': '一个神秘人联系你。"我们是反金日成的抵抗组织。需要帮助吗？"',
            'lingmuxue_reaction': '……这是陷阱吗？还是真正的盟友？',
        },
        {
            'name': '平壤·苏军指挥部',
            'description': '苏军在平壤设立了临时指挥部。他们正在协调对哈尔滨的围剿。',
            'lingmuxue_reaction': '……父亲的情报就在这里。我们必须拿到它。',
        },
        {
            'name': '平壤·最终抉择',
            'description': '站在平壤街头，你面临选择：继续向北寻找父亲，还是返回中国？',
            'lingmuxue_reaction': '……学长，无论去哪，我跟着你。',
        },
    ],
}

# 每日傍晚心情独白（方案C核心）
# 每个 day 对应一段凌暮雪的内心独白，反映逃亡旅程的心理变化
DAILY_REFLECTIONS = {
    8: """
凌暮雪盯着火堆，声音很轻：
"……刚出来那天，我以为我们会死在路上。现在想想，好像没那么可怕。
……大概是因为有你在。"
""",
    9: """
凌暮雪突然说：
"……我爸以前跟我说，逃亡的人有两种：一种拼命往前跑，一种边走边看风景。
……我不知道你是哪种。但我猜……你两种都是。"
""",
    10: """
凌暮雪拨了拨火，没抬头：
"……你说，我妈现在在干嘛？她会不会也在某个地方，看着同样的火？
……我以前觉得她烦。现在……我想她了。"
""",
    11: """
凌暮雪看着你，眼神很认真：
"……你知道吗，我以前总觉得你是那种……不会回头的人。
……现在发现你会回头。这就够了。"
""",
    12: """
凌暮雪的声音有点哑：
"……我今天做了个梦。梦见我们到了沈阳，你爸在车站接我们。
……醒来之后，我有点难过。因为那不是真的。
……但现在好像也没那么难过了。"
""",
    13: """
凌暮雪突然抓住你的袖子：
"……你说过不会丢下我的。对吧？
……我知道你会的。我只是……想再听你说一遍。"
""",
    14: """
凌暮雪看着远处的火光：
"……快到了吧？
……其实我有点怕。怕到了之后，一切都变了。
……但好像……只要你在，变就变吧。"
""",
    15: """
凌暮雪的声音很轻，像是说给自己听：
"……终于到了。
……学长，谢谢你。"
""",
    16: """
凌暮雪抬头看天，眼睛眯了一下：
"……苏军的飞机今天飞得很低。那个声音……像有人拿刀刮铁皮。
……他说制空权丢了。我听懂了。意思是——我们现在赶路，全靠运气。"
""",
    17: """
凌暮雪把围巾裹紧了一点，没看你：
"……每天出发都像在赌。赌那架飞机第一次飞过来的时候，不开炮。
……我阿爷以前说，人活着就是不断赌。赌赢了叫命大，赌输了叫命该如此。"
""",
    18: """
凌暮雪盯着车窗上的霜花，声音很轻：
"……我阿爷种参的那年，我才六岁。他蹲在参地边上，手全是泥。
……他跟我说，'暮雪，人这辈子得种出点东西来。'后来他被批斗，死在1976年。
……我不知道他种出来了没有。"
""",
    19: """
凌暮雪看着窗外越来越密的村庄，突然说：
"……快到了。长春。
……他可能在这里，也可能不在。我不知道……我其实更怕他不在。"
""",
    20: """
凌暮雪翻出那张1975年的旧报纸，借着火光看：
"……你看，他的名字在第二。他那时候才三十出头。
……我想象不出他三十岁的样子。他在我记忆里……好像一直都很老。"
""",
    21: """
凌暮雪突然抓住你的袖子，声音有点抖：
"……明天就到了。
……到了长春，你陪我。"
""",
    22: """
凌暮雪站在长春的街口，风把她的头发吹乱了。她没哭，只是咬着嘴唇。
"……信在这里。人在哪里。
……学长，我找不到他了。"
""",
    23: """
凌暮雪站在长春的街口，看着北方的天空：
"……哈尔滨。他在哈尔滨。"
""",
    24: """
凌暮雪说：
"……路越来越难走了。苏军的巡逻队更多了。"
""",
    25: """
凌暮雪的声音很轻：
"……我听到炮声。很远，但在靠近。"
""",
    26: """
凌暮雪突然说：
"……快到哈尔滨了。我能感觉到。"
""",
    27: """
凌暮雪盯着窗外：
"……这座城市被围了。我们得想办法进去。"
""",
    28: """
凌暮雪说：
"……造反派控制了大部分外围。解放军在城里抵抗。"
""",
    29: """
凌暮雪突然抓住你的袖子：
"……我们必须进去。不管多危险。"
""",
    30: """
凌暮雪站在哈尔滨的郊外，看着被炮火摧毁的建筑：
"……我们到了。"
""",
    31: """
凌暮雪的声音有点哑：
"……我听到枪声。很近。他们可能在附近。"
""",
    32: """
凌暮雪说：
"……父亲老了。他在日记里写'我已经不年轻了'。那时候他五十岁。"
""",
    33: """
凌暮雪突然说：
"……你信我吗？我是说……你相信我们能找到他吗？"
""",
    34: """
凌暮雪盯着火光：
"……密道已经解锁了。但我们不能就这样走。他还在等我们。"
""",
    35: """
凌暮雪说：
"……解放军的战力在下降。我们必须做点什么。"
""",
    36: """
凌暮雪的声音很轻：
"……快到了。我能感觉到。"
""",
    37: """
凌暮雪突然说：
"……不管发生什么，我们一起去。"
""",
    38: """
凌暮雪站在动力区的街口，风把她的头发吹乱了：
"……他在里面。我能感觉到。"
""",
}

# 节点专属剧情事件（基于地理位置）
# 每个节点对应一个事件列表，支持多条事件随机/顺序触发
NODE_EVENTS = {
    'dalian_cave': [{  # Day 1-7 已有剧情，这里留空
        'name': '大连山洞',
        'description': None,  # Day 1-7 已处理
        'lingmuxue_reaction': None,
    }],
    'dalian_exit': [{  # 离开山洞时的专属事件
        'name': '大连山洞 → 风雪',
        'description': '车灯刺破黑暗。外面是白茫茫的。凌暮雪坐在副驾驶，没说话。她突然说："……爸爸的公司在瓦房店有工厂。他留苏实习待过两年。"',
        'lingmuxue_reaction': '……我想起来了。他走的时候，我站在机场门口，没敢挥手工。我是……没长大的小孩。',
    }],
    'wafangdian': [{
        'name': '瓦房店',
        'description': '一辆老解放停在厂房门口。墙上还刻着 BIT (大连理工) 的缩写。凌暮雪下了车，用手抹了一下墙壁。',
        'lingmuxue_reaction': '……这是他待过两年的工厂。以前这里轰隆隆的，车间里全是德国机床。现在……什么都没有了。',
    }],
    'zhuanghe': [{
        'name': '庄河',
        'description': '山路。旁边有人说着方言的辽东话。凌暮雪突然说："我阿爷是庄河人。他种参，后来被批斗。"她没看你.',
        'lingmuxue_reaction': '……他死在1976年。死的时候手里还攥着一盒参。我不知道他有没有种出来。反正……他没种成。',
    }],
    'gaizhou': [{
        'name': '盖州',
        'description': '废墟里一棵歪脖子树。树上挂着一个破拖鞋。凌暮雪说："我认识一个人，逃到这里，冻死在树底下。"',
        'lingmuxue_reaction': '……他好像在等人。手里攥着一张糖纸。是黄桃味的。那时候……糖比命贵。',
    }],
    'yingkou': [{
        'name': '营口',
        'description': '港口无数沉船的桅杆插在雪里。凌暮雪说："我看过照片。1939年的营口港。比现在更空。"',
        'lingmuxue_reaction': '……那些船都是空船。船员都死了。唯一活的……是一只猫。站在船头。它没动……两只眼睛盯着我。',
    }],
    'haicheng': [{
        'name': '海城',
        'description': '地震纪念碑。凌暮雪站在碑前，脖子挺得笔直。她说："1975年地震。那个鞠躬的瞬间，被拍下来了。"',
        'lingmuxue_reaction': '……他鞠躬了。对着废墟。对着没人。我那时候……以为那是给谁的鞠躬。现在知道了……是对自己鞠躬。',
    }],
    'anshan': [{
        'name': '鞍山',
        'description': '鞍钢三期厂房的钢架在风里摇晃。凌暮雪说："他以前来过这里访学。他说\'钢铁是男人的脊梁\'。"',
        'lingmuxue_reaction': '……那是他跟我说过的话。他走到高炉前，拍了拍那些钢管。他说"这东西会说话"。我就坐在旁边，听他说了两个小时。',
    }],
    'liaoyang': [{
        'name': '辽阳',
        'description': '辽河冰面裂开一个大口子。车压上去，寒气从裂缝里冒出来。凌暮雪说："我阿爷说，这河以前很暖。现在……没温了。"',
        'lingmuxue_reaction': '……这河吞过好多东西。尸体。冻住的尸体。冰面一裂，它们就能爬上来了……我有点冷。',
    }],
    'shenyang': [{
        'name': '沈阳',
        'description': '解放画报贴在铁西的墙头上。凌暮雪没下车。她握着你的手，手心冰凉。公交车来了，车里坐着幸存的人。',
        'lingmuxue_reaction': '……到了。终于到了。妈妈说……她会在那里等我。不过我现在……不想见她。',
    }],
    'tieling': [
        {
            'name': '铁岭·装甲车队',
            'description': '装甲车队的履带碾过路面，留下深深的印痕。一辆BTR-60残骸斜在路边，炮塔歪着。凌暮雪盯着那些钢铁怪物从身边掠过，身体绷得很紧。',
            'lingmuxue_reaction': '……苏军的战争机器。我看过照片，但亲眼看见……还是不一样。它们开过来的时候，地面都在抖。',
        },
        {
            'name': '铁岭·骑兵巡逻队',
            'description': '一队解放军骑兵从远处驰来，马刀在雪光里闪。领头的是个老战士，他勒住马，打量着你们的卡车。"往北走？小心苏军的装甲车。"',
            'lingmuxue_reaction': '……他们是友军。他说前面三十公里有苏军据点，让我们绕路。',
        },
        {
            'name': '铁岭·废弃加油站',
            'description': '路边有个废弃的加油站，油泵锈迹斑斑。凌暮雪跳下车，用铁棍撬开加油机，里面还有几升柴油。',
            'lingmuxue_reaction': '……运气不错。这些油够我们多跑三十公里。',
        },
        {
            'name': '铁岭·流民车队',
            'description': '三辆马车停在路边，几个流民在生火做饭。他们看见解放牌卡车，警惕地站起来。凌暮雪举起双手，慢慢走过去。',
            'lingmuxue_reaction': '……别紧张。我们是赶路的。你们有铁岭的消息吗？',
        },
        {
            'name': '铁岭·苏军补给车队',
            'description': '五辆苏军卡车停在路边，士兵在卸货。凌暮雪用望远镜看了看："有燃油箱。要不要……？"她没说完，但意思很明显。',
            'lingmuxue_reaction': '…… risky。但如果能弄到燃油，我们能多跑一百公里。',
        },
    ],
    'siping': [
        {
            'name': '四平·四保四平纪念碑',
            'description': '四保四平纪念碑立在风里。凌暮雪下了车，站在碑前看了很久。她说："我爸当年是工委会成员。他来四平开过会。"',
            'lingmuxue_reaction': '……他很少提家里的事。但我记得有一次，他喝多了，说"我们那代人……背的东西太多"。我当时不懂。现在好像懂了一点。',
        },
        {
            'name': '四平·骑兵伏击苏军',
            'description': '远处传来马蹄声和枪声。凌暮雪举起望远镜："骑兵……在伏击苏军运输队。"她放下望远镜，"他们打得很快，马刀砍完就跑。"',
            'lingmuxue_reaction': '……我们要不要帮忙？还是等他们打完？',
        },
        {
            'name': '四平·工委会旧址',
            'description': '一栋破旧的砖房，门牌写着"四平市工委会旧址"。凌暮雪推开门，里面满是灰尘。墙上还挂着当年的标语。',
            'lingmuxue_reaction': '……他在这里开过会。我好像能看见他……坐在那张桌子后面，皱着眉头看文件。',
        },
        {
            'name': '四平·骑兵补给站',
            'description': '一个小型骑兵据点，十几匹马在棚子里吃草。骑兵班长给了你们一些干粮和弹药。"前面苏军多，小心点。"',
            'lingmuxue_reaction': '……他们是好人。给了地图，说可以绕开苏军据点。',
        },
        {
            'name': '四平·苏军指挥部',
            'description': '一栋水泥建筑，窗户被沙袋封住。苏军旗帜在楼顶飘扬。凌暮雪用望远镜观察了一会儿："里面至少有二十个人。"',
            'lingmuxue_reaction': '……硬冲的话，我们会死。绕路吧。',
        },
    ],
    'gongzhuling': [
        {
            'name': '公主岭·1975年报纸',
            'description': '凌暮雪从包里翻出一张泛黄的报纸，1975年的。长春第一机床厂技术员研讨会名单，她父亲的名字排在第二。她的手指在名字上停了几秒。',
            'lingmuxue_reaction': '……找到了。他真的来过这里。你看，他的名字在这里……我有点想哭。但我不能哭，还没到哭的时候。',
        },
        {
            'name': '公主岭·骑兵侦察',
            'description': '一个骑兵侦察兵从远处驰来，马身上还带着血。"前面有苏军巡逻队，至少十辆装甲车。"他指了指东边，"从那边绕，能过去。"',
            'lingmuxue_reaction': '……他说得对。硬冲是送死。我们绕路。',
        },
        {
            'name': '公主岭·父亲同事遗孀',
            'description': '一个老妇人在路边摆摊，卖些破旧的衣物。凌暮雪走过去问："您认识凌学文吗？长春第一机床厂的。"老妇人抬起头，眼神复杂。',
            'lingmuxue_reaction': '……她知道。她说父亲去过长春，但之后……就没人知道去哪了。',
        },
        {
            'name': '公主岭·苏军补给站',
            'description': '一个小型苏军补给站，几个士兵在抽烟。凌暮雪观察了一会儿："守卫不多。如果从侧面绕过去……"',
            'lingmuxue_reaction': '……可以试试。但小心点。',
        },
        {
            'name': '公主岭·拖拉机站',
            'description': '一个废弃的拖拉机站，还有几桶柴油。凌暮雪检查了一下："还能用。"',
            'lingmuxue_reaction': '……运气不错。这些油够我们跑到长春。',
        },
    ],
    'changchun': [
        {
            'name': '长春·伪满皇宫',
            'description': '伪满皇宫的红墙还在，大门紧闭。凌暮雪站在门前，看着那些旧时代的痕迹。',
            'lingmuxue_reaction': '……这里以前是溥仪住的地方。现在……什么都没有了。',
        },
        {
            'name': '长春·一汽旧址',
            'description': '一汽旧址的大门紧闭。凌暮雪走进一间废弃的办公室，桌上只留下一封信和一本日记。人不在，命运悬而未决。',
            'lingmuxue_reaction': '……他不在了。只有这个。信上说"等你能看懂的时候，就明白了"。我看不懂……我真的看不懂。为什么他总是这样……',
        },
        {
            'name': '长春·骑兵接应',
            'description': '一队骑兵从城内驰出，领头的是个年轻军官。"你们是从沈阳来的？我们接到命令，接应北上的人员。"',
            'lingmuxue_reaction': '……他们是解放军。他说城里还有苏军，但他们在组织反击。',
        },
        {
            'name': '长春·长春医学院',
            'description': '长春医学院的大门还开着。凌暮雪走进去，看到墙上的研究公告。有一篇论文的作者栏里，写着父亲的名字。',
            'lingmuxue_reaction': '……他在研究什么？这篇论文……1975年的。他离开前，在这里工作过。',
        },
        {
            'name': '长春·苏军指挥部',
            'description': '苏军占领了长春市政府大楼。旗帜在楼顶飘扬。凌暮雪用望远镜看了看："里面人很多。"',
            'lingmuxue_reaction': '……硬冲是送死。我们得绕过去。',
        },
        {
            'name': '长春·父亲同事家',
            'description': '一栋破旧的居民楼。凌暮雪敲开一户门，一个中年人探出头。"你找谁？"凌暮雪说："我找凌学文。我是他女儿。"',
            'lingmuxue_reaction': '……他知道父亲。但他说，1975年之后，就再也没人见过他了。',
        },
    ],
    # 哈尔滨围城段 (Day 23-38)
    'daoli': [
        {
            'name': '道里·中央大街',
            'description': '中央大街的石板路还在。凌暮雪走在上面，脚步声在空荡荡的街道上回响。她说："以前这里人来人往。现在只有风。"',
            'lingmuxue_reaction': '……人都不见了。只剩下空荡荡的店铺。',
        },
        {
            'name': '道里·解放军据点',
            'description': '一栋俄式老建筑被改造成临时据点，沙袋堆在门口。一个受伤的士兵靠在墙角，手里还握着枪。凌暮雪蹲下来检查他的伤口。',
            'lingmuxue_reaction': '……他还活着。但血快流干了。我们需要绷带和止血药。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +10,
                'rebel_territory': -5,
                'soviet_pressure': -3,
                'agent_relations': {'china': +8},
            },
            'father_clue': True,
        },
        {
            'name': '道里·特工联络点',
            'description': '一家咖啡馆的后门，墙上画着粉笔标记。凌暮雪敲了三下门，没人回应。她推开门，里面空无一人，桌上留着一张纸条。',
            'lingmuxue_reaction': '……他们撤了。纸条上写着"北岗安全屋"。这是父亲的笔迹吗？我不确定。',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'china': +12},
                'soviet_pressure': -2,
            },
            'father_clue': True,
        },
        {
            'name': '道里·苏军巡逻队',
            'description': '三辆BTR装甲车缓缓驶过街道，苏军士兵端着AK警惕地观察四周。凌暮雪拉着你的袖子，躲进一条小巷。',
            'lingmuxue_reaction': '……别动。他们的机枪手在扫视屋顶。等他们过去。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +5,
            },
        },
        {
            'name': '道里·造反派活动',
            'description': '广场上聚集了几百人，红旗飘扬。一个年轻人站在卡车上发表演讲："打倒修正主义！"凌暮雪远远地看着，表情复杂。',
            'lingmuxue_reaction': '……他们还太年轻。不知道自己在喊什么。走吧，别被看见。',
            'entry_method_hint': 'rebel_infiltrate',
            'strategic_effects': {
                'rebel_territory': +8,
            },
        },
        {
            'name': '道里·父亲线索碎片',
            'description': '在一栋废弃公寓的信箱里，凌暮雪找到一封未寄出的信。信封上写着父亲的名字，邮戳是1976年3月。',
            'lingmuxue_reaction': '……他来过这里。信上说"我在动力区等你"。那是多久以前的事？',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'china': +5},
            },
            'father_clue': True,
        },
        {
            'name': '道里·潜行任务',
            'description': '前方路口有苏军检查站，两名士兵在盘查路人。凌暮雪指了指旁边的小巷："我们可以从那里绕过去，但要快。"',
            'lingmuxue_reaction': '……跟紧我。别回头。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': -2,
            },
        },
    ],
    'nangang': [
        {
            'name': '南岗·造反派势力区',
            'description': '整条街都被涂满了标语。几个戴红袖章的年轻人拦住去路，质问你们的来历。凌暮雪冷静地出示了一张伪造的通行证。',
            'lingmuxue_reaction': '……别紧张。让他们看通行证。如果他们起疑心，我们就跑。',
            'entry_method_hint': 'rebel_infiltrate',
            'strategic_effects': {
                'rebel_territory': +5,
            },
        },
        {
            'name': '南岗·苏军指挥部',
            'description': '原哈尔滨市政府大楼现在是苏军的临时指挥部。坦克停在院子里，无线电天线林立。凌暮雪用望远镜观察了很久。',
            'lingmuxue_reaction': '……至少有两个连的兵力。强攻是不可能的。我们需要情报，看看有没有后门或密道。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +10,
            },
        },
        {
            'name': '南岗·情报交换点',
            'description': '一家书店的地下室，昏暗的灯光下坐着几个人。其中一个人抬起头，看了凌暮雪一眼，递过来一张地图。',
            'lingmuxue_reaction': '……这是苏军的巡逻路线图。他说父亲三天前来过这里，拿走了另一份地图。',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'china': +10},
                'soviet_pressure': -5,
            },
            'father_clue': True,
        },
        {
            'name': '南岗·父亲线索',
            'description': '在一间出租屋的床底下，凌暮雪找到一个铁盒。里面装着父亲的笔记，记录了一些奇怪的符号和坐标。',
            'lingmuxue_reaction': '……这些符号我见过。在他的日记里。这是某种密码吗？还是……实验数据？',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'china': +8},
            },
            'father_clue': True,
        },
        {
            'name': '南岗·战斗事件',
            'description': '突然爆发的枪战。造反派和苏军在街上交火，子弹在头顶呼啸。凌暮雪拉着你躲在一辆废弃的卡车后面。',
            'lingmuxue_reaction': '……趴下！等他们打完我们再走。你有受伤吗？',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': -5,
                'rebel_territory': -3,
            },
        },
        {
            'name': '南岗·谈判事件',
            'description': '一个造反派头目认出了凌暮雪，提出交易："把那份地图给我，我让你安全通过南岗。"凌暮雪冷笑一声。',
            'lingmuxue_reaction': '……你觉得我会信你？地图可以给你，但我要先看到我父亲的消息。',
            'entry_method_hint': 'rebel_infiltrate',
            'strategic_effects': {
                'rebel_territory': +3,
                'agent_relations': {'china': +5},
            },
            'father_clue': True,
        },
    ],
    'daowai': [
        {
            'name': '道外·解放军伤员撤离',
            'description': '一群解放军战士正在转移伤员。担架上的士兵脸色苍白，腿上缠着渗血的绷带。凌暮雪主动上前帮忙。',
            'lingmuxue_reaction': '……让我来。我有急救经验。你们需要医生，不是搬运工。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +8,
                'agent_relations': {'china': +10},
            },
        },
        {
            'name': '道外·军统据点',
            'description': '一栋不起眼的民宅，窗户上挂着厚厚的窗帘。凌暮雪敲了特定的节奏，门开了一条缝，一双警惕的眼睛盯着外面。',
            'lingmuxue_reaction': '……我们是来找凌学文的。他说过这里的暗号。开门吧，我们没有恶意。',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'china': +15},
                'soviet_pressure': -3,
            },
            'father_clue': True,
        },
        {
            'name': '道外·撤退路线',
            'description': '地图上标记了一条秘密通道，通往城外。但入口处被瓦砾堵住了一半。凌暮雪试着推开一块石头。',
            'lingmuxue_reaction': '……这条路能走，但要清理一下。你来搬石头，我来望风。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': -2,
            },
        },
        {
            'name': '道外·苏军补给站',
            'description': '几辆军用卡车停在仓库门口，士兵们正在卸货。箱子上印着俄文标签。凌暮雪悄悄靠近，查看其中一个箱子。',
            'lingmuxue_reaction': '……是弹药和药品。如果我们能拿走一些，后面的路会好走很多。但风险很大。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +5,
                'pla_strength': +3,
            },
        },
        {
            'name': '道外·父亲线索',
            'description': '在一个老工人的回忆中，凌暮雪得知父亲曾经在这里待过一周，修理一台奇怪的机器。工人指了指远处的高塔。',
            'lingmuxue_reaction': '……高塔？他在那里做什么？谢谢你，老人家。我们会去看看。',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'china': +5},
            },
            'father_clue': True,
        },
        {
            'name': '道外·潜行任务',
            'description': '夜晚的道外街道被探照灯照亮。凌暮雪计算着灯光的间隔："等灯扫到另一边，我们有三秒钟时间冲过去。"',
            'lingmuxue_reaction': '……准备好了吗？三、二、一，跑！',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': -3,
            },
        },
    ],
    'xiangfang': [
        {
            'name': '香坊·苏军装甲集群部署',
            'description': '十几辆坦克和装甲车整齐排列在空地上，苏军士兵在进行维护。凌暮雪躲在远处的树丛后，用望远镜观察。',
            'lingmuxue_reaction': '……这是一个装甲营的规模。硬碰硬我们必死无疑。只能绕行或智取。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +12,
            },
        },
        {
            'name': '香坊·日特联络点',
            'description': '一家日式风格的居酒屋，招牌已经褪色。凌暮雪推开门，里面坐着一个老人，正在擦拭一把武士刀。',
            'lingmuxue_reaction': '……你是日本人的后代？我父亲来过这里吗？老人点点头，指了指二楼。',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'japan': +10},
            },
            'father_clue': True,
        },
        {
            'name': '香坊·侦察任务',
            'description': '凌暮雪需要确认前方桥梁是否被炸毁。她匍匐前进，接近桥面，发现桥墩上有新的炸药痕迹。',
            'lingmuxue_reaction': '……桥还能走，但不稳固。我们必须轻装快速通过，不能开车。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': -3,
            },
        },
        {
            'name': '香坊·父亲线索',
            'description': '在一间实验室的废墟里，凌暮雪找到一张照片。照片上是父亲和一个穿白大褂的女人，背景是某个研究所。',
            'lingmuxue_reaction': '……这个女人是谁？她看父亲的眼神……不对劲。照片背面写着"1974年夏，北京"。',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'china': +5},
            },
            'father_clue': True,
        },
        {
            'name': '香坊·战斗事件',
            'description': '遭遇一队苏军侦察兵。对方发现了你们，开始射击。凌暮雪迅速找到掩体，回击火力。',
            'lingmuxue_reaction': '……他们只有三个人。我们包抄过去，速战速决！',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': -3,
                'soviet_pressure': +5,
            },
        },
        {
            'name': '香坊·营救任务',
            'description': '一个被俘的解放军情报员被关在临时牢房里。凌暮雪撬开锁，扶起虚弱的情报员。',
            'lingmuxue_reaction': '……你还活着就好。告诉我们，你见过凌学文吗？情报员虚弱地点点头。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +5,
                'agent_relations': {'china': +12},
            },
            'father_clue': True,
        },
    ],
    'dongli': [
        {
            'name': '动力区·父亲被围困的老厂区',
            'description': '原哈尔滨动力设备厂的旧厂房，已经被炮火摧毁了一半。凌暮雪站在门口，深吸一口气："他就在里面。我能感觉到。"',
            'lingmuxue_reaction': '……学长，陪我一起进去。不管里面有什么，我们一起面对。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +5,
                'agent_relations': {'china': +10},
            },
            'father_clue': True,
        },
        {
            'name': '动力区·最终营救',
            'description': '在厂房深处，凌暮雪找到了父亲。他坐在一张桌子后面，面前摊开着大量文件。听到脚步声，他抬起头，眼神疲惫但坚定。',
            'lingmuxue_reaction': '……爸。我终于找到你了。你为什么……为什么不早点联系我？',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +10,
                'agent_relations': {'china': +15},
                'soviet_pressure': -5,
            },
            'father_clue': True,
        },
        {
            'name': '动力区·多路径选择',
            'description': '父亲提出了三个方案：A)立即撤离，B)销毁证据后撤离，C)等待援军。凌暮雪看着你，等待你的决定。',
            'lingmuxue_reaction': '……你怎么看？时间不多了。我们必须做出选择。',
            'strategic_effects': {
                'pla_strength': +3,
            },
            'father_clue': True,
        },
        {
            'name': '动力区·造反派围攻',
            'description': '大批造反派包围了厂区，要求交出"叛徒凌学文"。凌暮雪挡在父亲身前，握紧了手中的枪。',
            'lingmuxue_reaction': '……想抓他，先过我这一关。学长，准备好突围了吗？',
            'entry_method_hint': 'rebel_infiltrate',
            'strategic_effects': {
                'rebel_territory': +10,
                'pla_strength': -8,
            },
        },
        {
            'name': '动力区·解放军支援',
            'description': '就在危急时刻，远处传来号角声。一支解放军小分队赶到，与造反派展开激战。凌暮雪松了一口气。',
            'lingmuxue_reaction': '……援军来了。趁现在混乱，我们带父亲离开。快！',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +15,
                'rebel_territory': -8,
                'soviet_pressure': -5,
            },
        },
        {
            'name': '动力区·父亲的秘密',
            'description': '在撤离前，父亲交给凌暮雪一个保险箱钥匙："这里面是所有真相。等安全了，再打开它。"凌暮雪接过钥匙，手心出汗。',
            'lingmuxue_reaction': '……到底是什么真相，让你躲了这么多年？爸，我希望这次之后，一切都结束了。',
            'strategic_effects': {
                'agent_relations': {'china': +10},
            },
            'father_clue': True,
        },
        {
            'name': '动力区·最终抉择',
            'description': '撤离途中遇到分叉路：左边是安全但遥远的路线，右边是危险但快速的捷径。凌暮雪看着父亲，又看向你。',
            'lingmuxue_reaction': '……我听你的。你说走哪边，我们就走哪边。',
            'strategic_effects': {
                'pla_strength': +2,
            },
            'father_clue': True,
        },
    ],
    'dehui': [
        {
            'name': '德惠·溃退的解放军',
            'description': '一队溃退的解放军士兵从北边过来。"哈尔滨被围了。我们是从南边防线逃出来的。"',
            'lingmuxue_reaction': '……他们知道苏军的防线在哪里。',
            'entry_method_hint': 'soviet_gap',
        },
        {
            'name': '德惠·骑兵联络点',
            'description': '一个骑兵据点。"你们是去哈尔滨的？我们有兄弟在里面，可以带你们进去——但得帮我们一个忙。"',
            'lingmuxue_reaction': '……他们能带我们走军事通道。',
            'entry_method_hint': 'pla_entry',
        },
        {
            'name': '德惠·流民的消息',
            'description': '几个从哈尔滨逃出来的流民在路边生火。"西边防线松，夜里巡逻少。我们从那儿钻出来的。"',
            'lingmuxue_reaction': '……苏军的部署有弱点。',
            'entry_method_hint': 'soviet_gap',
        },
        {
            'name': '德惠·侦察兵的地图',
            'description': '一个落单的侦察兵把一张手绘地图塞给你。"苏军在哈尔滨西边的兵力薄弱。趁夜穿过，有机会。"',
            'lingmuxue_reaction': '……这张图很有用。',
            'entry_method_hint': 'soviet_gap',
        },
        {
            'name': '德惠·物资补给点的老兵',
            'description': '一个老兵在废弃的补给点整理弹药。"想进哈尔滨？帮我把这批弹药送到骑兵连，他们知道怎么带你进去。"',
            'lingmuxue_reaction': '……这是交易。但值得。',
            'entry_method_hint': 'pla_entry',
        },
        {
            'name': '德惠·父亲的旧部',
            'description': '一个中年男人认出凌暮雪。"你是凌工的女儿？你爸以前帮过我。我知道一条路，能带你们进哈尔滨。"',
            'lingmuxue_reaction': '……他认识爸爸。也许我们能信任他。',
            'entry_method_hint': 'pla_entry',
        },
        # === VDV & 飞行员事件追加 ===
        {
            'name': '德惠·苏军 VDV 集结',
            'description': '德惠郊外有苏军空降兵集结。"他们在准备进攻哈尔滨。" 凌暮雪用望远镜观察："至少一个营的规模。"',
            'lingmuxue_reaction': '……空降兵？这是要空降哈尔滨市区。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +5,
            },
        },
        {
            'name': '德惠·被困飞行员',
            'description': '一架被击落的苏军 Mi-24 直升机残骸。飞行员还活着，被造反派俘虏。"救他？还是不管？"',
            'lingmuxue_reaction': '……他是敌人。但如果救他，KGB 的关系会提升。',
            'entry_method_hint': 'agent_tunnel',
            'strategic_effects': {
                'agent_relations': {'soviet': +15},
            },
        },
        # === 追加战斗事件 ===
        {
            'name': '德惠·苏军装甲纵队',
            'description': '一支苏军 T-72 坦克纵队从德惠经过。"至少 10 辆。他们在向哈尔滨推进。"',
            'lingmuxue_reaction': '……不能硬碰。等他们过去。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +8,
            },
            'requires': {'military_skill': 50},
        },
        {
            'name': '德惠·解放军突围',
            'description': '一队解放军士兵被苏军包围在德惠火车站。"他们需要支援！"',
            'lingmuxue_reaction': '……要救他们吗？',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +12,
            },
            'requires': {'military_skill': 60},
        },
        {
            'name': '德惠·造反派路障',
            'description': '造反派在德惠设了路障。"交过路费，不然别想过去。"',
            'lingmuxue_reaction': '……造反派？他们也开始收过路费了。',
            'entry_method_hint': 'rebel_infiltrate',
            'strategic_effects': {
                'rebel_territory': +5,
            },
        },
        # === 迷路解放军加入事件 ===
        {
            'name': '德惠·迷路的解放军',
            'description': '几个解放军士兵从树林里出来。"我们和部队走散了。你们是去哪的？"',
            'lingmuxue_reaction': '……他们是解放军。收留他们？',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +8,
                'agent_relations': {'china': +10},
            },
            'reward': {
                'ammo': 15,
                'military_skill_boost': 5,
            },
        },
    ],
    'taolaizhao': [
        {
            'name': '陶赖昭·总参二局联络点',
            'description': '一间废弃的仓库里有人。"总参二局的。我们有哈尔滨地下通道的地图。"',
            'lingmuxue_reaction': '……他们知道密道。',
            'entry_method_hint': 'agent_tunnel',
        },
        {
            'name': '陶赖昭·松花江渔民',
            'description': '一个老渔民说："冰还没化。我昨天还从冰上走过去。但江中间有几处裂缝，得小心。"',
            'lingmuxue_reaction': '……从江上走？这很危险，但可能。',
            'entry_method_hint': 'river_crossing',
        },
        {
            'name': '陶赖昭·特工接头人',
            'description': '一个穿中山装的男人坐在河边。"我在等你。你父亲让我带句话——地下入口在松花江大桥北侧三百米。"',
            'lingmuxue_reaction': '……他认识爸爸。他说有密道。',
            'entry_method_hint': 'agent_tunnel',
        },
        {
            'name': '陶赖昭·冰面侦察',
            'description': '凌暮雪用望远镜观察松花江冰面："冰层够厚，能走人。但江中心有几处薄弱点，得标记出来。"',
            'lingmuxue_reaction': '……如果能避开那些裂缝，我们可以从冰上过去。',
            'entry_method_hint': 'river_crossing',
        },
        {
            'name': '陶赖昭·渔民的警告',
            'description': '老渔民补充道："夜里别走。苏军在江对岸有探照灯。白天冰面反光，他们看不见。"',
            'lingmuxue_reaction': '……白天走冰面，趁反光掩护。',
            'entry_method_hint': 'river_crossing',
        },
        {
            'name': '陶赖昭·父亲的旧友',
            'description': '一个老人认出凌暮雪。"你是学文的女儿？你爸以前帮过我。我知道一条地下通道，能进哈尔滨。"',
            'lingmuxue_reaction': '……他认识爸爸。也许我们能信任他。',
            'entry_method_hint': 'agent_tunnel',
        },
        # === VDV & 飞行员事件追加 ===
        {
            'name': '陶赖昭·VDV 空降场',
            'description': '陶赖昭镇外有苏军临时空降场。运输机还在起降。"他们在这里集结空降兵。"',
            'lingmuxue_reaction': '……这是进攻哈尔滨的前进基地。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +8,
            },
        },
        {
            'name': '陶赖昭·跳伞逃生的飞行员',
            'description': '一个苏军飞行员跳伞逃生，被村民发现。他请求帮助。"如果你帮我，我可以告诉你哈尔滨的苏军部署。"',
            'lingmuxue_reaction': '……他用俄语说的。你听得懂。',
            'entry_method_hint': 'agent_tunnel',
            'requires': {'russian_skill': 40},
            'strategic_effects': {
                'agent_relations': {'soviet': +12},
                'father_clue': True,
            },
        },
        # === 追加战斗事件 ===
        {
            'name': '陶赖昭·炮击区',
            'description': '陶赖昭正在被双方炮击。炮弹在周围爆炸。"快找掩体！"',
            'lingmuxue_reaction': '……这是交火区。我们必须穿过。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'pla_strength': -5,
                'soviet_pressure': +5,
            },
            'requires': {'military_skill': 55},
        },
        {
            'name': '陶赖昭·VDV 空降',
            'description': '苏军运输机低空飞过。空降兵开始跳伞。"他们在陶赖昭空降！"',
            'lingmuxue_reaction': '……VDV？这是精锐。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +12,
                'pla_strength': -8,
            },
        },
        {
            'name': '陶赖昭·解放军反空降',
            'description': '解放军正在反击 VDV 空降兵。"我们需要火力支援！"',
            'lingmuxue_reaction': '……用无线电协调火力？这是你的专长。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +15,
                'agent_relations': {'china': +10},
            },
            'requires': {'radio_skill': 60, 'military_skill': 50},
        },
        # === 迷路解放军加入事件 ===
        {
            'name': '陶赖昭·溃散的解放军班',
            'description': '一个班的解放军士兵，班长说："我们的排长死了。现在我们是溃兵。有枪有弹药，但没有方向。"',
            'lingmuxue_reaction': '……他们需要一个方向。我们可以带他们一起走。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +12,
                'agent_relations': {'china': +12},
            },
            'reward': {
                'ammo': 20,
                'military_skill_boost': 8,
            },
            'requires': {'speech_skill': 40},
        },
    ],
    'shuangcheng': [
        {
            'name': '双城·造反派控制区',
            'description': '造反派控制了双城镇。他们的袖标是红布条。"你们是从南边来的？哈尔滨的造反派兄弟在城里等你们。"',
            'lingmuxue_reaction': '……如果我们假装是造反派的人，能不能混进去？',
            'entry_method_hint': 'rebel_infiltrate',
        },
        {
            'name': '双城·苏军装甲集群侦察',
            'description': '凌暮雪用望远镜观察苏军部署："他们在哈尔滨西边的兵力比较薄弱。夜间巡逻有间隙。"',
            'lingmuxue_reaction': '……我们可以趁夜间穿过。',
            'entry_method_hint': 'soviet_gap',
        },
        {
            'name': '双城·造反派的邀请',
            'description': '一个戴红袖章的年轻人走过来。"你们是去哈尔滨的？我们的人在里面。跟着我们，能混进去。"',
            'lingmuxue_reaction': '……这是机会。但得小心。',
            'entry_method_hint': 'rebel_infiltrate',
        },
        {
            'name': '双城·侦察兵的地图',
            'description': '一个解放军侦察兵把一张手绘地图塞给你。"苏军在夜里有两小时巡逻空档。趁那时候穿过防线。"',
            'lingmuxue_reaction': '……这张图很有用。',
            'entry_method_hint': 'soviet_gap',
        },
        {
            'name': '双城·流民的消息',
            'description': '几个从哈尔滨逃出来的流民说："造反派控制区的围墙有个缺口，我们从那儿钻出来的。"',
            'lingmuxue_reaction': '……也许我们能从那里混进去。',
            'entry_method_hint': 'rebel_infiltrate',
        },
        {
            'name': '双城·父亲的旧部',
            'description': '一个中年男人认出凌暮雪。"你是凌工的女儿？你爸以前帮过我。我知道苏军防线的弱点，能带你们穿过去。"',
            'lingmuxue_reaction': '……他认识爸爸。也许我们能信任他。',
            'entry_method_hint': 'soviet_gap',
        },
        {
            'name': '双城·装甲突破任务',
            'description': '解放军装甲部队准备突破苏军防线。"我们需要你引导火炮——用无线电告诉炮兵苏军阵地的坐标。"这是一次自杀式任务，但成功后可以直接进入哈尔滨。',
            'lingmuxue_reaction': '……这是你的专长。引导火炮，协调突击。通讯兵的价值就在这里。',
            'entry_method_hint': 'pla_entry',
            'is_major_mission': True,
            'requires': {
                'radio_skill': 70,
                'military_skill': 60,
            },
            'dangers': [
                'airstrike',
                'artillery',
                'minefield',
                'counterattack',
            ],
            'success_effects': {
                'pla_strength': +30,
                'father_clue': True,
                'entry_to_harbin': True,
            },
            'failure_effects': {
                'pla_strength': -40,
                'player_death': True,
            },
        },
        {
            'name': '双城·苏军巡逻间隙',
            'description': '你侦察到苏军巡逻队每隔 20 分钟有一次间隙。"如果趁这个窗口穿过防线……" 这是最隐蔽的方式，但需要精确的无线电技能来协调时机。',
            'lingmuxue_reaction': '……你需要用无线电协调穿越时机。一旦错过窗口，就暴露了。',
            'entry_method_hint': 'soviet_gap',
            'is_major_mission': True,
            'requires': {
                'radio_skill': 65,
            },
            'success_effects': {
                'entry_to_harbin': True,
                'soviet_relation': +10,
            },
            'failure_effects': {
                'soviet_relation': -20,
                'player_injury': True,
            },
        },
        {
            'name': '双城·造反派走私路线',
            'description': '一个造反派走私贩子找到你。"我有一条秘密路线可以进哈尔滨。但你要帮我运一批货进去。" 这是一条灰色路线，风险大但快。',
            'lingmuxue_reaction': '……和造反派合作？这很危险，但如果成功，我们可以直接进入他们的控制区。',
            'entry_method_hint': 'rebel_infiltrate',
            'is_major_mission': True,
            'requires': {
                'speech_skill': 60,
                'politics_skill': 50,
            },
            'success_effects': {
                'entry_to_harbin': True,
                'rebel_relation': +15,
                'rebel_territory': +5,
            },
            'failure_effects': {
                'rebel_relation': -25,
                'player_injury': True,
            },
        },
        # === VDV & 飞行员事件追加 ===
        {
            'name': '双城·VDV 最后集结',
            'description': '双城郊外是苏军空降兵最后的集结地。"他们今晚就会空降哈尔滨。"',
            'lingmuxue_reaction': '……时间不多了。我们必须马上进城。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'soviet_pressure': +10,
                'pla_strength': -5,
            },
        },
        {
            'name': '双城·重伤的飞行员',
            'description': '一个重伤的苏军飞行员在路边。"帮帮我……我可以告诉你你父亲在哪。"',
            'lingmuxue_reaction': '……他知道父亲的位置？但救他意味着帮敌人。',
            'entry_method_hint': 'agent_tunnel',
            'requires': {'russian_skill': 50, 'speech_skill': 40},
            'strategic_effects': {
                'agent_relations': {'soviet': +20},
                'father_clue': True,
            },
        },
        # === 追加战斗事件 ===
        {
            'name': '双城·地雷区',
            'description': '双城外有大片地雷区。"绕路要花 3 天，直穿只要 3 小时。"',
            'lingmuxue_reaction': '……直穿风险太大。但时间不多了。',
            'entry_method_hint': 'soviet_gap',
            'strategic_effects': {
                'pla_strength': -3,
            },
            'requires': {'military_skill': 65},
        },
        {
            'name': '双城·造反派据点',
            'description': '造反派占领了双城镇。他们的头目说："帮我们打苏军，我们就让你过去。"',
            'lingmuxue_reaction': '……和造反派合作？这很危险。',
            'entry_method_hint': 'rebel_infiltrate',
            'strategic_effects': {
                'rebel_territory': +8,
                'agent_relations': {'taiwan': +5},
            },
        },
        {
            'name': '双城·最后防线',
            'description': '解放军在双城建立了最后防线。"苏军就在 10 公里外。我们是最后的屏障。"',
            'lingmuxue_reaction': '……如果我们不帮忙，这道防线撑不住。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +20,
                'soviet_pressure': -5,
            },
            'requires': {'military_skill': 70, 'radio_skill': 65},
        },
        # === 迷路解放军加入事件 ===
        {
            'name': '双城·受伤的解放军战士',
            'description': '一个受伤的解放军战士倒在路边。"帮帮我……我的部队在哈尔滨。"',
            'lingmuxue_reaction': '……救他。他会告诉我们哈尔滨的情况。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +10,
                'agent_relations': {'china': +15},
            },
            'reward': {
                'ammo': 10,
                'military_skill_boost': 6,
            },
            'requires': {'military_skill': 45},
        },
    ],
    'harbin_arrival': [
        {
            'name': '哈尔滨郊外·解放军据点',
            'description': '解放军在郊外有一个临时据点。"我们的人在里面。如果你帮我们，我们可以带你进去。"',
            'lingmuxue_reaction': '……他们能带我们走军事通道。',
            'entry_method_hint': 'pla_entry',
        },
        {
            'name': '哈尔滨郊外·特工接头',
            'description': '一个穿西装的人在路边等你。"我知道你在找人。我有办法让你进去——但你要帮我做一件事。"',
            'lingmuxue_reaction': '……他是特工。他说有密道。',
            'entry_method_hint': 'agent_tunnel',
        },
        {
            'name': '哈尔滨郊外·最终选择',
            'description': '站在哈尔滨郊外的高地上，凌暮雪看着你："我们有几个选择：找解放军、联系特工、趁夜穿过苏军防线、混入造反派控制区，或者从松花江冰面过去。"',
            'lingmuxue_reaction': '……学长，你说走哪条路？',
            'entry_method_hint': None,
        },
        {
            'name': '哈尔滨郊外·围城景象',
            'description': '远处传来炮声和爆炸声，城市被炮火摧毁。凌暮雪握紧你的手："他在里面。我们必须进去。"',
            'lingmuxue_reaction': '……这座城市像列宁格勒。',
            'entry_method_hint': None,
        },
        {
            'name': '哈尔滨郊外·流民营地',
            'description': '城外聚集了大量流民，搭建起临时帐篷。有人议论："西边苏军防线夜里松，我们从那儿钻出来的。"',
            'lingmuxue_reaction': '……也许我们能从那里穿过去。',
            'entry_method_hint': 'soviet_gap',
        },
        {
            'name': '哈尔滨郊外·多路径确认',
            'description': '凌暮雪整理了一下装备："我们有几条路：解放军接应、特工密道、苏军防线缺口、造反派控制区潜入，或者从松花江冰面过去。"',
            'lingmuxue_reaction': '……学长，不管选哪条路，我们一起面对。',
            'entry_method_hint': None,
        },
        {
            'name': '哈尔滨郊外·父亲线索',
            'description': "一个老人认出凌暮雪。\"你是凌工的女儿？你爸前几天来过这里，说要去动力区。他留了句话——'进城后去道里区安全屋'。\"",
            'lingmuxue_reaction': '……他认识爸爸。他说有密道能进城里。',
            'entry_method_hint': 'agent_tunnel',
        },
        # === VDV & 飞行员事件追加 ===
        {
            'name': '哈尔滨郊外·VDV 空降开始',
            'description': '夜空中传来运输机的轰鸣。苏军空降兵开始空投。"他们在空降哈尔滨市区！"',
            'lingmuxue_reaction': '……战争开始了。我们必须马上进去。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': -10,
                'rebel_territory': +5,
            },
        },
        {
            'name': '哈尔滨郊外·最后的飞行员',
            'description': '一个苏军飞行员被造反派追捕。"救我！我知道你父亲在动力区！"',
            'lingmuxue_reaction': '……这是最后一条线索了。',
            'entry_method_hint': 'agent_tunnel',
            'requires': {'russian_skill': 60},
            'strategic_effects': {
                'agent_relations': {'soviet': +25},
                'father_clue': True,
            },
        },
        # === 追加战斗事件 ===
        {
            'name': '哈尔滨郊外·VDV 总攻',
            'description': '苏军 VDV 开始总攻哈尔滨。运输机群在头顶飞过。"他们要空投整个师！"',
            'lingmuxue_reaction': '……这是最后的窗口。必须在他们合围前进去。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'soviet_pressure': +20,
                'pla_strength': -15,
            },
        },
        {
            'name': '哈尔滨郊外·解放军最后的突击',
            'description': '解放军装甲部队准备最后突击。"这是最后一次机会。跟我们冲进去！"',
            'lingmuxue_reaction': '……这是自杀式任务。但这是唯一的路。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +25,
                'agent_relations': {'china': +15},
            },
            'requires': {'radio_skill': 70, 'military_skill': 70},
        },
        {
            'name': '哈尔滨郊外·造反派叛变',
            'description': '造反派突然叛变，攻击解放军后方。"他们在背后捅刀子！"',
            'lingmuxue_reaction': '……造反派叛变了？这打乱了所有计划。',
            'entry_method_hint': 'rebel_infiltrate',
            'strategic_effects': {
                'pla_strength': -20,
                'rebel_territory': +15,
            },
        },
        # === 迷路解放军加入事件 ===
        {
            'name': '哈尔滨郊外·最后的解放军',
            'description': '几个解放军士兵从防线退下来。"哈尔滨快守不住了。但城里还有人。"',
            'lingmuxue_reaction': '……他们知道城里的情况。跟着他们，我们能进去。',
            'entry_method_hint': 'pla_entry',
            'strategic_effects': {
                'pla_strength': +15,
                'agent_relations': {'china': +18},
            },
            'reward': {
                'ammo': 25,
                'military_skill_boost': 10,
            },
        },
    ],
    # === 库页岛分支节点事件（西伯利亚→渡海→库页岛） ===
    'siberia_start': [
        {
            'name': '西伯利亚·进入冻土',
            'description': '你们进入了西伯利亚。气温骤降，能见度很低。白茫茫的冻土延伸到天际。',
            'lingmuxue_reaction': '……好冷。我们真的要穿过这里吗？',
        },
        {
            'name': '西伯利亚·熊的踪迹',
            'description': '雪地上有巨大的熊爪印。"那是棕熊的。它们还在附近。"',
            'lingmuxue_reaction': '……熊？我们可以绕路吗？',
        },
        {
            'name': '西伯利亚·废弃伐木场',
            'description': '一座被遗弃的伐木场。圆木堆得到处都是，铁链在风里晃。凌暮雪从工棚里翻出半桶柴油。',
            'lingmuxue_reaction': '……运气。这些油够我们多撑两天。',
        },
        {
            'name': '西伯利亚·冻僵的尸体',
            'description': '路边蜷着一具尸体，已经冻成了石头。手里攥着一封没寄出去的信。凌暮雪蹲下来看了一眼信封上的地址。',
            'lingmuxue_reaction': '……他也是往北走的。他没走到。',
        },
        {
            'name': '西伯利亚·猎人的小屋',
            'description': '一间半埋在雪里的小木屋。屋里有个老人，他靠打猎活着。他看见你们的解放牌卡车，眼睛亮了一下。',
            'lingmuxue_reaction': '……他说前面五十公里没柴。让我们带上他的劈柴。',
        },
        {
            'name': '西伯利亚·冰裂的河流',
            'description': '河面结着厚冰，但中间裂开一道缝。黑色的水从缝里渗出来，冒着寒气。凌暮雪敲了敲冰面，听了听回声。',
            'lingmuxue_reaction': '……承重够。但只能从这边过。你跟着我的车辙走。',
        },
        {
            'name': '西伯利亚·苏联林业站',
            'description': '远处一座挂着苏军标志的林业站。烟囱在冒烟。凌暮雪举起望远镜观察了一会儿。',
            'lingmuxue_reaction': '……里面有四个人。我们绕过去，别让他们看见车牌。',
        },
    ],
    'siberia_deep': [
        {
            'name': '西伯利亚深处·苏联巡逻队',
            'description': '远处传来摩托雪橇的声音。苏联森林警察在巡逻。三辆雪橇，每辆两人。',
            'lingmuxue_reaction': '……他们发现我们了吗？',
            'requires': {'speech_skill': 50},  # 可以谈判
        },
        {
            'name': '西伯利亚深处·狼群',
            'description': '夜晚，狼群的嚎叫声此起彼伏。它们围住了营地。十几双绿眼睛在火光外闪烁。',
            'lingmuxue_reaction': '……狼……我们必须守住火堆。',
        },
        {
            'name': '西伯利亚深处·废弃集体农庄',
            'description': '一座被遗弃的集体农庄。谷仓里还有发霉的面粉。凌暮雪抓了一把闻了闻，又丢掉。',
            'lingmuxue_reaction': '……坏了。不能吃。但谷仓能挡风，今晚在这扎营。',
        },
        {
            'name': '西伯利亚深处·鄂温克猎人',
            'description': '一个鄂温克猎人骑着驯鹿从林子里出来。他打量着你们，用不太流利的汉语说："往北走？要渡海？"',
            'lingmuxue_reaction': '……他知道我们要去哪。他说海峡对面有日本人的船。',
        },
        {
            'name': '西伯利亚深处·暴风雪围困',
            'description': '暴风雪把你们困在了一个山口。三天三夜。柴火快烧完了，食物也快没了。',
            'lingmuxue_reaction': '……再撑一天。再撑一天就能出去。我信你。',
        },
        {
            'name': '西伯利亚深处·KGB暗哨',
            'description': '一棵松树上钉着一块反光的铁皮。凌暮雪看见后立刻刹住车——那是KGB的暗哨标记，说明附近有人在监视。',
            'lingmuxue_reaction': '……别动。前面有眼睛。倒车，从岔路走。',
            'requires': {'military_skill': 55},
        },
        {
            'name': '西伯利亚深处·冻土上的脚印',
            'description': '雪地上有一串脚印，是军用靴。从脚印深度看，是负重的人。凌暮雪蹲下来量了量步幅。',
            'lingmuxue_reaction': '……是个逃兵。和我们一样。他比我们先走了一天。',
        },
    ],
    'strait_start': [
        {
            'name': '海峡起点·准备渡海',
            'description': '你们到达了鞑靼海峡。对岸就是库页岛。但海面波涛汹涌，浮冰在浪里撞来撞去。',
            'lingmuxue_reaction': '……海况很差。我们真的要现在出发吗？',
        },
        {
            'name': '海峡起点·KGB边防站',
            'description': '一个KGB边防站就在附近。探照灯在夜里扫来扫去。他们可能发现了你们。',
            'lingmuxue_reaction': '……KGB？这比苏联边防军更危险。',
            'requires': {'military_skill': 60},  # 需要潜行规避
        },
        {
            'name': '海峡起点·废弃港口',
            'description': '一个废弃的港口。栈桥塌了一半，但水里还泊着几条破船。凌暮雪跳上一条看起来还能用的渔船，敲了敲船帮。',
            'lingmuxue_reaction': '……这条船的龙骨是好的。发动机要修。给我两个小时。',
        },
        {
            'name': '海峡起点·日本走私贩',
            'description': '一个会说日语和俄语的男人在港口兜售渡海服务。"五桶柴油，送你们过海。我有快艇。"凌暮雪盯着他的纹身看了半天。',
            'lingmuxue_reaction': '……他是日本人。他说能送我们过去。学长，你信他吗？',
        },
        {
            'name': '海峡起点·流民的渡海故事',
            'description': '一群流民围在火堆旁。其中一个老人讲他去年渡海的经历——船在半路翻了，只有他活了下来。',
            'lingmuxue_reaction': '……他说海中间有暗流。要避开。他画给我看了。',
        },
        {
            'name': '海峡起点·苏军巡逻艇基地',
            'description': '北边五公里是苏军巡逻艇的基地。凌暮雪用望远镜数了数泊位的数量。',
            'lingmuxue_reaction': '……至少三艘巡逻艇。我们必须趁他们换班的空档走。',
        },
        {
            'name': '海峡起点·冰面侦察',
            'description': '凌暮雪一个人走到岸边，用铁棍戳了戳海冰的边缘。她回来的时候脸冻得发红，但眼神是定的。',
            'lingmuxue_reaction': '……冰缘开始化了。不能再从冰上走。只能开船。',
        },
    ],
    'tatar_strait': [
        {
            'name': '鞑靼海峡·暴风雪',
            'description': '暴风雪在海上肆虐。船体在风浪中摇晃。浪头打到甲板上，瞬间就结成了冰。',
            'lingmuxue_reaction': '……浪太大了！船会翻的！',
            'is_sea_crossing': True,
        },
        {
            'name': '鞑靼海峡·苏联巡逻艇',
            'description': '一艘苏联巡逻艇正在海面上搜索。它的探照灯扫过来，光柱在水面上划过。',
            'lingmuxue_reaction': '……他们来了！我们必须加速！',
        },
        {
            'name': '鞑靼海峡·浮冰撞击',
            'description': '海面上漂着大块浮冰。船头撞上去，发出沉闷的响声。凌暮雪抓着舵，把船头偏开。',
            'lingmuxue_reaction': '……别撞！浮冰能把船撞散。我绕过去。',
        },
        {
            'name': '鞑靼海峡·发动机故障',
            'description': '发动机突然熄火。凌暮雪骂了一句，钻进机舱。船在浪里打转，没有任何动力。',
            'lingmuxue_reaction': '……油管冻住了。给我五分钟。别动！',
        },
        {
            'name': '鞑靼海峡·海上遇难者',
            'description': '海面上漂着一块木板，木板上趴着一个人。已经冻僵了，但手里还攥着一根绳子。凌暮雪看了很久，没说话。',
            'lingmuxue_reaction': '……他比我们先走。他没过去。',
        },
        {
            'name': '鞑靼海峡·对岸的灯光',
            'description': '风雪稍歇。对岸——库页岛——出现了零星的灯光。凌暮雪指着那个方向，声音有点抖。',
            'lingmuxue_reaction': '……看见了吗？那是岸。我们快到了。',
        },
        {
            'name': '鞑靼海峡·搁浅',
            'description': '船在离岸三百米的地方搁浅了。底下的沙洲刮着船底。凌暮雪跳下水，水深到腰。',
            'lingmuxue_reaction': '……车开不过去。我们得把东西扛过去。学长，下来推。',
        },
    ],
    'sakhalin': [
        {
            'name': '库页岛·抵达',
            'description': '你们终于抵达库页岛。这里是苏联的盲区。北岸的废弃哨所还立着，但里面没人。',
            'lingmuxue_reaction': '……我们到了。但这里好荒凉。',
        },
        {
            'name': '库页岛·日本渔民村',
            'description': '一个小渔村，住着几个日本裔的老人。他们还留着战前的习惯。看见你们，没问来历，先递上一碗热鱼汤。',
            'lingmuxue_reaction': '……他们是日本人。但他们没有恶意。学长，这鱼汤……好喝。',
        },
        {
            'name': '库页岛·苏联哨所废墟',
            'description': '一座被遗弃的苏联哨所。墙上还挂着斯大林像，玻璃碎了。桌上的台历停在1979年12月。',
            'lingmuxue_reaction': '……他们走得很急。连电台都没带走。我能修好。',
        },
        {
            'name': '库页岛·森林里的鄂伦春人',
            'description': '在岛中央的森林里，遇到一户鄂伦春人家。他们世代在这片林子里打猎，对苏日之争漠不关心。',
            'lingmuxue_reaction': '……他们不在乎谁占领这里。他们只在乎鹿。我懂他们。',
        },
        {
            'name': '库页岛·地下掩体',
            'description': '凌暮雪在哨所地下发现了一个掩体。里面有几十年前的日本军械，还有一台还能用的发电机。',
            'lingmuxue_reaction': '……日本人留下的。这发电机……我修得好。够我们用一年。',
        },
        {
            'name': '库页岛·海上漂流瓶',
            'description': '在岸边捡到一个漂流瓶。瓶里是一封信，写的是日语。凌暮雪让你念给她听。信上说，等战争结束，就回北海道。',
            'lingmuxue_reaction': '……写这信的人不知道战争会不会结束。但他还在等。我们也在等。',
        },
        {
            'name': '库页岛·最终抉择',
            'description': '站在库页岛北岸的高地上，你们面临选择：留在岛上扎根，还是继续北上寻找更远的安全地。凌暮雪看着你，等你做决定。',
            'lingmuxue_reaction': '……学长，你说了算。我们留在这里，还是继续走。我都跟着你。',
        },
    ],
    # === 海参崴分支节点事件（最残酷分支：信任崩塌，队友叛变）===
    'vladivostok_outskirts': [
        {
            'name': '海参崴外围·安全期',
            'description': '这里很安静。没有苏军，也没有解放军。KGB 给你们划了一片缓冲区，暂时没人敢动。',
            'lingmuxue_reaction': '……终于安全了。',
            'safe_zone': True,
        },
        {
            'name': '海参崴外围·废弃村庄',
            'description': '一个被遗弃的村庄。屋顶塌了一半，但墙还在。烟囱里没烟。凌暮雪推开一扇门，里面有一张没叠的被子和半碗凉了的粥。',
            'lingmuxue_reaction': '……有人刚走。走得很急。我们今晚能在这里住。',
            'safe_zone': True,
        },
        {
            'name': '海参崴外围·解放军侦察兵',
            'description': '远处有解放军侦察兵的踪迹。马蹄印从东边的山口一直延伸到公路边。他们还在搜索。',
            'lingmuxue_reaction': '……他们还没放弃。但暂时还没找到我们。',
        },
        {
            'name': '海参崴外围·苏军哨兵',
            'description': '一个苏军哨兵站在路口。他看见你们的解放牌卡车，没拦，只是抬手示意通过。KGB 的人打过招呼了。',
            'lingmuxue_reaction': '……他们放行了。这种安全感，让我更不安。',
        },
        {
            'name': '海参崴外围·流民车队',
            'description': '几辆马车从南边过来。流民说解放军正在山那边集结，似乎在准备一场大规模搜索。凌暮雪让他们喝了口热水。',
            'lingmuxue_reaction': '……他们说山那边的解放军越来越多。我们的安全期，可能快结束了。',
        },
        {
            'name': '海参崴外围·老兵的警告',
            'description': '一个老兵坐在路边抽旱烟。他看了一眼你们的车牌，又看了一眼凌暮雪，压低声音说："姑娘，你最好别让他跟解放军走得太近。"',
            'lingmuxue_reaction': '……他知道点什么。但他没说完就走了。',
        },
        {
            'name': '海参崴外围·篝火夜',
            'description': '安全期的最后一夜。凌暮雪拨着火，突然说："……学长，你有没有想过，这一切什么时候是个头。"',
            'lingmuxue_reaction': '……我以前觉得到了安全的地方就结束了。现在发现……没有安全的地方。',
            'safe_zone': True,
        },
    ],
    'vladivostok_suburbs': [
        {
            'name': '海参崴近郊·伏击预警',
            'description': '你发现路边有埋伏的痕迹。新翻的土，被踩断的草茎，还有半截没掐灭的烟头。解放军在这里设了伏击圈。',
            'lingmuxue_reaction': '……我们必须绕路。',
            'requires': {'military_skill': 55},
        },
        {
            'name': '海参崴近郊·骑兵追击',
            'description': '马蹄声从后方传来。解放军骑兵在追击！至少五骑，马刀在雪光里闪。他们认出了车牌。',
            'lingmuxue_reaction': '……快跑！他们追上来了！',
        },
        {
            'name': '海参崴近郊·废弃加油站',
            'description': '路边有个废弃的加油站。油泵锈死了，但地下油罐还能抽出来几升柴油。凌暮雪跳下车，用铁棍撬开了盖板。',
            'lingmuxue_reaction': '……够我们再跑三十公里。但他们的马比我们的车快。',
        },
        {
            'name': '海参崴近郊·游击小队',
            'description': '一支三人解放军游击小队从树林里出来。他们端着 56 半，领头的是个戴眼镜的指导员。他盯着你们看了很久。',
            'lingmuxue_reaction': '……他认出你了。他在确认你的身份。',
        },
        {
            'name': '海参崴近郊·村民告密',
            'description': '一个村民拦住你们的车。"前面有解放军。我昨天看见他们在修工事。"他犹豫了一下，又说："你们……是不是从南边来的？"',
            'lingmuxue_reaction': '……他不知道该帮谁。但他选择了告诉我们。',
        },
        {
            'name': '海参崴近郊·路障',
            'description': '一棵倒下的树横在公路上。这不是天灾——树是被锯断的。两侧的灌木丛里隐约能看见反光。凌暮雪立刻刹住车。',
            'lingmuxue_reaction': '……这是路障。两边有人。倒车，别下车。',
            'requires': {'military_skill': 50},
        },
        {
            'name': '海参崴近郊·叛变队友的影子',
            'description': '后视镜里闪过一个熟悉的身影。那个之前和你一起从哈尔滨出来的老兵——他在追击队伍里。他换了军装，臂章是解放军的。',
            'lingmuxue_reaction': '……是他。他归队了。学长，我们现在连自己人都不能信了。',
        },
    ],
    'vladivostok_city': [
        {
            'name': '海参崴市区·炮击',
            'description': '炮击开始了！炮弹在周围爆炸。玻璃碎了一地，墙壁在晃。是解放军的炮兵阵地在覆盖这片区域——他们已经把这里当成了猎场。',
            'lingmuxue_reaction': '……找掩体！快！',
            'is_artillery': True,
        },
        {
            'name': '海参崴市区·港口',
            'description': '海参崴港。几艘渔船还泊着，船帆破烂。码头上有苏军在巡逻，但他们没拦你们——KGB 的通行令还在生效。',
            'lingmuxue_reaction': '……还有船。如果上了船，他们就追不上了。',
        },
        {
            'name': '海参崴市区·巷战',
            'description': '一条街被解放军控制了。街口架着机枪，几个士兵在换弹。凌暮雪拉着你的袖子躲进一条巷子。',
            'lingmuxue_reaction': '……他们封锁了这条街。我们得绕。',
            'requires': {'military_skill': 60},
        },
        {
            'name': '海参崴市区·最后的追击',
            'description': '马蹄声、脚步声、口哨声，从四面八方涌来。解放军合围了。领头的正是那个叛变的老兵，他举着枪，喊你投降。',
            'lingmuxue_reaction': '……他不只是叛变。他是回来带你回去的。',
        },
        {
            'name': '海参崴市区·苏联军官',
            'description': '一个苏军军官拦住你们。他用俄语说："你们不能再待在这里了。解放军的攻势太猛。港口有条船，今晚就走。"凌暮雪给他敬了个礼。',
            'lingmuxue_reaction': '……他叫我们走。这次是真的要走。',
            'requires': {'russian_skill': 50},
        },
        {
            'name': '海参崴市区·最后的逃亡',
            'description': '你必须逃离海参崴。港口有船可以离开——开往日本海，或者更远的无人区。凌暮雪抓着你的手，手心全是汗。',
            'lingmuxue_reaction': '……我们必须上船。现在就走。',
            'is_final_escape': True,
        },
        {
            'name': '海参崴市区·凌暮雪的诀别',
            'description': '登上船的最后一刻，凌暮雪突然停下。她回头看了看燃烧的城市，又看了看你。"……学长，如果有一天你也叛变，别告诉我。我宁愿不知道。"',
            'lingmuxue_reaction': '……我信你。但我信不动了。',
        },
    ],
    # === 南下北京·毛派分支节点事件 ===
    'harbin_south': [
        {
            'name': '哈尔滨·南下决定',
            "description": "你决定南下北京。凌暮雪握着你的手：'就算是受审，我也要和你一起死。'",
            'lingmuxue_reaction': '……学长，我跟你走。不管去哪里。',
            'is_branch_start': True,
        },
        {
            'name': '哈尔滨·造反派伏击',
            'description': '刚出城就遭遇造反派伏击！他们的目标是凌暮雪！',
            'lingmuxue_reaction': '……他们来抓我了！',
            'is_kidnap_attempt': True,
        },
        {
            'name': '哈尔滨·阴谋线索',
            'description': '在道里区的一个安全屋里，你发现了造反派的阴谋文件。他们要在北京发动政变。',
            'lingmuxue_reaction': '……我们必须阻止他们。',
            'add_conspiracy_evidence': True,
        },
        {
            'name': '哈尔滨·最后的补给',
            'description': '在出发前，你们最后一次补充物资。一个老人递给你们一张地图："这是去北京的路，小心点。"',
            'lingmuxue_reaction': '……谢谢老人家。我们会小心的。',
        },
        {
            'name': '哈尔滨·苏军侦察',
            'description': '远处有苏军侦察车的引擎声。凌暮雪拉着你的袖子躲进一条小巷。',
            'lingmuxue_reaction': '……等他们过去再走。',
        },
        {
            'name': '哈尔滨·告别',
            'description': '站在哈尔滨郊外的高地上，凌暮雪最后看了一眼这座城市。"再见了。也许再也回不来了。"',
            'lingmuxue_reaction': '……学长，走吧。前面还有很长的路。',
        },
    ],
    'shenyang_south': [
        {
            'name': '沈阳·阴谋线索',
            'description': '在沈阳发现造反派的阴谋文件。他们要在北京发动政变。',
            'lingmuxue_reaction': '……我们必须阻止他们。',
            'add_conspiracy_evidence': True,
        },
        {
            'name': '沈阳·绑架尝试',
            'description': '造反派在沈阳车站试图绑架凌暮雪！',
            'lingmuxue_reaction': '……学长！救我！',
            'is_kidnap_attempt': True,
        },
        {
            'name': '沈阳·旧友重逢',
            'description': '在沈阳遇到了父亲的老同事。他给了你们一些干粮和弹药。"去北京？小心点，路上不太平。"',
            'lingmuxue_reaction': '……他是好人。给了我们很多帮助。',
        },
        {
            'name': '沈阳·土匪路障',
            'description': '土匪在公路上设了路障。"交过路费，不然别想过去。"',
            'lingmuxue_reaction': '……我们不能硬拼。绕路吧。',
        },
        {
            'name': '沈阳·解放军检查站',
            'description': '一个解放军检查站拦住了你们。"出示通行证。"凌暮雪冷静地递上伪造的文件。',
            'lingmuxue_reaction': '……希望这个能骗过他们。',
        },
        {
            'name': '沈阳·夜晚扎营',
            'description': '在沈阳郊外扎营。凌暮雪盯着火堆："……学长，你害怕吗？我也害怕。但我不后悔。"',
            'lingmuxue_reaction': '……只要和你在一起，我就不怕。',
        },
    ],
    'tianjin': [
        {
            'name': '天津·最后的准备',
            'description': '天津是最后的休整点。进入北京后就没有退路了。',
            'lingmuxue_reaction': '……你害怕吗？我也害怕。但我不后悔。',
        },
        {
            'name': '天津·造反派追踪',
            'description': '造反派一直在追踪你们。他们在天津布下了天罗地网。',
            'lingmuxue_reaction': '……我们必须小心。',
        },
        {
            'name': '天津·港口情报',
            'description': '在天津港口，你们听到了关于北京的最新消息。"造反派正在集结，准备行动。时间不多了。"',
            'lingmuxue_reaction': '……我们必须加快脚步。',
        },
        {
            'name': '天津·秘密通道',
            'description': '一个神秘人告诉你们有一条秘密通道可以避开造反派的封锁进入北京。"但要小心，里面可能有埋伏。"',
            'lingmuxue_reaction': '……这是他给我们的最后机会吗？',
        },
        {
            'name': '天津·流民警告',
            'description': '从北京逃出来的流民说："城里到处都是造反派的人。他们在搜捕什么人。"',
            'lingmuxue_reaction': '……他们在找我们。',
        },
        {
            'name': '天津·最终抉择',
            'description': '在天津的最后一夜。凌暮雪看着你："明天就要进北京了。你确定要继续吗？"',
            'lingmuxue_reaction': '……就算是受审，我也要和你一起死。',
        },
    ],
    'beijing': [
        {
            'name': '北京·到达',
            'description': '你们到达北京。这座城市表面上平静，暗地里波涛汹涌。',
            'lingmuxue_reaction': '……我们到了。接下来怎么办？',
        },
        {
            'name': '北京·最后的抉择',
            'description': '你面临抉择：揭露造反派阴谋，但可能面临受审。凌暮雪握住你的手。',
            'lingmuxue_reaction': '……就算是受审，我也要和你一起死。',
            'is_final_choice': True,
        },
        {
            'name': '北京·造反派总部',
            'description': '造反派的指挥部就在市中心。他们正在策划一场大规模的清洗行动。',
            'lingmuxue_reaction': '……我们必须阻止他们。但现在怎么做？',
        },
        {
            'name': '北京·地下抵抗组织',
            'description': '一个地下抵抗组织联系了你们。"我们知道你们的来意。我们需要证据来揭露他们的阴谋。"',
            'lingmuxue_reaction': '……我们有证据。可以交给你们。',
        },
        {
            'name': '北京·最后的对峙',
            'description': '造反派发现了你们的行踪。大批人马包围了你们藏身的地方。凌暮雪握紧了手中的枪。',
            'lingmuxue_reaction': '……学长，我们一起面对。不管结果如何。',
        },
        {
            'name': '北京·真相大白',
            'description': '在抵抗组织的帮助下，你们成功揭露了造反派的阴谋。但代价是巨大的。凌暮雪看着你，眼中含泪。',
            'lingmuxue_reaction': '……我们做到了。但这条路，太长了。',
        },
    ],
    # === 南下北京·造反派分支节点事件 ===
    'harbin_rebel': [
        {
            'name': '哈尔滨·造反派合作',
            'description': '你决定与造反派合作。苏军承诺保护你。',
            'lingmuxue_reaction': '……学长，你确定要这样做吗？',
            'is_branch_start': True,
        },
        {
            'name': '哈尔滨·队友质疑',
            'description': '你的队友质疑你的决定。"你真的要和造反派合作？"',
            'lingmuxue_reaction': '……我不赞同。但我跟你走。',
        },
        {
            'name': '哈尔滨·最后的补给',
            'description': '出发前最后一次补充物资。一个神秘人递给你一张地图："这是去北京的路，小心点。"',
            'lingmuxue_reaction': '……谢谢。我们会小心的。',
        },
        {
            'name': '哈尔滨·苏军侦察机',
            'description': '天空中传来引擎声。一架苏军侦察机低空掠过，似乎在确认你们的行踪。',
            'lingmuxue_reaction': '……他们在监视我们？还是保护？',
        },
        {
            'name': '哈尔滨·告别',
            'description': '站在哈尔滨郊外的高地上，凌暮雪最后看了一眼这座城市。"再见了。也许再也回不来了。"',
            'lingmuxue_reaction': '……学长，走吧。前面还有很长的路。',
        },
    ],
    'shenyang_rebel': [
        {
            'name': '沈阳·苏军支援',
            'description': '苏军装甲部队加入你们。有他们在，战斗变得简单。',
            'lingmuxue_reaction': '……有苏军在，我们不会输。但这样对吗？',
            'soviet_support': True,
        },
        {
            'name': '沈阳·解放军伏击',
            'description': '解放军试图伏击你们。但苏军空军及时赶到。',
            'lingmuxue_reaction': '……苏军救了我们。',
        },
        {
            'name': '沈阳·民兵撤退',
            'description': '当地民兵看到苏军标志后立即撤退。无人伤亡。',
            'lingmuxue_reaction': '……他们害怕苏军。这样也好。',
        },
        {
            'name': '沈阳·旧友重逢',
            'description': '在沈阳遇到了父亲的老同事。他给了你们一些干粮和弹药。"去北京？小心点，路上不太平。"',
            'lingmuxue_reaction': '……他是好人。给了我们很多帮助。',
        },
        {
            'name': '沈阳·夜晚扎营',
            'description': '在沈阳郊外扎营。凌暮雪盯着火堆："……学长，你害怕吗？我也害怕。但我不后悔。"',
            'lingmuxue_reaction': '……只要和你在一起，我就不怕。',
        },
    ],
    'tianjin_rebel': [
        {
            'name': '天津·最后的警告',
            'description': '一个队友最后警告你："现在回头还来得及。"',
            'lingmuxue_reaction': '……学长，我们还来得及吗？',
        },
        {
            'name': '天津·忠心测试预告',
            'description': '造反派通知你：进入北京前，必须通过忠心测试。',
            'lingmuxue_reaction': '……忠心测试？那是什么意思？',
            'foreshadows_loyalty_test': True,
        },
        {
            'name': '天津·港口情报',
            'description': '在天津港口，你们听到了关于北京的最新消息。"造反派正在集结，准备行动。时间不多了。"',
            'lingmuxue_reaction': '……我们必须加快脚步。',
        },
        {
            'name': '天津·流民警告',
            'description': '从北京逃出来的流民说："城里到处都是造反派的人。他们在搜捕什么人。"',
            'lingmuxue_reaction': '……他们在找我们。',
        },
        {
            'name': '天津·最终抉择',
            'description': '在天津的最后一夜。凌暮雪看着你："明天就要进北京了。你确定要继续吗？"',
            'lingmuxue_reaction': '……就算是受审，我也要和你一起死。',
        },
    ],
    'beijing_rebel': [
        {
            'name': '北京·表忠心大会',
            'description': '你站在台上。凌暮雪被押到台前。造反派头目说："揪斗她，证明你的忠诚。"',
            'lingmuxue_reaction': '……学长，你不会真的……',
            'is_loyalty_test': True,
            'must_denounce_ling': True,
        },
        {
            'name': '北京·凌暮雪自尽',
            'description': '当晚，凌暮雪在囚禁中自尽。你活下来了。但你失去了一切。',
            'lingmuxue_reaction': None,  # 她已死亡
            'ling_death': True,
        },
        {
            'name': '北京·队友离弃',
            'description': '你的队友们一个接一个地离开。最后只剩下苏方背景的队友。',
            'lingmuxue_reaction': None,
            'teammates_abandoned': True,
        },
        {
            'name': '北京·最后的对峙',
            'description': '造反派发现了你们的行踪。大批人马包围了你们藏身的地方。但苏军及时赶到解围。',
            'lingmuxue_reaction': None,
            'soviet_rescue': True,
        },
        {
            'name': '北京·真相大白',
            'description': '在苏军的帮助下，你们成功控制了北京。但代价是巨大的。凌暮雪已经不在了。',
            'lingmuxue_reaction': None,
            'ending_trigger': True,
        },
    ],
}

