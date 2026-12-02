#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9 格子 · 自渲染 (SVG → Chrome → PDF), 字体完全自己控制、按基线精确定位。
单格 76×90 (A4 母版 pt); 坐标=格内单位, 外层 <g transform=scale(s)> 放大。
字体: 数字/英文 Inter · 中文 Noto Sans CJK SC (细300/常400/粗700) · 水印 Noto Serif CJK SC Bold
栅格见 cell_v8.py 注释: 边距4, 顶行底线(基线)y=20, 底行基线y=86, 水印区 24–76, x中线 38。
"""
from PIL import ImageFont
INK, GRAY, HAIR = '#141414', '#6E6A63', '#E6E2DB'
RED, RED_PALE, GOLD_TXT = '#C0392B', '#F4D9D3', '#8A6A22'
TINT_A, FILL_S, WM_A, WM_S = '#F8F0D8', '#E2C362', '#EEE2BF', '#EFD892'
NUM, SANS, SERIF = "Inter", "'Noto Sans CJK SC'", "'Noto Serif CJK SC'"
WMEN = {'符': ('DIVINE', 'LIGHT'), '天': ('DIVINE', 'BLESSING'), '生': ('DIVINE', 'FORCE')}
CW, CH, M = 76, 90, 4
XL, XR = M, CW - M
Y_TOP, Y_BAND, Y_BASE = M, 20, CH - M
SQ = Y_BAND - Y_TOP
ZONE_T, ZONE_B, ZC, CX = 24, 76, 48.5, CW / 2
CJK_DROP = 0.06                                  # CJK 字底比拉丁基线低约 0.06em → 对齐时上提
_SB = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 200, index=2)
def ink(ch, size):
    """水印字墨迹相对基线的 (上, 下), 单位=格内单位 (上为负)"""
    l, t, r, b = _SB.getbbox(ch, anchor='ls'); return t / 200 * size, b / 200 * size
_IB = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 200)
def inter_w(text, size, ls=0.0): return _IB.getlength(text) / 200 * size + ls * len(text)

def _t(x, y, text, size, fill, fam, w=400, anchor='start', ls=0.0, central=False, extra=''):
    ls_ = f' letter-spacing="{ls}"' if ls else ''
    db = ' dominant-baseline="central"' if central else ''
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{fam}" font-size="{size}" font-weight="{w}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls_}{db} {extra}>{text}</text>')

def cell_svg(ox, oy, s, d, grid=False, mark_w=300):
    o = []
    seals = d.get('seals', []); n = len(seals); peak = any(p for _, p in seals); wc = WM_S if peak else WM_A
    if seals: o.append(f'<rect width="{CW}" height="{CH}" fill="{FILL_S if peak else TINT_A}"/>')
    if n == 1:
        ch, _ = seals[0]; e1, e2 = WMEN[ch]
        gh, es, ls, pitch = 30, 7.0, 1.4, 7.8
        top = ZC - (gh + 3 + pitch * 2) / 2
        o.append(_t(CX, top + gh / 2 + 0.5, ch, gh, wc, SERIF, 700, 'middle', central=True))
        for i, e in enumerate((e1, e2)):
            o.append(_t(CX + ls / 2, top + gh + 3 + pitch * (i + 1) - 1.6, e, es, wc, NUM, 700, 'middle', ls))
    elif n in (2, 3):                                    # 多类: 每行 [字 | 两行英文], 英文块垂直居中
        gh, es = (16, 6.5) if n == 2 else (13, 5.5)
        ls, rowh, gap = 0.4, (22 if n == 2 else 16.5), 3.5
        ew = max(inter_w(WMEN[c][1], es, ls) for c, _ in seals) - ls
        x0 = CX - (gh + gap + ew) / 2; top = ZC - rowh * n / 2
        cap = 0.727 * es
        for i, (ch, _) in enumerate(seals):
            yc = top + rowh * i + rowh / 2
            it, ib = ink(ch, gh); base = yc - (it + ib) / 2            # 字墨迹垂直居中于行中线
            o.append(_t(x0 + gh / 2, base, ch, gh, wc, SERIF, 700, 'middle'))
            e1, e2 = WMEN[ch]; pitch = es * 1.3                           # 英文自然行距, 两行整体垂直居中于字墨迹中心
            o.append(_t(x0 + gh + gap, yc - pitch / 2 + cap / 2, e1, es, wc, NUM, 700, 'start', ls))
            o.append(_t(x0 + gh + gap, yc + pitch / 2 + cap / 2, e2, es, wc, NUM, 700, 'start', ls))
    o.append(f'<rect width="{CW}" height="{CH}" fill="none" stroke="{HAIR}" stroke-width="0.5"/>')
    # 顶行
    dd = str(d['day'])
    o.append(_t(XL, Y_BAND, dd, 17, INK, NUM, 700, ls=-0.35))
    jx_x = XL + inter_w(dd, 17, -0.35) - 0.35 + 2.4
    o.append(_t(jx_x, Y_BAND - CJK_DROP * 8, d['jx'], 8, RED if d['jx'] in '除危定执成开' else INK, SANS, 400))
    COL = {'bad': '#7D786F', 'mid': '#B5B0A6', 'good': '#B39552'}
    marks = d.get('marks', [])[:2]
    for j, (txt, k) in enumerate(marks):
        o.append(_t(54, Y_BAND - CJK_DROP * 8 - (len(marks) - 1 - j) * 8, txt, 8, COL[k], SANS, mark_w, 'end'))
    sx_ = XR - SQ
    if d.get('hard'):
        o.append(_t(sx_ + SQ / 2, Y_TOP + SQ / 2, '×', 15, INK, NUM, 700, 'middle', central=True))
    elif d['tier'] in ('大吉', '吉'):
        big = d['tier'] == '大吉'
        o.append(f'<rect x="{sx_}" y="{Y_TOP}" width="{SQ}" height="{SQ}" fill="{RED if big else RED_PALE}"/>')
        o.append(_t(sx_ + SQ / 2, Y_TOP + SQ / 2, '吉', 11, '#FFFFFF' if big else RED, SANS, 700, 'middle', central=True))
    # 底行
    hl = d.get('lun_hl')
    o.append(_t(XL, Y_BASE - CJK_DROP * 8, d['lun'], 8, INK if hl == 'jq' else (GOLD_TXT if hl else '#8F8A80'), (NUM if d['lun'].isascii() else SANS), 600 if hl == 'jq' else 400))
    o.append(_t(XR, Y_BASE - CJK_DROP * 9, d['gz'], 9, INK, SANS, 400, 'end'))
    if grid:
        MAG, CYA, GRN = '#E6007E', '#00A3D9', '#2E9E5B'
        def L(x1, y1, x2, y2, c, w=0.3): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" vector-effect="non-scaling-stroke"/>'
        for x in (XL, XR): o.append(L(x, -4, x, CH + 4, MAG))
        for y in (Y_TOP, Y_BASE): o.append(L(-4, y, CW + 4, y, MAG))
        o.append(L(CX, -4, CX, CH + 4, CYA)); o.append(L(-4, ZC, CW + 4, ZC, CYA))
        for y in (Y_BAND, ZONE_T, ZONE_B): o.append(L(-4, y, CW + 4, y, GRN))
        for x in (36, 38, 54, 56): o.append(L(x, 2, x, 22, GRN))
    return f'<g transform="translate({ox},{oy}) scale({s})">' + ''.join(o) + '</g>'
