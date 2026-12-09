# -*- coding: utf-8 -*-
"""从 nebula.json 生成报告可插入的蓝黑紫星云 SVG（矢量高清）
  nebula_fig1.svg  十二类知识星云全景（431 星）
  nebula_fig2.svg  人物星云（最大类，78 星，子类凝聚）
  nebula_fig3.svg  十二类规模对比（对数刻度条形）
"""
import json, os, math
from collections import defaultdict

BASE="D:/知识库/my-agent/04-processing/export-for-github"
D=f"{BASE}/data"; FIG=f"{BASE}/figures"
os.makedirs(FIG,exist_ok=True)
d=json.load(open(f"{D}/nebula.json",encoding="utf-8"))
stars=d["stars"]; centers=d["centers"]; ts=d["type_stat"]
FG="#eef1ff"; MUT="#8a93bd"

def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def rgba(h,a):
    n=int(h[1:],16); return f"rgba({n>>16&255},{n>>8&255},{n&255},{a:.3f})"

def head(w,h,title,sub):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
<radialGradient id="bg" cx="50%" cy="46%" r="75%"><stop offset="0%" stop-color="#0d1232"/><stop offset="50%" stop-color="#070a1c"/><stop offset="100%" stop-color="#03040a"/></radialGradient>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs><rect width="{w}" height="{h}" fill="url(#bg)"/>
<text x="44" y="54" font-size="27" font-weight="700" fill="{FG}" font-family="sans-serif">{esc(title)}</text>
<text x="44" y="84" font-size="14" fill="{MUT}" font-family="sans-serif">{esc(sub)}</text>
<line x1="44" y1="100" x2="{w-44}" y2="100" stroke="#2a2f52"/></svg>'''
# 注：head 结尾已闭合，下面用字符串拼接替换掉闭合标签

def begin(w,h,title,sub):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
<radialGradient id="bg" cx="50%" cy="46%" r="75%"><stop offset="0%" stop-color="#0d1232"/><stop offset="50%" stop-color="#070a1c"/><stop offset="100%" stop-color="#03040a"/></radialGradient>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs><rect width="{w}" height="{h}" fill="url(#bg)"/>
<text x="44" y="54" font-size="27" font-weight="700" fill="{FG}" font-family="sans-serif">{esc(title)}</text>
<text x="44" y="84" font-size="14" fill="{MUT}" font-family="sans-serif">{esc(sub)}</text>
<line x1="44" y1="100" x2="{w-44}" y2="100" stroke="#2a2f52"/>
'''

def end(note,h=900):
    return f'<text x="44" y="{h-34}" font-size="12" fill="{MUT}" font-family="sans-serif">{esc(note)}</text></svg>'

def nebula_circle(x,y,r,col):
    s=''
    for k in (3,2,1):
        rr=r*(0.5+k*0.42); a=0.07/k
        s+=f'<circle cx="{x}" cy="{y}" r="{rr:.0f}" fill="{rgba(col,a)}"/>'
    s+=f'<circle cx="{x}" cy="{y}" r="{r*0.14:.0f}" fill="{rgba(col,.5)}" filter="url(#glow)"/>'
    return s

