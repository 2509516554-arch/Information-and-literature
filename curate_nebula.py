# -*- coding: utf-8 -*-
"""按知识元大类（非章节）精选星云数据：
- 12 大类，每类按配额抽代表星，子类尽量多样
- 每颗星保留全部出处字段（题名/英文/子类/章节/行号/引文/摘要/标签）
- 预计算星云坐标：每类一团（团心按环形分布），团内子类分子簇，星点绕子簇撒开
输出 data/nebula.json
"""
import json, math, random, os
from collections import Counter, defaultdict

BASE = "D:/知识库/my-agent/04-processing/export-for-github"
D = f"{BASE}/data"
random.seed(20261209)

# 契约中文名 + 星云配色（高级黑蓝紫：靛蓝/紫罗兰/青蓝/品红渐变）
META = {
    "person":      ("人物", "#a06bff", 78),
    "institution": ("机构", "#5b8cff", 66),
    "publication": ("文献", "#8a6bff", 58),
    "artifact":    ("器物", "#4fc3ff", 46),
    "term":        ("术语", "#38d0ff", 40),
    "place":       ("地点", "#2f9bff", 30),
    "event":       ("事件", "#d26bff", 28),
    "structure":   ("建筑", "#6f7dff", 24),
    "work":        ("作品", "#c06bff", 22),
    "culture":     ("文化", "#b06bff", 20),
    "procedure":   ("工艺", "#5f6bff", 16),
    "species":     ("物种", "#3ddbd9", 3),
}

# 子类中文名（常见者，其余回退英文）
SUB_CN = {
 "scholar":"学者","artist":"艺术家","designer":"设计师","official":"官员","patron":"赞助人",
 "merchant":"商人","printer":"印刷师","publisher":"出版商","collector":"收藏家","engineer":"工程师",
 "theorist":"理论家","art_historian":"艺术史家","historian":"历史学家","archaeologist":"考古学家",
 "anthropologist":"人类学家","firm":"商号","school":"学派","academy":"学院","museum":"博物馆",
 "guild":"行会","society":"协会","government":"政府机构","workshop":"作坊","movement":"运动",
 "style":"风格","period":"时期","technique":"工艺技术","material":"材料","concept":"概念",
 "book":"书籍","journal":"期刊","manifesto":"宣言","catalog":"图录","article":"论文",
 "tool":"工具","furniture":"家具","textile":"织物","ceramic":"陶瓷","metalwork":"金属器",
 "graphic":"平面设计","building":"建筑","dwelling":"住宅","monument":"纪念物","infrastructure":"基础设施",
 "city":"城市","region":"地区","country":"国家","site":"遗址","exhibition":"展览","war":"战争",
 "revolution":"革命","reform":"改革","award":"奖项","event":"事件","craft":"手工艺","industry":"工业",
 "species":"物种","plant":"植物","animal":"动物","technique_name":"技术名","art_movement":"艺术运动",
}

nodes = json.load(open(f"{D}/knowledge-nodes.json", encoding="utf-8"))
by_type = defaultdict(list)
for n in nodes:
    if n["type"] in META:
        by_type[n["type"]].append(n)

def quality(n):
    s = 0
    s += min(len(n.get("tags") or []), 6) * 1.5
    s += min(len(n.get("summary") or ""), 140) / 35
    if n.get("en"): s += 2
    vl = n.get("verification_level") or ""
    if vl.startswith("L"):
        try: s += min(int(vl[1:]), 6) * 0.6
        except Exception: pass
    if n.get("consensus") == "confirmed": s += 2
    try: s += min(int(n.get("source_count") or 1), 5) * 0.8
    except Exception: pass
    return s

