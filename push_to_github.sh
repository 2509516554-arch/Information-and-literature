#!/usr/bin/env bash
# 网络恢复后执行：把本目录推送到 GitHub Pages 仓库
# 用法：bash push_to_github.sh Information-and-literature
set -e
REPO_NAME="${1:-Information-and-literature}"
OWNER="2509516554-arch"
cd "$(dirname "$0")"

echo "仓库：https://github.com/$OWNER/$REPO_NAME"
git init -q
git add -A
git commit -m "设计史论知识库：12,200 知识元 + 互动知识图谱 + 清单" 2>/dev/null || echo "（无新变更）"
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/$OWNER/$REPO_NAME.git"
echo "推送中…"
git push -u origin main
echo "完成。到 GitHub → Settings → Pages → Source: Deploy from a branch → main / root 启用 Pages。"
echo "地址：https://$OWNER.github.io/$REPO_NAME/"
