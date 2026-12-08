# -*- coding: utf-8 -*-
"""生成报告可直接插入的三张蓝黑紫高清矢量图（SVG）：
  fig1_atlas.svg     专题星图：核心圈(第10章)居中 + 传播圈环绕，114 颗星
  fig2_relations.svg 全书显式关系网络（198 节点 / 268 边）
  fig3_spread.svg    传播路径：运动中心 → 16 个传播章
只用标准库，无第三方依赖。
"""
import json, math, os
from collections import Counter, defaultdict

OUT = "D:/知识库/my-agent/04-processing/export-for-github"
D = f"{OUT}/data"
FIG = f"{OUT}/figures"
os.makedirs(FIG, exist_ok=True)

BG = "#070912"
FG = "#e8ecff"
MUTED = "#8790b8"
LINE = "#2a2f52"
VIOLET = "#8b5cff"
CYAN = "#38d0ff"
BLUE = "#5b8cff"
COLOR = {"person":"#8b5cff","institution":"#5b8cff","publication":"#8a6bff","artifact":"#4fc3ff",
         "term":"#38d0ff","place":"#2f9bff","event":"#d26bff","structure":"#6f7dff",
         "work":"#c06bff","culture":"#a06bff","procedure":"#5f6bff","species":"#3ddbd9"}
TYPE_CN = {"person":"人物","institution":"机构","publication":"文献","artifact":"器物","term":"术语",
           "place":"地点","event":"事件","structure":"建筑","work":"作品","culture":"文化",
           "procedure":"工艺","species":"物种"}

def esc(s):
    return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def head(w,h,title,sub):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
<radialGradient id="bg" cx="50%" cy="48%" r="72%">
  <stop offset="0%" stop-color="#131a35"/><stop offset="55%" stop-color="#0a0e20"/><stop offset="100%" stop-color="#05060e"/>
</radialGradient>
<filter id="glow" x="-80%" y="-80%" width="260%" height="260%">
  <feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<text x="42" y="52" font-size="26" font-weight="700" fill="{FG}" font-family="sans-serif">{esc(title)}</text>
