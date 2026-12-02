#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""英文版日格 E（迪文手稿 2026-11-24）。外框 76×90、水印与中文版同大同位。
  左上: 干支 中+英 两行      右上: 吉/×，其下冲合竖排
  中:   符天生水印（不变）
  左下: 建除 中上英下        右下: 日期大字；农历在日期上方 (lunar='date') 或干支下方 (lunar='gz')"""
import os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cellmock2.py'), encoding='utf-8').read()
exec(_src.split('def cell(')[0])                     # 共用: 词表、水印、status、wr 等

DS = 20                                              # 日期 20pt: 字顶 ≈71.5，让过水印末行
AB = {'岁破': 'YB', '月破': 'MB'}                     # × 下的避因缩写; 冲 由左侧「冲亥」已表明, 不另写
SQ2 = 18; SC = XR - SQ2 / 2
from PIL import ImageFont as _F
_XB = _F.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 200)
_JB = _F.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 200)                          # 吉/× 方块与 YB/MB 共用的居中轴
def cell_e(ox, oy, s, d, mode='V', en=True):
    """mode V: 干支竖排 (己 Earth / 巳 Snake), 冲合一项一行竖叠
       mode H: 干支横排 (己巳), 英文在下 (Earth Snake), 冲合横排一行
    右上 吉/× → 其下 YB/MB (同轴居中) · 中 水印 · 左下 建除中英 · 右下 农历 + 日期"""
    o = []
    seals = d['seals']; peak = any(p for _, p in seals)
    if seals: o.append(f'<rect width="{CW}" height="{CH}" fill="{FILL_S if peak else TINT_A}"/>')
    watermark(o, seals, 48.5, 1.0)
    jx, gz = d['jx'], d['gz']; jc = RED if jx in JC_GOOD else INK
    hl = d.get('lun_hl'); lc = INK if hl == 'jq' else (GOLD if hl else '#8F8A80')
    hard = d['hard'] or []; marks = d['marks'][:2]
    gzen = f'{STEM[gz[0]]} {ANI[gz[1]]}'
    if mode == 'V':
        for i, ch in enumerate(gz):
            yb = 11.5 + i * 8.6
            o.append(_t(XL, yb, ch, 8, INK, SANS, 400))
            if en: o.append(_t(XL + 9.3, yb - 0.5, (STEM if i == 0 else ANI)[ch], 5, GRAY, NUM, 400))
        for j, (t, k) in enumerate(marks):                    # 竖写: 每项一列, 字上下排
            for i, ch in enumerate(t):
                o.append(_t(XL + j * 9, 29.5 + i * 7.8, ch, 7, COL[k], SANS, 300))
    else:
        o.append(_t(XL, 11.5, gz, 8, INK, SANS, 400, ls=0.5))
        if en: o.append(_t(XL, 18.3, gzen, 5, GRAY, NUM, 400))
        if marks:
            o.append(f'<text x="{XL}" y="27" font-size="7" font-family="{SANS}" font-weight="300">' + ' '.join(
                f'<tspan fill="{COL[k]}">{t}</tspan>' for t, k in marks) + '</text>')
    # 右上: 吉/×, 按墨迹居中 (两者共用同一中心点); 不写 YB/MB
    cy = Y_TOP + SQ2 / 2
    if hard:
        l_, t_, r_, b_ = _XB.getbbox('×', anchor='ls'); k = 17 / 200
        o.append(_t(SC - (l_ + r_) / 2 * k, cy - (t_ + b_) / 2 * k, '×', 17, INK, NUM, 700))
    elif d['tier'] in ('大吉', '吉'):
        big = d['tier'] == '大吉'
        o.append(f'<rect x="{XR - SQ2}" y="{Y_TOP}" width="{SQ2}" height="{SQ2}" fill="{RED if big else RED_PALE}"/>')
        l_, t_, r_, b_ = _JB.getbbox('吉', anchor='ls'); k = 13.5 / 200
        o.append(_t(SC - (l_ + r_) / 2 * k, cy - (t_ + b_) / 2 * k, '吉', 13.5, '#FFFFFF' if big else RED, SANS, 700))
    # 左下: 建除 中上英下 (略缩)
    o.append(_t(XL, 78 if en else Y_BASE - CJK_DROP * 9.5, jx, 8.5 if en else 9.5, jc, SANS, 400))
    if en: o.append(_t(XL, Y_BASE - 0.5, OFF[jx], 5.5, jc, NUM, 400))
    else: pass
    # 右下: 农历 (细小) 在上, 日期在下
    o.append(_t(XR, 66.5, d['lun'], 6.5, lc, SANS, 500 if hl == 'jq' else 300, 'end'))
    o.append(_t(XR + 0.5, Y_BASE, str(d['day']), DS, INK, NUM, 700, 'end', -0.5))
    o.append(f'<rect width="{CW}" height="{CH}" fill="none" stroke="{HAIR}" stroke-width="0.5"/>')
    return f'<g transform="translate({ox},{oy}) scale({s})">' + ''.join(o) + '</g>'
