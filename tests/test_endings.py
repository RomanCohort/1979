# -*- coding: utf-8 -*-
"""测试结局系统。"""

import sys
sys.path.insert(0, 'src')

from endings import EndingGenerator


def test_father_fate_alive():
    """测试父亲存活基础描述。"""
    gen = EndingGenerator()
    gen.set_state(father_fate='alive')
    ending = gen.generate_normal_ending()
    assert "他还活着，在劳改营劈柴" in ending
    print("PASS: test_father_fate_alive")


def test_father_fate_dead():
    """测试父亲死亡基础描述。"""
    gen = EndingGenerator()
    gen.set_state(father_fate='dead')
    ending = gen.generate_normal_ending()
    assert "核爆中死了" in ending
    print("PASS: test_father_fate_dead")


def test_father_fate_unknown():
    """测试父亲未知基础描述。"""
    gen = EndingGenerator()
    gen.set_state(father_fate='unknown')
    ending = gen.generate_normal_ending()
    assert "没有找到凌学文的下落" in ending
    print("PASS: test_father_fate_unknown")


def test_player_fate_alive():
    """测试玩家存活基础描述。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='alive')
    ending = gen.generate_normal_ending()
    assert "你活下来了" in ending
    print("PASS: test_player_fate_alive")


def test_player_fate_dead():
    """测试玩家死亡基础描述。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='dead')
    ending = gen.generate_normal_ending()
    assert "副驾驶空了" in ending
    print("PASS: test_player_fate_dead")


def test_player_fate_sacrifice():
    """测试玩家牺牲基础描述。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='sacrifice')
    ending = gen.generate_normal_ending()
    assert "挡在她前面中弹" in ending
    print("PASS: test_player_fate_sacrifice")


def test_lingmuxue_fate_with_you():
    """测试凌暮雪跟你走基础描述。"""
    gen = EndingGenerator()
    gen.set_state(lingmuxue_fate='with_you')
    ending = gen.generate_normal_ending()
    assert "坐在副驾驶" in ending
    print("PASS: test_lingmuxue_fate_with_you")


def test_lingmuxue_fate_left():
    """测试凌暮雪离开基础描述（无 left_day）。"""
    gen = EndingGenerator()
    gen.set_state(lingmuxue_fate='left')
    ending = gen.generate_normal_ending()
    assert "无声离开了" in ending
    assert "第X天" not in ending  # 没有 left_day 时不应出现占位符
    print("PASS: test_lingmuxue_fate_left")


def test_lingmuxue_fate_left_with_day():
    """测试凌暮雪离开基础描述（有 left_day 替换）。"""
    gen = EndingGenerator()
    gen.set_state(lingmuxue_fate='left', left_day=12)
    ending = gen.generate_normal_ending()
    assert "第12天深夜" in ending
    print("PASS: test_lingmuxue_fate_left_with_day")


def test_lingmuxue_fate_dead():
    """测试凌暮雪死亡基础描述。"""
    gen = EndingGenerator()
    gen.set_state(lingmuxue_fate='dead')
    ending = gen.generate_normal_ending()
    assert "死在你前面" in ending
    print("PASS: test_lingmuxue_fate_dead")


def test_lingmuxue_fate_alone():
    """测试凌暮雪独自抵达基础描述。"""
    gen = EndingGenerator()
    gen.set_state(lingmuxue_fate='alone')
    ending = gen.generate_normal_ending()
    assert "再也没有唱过歌" in ending
    print("PASS: test_lingmuxue_fate_alone")


def test_destination_pyongyang():
    """测试目的地平壤。"""
    gen = EndingGenerator()
    gen.set_state(destination='pyongyang')
    ending = gen.generate_normal_ending()
    assert "抵达平壤" in ending
    print("PASS: test_destination_pyongyang")


def test_destination_vladivostok():
    """测试目的地海参崴。"""
    gen = EndingGenerator()
    gen.set_state(destination='vladivostok')
    ending = gen.generate_normal_ending()
    assert "抵达海参崴" in ending
    print("PASS: test_destination_vladivostok")


def test_destination_harbin():
    """测试目的地哈尔滨。"""
    gen = EndingGenerator()
    gen.set_state(destination='harbin')
    ending = gen.generate_normal_ending()
    assert "留在哈尔滨" in ending
    print("PASS: test_destination_harbin")


def test_destination_sakhalin():
    """测试目的地图页岛。"""
    gen = EndingGenerator()
    gen.set_state(destination='sakhalin')
    ending = gen.generate_normal_ending()
    assert "抵达库页" in ending
    print("PASS: test_destination_sakhalin")


def test_destination_beijing():
    """测试目的地北京。"""
    gen = EndingGenerator()
    gen.set_state(destination='beijing')
    ending = gen.generate_normal_ending()
    assert "抵达北京" in ending
    print("PASS: test_destination_beijing")


def test_enhancement_father_alive_sacrifice():
    """测试增强：父亲存活 + 玩家牺牲。"""
    gen = EndingGenerator()
    gen.set_state(father_fate='alive', player_fate='sacrifice')
    ending = gen.generate_normal_ending()
    assert "凌学文站在白桦林里" in ending
    print("PASS: test_enhancement_father_alive_sacrifice")


def test_enhancement_sacrifice_high_affection():
    """测试增强：牺牲 + 高好感度。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='sacrifice', affection=120)
    ending = gen.generate_normal_ending()
    assert "她的眼泪落在你的脸上" in ending
    print("PASS: test_enhancement_sacrifice_high_affection")


