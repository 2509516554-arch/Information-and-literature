# 自述与核验记录（VERIFY）

> 对应参考仓库同名文件。记录本库数据是**怎么来的、怎么验的、哪些数字可以直接引用**。
>
> 本仓库展示主题为「手的复权 · 莫里斯与艺术与手工艺运动」：从下表的全库 12,200 条知识元中精选 114 颗专题星（主场 82 + 传播 32，覆盖 17 章），生成方式见脚本 `curate_morris.py`，数据见 `data/atlas.json`。精选只做筛选，不改写卡片内容。

## 一、数字从哪来

| 指标 | 数值 | 来源文件 | 口径 |
|---|---:|---|---|
| 知识元 | 12,200 | `data/statistics.json` → `total_nodes` | 全库 `.md` 卡片数，与 `03-knowledge/_health.json` 一致 |
| 显式关系 | 286 | `data/knowledge-edges.json` | 卡片 frontmatter 的 `relations` 条目总数 |
| 有效关系 | 268 | `data/graph-relations.json` | 两端都能解析到已有卡片 |
| 悬空关系 | 18 | `data/knowledge-edges.json` → `dangling=true` | 目标卡不存在，已标记，**不计入有效关系** |
| 关系类型 | 123 | `data/statistics.json` → `by_relation_type` | 原文表述未强行归一 |
| 章 | 37 | `by_chapter` | 从 `sources[].evidence_ref.doc_id` 的 `chNN` 抽取 |
| 实体类型 | 12 | `by_type` | 契约 v1.2.2 |
| 子类 | 契约定义 139 / 实际用到 118 | `by_sub_type` | 卡片中实际出现的子类；契约 v1.2.2 定义了 139 个，未出现的属结构性空类 |

**关系类型数 123 与有效关系 268 并不矛盾**：很多关系类型只出现一次，这是原文显式关系的真实分布，不是归一化后的结果。

## 二、核验了什么

1. **引文逐字核对**：`seed_ku.py` 逐句检查 `quote` 是否为原文逐字子串；数字与拉丁词若不在引文内整批拒绝。
2. **边界审计**：`audit_boundary.py` 18 个检查码，逐章 E=0；W 为器物/时代后缀提示，不阻断。
3. **全库校验**：`validate_ku.py` 12,200 文件 0 错误 0 警告；55 项自测通过。
4. **跨章检查**：`cross_chapter.py` EXIT=0、无撞名；同名对象已合并或登记差额。
5. **漂移检查**：逐章 `seed_ku.py --check`，spec 与落盘卡片一致，漂移 0。
6. **契约一致**：`render.py --check` 全部产物与 `02-field-schema.json` 一致。

## 三、人工处理过的典型问题

| 问题 | 处理 |
|---|---|
| 期刊《新文化》名称以「文化」结尾被误判为考古学文化 | 登记 family_exception，保留 `publication/journal` |
| 《广告》同时指罗斯曼著作与 KAGR 月刊 | 改名「《广告》（罗斯曼著作）」区分 |
| 「威廉·利斯卡泽」在主体行与参考文献行重复登记 | 删除参考文献那条 |
| 第 5 章「临安，即今杭州」与第 35 章杭州卡撞名 | 差额改为 `not_built_in_ch5_covered_by`，保留古今名对照说明 |
| 书名中的地名（科隆、孟买）命中别章城市卡 | 登记 alias token 差额，避免误合并 |
| 18 条关系目标卡不存在 | 标 `dangling=true`，不进入可视化与有效统计 |

## 四、可反驳性

每条知识元都可追溯到 `02-sources/world-design-history/chNN/full.md` 的具体行号；本仓库的 `data/knowledge-list.csv` 保留了章号与行号字段，任何一条结论都能回到原文验证或推翻。图谱里的边分两类且明确标注：

- `relation`：来自卡片 `relations`，有原文证据；
- `belongs`：类型—章节归属，**只是结构边，不表示事实关系**。

未把同章共现、词频相似或模型推测写成关系——这是本库与"自动生成图谱"的分界线。
