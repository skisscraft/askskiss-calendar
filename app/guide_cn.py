#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""月历前置说明页: 所有标记、颜色、图标的注释集中在这里 (月页不再放图例)。"""
import subprocess, os, re
import cell_svg as C
from cell_svg import _t, NUM, SANS, SERIF
from icons import icon, ORDER
from copytext import C as CP
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, RED_PALE, GOLD, GOLD_L = '#C0392B', '#F4D9D3', '#8A6A22', '#B39552'
o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=SANS, ls=0.0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
def R_(x, y, w, h, fill=None, stroke=None): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="0.5"' if stroke else '') + '/>')
def L(x, y, w): R_(x, y, w, 0.5, INK)
def H(x, y, t, w): T(x, y, t, 11, INK, 700); L(x, y + 6, w)
def rich(x, y, parts, size=8.5):
    sp = ''.join(f'<tspan fill="{c}" font-weight="{w}">{t}</tspan>' for t, c, w in parts)
    o.append(f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}">{sp}</text>')

from topbar import topbar
o.append(topbar())
T(30, 74, '如何阅读', 30, INK, 700)
T(178, 73, '月历中的每一个记号，都在这一页', 9.5, GRAY)
o.append(f'<rect x="30" y="88" width="782" height="0.5" fill="{HAIR}"/>')

# ---- 栏 1: 格子解剖 ----
X1, W1 = 30, 240
H(X1, 116, '一格', W1)
s = 2.35; cx, cy = X1, 152
import cell_e as CE
d = dict(day=18, jx='成', tier='吉', hard=[], marks=[('冲申', 'bad'), ('合亥', 'good')], lun='十一', lun_hl=None, gz='丁酉', seals=[('天', False)])
o.append(CE.cell_e(cx, cy, s, d, 'V', en=False))
def lead(x1, y1, x2, y2): o.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{RED}" stroke-width="0.4" fill="none"/><circle cx="{x1}" cy="{y1}" r="1.5" fill="{RED}"/>')
for ux, uy, lab in ((5, 6, '干支'), (67, 8, '吉 / ×')):                                          # 上方
    px, py = cx + ux * s, cy + uy * s; lead(px, py, px, cy - 8); T(px, cy - 12, lab, 8.5, INK, 400, 'middle')
RX = cx + 76 * s + 8
for ux, uy, lab in ((13, 33, '冲合'), (50, 46, '三胜'), (69, 64.5, '农历 / 节气')):                    # 右侧
    px, py = cx + ux * s, cy + uy * s; lead(px, py, RX, py); T(RX + 4, py + 3, lab, 8.5)
for ux, uy, lab in ((6, 84, '建除'), (64, 84, '日期')):                                             # 下方
    px, py = cx + ux * s, cy + uy * s; lead(px, py, px, cy + 90 * s + 8); T(px, cy + 90 * s + 19, lab, 8.5, INK, 400, 'middle')
T(X1, 410, '节气与农历初一、十五加深；节日以金字标示。', 8.5, GRAY)
T(X1, 424, '格子固定五行，第六行日期移到首行空格。', 8.5, GRAY)