def test_enhancement_father_dead_alive_with_you():
    """测试增强：父亲死亡 + 玩家存活 + 凌暮雪跟你走。"""
    gen = EndingGenerator()
    gen.set_state(
        father_fate='dead',
        player_fate='alive',
        lingmuxue_fate='with_you'
    )
    ending = gen.generate_normal_ending()
    assert "他不在了。但你还在" in ending
    print("PASS: test_enhancement_father_dead_alive_with_you")


def test_enhancement_father_dead_sacrifice_alone():
    """测试增强：父亲死亡 + 玩家牺牲 + 凌暮雪独自。"""
    gen = EndingGenerator()
    gen.set_state(
        father_fate='dead',
        player_fate='sacrifice',
        lingmuxue_fate='alone'
    )
    ending = gen.generate_normal_ending()
    assert "把你的军官证插在坟前" in ending
    print("PASS: test_enhancement_father_dead_sacrifice_alone")


def test_enhancement_alive_left():
    """测试增强：玩家存活 + 凌暮雪离开。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='alive', lingmuxue_fate='left')
    ending = gen.generate_normal_ending()
    assert "我们回不去了" in ending
    print("PASS: test_enhancement_alive_left")


def test_enhancement_high_affection_with_you():
    """测试增强：高好感度 + 存活 + 跟你走。"""
    gen = EndingGenerator()
    gen.set_state(affection=150, player_fate='alive', lingmuxue_fate='with_you')
    ending = gen.generate_normal_ending()
    assert "我把我这辈子最骄傲的东西，交给你了" in ending
    print("PASS: test_enhancement_high_affection_with_you")


def test_enhancement_high_affection_left():
    """测试增强：高好感度 + 存活 + 凌暮雪离开。"""
    gen = EndingGenerator()
    gen.set_state(affection=200, player_fate='alive', lingmuxue_fate='left')
    ending = gen.generate_normal_ending()
    assert "活着比死更疼" in ending
    print("PASS: test_enhancement_high_affection_left")


def test_enhancement_unknown_alive_vladivostok():
    """测试增强：父亲未知 + 存活 + 跟你走 + 海参崴。"""
    gen = EndingGenerator()
    gen.set_state(
        father_fate='unknown',
        player_fate='alive',
        lingmuxue_fate='with_you',
        destination='vladivostok'
    )
    ending = gen.generate_normal_ending()
    assert "那是给父亲听的" in ending
    print("PASS: test_enhancement_unknown_alive_vladivostok")


def test_enhancement_cruelty():
    """测试增强：残忍度高。"""
    gen = EndingGenerator()
    gen.set_state(cruelty_score=5)
    ending = gen.generate_normal_ending()
    assert "杀俘虏的人" in ending
    print("PASS: test_enhancement_cruelty")


def test_enhancement_trust_russian():
    """测试增强：高信任度 + 说过俄语。"""
    gen = EndingGenerator()
    gen.set_state(trust=90, spoke_russian=True)
    ending = gen.generate_normal_ending()
    assert "我曾经爱过你" in ending
    print("PASS: test_enhancement_trust_russian")


def test_enhancement_max_three():
    """测试增强最多叠加3段。"""
    gen = EndingGenerator()
    gen.set_state(
        father_fate='dead',
        player_fate='alive',
        lingmuxue_fate='with_you',
        affection=150,
        cruelty_score=5,
        trust=90,
        spoke_russian=True,
    )
    ending = gen.generate_normal_ending()
    # 数一下增强段数（每个增强段都有独特关键词）
    enhancement_markers = [
        "他不在了。但你还在",
        "我把我这辈子最骄傲的东西",
        "杀俘虏的人",
        "我曾经爱过你",
    ]
    count = sum(1 for m in enhancement_markers if m in ending)
    assert count <= 3
    print("PASS: test_enhancement_max_three")


def test_defeat_ending_refugee():
    """测试被击败结局：饥民。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('refugee')
    assert "【饥民的盛宴】" in ending
    assert "罐头被翻出来" in ending
    print("PASS: test_defeat_ending_refugee")


