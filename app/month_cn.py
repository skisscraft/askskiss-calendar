#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v10 月页 (自渲染 SVG→PDF)。用法: python3 month_v10.py <月>
改动: 去英文(周五), 个人信息与月摘要移到左上, 飞星移右栏顶, 图例移到前置说明页,
右栏行内各列 (日期|星期|吉|建除|宜事图标|吉格|时辰|方位) 统一对齐。"""
import sys, os, subprocess, contextlib, io
M = int(sys.argv[1]) if len(sys.argv) > 1 else 1
sys.argv = sys.argv[:1] + [str(M)]
with contextlib.redirect_stdout(io.StringIO()):
    import mockup_v7 as V
R = V.R
import cell_svg as C
import cell_e as CE
from cell_svg import _t, inter_w, NUM, SANS, SERIF
from icons import icon, yiji_of
from summary import month_summary
from copytext import C as CP
from topbar import topbar
from datetime import date
from PIL import ImageFont
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, RED_PALE, GOLD, GOLD_L = '#C0392B', '#F4D9D3', '#8A6A22', '#B39552'
TINT_A, FILL_S = C.TINT_A, C.FILL_S
WDC = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
days, sx = V.days, V.sx
GX, GY, CWd, CHd = 30, 130, C.CW, C.CH
SX, SW = 576, 236
# 右栏列 (相对 SX)
C_DATE, C_SEAL, C_JI, C_JC, C_ICON, C_GE, C_HR, C_DIR = 20, 25, 66, 80, 96, 168, 189.5, 218
IC_SZ, IC_P = 7.6, 8.6                     # 宜忌图标: 预留 8 个 (96 → 165)
o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=SANS, ls=0.0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
def R_(x, y, w, h, fill=None, stroke=None, sw=0.5):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '') + '/>')
_RF = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 100, index=2)
def wrap(text, size, width):
    lines, cur = [], ''
    for ch in text:
        if _RF.getlength(cur + ch) / 100 * size > width and cur:
            if ch in '，。；、': cur += ch; ch = ''
            lines.append(cur); cur = ch
        else: cur += ch
    return lines + ([cur] if cur else [])

mkeys = sorted(k for k, v in days.items() if v['y'] == 2027 and v['m'] == M)
keys = sorted(k for k in sx if k in mkeys)
avoid = {k: V.hard_avoid(k, days[k]['gz']) for k in mkeys}

# ================= 左上: 本人 + 月名 + 摘要 =================
o.append(topbar())
nm = R.MON_CN[M - 1]
import header2 as H
_BF, _RF2 = H._CB, H._CR
H.label_svg(nm, True, T)
x = H.TX
md = sorted(d for d in V.month_dates() if d.month == M)
gz = R.MON_GZ[M - 1]
best = next((k for k in keys if any(sx[k].values()) and not avoid[k]), next((k for k in keys if not avoid[k]), None))
n_dj = sum(days[k]['tier'] == '大吉' and not avoid[k] for k in mkeys)
s1, s2 = month_summary(gz, len(keys), f'{M} 月 {int(best[8:])} 日' if best else None, n_dj, sum(bool(avoid[k]) for k in mkeys))
from lunar_python import Solar as _S
def _lun(d_):
    l_ = _S.fromYmd(d_.year, d_.month, d_.day).getLunar(); return f'{l_.getMonthInChinese()}月{l_.getDayInChinese()}'
s1 = CP(f'M{M:02d}.summary', s1)
l1 = f'{gz}月 · {_lun(md[0])} — {_lun(md[-1])}'
y1, sl, sz2, y3 = H.block(_BF, 10, l1, s1, _RF2, True)
R_(x, H.TOP + 0.4, 8, 8, RED)
rest = l1[len(gz) + 1:]
o.append(f'<text x="{x + 14}" y="{y1}" font-family="{SANS}" font-size="10" letter-spacing="1.2">'
         f'<tspan fill="{INK}" font-weight="700">{gz}月</tspan><tspan fill="{GRAY}" font-size="9.5" font-weight="400">{rest}</tspan></text>')
for yy_, tx_ in sl: T(x, yy_, tx_, sz2, INK, 400)
T(x, y3, s2, 8.5, SOFT)

# ================= 右栏顶: 本月方位 =================
mt = V.meta[M]; doors, nums = mt['doors'], mt['nums']
SIMP = {'開': '开', '傷': '伤', '驚': '惊'}; GOODN = set('1689'); GOODD = set('开休生')
cs = 20; gx, gy = SX, 46                   # 顶在左上细线 (y=40) 之下
cxn = gx + cs * 1.5
o.append(f'<path d="M{cxn - 4} {gy + cs * 3} L{cxn + 4} {gy + cs * 3} L{cxn} {gy + cs * 3 + 5.5} Z" fill="{FAINT}"/>')  # 指北
for idx, pal in enumerate(R.GRID_POS):
    xx, yy = gx + (idx % 3) * cs, gy + (idx // 3) * cs
    xx, yy, ci = xx + 1, yy + 1, cs - 2                                 # 九个分开的格子 (间隔 2pt)
    if pal == 5:
        R_(xx, yy, ci, ci, '#E6E2DB'); T(xx + ci / 2, yy + 13, nums[5], 10, GRAY, 700, 'middle', NUM); continue
    R_(xx, yy, ci, ci, RED_PALE if pal == 6 else '#F1EEE8')
    n = nums[pal]; good = n in GOODN
    T(xx + ci / 2, yy + 8.5, n, 10 if good else 8.5, INK if good else FAINT, 700 if good else 400, 'middle', NUM)
    dr = SIMP.get(doors[pal], doors[pal])
    T(xx + ci / 2, yy + 17, dr, 8, GOLD if dr in GOODD else FAINT, 400, 'middle')
kx = gx + cs * 3 + 18                     # 四行等距: 首行字顶 = 方格顶, 末行字底 = 方格底
for i, (a_, b_) in enumerate([('本月方位', ''), ('旺方', '西北'), ('命宫', __import__('profile').P['destiny']), ('忌动土', '北 西 西南 东北')]):
    yb = gy + 7.2 + i * 17.3
    if i == 0: T(kx, yb, a_, 8, SOFT, 400, ls=2)
    else: T(kx, yb, a_, 8, SOFT); T(kx + 32, yb, b_, 9, INK)

# ================= 月格 =================
for i, nmw in enumerate('一二三四五六日'):
    R_(GX + i * CWd, 116, CWd, 14, INK); T(GX + i * CWd + CWd / 2, 126.3, nmw, 8, '#FFFFFF', 700, 'middle')
def cell_data(dt):
    v = days[dt.isoformat()]; seals = sx.get(dt.isoformat(), {})
    ks = sorted(seals, key=lambda k: (not seals[k], '天乙九天生门'.index(k)))
    hl = 'jq' if dt in R.JIEQI_LABELS else ('fest' if (dt in R.FESTIVALS or v['lun'] in ('初一', '十五')) else None)
    return dict(day=dt.day, jx=v['jx'], tier=v['tier'], hard=avoid.get(dt.isoformat()) or [],
                marks=[(t.replace('×', ''), k) for t, k in v['marks']][:2], lun=CE.simp_lun(v['lun']), lun_hl=hl, gz=v['gz'],
                seals=[(V.CH[k], seals[k]) for k in ks])
for i, dt in enumerate(V.month_dates()):
    fx, fy = GX + (i % 7) * CWd, GY + (i // 7) * CHd
    if dt.month != M: R_(fx, fy, CWd, CHd, None, HAIR); continue
    o.append(CE.cell_e(fx, fy, 1.0, cell_data(dt), 'V', en=False))

# ================= 右栏: 行 =================
def ji_mark(k, y, pk=False, xj=None):
    v = days[k]; xj = SX + C_JI if xj is None else xj
    if avoid[k]: T(xj + 5.5, y, '×', 11, INK, 700, 'middle', NUM)
    elif v['tier'] in ('大吉', '吉'):
        dj = v['tier'] == '大吉'
        R_(xj, y - 9, 11, 11, RED if dj else ('#FFFFFF' if pk else RED_PALE)); T(xj + 5.5, y - 0.6, '吉', 8, '#FFFFFF' if dj else RED, 700, 'middle')
    T(xj + 14, y, v['jx'], 8, RED if v['jx'] in V.JC_GOOD else INK)
def yiji(k, y, x0, bg=PAPER):
    """宜忌实心图标: 红=宜 黑=忌, 只放相关类别"""
    for j, (n, t) in enumerate(yiji_of(date.fromisoformat(k))):
        o.append(icon(n, x0 + j * IC_P, y - 7.3, IC_SZ, RED if t == '宜' else INK, bg=bg))
TAG = 8                                                     # 吉格标签: 全书统一 8pt 粗体 · 浅金底 · 金色细框
def tag(x, y, g):
    R_(x - 2, y - TAG * 0.98, TAG * 2 + 4, TAG * 1.36, TINT_A, GOLD_L, 0.5); T(x, y, g, TAG, GOLD, 700)
def hour_cols(y, g, sl, size, col, w, tag_bg=None):
    tag(SX + C_GE, y, g); T(SX + C_HR, y, V.hh(sl[0]), size, col, w, fam=NUM); T(SX + C_DIR, y, sl[1], size, col, w)

T(SX, 127, '本月三胜日', 11, INK, 700)
T(SX + SW, 126.5, '宜忌 · 吉时 · 背靠方位', 8, SOFT, 400, 'end', ls=1)
R_(SX, 133, SW, 0.5, INK)
if not keys: T(SX, 152, CP('R.NONE'), 8.5, GRAY)
y = 153 + (0 if keys else 22); pitch = max(34, min(38, 300 // max(1, len(keys))))
inv = {v_: k_ for k_, v_ in V.CH.items()}
_K = {'符': 'FU', '天': 'TIAN', '生': 'SHENG'}
KW = {c: [CP(f'R.{k}.kw{i}') for i in (1, 2, 3)] for c, k in _K.items()}      # 文案稿
ZHU = {c: CP(f'R.{k}.theme') for c, k in _K.items()}
TXT_PEAK, TXT_CLASH = CP('R.PEAK'), CP('R.CLASH')
_used = {}
for i, k in enumerate(keys):
    seals = sx[k]; cs_ = V.seal_list(seals); pk = any(seals.values())
    rbg = FILL_S if pk else TINT_A
    R_(SX - 4, y - 15.5, SW + 8, min(34, pitch - 2.5), rbg)
    d = date.fromisoformat(k)
    T(SX + C_DATE, y, str(d.day), 16, INK, 700, 'end', NUM, -0.3)
    for j, c in enumerate(cs_):                                    # 方印移到第一行
        R_(SX + C_SEAL + j * 12.5, y - 9.5, 11, 11, '#FFFFFF' if pk else FILL_S)
        T(SX + C_SEAL + j * 12.5 + 5.5, y - 1.1, c, 8, GOLD, 700, 'middle', SERIF)
    ji_mark(k, y, pk)
    if pk: T(SX + C_DATE, y + 14, '高峰', 8, INK, 700, 'end')
    yiji(k, y, SX + C_ICON, rbg)
    if avoid[k]:
        main, sub = TXT_CLASH, ''
        T(SX + C_GE, y, '× ' + ' '.join({'冲': '冲日支'}.get(a, a) for a in avoid[k]), 8.5, INK, 700)
    else:
        kws = []
        for c in cs_:                                             # 同类同月第 1/2/3 次出现 → 第 1/2/3 组
            n_ = _used.get(c, 0); _used[c] = n_ + 1; kws.append(KW[c][n_ % 3])
        if pk: main, sub = TXT_PEAK, kws[0]
        elif len(cs_) == 1: main, sub = kws[0], ZHU[cs_[0]]
        else: main, sub = '；'.join(kws), ''
        face = V.FACE2[cs_[0]]; hs = V.top_hours(k, face)
        if hs: g, sl = hs[0]; hour_cols(y, g, sl, 8.5, INK if pk else GOLD, 700, '#FFFFFF' if pk else TINT_A)
    o.append(f'<text x="{SX + C_SEAL}" y="{y + 14}" font-family="{SANS}" font-size="8.5"><tspan fill="{INK}">{main}</tspan>'
             + (f'<tspan fill="{GRAY if pk else SOFT}" font-size="8">　{sub}</tspan>' if sub else '') + '</text>')
    y += pitch
# 通书吉日
y2 = y - 2
room = int((574 - (y2 + 34)) // 17) + 1
cand = [k for k in mkeys if k not in sx and days[k]['tier'] in ('大吉', '吉') and not avoid[k]]
cand.sort(key=lambda k: (days[k]['tier'] != '大吉', k)); pick = sorted(cand[:max(room, 0)])
if pick:
    T(SX, y2 + 8, '通书吉日', 11, INK, 700); T(SX + SW, y2 + 7.5, '八字喜用 · 建除 · 冲合', 8, SOFT, 400, 'end', ls=1)
    R_(SX, y2 + 14, SW, 0.5, INK); yy = y2 + 32
    for k in pick:
        T(SX + C_DATE, yy, str(int(k[8:])), 10, INK, 700, 'end', NUM)
        ji_mark(k, yy, xj=SX + C_SEAL); yiji(k, yy, SX + C_SEAL + 14 + 8 + 8)
        g, sl = V.best_hour(k)
        if sl: hour_cols(yy, g, sl, 8, GOLD, 400)
        R_(SX, yy + 6, SW, 0.3, HAIR)
        yy += 17

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="842pt" height="595pt" viewBox="0 0 842 595">'
       f'<rect width="842" height="595" fill="{PAPER}"/>' + ''.join(o) + '</svg>')
os.makedirs('pages_cn', exist_ok=True); os.makedirs('prev_cn', exist_ok=True)
base = f'pages_cn/{M:02d}'
open(base + '.html', 'w', encoding='utf-8').write(
    f'<!doctype html><meta charset="utf-8"><style>@page{{size:842pt 595pt;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>{svg}')
import out as _OUT; _OUT.emit(f'{base}.html', f'prev_cn/{M:02d}')
print('ok', M, len(keys), s1, s2)
