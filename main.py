# -*- coding: utf-8 -*-
"""1979 - 核末世文字冒险游戏

入口。运行：python main.py
"""

import sys
import os

# 强制 stdout/stdin 用 UTF-8。
# Windows 控制台默认 GBK，遇到 emoji/特殊符号（⚠ █ ✓）会 UnicodeEncodeError 崩溃。
# 这正是当年抗癌游戏乱码坑的同类问题——在入口处统一处理掉。
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8")

# 把项目根目录加入 sys.path，让 src 包可被 import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.game import Game


def main() -> int:
    try:
        Game().run()
    except KeyboardInterrupt:
        print("\n\n（中断退出。进度未保存。）")
        return 130
    except EOFError:
        print("\n（输入结束，退出。）")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
