#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从双语 .txt 生成 Markdown 阅读版（.md），供 Fluent MD / Typora / VS Code 等
支持实时预览的编辑器直接打开。内容与原稿一致，仅修正头部的音频相对路径。

用法：在仓库根目录执行  python scripts/make_readable.py
输出：materials/read/<难度>/<编号>_<Section>.md
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAT = ROOT / "materials"
OUT = MAT / "read"


def main():
    manifest = json.loads((MAT / "manifest.json").read_text(encoding="utf-8"))
    made = 0
    for item in manifest:
        lvl = item["level_dir"]
        src = MAT / lvl / "transcript" / item["transcript"]
        if not src.exists():
            print("SKIP (missing):", src)
            continue
        text = src.read_text(encoding="utf-8")
        # read/<lvl>/ 相对到 materials/<lvl>/audio/ 是 ../../<lvl>/audio/
        old = f"音频: ../audio/{item['file']}"
        new = f"音频: ../../{lvl}/audio/{item['file']}"
        text = text.replace(old, new)
        dst_dir = OUT / lvl
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir / (src.stem + ".md")
        dst.write_text(text, encoding="utf-8")
        made += 1
    print(f"generated {made}/{len(manifest)} readable .md files -> {OUT}")


if __name__ == "__main__":
    main()
