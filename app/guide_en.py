#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""英文版 How to Read (由 guide_v19.py 改)。三栏位置不变; 文字取自 copy_2027_en.md;
「一格」改用新日格 E (cell_e)。英文说明较长, 一律按栏宽自动折行。"""
import subprocess, os, re
import cell_svg as C
import cell_e as CE
from cell_svg import _t, NUM, SANS, SERIF
from icons import icon, ORDER
from en_copy import E
from topbar_en import topbar_en
import header2 as H2
from PIL import ImageFont
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, RED_PALE, GOLD, GOLD_L = '#C0392B', '#F4D9D3', '#8A6A22', '#B39552'
EN = "Inter, 'Noto Sans CJK SC'"
_IR = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 200)
o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=EN, ls=0.0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
def R_(x, y, w, h, fill=None, stroke=None): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="0.5"' if stroke else '') + '/>')
def L(x, y, w): R_(x, y, w, 0.5, INK)
def H(x, y, t, w): T(x, y, t, 11, INK, 700); L(x, y + 6, w)
def para(x, y, text, width, size=8.5, fill=GRAY, lead=11.5):
    """自动折行段落, 返回下一行基线"""
    words, cur, lines = text.split(' '), '', []
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if _IR.getlength(t) / 200 * size > width and cur: lines.append(cur); cur = w_
        else: cur = t
    lines.append(cur)
    for i, ln in enumerate(lines): T(x, y + i * lead, ln, size, fill)
    return y + len(lines) * lead
def rich(x, y, parts, size=8.5):
    sp = ''.join(f'<tspan fill="{c}" font-weight="{w}">{t}</tspan>' for t, c, w in parts)
    o.append(f'<text x="{x}" y="{y}" font-family="{EN}" font-size="{size}">{sp}</text>')

o.append(topbar_en())
T(30, 74, E('U.G1.TITLE'), 30, INK, 700, ls=-0.5)
tw = _IR.getlength(E('U.G1.TITLE')) / 200 * 30 * 1.06
T(30 + tw + 22, 73, E('U.G1.SUB'), 9.5, GRAY)
o.append(f'<rect x="30" y="88" width="782" height="0.5" fill="{HAIR}"/>')

# ---- 栏 1: 一格 (新日格) ----
X1, W1 = 30, 240
H(X1, 116, E('U.G1.CELL'), W1)
s = 2.35; cx, cy = X1, 152
d = dict(day=18, jx='成', tier='吉', hard=[], marks=[('冲申', 'bad'), ('合亥', 'good')], lun='十一', lun_hl=None,
         gz='丁酉', seals=[('天', False)])
o.append(CE.cell_e(cx, cy, s, d))
def lead(x1, y1, x2, y2): o.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{RED}" stroke-width="0.4" fill="none"/><circle cx="{x1}" cy="{y1}" r="1.5" fill="{RED}"/>')
for ux, uy, lab in ((5, 6, 'Pillar'), (67, 8, 'Rating')):                                     # 上方
    px, py = cx + ux * s, cy + uy * s; lead(px, py, px, cy - 8); T(px, cy - 12, lab, 8.5, INK, 400, 'middle')
RX = cx + 76 * s + 8
for ux, uy, lab in ((13, 33, 'Clash / Combine'), (50, 46, '3 Victory'), (69, 64.5, 'Lunar')):     # 右侧
    px, py = cx + ux * s, cy + uy * s; lead(px, py, RX, py); T(RX + 4, py + 3, lab, 8.5)
for ux, lab, an in ((7, 'Day Officer', 'start'), (64, 'Date', 'middle')):                         # 下方
    px, py = cx + ux * s, cy + 86 * s - 3; lead(px, py, px, cy + 90 * s + 8); T(px - (4 if an == 'start' else 0), cy + 90 * s + 19, lab, 8.5, INK, 400, an)
para(X1, 410, E('U.G1.CELLNOTE'), W1)

# ---- 栏 2: 吉凶 · 建除 · 冲合 · 三胜 ----
X2, W2 = 300, 240
DX = X2 + 96; DW = X2 + W2 - DX                                   # 说明栏
H(X2, 116, E('U.G1.RATING'), W2)
y = 140
def row(y, mark, label, desc):
    mark(y); T(X2 + 20, y, label, 9, INK, 700); return max(para(DX, y, desc, DW), y + 14) + 7
g, gd = E('U.G1.GREAT').split(' · ', 1)
y = row(y, lambda y: (R_(X2, y - 10, 13, 13, RED), T(X2 + 6.5, y + 0.2, '吉', 9, '#FFFFFF', 700, 'middle', SANS)), g, gd)
g, gd = E('U.G1.GOOD').split(' · ', 1)
y = row(y, lambda y: (R_(X2, y - 10, 13, 13, RED_PALE), T(X2 + 6.5, y + 0.2, '吉', 9, RED, 700, 'middle', SANS)), g, gd)
g, gd = E('U.G1.AVOID').split(' · ', 1)
y = row(y, lambda y: T(X2 + 6.5, y + 1, '×', 13, INK, 700, 'middle', NUM), g, gd) + 6
lab, rest = E('U.G1.OFF').split(' · ', 1)
T(X2, y, lab, 9, INK, 700)
good, bad = rest.split(' · ')
rich(DX, y, [(' '.join(good.split(' ')[0]), RED, 400), ('  ' + ' '.join(good.split(' ')[1:]), GRAY, 400)]); y += 14
rich(DX, y, [(' '.join(bad.split(' ')[0]), INK, 400), ('  ' + ' '.join(bad.split(' ')[1:]), GRAY, 400)]); y += 20
lab, rest = E('U.G1.REL').split(' · ', 1)
T(X2, y, lab, 9, INK, 700)
chars, note = rest.split(' — ', 1)
rich(DX, y, [('冲 害', '#7D786F', 400), ('  合', GOLD_L, 400), ('  伏', '#B5B0A6', 400)])
y = para(DX, y + 12, note, DW) + 18
H(X2, y, E('E.SANSHENG'), W2); y += 26
y = row(y, lambda y: R_(X2, y - 10, 13, 13, C.TINT_A, HAIR), E('E.SANSHENG').replace(' Days', ''), E('G1.SANSHENG'))
y = row(y, lambda y: R_(X2, y - 10, 13, 13, C.FILL_S), 'Peak', E('G1.PEAK')) + 4
for ch, dn, key in (('符', E('E.DAY1'), 'G1.FU'), ('天', E('E.DAY2'), 'G1.TIAN'), ('生', E('E.DAY3'), 'G1.SHENG')):
    title, theme = E(key).split(' · ', 1)
    R_(X2, y - 10, 13, 13, C.TINT_A); T(X2 + 6.5, y + 0.2, ch, 9, GOLD, 700, 'middle', SERIF)
    T(X2 + 20, y, title, 9, INK, 700); T(X2 + 20, y + 10.5, dn.upper(), 6, SOFT, 600, ls=0.6)   # 日名: 小字副标
    y = max(para(DX, y, theme, DW), y + 16) + 6

# ---- 栏 3: 吉时 / 宜忌 / 方位 ----
X3, W3 = 570, 242
H(X3, 116, E('U.G1.HOURS'), W3)
y = 140
def _gx(k):                       # 「Green Dragon Returns (返首) · pursue, launch, interview」→ 全称, 用途
    full, use = E(k).split(' · ', 1); return re.sub(r'\s*\(.*?\)', '', full).strip(), use.strip().replace(', ', ' · ')
for gch, (full, use) in (('返首', _gx('G1.FANSHOU')), ('跌穴', _gx('G1.DIXUE')), ('守门', _gx('G1.SHOUMEN'))):
    o.append(f'<rect x="{X3 - 2}" y="{y - 8.8}" width="22" height="12.2" fill="{C.TINT_A}" stroke="{GOLD_L}" stroke-width="0.5"/>')
    T(X3, y, gch, 9, GOLD, 700, fam=SANS)
    T(X3 + 28, y, full, 9, INK, 700); T(X3 + 28, y + 11.5, use, 8.5, GRAY); y += 28
y = para(X3, y + 2, E('G1.BEIKAO'), W3, fill=INK)
y = para(X3, y + 2, E('U.G1.HOURNOTE'), W3) + 18
H(X3, y, E('U.G1.YIJI'), W3); y += 24
acts = E('U.G1.ACTS').split(' · ')
for i, n in enumerate(ORDER):
    xx = X3 + (i % 2) * 120; yy = y + (i // 2) * 22
    o.append(icon(n, xx, yy - 9, 11, RED if i % 2 == 0 else INK)); T(xx + 18, yy, acts[i], 9, INK)
y = para(X3, y + 4 * 22 - 2, E('G1.YIJI'), W3) + 16
H(X3, y, E('U.G1.DIRBOX'), W3); y += 24
parts = []
for seg, col, w in zip(E('U.G1.DIRNOTE').split(' · '), (INK, GOLD, INK), (700, 400, 400)):
    a, b = seg.split(' = ')
    parts += [(a, col, w), (' = ' + b + '   ', GRAY, 400)]
if y < 560: rich(X3, y, parts)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="842pt" height="595pt" viewBox="0 0 842 595">'
       f'<rect width="842" height="595" fill="{PAPER}"/>' + ''.join(o) + '</svg>')
os.makedirs('pages_en', exist_ok=True); os.makedirs('prev_en', exist_ok=True)
open('pages_en/00_guide.html', 'w', encoding='utf-8').write(
    f'<!doctype html><meta charset="utf-8"><style>@page{{size:842pt 595pt;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>{svg}')
import out as _OUT; _OUT.emit('pages_en/00_guide.html', 'prev_en/00_guide')
print('ok', y)
