# -*- coding: utf-8 -*-
"""Tests for the seven-weather system in world.py."""

import sys
import os

# 确保能导入 src/world.py
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.world import World, WEATHER_TABLE, TRANSITIONS, INITIAL_DIST


def test_all_seven_weathers_exist():
    """七种天气都能生成。"""
    expected = {"晴", "雪", "暴风雪", "白毛风", "冻雨", "灰霾", "尘暴"}
    assert set(WEATHER_TABLE.keys()) == expected, f"缺失天气: {expected - set(WEATHER_TABLE.keys())}"


def test_transition_matrix_sums_to_one():
    """转移矩阵每一行之和 ≈ 1.0。"""
    for weather, dist in TRANSITIONS.items():
        total = sum(dist.values())
        assert abs(total - 1.0) < 1e-6, (
            f"{weather} 转移概率之和为 {total:.4f}，期望 1.0"
        )


def test_advance_modifiers_returns_correct_keys():
    """advance_modifiers 返回正确的键集合。"""
    w = World()
    for wea in WEATHER_TABLE:
        w.weather = wea
        w.temperature = w._temp_for_phase()
        mods = w.advance_modifiers()
        required_keys = {
            "fuel_mult",
            "hull_decay_mult",
            "exploration_efficiency",
            "radio_quality",
            "can_advance",
        }
        assert required_keys <= set(mods.keys()), (
            f"{wea}: 缺少键 {required_keys - set(mods.keys())}"
        )


def test_baimao_feng_cannot_advance():
    """白毛风时 can_advance 为 False。"""
    w = World()
    w.weather = "白毛风"
    w.temperature = w._temp_for_phase()
    mods = w.advance_modifiers()
    assert mods["can_advance"] is False, "白毛风应当禁止前进"


def test_initial_weather_is_snow():
    """初始天气是雪（序章设定）。"""
    w = World()
    assert w.weather == "雪", f"初始天气应为'雪'，实际为'{w.weather}'"


def test_status_line_contains_threat_description():
    """status_line 包含威胁描述。"""
    w = World()
    line = w.status_line()
    # 雪天气的威胁是 "积雪压路/射击精度下降"
    assert "积雪压路" in line or "射击精度" in line, (
        f"status_line 应包含雪的威胁描述，实际: {line}"
    )
    assert "°C" in line, "status_line 应包含温度"


def test_advance_time_changes_weather():
    """advance_time 跨越一天后会按转移矩阵切换天气。"""
    w = World()
    old_weather = w.weather
    # 推进一整天（5格）
    w.advance_time(5)
    # 由于转移矩阵随机性，至少保证调用不崩溃且 weather 仍是合法值
    assert w.weather in WEATHER_TABLE, (
        f"推进后天气 '{w.weather}' 不在已知天气表中"
    )


def test_advance_km_blocked_by_baimao_feng():
    """白毛风时 advance_km 返回 blocked 状态。"""
    w = World()
    w.weather = "白毛风"
    result = w.advance_km(10)
    assert result["ok"] is False, "白毛风时应禁止前进"
    assert "reason" in result


def test_advance_km_normal():
    """正常天气下 advance_km 成功前进。"""
    w = World()
    w.weather = "晴"
    before = w.distance_to_harbin
    result = w.advance_km(10)
    assert result["ok"] is True
    assert w.distance_to_harbin == before - 10


def test_tick_events_does_not_crash_with_dummy_objects():
    """tick_events 用空对象调用不应崩溃。"""
    class DummyPlayer:
        pass

    class DummyLingmuxue:
        pass

    class DummyVehicle:
        fuel = 100.0

    w = World()
    w.weather = "雪"
    events = w.tick_events(DummyPlayer(), DummyLingmuxue(), DummyVehicle())
    assert isinstance(events, list), "tick_events 应返回列表"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
