#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""英文版日格 · 三级方案: ① 只调字号 ② 调换两处位置 ③ 全新设计。格子外框 76×90 不变。
输出 pages_en/cellmock2.pdf"""
import sys, os, subprocess, contextlib, io
sys.argv = ['x', '7']
with contextlib.redirect_stdout(io.StringIO()):
    import mockup_v7 as V
import cell_en as C
from cell_en import _t, inter_w, NUM, SANS, SERIF, ink, CW, CH, XL, XR, Y_TOP, Y_BAND, Y_BASE, SQ, CX, CJK_DROP, WMEN
from PIL import ImageFont
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, RED_PALE, GOLD = '#C0392B', '#F4D9D3', '#8A6A22'
TINT_A, FILL_S, WM_A, WM_S = C.TINT_A, C.FILL_S, C.WM_A, C.WM_S
EN = "Inter, 'Noto Sans CJK SC'"
OFF = {'建': 'Establish', '除': 'Remove', '满': 'Full', '平': 'Balance', '定': 'Stable', '执': 'Initiate',
       '破': 'Destruction', '危': 'Danger', '成': 'Success', '收': 'Receive', '开': 'Open', '闭': 'Close'}
STEM = dict(zip('甲乙丙丁戊己庚辛壬癸', ['Wood', 'Wood', 'Fire', 'Fire', 'Earth', 'Earth', 'Metal', 'Metal', 'Water', 'Water']))
ANI = dict(zip('子丑寅卯辰巳午未申酉戌亥', ['Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake', 'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig']))
AV = {'冲': 'Clash', '岁破': 'Year Breaker', '月破': 'Month Breaker'}
JC_GOOD = '除危定执成开'
COL = {'bad': '#7D786F', 'mid': '#B5B0A6', 'good': '#B39552'}
_IR = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 200)
_IS = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 200)
def wr(s, size, f=_IR): return f.getlength(s) / 200 * size

def simp_lun(raw):
    if '月' in raw:
        mo, d = raw.split('月'); return mo + '月' if d == '初一' else d
    return raw
def reasons(d): return [AV[a] for a in d['hard'] if not (a == '月破' and d['jx'] == '破')]   # 月破日建除必为破, 不重复

def watermark(o, seals, zc, k=1.0):
    n = len(seals); peak = any(p for _, p in seals); wc = WM_S if peak else WM_A
    if n == 1:
        ch, _ = seals[0]; e1, e2 = WMEN[ch]
        gh, es, ls, pitch = 30 * k, 7.0 * k, 1.4 * k, 7.8 * k
        top = zc - (gh + 3 + pitch * 2) / 2
        o.append(_t(CX, top + gh / 2 + 0.5, ch, gh, wc, SERIF, 700, 'middle', central=True))
        for i, e in enumerate((e1, e2)):
            o.append(_t(CX + ls / 2, top + gh + 3 + pitch * (i + 1) - 1.6, e, es, wc, NUM, 700, 'middle', ls))
    elif n in (2, 3):
        gh, es = ((16, 6.5) if n == 2 else (13, 5.5)); gh, es = gh * k, es * k
        ls, rowh, gap = 0.4, (22 if n == 2 else 16.5) * k, 3.5 * k
        ew = max(inter_w(WMEN[c][1], es, ls) for c, _ in seals) - ls
        x0 = CX - (gh + gap + ew) / 2; top = zc - rowh * n / 2; cap = 0.727 * es
        for i, (ch, _) in enumerate(seals):
            yc = top + rowh * i + rowh / 2
            it, ib = ink(ch, gh); base = yc - (it + ib) / 2
            o.append(_t(x0 + gh / 2, base, ch, gh, wc, SERIF, 700, 'middle'))
            e1, e2 = WMEN[ch]; pitch = es * 1.3
            o.append(_t(x0 + gh + gap, yc - pitch / 2 + cap / 2, e1, es, wc, NUM, 700, 'start', ls))
            o.append(_t(x0 + gh + gap, yc + pitch / 2 + cap / 2, e2, es, wc, NUM, 700, 'start', ls))

def status(o, d, x, y, sq=SQ):
    if d['hard']: o.append(_t(x + sq / 2, y + sq / 2, '×', 15 * sq / SQ, INK, NUM, 700, 'middle', central=True))
    elif d['tier'] in ('大吉', '吉'):
        big = d['tier'] == '大吉'
        o.append(f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" fill="{RED if big else RED_PALE}"/>')
        o.append(_t(x + sq / 2, y + sq / 2, '吉', 11 * sq / SQ, '#FFFFFF' if big else RED, SANS, 700, 'middle', central=True))

def cell(ox, oy, s, d, var):
    o = []
    seals = d['seals']; peak = any(p for _, p in seals); n = len(seals)
    if seals: o.append(f'<rect width="{CW}" height="{CH}" fill="{FILL_S if peak else TINT_A}"/>')
    jx, gz = d['jx'], d['gz']; jc = RED if jx in JC_GOOD else INK
    lun = simp_lun(d['lun']); jq = d['lun'] in V.R.JIEQI_LABELS.values()
    lc = INK if jq else (GOLD if d['fest'] else '#8F8A80')
    gz_en = f'{STEM[gz[0]]} {ANI[gz[1]]}'; dd = str(d['day']); rs = reasons(d)
    if var == 1:   # ---------- ① 位置全不动, 只调字号; 英文贴在各自中文旁 ----------
        watermark(o, seals, 48.5, 1.0)
        o.append(_t(XL, Y_BAND, dd, 16, INK, NUM, 700, ls=-0.35))
        jx_x = XL + inter_w(dd, 16, -0.35) + 2
        o.append(_t(jx_x, Y_BAND - CJK_DROP * 7.5, jx, 7.5, jc, SANS))
        marks = d['marks'][:2]
        for j, (t, k) in enumerate(marks):
            o.append(_t(54, Y_BAND - CJK_DROP * 7 - (len(marks) - 1 - j) * 7.5, t, 7, COL[k], SANS, 300, 'end'))
        status(o, d, XR - SQ, Y_TOP)
        o.append(_t(XL, 28, OFF[jx], 6, jc, NUM, 500))                        # 建除英文: 日期正下
        ry = 35 if rs and wr(OFF[jx], 6) + 3 + wr(rs[0], 6) > XR - XL else 28
        for j, t in enumerate(rs): o.append(_t(XR, ry + j * 7, t, 6, '#7D786F', NUM, 400, 'end'))   # 避因: × 正下
        o.append(_t(XL, Y_BASE - CJK_DROP * 7.5, lun, 7.5, lc, SANS, 700 if jq else 400))
        o.append(_t(XR, 77, gz_en, 5.5, GRAY, NUM, 400, 'end'))                 # 干支英文: 干支正上
        o.append(_t(XR, Y_BASE - CJK_DROP * 8.5, gz, 8.5, INK, SANS, 400, 'end'))
    elif var == 2:  # ---------- ② 换两处: 干支 ↔ 建除 (干支上到日期旁, 建除下到右下) ----------
        watermark(o, seals, 48.5, 1.0)
        o.append(_t(XL, Y_BAND, dd, 16, INK, NUM, 700, ls=-0.35))
        gx = XL + inter_w(dd, 16, -0.35) + 2.5
        for i, ch in enumerate(gz):
            yb = 11.3 + i * 8.3
            o.append(_t(gx, yb, ch, 7.5, INK, SANS, 400))
            o.append(_t(gx + 8.5, yb - 0.4, (STEM if i == 0 else ANI)[ch], 5.5, GRAY, NUM, 400))
        status(o, d, XR - SQ, Y_TOP)
        o.append(_t(XL, 29.5, lun, 7, lc, SANS, 700 if jq else 400))           # 农历: 原干支行 → 第二行
        marks = d['marks'][:2]
        if marks:
            o.append(f'<text x="{XR}" y="29.5" font-size="6.5" font-family="{SANS}" text-anchor="end" font-weight="300">' + ' '.join(
                f'<tspan fill="{COL[k]}">{t}</tspan>' for t, k in marks) + '</text>')
        for j, t in enumerate(rs[::-1]): o.append(_t(XL, 77.5 - j * 7, t, 6, '#7D786F', NUM, 400))
        o.append(_t(XR, 77.5, jx, 8.5, jc, SANS, 700, 'end'))
        o.append(_t(XR, Y_BASE - 0.5, OFF[jx], 6, jc, NUM, 500, 'end'))
    else:           # ---------- ③ 全新: 状态领头, 日期落右下 ----------
        watermark(o, seals, 48.5, 1.0)
        status(o, d, XL, Y_TOP, 14)                                             # 吉/× 左上, 先读吉凶
        ox_ = XL + 17 if (d['hard'] or d['tier'] in ('大吉', '吉')) else XL
        o.append(_t(ox_, 11.5, jx, 8.5, jc, SANS, 700))                         # 建除 中上英下
        o.append(_t(ox_, 18.3, OFF[jx].upper(), 5, jc, NUM, 600, ls=0.4))
        o.append(_t(XR, 11.5, lun, 7, lc, SANS, 700 if jq else 400, 'end'))     # 农历 右上
        marks = d['marks'][:2]; mw = len(marks) * 12 + (len(marks) - 1) * 1.5
        rtxt = ' · '.join(rs); rw = wr(rtxt, 5.5) + 0.2 * len(rtxt)
        if rs: o.append(_t(XL, 26.5, rtxt, 5.5, '#7D786F', NUM, 400, ls=0.2))
        if marks:                                                               # 冲合: 放得下就在第二行, 否则往下让
            ow = ox_ + wr(OFF[jx].upper(), 5, _IS) + 0.4 * len(OFF[jx])
            my = 18.3 if ow + 3 < XR - mw else (26.5 if not rs or XL + rw + 3 < XR - mw else 33.5)
            o.append(f'<text x="{XR}" y="{my}" font-size="6" font-family="{SANS}" text-anchor="end" font-weight="300">' + ' '.join(
                f'<tspan fill="{COL[k]}">{t}</tspan>' for t, k in marks) + '</text>')
        o.append(_t(XL, Y_BASE - CJK_DROP * 9, gz, 9, INK, SANS, 400))          # 干支 左下
        o.append(_t(XL, 77, gz_en, 5.5, GRAY, NUM, 400))
        o.append(_t(XR + 0.5, Y_BASE, dd, 22, INK, NUM, 700, 'end', -0.6))      # 日期 右下 大字
    o.append(f'<rect width="{CW}" height="{CH}" fill="none" stroke="{HAIR}" stroke-width="0.5"/>')
    return f'<g transform="translate({ox},{oy}) scale({s})">' + ''.join(o) + '</g>'

def data(iso):
    v = V.days[iso]; seals = V.sx.get(iso, {})
    ks = sorted(seals, key=lambda k: (not seals[k], '天乙九天生门'.index(k)))
    return dict(day=int(iso[8:]), jx=v['jx'], tier=v['tier'], hard=v.get('hard', []), gz=v['gz'], lun=v['lun'],
                fest=v['lun'].endswith('初一') or v['lun'] == '十五',
                marks=[(t.replace('×', ''), k) for t, k in v['marks']], seals=[(V.CH[k], seals[k]) for k in ks])
FULL = dict(day=28, jx='破', tier='吉', hard=['冲', '月破'], gz='己巳', lun='六月初一', fest=True,
            marks=[('冲亥', 'bad'), ('合申', 'good')], seals=[('符', True), ('天', False), ('生', False)])
SAMPLES = [(FULL, '最满（虚构）'), (data('2027-05-01'), '双类高峰 05-01'), (data('2027-07-22'), '高峰 07-22'),
           (data('2027-06-15'), '高峰+岁破 06-15'), (data('2027-07-10'), '三胜+冲合 07-10'),
           (data('2027-07-09'), '破+岁破 07-09'), (data('2027-07-25'), '冲日 07-25'), (data('2027-07-07'), '节气 07-07')]

o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=EN, ls=0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
T(30, 30, '日格三级方案 · 外框 76×90 不变 · 放大 1.25 倍（最下一行为实际大小）', 12, INK, 700, fam=SANS)
NOTE = {1: '① 只调字号：所有元素原位，英文贴在各自中文旁（建除英文在日期下、避因在 × 下、干支英文在干支上）。日期 17→16，建除 8→7.5，冲合 8→7。水印与中文版同大',
        2: '② 换两处位置：干支（中英）上移到日期旁，建除（中英）下移到右下；农历移到第二行，与冲合同行；避因在左下',
        3: '③ 全新设计：左上先读吉凶（吉/×）与建除，日期改为右下大字（22pt），干支中英落左下，农历与冲合在右上'}
S1, y0 = 1.25, 50
for r in (1, 2, 3):
    yy = y0 + (r - 1) * 138
    T(30, yy, NOTE[r], 7.5, GRAY, fam=SANS)
    for i, (d, lab) in enumerate(SAMPLES):
        o.append(cell(30 + i * CW * S1, yy + 7, S1, d, r))
for i, (d, lab) in enumerate(SAMPLES): T(30 + i * CW * S1 + 2, y0 + 3 * 138 - 8, lab, 7, SOFT, fam=SANS)
yy = y0 + 3 * 138
for j, r in enumerate((1, 2, 3)):
    T(30 + j * 262, yy + 6, f'{"①②③"[j]} · 实际大小', 7.5, GRAY, fam=SANS)
    for i in range(3): o.append(cell(30 + j * 262 + i * 78, yy + 10, 1.0, SAMPLES[i][0], r))
T(30, 589, '字号（A4 母版）：英文 5–6pt，缩到 A5 约 3.5–4.2pt；v21 规则是信息字 ≥ 8pt（A5 ≈ 5.7pt）', 7, RED, fam=SANS)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="842pt" height="595pt" viewBox="0 0 842 595">'
       f'<rect width="842" height="595" fill="{PAPER}"/>' + ''.join(o) + '</svg>')
open('pages_en/cellmock2.html', 'w', encoding='utf-8').write(
    '<!doctype html><meta charset="utf-8"><style>@page{size:842pt 595pt;margin:0}html,body{margin:0}svg{display:block}</style>' + svg)
subprocess.run(['google-chrome', '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                '--print-to-pdf=pages_en/cellmock2.pdf', 'file://' + os.path.abspath('pages_en/cellmock2.html')], check=True, capture_output=True)
subprocess.run(['pdftoppm', '-r', '170', '-png', '-singlefile', 'pages_en/cellmock2.pdf', 'prev_en/cellmock2'], check=True, capture_output=True)
print('ok')
