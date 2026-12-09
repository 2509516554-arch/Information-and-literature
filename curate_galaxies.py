# -*- coding: utf-8 -*-
"""按知识元大类生成写实星系数据：
- 12 个类别核心紧凑聚在中央，形成青紫粉色的星云核区
- 外围由 24,000 颗银白星尘铺成椭圆状星盘，另有 6,000 颗中央星云桥粒子（静态缓存，不画轨道线）
- 431 颗可点击知识元恒星叠加在核心/外晕上，近白发光但保留分类色标识
- 每颗恒星仍带完整出处字段；坐标只表示可视化布局，不表示事实关系
输出 data/galaxies.json
"""
import json, math, random, os
from collections import defaultdict

BASE = "D:/知识库/my-agent/04-processing/export-for-github"
D = f"{BASE}/data"
random.seed(20261209)

META = {
    "person":      ("人物", "#a06bff", 78, 3),
    "institution": ("机构", "#5b8cff", 66, 3),
    "publication": ("文献", "#8a6bff", 58, 2),
    "artifact":    ("器物", "#4fc3ff", 46, 3),
    "term":        ("术语", "#38d0ff", 40, 2),
    "place":       ("地点", "#2f9bff", 30, 2),
    "event":       ("事件", "#d26bff", 28, 3),
    "structure":   ("建筑", "#6f7dff", 24, 2),
    "work":        ("作品", "#c06bff", 22, 2),
    "culture":     ("文化", "#b06bff", 20, 2),
    "procedure":   ("工艺", "#5f6bff", 16, 3),
    "species":     ("物种", "#3ddbd9", 3, 2),
}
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

def mix(c1, c2, t):
    """两个 hex 颜色按 t 混合"""
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x*(1-t)+y*t):02x}" for x, y in zip(a, b))

nodes = json.load(open(f"{D}/knowledge-nodes.json", encoding="utf-8"))
by_type = defaultdict(list)
for n in nodes:
    if n["type"] in META: by_type[n["type"]].append(n)

def quality(n):
    s = min(len(n.get("tags") or []), 6)*1.5 + min(len(n.get("summary") or ""),140)/35
    if n.get("en"): s += 2
    vl = n.get("verification_level") or ""
    if vl.startswith("L"):
        try: s += min(int(vl[1:]),6)*0.6
        except Exception: pass
    if n.get("consensus")=="confirmed": s += 2
    try: s += min(int(n.get("source_count") or 1),5)*0.8
    except Exception: pass
    return s

# ---- 精选（子类轮询）----
selected, type_stat = defaultdict(list), {}
for typ,(cn,color,quota,arms) in META.items():
    pool=by_type[typ]; buckets=defaultdict(list)
    for n in pool: buckets[n.get("sub_type") or "未分类"].append(n)
    for sb in buckets: buckets[sb].sort(key=quality,reverse=True)
    picked=[]; keys=sorted(buckets,key=lambda k:-len(buckets[k])); ri=0
    while len(picked)<min(quota,len(pool)):
        added=False
        for sb in keys:
            if len(picked)>=min(quota,len(pool)): break
            if ri<len(buckets[sb]): picked.append(buckets[sb][ri]); added=True
        if not added: break
        ri+=1
    selected[typ]=picked
    type_stat[typ]={"zh":cn,"color":color,"arms":arms,"total_in_kb":len(pool),
                    "picked":len(picked),"sub_types":len(buckets)}

# ---- 十二个类别核心：紧凑聚在中央，像星系核区的彩色星云 ----
W,H=1800,1150
cx,cy=W/2,H/2
big=["person","institution","publication"]
mid=["artifact","term","place","event"]
small=["structure","work","culture","procedure","species"]
centers={}
for i,t in enumerate(big):
    a=2*math.pi*i/len(big)-math.pi/2+random.uniform(-.08,.08)
    R=118+random.uniform(-12,12)
    centers[t]=(cx+R*math.cos(a)*1.35, cy+R*math.sin(a)*0.82)
for i,t in enumerate(mid):
    a=2*math.pi*i/len(mid)+math.pi/4+random.uniform(-.12,.12)
    R=206+random.uniform(-16,16)
    centers[t]=(cx+R*math.cos(a)*1.25, cy+R*math.sin(a)*0.72)
