# -*- coding: utf-8 -*-
"""Radio - 无线电模块（占位）

玩家军校学无线电技术，能听短波、解摩尔斯码、干扰敌军通讯。
当前空壳，后续接事件系统：听美军残部信号/日本关东军残部/苏联红军内部广播等。
"""


class Radio:
    """无线电设备。当前是占位。"""

    def __init__(self, working: bool = True) -> None:
        self.working = working
        self.last_signal: str | None = None

    def scan(self, world) -> str:
        """扫描短波，返回听到的信号（占位）。"""
        if not self.working:
            return "……设备坏了。全是静电噪声。"
        # 占位：根据天气/时间给不同信号
        if world.weather == "辐射尘暴":
            self.last_signal = "短波被辐射尘盖住，全是杂音。"
        elif world.time_phase == "深夜":
            self.last_signal = "……收到一组断续的摩尔斯码，听不全。"
        else:
            self.last_signal = "短波里有人在说俄语，听不清在说什么。"
        return self.last_signal

    def status_line(self) -> str:
        state = "正常" if self.working else "故障"
        return f"无线电：{state}\n  上次信号：{self.last_signal or '（未扫描）'}"

    def __repr__(self) -> str:
        return f"<Radio working={self.working}>"
