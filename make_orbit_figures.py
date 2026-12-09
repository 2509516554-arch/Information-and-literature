# -*- coding: utf-8 -*-
"""从 orbits.json 生成 3D 轨道知识球 SVG 插图
  galaxy_fig1.svg  十二类知识球轨道全景（431 细点）
  galaxy_fig2.svg  中央绿青线框球与内圈知识球特写
  galaxy_fig3.svg  沿用十二类规模对比图
"""
import json, math, os
BASE="D:/知识库/my-agent/04-processing/export-for-github"
D=f"{BASE}/data"; FIG=f"{BASE}/figures"
d=json.load(open(f"{D}/orbits.json",encoding="utf-8"))
orbits=d["orbits"]; stars=d["stars"]; filler=d["filler"]; dust=d["dust"]
FG="#eef1ff"; MUT="#8a93bd"
YAW,PITCH=0.0,0.22

def esc(s):return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def rgb(h):
    n=int(h[1:],16);return (n>>16&255,n>>8&255,n&255)
def rgba(h,a):
    r,g,b=rgb(h);return f"rgba({r},{g},{b},{max(0,min(1,a)):.3f})"
def begin(w,h,title,sub):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs><radialGradient id="bg" cx="50%" cy="45%" r="80%"><stop offset="0%" stop-color="#06121a"/><stop offset="55%" stop-color="#020810"/><stop offset="100%" stop-color="#000205"/></radialGradient></defs>
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<text x="44" y="54" font-size="27" font-weight="700" fill="{FG}" font-family="sans-serif">{esc(title)}</text>
<text x="44" y="84" font-size="14" fill="{MUT}" font-family="sans-serif">{esc(sub)}</text>
<line x1="44" y1="100" x2="{w-44}" y2="100" stroke="#263b46"/>
'''
def end(note,h):
    return f'<text x="44" y="{h-28}" font-size="12" fill="{MUT}" font-family="sans-serif">{esc(note)}</text></svg>'

class Proj:
    def __init__(self,w,h,scale):
        self.w=w;self.h=h;self.scale=scale
    def __call__(self,p):
        x=p["x"]*math.cos(YAW)+p["z"]*math.sin(YAW)
        z=-p["x"]*math.sin(YAW)+p["z"]*math.cos(YAW)
        y=p["y"]*math.cos(PITCH)-z*math.sin(PITCH)
        z=p["y"]*math.sin(PITCH)+z*math.cos(PITCH)
        k=1500/(1500+z*0.9)
        return {"x":self.w/2+x*k*self.scale,"y":self.h/2+y*k*self.scale,"z":z,"k":k}

def orbit_point(o,a):
    x=o["radius"]*math.cos(a);yy=o["radius"]*math.sin(a)
    y=yy*math.cos(o["inc"]);z=yy*math.sin(o["inc"])
    cn=math.cos(o["node"]);sn=math.sin(o["node"])
    return {"x":x*cn+z*sn,"y":y,"z":-x*sn+z*cn}

def draw_dust(pr):
    out=[]
    for p in dust:
        q=pr(p);a=p["a"]*(0.9 if q["k"]>1 else 0.6)
        out.append(f'<rect x="{q["x"]:.1f}" y="{q["y"]:.1f}" width="{max(0.5,p["s"]):.1f}" height="{max(0.5,p["s"]):.1f}" fill="{p["c"]}" opacity="{a:.3f}"/>')
    return ''.join(out)

def draw_rings(pr,keys=None):
    out=[]
    for typ,o in orbits.items():
        if keys and typ not in keys:continue
        pts=[pr(orbit_point(o,2*math.pi*i/150)) for i in range(151)]
        for a,b in zip(pts,pts[1:]):
            dep=(a["z"]+b["z"])/2
            op=0.055*(0.42 if dep>0 else 1)
            out.append(f'<line x1="{a["x"]:.1f}" y1="{a["y"]:.1f}" x2="{b["x"]:.1f}" y2="{b["y"]:.1f}" stroke="#8fb6c4" opacity="{op:.3f}"/>')
    return ''.join(out)

def draw_center(pr):
    p=pr({"x":0,"y":0,"z":0});r=d["center"]["r"]*p["k"]*pr.scale
    out=[f'<circle cx="{p["x"]:.1f}" cy="{p["y"]:.1f}" r="{r*1.8:.1f}" fill="{rgba(d["center"]["color"],0.05)}"/>',
         f'<circle cx="{p["x"]:.1f}" cy="{p["y"]:.1f}" r="{r:.1f}" fill="rgba(20,92,74,0.55)" stroke="{rgba(d["center"]["color"],0.35)}"/>']
    for lat in [-60,-30,0,30,60]:
        la=math.radians(lat);rr=d["center"]["r"]*math.cos(la);yy=d["center"]["r"]*math.sin(la)
        pts=[pr({"x":rr*math.cos(2*math.pi*i/96),"y":yy,"z":rr*math.sin(2*math.pi*i/96)}) for i in range(97)]
        out.append('<polyline points="'+' '.join(f'{q["x"]:.1f},{q["y"]:.1f}' for q in pts)+'" fill="none" stroke="rgba(120,255,205,0.10)"/>')
    for lon in range(0,180,30):
        lo=math.radians(lon)
        pts=[]
        for i in range(73):
            la=-math.pi/2+math.pi*i/72
            pts.append(pr({"x":d["center"]["r"]*math.cos(la)*math.cos(lo),"y":d["center"]["r"]*math.sin(la),"z":d["center"]["r"]*math.cos(la)*math.sin(lo)}))
        out.append('<polyline points="'+' '.join(f'{q["x"]:.1f},{q["y"]:.1f}' for q in pts)+'" fill="none" stroke="rgba(120,255,205,0.06)"/>')
    for lat in range(-75,76,15):
        la=math.radians(lat)
        for lon in range(0,360,8):
            lo=math.radians(lon)
            q=pr({"x":d["center"]["r"]*math.cos(la)*math.cos(lo),"y":d["center"]["r"]*math.sin(la),"z":d["center"]["r"]*math.cos(la)*math.sin(lo)})
            op=0.36 if q["z"]<0 else 0.16
            out.append(f'<rect x="{q["x"]:.1f}" y="{q["y"]:.1f}" width="0.7" height="0.7" fill="rgba(150,255,215,{op:.2f})"/>')
    out.append(f'<text x="{p["x"]:.0f}" y="{p["y"]+r+16:.0f}" font-size="10" fill="rgba(150,255,215,0.42)" text-anchor="middle" font-family="sans-serif">知识宇宙</text>')
    return ''.join(out)

def draw_spheres(pr,keys=None,labels=True):
    items=[]
    for typ,o in orbits.items():
        if keys and typ not in keys:continue
        cen=orbit_point(o,o["phase"])
        # 完整旋转后的 z 用于遮挡排序
        zrot=(-cen["x"]*math.sin(YAW)+cen["z"]*math.cos(YAW))*math.cos(PITCH)+cen["y"]*math.sin(PITCH)
        items.append((zrot,o,cen))
    items.sort(key=lambda x:-x[0])
    out=[]
    for _,o,cen in items:
        p=pr(cen);r=o["size"]*p["k"]*pr.scale
        out.append(f'<circle cx="{p["x"]:.1f}" cy="{p["y"]:.1f}" r="{r:.1f}" fill="rgba(10,25,42,0.88)" stroke="{rgba(o["color"],0.34)}"/>')
        for q0 in filler.get(o["type"],[]):
            q=pr({"x":cen["x"]+q0["lx"],"y":cen["y"]+q0["ly"],"z":cen["z"]+q0["lz"]})
            a=q0["a"]*(0.85 if q["z"]<0 else 0.35)
            out.append(f'<rect x="{q["x"]:.1f}" y="{q["y"]:.1f}" width="0.7" height="0.7" fill="{rgba(q0["c"],a)}"/>')
        for s in stars:
            if s["type"]!=o["type"]:continue
            q=pr({"x":cen["x"]+s["lx"],"y":cen["y"]+s["ly"],"z":cen["z"]+s["lz"]})
            a=0.95 if q["z"]<0 else 0.48
            out.append(f'<rect x="{q["x"]:.1f}" y="{q["y"]:.1f}" width="0.9" height="0.9" fill="{rgba(s["tone"],a)}"/>')
        if labels:
            out.append(f'<text x="{p["x"]:.0f}" y="{p["y"]-r-7:.0f}" font-size="10" fill="rgba(214,228,255,0.62)" text-anchor="middle" font-family="sans-serif">{esc(o["zh"])} {o["picked"]}</text>')
    return ''.join(out)

def fig1():
    W,H=1500,860
    pr=Proj(W,H,min((W-100)/980,(H-140)/600))
    s=begin(W,H,"图1　十二类知识球轨道全景（431 颗细点）",
      "中央绿青线框球为知识宇宙，十二类知识球沿细轨道悬挂旋绕；坐标为可视化布局，不表示事实关系。")
    s+=draw_dust(pr)+draw_rings(pr)+draw_center(pr)+draw_spheres(pr)
    s+=end(f'数据：data/orbits.json　·　12 知识球 / {d["meta"]["sub_types_total"]} 子类 / 431 细点 / 2484 球面填充点',H)
    open(f"{FIG}/galaxy_fig1.svg","w",encoding="utf-8").write(s)

def fig2():
    W,H=1200,760
    pr=Proj(W,H,min((W-120)/560,(H-180)/380))
    keys=["species","procedure","culture","work","structure","event"]
    s=begin(W,H,"图2　中央知识球与内圈知识球特写",
      "绿青线框球由细密点阵构成；内圈小类靠近中心，轨道线保持极淡，不让线条抢走知识细点。")
    s+=draw_dust(pr)+draw_rings(pr,keys)+draw_center(pr)+draw_spheres(pr,keys)
    s+=end('数据：data/orbits.json（内圈 6 类）　·　轨道仅供布局示意，不表示事实关系',H)
    open(f"{FIG}/galaxy_fig2.svg","w",encoding="utf-8").write(s)

fig1();fig2()
for f in ["galaxy_fig1.svg","galaxy_fig2.svg"]:
    print(f,round(os.path.getsize(f"{FIG}/{f}")/1024,1),"KB")