for i,t in enumerate(small):
    a=i*2.399963+random.uniform(-.12,.12)
    R=268+random.uniform(-14,14)
    centers[t]=(cx+R*math.cos(a)*1.18, cy+R*math.sin(a)*0.66)

# ---- 星系参数（统一，星点与尘埃共享）----
galaxies={}
for typ,(ccx,ccy) in centers.items():
    cn,color,quota,arms=META[typ]
    rmax=52+1.75*type_stat[typ]["picked"]
    galaxies[typ]={
        "x":round(ccx,1),"y":round(ccy,1),"zh":cn,"color":color,
        "r":round(rmax,1),"arms":arms,
        "omega":round(random.uniform(0.000035,0.000085),6),
        "tilt":round(random.uniform(0.42,0.88),2),
        "phase":round(random.uniform(0,2*math.pi),3),
        "turns":1.35,
        "picked":type_stat[typ]["picked"],
    }

# ---- 可点击知识元恒星：沿各自类别核心的分布 ----
stars=[]
for typ,picked in selected.items():
    g=galaxies[typ]; ccx,ccy=g["x"],g["y"]; rmax=g["r"]
    cn,color,quota,arms=META[typ]
    subs=defaultdict(list)
    for n in picked: subs[n.get("sub_type") or "未分类"].append(n)
    subkeys=sorted(subs,key=lambda k:-len(subs[k]))
    sub_arm={sb:i%arms for i,sb in enumerate(subkeys)}
    # 越靠外圈的类别核心，恒星越白，中心核心保留一点分类色
    d_core=math.hypot(ccx-cx,ccy-cy)
    white_mix=0.62+0.24*min(1,d_core/300)
    for n in picked:
        sb=n.get("sub_type") or "未分类"
        arm=sub_arm[sb]
        idx=picked.index(n)
        t=(idx+random.uniform(0.05,0.95))/len(picked)
        theta=g["phase"]+2*math.pi*arm/arms + g["turns"]*2*math.pi*t + random.gauss(0,0.060+0.050*t)
        r=rmax*(0.07+0.93*t) + random.gauss(0,rmax*0.020+rmax*0.050*t)
        r=max(4,r)
        stars.append({
            "id":n["id"],"title":n["title"],"en":n.get("en",""),
            "type":typ,"type_cn":cn,"color":color,
            "glow":mix(color,"#ffffff",white_mix),   # 近白发光，面板标识仍用原分类色
            "sub_type":sb,"sub_cn":SUB_CN.get(sb,sb),
            "chapter":n.get("chapter"),"line":n.get("line"),
            "citation":n.get("citation",""),"location":n.get("location",""),
            "summary":n.get("summary",""),"tags":n.get("tags") or [],
            "source_count":n.get("source_count","1"),"verification_level":n.get("verification_level",""),
            "galaxy":typ,"r":round(r,1),"theta":round(theta,3),"arm":arm,
        })

# ---- 中央彩色星云：微小粒子铺出密度雾带，代替粗线条 ----
# 每粒子预存相对团心的 (dx,dy)，渲染时整座核心用同一旋转矩阵变换（刚体旋转，性能高、形态稳定）
CORE="#fffaf0"       # 核球近白
ARM_IN="#ffffff"     # 内侧白
ARM_OUT="#dfe8ff"    # 外侧冷白
arm_dust=[]
for typ,g in galaxies.items():
    color=g["color"]; rmax=g["r"]; arms=g["arms"]
    n_arm=520 if g["picked"]>=28 else 380
    for i in range(n_arm*arms):
        arm=i%arms
        t=random.random()**0.85           # 略偏外侧，臂更舒展
        theta=g["phase"]+2*math.pi*arm/arms+g["turns"]*2*math.pi*t+random.gauss(0,0.060+0.100*t)
        r=rmax*(0.05+0.95*t)+random.gauss(0,rmax*0.020+rmax*0.060*t)
        r=max(3,r)
        dx=r*math.cos(theta); dy=r*math.sin(theta)*g["tilt"]
        base=mix(ARM_IN,ARM_OUT,min(1,t*1.25))
        c=mix(base,color,0.52-0.42*t)     # 内侧带明显分类色，外侧收敛为银白
        a=random.uniform(0.06,0.34)*(1-0.20*t)
        arm_dust.append({"g":typ,"dx":round(dx,1),"dy":round(dy,1),
                         "c":c,"a":round(a,3),"s":random.choice([0.5,0.6,0.7,0.8,1.0])})
    # 核球密集粒子：白底上混入分类色，形成青紫粉的星云核
    for i in range(200):
        r=abs(random.gauss(0,rmax*0.075))
        th=random.uniform(0,2*math.pi)
        dx=r*math.cos(th); dy=r*math.sin(th)*g["tilt"]
        c=mix(CORE,color,random.uniform(0.15,0.65))
        arm_dust.append({"g":typ,"dx":round(dx,1),"dy":round(dy,1),
                         "c":c,"a":round(random.uniform(0.18,0.58),3),
                         "s":random.choice([0.6,0.8,1.0,1.2])})