def test_defeat_ending_bandit():
    """测试被击败结局：土匪。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('bandit')
    assert "【红袖章的审判】" in ending
    assert "打倒反动学术权威" in ending
    print("PASS: test_defeat_ending_bandit")


def test_defeat_ending_soviet():
    """测试被击败结局：苏军。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('soviet')
    assert "【冰原上的俄语】" in ending
    assert "解脱" in ending
    print("PASS: test_defeat_ending_soviet")


def test_defeat_ending_pla():
    """测试被击败结局：解放军。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('pla')
    assert "【同志的枪决】" in ending
    assert "叛党" in ending
    print("PASS: test_defeat_ending_pla")


def test_defeat_ending_spy():
    """测试被击败结局：特务。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('spy')
    assert "【档案的最后一页】" in ending
    assert "蓝色鸢尾" in ending
    print("PASS: test_defeat_ending_spy")


def test_defeat_ending_bear():
    """测试被击败结局：熊。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('bear')
    assert "【冬眠】" in ending
    assert "再也没有唱过《山楂树》" in ending
    print("PASS: test_defeat_ending_bear")


def test_defeat_ending_wolf():
    """测试被击败结局：狼。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('wolf')
    assert "【冬夜的歌】" in ending
    assert "山楂树" in ending
    print("PASS: test_defeat_ending_wolf")


def test_defeat_ending_cold():
    """测试被击败结局：寒冷。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('cold')
    assert "【最后的暖】" in ending
    assert "莫斯科郊外的晚上" in ending
    print("PASS: test_defeat_ending_cold")


def test_defeat_ending_unknown():
    """测试被击败结局：未知敌人类型，fallback 到 refugee。"""
    gen = EndingGenerator()
    ending = gen.generate_defeat_ending('unknown_enemy')
    assert "【饥民的盛宴】" in ending
    print("PASS: test_defeat_ending_unknown")


def test_ending_title_blue_iris():
    """测试结局标题：蓝色鸢尾。"""
    gen = EndingGenerator()
    gen.set_state(
        player_fate='alive',
        lingmuxue_fate='with_you',
        father_fate='alive'
    )
    title = gen.get_ending_title()
    assert title == '蓝色鸢尾'
    print("PASS: test_ending_title_blue_iris")


def test_ending_title_silent_farewell():
    """测试结局标题：无声的告别。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='alive', lingmuxue_fate='left')
    title = gen.get_ending_title()
    assert title == '无声的告别'
    print("PASS: test_ending_title_silent_farewell")


