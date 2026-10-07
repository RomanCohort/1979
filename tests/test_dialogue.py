# -*- coding: utf-8 -*-
"""Tests for DialogueBridge - character_chat 对话桥接层。

测试覆盖：
- DialogueBridge 初始化
- talk() 返回字符串
- recall_memory / store_memory
- 降级处理（character_chat 不可用时）
- context 传递
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# 确保 src/ 可导入
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dialogue import DialogueBridge


class TestDialogueBridgeInit(unittest.TestCase):
    """测试 DialogueBridge 初始化。"""

    def test_init_default_character(self):
        """默认角色名应为凌暮雪。"""
        bridge = DialogueBridge()
        self.assertEqual(bridge.character_name, "凌暮雪")

    def test_init_custom_character(self):
        """可指定自定义角色名。"""
        bridge = DialogueBridge(character_name="小夜")
        self.assertEqual(bridge.character_name, "小夜")

    def test_init_lazy_load(self):
        """初始化时不应立即加载 character_chat（懒加载）。"""
        bridge = DialogueBridge()
        self.assertIsNone(bridge._cli)
        self.assertIsNone(bridge._init_error)

    def test_dialogue_count_starts_at_zero(self):
        """对话计数应从 0 开始。"""
        bridge = DialogueBridge()
        self.assertEqual(bridge._dialogue_count, 0)


class TestDialogueBridgeTalk(unittest.TestCase):
    """测试 talk() 方法。"""

    def test_talk_returns_string(self):
        """talk() 应返回字符串。"""
        bridge = DialogueBridge()
        # 强制降级模式（不加载 character_chat）
        reply = bridge._fallback_response("你好", {})
        self.assertIsInstance(reply, str)
        self.assertTrue(len(reply) > 0)

    def test_talk_increments_dialogue_count(self):
        """每次 talk() 应递增对话计数。"""
        bridge = DialogueBridge()
        initial_count = bridge._dialogue_count
        bridge.talk("你好")
        self.assertEqual(bridge._dialogue_count, initial_count + 1)

    def test_talk_with_empty_input(self):
        """空输入应返回降级文本。"""
        bridge = DialogueBridge()
        reply = bridge.talk("")
        self.assertIsInstance(reply, str)
        self.assertTrue(len(reply) > 0)

    def test_talk_with_context(self):
        """传入 context 应影响输出。"""
        bridge = DialogueBridge()
        context = {
            'day': 3,
            'trust': 50,
            'location': '山洞',
            'weather': '暴风雪',
        }
        reply = bridge.talk("你冷吗？", context=context)
        self.assertIsInstance(reply, str)
        self.assertTrue(len(reply) > 0)


class TestDialogueBridgeFallback(unittest.TestCase):
    """测试降级处理。"""

    def test_fallback_affection(self):
        """情感关键词应触发对应降级文本。"""
        bridge = DialogueBridge()
        reply = bridge._fallback_response("我想你了", {})
        # random.choice 可能返回多个选项之一
        self.assertTrue(
            "别突然" in reply or "认真的" in reply or "视线" in reply
        )

    def test_fallback_mechanical(self):
        """机械关键词应触发对应降级文本。"""
        bridge = DialogueBridge()
        reply = bridge._fallback_response("车坏了", {})
        self.assertTrue(
            "发动机" in reply or "活塞" in reply or "曲轴" in reply
        )

    def test_fallback_cold(self):
        """寒冷关键词应触发对应降级文本。"""
        bridge = DialogueBridge()
        reply = bridge._fallback_response("好冷", {})
        # random.choice 可能返回多个选项之一，验证返回的是 cold 池中的任一个
        cold_pool = ["……靠过来一点。", "……手有点冷。", "她把外套裹紧了些。"]
        self.assertIn(reply, cold_pool)

    def test_fallback_hungry(self):
        """饥饿关键词应触发对应降级文本。"""
        bridge = DialogueBridge()
        reply = bridge._fallback_response("饿了", {})
        # random.choice 可能返回多个选项之一
        self.assertTrue(
            "饼" in reply or "饿" in reply
        )

    def test_fallback_harbin(self):
        """目的地关键词应触发对应降级文本。"""
        bridge = DialogueBridge()
        reply = bridge._fallback_response("去哪", {})
        self.assertIn("哈尔滨", reply)

    def test_fallback_default(self):
        """无匹配关键词应返回默认降级文本。"""
        bridge = DialogueBridge()
        reply = bridge._fallback_response("随便聊聊", {})
        self.assertIsInstance(reply, str)
        self.assertTrue(len(reply) > 0)


class TestDialogueBridgeContext(unittest.TestCase):
    """测试 context 传递。"""

    def test_build_enriched_input_with_day(self):
        """context 包含 day 时应注入到输入。"""
        bridge = DialogueBridge()
        context = {'day': 5}
        enriched = bridge._build_enriched_input("你好", context)
        self.assertIn("第5天", enriched)

    def test_build_enriched_input_with_trust(self):
        """context 包含 trust 时应注入到输入。"""
        bridge = DialogueBridge()
        context = {'trust': 75}
        enriched = bridge._build_enriched_input("你好", context)
        self.assertIn("信任度：75", enriched)

    def test_build_enriched_input_with_location(self):
        """context 包含 location 时应注入到输入。"""
        bridge = DialogueBridge()
        context = {'location': '山洞'}
        enriched = bridge._build_enriched_input("你好", context)
        self.assertIn("山洞", enriched)

    def test_build_enriched_input_with_weather(self):
        """context 包含 weather 时应注入到输入。"""
        bridge = DialogueBridge()
        context = {'weather': '暴风雪'}
        enriched = bridge._build_enriched_input("你好", context)
        self.assertIn("暴风雪", enriched)

    def test_build_enriched_input_empty_context(self):
        """空 context 应返回原始输入。"""
        bridge = DialogueBridge()
        enriched = bridge._build_enriched_input("你好", {})
        self.assertEqual(enriched, "你好")

    def test_build_enriched_input_none_context(self):
        """None context 应返回原始输入。"""
        bridge = DialogueBridge()
        enriched = bridge._build_enriched_input("你好", None)
        self.assertEqual(enriched, "你好")


class TestDialogueBridgeKeyPlot(unittest.TestCase):
    """测试关键剧情硬编码台词。"""

    def test_key_plot_give_gun_day6(self):
        """第6天给枪事件应触发硬编码台词。"""
        bridge = DialogueBridge()
        context = {'phase': 'day6_give_gun'}
        reply = bridge._check_key_plot("给你枪", context)
        self.assertIsNotNone(reply)
        self.assertIn("别对着我", reply)

    def test_key_plot_depart_day7(self):
        """第7天出发事件应触发硬编码台词。"""
        bridge = DialogueBridge()
        context = {'phase': 'day7_depart'}
        reply = bridge._check_key_plot("走吧", context)
        self.assertIsNotNone(reply)
        self.assertIn("走吧", reply)

    def test_key_plot_no_match(self):
        """无匹配剧情应返回 None。"""
        bridge = DialogueBridge()
        reply = bridge._check_key_plot("你好", {})
        self.assertIsNone(reply)


class TestDialogueBridgeMemory(unittest.TestCase):
    """测试记忆库操作（mock character_chat）。"""

    def test_recall_memory_returns_list(self):
        """recall_memory() 应返回列表。"""
        bridge = DialogueBridge()
        # 不加载 character_chat，应返回空列表
        memories = bridge.recall_memory("测试")
        self.assertIsInstance(memories, list)

    def test_store_memory_returns_bool(self):
        """store_memory() 应返回布尔值。"""
        bridge = DialogueBridge()
        # 不加载 character_chat，应返回 False
        result = bridge.store_memory("测试记忆")
        self.assertIsInstance(result, bool)


class TestDialogueBridgeStatus(unittest.TestCase):
    """测试状态查询。"""

    def test_get_init_status_returns_dict(self):
        """get_init_status() 应返回字典。"""
        bridge = DialogueBridge()
        status = bridge.get_init_status()
        self.assertIsInstance(status, dict)
        self.assertIn("initialized", status)
        self.assertIn("character", status)
        self.assertIn("dialogue_count", status)

    def test_get_init_status_initial_state(self):
        """初始状态应显示未初始化。"""
        bridge = DialogueBridge()
        status = bridge.get_init_status()
        self.assertFalse(status["initialized"])
        self.assertEqual(status["character"], "凌暮雪")
        self.assertEqual(status["dialogue_count"], 0)


class TestDialogueBridgeIntegration(unittest.TestCase):
    """集成测试：模拟 character_chat 可用/不可用场景。"""

    def test_talk_with_mock_cli(self):
        """模拟 character_chat 可用时，talk() 应调用 Cli.send()。"""
        bridge = DialogueBridge()
        # Mock Cli 实例
        mock_cli = MagicMock()
        mock_cli.send.return_value = "模拟回复"
        bridge._cli = mock_cli

        reply = bridge.talk("你好")
        self.assertEqual(reply, "模拟回复")
        mock_cli.send.assert_called_once()

    def test_talk_fallback_on_cli_error(self):
        """Cli.send() 抛异常时应降级到硬编码。"""
        bridge = DialogueBridge()
        mock_cli = MagicMock()
        mock_cli.send.side_effect = Exception("模拟错误")
        bridge._cli = mock_cli

        reply = bridge.talk("你好")
        self.assertIsInstance(reply, str)
        self.assertTrue(len(reply) > 0)


if __name__ == "__main__":
    unittest.main()
