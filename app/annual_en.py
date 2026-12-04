#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""英文版 Overview (由 annual_v19.py 改)。文字取自 copy_2027_en.md。
版面沿用旧版: 左栏 流年九宫 + 图例 + 本命局, 右栏 逐月清单 + 使用心法。
右栏改为逐月列出三胜日 (JY 日盘规则) 与大吉日。去掉英文小标。"""
import sys, os, re, subprocess, contextlib, io
sys.argv = sys.argv[:1] + ['1']
with contextlib.redirect_stdout(io.StringIO()):
    import mockup_v7 as V
R = V.R
import cell_svg as C
from cell_svg import _t, inter_w, NUM, SANS, SERIF
from datetime import date
from en_copy import E
CP = E
EN = "Inter, 'Noto Sans CJK SC'"
from PIL import ImageFont
_IRF = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 200)
def wen(s_, size): return _IRF.getlength(s_) / 200 * size
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, RED_PALE, GOLD, GOLD_L = '#C0392B', '#F4D9D3', '#8A6A22', '#B39552'
days, sx = V.days, V.sx
o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=EN, ls=0.0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
def R_(x, y, w, h, fill=None, stroke=None, sw=0.5):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '') + '/>')

# ---------- 页眉 ----------
from topbar_en import topbar_en
o.append(topbar_en())
T(32, 84, E('U.Y.TITLE'), 40, INK, 700, ls=-0.8)
_IBF = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 100)
HX = 32 + _IBF.getlength(E('U.Y.TITLE')) / 100 * 40 - 0.8 * len(E('U.Y.TITLE')) + 20
R_(HX, 54, 9, 9, RED)
T(HX + 16, 62.5, re.sub(r'\s*·\s*', ' · ', CP('Y.HEAD1')), 9, GRAY, ls=1.2)
_h2 = 10.5
while wen(CP('Y.HEAD2'), _h2) * 1.08 > 548 - HX and _h2 > 9: _h2 -= 0.25
T(HX, 82, CP('Y.HEAD2'), _h2, INK, 700)
o.append(f'<rect x="34" y="98" width="774" height="0.5" fill="{HAIR}"/>')

# ---------- 左栏: 流年九宫 (2027 九紫入中) ----------
T(34, 127, E('U.Y.STARS'), 12, INK, 700); R_(34, 133, 352, 0.5, INK)
STAR = {5: 9, 6: 1, 7: 2, 8: 3, 9: 4, 1: 5, 2: 6, 3: 7, 4: 8}
DIRN = {4: 'SE', 9: 'S', 2: 'SW', 3: 'E', 7: 'W', 8: 'NE', 1: 'N', 6: 'NW'}
FILL = {6: C.FILL_S, 4: C.TINT_A, 8: C.TINT_A, 1: '#F7E6E2'}
ox, oy, cs = 34, 146, 50
for idx, pal in enumerate(R.GRID_POS):
    gx, gy = ox + (idx % 3) * cs, oy + (idx // 3) * cs
    gp = 3; gx, gy, cw = gx + gp / 2, gy + gp / 2, cs - gp          # 九个分开的格子
    if pal == 5:
        R_(gx, gy, cw, cw, INK); T(gx + cw / 2, gy + 14, 'Centre', 8, SOFT, 400, 'middle')
        T(gx + cw / 2, gy + 38, str(STAR[5]), 22, '#FFFFFF', 700, 'middle', NUM); continue
    R_(gx, gy, cw, cw, FILL.get(pal, '#F1EEE8'))
    cs_ = cs; cs = cw
    T(gx + cs / 2, gy + 14, DIRN[pal], 8, INK if pal in FILL else GRAY, 400, 'middle')
    T(gx + cs / 2, gy + 38, str(STAR[pal]), 22, INK, 700, 'middle', NUM)
    cs = cs_
lx, ly = ox + cs * 3 + 18, oy + 8
for i, (fill, key) in enumerate([(C.FILL_S, 'U.Y.WEALTH'), (C.TINT_A, 'U.Y.SANDIR'), ('#F7E6E2', 'U.Y.FIVE'), (None, 'U.Y.DIG')]):
    a, b = E(key).split(' · ', 1)
    y = ly + i * 34
    if fill: R_(lx, y - 1, 9, 9, fill, HAIR)
    else: T(lx + 4.5, y + 8, '×', 10, INK, 700, 'middle', NUM)
    _bs = 8
    while wen(b, _bs) > 396 - lx - 15 and _bs > 6.5: _bs -= 0.25
    T(lx + 15, y + 7.5, a, 9, INK, 700); T(lx + 15, y + 21, b, _bs, GRAY)

# ---------- 左栏: 本命局 ----------
by = 318
_ch = E('U.Y.CHART').split(' · ')
T(34, by, _ch[0], 12, INK, 700); R_(34, by + 6, 352, 0.5, INK)
for i, (lab, gz_, ss_) in enumerate([(_ch[i + 1], x[1], x[3]) for i, x in enumerate(__import__('profile').P['annual_cn']['pillars'])]):
    px = 34 + i * 88
    T(px, by + 24, lab, 8, GRAY)
    T(px, by + 46, gz_, 18, INK if lab == _ch[3] else '#3A3833', 700, fam=SANS)
    T(px + 42, by + 46, ss_, 8, GOLD if ss_ != 'Self' else FAINT, 600)
import header2 as _H
for _j, _ln in enumerate(_H.wrap(CP('Y.CHART'), _IRF, 8.5, 352, False)): T(34, by + 63 + _j * 11.5, _ln, 8.5, GRAY)
# 全年数字 (页眉右侧)
n_sx = sum(1 for k in sx if k.startswith('2027')); n_pk = sum(1 for k, v in sx.items() if k.startswith('2027') and any(v.values()))
dj = sorted(k for k, v in days.items() if v['y'] == 2027 and v['tier'] == '大吉' and not V.hard_avoid(k, v['gz']))
av = sum(1 for k, v in days.items() if v['y'] == 2027 and V.hard_avoid(k, v['gz']))
xr = 808
_st = E('U.Y.STATS').split(' · ')
for n, lab, col in reversed([(n_sx, _st[0], GOLD), (n_pk, _st[1], GOLD), (len(dj), _st[2], RED), (av, _st[3], INK)]):
    T(xr, 84, lab, 8, GRAY, 400, 'end'); lw = wen(lab, 8)
    T(xr - lw - 4, 84, str(n), 18, col, 700, 'end', NUM); xr -= lw + 4 + inter_w(str(n), 18) + 18

# ---------- 右栏: 逐月 ----------
X, W = 430, 378
o.append(f'<rect x="410" y="116" width="0.5" height="272" fill="{HAIR}"/>')
T(X, 127, E('U.Y.LIST'), 12, INK, 700)
x0 = X + W
R_(x0 - 122, 119.5, 9, 9, C.FILL_S); T(x0 - 110, 127, 'Peak', 8, GRAY)
R_(x0 - 72, 119.5, 9, 9, RED); T(x0 - 60, 127, 'Excellent', 8, GRAY)
R_(X, 133, W, 0.5, INK)
inv = {v_: k_ for k_, v_ in V.CH.items()}
y = 152
for m in range(1, 13):
    T(X, y, ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m - 1], 9, INK, 700)
    ks = sorted(k for k in sx if k.startswith(f'2027-{m:02d}'))
    dd = [k for k in dj if k.startswith(f'2027-{m:02d}')]
    L0, R1 = X + 46, X + W                                   # 行内可用宽度：月名之后 → 右栏边线
    its = []
    for k in ks:
        seals = sx[k]; cs_ = V.seal_list(seals); d = int(k[8:])
        its.append((d, cs_, any(seals.values()), inter_w(str(d), 9) + 2 + 9 * len(cs_)))
    djw = [inter_w(str(int(k[8:])), 8) + 6 for k in dd]
    for gs, gd in ((9, 4), (6, 3), (4, 2)):                  # 先收紧间距
        wsx = sum(i[3] for i in its) + gs * max(len(its) - 1, 0) if its else 14
        wdj = sum(djw) + gd * max(len(djw) - 1, 0)
        if L0 + wsx + 10 + wdj <= R1: break
    more = 0
    while dd and L0 + wsx + 10 + wdj > R1 and len(dd) > 1:   # 仍放不下：大吉日截短，末格显示 +n
        dd, djw = dd[:-1], djw[:-1]; more += 1
        wdj = sum(djw) + gd * (len(djw) - 1) + gd + inter_w(f'+{more}', 8) + 6
    f = min(1.0, (R1 - L0 - (10 + wdj if dd else 0)) / wsx)  # 三胜日本身过长（极少）：横向压缩
    if f < 1: o.append(f'<g transform="matrix({f:.3f},0,0,1,{L0 * (1 - f):.2f},0)">')
    xx = L0
    if not its: T(xx, y, '—', 8.5, FAINT); xx += 14
    for d, cs_, pk, wd in its:
        if pk: R_(xx - 2, y - 9.5, wd + 4, 12.5, C.FILL_S)
        T(xx, y, str(d), 9, INK, 700, fam=NUM)
        T(xx + inter_w(str(d), 9) + 1.5, y, ''.join(cs_), 8, INK if pk else GOLD, 700, fam=SERIF)
        xx += wd + gs
    if f < 1: o.append('</g>')
    xx = L0 + (xx - gs - L0) * f + 10 + 2
    xx = max(xx, X + 270)
    if xx - 2 + wdj > R1: xx = R1 - wdj + 2                  # 大吉日靠右对齐，不超出右栏
    for k, w_ in zip(dd, djw):
        d = str(int(k[8:]))
        R_(xx - 2, y - 8.5, w_, 11, RED); T(xx + w_ / 2 - 2, y, d, 8, '#FFFFFF', 700, 'middle', NUM); xx += w_ + gd
    if more:
        w_ = inter_w(f'+{more}', 8) + 6
        R_(xx - 2, y - 8.5, w_, 11, None, RED, 0.6); T(xx + w_ / 2 - 2, y, f'+{more}', 8, RED, 700, 'middle', NUM)
    R_(X, y + 6, W, 0.4, HAIR)
    y += 20.5

# ---------- 底栏: 2027 三胜节奏 (文档 C 节) ----------
from PIL import ImageFont
_RF = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 100, index=2)
def fit(s, size, w):
    return s if _RF.getlength(s) / 100 * size <= w else None
TY = 412
_rh = E('U.Y.RHYTHM').split(' · ')
T(34, TY, _rh[0], 12, INK, 700)
T(808, TY - 0.5, CP('Y.RHYTHM.note'), 8.5, GRAY, 400, 'end')
R_(34, TY + 6, 774, 0.5, INK)
CX_ = [34, 84, 138, 408]
for x_, h_ in zip(CX_, _rh[1:]): T(x_, TY + 22, h_, 8, SOFT)
RH = [tuple(r) for r in __import__('profile').P['rhythm_en']]
ry = TY + 40
for _i, (a_, b_, c_, d_) in enumerate(RH, 1):
    T(CX_[0], ry, a_, 8.5, INK, 700); T(CX_[1], ry, b_, 8.5, GOLD, 700)
    sz = 8.5
    while wen(c_, sz) * 1.05 > CX_[3] - CX_[2] - 8 and sz > 7: sz -= 0.25
    T(CX_[2], ry, c_, sz, GRAY)
    sz = 8.5
    while wen(d_, sz) > 808 - CX_[3] and sz > 7: sz -= 0.25
    T(CX_[3], ry, d_, sz, INK)
    R_(34, ry + 6, 774, 0.4, HAIR)
    ry += 17
# ---- 页脚: 关注引导 (文案稿 七) ----
R_(34, 566, 774, 0.75, INK)
T(34, 582, CP('B.HEAD'), 10, INK, 700)
_ft = 8.5
while wen(CP('B.SUB1') + ' ' + CP('B.SUB2') + '.   ' + CP('B.CTA'), _ft) * 1.04 > 774 - wen(CP('B.HEAD'), 10) * 1.06 - 24 and _ft > 7: _ft -= 0.25
o.append(f'<text x="808" y="581.5" font-family="{EN}" font-size="{_ft}" text-anchor="end">'
         f'<tspan fill="{GRAY}">{CP("B.SUB1")} {CP("B.SUB2")}.</tspan><tspan fill="{GOLD}" font-weight="700">   {CP("B.CTA")}</tspan></text>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="842pt" height="595pt" viewBox="0 0 842 595">'
       f'<rect width="842" height="595" fill="{PAPER}"/>' + ''.join(o) + '</svg>')
open('pages_en/00_annual.html', 'w', encoding='utf-8').write(
    f'<!doctype html><meta charset="utf-8"><style>@page{{size:842pt 595pt;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>{svg}')
import out as _OUT; _OUT.emit('pages_en/00_annual.html', 'prev_en/00_annual')
print('ok', n_sx, n_pk, len(dj), av)