def test_ending_title_birch_forest():
    """测试结局标题：白桦林。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='sacrifice', lingmuxue_fate='alone')
    title = gen.get_ending_title()
    assert title == '白桦林'
    print("PASS: test_ending_title_birch_forest")


def test_ending_title_solo_journey():
    """测试结局标题：独自的旅程。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='dead', lingmuxue_fate='alone')
    title = gen.get_ending_title()
    assert title == '独自的旅程'
    print("PASS: test_ending_title_solo_journey")


def test_ending_title_fathers_letter_variant1():
    """测试结局标题：她父亲的信（父亲死亡 + 跟你走）。"""
    gen = EndingGenerator()
    gen.set_state(father_fate='dead', lingmuxue_fate='with_you')
    title = gen.get_ending_title()
    assert title == '她父亲的信'
    print("PASS: test_ending_title_fathers_letter_variant1")


def test_ending_title_fathers_letter_variant2():
    """测试结局标题：她父亲的信（父亲死亡 + 存活 + 跟你走）。"""
    gen = EndingGenerator()
    gen.set_state(
        father_fate='dead',
        player_fate='alive',
        lingmuxue_fate='with_you'
    )
    title = gen.get_ending_title()
    assert title == '她父亲的信'
    print("PASS: test_ending_title_fathers_letter_variant2")


def test_ending_title_default():
    """测试结局标题：默认 fallback。"""
    gen = EndingGenerator()
    gen.set_state(player_fate='dead', lingmuxue_fate='with_you', father_fate='unknown')
    title = gen.get_ending_title()
    assert title == '1979的冬天'
    print("PASS: test_ending_title_default")


def test_four_dimensions_combined():
    """测试四维基础拼接完整性。"""
    gen = EndingGenerator()
    gen.set_state(
        father_fate='alive',
        player_fate='alive',
        lingmuxue_fate='with_you',
        destination='beijing'
    )
    ending = gen.generate_normal_ending()
    assert "他还活着" in ending
    assert "你活下来了" in ending
    assert "坐在副驾驶" in ending
    assert "抵达北京" in ending
    print("PASS: test_four_dimensions_combined")


if __name__ == '__main__':
    tests = [
        test_father_fate_alive,
        test_father_fate_dead,
        test_father_fate_unknown,
        test_player_fate_alive,
        test_player_fate_dead,
        test_player_fate_sacrifice,
        test_lingmuxue_fate_with_you,
        test_lingmuxue_fate_left,
        test_lingmuxue_fate_left_with_day,
        test_lingmuxue_fate_dead,
        test_lingmuxue_fate_alone,
        test_destination_pyongyang,
        test_destination_vladivostok,
        test_destination_harbin,
        test_destination_sakhalin,
        test_destination_beijing,
        test_enhancement_father_alive_sacrifice,
        test_enhancement_sacrifice_high_affection,
        test_enhancement_father_dead_alive_with_you,
        test_enhancement_father_dead_sacrifice_alone,
        test_enhancement_alive_left,
        test_enhancement_high_affection_with_you,
        test_enhancement_high_affection_left,
        test_enhancement_unknown_alive_vladivostok,
        test_enhancement_cruelty,
        test_enhancement_trust_russian,
        test_enhancement_max_three,
        test_defeat_ending_refugee,
        test_defeat_ending_bandit,
        test_defeat_ending_soviet,
        test_defeat_ending_pla,
        test_defeat_ending_spy,
        test_defeat_ending_bear,
        test_defeat_ending_wolf,
        test_defeat_ending_cold,
        test_defeat_ending_unknown,
        test_ending_title_blue_iris,
        test_ending_title_silent_farewell,
        test_ending_title_birch_forest,
        test_ending_title_solo_journey,
        test_ending_title_fathers_letter_variant1,
        test_ending_title_fathers_letter_variant2,
        test_ending_title_default,
        test_four_dimensions_combined,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"FAIL: {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"ERROR: {test.__name__}: {e}")
            failed += 1

    print(f"\n{'='*40}")
    print(f"结果: {passed} 通过, {failed} 失败, 共 {len(tests)} 个测试")
    if failed > 0:
        sys.exit(1)
