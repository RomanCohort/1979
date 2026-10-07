# -*- coding: utf-8 -*-
"""SkillCheck - 技能检定系统

哈尔滨段营救父亲需要技能检定。技能来源于 player 属性：
- radio_skill: 无线电技术（0-100）- 通讯兵本职
- military_skill: 军事技能（0-100）- 射击/战术/侦察
- speech_skill: 口才（0-100）- 谈判/说服
- russian_skill: 俄语（0-100）- 0=不懂, 30=基础, 60=流利, 80+精通
- politics_skill: 政治素养（0-100）- 对派系/政治的理解

营救路径硬性要求：
- 潜行营救：radio_skill≥80, military_skill≥80
- 谈判营救：speech/russian/politics 均≥60 + 造反派地盘≤40
- 苏军协助营救：KGB 关系≥70
- 强攻营救：military_skill≥50 + PLA战力≥40
"""

# 玩家初始技能（沈阳军区通讯团学员兵·党员）
# 无线电是本职强项，军事技能中等，俄语有基础（边境驻军），口才/政治一般
DEFAULT_PLAYER_SKILLS = {
    'radio_skill': 70,      # 通讯兵本职
    'military_skill': 55,   # 学员兵，中等
    'speech_skill': 35,     # 一般
    'russian_skill': 25,    # 边境驻军学过基础
    'politics_skill': 45,   # 党员，但年轻
}


class SkillCheck:
    """技能检定"""

    # 营救路径要求
    RESCUE_REQUIREMENTS = {
        'stealth': {
            'name': '潜行营救',
            'skills': {'radio_skill': 80, 'military_skill': 80},
            'extra': '需要顶级无线电与军事技能',
        },
        'negotiate': {
            'name': '谈判营救',
            'skills': {'speech_skill': 60, 'russian_skill': 60, 'politics_skill': 60},
            'extra': '造反派地盘必须≤40',
        },
        'soviet_assist': {
            'name': '苏军协助营救',
            'skills': {},  # 不靠技能，靠 KGB 关系
            'extra': 'KGB 关系≥70',
        },
        'assault': {
            'name': '强攻营救',
            'skills': {'military_skill': 50},
            'extra': 'PLA 战力≥40',
        },
    }

    @staticmethod
    def check_skills(player, requirements: dict) -> tuple:
        """通用技能检定。返回 (通过, 缺失列表)"""
        missing = []
        for skill, threshold in requirements.items():
            value = getattr(player, skill, 0)
            if value < threshold:
                missing.append(f"{skill}({value}/{threshold})")
        if missing:
            return False, missing
        return True, []

    @staticmethod
    def check_rescue(path: str, player, harbin_state) -> tuple:
        """检查某条营救路径是否可行。返回 (可行, 原因)"""
        req = SkillCheck.RESCUE_REQUIREMENTS.get(path)
        if not req:
            return False, f"未知营救路径: {path}"

        # 技能检定
        can, missing = SkillCheck.check_skills(player, req['skills'])
        if not can:
            return False, f"{req['name']}需要: " + "、".join(missing)

        # 额外条件
        if path == 'negotiate':
            if harbin_state.rebel_territory > 40:
                return False, f"造反派地盘 {harbin_state.rebel_territory:.0f} 过大（需≤40）"
        elif path == 'soviet_assist':
            kgb = harbin_state.agent_relations.get('soviet', 0)
            if kgb < 70:
                return False, f"KGB 关系 {kgb:.0f}（需≥70）"
        elif path == 'assault':
            if harbin_state.pla_strength < 40:
                return False, f"PLA 战力 {harbin_state.pla_strength:.0f}（需≥40）"

        return True, f"{req['name']}条件满足。"

    @staticmethod
    def list_rescue_options(player, harbin_state) -> list:
        """列出所有营救路径及其可行性"""
        options = []
        for path, req in SkillCheck.RESCUE_REQUIREMENTS.items():
            can, reason = SkillCheck.check_rescue(path, player, harbin_state)
            options.append({
                'path': path,
                'name': req['name'],
                'extra': req['extra'],
                'available': can,
                'reason': reason if not can else "条件满足",
            })
        return options

    @staticmethod
    def player_skills_line(player) -> str:
        """返回玩家技能状态行"""
        skills = ['radio_skill', 'military_skill', 'speech_skill',
                  'russian_skill', 'politics_skill']
        names = {
            'radio_skill': '无线电',
            'military_skill': '军事',
            'speech_skill': '口才',
            'russian_skill': '俄语',
            'politics_skill': '政治',
        }
        parts = []
        for sk in skills:
            v = getattr(player, sk, 0)
            parts.append(f"{names[sk]}:{v}")
        return " | ".join(parts)
