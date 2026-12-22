#!/bin/bash
# 每次开始剪辑 / 新会话 / 换机器开工前，拉取 GitHub 上最新的 skill。
# 用法：bash scripts/sync_pull.sh    （exit 0 = 已是最新或已快进，可以开工）
#        exit 2 = 不是 git 仓库；exit 3 = 本地领先（先推送）；exit 4 = 已分叉；exit 1 = 网络/冲突
set -uo pipefail
SK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SK" || exit 2
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERROR: $(pwd) 不是 git 仓库 —— 请用 git clone 重新安装（见 README）"; exit 2
fi
if ! git fetch origin -q; then
  echo "ERROR: git fetch 失败（网络/权限），无法确认远端最新版本；当前本地 $(git rev-parse --short HEAD)"; exit 1
fi
LOCAL=$(git rev-parse HEAD); REMOTE=$(git rev-parse origin/main)
DIRTY="$(git status --porcelain)"
if [ -n "$DIRTY" ]; then
  echo "⚠️ 本地有未提交改动（$(printf '%s\n' "$DIRTY" | wc -l | tr -d ' ') 个文件）："
  printf '%s\n' "$DIRTY" | sed 's/^/   /'
  echo "   → 属已确认的 skill 更新：先 bash scripts/sync_github.sh \"说明\" 提交推送；只是临时文件：自行清掉再开工"
fi
if [ "$LOCAL" = "$REMOTE" ]; then
  echo "✅ skill 已是最新：$(git log -1 --format='%h %s' | cut -c1-90)"
  exit 0
fi
if git merge-base --is-ancestor HEAD origin/main; then
  OLD=$LOCAL
  if git pull --ff-only -q --autostash; then
    echo "✅ 已拉取最新 skill：$(git log -1 --format='%h %s' | cut -c1-90)"
    echo "   本次更新："
    git log --oneline "$OLD"..HEAD | sed 's/^/   /'
    exit 0
  else
    echo "⚠️ 快进失败（本地改动与远端更新冲突）。请手工处理：git status → 解决后 git pull --ff-only --autostash，再开工"; exit 1
  fi
fi
if git merge-base --is-ancestor origin/main HEAD; then
  echo "⚠️ 本地领先远端 $(git rev-list --count origin/main..HEAD) 个提交（有未推送的 skill 更新）："
  git log --oneline origin/main..HEAD | sed 's/^/   /'
  echo "   → 先 bash scripts/sync_github.sh \"说明\" 推送，别处才能拿到；再开工"
  exit 3
fi
echo "⚠️ 本地与远端已分叉（各有多余提交）：请 git pull --rebase origin main → 解冲突 → bash scripts/sync_github.sh \"说明\"";
exit 4