# ---- 栏 2: 标记与颜色 ----
X2, W2 = 300, 240
H(X2, 116, '吉凶', W2)
y = 140
R_(X2, y - 10, 13, 13, RED); T(X2 + 6.5, y + 0.2, '吉', 9, '#FFFFFF', 700, 'middle'); T(X2 + 22, y, '大吉', 9, INK, 700)
T(X2 + 70, y, '八字喜用、建除、冲合合分 ≥ 3', 8.5, GRAY); y += 22
R_(X2, y - 10, 13, 13, RED_PALE); T(X2 + 6.5, y + 0.2, '吉', 9, RED, 700, 'middle'); T(X2 + 22, y, '吉', 9, INK, 700)
T(X2 + 70, y, '合分 1–2', 8.5, GRAY); y += 22
T(X2 + 6.5, y + 1, '×', 13, INK, 700, 'middle', NUM); T(X2 + 22, y, '避', 9, INK, 700)
T(X2 + 70, y, '冲日支、月破、岁破，不宜启动', 8.5, GRAY); y += 30
T(X2, y, '建除', 9, INK, 700); rich(X2 + 70, y, [('除 危 定 执 成 开', RED, 400), ('   宜', GRAY, 400)]); y += 16
rich(X2 + 70, y, [('建 满 平 收 破 闭', INK, 400), ('   慎', GRAY, 400)]); y += 22
T(X2, y, '冲合', 9, INK, 700); rich(X2 + 70, y, [('冲 害', '#7D786F', 400), ('   合', GOLD_L, 400), ('   伏', '#B5B0A6', 400), ('   与本命地支的关系', GRAY, 400)]); y += 40
H(X2, y, '三胜', W2); y += 26
R_(X2, y - 10, 13, 13, C.TINT_A, HAIR); T(X2 + 22, y, '三胜日', 9, INK, 700); T(X2 + 70, y, CP('G1.SANSHENG'), 8.5, GRAY); y += 22
R_(X2, y - 10, 13, 13, C.FILL_S); T(X2 + 22, y, '高峰日', 9, INK, 700); T(X2 + 70, y, CP('G1.PEAK'), 8.5, GRAY); y += 28
for ch, dn, key in (('符', '正位日', 'G1.FU'), ('天', '昭告日', 'G1.TIAN'), ('生', '成交日', 'G1.SHENG')):
    title, theme = [t.strip() for t in CP(key).split('·', 1)]
    R_(X2, y - 10, 13, 13, C.TINT_A); T(X2 + 6.5, y + 0.2, ch, 9, GOLD, 700, 'middle', SERIF)
    T(X2 + 22, y, title, 9, INK, 700); T(X2 + 22, y + 11, dn, 7, SOFT)          # 主: 天乙/九天/生门 · 辅: 日名小字
    T(X2 + 70, y, theme, 8.5, GRAY); y += 26

# ---- 栏 3: 吉时 / 宜事 / 方位 ----
X3, W3 = 570, 242
H(X3, 116, '吉时', W3)
y = 140
def _gx(k):                                                  # 「青龙返首（格内作「返首」）· 争取、发布、面试」→ 全称, 用途
    full, use = CP(k).split('·', 1); return re.sub(r'（.*?）', '', full).strip(), use.strip().replace('、', ' · ')
for g, (full, use) in (('返首', _gx('G1.FANSHOU')), ('跌穴', _gx('G1.DIXUE')), ('守门', _gx('G1.SHOUMEN'))):
    o.append(f'<rect x="{X3 - 2}" y="{y - 8.8}" width="22" height="12.2" fill="{C.TINT_A}" stroke="{GOLD_L}" stroke-width="0.5"/>'); T(X3, y, g, 9, GOLD, 700)
    T(X3 + 28, y, full, 9, INK, 700); T(X3 + 72, y, use, 8.5, GRAY); y += 18
_b1, _b2 = CP('G1.BEIKAO').split('；', 1); T(X3, y + 4, _b1 + '；', 8.5, INK); T(X3, y + 18, _b2, 8.5, INK)
T(X3, y + 32, '右栏每行列当日首选吉时与所倚方位。', 8.5, GRAY)
y += 64
H(X3, y, '宜忌', W3); y += 24
for i, n in enumerate(ORDER):
    xx = X3 + (i % 2) * 120; yy = y + (i // 2) * 22
    o.append(icon(n, xx, yy - 9, 11, RED if i % 2 == 0 else INK)); T(xx + 18, yy, n, 9, INK)
T(X3, y + 4 * 22 - 2, CP('G1.YIJI'), 8.5, GRAY); y += 4 * 22 + 24
H(X3, y, '本月方位', W3); y += 24
rich(X3, y, [('粗数', INK, 700), (' 吉星   ', GRAY, 400), ('金字', GOLD, 400), (' 吉门   ', GRAY, 400), ('粉格', INK, 400), (' 旺方', GRAY, 400)])

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="842pt" height="595pt" viewBox="0 0 842 595">'
       f'<rect width="842" height="595" fill="{PAPER}"/>' + ''.join(o) + '</svg>')
os.makedirs('pages_v19', exist_ok=True)
open('pages_cn/00_guide.html', 'w', encoding='utf-8').write(
    f'<!doctype html><meta charset="utf-8"><style>@page{{size:842pt 595pt;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>{svg}')
import out as _OUT; _OUT.emit('pages_cn/00_guide.html', 'prev_cn/00_guide')
print('ok')
