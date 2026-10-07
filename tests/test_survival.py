# -*- coding: utf-8 -*-
"""生存系统测试：七维状态 + 体温核心 + 状态连锁 + 幻觉 + 永久死亡"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.player import Player
from src.lingmuxue import Lingmuxue


def test_player_seven_stats():
    """验证Player七维状态初始值合理。"""
    p = Player("测试玩家")
    assert 70 <= p.hp <= 85, f"HP初始值异常: {p.hp}"
    assert abs(p.temperature - 36.5) < 0.1, f"体温初始值异常: {p.temperature}"
    assert 20 <= p.hunger <= 40, f"饥饿初始值异常: {p.hunger}"
    assert 10 <= p.thirst <= 30, f"口渴初始值异常: {p.thirst}"
    assert 0 <= p.radiation <= 20, f"辐射初始值异常: {p.radiation}"
    assert 10 <= p.fatigue <= 40, f"疲劳初始值异常: {p.fatigue}"
    assert 40 <= p.morale <= 70, f"精神初始值异常: {p.morale}"
    print("[PASS] Player七维状态初始值合理")


def test_lingmuxue_seven_stats():
    """验证Lingmuxue七维状态初始值合理。"""
    l = Lingmuxue()
    assert 70 <= l.hp <= 90, f"HP初始值异常: {l.hp}"
    assert 35 <= l.temperature <= 37, f"体温初始值异常: {l.temperature}"
    assert 20 <= l.hunger <= 45, f"饥饿初始值异常: {l.hunger}"
    assert 15 <= l.thirst <= 35, f"口渴初始值异常: {l.thirst}"
    assert 0 <= l.radiation <= 20, f"辐射初始值异常: {l.radiation}"
    assert 20 <= l.fatigue <= 40, f"疲劳初始值异常: {l.fatigue}"
    assert 35 <= l.morale <= 60, f"精神初始值异常: {l.morale}"
    assert not l.left_silently, "初始不应已离开"
    assert l.alive, "初始应存活"
    print("[PASS] Lingmuxue七维状态初始值合理")


def test_temperature_state_machine():
    """验证温度状态机正确触发。"""
    p = Player("测试")

    # 舒适区间
    p.temperature = 36.5
    assert p.temperature_state == "舒适", f"36.5应为舒适: {p.temperature_state}"

    # 寒冷
    p.temperature = 35.5
    assert p.temperature_state == "寒冷", f"35.5应为寒冷: {p.temperature_state}"

    # 冰冻
    p.temperature = 33.0
    assert p.temperature_state == "冰冻", f"33.0应为冰冻: {p.temperature_state}"

    # 冻伤
    p.temperature = 30.0
    assert p.temperature_state == "冻伤", f"30.0应为冻伤: {p.temperature_state}"

    # 失温
    p.temperature = 26.0
    assert p.temperature_state == "失温", f"26.0应为失温: {p.temperature_state}"

    # 死亡
    p.temperature = 24.0
    assert p.temperature_state == "死亡", f"24.0应为死亡: {p.temperature_state}"
    assert not p.alive, "体温<25应死亡"

    print("[PASS] 温度状态机正确")


def test_radiation_hp_drain():
    """验证辐射>300触发HP下降。"""
    p = Player("测试")
    p.radiation = 350.0
    p.hp = 100.0

    events = p.tick_effects()
    radiation_events = [e for e in events if "辐射" in e]
    assert len(radiation_events) > 0, f"辐射>300应触发事件，实际: {events}"
    assert p.hp < 100.0, "辐射>300应导致HP下降"

    print(f"[PASS] 辐射>300触发HP下降: {radiation_events}")


def test_lingmuxue_leave_on_low_morale():
    """验证精神<10触发凌暮雪无声离开。"""
    l = Lingmuxue()
    l.morale = 5.0

    events = l.tick_effects()
    leave_events = [e for e in events if "离开" in e or "无声" in e]
    assert len(leave_events) > 0, f"精神<10应触发离开事件，实际: {events}"
    assert l.left_silently, "凌暮雪应已无声离开"
    assert not l.alive, "离开后alive应为False"

    print(f"[PASS] 精神<10触发凌暮雪离开: {leave_events}")


def test_tick_effects_returns_list():
    """验证tick_effects返回事件列表。"""
    p = Player("测试")
    events = p.tick_effects()
    assert isinstance(events, list), f"tick_effects应返回list，实际: {type(events)}"

    l = Lingmuxue()
    events_l = l.tick_effects()
    assert isinstance(events_l, list), f"Lingmuxue.tick_effects应返回list，实际: {type(events_l)}"

    print("[PASS] tick_effects返回事件列表")


def test_existing_interfaces_preserved():
    """验证原有接口仍工作。"""
    p = Player("测试")
    # alive / hp_ratio / take_damage / heal / status_line
    assert isinstance(p.alive, bool)
    assert isinstance(p.hp_ratio, float)
    p.take_damage(10.0)
    assert p.hp == 68.0
    healed = p.heal(5.0)
    assert healed == 5.0
    line = p.status_line()
    assert isinstance(line, str) and "你" in line

    l = Lingmuxue()
    assert isinstance(l.alive, bool)
    assert isinstance(l.hp_ratio, float)
    l.take_damage(10.0)
    assert l.hp == 72.0
    healed = l.heal(5.0)
    assert healed == 5.0
    line = l.status_line()
    assert isinstance(line, str) and "凌暮雪" in line

    # talk / road_chatter
    resp = l.talk("你好")
    assert isinstance(resp, str)
    # road_chatter需要mock world/vehicle/player
    class MockWorld:
        time_phase = "白天"
    class MockVehicle:
        fuel = 50.0
    resp2 = l.road_chatter(MockWorld(), MockVehicle(), p)
    assert isinstance(resp2, str)

    # trust / memory属性
    assert isinstance(l.trust, float)
    assert isinstance(l.memory, list)

    print("[PASS] 原有接口全部保留")


def test_consume_methods():
    """验证consume_food/water/fuel方法存在。"""
    p = Player("测试")
    p.consume_food(10.0)
    assert p.hunger == 20.0
    p.consume_water(5.0)
    assert p.thirst == 15.0
    p.consume_fuel_liters(10.0)  # 占位，不报错

    l = Lingmuxue()
    l.consume_food(10.0)
    assert l.hunger == 25.0
    l.consume_water(5.0)
    assert l.thirst == 20.0

    print("[PASS] consume方法正常工作")


def test_hallucination_system():
    """验证幻觉系统。"""
    p = Player("测试")
    assert not p.is_hallucinating(), "初始不应幻觉"

    # 强制进入幻觉
    p._hallucination_active = True
    assert p.is_hallucinating(), "应检测到幻觉"

    # tick后计时器递减
    events = p.tick_effects()
    # 如果timer设得够短，应该会消退
    print("[PASS] 幻觉系统基本功能正常")


if __name__ == "__main__":
    test_player_seven_stats()
    test_lingmuxue_seven_stats()
    test_temperature_state_machine()
    test_radiation_hp_drain()
    test_lingmuxue_leave_on_low_morale()
    test_tick_effects_returns_list()
    test_existing_interfaces_preserved()
    test_consume_methods()
    test_hallucination_system()

    print("\n=== 所有生存系统测试通过 ===")
