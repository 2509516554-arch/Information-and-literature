# -*- coding: utf-8 -*-
"""从已建 12200 张卡抽取知识元清单与关系边，导出为可视化仓库的 JSON/CSV 数据。

不依赖 PyYAML：复用 05-scripts/validate_ku.py 的 split_document + parse_yaml_lite。
输出：
  data/knowledge-nodes.json   知识元节点（id,title,en,type,sub_type,chapter,line,citation,summary,tags）
  data/knowledge-edges.json   关系边（source,target,relation_type,evidence,note）
  data/statistics.json        统计（按类型/章节/关系类型/证据等级）
  data/knowledge-list.csv     知识元清单（可直接在表格打开）
  data/relation-list.csv      关系清单
"""
import os, sys, json, csv, re
from collections import Counter, defaultdict

ROOT = "D:/知识库/my-agent"
OUT = f"{ROOT}/04-processing/export-for-github"
sys.path.insert(0, f"{ROOT}/05-scripts")
from validate_ku import split_document  # noqa: E402

CARDS = f"{ROOT}/03-knowledge/units"


def ev(s, key, default=""):
    """解析器的嵌套键会被拍平成 evidence_ref.doc_id 形式，两种都兼容。"""
    s = s or {}
    nested = s.get("evidence_ref") or {}
    if isinstance(nested, dict) and key in nested:
        return nested[key]
    return s.get(f"evidence_ref.{key}", s.get(key, default))


def chapter_of(fm):
    for s in fm.get("sources") or []:
        doc = str(ev(s, "doc_id"))
        m = re.search(r"ch(\d+)", doc)
        if m:
            return int(m.group(1))
        ch = str(ev(s, "chapter_id"))
        m = re.search(r"(\d+)", ch)
        if m:
            return int(m.group(1))
        # 兜底：从 citation 里找「第 N 章」
        m = re.search(r"第\s*(\d+)\s*章", str(s.get("citation") or ""))
        if m:
            return int(m.group(1))
    return 0


def main():
    nodes, edges = [], []
    by_type, by_chapter, by_rel, by_sub = Counter(), Counter(), Counter(), Counter()
    by_status, by_consensus = Counter(), Counter()
    slug_to_id = {}
    files = []

    for dirpath, _, names in os.walk(CARDS):
        for name in names:
            if name.endswith(".md"):
                files.append(os.path.join(dirpath, name))

    for path in sorted(files):
        try:
            text = open(path, encoding="utf-8").read()
        except OSError:
            continue
        fm, _, _ = split_document(text)
        if not fm:
            continue
        slug = os.path.basename(path)[:-3]
        title = str(fm.get("title") or slug)
        typ = str(fm.get("type") or "unknown")
        sub = str(fm.get("sub_type") or "")
        ch = chapter_of(fm)

        # 第一个来源的出处与行号、摘要
        citation, location, summary, line = "", "", "", 0
        srcs = fm.get("sources") or []
        if srcs:
            s0 = srcs[0] or {}
            citation = str(s0.get("citation") or "")
            location = str(s0.get("location") or "")
            summary = str(s0.get("sentence_summary") or "")
            m = re.search(r"(\d+)", str(ev(s0, "line_start")))
            line = int(m.group(1)) if m else 0

        nid = slug
        slug_to_id[slug] = nid
        tags = fm.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        # 修复竖线分隔字符串被逐字符拆开的情形：['新','西','兰','|','冷','冻',...]
        if isinstance(tags, list) and len(tags) > 3:
            joined = "".join(str(x) for x in tags)
            if joined.count("|") >= 1 and sum(1 for x in tags if len(str(x)) == 1) / len(tags) > 0.8:
                tags = [t.strip() for t in joined.split("|") if t.strip()]
        nodes.append({
            "id": nid,
            "title": title,
            "en": str(fm.get("name_en") or ""),
            "type": typ,
            "sub_type": sub,
            "chapter": ch,
            "line": line,
            "citation": citation,
            "location": location,
            "summary": summary,
            "tags": tags if isinstance(tags, list) else [],
            "source_count": fm.get("source_count") or (1 if srcs else 0),
            "evidence_status": str(fm.get("evidence_status") or ""),
            "verification_level": str(fm.get("verification_level") or ""),
            "consensus": str(fm.get("consensus") or ""),
            "has_gaps": bool(fm.get("gaps")),
        })
        by_type[typ] += 1
        if sub:
            by_sub[f"{typ}/{sub}"] += 1
        if ch:
            by_chapter[ch] += 1
        by_status[str(fm.get("evidence_status") or "unknown")] += 1
        by_consensus[str(fm.get("consensus") or "unknown")] += 1

        for r in fm.get("relations") or []:
            r = r or {}
            target = str(r.get("target") or "").replace(".md", "")
            rt = str(r.get("relation_type") or "关联")
            note = str(r.get("note") or "")
            evidence = str(r.get("evidence") or "")
            edges.append({
                "source": nid,
                "target": target,
                "relation_type": rt,
                "note": note,
                "evidence": evidence,
                "relation_source": str(r.get("relation_source") or ""),
                "review_status": str(r.get("review_status") or ""),
            })
            by_rel[rt] += 1

    # 过滤掉指向不存在卡片的边（保留但标记 dangling，便于审计）
    known = set(slug_to_id)
    for e in edges:
        e["dangling"] = e["target"] not in known
    valid_edges = [e for e in edges if not e["dangling"]]

    stats = {
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "valid_edges": len(valid_edges),
        "dangling_edges": len(edges) - len(valid_edges),
        "by_type": dict(by_type.most_common()),
        "by_sub_type": dict(by_sub.most_common()),
        "by_chapter": dict(sorted(by_chapter.items())),
        "by_relation_type": dict(by_rel.most_common()),
        "by_evidence_status": dict(by_status.most_common()),
        "by_consensus": dict(by_consensus.most_common()),
        "chapters_with_cards": len(by_chapter),
    }

    os.makedirs(f"{OUT}/data", exist_ok=True)
    js = lambda o: json.dumps(o, ensure_ascii=False, indent=2)
    open(f"{OUT}/data/knowledge-nodes.json", "w", encoding="utf-8").write(js(nodes))
    open(f"{OUT}/data/knowledge-edges.json", "w", encoding="utf-8").write(js(edges))
    open(f"{OUT}/data/statistics.json", "w", encoding="utf-8").write(js(stats))

    with open(f"{OUT}/data/knowledge-list.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID", "题名", "英文名", "类型", "子类", "章", "行号", "出处", "一句话摘要", "证据等级", "共识"])
        for n in nodes:
            w.writerow([n["id"], n["title"], n["en"], n["type"], n["sub_type"], n["chapter"],
                        n["line"], n["citation"], n["summary"], n["verification_level"], n["consensus"]])
    with open(f"{OUT}/data/relation-list.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["起点", "终点", "关系类型", "说明", "证据", "悬空"])
        for e in edges:
            w.writerow([e["source"], e["target"], e["relation_type"], e["note"], e["evidence"], e["dangling"]])

    print("nodes", len(nodes), "edges", len(edges), "valid", len(valid_edges), "dangling", stats["dangling_edges"])
    print("types", by_type.most_common())
    print("top relations", by_rel.most_common(20))
    print("chapters", len(by_chapter))


if __name__ == "__main__":
    main()
