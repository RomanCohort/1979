# -*- coding: utf-8 -*-
"""烟雾测试：验证核心类能正常 import 和行为正确。
不依赖 input()，纯逻辑验证。
"""

import sys
import os

# 强制 stdout 用 UTF-8，避免 GBK 控制台崩在 emoji/特殊符号
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")

from src.vehicle import Vehicle
from src.player import Player
from src.lingmuxue import Lingmuxue
from src.world import World
from src.radio import Radio


def test_vehicle():
    v = Vehicle()
    assert v.alive
    assert v.fuel == 200.0
    assert v.hull == 0.92
    r = v.advance(35.0)
    assert r["fuel_used"] > 0
    assert r["hull_lost"] >= 0
    assert v.fuel < 200.0
    print("[OK] Vehicle advance")


def test_player():
    p = Player()
    assert p.alive
    assert p.hp == 78.0
    p.take_damage(10)
    assert p.hp == 68.0
    p.heal(5)
    assert p.hp == 73.0
    print("[OK] Player damage/heal")


def test_lingmuxue_talk():
    l = Lingmuxue()
    # 关键词占位
    assert "发动机" in l.talk("车怎么了") or "敲" in l.talk("车怎么了") or "冻" in l.talk("车怎么了") or "活塞" in l.talk("车怎么了") or "曲轴" in l.talk("车怎么了")
    # 直球（占位，不正式上线）
    r = l.talk("想你了")
    assert isinstance(r, str) and len(r) > 0
    print("[OK] Lingmuxue talk")
    # 无声离开
    l.leave_silently()
    assert "空" in l.talk("hi") or "半瓶水" in l.talk("hi")
    print("[OK] Lingmuxue leave_silently")


def test_world_advance():
    w = World()
    assert w.distance_to_harbin == 1000.0
    assert w.time_phase == "晨"
    w.advance_km(35)
    assert w.distance_to_harbin == 965.0
    w.advance_time(1)
    assert w.time_phase == "午"
    w.advance_time(4)  # 黄昏 夜 深夜 晨(第二天)
    assert w.day == 2
    print("[OK] World advance")


def test_radio():
    r = Radio()
    w = World()
    s = r.scan(w)
    assert isinstance(s, str) and len(s) > 0
    print("[OK] Radio scan")


def test_hud_render():
    # 综合渲染：所有 status_line 不抛异常
    v = Vehicle()
    p = Player("测试员")
    l = Lingmuxue()
    w = World()
    r = Radio()
    for obj in (v, p, l, w, r):
        s = obj.status_line()
        assert isinstance(s, str) and len(s) > 0
    print("[OK] All status_line render")


if __name__ == "__main__":
    test_vehicle()
    test_player()
    test_lingmuxue_talk()
    test_world_advance()
    test_radio()
    test_hud_render()
    print("\n全部通过 ✓")
