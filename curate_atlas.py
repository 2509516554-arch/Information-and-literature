"""DESIGN ATLAS · 设计史论知识星图 — 精选数据生成
以真实关系网节点为核心，按章节×类型均衡补足到 ~300 颗星。
所有字段来自 knowledge-nodes.json，不编造。
"""
import json, os, math
from collections import Counter, defaultdict

D = os.path.dirname(os.path.abspath(__file__)) + '/data'
nodes = json.load(open(f'{D}/knowledge-nodes.json', encoding='utf-8'))
rel = json.load(open(f'{D}/graph-relations.json', encoding='utf-8'))
stats = json.load(open(f'{D}/statistics.json', encoding='utf-8'))

by_id = {n['id']: n for n in nodes}
rel_ids = set(n['id'] for n in rel['nodes'])

# 蓝黑紫星系色板 — 12 类型，从青蓝到品红的冷色渐变
PALETTE = {
    'person':       '#7c5cff',  # 紫罗兰
    'species':      '#3ddbd9',  # 青
    'institution':  '#5b8cff',  # 蓝
    'culture':      '#a06bff',  # 紫
    'place':        '#2f9bff',  # 亮蓝
    'structure':    '#6f7dff',  # 蓝紫
    'artifact':     '#4fc3ff',  # 天蓝
    'work':         '#c06bff',  # 品紫
    'publication':  '#8a6bff',  # 靛紫
    'term':         '#38d0ff',  # 青蓝
    'procedure':    '#5f6bff',  # 靛蓝
    'event':        '#d26bff',  # 品红紫
}
TYPE_CN = {
    'person': '人物', 'species': '物种', 'institution': '机构', 'culture': '文化',
    'place': '地点', 'structure': '建筑', 'artifact': '器物', 'work': '作品',
    'publication': '文献', 'term': '术语', 'procedure': '工艺', 'event': '事件',
}

TARGET = 333

def quality(n):
    """代表星打分：标签多、摘要长、已确认、跨章来源多、有关系者优先。"""
    s = 0
    s += min(len(n.get('tags') or []), 5) * 2
    s += min(len(n.get('summary') or ''), 120) / 30
    if n.get('consensus') == 'confirmed': s += 3
    if n.get('verification_level', '').startswith('L') and n.get('verification_level', '') >= 'L5': s += 2
    if n['id'] in rel_ids: s += 4  # 有真实关系的星优先入选
    try: s += min(int(n.get('source_count') or 1), 4) * 1.5
    except Exception: pass
    return s

# 按章分组，每章均衡配额（约 9 颗），均匀铺满 37 章
chapters = sorted(set(n['chapter'] for n in nodes if n.get('chapter')))
by_chapter = defaultdict(list)
for n in nodes:
    if n.get('chapter'):
        by_chapter[n['chapter']].append(n)

per_chapter = TARGET // len(chapters)  # 9
chosen = set()
types = list(TYPE_CN.keys())
for ch in chapters:
    # 章内按类型分桶，每个类型内按质量排序，然后轮转取，保证类型多样
    buckets = defaultdict(list)
    for n in by_chapter[ch]:
        buckets[n.get('type', 'term')].append(n)
    for t in buckets:
        buckets[t].sort(key=quality, reverse=True)
    order = [t for t in types if t in buckets]
    picked = []
    while len(picked) < per_chapter:
        added = False
        for t in order:
            if len(picked) >= per_chapter: break
            if buckets[t]:
                picked.append(buckets[t].pop(0))
                added = True
        if not added: break
    for n in picked:
        chosen.add(n['id'])

# 若因某些章节点不足而未达标，按质量从剩余节点补足
if len(chosen) < TARGET:
    rest = [n for n in nodes if n['id'] not in chosen]
    rest.sort(key=quality, reverse=True)
    for n in rest[:TARGET - len(chosen)]:
        chosen.add(n['id'])

# 生成精选星数据
stars = []
for i in chosen:
    n = by_id[i]
    t = n.get('type', 'term')
    stars.append({
        'id': n['id'],
        'label': n['title'],
        'en': n.get('en', ''),
        'type': t,
        'type_cn': TYPE_CN.get(t, t),
        'color': PALETTE.get(t, '#7c5cff'),
        'chapter': n.get('chapter', 0),
        'line': n.get('line'),
        'sub_type': n.get('sub_type', ''),
        'summary': n.get('summary', ''),
        'tags': n.get('tags') or [],
        'citation': n.get('citation', ''),
        'location': n.get('location', ''),
        'source_count': n.get('source_count', '1'),
        'in_relations': i in rel_ids,
    })
stars.sort(key=lambda x: (x['chapter'], x['type'], x['label']))

# 真实关系边：两端都在精选集内、非悬空
sel = set(x['id'] for x in stars)
links = []
for l in rel['links']:
    if l.get('dangling'): continue
    if l['source'] in sel and l['target'] in sel:
        links.append(l)

# 同章共现结构边（明确标注为可视化布局边，非事实关系），让每章星系成团
chapter_members = defaultdict(list)
for s in stars:
    chapter_members[s['chapter']].append(s['id'])
struct_links = []
for ch, ids in chapter_members.items():
    ids = sorted(ids)
    for i, a in enumerate(ids[:-1]):
        struct_links.append({'source': a, 'target': ids[i+1], 'relation_source': 'layout',
                             'relation_type': '同章', 'note': '同章共现（可视化布局边，非事实关系）'})

# 完整关系网（198 节点 / 268 边）另存，供"关系网络"视图使用
network_stars = []
for n in rel['nodes']:
    t = n.get('type', 'term')
    network_stars.append({
        'id': n['id'], 'label': n['label'], 'type': t,
        'type_cn': TYPE_CN.get(t, t), 'color': PALETTE.get(t, '#7c5cff'),
        'chapter': n.get('chapter', 0), 'summary': n.get('summary', ''),
        'citation': n.get('citation', ''), 'line': n.get('line'),
        'sub_type': n.get('sub_type', ''),
    })
net_links = [l for l in rel['links'] if not l.get('dangling')]
network = {'stars': network_stars, 'links': net_links, 'type_cn': TYPE_CN, 'colors': PALETTE}
json.dump(network, open(f'{D}/atlas-network.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# 章节星系统计
chapter_stat = Counter(x['chapter'] for x in stars)
type_stat = Counter(x['type'] for x in stars)

out = {
    'title': 'DESIGN ATLAS · 设计史论知识星图',
    'stars': stars,
    'links': links,
    'struct_links': struct_links,
    'type_cn': TYPE_CN,
    'colors': PALETTE,
    'chapter_stat': dict(sorted(chapter_stat.items())),
    'type_stat': dict(type_stat),
    'meta': {
        'total_knowledge_units': stats['total_nodes'],
        'curated_stars': len(stars),
        'relation_edges': len(links),
        'chapters': stats['chapters_with_cards'],
        'types': len(stats['by_type']),
    },
}
json.dump(out, open(f'{D}/atlas.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
size = os.path.getsize(f'{D}/atlas.json') / 1024
print(f'精选星 {len(stars)} | 关系边 {len(links)} | 章节 {len(chapter_stat)} | 类型 {len(type_stat)} | {size:.0f}KB')
print('章节分布', dict(sorted(chapter_stat.items())))
print('类型分布', dict(type_stat))
