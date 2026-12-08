"""手的复权 · 莫里斯与艺术与手工艺运动 — 专题精选（收紧版）
核心圈 = ch10（运动主场）；传播圈 = 跨章明确点名核心专名的卡，每章限量。
所有字段来自 knowledge-nodes.json，不编造。
"""
import json, os
from collections import Counter, defaultdict

D = os.path.dirname(os.path.abspath(__file__)) + '/data'
nodes = json.load(open(f'{D}/knowledge-nodes.json', encoding='utf-8'))
rel = json.load(open(f'{D}/graph-relations.json', encoding='utf-8'))
stats = json.load(open(f'{D}/statistics.json', encoding='utf-8'))
by_id = {n['id']: n for n in nodes}

PALETTE = {
    'person':'#8b5cff','species':'#3ddbd9','institution':'#5b8cff','culture':'#a06bff',
    'place':'#2f9bff','structure':'#6f7dff','artifact':'#4fc3ff','work':'#c06bff',
    'publication':'#8a6bff','term':'#38d0ff','procedure':'#5f6bff','event':'#d26bff',
}
TYPE_CN = {
    'person':'人物','species':'物种','institution':'机构','culture':'文化','place':'地点',
    'structure':'建筑','artifact':'器物','work':'作品','publication':'文献','term':'术语',
    'procedure':'工艺','event':'事件',
}

# 严格专名：只有明确点名这些核心实体才算传播线索，避免"手工艺"这类泛词泛滥
NAMES = ['莫里斯','拉斯金','红屋','菲利普·韦伯','凯尔姆斯科特','拉斐尔前派',
         '艺术与手工艺展览协会','艺术工作者协会','手工艺行会与学校','世纪行会',
         '莫里斯公司','莫里斯-马歇尔','莫里斯商行','威廉·莫里斯有限公司']
CH_CORE = 10
PER_CH_MAX = 4   # 每个传播章最多 4 颗，防止某章爆量

def quality(n):
    s = len(n.get('tags') or [])*2 + min(len(n.get('summary') or ''),120)/30
    if n.get('consensus')=='confirmed': s += 3
    if n['id'] in set(x['id'] for x in rel['nodes']): s += 4
    return s

def named(n):
    t = n['title'] + ' ' + n.get('summary','')
    return any(k in t for k in NAMES)

chosen = set(); reasons = {}
# 核心圈：ch10 全部
for n in nodes:
    if n.get('chapter') == CH_CORE:
        chosen.add(n['id']); reasons[n['id']] = 'core'

# 传播圈：跨章专名命中，每章限量（按质量取前 N）
spread_by_ch = defaultdict(list)
for n in nodes:
    if n.get('chapter') == CH_CORE or n.get('chapter') is None: continue
    if named(n):
        spread_by_ch[n['chapter']].append(n)
for ch, arr in spread_by_ch.items():
    arr.sort(key=quality, reverse=True)
    for n in arr[:PER_CH_MAX]:
        chosen.add(n['id']); reasons[n['id']] = 'spread'

stars = []
for i in chosen:
    n = by_id[i]; t = n.get('type','term')
    stars.append({
        'id': n['id'], 'label': n['title'], 'en': n.get('en',''), 'type': t,
        'type_cn': TYPE_CN.get(t,t), 'color': PALETTE.get(t,'#7c5cff'),
        'chapter': n.get('chapter',0), 'line': n.get('line'),
        'sub_type': n.get('sub_type',''), 'summary': n.get('summary',''),
        'tags': n.get('tags') or [], 'citation': n.get('citation',''),
        'location': n.get('location',''), 'source_count': n.get('source_count','1'),
        'ring': reasons[i],
    })
stars.sort(key=lambda x: (0 if x['ring']=='core' else 1, x['chapter'], x['type'], x['label']))

# 真实关系边：两端都在专题集内、非悬空
sel = set(x['id'] for x in stars)
links = [l for l in rel['links'] if not l.get('dangling')
         and l['source'] in sel and l['target'] in sel]

# 一端在专题集内的关系：把另一端补为语境节点（ring=context），让关系网有内容
extra = {}
for l in rel['links']:
    if l.get('dangling'): continue
    a, b = l['source'], l['target']
    if (a in sel) != (b in sel):
        other = b if a in sel else a
        if other in by_id and other not in extra:
            extra[other] = by_id[other]
for i, n in extra.items():
    t = n.get('type','term')
    stars.append({
        'id': n['id'], 'label': n['title'], 'en': n.get('en',''), 'type': t,
        'type_cn': TYPE_CN.get(t,t), 'color': PALETTE.get(t,'#7c5cff'),
        'chapter': n.get('chapter',0), 'line': n.get('line'),
        'sub_type': n.get('sub_type',''), 'summary': n.get('summary',''),
        'tags': n.get('tags') or [], 'citation': n.get('citation',''),
        'location': n.get('location',''), 'source_count': n.get('source_count','1'),
        'ring': 'context',
    })
sel = set(x['id'] for x in stars)
links = [l for l in rel['links'] if not l.get('dangling')
         and l['source'] in sel and l['target'] in sel]

# 结构边（布局用，非事实关系）：核心圈按章连，传播圈按章连
chapter_members = defaultdict(list)
for s in stars:
    chapter_members[s['chapter']].append(s['id'])
struct_links = []
for ch, ids in chapter_members.items():
    ids = sorted(ids)
    for i,a in enumerate(ids[:-1]):
        struct_links.append({'source':a,'target':ids[i+1],'kind':'layout',
            'relation_source':'layout','relation_type':'同章',
            'note':'同章共现（可视化布局边，非事实关系）'})

chapter_stat = Counter(x['chapter'] for x in stars)
type_stat = Counter(x['type'] for x in stars)
out = {
    'title':'手的复权 · 莫里斯与艺术与手工艺运动',
    'subtitle':'THE MORRIS ATLAS — Arts & Crafts Movement',
    'stars':stars, 'links':links, 'struct_links':struct_links,
    'type_cn':TYPE_CN, 'colors':PALETTE,
    'chapter_stat':dict(sorted(chapter_stat.items())), 'type_stat':dict(type_stat),
    'meta':{
        'topic':'手的复权 · 莫里斯与艺术与手工艺运动',
        'core_count':sum(1 for x in stars if x['ring']=='core'),
        'spread_count':sum(1 for x in stars if x['ring']=='spread'),
        'context_count':sum(1 for x in stars if x['ring']=='context'),
        'curated_stars':len(stars), 'relation_edges':len(links),
        'spread_chapters':sum(1 for c in chapter_stat if c!=CH_CORE),
        'total_knowledge_units':stats['total_nodes'],
        'chapters_with_cards':stats['chapters_with_cards'],
    },
}
json.dump(out, open(f'{D}/atlas.json','w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('专题星', len(stars), '| 核心', out['meta']['core_count'], '| 传播', out['meta']['spread_count'], '| 语境', out['meta']['context_count'])
print('关系边', len(links), '| 传播章数', out['meta']['spread_chapters'])
print('章节分布', dict(sorted(chapter_stat.items())))
