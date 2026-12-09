# -*- coding: utf-8 -*-
"""把 431 颗精选知识元重排为 3D 轨道知识球数据：
- 中央绿青线框球 = 知识宇宙
- 12 类 = 12 颗小球，沿各自倾斜轨道公转，球内是该类知识元细点
- 背景为微量深空尘点；所有坐标仅表示可视化布局，不表示事实关系
输入 data/galaxies.json，输出 data/orbits.json
"""
import json, math, random, os
from collections import defaultdict

BASE = "D:/知识库/my-agent/04-processing/export-for-github"
D = f"{BASE}/data"
random.seed(20261210)

src = json.load(open(f"{D}/galaxies.json", encoding="utf-8"))
stars_src = src["stars"]
type_stat = src["type_stat"]

def mix(c1, c2, t):
    a=[int(c1[i:i+2],16) for i in (1,3,5)]
    b=[int(c2[i:i+2],16) for i in (1,3,5)]
    return "#"+"".join(f"{round(x*(1-t)+y*t):02x}" for x,y in zip(a,b))

# 轨道半径按知识规模递减：大类在外圈，小类靠近中心绿球
RADIUS = {
    "person":365, "institution":335, "publication":305,
    "artifact":275, "term":250, "place":228, "event":208,
    "structure":190, "work":174, "culture":160, "procedure":148, "species":136,
}
# 主色仍是白蓝紫；物种/工艺带一点绿青，中心球为绿青
TONE = {
    "person":"#cbb6ff", "institution":"#b8d4ff", "publication":"#c6b6ff",
    "artifact":"#bfe6ff", "term":"#bceeff", "place":"#b6d8ff", "event":"#d8bcff",
    "structure":"#c4cbff", "work":"#d2bdff", "culture":"#cbb8ff",
    "procedure":"#b9ead9", "species":"#a8ffe0",
}

orbits = {}
for i, (typ, v) in enumerate(type_stat.items()):
    color = v["color"]
    orbits[typ] = {
        "type": typ, "zh": v["zh"], "color": color,
        "radius": RADIUS.get(typ, 200) + random.uniform(-8, 8),
        "inc": random.uniform(0.12, 0.52),           # 轨道面倾角
        "node": i * 2.399963 + random.uniform(-0.18, 0.18),  # 升交点方向
        "phase": i * 1.618034 + random.uniform(-0.12, 0.12), # 初始相位
        "speed": random.uniform(0.000055, 0.000125), # 公转角速度（弧度/毫秒）
        "spin": random.uniform(0.00018, 0.00036),    # 球体自转角速度
        "size": 10.5 + 0.13 * v["picked"],           # 小球半径（世界单位）
        "picked": v["picked"],
        "sub_types": v["sub_types"],
    }

def surface_point(size, tone, alpha=1.0):
    """球面均匀取点，预存局部 x/y/z；渲染时再随球体公转+自转"""
    u = random.uniform(-1, 1)
    phi = random.uniform(0, 2 * math.pi)
    s = math.sqrt(1 - u * u)
    rad = size * random.uniform(0.86, 1.02)
    return {
        "lx": round(s * math.cos(phi) * rad, 2),
        "ly": round(u * rad, 2),
        "lz": round(s * math.sin(phi) * rad * 0.72, 2),  # 轻微压扁，线条更细腻
        "c": tone,
        "a": round(alpha * random.uniform(0.55, 1.0), 3),
    }

# 431 颗可点击知识元：落到对应类别小球表面，仍保留全部出处字段
KEEP = ["id","title","en","type","type_cn","color","sub_type","sub_cn",
        "chapter","line","citation","location","summary","tags",
        "source_count","verification_level"]
stars = []
by_type = defaultdict(list)
for n in stars_src:
    by_type[n["type"]].append(n)
for typ, o in orbits.items():
    for n in by_type[typ]:
        item = {k: n.get(k) for k in KEEP}
        item.update(surface_point(o["size"], TONE.get(typ, "#ffffff"), 0.95))
        item["tone"] = TONE.get(typ, "#ffffff")
        item["sz"] = random.choice([0.6, 0.7, 0.8, 0.9])
        item["galaxy"] = typ
        stars.append(item)

# 球面填充点：非知识元，只用来把小球做出细密点阵质感
filler = defaultdict(list)
for typ, o in orbits.items():
    count = 150 + int(o["picked"] * 1.6)
    for _ in range(count):
        filler[typ].append(surface_point(o["size"], TONE.get(typ, "#ffffff"), 0.42))

# 深空背景尘点（3D）
dust = []
for _ in range(1100):
    c = random.choices(
        ["#ffffff", "#b8d4ff", "#a8ffe0", "#cbb6ff"],
        weights=[55, 25, 12, 8], k=1)[0]
    dust.append({
        "x": random.uniform(-780, 780),
        "y": random.uniform(-430, 430),
        "z": random.uniform(-620, 620),
        "s": random.choice([0.4, 0.5, 0.6, 0.7, 0.9]),
        "a": round(random.uniform(0.06, 0.32), 3),
        "c": c,
    })

out = {
    "title": "知识星系 · 3D 轨道知识球",
    "subtitle": "12 类知识球 · 431 颗细点知识元 · 悬挂旋绕",
    "width": 1600, "height": 900,
    "center": {"r": 52.0, "color": "#4ef2b6", "accent": "#b8ffe8"},
    "orbits": orbits,
    "stars": stars,
    "filler": filler,
    "dust": dust,
    "type_stat": type_stat,
    "meta": {
        "total_in_kb": src["meta"]["total_in_kb"],
        "selected": len(stars),
        "types": len(orbits),
        "sub_types_total": src["meta"]["sub_types_total"],
        "note": "3D 轨道、球体与点为可视化布局，不表示事实关系；每颗可点星保留原文逐字引文与行号。",
    },
}
json.dump(out, open(f"{D}/orbits.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("生成完成:", len(stars), "颗知识星 /", len(orbits), "颗轨道球 /",
      sum(len(v) for v in filler.values()), "填充点 /", len(dust), "背景尘点")
for typ, o in orbits.items():
    print(f"  {o['zh']:4s} {o['picked']:3d}星  r={o['radius']:.0f}  球半径={o['size']:.1f}  倾角={o['inc']:.2f}")
print("文件", round(os.path.getsize(f"{D}/orbits.json")/1024, 1), "KB")