# ---- 精选：每类按子类轮询，保证多样 ----
stars = []
chosen_ids = set()
type_stat = {}
subtree = {}   # type -> {sub_type: [star,...]}
for typ, (cn, color, quota) in META.items():
    pool = by_type[typ]
    buckets = defaultdict(list)
    for n in pool:
        buckets[n.get("sub_type") or "未分类"].append(n)
    for sb in buckets:
        buckets[sb].sort(key=quality, reverse=True)
    # 轮询：每轮从每个子类取一个，直到配额满
    picked = []
    keys = sorted(buckets, key=lambda k: -len(buckets[k]))
    ri = 0
    while len(picked) < min(quota, len(pool)):
        added = False
        for sb in keys:
            if len(picked) >= min(quota, len(pool)): break
            if ri < len(buckets[sb]):
                picked.append(buckets[sb][ri]); added = True
        if not added: break
        ri += 1
    type_stat[typ] = {"zh": cn, "color": color, "total_in_kb": len(pool), "picked": len(picked),
                      "sub_types": len(buckets)}
    subtree[typ] = defaultdict(list)
    for n in picked:
        chosen_ids.add(n["id"])
        s = {
            "id": n["id"], "title": n["title"], "en": n.get("en", ""),
            "type": typ, "type_cn": cn, "color": color,
            "sub_type": n.get("sub_type") or "未分类",
            "sub_cn": SUB_CN.get(n.get("sub_type"), n.get("sub_type") or "未分类"),
            "chapter": n.get("chapter"), "line": n.get("line"),
            "citation": n.get("citation", ""), "location": n.get("location", ""),
            "summary": n.get("summary", ""), "tags": n.get("tags") or [],
            "source_count": n.get("source_count", "1"),
            "verification_level": n.get("verification_level", ""),
        }
        stars.append(s)
        subtree[typ][s["sub_type"]].append(s)

# ---- 星云坐标：12 团环形分布，团内子类分子簇 ----
W, H = 1800, 1150
cx, cy = W / 2, H / 2
types_order = list(META.keys())
# 团心：十二团铺在椭圆环上，充分利用画布；黄金角散布避免对称感
centers = {}
golden = 2.399963
for i, typ in enumerate(types_order):
    a = i * golden + random.uniform(-0.1, 0.1)
    # 大团略靠外，小团略靠内，但整体铺开
    frac = len(by_type[typ]) / len(nodes)
    R = 610 + 90 * math.sqrt(frac) + random.uniform(-25, 25)
    centers[typ] = (cx + R * math.cos(a), cy + R * math.sin(a) * 0.66)

for typ in types_order:
    ccx, ccy = centers[typ]
    subs = subtree[typ]
    subkeys = sorted(subs.keys(), key=lambda k: -len(subs[k]))
    m = len(subkeys)
    # 子簇中心绕团心散布
    subcenters = {}
    for j, sb in enumerate(subkeys):
        a = 2 * math.pi * j / max(1, m) + random.uniform(-0.2, 0.2)
        rr = 16 + 4.2 * math.sqrt(len(subs[sb]))
        subcenters[sb] = (ccx + rr * math.cos(a), ccy + rr * math.sin(a) * 0.85)
    for sb in subkeys:
        scx, scy = subcenters[sb]
        arr = subs[sb]
        for k, s in enumerate(arr):
            a = 2 * math.pi * k / len(arr) + random.uniform(-0.35, 0.35)
            rr = random.uniform(5, 14) + math.sqrt(k) * 1.5
            s["x"] = round(scx + rr * math.cos(a), 1)
            s["y"] = round(scy + rr * math.sin(a), 1)
            s["cluster"] = sb

# 打散顺序，避免渲染时同类连号
random.shuffle(stars)

out = {
    "title": "知识星云 · 设计史论知识元图谱",
    "subtitle": "12 大类 · 按知识点聚类，不按章节细分",
    "width": W, "height": H,
    "stars": stars,
    "centers": {t: {"x": round(v[0], 1), "y": round(v[1], 1), "zh": META[t][0], "color": META[t][1],
                    "r": 40 + 8 * math.sqrt(type_stat[t]["picked"])} for t, v in centers.items()},
    "type_stat": type_stat,
    "meta": {"total_in_kb": len(nodes), "selected": len(stars), "types": len(META),
             "sub_types_total": len(set(s["sub_type"] for s in stars)),
             "note": "按类型/子类精选代表星；坐标仅为可视化布局，不表示事实关系。"},
}
json.dump(out, open(f"{D}/nebula.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("精选完成:", len(stars), "颗星 /", len(META), "大类 /", out["meta"]["sub_types_total"], "子类")
for t in types_order:
    print(f"  {META[t][0]:4s} {type_stat[t]['picked']:3d}/{type_stat[t]['total_in_kb']:4d}  子类{type_stat[t]['sub_types']:3d}")
print("文件大小", round(os.path.getsize(f"{D}/nebula.json") / 1024, 1), "KB")