# ---- 白色外晕：两万多颗银白星尘铺成椭圆星盘（Canvas 中静态缓存） ----
halo_dust=[]
N_HALO=24000
RX,RY=880,560
for i in range(N_HALO):
    rr=math.sqrt(random.random())         # 面积均匀，外圈仍密集
    th=random.uniform(0,2*math.pi)
    x=cx+math.cos(th)*RX*rr+random.gauss(0,8)
    y=cy+math.sin(th)*RY*rr+random.gauss(0,6)
    fade=0.35+0.65*min(1,rr/0.45)         # 中心留给彩色核，外圈更亮
    a=random.uniform(0.06,0.48)*fade
    if random.random()<0.012:             # 少量亮星带十字芒
        c=random.choice(["#ffffff","#fffaf0","#fff4dd"])
        a=min(0.95,a+0.45)
        s=random.choice([1.2,1.4,1.6])
    else:
        c=random.choice(["#ffffff","#f4f7ff","#e8eeff","#fff8ea","#dce6ff"])
        s=random.choice([0.5,0.6,0.7,0.8,1.0])
    halo_dust.append({"x":round(x,1),"y":round(y,1),"c":c,"a":round(a,3),"s":s})

# 中央连续星云桥：把十二个类别核心连成一条横向青紫粉星云带，消解独立圆环感
weights=[type_stat[t]["total_in_kb"] for t in META]
for i in range(6000):
    x=cx+random.gauss(0,240)
    y=cy+random.gauss(0,100)+26*math.sin((x-cx)/140)
    typ=random.choices(list(META),weights=weights,k=1)[0]
    c=mix("#fff8f0",META[typ][1],random.uniform(0.30,0.78))
    falloff=max(0.0,1-abs(y-cy)/230)
    a=random.uniform(0.04,0.16)*falloff
    halo_dust.append({"x":round(x,1),"y":round(y,1),"c":c,"a":round(a,3),
                      "s":random.choice([0.6,0.8,1.0,1.2])})

# ---- 背景深空星尘 ----
dust=[]
for i in range(700):
    dust.append({
        "x":random.uniform(0,W),"y":random.uniform(0,H),
        "r":random.choice([0.4,0.5,0.6,0.7,0.9,1.1]),
        "a":round(random.uniform(0.08,0.42),2),
        "spd":round(random.uniform(0.3,1.2),2),
    })

out={
    "title":"知识星系 · 设计史论知识元图谱",
    "subtitle":"12 类知识核心 · 白色外晕星盘 · 按知识点聚类，不按章节细分",
    "width":W,"height":H,
    "galaxies":galaxies,"stars":stars,"dust":dust,"arm_dust":arm_dust,"halo_dust":halo_dust,
    "type_stat":type_stat,
    "meta":{"total_in_kb":len(nodes),"selected":len(stars),"types":len(META),
            "sub_types_total":len(set(s["sub_type"] for s in stars)),
            "halo_particles":len(halo_dust),
            "note":"12 个类别核心紧凑聚合；白色外晕为可视化背景星盘，不表示事实关系。"},
}
json.dump(out,open(f"{D}/galaxies.json","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print("生成完成:",len(stars),"颗知识星 /",len(META),"座核心 /",len(arm_dust),"彩色星云粒子 /",len(halo_dust),"白色外晕粒子 /",len(dust),"背景星尘")
for t in META:
    g=galaxies[t]
    print(f"  {g['zh']:4s} {g['picked']:3d}星 {g['arms']}臂 r={g['r']} tilt={g['tilt']} omega={g['omega']}")
print("文件",round(os.path.getsize(f"{D}/galaxies.json")/1024,1),"KB")
