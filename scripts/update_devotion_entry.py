#!/usr/bin/env python3
"""把 docs/devotion.html 的「最近一期」按钮指向盘上最新的早间/睡前逐字稿页。

2027-01-02 外部巡检指出入口滞后（按钮停在 2026-11-30）后建：
入口不再手改，由本脚本从 docs/podcast/episodes/devotion/ 实际文件自动生成。
build_transcript_pages.py 每次正式构建后会调用本脚本。
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP_DIR = os.path.join(ROOT, "docs", "podcast", "episodes", "devotion")
ENTRY = os.path.join(ROOT, "docs", "devotion.html")


def latest(prefix):
    files = glob.glob(os.path.join(EP_DIR, f"{prefix}-*.html"))
    if not files:
        return None
    return os.path.basename(sorted(files)[-1])


def main():
    am = latest("devotion-am")
    pm = latest("devotion-pm")
    if not am or not pm:
        print(f"未找到逐字稿页：am={am} pm={pm}，不改入口")
        return 1
    html = open(ENTRY, encoding="utf-8").read()
    new, n1 = re.subn(
        r'href="podcast/episodes/devotion/devotion-am-[0-9-]+\.html">最近一期 · 早间版',
        f'href="podcast/episodes/devotion/{am}">最近一期 · 早间版', html)
    new, n2 = re.subn(
        r'href="podcast/episodes/devotion/devotion-pm-[0-9-]+\.html">最近一期 · 睡前版',
        f'href="podcast/episodes/devotion/{pm}">最近一期 · 睡前版', new)
    if n1 != 1 or n2 != 1:
        print(f"按钮匹配异常：am 替换 {n1}、pm 替换 {n2}，不写文件")
        return 1
    if new != html:
        open(ENTRY, "w", encoding="utf-8").write(new)
        print(f"入口已更新：早间 {am}｜睡前 {pm}")
    else:
        print(f"入口已是最新：早间 {am}｜睡前 {pm}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
