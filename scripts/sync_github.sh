#!/bin/bash
# 把 ai-restructure-video skill 的本地改动（经确认后）commit + push 到 GitHub。
# 用法：bash sync_github.sh ["本次改动说明"]
set -euo pipefail
SK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SK"
MSG="${1:-update: $(date '+%Y-%m-%d %H:%M')}"
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERROR: $(pwd) 不是 git 仓库（应 clone 自 GitHub）"; exit 2
fi
if [ -z "$(git status --porcelain)" ]; then
  echo "无改动可推送（working tree clean）"; exit 0
fi
echo "== 本次将提交的改动 =="
git status --short
git add -A
git commit -m "$MSG"
git push origin HEAD
echo "== 已推送 =="
git log -1 --oneline
git remote get-url origin
