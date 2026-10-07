# -*- coding: utf-8 -*-
"""JapanUSABranch - 日本/美国结局分支（出国线）

解锁条件：
    - 获得签证（visa_obtained = True）
    - 亲密度 >= 80
    - 完成台湾/美国/日本任一方特工任务

结局分级（基于双方 professional_level）：
    - 任一 >= 5 -> 华裔专家结局（最好）
    - 双方 >= 3 -> 工程师结局（中等）
    - 双方 < 3 -> 中餐馆洗盘子/流浪结局（最差）
"""


class JapanUSABranch:
    """日本/美国结局分支状态"""

    def __init__(self):
        self.visa_obtained = False
        self.destination = None  # 'japan' or 'usa'
        self.ending_tier = None  # 'expert', 'engineer', 'laborer'

    def can_unlock(self, ling_intimacy, taiwan_relation, usa_relation,
                   japan_relation, visa_obtained):
        """检查是否解锁日本/美国分支"""
        nato_unlocked = (taiwan_relation >= 65 or usa_relation >= 65
                         or japan_relation >= 65)
        return (
            visa_obtained and
            ling_intimacy >= 80 and
            nato_unlocked
        )

    def determine_ending(self, game):
        """根据专业等级决定结局

        Args:
            game: 游戏主实例（需包含 player 和 ling 属性）

        Returns:
            str: 结局描述文本
        """
        player_level = getattr(game.player, 'professional_level', 1)
        ling_level = getattr(game.ling, 'professional_level', 1)

        # 任一 >= 5 -> 华裔专家
        if player_level >= 5 or ling_level >= 5:
            self.ending_tier = 'expert'
            return "你们成为海外华裔专家，在学术界享有盛誉。"

        # 双方 >= 3 -> 工程师
        elif player_level >= 3 and ling_level >= 3:
            self.ending_tier = 'engineer'
            return "你们成为工程师，在海外科技公司工作，生活稳定。"

        # 双方 < 3 -> 洗盘子/流浪
        else:
            self.ending_tier = 'laborer'
            return "你们在中餐馆洗盘子，或者流浪街头，生活艰难。"

    def get_ending_text(self):
        """获取完整结局文本"""
        if self.ending_tier == 'expert':
            return """
【华裔专家结局】
你们成功抵达 {destination}。凭借卓越的专业技能，你们成为海外华裔专家。
凌暮雪在学术界发表多篇论文，你成为知名研究员。
虽然远离故土，但你们找到了新的归属。
""".format(destination=self.destination)

        elif self.ending_tier == 'engineer':
            return """
【工程师结局】
你们成功抵达 {destination}。凭借专业技能，你们成为工程师。
凌暮雪在科技公司工作，你在研究机构任职。
生活稳定，虽然平凡，但很幸福。
""".format(destination=self.destination)

        else:
            return """
【洗盘子/流浪结局】
你们成功抵达 {destination}，但没有专业技能。
你们在中餐馆洗盘子，或者流浪街头。
生活艰难，但至少还在一起。
凌暮雪：'……至少我们还有彼此。'
""".format(destination=self.destination)
