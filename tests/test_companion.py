# -*- coding: utf-8 -*-
"""Tests for Companion system - 队友系统测试

测试Companion类、CompanionManager、招募/解散、AI战斗决策、浪漫值系统、凌暮雪情绪状态。
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")

import pytest
from src.companion import Companion, CompanionManager, LINGMUXUE_MOODS


class TestCompanionInit:
    """测试Companion类初始化"""

    def test_companion_basic_init(self):
        """测试基本初始化"""
        c = Companion('老周', 'male', {'military': 3}, 'cautious', '56冲')
        assert c.name == '老周'
        assert c.gender == 'male'
        assert c.skills == {'military': 3}
        assert c.personality == 'cautious'
        assert c.weapon == '56冲'
        assert c.hp == 100
        assert c.max_hp == 100
        assert c.loyalty == 50
        assert c.morale == 50
        assert c.ap == 3
        assert c.alive is True
        assert c.in_party is False
        assert c.romance_level == 0

    def test_companion_no_weapon(self):
        """测试无武器的队友"""
        c = Companion('张小雨', 'female', {'radio': 1}, 'dependent')
        assert c.weapon is None
        assert c.ammo == 0

    def test_companion_skills(self):
        """测试技能字典"""
        c = Companion('塔季扬娜', 'female',
                      {'medical': 3, 'russian': 3, 'military': 1}, 'calm')
        assert c.get_skill_level('medical') == 3
        assert c.get_skill_level('russian') == 3
        assert c.get_skill_level('nonexistent') == 0


class TestCompanionCombat:
    """测试战斗相关功能"""

    def test_take_damage(self):
        """测试受到伤害"""
        c = Companion('老周', 'male', {}, 'cautious')
        died = c.take_damage(50)
        assert c.hp == 50
        assert died is False
        assert c.alive is True

    def test_take_damage_death(self):
        """测试死亡"""
        c = Companion('老周', 'male', {}, 'cautious')
        died = c.take_damage(100)
        assert c.hp == 0
        assert died is True
        assert c.alive is False

    def test_heal(self):
        """测试治疗"""
        c = Companion('老周', 'male', {}, 'cautious')
        c.take_damage(50)
        c.heal(30)
        assert c.hp == 80

    def test_heal_max_cap(self):
        """测试治疗不超过最大值"""
        c = Companion('老周', 'male', {}, 'cautious')
        c.heal(50)  # 已经满血
        assert c.hp == 100

    def test_use_ap(self):
        """测试消耗AP"""
        c = Companion('老周', 'male', {}, 'cautious')
        assert c.ap == 3
        result = c.use_ap(1)
        assert result is True
        assert c.ap == 2

    def test_use_ap_insufficient(self):
        """测试AP不足"""
        c = Companion('老周', 'male', {}, 'cautious')
        c.ap = 0
        result = c.use_ap(1)
        assert result is False

    def test_reset_ap(self):
        """测试重置AP"""
        c = Companion('老周', 'male', {}, 'cautious')
        c.ap = 1
        c.reset_ap()
        assert c.ap == 3

    def test_shoot_success(self):
        """测试射击成功"""
        c = Companion('老周', 'male', {}, 'cautious', '56冲')
        c.ammo = 10
        result = c.shoot()
        assert result is True
        assert c.ammo == 9

    def test_shoot_no_ammo(self):
        """测试无弹药无法射击"""
        c = Companion('老周', 'male', {}, 'cautious', '56冲')
        c.ammo = 0
        result = c.shoot()
        assert result is False

    def test_shoot_no_weapon(self):
        """测试无武器无法射击"""
        c = Companion('张小雨', 'female', {}, 'dependent')
        result = c.shoot()
        assert result is False


class TestCompanionRomance:
    """测试浪漫值系统"""

    def test_romance_level_increases(self):
        """测试浪漫值自然增长"""
        manager = CompanionManager()
        manager.init_companions()
        tatyana = manager.companions['塔季扬娜']
        manager.recruit('塔季扬娜')

        reaction = manager.romance_interaction("我喜欢你", tatyana)
        assert tatyana.romance_level == 10

        reaction = manager.romance_interaction("真的喜欢你", tatyana)
        assert tatyana.romance_level == 20

    def test_romance_triggers_lingmuxue_mood_change(self):
        """测试与女性队友浪漫互动会触发凌暮雪情绪变化"""
        manager = CompanionManager()
        manager.init_companions()
        tatyana = manager.companions['塔季扬娜']
        manager.recruit('塔季扬娜')

        assert manager.lingmuxue_mood == 'secure'

        # 第一次浪漫互动
        manager.romance_interaction("我喜欢你", tatyana)
        assert manager.lingmuxue_mood == 'aware'

        # 第二次
        manager.romance_interaction("再来一次", tatyana)
        assert manager.lingmuxue_mood == 'unsettled'

    def test_romance_different_reactions(self):
        """测试不同女性有不同反应"""
        manager = CompanionManager()
        manager.init_companions()

        tatyana = manager.companions['塔季扬娜']
        manager.recruit('塔季扬娜')
        reaction_tatyana = manager.romance_interaction("我喜欢你", tatyana)
        assert '冷静' in reaction_tatyana or '心动' in reaction_tatyana

        lixuemei = manager.companions['李雪梅']
        manager.recruit('李雪梅')
        reaction_li = manager.romance_interaction("我喜欢你", lixuemei)
        assert '拒绝' in reaction_li or '难过' in reaction_li


class TestCompanionManagerRecruit:
    """测试招募/解散队友"""

    def setup_method(self):
        """每个测试前的设置"""
        self.manager = CompanionManager()
        self.manager.init_companions()

    def test_recruit_success(self):
        """测试招募成功"""
        result = self.manager.recruit('老周')
        assert result is True
        assert self.manager.companions['老周'].in_party is True
        assert len(self.manager.party) == 1

    def test_recruit_nonexistent(self):
        """测试招募不存在的队友"""
        result = self.manager.recruit('不存在的人')
        assert result is False

    def test_recruit_full_party(self):
        """测试队伍满员"""
        self.manager.recruit('老周')
        self.manager.recruit('塔季扬娜')
        self.manager.recruit('李雪梅')
        self.manager.recruit('张小雨')
        # 第5人应该失败
        result = self.manager.recruit('阿依努尔')
        assert result is False

    def test_recruit_duplicate(self):
        """测试重复招募同一人"""
        self.manager.recruit('老周')
        result = self.manager.recruit('老周')
        assert result is False

    def test_dismiss_success(self):
        """测试解散成功"""
        self.manager.recruit('老周')
        result = self.manager.dismiss('老周')
        assert result is True
        assert self.manager.companions['老周'].in_party is False
        assert len(self.manager.party) == 0

    def test_dismiss_not_in_party(self):
        """测试解散不在队伍中的人"""
        result = self.manager.dismiss('老周')
        assert result is False

    def test_get_party_members(self):
        """测试获取队伍成员"""
        self.manager.recruit('老周')
        self.manager.recruit('塔季扬娜')
        party = self.manager.get_party_members()
        assert len(party) == 2
        names = [c.name for c in party]
        assert '老周' in names
        assert '塔季扬娜' in names


class TestCompanionAI:
    """测试队友AI战斗决策"""

    def setup_method(self):
        self.manager = CompanionManager()
        self.manager.init_companions()

    def test_ai_heal_player(self):
        """测试AI优先治疗受伤玩家"""
        tatyana = self.manager.companions['塔季扬娜']
        tatyana.in_party = True
        combat_state = {
            'player_hp': 30,
            'nearest_enemy': '土匪',
            'allies': [],
        }
        action, target = self.manager.companion_combat_action(tatyana, combat_state)
        assert action == 'heal'
        assert target == 'player'

    def test_ai_heal_ally(self):
        """测试AI治疗受伤队友"""
        tatyana = self.manager.companions['塔季扬娜']
        zhang = self.manager.companions['张小雨']
        tatyana.in_party = True
        zhang.in_party = True
        zhang.hp = 30  # 张小雨受伤

        combat_state = {
            'player_hp': 80,
            'nearest_enemy': '土匪',
            'allies': [zhang],
        }
        action, target = self.manager.companion_combat_action(tatyana, combat_state)
        assert action == 'heal'
        assert target == '张小雨'

    def test_ai_shoot_enemy(self):
        """测试AI射击敌人"""
        laozhou = self.manager.companions['老周']
        laozhou.in_party = True
        laozhou.weapon = '56冲'
        laozhou.ammo = 10

        combat_state = {
            'player_hp': 80,
            'nearest_enemy': '土匪',
            'allies': [],
        }
        action, target = self.manager.companion_combat_action(laozhou, combat_state)
        assert action == 'shoot'
        assert target == '土匪'

    def test_ai_cover_player(self):
        """测试AI掩护玩家"""
        laozhou = self.manager.companions['老周']
        laozhou.in_party = True
        laozhou.weapon = None  # 无武器，不能射击
        laozhou.ammo = 0

        combat_state = {
            'player_hp': 80,
            'nearest_enemy': '土匪',
            'allies': [],
        }
        action, target = self.manager.companion_combat_action(laozhou, combat_state)
        assert action == 'cover'
        assert target == 'player'


class TestLingmuxueMood:
    """测试凌暮雪情绪状态"""

    def test_initial_mood(self):
        """测试初始情绪为安心"""
        manager = CompanionManager()
        assert manager.lingmuxue_mood == 'secure'

    def test_mood_progression(self):
        """测试情绪随浪漫互动次数变化"""
        manager = CompanionManager()
        manager.init_companions()
        tatyana = manager.companions['塔季扬娜']
        manager.recruit('塔季扬娜')

        # 0次 -> secure
        assert manager.lingmuxue_mood == 'secure'

        # 1次 -> aware
        manager.update_lingmuxue_mood([('romance', '塔季扬娜')])
        assert manager.lingmuxue_mood == 'aware'

        # 2次 -> unsettled
        manager.update_lingmuxue_mood([('romance', '塔季扬娜')])
        assert manager.lingmuxue_mood == 'unsettled'

        # 3次 -> withdrawn
        manager.update_lingmuxue_mood([('romance', '塔季扬娜')])
        assert manager.lingmuxue_mood == 'withdrawn'

    def test_lingmuxue_dialogue_by_mood(self):
        """测试不同情绪下的台词"""
        manager = CompanionManager()

        manager.lingmuxue_mood = 'secure'
        dialogue = manager.get_lingmuxue_dialogue()
        assert '累' in dialogue or '说话' in dialogue

        manager.lingmuxue_mood = 'hurt'
        dialogue = manager.get_lingmuxue_dialogue()
        assert '比我好' in dialogue or '不好' in dialogue

        manager.lingmuxue_mood = 'leaving'
        dialogue = manager.get_lingmuxue_dialogue()
        assert '走' in dialogue or '身旁' in dialogue

    def test_all_moods_defined(self):
        """测试所有情绪状态都有定义"""
        expected_moods = ['secure', 'aware', 'unsettled', 'withdrawn', 'hurt', 'distant', 'leaving']
        for mood in expected_moods:
            assert mood in LINGMUXUE_MOODS

    def test_male_romance_does_not_trigger_mood(self):
        """测试与男性队友浪漫互动不会触发凌暮雪情绪变化"""
        manager = CompanionManager()
        manager.init_companions()
        laozhou = manager.companions['老周']
        manager.recruit('老周')

        manager.update_lingmuxue_mood([('romance', '老周')])
        assert manager.lingmuxue_mood == 'secure'


class TestExplorationImprovements:
    """测试探索系统改进"""

    def test_explore_areas_defined(self):
        """测试探索区域定义存在"""
        from src.game import EXPLORE_AREAS
        assert '瓦房店工厂' in EXPLORE_AREAS
        assert '庄河加油站' in EXPLORE_AREAS
        assert '东港港口' in EXPLORE_AREAS
        assert '金州居民区' in EXPLORE_AREAS
        assert '大连理工大学' in EXPLORE_AREAS
        assert '大连市区' in EXPLORE_AREAS

    def test_explore_areas_have_subareas(self):
        """测试每个地点有3-5个子区域"""
        from src.game import EXPLORE_AREAS
        for location, areas in EXPLORE_AREAS.items():
            assert 3 <= len(areas) <= 5, f"{location} 应该有3-5个子区域"

    def test_explore_area_structure(self):
        """测试探索区域结构"""
        from src.game import EXPLORE_AREAS
        area = EXPLORE_AREAS['瓦房店工厂'][0]
        assert 'name' in area
        assert 'danger' in area
        assert 'items_weight' in area

    def test_improved_exploration_class_exists(self):
        """测试ImprovedExploration类存在"""
        from src.game import ImprovedExploration
        assert ImprovedExploration is not None

    def test_fallback_scene(self):
        """测试降级场景描述"""
        from src.game import Game, ImprovedExploration
        game = Game()
        improved = ImprovedExploration(game)
        scene = improved._fallback_scene('瓦房店工厂', '晴朗', '白天')
        assert '瓦房店工厂' in scene or '废弃' in scene

    def test_fallback_encounter(self):
        """测试降级遭遇事件描述"""
        from src.game import Game, ImprovedExploration
        game = Game()
        improved = ImprovedExploration(game)
        encounter = improved._fallback_encounter('流民')
        assert '流民' in encounter


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
