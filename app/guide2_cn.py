#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""指南第二页: 三胜心法 (项目文档 B 节, 书面语定稿)。版式沿用指南页: 页眉 + 三栏。"""
import subprocess, os
import cell_svg as C
from cell_svg import _t, NUM, SANS, SERIF
from PIL import ImageFont
from copytext import C as CP
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, GOLD = '#C0392B', '#8A6A22'
o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=SANS, ls=0.0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
def R_(x, y, w, h, fill=None, stroke=None): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="0.5"' if stroke else '') + '/>')
def H(x, y, t, w): T(x, y, t, 11, INK, 700); R_(x, y + 6, w, 0.5, INK)
_RF = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 100, index=2)
def para(x, y, text, w, size=8.5, lead=14, fill=GRAY):
    cur = ''
    for ch in text:
        if _RF.getlength(cur + ch) / 100 * size > w and cur and ch not in '，。；、：）」':
            T(x, y, cur, size, fill); y += lead; cur = ch
        else: cur += ch
    if cur: T(x, y, cur, size, fill); y += lead
    return y
def seal(x, y, ch): R_(x, y - 10, 13, 13, C.TINT_A); T(x + 6.5, y + 0.2, ch, 9, GOLD, 700, 'middle', SERIF)

from topbar import topbar
o.append(topbar())
T(30, 74, '三胜心法', 30, INK, 700)
T(178, 73, '一主两客 · 背胜而动 · 定、发、收', 9.5, GRAY)
o.append(f'<rect x="30" y="88" width="782" height="0.5" fill="{HAIR}"/>')
W = 236
# ---- 栏 1 ----
X1 = 30
H(X1, 116, '一主两客', W)
y = para(X1, 138, CP('G2.01'), W)
H(X1, y + 18, '三股力量', W); y += 42
for ch, nm, body in (('符', '值符 · 中心', CP('G2.02')),
                     ('天', '九天 · 向上', CP('G2.03')),
                     ('生', '生门 · 生机', CP('G2.04'))):
    seal(X1, y, ch); T(X1 + 20, y, nm, 9, INK, 700)
    y = para(X1 + 20, y + 16, body, W - 4) + 8
y = para(X1, y + 2, CP('G2.05'), W, fill=INK)
# ---- 栏 2 ----
X2 = 300
H(X2, 116, '背胜而动', W)
y = para(X2, 138, CP('G2.06'), W)
y = para(X2, y + 6, CP('G2.07'), W, fill=INK)
y = para(X2, y + 6, CP('G2.08'), W)
H(X2, y + 18, '高峰与逢冲', W); y += 42
R_(X2, y - 10, 13, 13, C.FILL_S); T(X2 + 20, y, '高峰日', 9, INK, 700)
y = para(X2 + 20, y + 16, CP('G2.09'), W - 20) + 8
T(X2 + 6.5, y + 1, '×', 13, INK, 700, 'middle', NUM); T(X2 + 20, y, '逢冲日', 9, INK, 700)
y = para(X2 + 20, y + 16, CP('G2.10'), W - 20)
# ---- 栏 3 ----
X3 = 570; W3 = 242
H(X3, 116, '三类三胜', W3)
y = 140
for ch, title, dn, key in (('符', '天乙', '正位日', 'G2.11'), ('天', '九天', '昭告日', 'G2.12'), ('生', '生门', '成交日', 'G2.13')):
    q, body = CP(key).split('｜', 1)
    seal(X3, y, ch); T(X3 + 20, y, title, 10, INK, 700)                       # 主: 天乙/九天/生门
    T(X3 + W3, y, dn, 7.5, SOFT, 400, 'end')                                  # 辅: 日名小字
    T(X3 + 20, y + 15, q, 8.5, GOLD)
    y = para(X3 + 20, y + 30, body, W3 - 20) + 8
H(X3, y + 12, '一年之序', W3); y += 46
_ph = CP('G2.14').split('｜', 1)[0].split(' · ')
for i, (ch, title, ph) in enumerate(zip('符天生', ('天乙', '九天', '生门'), _ph)):
    xx = X3 + i * 84
    R_(xx, y - 16, 22, 22, C.TINT_A); T(xx + 11, y + 0.5, ch, 15, GOLD, 700, 'middle', SERIF)
    if i < 2: T(xx + 70, y - 2, '→', 10, FAINT, 400, 'middle', NUM)
    T(xx, y + 21, title, 9, INK, 700); T(xx, y + 33, ph.strip(), 7.5, SOFT)
y = para(X3, y + 52, CP('G2.14').split('｜', 1)[1], W3)

# ---- 下半: 一日之用 (文案稿 六) ----
GY3 = 436
T(30, GY3, CP('G3.HEAD'), 11, INK, 700); R_(30, GY3 + 6, 782, 0.5, INK)
STEP = '一二三四'
for i in range(4):
    head, body = CP(f'G3.0{i + 1}').split('：', 1)
    xx = 30 + i * 196
    T(xx, GY3 + 40, str(i + 1), 24, C.FILL_S, 700, fam=NUM)
    T(xx + 30, GY3 + 28, head, 10, INK, 700)
    para(xx + 30, GY3 + 44, body, 156)
ex = CP('G3.EX'); lab, ex = ex.split('：', 1) if ex.startswith('例：') else ('例', ex)
R_(30, GY3 + 64, 782, 22, C.TINT_A)
T(38, GY3 + 79, lab, 8.5, GOLD, 700); T(56, GY3 + 79, ex, 8.5, INK)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="842pt" height="595pt" viewBox="0 0 842 595">'
       f'<rect width="842" height="595" fill="{PAPER}"/>' + ''.join(o) + '</svg>')
os.makedirs('pages_v19', exist_ok=True); os.makedirs('prev19', exist_ok=True)
open('pages_cn/00_guide2.html', 'w', encoding='utf-8').write(
    f'<!doctype html><meta charset="utf-8"><style>@page{{size:842pt 595pt;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>{svg}')
import out as _OUT; _OUT.emit('pages_cn/00_guide2.html', 'prev_cn/00_guide2')
print('ok')
