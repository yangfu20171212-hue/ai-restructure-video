#!/bin/bash
# 把 ai-restructure-video skill 的本地改动（经确认后）commit + push 到 GitHub。
# 用法：bash sync_github.sh ["本次改动说明"]
# 规则：任何软件/任何机器改了 skill 都必须走这里上传；推送前会自动 rebase 远端新提交（其他软件可能先推过）。
set -euo pipefail
SK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SK"
MSG="${1:-update: $(date '+%Y-%m-%d %H:%M')}"
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERROR: $(pwd) 不是 git 仓库（应 clone 自 GitHub）"; exit 2
fi
if [ -z "$(git status --porcelain)" ]; then
  echo "无改动可推送（working tree clean）"
  echo "远端状态：$(git fetch origin -q 2>/dev/null && git log -1 --format='origin/main @ %h %s' | cut -c1-70 || echo '未检查')"
  exit 0
fi
echo "== 本次将提交的改动 =="
git status --short
git add -A
git commit -q -m "$MSG"
echo "已提交：$(git log -1 --oneline)"
# 推送前检查远端：其他软件/机器可能已有新提交 → 先 rebase 再推
git fetch origin -q || { echo "ERROR: git fetch 失败（网络/权限），稍后重试"; exit 1; }
if git merge-base --is-ancestor origin/main HEAD 2>/dev/null; then
  git push origin HEAD
else
  echo "== 远端有新提交，先 rebase 再推送 =="
  git log --oneline HEAD..origin/main | sed 's/^/   远端：/'
  if ! git pull --rebase origin main; then
    echo "ERROR: rebase 冲突。请手工解决冲突 → git rebase --continue → git push origin HEAD"; exit 1
  fi
  git push origin HEAD
fi
echo "== 已推送 =="
git log -1 --oneline
git remote get-url origin
