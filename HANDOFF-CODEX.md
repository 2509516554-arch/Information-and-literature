# 交接给 Codex（复制下方整段指令即可）

> 用法：把下面「给 Codex 的指令」整段复制发给 Codex。文件已经在本地，让它直接从本地目录建仓库、上传、开 Pages；不要再走上传压缩包的流程。

---

## 给 Codex 的指令（复制这一段）

```text
帮我在 GitHub 上建一个静态网站仓库并上线。所有文件都已经在本地，你直接操作，不要问我数据的事，也不要重新生成任何内容。

【源目录】
D:/知识库/my-agent/04-processing/export-for-github/

【目标仓库】
- owner：2509516554-arch
- repo：Information-and-literature
- 可见性：public
- 描述：知识星系 · 设计史论知识元图谱（3D 轨道知识球）
- 默认分支：main

【第一步：确认文件】
进入源目录，确认以下文件都存在（缺任何一个就停下来告诉我，不要从零编造）：
index.html
galaxies.html
galaxies-white-halo.html
concept-table.html
knowledge/index.html
knowledge/hierarchy.html
assets/theme.css
data/orbits.json
data/galaxies.json
data/knowledge-nodes.json
data/statistics.json
figures/galaxy_fig1.svg
figures/galaxy_fig2.svg
figures/galaxy_fig3.svg
figures/preview-3d-orbits.png
README.md
VERIFY.md

如果你读不到这个本地路径，先停下来告诉我，不要凭空生成文件或数据。

【第二步：建仓库并上传】
在源目录里依次执行（Git Bash / PowerShell 均可）：

cd "D:/知识库/my-agent/04-processing/export-for-github"

# 远程地址：已存在就改，不存在就加
if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin https://github.com/2509516554-arch/Information-and-literature.git
else
  git remote add origin https://github.com/2509516554-arch/Information-and-literature.git
fi

# 建仓库（已存在会报错，忽略继续）
gh repo create 2509516554-arch/Information-and-literature --public --description "知识星系 · 设计史论知识元图谱（3D 轨道知识球）" || true

# 提交并推送
git add -A
git commit -m "feat: 3D 轨道知识球知识图谱上线（431 知识元 / 12 类 / 116 子类）"
git branch -M main
git push -u origin main

若提示 gh 未登录，先运行 gh auth login；缺什么凭据直接告诉我，不要猜测。

【第三步：开启 GitHub Pages】
推送完成后执行：

gh api -X POST repos/2509516554-arch/Information-and-literature/pages \
  -f 'source[branch]=main' -f 'source[path]=/' \
  || gh api -X PATCH repos/2509516554-arch/Information-and-literature/pages \
       -f 'source[branch]=main' -f 'source[path]=/'

【第四步：验证】
等 1–2 分钟，确认下面三个地址都返回 200：

for u in \
  https://2509516554-arch.github.io/Information-and-literature/ \
  https://2509516554-arch.github.io/Information-and-literature/galaxies.html \
  https://2509516554-arch.github.io/Information-and-literature/data/orbits.json; do
  echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' "$u")"
done

【严格约束，不要改动】
- 不要修改任何 HTML / JS / JSON / SVG / CSS 文件的内容。
- 不要重新运行任何数据生成脚本。
- 不要引入 Three.js / D3 / 任何外部 CDN 依赖。
- 主题名保持「知识星系 · 3D 轨道知识球」，中文文案不动。
- 数据口径：全库 12,200 条 / 3D 精选 431 细点 / 12 类 / 116 子类 / 268 条有效显式关系（18 条悬空关系不计入有效边）。
- 口径声明不要改：轨道、球体位置与自转是「可视化表现」，按大类与子类凝聚，不表示事实关系，也不按章节分组；268 条原文显式关系另见分类体系页，两者不可混为一谈。
- README.md 与 VERIFY.md 对应课程任务 1 的四模块，务必保留。

【完成后回复我】
给我：仓库地址、Pages 地址，以及上面三个验证地址的 HTTP 状态。
```

---

## 文件清单（供核对）

| 类别 | 文件 |
| --- | --- |
| 页面 | `index.html`（首页入口）、`galaxies.html`（3D 轨道主入口）、`galaxies-white-halo.html`（旧版备查）、`concept-table.html`、`knowledge/index.html`、`knowledge/hierarchy.html` |
| 样式 | `assets/theme.css` |
| 数据 | `data/orbits.json`（431 细点 / 12 知识球 / 2,484 填充点 / 1,100 深空尘点）、`data/galaxies.json`（白色外晕旧版数据）、`data/knowledge-nodes.json`（全库 12,200）、`data/statistics.json`、`data/*.csv`、`data/graph-*.json` |
| 插图 | `figures/galaxy_fig1.svg`（3D 轨道全景）、`galaxy_fig2.svg`（中央球特写）、`galaxy_fig3.svg`（规模对比）、`figures/preview-3d-orbits.png` |
| 文档 | `README.md`、`VERIFY.md` |
| 可复现脚本 | `extract_knowledge.py`、`curate_galaxies.py`、`curate_orbits.py`、`make_galaxy_figures.py`、`make_orbit_figures.py`、`build_graph_data.py` |

> `nebula.html` / `knowledge-graph.html` / `galaxies-white-halo.html` 与 `data/atlas.json`、`data/nebula.json` 及早期插图为历史版本，保留备查；主入口为 `index.html` → `galaxies.html`。
