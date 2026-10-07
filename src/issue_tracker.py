#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""问题修正跟踪系统 - 追踪和管理试玩中发现的问题"""


class IssueTracker:
    """问题修正跟踪系统"""

    def __init__(self):
        self.issues = []
        self.fixed = []

    def add_issue(self, issue_type, description, priority='medium'):
        """添加问题

        Args:
            issue_type: 问题类型 (crash, low_branch_coverage, dead_end等)
            description: 问题描述
            priority: 优先级 ('low', 'medium', 'high')
        """
        self.issues.append({
            'id': len(self.issues) + 1,
            'type': issue_type,
            'description': description,
            'priority': priority,
            'status': 'open',
        })

    def fix_issue(self, issue_id, fix_description):
        """修复问题

        Args:
            issue_id: 问题ID
            fix_description: 修复描述

        Returns:
            bool: 是否成功修复
        """
        for issue in self.issues:
            if issue['id'] == issue_id:
                issue['status'] = 'fixed'
                issue['fix'] = fix_description
                self.fixed.append(issue)
                return True
        return False

    def get_open_issues(self):
        """获取未修复问题

        Returns:
            list: 未修复问题列表
        """
        return [i for i in self.issues if i['status'] == 'open']

    def get_priority_issues(self, priority='high'):
        """获取指定优先级的未修复问题

        Args:
            priority: 优先级 ('low', 'medium', 'high')

        Returns:
            list: 该优先级的未修复问题列表
        """
        return [i for i in self.issues
                if i['priority'] == priority and i['status'] == 'open']

    def generate_report(self):
        """生成问题跟踪报告

        Returns:
            str: 格式化的报告文本
        """
        report = []
        report.append("=" * 56)
        report.append("问题跟踪报告")
        report.append("=" * 56)

        report.append(f"\n总问题数: {len(self.issues)}")
        report.append(f"已修复: {len(self.fixed)}")
        report.append(f"未修复: {len(self.get_open_issues())}")

        high_priority = self.get_priority_issues('high')
        if high_priority:
            report.append("\n高优先级问题:")
            for issue in high_priority:
                report.append(f"  [{issue['id']}] {issue['description']}")
        else:
            report.append("\n高优先级问题: 无")

        medium_priority = self.get_priority_issues('medium')
        if medium_priority:
            report.append("\n中优先级问题:")
            for issue in medium_priority:
                report.append(f"  [{issue['id']}] {issue['description']}")

        low_priority = self.get_priority_issues('low')
        if low_priority:
            report.append("\n低优先级问题:")
            for issue in low_priority:
                report.append(f"  [{issue['id']}] {issue['description']}")

        report.append("\n" + "=" * 56)
        return "\n".join(report)