def fig1():
    W,H=1500,960
    s=begin(W,H,"图1　十二类知识星云全景（431 颗精选星）",
      "按知识点大类聚类，不按章节分组；每片星云为一类，团内按子类凝聚。坐标为可视化布局，不表示事实关系。")
    # 缩放映射到画布
    sx=(W-120)/d["width"]; sy=(H-170)/d["height"]; sc=min(sx,sy)
    ox=(W-d["width"]*sc)/2; oy=108+(H-170-d["height"]*sc)/2
    for t,c in centers.items():
        x=ox+c["x"]*sc; y=oy+c["y"]*sc; r=c["r"]*sc
        s+=nebula_circle(x,y,r,c["color"])
        s+=f'<text x="{x:.0f}" y="{y-r-8:.0f}" font-size="13" font-weight="600" fill="{c["color"]}" text-anchor="middle" font-family="sans-serif">{esc(c["zh"])} {ts[t]["picked"]}</text>'
    for st in stars:
        x=ox+st["x"]*sc; y=oy+st["y"]*sc
        r=2.1+min(len(st.get("tags") or []),6)*0.3
        s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{rgba(st["color"],.9)}" filter="url(#glow)"/>'
    s+=end("数据：data/nebula.json　·　12 大类 / 116 子类 / 431 星　·　来自 12,200 条已核验知识元",H)
    open(f"{FIG}/nebula_fig1.svg","w",encoding="utf-8").write(s)

def fig2():
    W,H=1400,900
    s=begin(W,H,"图2　人物星云（最大类：78 颗代表星）",
      "按子类凝聚：学者、艺术家、设计师、赞助人、出版商……每颗星带原文逐字引文与行号。")
    p=[x for x in stars if x["type"]=="person"]
    subs=defaultdict(list)
    for st in p: subs[st["sub_type"]].append(st)
    cx,cy=720,490
    keys=sorted(subs,key=lambda k:-len(subs[k]))
    for j,sb in enumerate(keys):
        a=2*math.pi*j/len(keys)-math.pi/2
        ccx,ccy=cx+260*math.cos(a),cy+250*math.sin(a)
        col=p[0]["color"]
        s+=nebula_circle(ccx,ccy,34+math.sqrt(len(subs[sb]))*9,col)
        s+=f'<text x="{ccx:.0f}" y="{ccy-52:.0f}" font-size="12" fill="{FG}" text-anchor="middle" font-family="sans-serif">{esc(subs[sb][0]["sub_cn"])}·{len(subs[sb])}</text>'
        for k,st in enumerate(subs[sb]):
            b=2*math.pi*k/len(subs[sb])+j*.3
            rr=16+math.sqrt(k)*4
            x=ccx+rr*math.cos(b); y=ccy+rr*math.sin(b)
            s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{rgba(col,.9)}" filter="url(#glow)"/>'
    s+=end("数据：data/nebula.json（type=person）　·　78 星 / 15 子类",H)
    open(f"{FIG}/nebula_fig2.svg","w",encoding="utf-8").write(s)

def fig3():
    W,H=1400,760
    s=begin(W,H,"图3　十二类知识元规模（全库 12,200 条，对数刻度）",
      "人物与机构构成知识主体；工艺（47）与物种（3）稀疏而珍贵。星云精选比例据此加权。")
    items=sorted(ts.items(),key=lambda kv:-kv[1]["total_in_kb"])
    mx=max(v["total_in_kb"] for _,v in items)
    x0=250; barw=880
    for i,(t,v) in enumerate(items):
        y=140+i*46
        val=v["total_in_kb"]
        w=barw*math.log10(1+val)/math.log10(1+mx)
        s+=f'<text x="{x0-14}" y="{y+4}" font-size="14" fill="{FG}" text-anchor="end" font-family="sans-serif">{esc(v["zh"])}</text>'
        s+=f'<rect x="{x0}" y="{y-12}" width="{w:.1f}" height="20" rx="5" fill="{rgba(v["color"],.55)}"/>'
        s+=f'<rect x="{x0}" y="{y-12}" width="{w:.1f}" height="20" rx="5" fill="none" stroke="{rgba(v["color"],.9)}"/>'
        s+=f'<text x="{x0+w+12:.1f}" y="{y+4}" font-size="13" fill="{MUT}" font-family="sans-serif">{val}　（精选 {v["picked"]}）</text>'
    s+=end("数据：data/statistics.json → by_type　·　横轴为对数刻度",H)
    open(f"{FIG}/nebula_fig3.svg","w",encoding="utf-8").write(s)

fig1();fig2();fig3()
for f in sorted(os.listdir(FIG)):
    if f.startswith("nebula_"):
        print(f,round(os.path.getsize(f"{FIG}/{f}")/1024,1),"KB")
