#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""英文版 3 Victory Method (由 guide2_v19.py 改): 三胜心法 (项目文档 B 节, 书面语定稿)。版式沿用指南页: 页眉 + 三栏。"""
import subprocess, os
import cell_svg as C
from cell_svg import _t, NUM, SANS, SERIF
from PIL import ImageFont
from en_copy import E
CP = E
EN = "Inter, 'Noto Sans CJK SC'"
from topbar_en import topbar_en
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, GOLD = '#C0392B', '#8A6A22'
o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=EN, ls=0.0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
def R_(x, y, w, h, fill=None, stroke=None): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="0.5"' if stroke else '') + '/>')
def H(x, y, t, w): T(x, y, t, 11, INK, 700); R_(x, y + 6, w, 0.5, INK)
_RF = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 200)
def para(x, y, text, w, size=8.5, lead=12, fill=GRAY):
    cur = ''
    for wd in text.split(' '):
        t = (cur + ' ' + wd).strip()
        if _RF.getlength(t) / 200 * size > w and cur: T(x, y, cur, size, fill); y += lead; cur = wd
        else: cur = t
    if cur: T(x, y, cur, size, fill); y += lead
    return y
def seal(x, y, ch): R_(x, y - 10, 13, 13, C.TINT_A); T(x + 6.5, y + 0.2, ch, 9, GOLD, 700, 'middle', SERIF)

o.append(topbar_en())
T(30, 74, E('U.G2.TITLE'), 30, INK, 700, ls=-0.5)
T(30 + _RF.getlength(E('U.G2.TITLE')) / 200 * 30 * 1.06 + 22, 73, E('U.G2.SUB'), 9.5, GRAY)
o.append(f'<rect x="30" y="88" width="782" height="0.5" fill="{HAIR}"/>')
W = 236
# ---- 栏 1 ----
X1 = 30
H(X1, 116, E('U.G2.H1'), W)
y = para(X1, 138, CP('G2.01'), W)
H(X1, y + 16, E('U.G2.H2'), W); y += 42
for ch, nm, body in (('符', E('U.G2.F1'), CP('G2.02')),
                     ('天', E('U.G2.F2'), CP('G2.03')),
                     ('生', E('U.G2.F3'), CP('G2.04'))):
    seal(X1, y, ch); T(X1 + 20, y, nm, 9, INK, 700)
    y = para(X1 + 20, y + 14, body, W - 20) + 7
y = para(X1, y + 2, CP('G2.05'), W, fill=INK)
# ---- 栏 2 ----
X2 = 300
H(X2, 116, E('U.G2.H3'), W)
y = para(X2, 138, CP('G2.06'), W)
y = para(X2, y + 6, CP('G2.07'), W, fill=INK)
y = para(X2, y + 6, CP('G2.08'), W)
H(X2, y + 16, E('U.G2.H4'), W); y += 42
R_(X2, y - 10, 13, 13, C.FILL_S); T(X2 + 20, y, 'Peak Day', 9, INK, 700)
y = para(X2 + 20, y + 14, CP('G2.09'), W - 20) + 7
T(X2 + 6.5, y + 1, '×', 13, INK, 700, 'middle', NUM); T(X2 + 20, y, 'Clash Day', 9, INK, 700)
y = para(X2 + 20, y + 14, CP('G2.10'), W - 20)
# ---- 栏 3 ----
X3 = 570; W3 = 242
H(X3, 116, E('U.G2.H5'), W3)
y = 140
for ch, key, title in (('符', 'G2.11', E('E.SAN1')), ('天', 'G2.12', E('E.SAN2')), ('生', 'G2.13', E('E.SAN3'))):
    head, body = CP(key).split('｜', 1); dn, q = head.split(' · ', 1)
    seal(X3, y, ch); T(X3 + 20, y, title, 10, INK, 700)                       # 主标题: Divine 名称
    T(X3 + W3, y, dn.upper(), 6, SOFT, 600, 'end', ls=0.6)                    # 日名: 右侧小字
    T(X3 + 20, y + 13, q, 8.5, GOLD)
    y = para(X3 + 20, y + 26, body, W3 - 20) + 8
H(X3, y + 10, E('U.G2.H6'), W3); y += 42
_ph = CP('G2.14').split('｜', 1)[0].split(' · ')
for i, (ch, title, dn) in enumerate(zip('符天生', (E('E.SAN1'), E('E.SAN2'), E('E.SAN3')), (E('E.DAY1'), E('E.DAY2'), E('E.DAY3')))):
    xx = X3 + i * 84
    R_(xx, y - 16, 22, 22, C.TINT_A); T(xx + 11, y + 0.5, ch, 15, GOLD, 700, 'middle', SERIF)
    if i < 2: T(xx + 70, y - 2, '→', 10, FAINT, 400, 'middle', NUM)
    T(xx, y + 20, title, 8.5, INK, 700); T(xx, y + 30, dn.upper(), 6, SOFT, 600, ls=0.6)
y = para(X3, y + 48, CP('G2.14').split('｜', 1)[1], W3)

# ---- 下半: 一日之用 (文案稿 六) ----
GY3 = 438
T(30, GY3, CP('G3.HEAD'), 11, INK, 700); R_(30, GY3 + 6, 782, 0.5, INK)
STEP = '1234'
for i in range(4):
    head, body = CP(f'G3.0{i + 1}').split(': ', 1); head = head[0].upper() + head[1:]; body = body[0].upper() + body[1:]
    xx = 30 + i * 196
    T(xx, GY3 + 40, STEP[i], 24, C.FILL_S, 700, fam=NUM)
    T(xx + 30, GY3 + 28, head, 10, INK, 700)
    para(xx + 30, GY3 + 44, body, 156)
ex = CP('G3.EX'); lab, ex = ('e.g.', ex[5:]) if ex.startswith('e.g. ') else ('e.g.', ex); ex = ex[0].upper() + ex[1:]
R_(30, GY3 + 64, 782, 22, C.TINT_A)
T(38, GY3 + 79, lab, 8.5, GOLD, 700); T(62, GY3 + 79, ex, 8.5, INK)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="842pt" height="595pt" viewBox="0 0 842 595">'
       f'<rect width="842" height="595" fill="{PAPER}"/>' + ''.join(o) + '</svg>')
os.makedirs('pages_v19', exist_ok=True); os.makedirs('prev19', exist_ok=True)
open('pages_en/00_guide2.html', 'w', encoding='utf-8').write(
    f'<!doctype html><meta charset="utf-8"><style>@page{{size:842pt 595pt;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>{svg}')
import out as _OUT; _OUT.emit('pages_en/00_guide2.html', 'prev_en/00_guide2')
print('ok')
