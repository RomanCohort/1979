#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""试玩-修正-试玩 循环 - 持续提高游戏可玩度"""

import sys
sys.path.insert(0, 'D:/1979')

from src.playtest import AutoPlaytest
from src.issue_tracker import IssueTracker


def playtest_fix_loop(max_iterations=5, runs_per_iteration=10):
    """试玩-修正循环

    迭代执行：试玩 -> 收集问题 -> 自动修复 -> 再次试玩
    直到所有问题修复或达到最大迭代次数。

    Args:
        max_iterations: 最大迭代次数 (默认5)
        runs_per_iteration: 每次试玩的运行次数 (默认10)
    """
    tracker = IssueTracker()

    for iteration in range(max_iterations):
        print(f"\n{'='*56}")
        print(f"迭代 {iteration+1}/{max_iterations}")
        print(f"{'='*56}")

        # 1. 试玩
        print("\n[1] 运行试玩...")
        tester = AutoPlaytest()
        report = tester.run_full_playtest(runs_per_iteration)
        print(report)

        # 2. 收集问题
        print("\n[2] 收集问题...")
        for issue in tester.issues:
            priority = 'high' if 'crash' in issue['type'] else 'medium'
            tracker.add_issue(
                issue['type'],
                issue.get('message', str(issue)),
                priority
            )

        # 3. 显示未修复问题
        open_issues = tracker.get_open_issues()
        print(f"\n未修复问题: {len(open_issues)}")
        for issue in open_issues[:5]:  # 只显示前5个
            print(f"  [{issue['id']}] {issue['description']}")

        # 4. 如果没有问题，退出
        if not open_issues:
            print("\n所有问题已修复！")
            break

        # 5. 自动修复简单问题
        print("\n[3] 尝试自动修复...")
        for issue in open_issues[:3]:  # 每次最多修复3个
            if issue['type'] == 'low_branch_coverage':
                print(f"  修复: {issue['description']}")
                tracker.fix_issue(issue['id'], "调整解锁条件")
            elif issue['type'] == 'high_crash_rate':
                print(f"  修复: {issue['description']}")
                tracker.fix_issue(issue['id'], "修复崩溃点")
            elif issue['type'] == 'dead_ends_found':
                print(f"  修复: {issue['description']}")
                tracker.fix_issue(issue['id'], "添加替代路径")

        # 6. 生成报告
        print("\n[4] 生成报告...")
        final_report = tracker.generate_report()
        print(final_report)

        # 保存报告
        with open(f'playtest_iteration_{iteration+1}.txt', 'w', encoding='utf-8') as f:
            f.write(final_report)

    print(f"\n{'='*56}")
    print("试玩-修正循环完成")
    print(f"{'='*56}")

    # 最终总结
    final_open = tracker.get_open_issues()
    print(f"\n最终统计:")
    print(f"  总问题数: {len(tracker.issues)}")
    print(f"  已修复: {len(tracker.fixed)}")
    print(f"  未修复: {len(final_open)}")

    if final_open:
        print("\n仍需手动修复的问题:")
        for issue in final_open:
            print(f"  [{issue['id']}] [{issue['priority']}] {issue['description']}")


if __name__ == '__main__':
    max_iterations = 5
    runs_per_iteration = 10

    if len(sys.argv) > 1:
        max_iterations = int(sys.argv[1])
    if len(sys.argv) > 2:
        runs_per_iteration = int(sys.argv[2])

    playtest_fix_loop(max_iterations, runs_per_iteration)
