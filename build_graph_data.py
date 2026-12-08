# -*- coding: utf-8 -*-
"""把 knowledge-nodes/edges 转成适合浏览器渲染的分层图谱数据。

三层：
  L0 类型层（12 节点）→ 类型-章节二部图
  L1 章节层（37 节点）→ 每章下钻：按类型抽代表节点（每类最多 N 个）
  L2 实体层：显式关系边构成的连通子图 + 搜索命中节点的邻域

输出:
  data/graph-overview.json   类型+章节聚合图（nodes/links，小巧）
  data/graph-chapters.json   每章代表节点与边（按章分组）
  data/graph-relations.json  显式关系网络（节点+边，268 条）
"""
import json, os
from collections import defaultdict, Counter

OUT = "D:/知识库/my-agent/04-processing/export-for-github"
D = f"{OUT}/data"

nodes = json.load(open(f"{D}/knowledge-nodes.json", encoding="utf-8"))
edges = json.load(open(f"{D}/knowledge-edges.json", encoding="utf-8"))
stats = json.load(open(f"{D}/statistics.json", encoding="utf-8"))

TYPE_CN = {
    "person": "人物", "institution": "机构", "publication": "文献", "artifact": "器物",
    "term": "术语概念", "place": "地点", "event": "事件", "structure": "建筑",
    "work": "作品", "culture": "文化", "procedure": "工艺技术", "species": "物种",
}
TYPE_COLOR = {
    "person": "#c0392b", "institution": "#8e44ad", "publication": "#2c3e50",
    "artifact": "#d35400", "term": "#2980b9", "place": "#16a085",
    "event": "#c49a00", "structure": "#7f8c8d", "work": "#e67e22",
    "culture": "#27ae60", "procedure": "#5d6d7e", "species": "#7d3c98",
    "chapter": "#34495e",
}

by_id = {n["id"]: n for n in nodes}
valid_edges = [e for e in edges if not e["dangling"]]

# ---------- L0 概览：类型 + 章节二部图 ----------
ov_nodes, ov_links = [], []
for t, c in stats["by_type"].items():
    ov_nodes.append({"id": f"T::{t}", "label": f"{TYPE_CN.get(t, t)} ({c})", "kind": "type",
                     "type": t, "color": TYPE_COLOR.get(t, "#555"), "count": c,
                     "title": f"{TYPE_CN.get(t, t)}：{c} 条知识元"})
for ch, c in stats["by_chapter"].items():
    ov_nodes.append({"id": f"C::{ch}", "label": f"第{ch}章 ({c})", "kind": "chapter",
                     "type": "chapter", "color": TYPE_COLOR["chapter"], "count": c,
                     "title": f"第 {ch} 章：{c} 条知识元"})
# 类型-章节边权重 = 该章该类型卡数
pair = Counter()
for n in nodes:
    if n["chapter"]:
        pair[(f"T::{n['type']}", f"C::{n['chapter']}")] += 1
for (s, t), w in pair.items():
    ov_links.append({"source": s, "target": t, "weight": w, "kind": "belongs",
                     "label": f"{w} 条"})
overview = {"nodes": ov_nodes, "links": ov_links, "type_cn": TYPE_CN, "colors": TYPE_COLOR}
json.dump(overview, open(f"{D}/graph-overview.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- L1 每章代表节点 ----------
MAX_PER_TYPE = 12
chap_nodes, chap_links = defaultdict(list), defaultdict(list)
for ch in sorted(stats["by_chapter"], key=lambda x: int(x)):
    cnt = Counter()
    for n in nodes:
        if str(n["chapter"]) != str(ch):
            continue
        t = n["type"]
        if cnt[t] >= MAX_PER_TYPE:
            continue
        cnt[t] += 1
        chap_nodes[ch].append({
            "id": n["id"], "label": n["title"], "kind": "entity", "type": t,
            "type_cn": TYPE_CN.get(t, t), "color": TYPE_COLOR.get(t, "#555"),
            "sub_type": n["sub_type"], "summary": n["summary"], "citation": n["citation"],
            "chapter": n["chapter"], "line": n["line"],
        })
    ids = {x["id"] for x in chap_nodes[ch]}
    for e in valid_edges:
        if e["source"] in ids and e["target"] in ids:
            chap_links[ch].append({"source": e["source"], "target": e["target"],
                                   "kind": "relation", "relation": e["relation_type"],
                                   "note": e["note"], "evidence": e["evidence"]})
chapters_data = {}
for ch in chap_nodes:
    chapters_data[ch] = {
        "nodes": chap_nodes[ch], "links": chap_links[ch],
        "total_in_chapter": stats["by_chapter"][ch],
        "note": f"每类最多抽 {MAX_PER_TYPE} 条代表；展示 {len(chap_nodes[ch])}/{stats['by_chapter'][ch]}",
    }
json.dump(chapters_data, open(f"{D}/graph-chapters.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- L2 显式关系网络 ----------
rel_ids = set()
for e in valid_edges:
    rel_ids.add(e["source"]); rel_ids.add(e["target"])
rel_nodes = []
for nid in sorted(rel_ids):
    n = by_id.get(nid)
    if not n:
        continue
    rel_nodes.append({"id": nid, "label": n["title"], "kind": "entity",
                      "type": n["type"], "type_cn": TYPE_CN.get(n["type"], n["type"]),
                      "color": TYPE_COLOR.get(n["type"], "#555"), "chapter": n["chapter"],
                      "summary": n["summary"], "citation": n["citation"], "line": n["line"],
                      "sub_type": n["sub_type"]})
rel_data = {"nodes": rel_nodes, "links": valid_edges, "type_cn": TYPE_CN, "colors": TYPE_COLOR}
json.dump(rel_data, open(f"{D}/graph-relations.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("overview nodes", len(ov_nodes), "links", len(ov_links))
print("chapters", len(chapters_data), "chapter nodes", sum(len(v['nodes']) for v in chapters_data.values()))
print("relation nodes", len(rel_nodes), "links", len(valid_edges))
for f in ["graph-overview.json", "graph-chapters.json", "graph-relations.json"]:
    print(f, round(os.path.getsize(f"{D}/{f}")/1024, 1), "KB")
