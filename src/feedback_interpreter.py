#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反馈解释器：把数值变化转成叙事描述，减少游戏的机械感。

使用方式：
    from src.feedback_interpreter import FeedbackInterpreter

    # 信任度变化
    feedback = FeedbackInterpreter.interpret_trust_change(delta, current_trust)
    if feedback:
        print(f"  {feedback}")

    # 调试模式：设置环境变量 GAME_DEBUG=true 可显示原始数值
"""

import os


class FeedbackInterpreter:
    """把数值变化转成叙事描述"""

    # 调试模式开关
    DEBUG_MODE = os.getenv('GAME_DEBUG', 'false').lower() == 'true'

    @staticmethod
    def interpret_trust_change(delta: float, current_trust: float) -> str:
        """解释信任度变化"""
        base_feedback = ""

        if delta > 0:
            if delta >= 15:
                base_feedback = "她看着你的眼神里有了一些不一样的东西"
            elif delta >= 8:
                base_feedback = "她轻轻点头，似乎更信任你了"
            else:
                base_feedback = "她微微放松了一些"
        elif delta < 0:
            if delta <= -15:
                base_feedback = "她低下头，不再看你了"
            elif delta <= -8:
                base_feedback = "她后退了一步，眼神变得警惕"
            else:
                base_feedback = "她沉默了一下"

        return FeedbackInterpreter._add_debug(base_feedback, f"trust {delta:+.0f} (now {current_trust:.0f})")

    @staticmethod
    def interpret_intimacy_change(delta: float, current_intimacy: float) -> str:
        """解释亲密度变化"""
        base_feedback = ""

        if delta > 0:
            if delta >= 15:
                base_feedback = "她靠近了你一些，距离没那么远了"
            elif delta >= 8:
                base_feedback = "她的手指轻轻碰到了你的"
            else:
                base_feedback = "她笑了一下，很轻"
        elif delta < 0:
            if delta <= -15:
                base_feedback = "她转过身去，不再说话了"
            elif delta <= -8:
                base_feedback = "她的表情冷了下来"
            else:
                base_feedback = "她没有说话"

        return FeedbackInterpreter._add_debug(base_feedback, f"intimacy {delta:+.0f} (now {current_intimacy:.0f})")

    @staticmethod
    def interpret_morale_change(delta: float, current_morale: float) -> str:
        """解释士气变化"""
        base_feedback = ""

        if delta > 0:
            if delta >= 15:
                base_feedback = "你感到一阵安心"
            elif delta >= 8:
                base_feedback = "你深吸了一口气"
            else:
                base_feedback = "你稍微放松了一些"
        elif delta < 0:
            if delta <= -15:
                base_feedback = "你感到一阵绝望"
            elif delta <= -8:
                base_feedback = "你的手在发抖"
            else:
                base_feedback = "你咬了咬牙"

        return FeedbackInterpreter._add_debug(base_feedback, f"morale {delta:+.0f} (now {current_morale:.0f})")

    @staticmethod
    def interpret_agent_relation_change(agent_name: str, delta: float) -> str:
        """解释特工关系变化"""
        base_feedback = ""

        if delta > 0:
            if delta >= 15:
                base_feedback = f"{agent_name}的联络员对你点了点头"
            elif delta >= 8:
                base_feedback = f"{agent_name}的态度缓和了一些"
            else:
                base_feedback = f"{agent_name}没有反对"
        elif delta < 0:
            if delta <= -15:
                base_feedback = f"{agent_name}的联络员冷冷地看了你一眼"
            elif delta <= -8:
                base_feedback = f"{agent_name}的关系变得紧张了"
            else:
                base_feedback = f"{agent_name}没有说话"

        return FeedbackInterpreter._add_debug(base_feedback, f"{agent_name} relation {delta:+.0f}")

    @staticmethod
    def _add_debug(base: str, debug_info: str) -> str:
        """如果开启调试模式，附加原始数值"""
        if FeedbackInterpreter.DEBUG_MODE and base:
            return f"{base} [DEBUG: {debug_info}]"
        return base
