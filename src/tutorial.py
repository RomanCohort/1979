# -*- coding: utf-8 -*-
"""Tutorial - 第0天教程系统（核爆前一天·正常生活）

第0天时间线：
  早晨：宿舍醒来，去无线电实验室
  中午：食堂，和凌暮雪吃饭
  下午：校园探索（图书馆/操场/教学楼）
  晚上：校园散步，关系时刻
  夜晚：睡觉（第一个存档点）

第1天核爆日：
  早晨：核爆警报，逃向山洞
  中午：山洞取车/枪/物资
  下午：逃出大连，开始逃亡
"""


class TutorialScene:
    """单个教程场景。

    Args:
        name: 场景名称，如"早晨·宿舍"
        description: 场景描述文本
        location: 地点字符串
        teaching_points: 教学内容列表，每项为(标题, 描述)元组
    """

    def __init__(self, name: str, description: str, location: str,
                 teaching_points: list = None):
        self.name = name
        self.description = description
        self.location = location
        self.teaching_points = teaching_points or []

    def run(self, player=None, lingmuxue=None) -> None:
        """运行该场景，展示描述和教学内容。"""
        print(f"\n{'=' * 56}")
        print(f"【{self.name}】")
        print(f"{'=' * 56}")
        print()
        print(self.description)
        print()
        print(f"地点：{self.location}")

        if self.teaching_points:
            print("\n教学内容：")
            for point_name, point_desc in self.teaching_points:
                print(f"  · {point_name}：{point_desc}")

        # 等待玩家确认
        input("\n按回车继续...")


# 第0天教程场景（核爆前一天·正常生活）
TUTORIAL_DAY0_SCENES = [
    TutorialScene(
        name="早晨·宿舍",
        description=(
            "阳光透过窗户照进来。你从床上坐起来，今天是1979年12月20日，普通的一天。\n"
            "窗外的广播里放着《东方红》，舍友还在呼呼大睡。\n"
            "今天你要去无线电实验室调试一台短波电台。"
        ),
        location="大连理工大学·男生宿舍",
        teaching_points=[
            ("起床", "按回车起床，开始新的一天"),
            ("查看状态", "输入'状态'查看你的HP/精神/物资"),
            ("移动", "输入'去实验室'移动到无线电实验室"),
        ]
    ),
    TutorialScene(
        name="上午·无线电实验室",
        description=(
            "实验室里，电台发出轻微的杂音。窗外是熟悉的校园景色。\n"
            "导师让你调试一台短波电台，练习扫描和监听。\n"
            "这是你作为通讯团学员兵的日常工作。"
        ),
        location="大连理工大学·无线电实验室",
        teaching_points=[
            ("无线电操作", "输入'扫描'扫描附近信号"),
            ("监听", "输入'监听'听15分钟，可能获得情报"),
            ("无线电Lv2", "你的无线电Lv2，可以解密简单摩尔斯码"),
        ]
    ),
    TutorialScene(
        name="中午·食堂",
        description=(
            "食堂里弥漫着饭菜的香气。凌暮雪已经端着饭盒在等你了。\n"
            "她看到你来了，微微低头，把饭盒往你这边推了推。\n"
            "'今天的菜……还不错。'她小声说。"
        ),
        location="大连理工大学·食堂",
        teaching_points=[
            ("对话", "输入'对话'和凌暮雪说话"),
            ("关系系统", "和她对话会提升好感度和信任度"),
            ("关键对话", "凌暮雪说：'你下午有空吗？我想去图书馆。'"),
            ("选择回应", "输入'好' → 关系+5，好感度55→60"),
        ]
    ),
    TutorialScene(
        name="下午·校园探索",
        description=(
            "阳光正好，校园里很安静。图书馆的烟囱冒着淡淡的白烟。\n"
            "你可以去图书馆找书，去操场走走，或者去教学楼看看。\n"
            "这是核爆前最后一个平静的下午。"
        ),
        location="大连理工大学·校园",
        teaching_points=[
            ("探索", "输入'去图书馆'探索该区域"),
            ("物资拾取", "探索可能找到书籍/物资"),
            ("书籍拾取", "图书馆可能找到《无线电教材》《赤脚医生手册》"),
        ]
    ),
    TutorialScene(
        name="晚上·校园散步",
        description=(
            "夕阳西下，你和凌暮雪在校园里散步。操场上没有人，只有风声。\n"
            "她走得很慢，偶尔看你一眼，又迅速移开目光。\n"
            "'……今天谢谢你陪我。'她轻声说，脸有点红。"
        ),
        location="大连理工大学·操场",
        teaching_points=[
            ("感情系统", "好感度60-70时，凌暮雪会主动搭话"),
            ("亲密时刻", "好感度60+可触发亲密事件"),
            ("关键场景", "凌暮雪：'……今天谢谢你陪我。'（好感+3）"),
        ]
    ),
    TutorialScene(
        name="夜晚·宿舍",
        description=(
            "夜深了。你回到宿舍，准备睡觉。\n"
            "窗外的星星很亮，明天应该是个晴天。\n"
            "你不知道，这将是最后一个能安心入睡的夜晚。"
        ),
        location="大连理工大学·男生宿舍",
        teaching_points=[
            ("存档", "输入'存档'保存进度（第一个存档点）"),
            ("睡觉", "输入'睡觉'恢复疲劳，进入第1天"),
        ]
    ),
]

