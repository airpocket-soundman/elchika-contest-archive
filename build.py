#!/usr/bin/env python3
"""Generate index.html and winners pages from data files in ~/workspace/your_files/elchika-awards/"""
import re, html, os

BASE = os.path.expanduser('~/workspace/your_files/elchika-awards')
OUT = os.path.dirname(os.path.abspath(__file__))

# pending related pages (gyotaku not yet taken): contest -> [(label, original url)]
PENDING = {}
for y in (2025, 2024, 2023, 2022):
    PENDING[f'SPRESENSE活用コンテスト {y}'] = [
        ('応募要項', f'https://elchika.com/promotion/spresense{y}/conditions/'),
        ('チュートリアル', f'https://elchika.com/promotion/spresense{y}/library/'),
        ('掲示板', f'https://elchika.com/promotion/spresense{y}/discussion/'),
        ('よくあるご質問', f'https://elchika.com/promotion/spresense{y}/faq/'),
    ]
PENDING['ラズパイIoTコンテスト'] = [
    ('応募要項', 'https://elchika.com/promotion/raspberry2024/conditions/'),
    ('よくあるご質問', 'https://elchika.com/promotion/raspberry2024/faq/'),
]

WINNER_FILES = {
    'SPRESENSE活用コンテスト 2025': 'winners-spresense2025.html',
    'SPRESENSE活用コンテスト 2024': 'winners-spresense2024.html',
    'SPRESENSE活用コンテスト 2023': 'winners-spresense2023.html',
    'SPRESENSE活用コンテスト 2022': 'winners-spresense2022.html',
    'ラズパイIoTコンテスト': 'winners-raspberry2024.html',
    'その他': 'winners-others.html',
}

CSS = """
:root{--card:#1a2233;--text:#e8ecf4;--muted:#9aa7bd;--accent:#ffb454;--line:#2a3550}
*{box-sizing:border-box}body{margin:0;font-family:"Hiragino Sans","Noto Sans JP",sans-serif;background:linear-gradient(160deg,#0f1420,#16203a 60%,#1d2a4a);color:var(--text);min-height:100vh}
header{max-width:960px;margin:0 auto;padding:3rem 1.2rem 1rem}
h1{font-size:1.9rem;margin:0 0 .6rem}h1 .accent{color:var(--accent)}
.lead{color:var(--muted);line-height:1.8;margin:0}
main{max-width:960px;margin:0 auto;padding:1.2rem;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:1rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1.1rem 1.2rem;box-shadow:0 6px 24px rgba(0,0,0,.35)}
.card h2{font-size:1.05rem;margin:0 0 .7rem;color:var(--accent)}
.card ul{list-style:none;margin:0;padding:0}
.card li+li{border-top:1px solid var(--line)}
.card a{display:flex;justify-content:space-between;align-items:center;padding:.55rem .2rem;color:var(--text);text-decoration:none;border-radius:6px}
.card a:hover{background:rgba(255,180,84,.12)}
.arr{color:var(--muted);font-size:.85em}
.pending{color:var(--muted);font-size:.8em;border:1px solid var(--line);border-radius:8px;padding:0 .4em;margin-left:.5em;white-space:nowrap}
footer{max-width:960px;margin:0 auto;padding:1rem 1.2rem 3rem;color:var(--muted);font-size:.9rem;line-height:1.8}
footer a{color:var(--accent)}
@media(prefers-color-scheme:light){:root{--card:#fff;--text:#1c2434;--muted:#5b6a82;--line:#e2e8f2}body{background:linear-gradient(160deg,#f4f6fb,#e8eefb)}.card{box-shadow:0 4px 16px rgba(30,50,90,.08)}}
"""

def page(title, lead, cards, footer=''):
    return (f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body>'
            f'<header><h1>{title}</h1><p class="lead">{lead}</p></header>'
            f'<main>{cards}</main><footer>{footer}</footer></body></html>')

def card(title, items):
    lis = ''.join(items)
    return f'<section class="card"><h2>{html.escape(title)}</h2><ul>{lis}</ul></section>'

def link(label, url, pending=False):
    badge = '<span class="pending">魚拓取得待ち</span>' if pending else '<span class="arr">↗</span>'
    return f'<li><a href="{url}"><span>{html.escape(label)}</span>{badge}</a></li>'

# --- main links ---
src = open(f'{BASE}/gyotaku-links.md').read()
sections, cur = [], None
for line in src.splitlines():
    if line.startswith('## '):
        cur = (line[3:], []); sections.append(cur)
    elif line.startswith('- ') and cur:
        m = re.match(r'- \[(.+)\]\((.+)\)', line)
        if m: cur[1].append((m.group(1), m.group(2)))

cards = ''
for title, links in sections:
    items = [link(t, u) for t, u in links]
    items += [link(t, u, pending=True) for t, u in PENDING.get(title, [])]
    if title in WINNER_FILES:
        items.append(link('受賞作品の魚拓', WINNER_FILES[title]))
    cards += card(title, items)

index = page('elchika <span class="accent">コンテスト魚拓</span>リンク集',
             '2026年12月28日でサービス終了する elchika のコンテストページを、ウェブ魚拓（megalodon.jp）に保存したリンク集です。2026年12月22日取得開始。「魚拓取得待ち」は現在 elchika の元ページへリンクしています（終了後は開けません）。受賞作品の魚拓も順次取得中です。',
             cards,
             '各リンクはウェブ魚拓に保存されたページへ飛びます。')
open(f'{OUT}/index.html', 'w').write(index)

# --- winners ---
wsrc = open(f'{BASE}/gyotaku-winners.md').read()
wsections, cur = [], None
for line in wsrc.splitlines():
    if line.startswith('## '):
        cur = (line[3:], []); wsections.append(cur)
    elif line.startswith('- ') and cur:
        cur[1].append(line[2:])

# group by contest file
groups = {}
for title, items in wsections:
    if '2025' in title: key = 'SPRESENSE活用コンテスト 2025'
    elif '2024' in title: key = 'SPRESENSE活用コンテスト 2024'
    elif '2023' in title: key = 'SPRESENSE活用コンテスト 2023'
    elif '2022' in title: key = 'SPRESENSE活用コンテスト 2022'
    elif 'ラズパイ' in title: key = 'ラズパイIoTコンテスト'
    elif 'AWARD' in title: continue
    else: key = 'その他'
    groups.setdefault(key, []).append((title, items))

for key, fname in WINNER_FILES.items():
    cards = ''
    for title, items in groups.get(key, []):
        lis = []
        for it in items:
            m = re.match(r'(.+?) (https://elchika\.com/\S+) → (https://megalodon\.jp/\S+)', it)
            if m:
                lis.append(link(m.group(1), m.group(3)))
            else:
                m2 = re.match(r'(.+?) (https://elchika\.com/\S+)$', it)
                if m2:
                    lis.append(link(m2.group(1), m2.group(2), pending=True))
        cards += card(title, lis)
    p = page(f'{html.escape(key)} <span class="accent">受賞作品</span>',
             '受賞作品記事のウェブ魚拓リンクです。「魚拓取得待ち」は現在 elchika の元記事へリンクしています。',
             cards,
             '<a href="index.html">← コンテスト魚拓リンク集へ戻る</a>')
    open(f'{OUT}/{fname}', 'w').write(p)

print('built index +', len(WINNER_FILES), 'winner pages')
