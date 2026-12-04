#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全年总览 (自渲染)。版面沿用旧版: 左栏 流年九宫 + 图例 + 本命局, 右栏 逐月清单 + 使用心法。
右栏改为逐月列出三胜日 (JY 日盘规则) 与大吉日。去掉英文小标。"""
import sys, os, re, subprocess, contextlib, io
sys.argv = sys.argv[:1] + ['1']
with contextlib.redirect_stdout(io.StringIO()):
    import mockup_v7 as V
R = V.R
import cell_svg as C
from cell_svg import _t, inter_w, NUM, SANS, SERIF
from datetime import date
from copytext import C as CP
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, RED_PALE, GOLD, GOLD_L = '#C0392B', '#F4D9D3', '#8A6A22', '#B39552'
days, sx = V.days, V.sx
o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=SANS, ls=0.0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
def R_(x, y, w, h, fill=None, stroke=None, sw=0.5):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '') + '/>')

# ---------- 页眉 ----------
from topbar import topbar
o.append(topbar())
T(32, 84, '全年总览', 40, INK, 700)
R_(212, 54, 9, 9, RED)
T(228, 62.5, re.sub(r'\s*·\s*', ' · ', CP('Y.HEAD1')), 9, GRAY, ls=1.2)
T(212, 82, CP('Y.HEAD2'), 10.5, INK, 700)
o.append(f'<rect x="34" y="98" width="774" height="0.5" fill="{HAIR}"/>')

# ---------- 左栏: 流年九宫 (2027 九紫入中) ----------
T(34, 127, '流年九宫', 12, INK, 700); R_(34, 133, 352, 0.5, INK)
STAR = {5: 9, 6: 1, 7: 2, 8: 3, 9: 4, 1: 5, 2: 6, 3: 7, 4: 8}
DIRN = {4: '东南', 9: '南', 2: '西南', 3: '东', 7: '西', 8: '东北', 1: '北', 6: '西北'}
FILL = {6: C.FILL_S, 4: C.TINT_A, 8: C.TINT_A, 1: '#F7E6E2'}
ox, oy, cs = 34, 146, 50
for idx, pal in enumerate(R.GRID_POS):
    gx, gy = ox + (idx % 3) * cs, oy + (idx // 3) * cs
    gp = 3; gx, gy, cw = gx + gp / 2, gy + gp / 2, cs - gp          # 九个分开的格子
    if pal == 5:
        R_(gx, gy, cw, cw, INK); T(gx + cw / 2, gy + 14, '中宫', 8, SOFT, 400, 'middle')
        T(gx + cw / 2, gy + 38, str(STAR[5]), 22, '#FFFFFF', 700, 'middle', NUM); continue
    R_(gx, gy, cw, cw, FILL.get(pal, '#F1EEE8'))
    T(gx + cw / 2, gy + 14, DIRN[pal], 8, INK if pal in FILL else GRAY, 400, 'middle')
    T(gx + cw / 2, gy + 38, str(STAR[pal]), 22, INK, 700, 'middle', NUM)
lx, ly = ox + cs * 3 + 18, oy + 8
for i, (fill, a, b) in enumerate([(C.FILL_S, *__import__('profile').P['annual_cn']['wealth']),
                                  (C.TINT_A, *__import__('profile').P['annual_cn']['sandir']),
                                  ('#F7E6E2', '五黄 北', '太岁西南 · 岁破东北 · 三煞西'),
                                  (None, '忌动土', '北 西 西南 东北')]):
    y = ly + i * 34
    if fill: R_(lx, y - 1, 9, 9, fill, HAIR)
    else: T(lx + 4.5, y + 8, '×', 10, INK, 700, 'middle', NUM)
    T(lx + 15, y + 7.5, a, 9, INK, 700); T(lx + 15, y + 21, b, 8, GRAY)

# ---------- 左栏: 本命局 ----------
by = 318
T(34, by, '本命局', 12, INK, 700); R_(34, by + 6, 352, 0.5, INK)
for i, (lab, gz_, ss_) in enumerate([tuple(x[:3]) for x in __import__('profile').P['annual_cn']['pillars']]):
    px = 34 + i * 88
    T(px, by + 24, lab, 8, GRAY)
    T(px, by + 46, gz_, 18, INK if lab == '日主' else '#3A3833', 700)
    T(px + 42, by + 46, ss_, 8, GOLD if ss_ != '日元' else FAINT)
T(34, by + 68, CP('Y.CHART'), 8.5, GRAY)
# 全年数字 (页眉右侧)
n_sx = sum(1 for k in sx if k.startswith('2027')); n_pk = sum(1 for k, v in sx.items() if k.startswith('2027') and any(v.values()))
dj = sorted(k for k, v in days.items() if v['y'] == 2027 and v['tier'] == '大吉' and not V.hard_avoid(k, v['gz']))
av = sum(1 for k, v in days.items() if v['y'] == 2027 and V.hard_avoid(k, v['gz']))
xr = 808
for n, lab, col in reversed([(n_sx, '三胜日', GOLD), (n_pk, '高峰日', GOLD), (len(dj), '大吉日', RED), (av, '避日', INK)]):
    T(xr, 84, lab, 8, GRAY, 400, 'end'); lw = 8 * len(lab)
    T(xr - lw - 4, 84, str(n), 18, col, 700, 'end', NUM); xr -= lw + 4 + inter_w(str(n), 18) + 18

# ---------- 右栏: 逐月 ----------
X, W = 430, 378
o.append(f'<rect x="410" y="116" width="0.5" height="272" fill="{HAIR}"/>')
T(X, 127, f'全年三胜日 · 大吉日', 12, INK, 700)
x0 = X + W
R_(x0 - 110, 119.5, 9, 9, C.FILL_S); T(x0 - 98, 127, '高峰', 8, GRAY)
R_(x0 - 66, 119.5, 9, 9, RED); T(x0 - 54, 127, '大吉', 8, GRAY)
R_(X, 133, W, 0.5, INK)
inv = {v_: k_ for k_, v_ in V.CH.items()}
y = 152
for m in range(1, 13):
    T(X, y, R.MON_CN[m - 1], 9, INK, 700)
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
T(34, TY, '2027 三胜节奏', 12, INK, 700)
T(808, TY - 0.5, CP('Y.RHYTHM.note'), 8.5, GRAY, 400, 'end')
R_(34, TY + 6, 774, 0.5, INK)
CX_ = [34, 92, 128, 458]
for x_, h_ in zip(CX_, ['时段', '节奏', '三胜分布', '要旨']): T(x_, TY + 22, h_, 8, SOFT)
RH = [tuple(r) for r in __import__('profile').P['rhythm_cn']]
ry = TY + 40
for _i, (a_, b_, c_, d_) in enumerate(RH, 1):
    T(CX_[0], ry, a_, 8.5, INK, 700); T(CX_[1], ry, b_, 9, GOLD, 700)
    sz = 8.5 if fit(c_, 8.5, 322) else 8
    T(CX_[2], ry, c_, sz, GRAY)
    sz = 8.5 if fit(d_, 8.5, 350) else 8
    T(CX_[3], ry, d_, sz, INK)
    R_(34, ry + 6, 774, 0.4, HAIR)
    ry += 17
# ---- 页脚: 关注引导 (文案稿 七) ----
R_(34, 566, 774, 0.75, INK)
T(34, 582, CP('B.HEAD'), 10, INK, 700)
o.append(f'<text x="808" y="581.5" font-family="{SANS}" font-size="8.5" text-anchor="end">'
         f'<tspan fill="{GRAY}">{CP("B.SUB1")}{CP("B.SUB2")}。</tspan><tspan fill="{GOLD}" font-weight="700">　{CP("B.CTA")}</tspan></text>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="842pt" height="595pt" viewBox="0 0 842 595">'
       f'<rect width="842" height="595" fill="{PAPER}"/>' + ''.join(o) + '</svg>')
open('pages_cn/00_annual.html', 'w', encoding='utf-8').write(
    f'<!doctype html><meta charset="utf-8"><style>@page{{size:842pt 595pt;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>{svg}')
import out as _OUT; _OUT.emit('pages_cn/00_annual.html', 'prev_cn/00_annual')
print('ok', n_sx, n_pk, len(dj), av)
