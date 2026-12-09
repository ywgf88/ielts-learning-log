#!/usr/bin/env bash
# 只把「学习记录」提交并推送到 GitHub，学习材料（materials/）永不上传。
#
# 用法（在仓库根目录执行）：
#     bash scripts/sync_records.sh "可选的提交说明"
#
# 会提交的文件：PROGRESS.md / vocabulary.csv / logs/ / 雅思28天学习计划.xlsx /
#              README.md / plan/ / reference/ / templates/ / scripts/ / HOW-TO-STUDY.md
# 明确排除：materials/（音频、字幕、双语稿、MKV）；.gitignore 已屏蔽。

set -euo pipefail

cd "$(dirname "$0")/.."

MSG="${1:-记录学习进度 $(date +%Y-%m-%d\ %H:%M)}"

# 确保材料目录不会被误加
if git check-ignore -q materials; then
    echo "✓ materials/ 已被 .gitignore 屏蔽，不会上传"
else
    echo "✗ 错误：materials/ 未被忽略，请先检查 .gitignore" >&2
    exit 1
fi

# 仅暂存记录类路径
git add PROGRESS.md vocabulary.csv logs README.md plan reference templates scripts \
        HOW-TO-STUDY.md "雅思28天学习计划.xlsx" .gitignore

if git diff --cached --quiet; then
    echo "没有新的记录变更，无需提交。"
    exit 0
fi

echo "将提交："
git diff --cached --name-only | sed 's/^/  - /'

git commit -m "$MSG"
git push origin main
echo "✓ 记录已同步到 GitHub；学习材料仍保留在本地。"