# 第1天核爆场景
NUCLEAR_DAY1_SCENES = [
    TutorialScene(
        name="次日早晨·核爆",
        description=(
            "刺耳的警报声把你惊醒。窗外，远处城市方向升起一朵巨大的蘑菇云。\n"
            "广播里传来紧急通知：核打击 imminent。\n"
            "整个世界在这一刻崩塌了。"
        ),
        location="大连理工大学·男生宿舍",
        teaching_points=[
            ("紧急情况", "核爆警报响起！"),
            ("凌暮雪", "凌暮雪冲进来：'快跑！去山洞！我爸说过的那个山洞！'"),
            ("逃跑", "输入'跟凌暮雪走'逃向山洞"),
        ]
    ),
    TutorialScene(
        name="中午·山洞",
        description=(
            "你们跑到大连郊区的山洞。凌暮雪打开一扇隐蔽的门。\n"
            "门后是一辆解放牌卡车和一杆56半步枪。\n"
            "'我爸……他让我带你来这里。'她的声音有些颤抖。"
        ),
        location="大连郊区·山洞",
        teaching_points=[
            ("山洞", "门后是一辆解放牌卡车和一杆56半步枪"),
            ("凌暮雪", "'我爸……他让我带你来这里。'"),
            ("取车枪", "输入'取车'获得解放牌卡车，输入'取枪'获得56半"),
            ("物资", "山洞里有父亲留的物资：柴油/罐头/面粉/毛毯/书籍"),
        ]
    ),
    TutorialScene(
        name="下午·逃出大连",
        description=(
            "远处又传来爆炸声。必须马上离开。\n"
            "发动卡车，碾过冻土，你们开始了漫长的逃亡之路。\n"
            "身后，是你熟悉的校园，和你曾经拥有的正常生活。"
        ),
        location="大连郊区·山洞外",
        teaching_points=[
            ("上车", "输入'上车'进入解放牌卡车"),
            ("驾驶", "输入'前进'开始逃亡"),
            ("正式游戏", "教程结束，正式游戏开始"),
        ]
    ),
]


class TutorialManager:
    """教程管理器。负责按顺序运行所有教程场景。"""

    def __init__(self):
        self.day0_scenes = TUTORIAL_DAY0_SCENES
        self.nuclear_day1_scenes = NUCLEAR_DAY1_SCENES
        self.current_scene_idx = 0
        self.tutorial_complete = False

    def run_tutorial(self, player=None, lingmuxue=None) -> None:
        """运行完整教程（第0天 + 第1天核爆）。"""
        # 第0天
        for scene in self.day0_scenes:
            scene.run(player, lingmuxue)

        # 第1天核爆
        for scene in self.nuclear_day1_scenes:
            scene.run(player, lingmuxue)

        self.tutorial_complete = True
        print("\n" + "=" * 56)
        print("教程结束。正式游戏开始。")
        print("=" * 56)

    def skip_tutorial(self) -> None:
        """跳过教程。"""
        self.tutorial_complete = True


def start_tutorial():
    """开始教程入口函数。

    Returns:
        TutorialManager: 教程管理器实例

    Note:
        实际运行时需要传入 player 和 lingmuxue 实例，
        由 game.py 调用 tutorial_manager.run_tutorial(player, lingmuxue)
    """
    print("=" * 56)
    print("               1 9 7 9")
    print("            第0天 · 核爆前一天")
    print("=" * 56)
    print()
    print("1979年12月20日。大连理工大学。")
    print("这是普通的一天。")
    print("你不知道，这将是最后一个普通的日子。")
    print()

    tutorial = TutorialManager()
    return tutorial
