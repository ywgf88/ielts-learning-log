#!/usr/bin/env python3
"""生成下一天的日志文件。

用法：
    python scripts/new_log.py

逻辑：
    1. 从 PROGRESS.md 找到第一个未打 ✅ 的天数
    2. 从 plan/README.md 读取该天的材料与主题
    3. 用 templates/daily-log.md 生成 logs/dayXX.md
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROGRESS = ROOT / "PROGRESS.md"
PLAN = ROOT / "plan" / "README.md"
TEMPLATE = ROOT / "templates" / "daily-log.md"
LOGS = ROOT / "logs"


def next_day() -> int:
    text = PROGRESS.read_text(encoding="utf-8")
    for line in text.splitlines():
        if not re.match(r"^\|\s*\d{2}\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        # 天, 材料, 计划日期, 实际日期, 新词, 复习词, 累计, 听写, 完成, 备注
        if len(cells) >= 9 and "✅" not in cells[8]:
            return int(cells[0])
    return 29


def day_info(day: int) -> tuple[str, str]:
    text = PLAN.read_text(encoding="utf-8")
    for line in text.splitlines():
        if not re.match(r"^\|\s*\d{2}\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells and cells[0].isdigit() and int(cells[0]) == day:
            material = cells[1]
            topic = cells[3] if len(cells) > 3 else ""
            return material, topic
    return "", ""


def main() -> None:
    day = next_day()
    if day > 28:
        print("28 天已全部完成。可以开始下一轮，或进入真题阶段（见 reference/resources.md）。")
        return

    material, topic = day_info(day)
    LOGS.mkdir(exist_ok=True)
    target = LOGS / f"day{day:02d}.md"

    if target.exists():
        print(f"{target.name} 已存在，未覆盖。直接编辑它即可。")
        return

    content = TEMPLATE.read_text(encoding="utf-8")
    content = content.replace("Day XX", f"Day {day:02d}")
    content = content.replace("材料编号 · 主题", f"{material} · {topic}")
    content = re.sub(r"- 日期：", f"- 日期：{date.today().isoformat()}", content, count=1)
    if material and material[0].isdigit():
        num = material.split()[0]
        # 从三档目录中定位音频，取回难度与 Section
        found = next((p for p in (ROOT / "materials").glob(f"*/audio/{num}_*.mp3")), None)
        if found:
            lvl = found.parent.parent.name       # B1 / B2 / C1
            sec = found.name.split("_")[1].split(".")[0]
        else:
            lvl, sec = "B1", "S1"
        content = content.replace("XX_S1.mp3", f"{num}_{sec}.mp3")
        content = content.replace("XX_S1.txt", f"{num}_{sec}.txt")
        content = content.replace("<难度>", lvl)

    target.write_text(content, encoding="utf-8")
    print(f"已生成 {target.relative_to(ROOT)}")
    print("下一步：按 plan/weekN.md 执行，完成后更新 PROGRESS.md 并打 ✅。")


if __name__ == "__main__":
    main()
