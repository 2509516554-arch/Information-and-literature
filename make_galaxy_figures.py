# -*- coding: utf-8 -*-
"""从 galaxies.json 生成写实星系 SVG 报告插图（矢量高清）
  galaxy_fig1.svg  白色外晕下的十二类知识核心全景（431 恒星）
  galaxy_fig2.svg  人物类知识核心特写（78 星 / 3 旋臂）
  galaxy_fig3.svg  十二类规模对比（对数刻度）
"""
import json, os, math
BASE="D:/知识库/my-agent/04-processing/export-for-github"
D=f"{BASE}/data"; FIG=f"{BASE}/figures"
d=json.load(open(f"{D}/galaxies.json",encoding="utf-8"))
stars=d["stars"];galaxies=d["galaxies"];ts=d["type_stat"];arm=d["arm_dust"]
halo=d.get("halo_dust",[])
FG="#eef1ff";MUT="#8a93bd"
def esc(s):return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def begin(w,h,title,sub):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
<radialGradient id="bg" cx="50%" cy="46%" r="78%"><stop offset="0%" stop-color="#050715"/><stop offset="55%" stop-color="#02030b"/><stop offset="100%" stop-color="#000104"/></radialGradient>
<filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs><rect width="{w}" height="{h}" fill="url(#bg)"/>
<text x="44" y="54" font-size="27" font-weight="700" fill="{FG}" font-family="sans-serif">{esc(title)}</text>
<text x="44" y="84" font-size="14" fill="{MUT}" font-family="sans-serif">{esc(sub)}</text>
<line x1="44" y1="100" x2="{w-44}" y2="100" stroke="#2a2f52"/>
'''
def end(note,h):
    return f'<text x="44" y="{h-30}" font-size="12" fill="{MUT}" font-family="sans-serif">{esc(note)}</text></svg>'

def star_xy(p,ox,oy,sc):
    """按静态相位 t=0 计算星点位置（与 Canvas 初始帧一致）"""
    g=galaxies[p['galaxy']]
    dx=p['r']*math.cos(p['theta']);dy=p['r']*math.sin(p['theta'])*g['tilt']
    return ox+(g['x']+dx)*sc, oy+(g['y']+dy)*sc

def halo_group(ox,oy,sc,limit=9000):
    """白色外晕粒子抽样绘制"""
    sel=halo
    if len(sel)>limit:
        step=len(sel)//limit
        sel=[p for i,p in enumerate(sel) if i%step==0]
    out=[]
    for p in sel:
        x=ox+p['x']*sc;y=oy+p['y']*sc
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{p["s"]:.1f}" height="{p["s"]:.1f}" fill="{p["c"]}" opacity="{p["a"]:.3f}"/>')
    return ''.join(out)

def dust_group(ox,oy,sc,gkeys=None,limit=2600):
    """彩色星云粒子按类别过滤绘制；粒子已预存相对团心 dx/dy"""
    sel=[p for p in arm if (gkeys is None or p['g'] in gkeys)]
    if len(sel)>limit:
        step=len(sel)//limit
        sel=[p for i,p in enumerate(sel) if i%step==0]
    out=[]
    for p in sel:
        g=galaxies[p['g']]
        x=ox+(g['x']+p['dx'])*sc;y=oy+(g['y']+p['dy'])*sc
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{p["s"]:.1f}" height="{p["s"]:.1f}" fill="{p["c"]}" opacity="{p["a"]:.3f}"/>')
    return ''.join(out)

def core(x,y,r,tilt,gcolor):
    """小而柔的近白核球，中心略带类别色，不出现突兀大蓝圆"""
    s=''
    for rr,col,op in [(1.0,gcolor,0.08),(0.62,'#fff0d8',0.18),(0.32,'#fff8ec',0.42),(0.13,'#ffffff',0.90)]:
        s+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r*rr:.1f}" ry="{r*rr*tilt:.1f}" fill="{col}" opacity="{op}"/>'
    return s

def fig1():
    W,H=1500,960
    s=begin(W,H,"图1　白色外晕下的十二类知识核心（431 颗恒星）",
      "十二类知识核心聚成中央青紫粉星云，外围银白星尘铺成椭圆星盘；坐标为可视化布局，不表示事实关系。")
    sc=min((W-120)/d["width"],(H-180)/d["height"])
    ox=(W-d["width"]*sc)/2;oy=112+(H-180-d["height"]*sc)/2
    # 银白外晕
    s+=halo_group(ox,oy,sc,limit=9000)
    # 类别核心的极淡弥散外晕
    for t,g in galaxies.items():
        x=ox+g['x']*sc;y=oy+g['y']*sc;r=g['r']*sc
        for k in (2,1):
            rr=r*(0.55+k*0.30)
            s+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rr:.0f}" ry="{rr*g["tilt"]:.0f}" fill="#aab4ff" opacity="{0.011/k:.3f}"/>'
    # 中央彩色星云
    s+=dust_group(ox,oy,sc,limit=5200)
    # 恒星
    for p in stars:
        x,y=star_xy(p,ox,oy,sc)
        r=1.7+min(len(p.get('tags') or []),6)*0.26
        s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{p.get("glow",p["color"])}" opacity=".92" filter="url(#glow)"/>'
    # 核球与标签（只标规模最大的六个核心，避免中央拥挤）
    for t,g in sorted(galaxies.items(),key=lambda kv:-kv[1]['picked'])[:6]:
        x=ox+g['x']*sc;y=oy+g['y']*sc;cr=g['r']*sc*.06
        s+=core(x,y,cr,g['tilt'],g['color'])
        s+=f'<text x="{x:.0f}" y="{y-g["r"]*sc-12:.0f}" font-size="11" font-weight="600" fill="#cdd6ff" opacity=".75" text-anchor="middle" font-family="sans-serif">{esc(g["zh"])} {g["picked"]}</text>'
    # 背景星尘
    for du in d['dust'][::4]:
        x=ox+du['x']*sc;y=oy+du['y']*sc
        s+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{du["r"]:.1f}" fill="#b0c4ff" opacity="{du["a"]:.2f}"/>'
    s+=end(f'数据：data/galaxies.json　·　12 类核心 / {d["meta"]["sub_types_total"]} 子类 / 431 星 / {len(halo)} 白色外晕粒子',H)
    open(f"{FIG}/galaxy_fig1.svg","w",encoding="utf-8").write(s)

def fig2():
    W,H=1400,900
    s=begin(W,H,"图2　人物类知识核心特写（78 颗代表星 · 3 条旋臂）",
      "同一子类的恒星落在相邻旋臂区段，形成可辨识的知识点凝聚。每颗星带原文逐字引文与行号。")
    g=galaxies['person'];ps=[p for p in stars if p['type']=='person']
    sc=min((W-200)/(g['r']*2.5),(H-230)/(g['r']*2.5*g['tilt']))
    gx,gy=g['x'],g['y']
    ox=W/2-gx*sc;oy=H/2+34-gy*sc
    s+=dust_group(ox,oy,sc,gkeys={'person'},limit=3200)
    for p in ps:
        x,y=star_xy(p,ox,oy,sc)
        r=2.0+min(len(p.get('tags') or []),6)*0.30
        s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{p.get("glow",p["color"])}" opacity=".92" filter="url(#glow)"/>'
        if p['r']>g['r']*0.55:
            lab=p['title'][:9]
            s+=f'<text x="{x+5:.1f}" y="{y-4:.1f}" font-size="9" fill="#c8d0ff" font-family="sans-serif">{esc(lab)}</text>'
    s+=core(W/2,H/2+34,g['r']*sc*.06,g['tilt'],g['color'])
    s+=end(f'数据：data/galaxies.json（galaxy=person）　·　78 星 / 3 臂 / 15 子类',H)
    open(f"{FIG}/galaxy_fig2.svg","w",encoding="utf-8").write(s)

def fig3():
    W,H=1400,760
    s=begin(W,H,"图3　十二类知识元规模（全库 12,200 条，对数刻度）",
      "人物与机构构成知识主体；工艺（47）与物种（3）稀疏而珍贵。知识核心规模据此加权。")
    items=sorted(ts.items(),key=lambda kv:-kv[1]["total_in_kb"])
    mx=max(v["total_in_kb"] for _,v in items);x0=250;barw=880
    for i,(t,v) in enumerate(items):
        y=140+i*46;val=v["total_in_kb"]
        w=barw*math.log10(1+val)/math.log10(1+mx)
        s+=f'<text x="{x0-14}" y="{y+4}" font-size="14" fill="{FG}" text-anchor="end" font-family="sans-serif">{esc(v["zh"])}</text>'
        s+=f'<rect x="{x0}" y="{y-12}" width="{w:.1f}" height="20" rx="5" fill="{v["color"]}" opacity=".5"/>'
        s+=f'<rect x="{x0}" y="{y-12}" width="{w:.1f}" height="20" rx="5" fill="none" stroke="{v["color"]}" opacity=".9"/>'
        s+=f'<text x="{x0+w+12:.1f}" y="{y+4}" font-size="13" fill="{MUT}" font-family="sans-serif">{val}　（精选 {v["picked"]}）</text>'
    s+=end("数据：data/statistics.json → by_type　·　横轴为对数刻度",H)
    open(f"{FIG}/galaxy_fig3.svg","w",encoding="utf-8").write(s)

fig1();fig2();fig3()
for f in sorted(os.listdir(FIG)):
    if f.startswith("galaxy_"):print(f,round(os.path.getsize(f"{FIG}/{f}")/1024,1),"KB")