<text x="42" y="82" font-size="14" fill="{MUTED}" font-family="sans-serif">{esc(sub)}</text>
<line x1="42" y1="98" x2="{w-42}" y2="98" stroke="{LINE}" stroke-width="1"/>
'''

def tail(note):
    return f'<text x="42" y="866" font-size="12" fill="{MUTED}" font-family="sans-serif">{esc(note)}</text></svg>'

def legend(x,y,items,cols=3):
    s='<g font-size="12" font-family="sans-serif">'
    for i,(lab,col) in enumerate(items):
        xx=x+(i%cols)*130; yy=y+(i//cols)*22
        s+=f'<circle cx="{xx}" cy="{yy-4}" r="5" fill="{col}" filter="url(#glow)"/><text x="{xx+11}" y="{yy}" fill="{FG}">{esc(lab)}</text>'
    return s+'</g>'

def glow_circle(x,y,r,col,op=1.0,sw=0):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" opacity="{op:.2f}" '
            f'filter="url(#glow)" stroke="{FG}" stroke-width="{sw}"/>')

def fig1_atlas():
    d=json.load(open(f"{D}/atlas.json",encoding="utf-8"))
    W,H=1400,900
    s=head(W,H,"图1　专题星图：手的复权 · 莫里斯与艺术与手工艺运动",
       "核心圈 = 第10章运动主场；传播圈 = 跨章回响。细线为同章共现布局边（非事实关系）。114 颗星全部来自已核验卡片。")
    core=[x for x in d['stars'] if x.get('ring')=='core']
    spread=[x for x in d['stars'] if x.get('ring')!='core']
    cx,cy=730,490
    pos={}
    # 核心圈：多环密排
    for i,n in enumerate(core):
        ring=0 if i<28 else (1 if i<62 else 2)
        idx=i-(0 if ring==0 else 28 if ring==1 else 62)
        cnt=[28,34,len(core)-62][ring]
        R=[0,78,148][ring]
        if ring==0:
            a=2*math.pi*i/max(1,len(core)-62)*3
            r=18*math.sqrt(i+1)
            pos[n['id']]=(cx+r*math.cos(a),cy+r*math.sin(a))
        else:
            a=2*math.pi*idx/cnt+ring*.28
            pos[n['id']]=(cx+R*math.cos(a),cy+R*math.sin(a))
    # 传播圈：按章成簇，围成外环
    bych=defaultdict(list)
    for n in spread: bych[n['chapter']].append(n)
    chs=sorted(bych)
    M=len(chs)
    for ci,ch in enumerate(chs):
        a=2*math.pi*ci/M-math.pi/2
        ccx,ccy=cx+330*math.cos(a),cy+300*math.sin(a)
        arr=bych[ch]
        for j,n in enumerate(arr):
            b=2*math.pi*j/len(arr)
            rr=20+math.sqrt(len(arr))*7
            pos[n['id']]=(ccx+rr*math.cos(b),ccy+rr*math.sin(b))
        s+=f'<text x="{ccx:.1f}" y="{ccy-34:.1f}" font-size="12" fill="{CYAN}" text-anchor="middle" font-family="sans-serif">第{ch}章</text>'
    # 结构边
    for l in d.get('struct_links',[]):
        p1,p2=pos.get(l['source']),pos.get(l['target'])
        if not p1 or not p2: continue
        s+=f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{VIOLET}" stroke-width="0.6" opacity="0.22"/>'
    for n in d['stars']:
        x,y=pos[n['id']]
        r=3.6+(len(n.get('tags') or []))*0.35
        col=COLOR.get(n['type'],CYAN)
        s+=glow_circle(x,y,r,col,0.95)
    # 中心标注
    s+=f'<circle cx="{cx}" cy="{cy}" r="185" fill="none" stroke="{VIOLET}" stroke-width="1" opacity="0.22"/>'
    s+=f'<text x="{cx}" y="{cy+212}" font-size="13" fill="{FG}" text-anchor="middle" font-family="sans-serif" font-weight="700">运动主场 · 第10章（82 颗）</text>'
    s+=legend(44,140,[(TYPE_CN[t],COLOR[t]) for t in ['person','institution','publication','artifact','term','place']])
    s+=tail("数据：data/atlas.json　·　核心 82 + 传播 32 = 114 颗　·　17 章")
    open(f"{FIG}/fig1_atlas.svg","w",encoding="utf-8").write(s)

def fig2_relations():
    d=json.load(open(f"{D}/atlas-network.json",encoding="utf-8"))
    W,H=1400,900
    s=head(W,H,"图2　全书显式关系网络（局部视图）",
       "仅来自原文显式 relations 的 268 条边，节点 198；按实体类型着色。不含共现推导边，与本专题星图口径严格区分。")
    nodes=d['stars']; edges=d['links']
    clusters={}
    types=Counter(n['type'] for n in nodes)
    for i,(t,_) in enumerate(types.most_common()):
        a=2*math.pi*i/len(types)-math.pi/2
        clusters[t]=(730+310*math.cos(a),480+300*math.sin(a))
    groups=defaultdict(list)
    for n in nodes: groups[n['type']].append(n)
    pos={}
    for t,ns in groups.items():
        ccx,ccy=clusters[t]
        for j,n in enumerate(ns):
            a=2*math.pi*j/len(ns)
            rr=24+math.sqrt(len(ns))*7
            pos[n['id']]=(ccx+rr*math.cos(a),ccy+rr*math.sin(a))
    for e in edges:
        p1,p2=pos.get(e['source']),pos.get(e['target'])
        if not p1 or not p2: continue
        s+=f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{BLUE}" stroke-width="0.9" opacity="0.38"/>'
    for n in nodes:
        x,y=pos[n['id']]
        s+=glow_circle(x,y,4.2,COLOR.get(n['type'],CYAN),0.9)
    s+=legend(44,140,[(TYPE_CN[t],COLOR[t]) for t,_ in types.most_common(9)],cols=3)
    s+=tail("数据：data/atlas-network.json　·　198 节点 / 268 显式边（全书背景）")
    open(f"{FIG}/fig2_relations.svg","w",encoding="utf-8").write(s)

def fig3_spread():
    d=json.load(open(f"{D}/atlas.json",encoding="utf-8"))
    W,H=1400,900
    s=head(W,H,"图3　传播路径：从运动中心到跨章回响",
       "中心为第10章莫里斯主场；外环为出现运动专名回响的章节。连线表示跨章主题关联，非逐字引文关系。")
    spread=[x for x in d['stars'] if x.get('ring')!='core']
    bych=defaultdict(list)
    for n in spread: bych[n['chapter']].append(n)
    chs=sorted(bych)
    cx,cy=730,480
    s+=glow_circle(cx,cy,26,VIOLET,1.0)
    s+=f'<text x="{cx}" y="{cy+50}" font-size="14" fill="{FG}" text-anchor="middle" font-family="sans-serif" font-weight="700">运动主场 · 第10章</text>'
    M=len(chs)
    for ci,ch in enumerate(chs):
        a=2*math.pi*ci/M-math.pi/2
        R=300
        x,y=cx+R*math.cos(a),cy+R*math.sin(a)
        cnt=len(bych[ch])
        s+=f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{CYAN}" stroke-width="{0.8+cnt*0.12:.2f}" opacity="0.45"/>'
        s+=glow_circle(x,y,8+math.sqrt(cnt)*2.2,BLUE,0.95)
        lab=f'第{ch}章 · {cnt}颗'
        dx=14 if x>=cx else -14-len(lab)*8
        s+=f'<text x="{x+dx:.1f}" y="{y+4:.1f}" font-size="12" fill="{FG}" font-family="sans-serif">{esc(lab)}</text>'
    s+=f'<circle cx="{cx}" cy="{cy}" r="150" fill="none" stroke="{VIOLET}" stroke-width="1" opacity="0.2"/>'
    s+=legend(44,140,[("运动主场",VIOLET),("跨章传播",BLUE),("主题关联线",CYAN)],cols=1)
    s+=tail("数据：data/atlas.json（ring=spread）　·　16 个传播章节 · 32 颗传播星")
    open(f"{FIG}/fig3_spread.svg","w",encoding="utf-8").write(s)

fig1_atlas(); fig2_relations(); fig3_spread()
for f in sorted(os.listdir(FIG)):
    print(f, round(os.path.getsize(f"{FIG}/{f}")/1024,1), "KB")
