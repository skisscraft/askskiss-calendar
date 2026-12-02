#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""英文版月页 MOCKUP (基于 month_v19.py)。用法: python3 month_en.py <月>
原则: 版式/颜色/印章/数据不变; 句子与标签换英文; 作为符号的中文保留:
  保留: 方印 符天生 · 格内水印 · 吉印 · 建除单字 · 冲合害伏 · 干支 · 吉格标签 返首/跌穴/守门 · 方位盘门字
  英文: 月名/星期 · 农历与节气 · 摘要 · 栏目标题 · 关键词组 · 方位 · 高峰/逢冲说明"""
import sys, os, subprocess, contextlib, io
M = int(sys.argv[1]) if len(sys.argv) > 1 else 7
sys.argv = sys.argv[:1] + [str(M)]
with contextlib.redirect_stdout(io.StringIO()):
    import mockup_v7 as V
R = V.R
import cell_en as C
import cell_e as CE
from en_copy import E
from topbar_en import topbar_en
from cell_en import _t, inter_w, NUM, SANS, SERIF
from icons import icon, yiji_of
from datetime import date, timedelta
from PIL import ImageFont
INK, GRAY, FAINT, HAIR, PAPER, SOFT = '#141414', '#6E6A63', '#B5B0A6', '#E6E2DB', '#FCFBF8', '#9A958C'
RED, RED_PALE, GOLD, GOLD_L = '#C0392B', '#F4D9D3', '#8A6A22', '#B39552'
TINT_A, FILL_S = C.TINT_A, C.FILL_S
EN = "Inter, 'Noto Sans CJK SC'"                   # 英文为主, 夹带的干支自动回落到思源
days, sx = V.days, V.sx
GX, GY, CWd, CHd = 30, 130, C.CW, C.CH
SX, SW = 576, 236
C_DATE, C_SEAL, C_JI, C_JC, C_ICON, C_GE, C_HR, C_DIR = 20, 25, 66, 80, 96, 168, 189.5, 218
IC_SZ, IC_P = 7.6, 8.6

# ---------------- 英文词表 (mockup 草案, 待文案稿确认) ----------------
MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
MON3 = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
WK = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
DIR = {'北': 'N', '南': 'S', '东': 'E', '西': 'W', '东北': 'NE', '东南': 'SE', '西北': 'NW', '西南': 'SW', '中': 'C'}
JQ = {'小寒': 'Minor Cold', '大寒': 'Major Cold', '立春': 'Spring Begins', '雨水': 'Rain Water', '惊蛰': 'Insects Wake',
      '春分': 'Spring Equinox', '清明': 'Clear & Bright', '谷雨': 'Grain Rain', '立夏': 'Summer Begins', '小满': 'Grain Fills',
      '芒种': 'Grain in Ear', '夏至': 'Summer Solstice', '小暑': 'Minor Heat', '大暑': 'Major Heat', '立秋': 'Autumn Begins',
      '处暑': 'Heat Ends', '白露': 'White Dew', '秋分': 'Autumn Equinox', '寒露': 'Cold Dew', '霜降': 'Frost',
      '立冬': 'Winter Begins', '小雪': 'Minor Snow', '大雪': 'Major Snow', '冬至': 'Winter Solstice'}
FEST = {'腊八': 'Laba', '除夕': "New Year's Eve", '元宵': 'Lantern Fest.', '端午': 'Dragon Boat', '七夕': 'Qixi',
        '中秋': 'Mid-Autumn', '重阳': 'Double Ninth'}
CNUM = {c: i for i, c in enumerate('〇一二三四五六七八九')}
def lunar_md(s):
    """'六月初二' / '初二' (当月) → (月, 日)"""
    mo = None
    if '月' in s:
        a, s = s.split('月'); a = a.replace('闰', '').replace('正', '一').replace('冬', '十一').replace('腊', '十二')
        mo = 10 + CNUM.get(a[-1], 0) if a.startswith('十') and len(a) > 1 else (10 if a == '十' else CNUM[a])
    if s[0] == '初': d = CNUM[s[1]] if s[1] != '十' else 10
    elif s[0] == '十': d = 10 + (CNUM[s[1]] if len(s) > 1 else 0)
    elif s[0] == '廿': d = 20 + (CNUM[s[1]] if s[1] != '十' else 0)
    elif s[0] == '三': d = 30
    else: d = None
    return mo, d
_last_mo = [None]
STEM_EL = dict(zip('甲乙丙丁戊己庚辛壬癸', ['Wood','Wood','Fire','Fire','Earth','Earth','Metal','Metal','Water','Water']))
ANIMAL = dict(zip('子丑寅卯辰巳午未申酉戌亥', ['Rat','Ox','Tiger','Rabbit','Dragon','Snake','Horse','Goat','Monkey','Rooster','Dog','Pig']))
def gz_en(g): return f'{STEM_EL[g[0]]} {ANIMAL[g[1]]}'
def lun_cn(dt, raw):
    """JY 式简化农历: 只写日 (廿四); 初一写「六月初一」; 节气原样"""
    if raw in JQ: return raw
    if '月' in raw:
        mo, d = raw.split('月'); return mo + '月' if d == '初一' else d
    if raw == '初一':
        from lunar_python import Solar
        return Solar.fromYmd(dt.year, dt.month, dt.day).getLunar().getMonthInChinese() + '月'
    return raw
def lun_en(dt, raw):
    if raw in JQ: return JQ[raw]
    if dt in R.FESTIVALS: return FEST.get(R.FESTIVALS[dt], raw)
    mo, d = lunar_md(raw)
    if mo is None:                                   # '初一' 等: 月份从前一日推
        from lunar_python import Solar
        mo = abs(Solar.fromYmd(dt.year, dt.month, dt.day).getLunar().getMonth())
    if d == 1: return 'New Moon'
    if d == 15: return 'Full Moon'
    return f'L{mo}·{d}'

TG_EN = {'正官': 'Direct Officer', '七杀': 'Seven Killings', '正印': 'Direct Resource', '偏印': 'Indirect Resource',
         '劫财': 'Rob Wealth', '比肩': 'Friend', '食神': 'Eating God', '伤官': 'Hurting Officer',
         '正财': 'Direct Wealth', '偏财': 'Indirect Wealth'}
SUMMARY = {m: E(f'M{m:02d}.summary') for m in range(1, 13)}
_K = {'符': 'FU', '天': 'TIAN', '生': 'SHENG'}
KW = {c: [E(f'R.{k}.kw{i}') for i in (1, 2, 3)] for c, k in _K.items()}
ZHU = {c: E(f'R.{k}.theme') for c, k in _K.items()}
TXT_PEAK, TXT_CLASH = E('R.PEAK'), E('R.CLASH')
AVOID = {'冲': 'Clash', '岁破': 'Year Breaker', '月破': 'Month Breaker'}

o = []
def T(x, y, s, size, fill=INK, w=400, anchor='start', fam=EN, ls=0.0): o.append(_t(x, y, s, size, fill, fam, w, anchor, ls))
def R_(x, y, w, h, fill=None, stroke=None, sw=0.5):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '') + '/>')
_IR = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 200)
def w_en(s, size): return _IR.getlength(s) / 200 * size

mkeys = sorted(k for k, v in days.items() if v['y'] == 2027 and v['m'] == M)
keys = sorted(k for k in sx if k in mkeys)
avoid = {k: V.hard_avoid(k, days[k]['gz']) for k in mkeys}

# ================= 顶栏 =================
o.append(topbar_en())

# ================= 左上: 月名 + 摘要 (header2 固定几何, 与中文版同位) =================
import header2 as H
H.label_svg(f'{M:02d}', False, T)
md = sorted(d for d in V.month_dates() if d.month == M)
gz = R.MON_GZ[M - 1]
best = next((k for k in keys if any(sx[k].values()) and not avoid[k]), next((k for k in keys if not avoid[k]), None))
n_dj = sum(days[k]['tier'] == '大吉' and not avoid[k] for k in mkeys); n_av = sum(bool(avoid[k]) for k in mkeys)
s1 = SUMMARY.get(M, '[Month summary — to be translated]')
s2 = ((f'3 Victory Days ×{len(keys)}' + (f' · best {int(best[8:])} {MON3[M-1]}' if best else '')) if keys else 'No 3 Victory Days') \
     + (' · ' + (f'Excellent ×{n_dj}' if n_dj else 'no Excellent day')) + (f' · avoid ×{n_av}' if n_av else ' · nothing to avoid')
_j0 = date.fromisoformat(V.JIE[M][0]); _j1 = date.fromisoformat(V.JIE[M + 1][0]) - timedelta(1)
l1 = f'{gz_en(gz).upper()}  ·  {_j0.day} {MON3[_j0.month-1]} – {_j1.day} {MON3[_j1.month-1]}'
x = H.TX
y1, sl, sz1, y3 = H.block(H._IB, 12, 'September', s1, H._IR, False)
R_(x, H.TOP + 0.4, 8, 8, RED)
o.append(f'<text x="{x + 14}" y="{y1}" font-family="{EN}" font-size="9.5" letter-spacing="0.6">'
         f'<tspan fill="{INK}" font-weight="700" font-size="12" letter-spacing="0.2">{MON[M - 1]}</tspan><tspan>   </tspan><tspan fill="{INK}" font-weight="700">{gz} </tspan><tspan fill="{INK}" font-weight="700" letter-spacing="1">{l1.split("  ·  ")[0]}</tspan><tspan fill="{GRAY}" font-size="9">  ·  {l1.split("  ·  ")[1]}</tspan></text>')
for yy_, tx_ in sl: T(x, yy_, tx_, sz1, INK, 400)
T(x, y3, s2, 8, SOFT, 400, ls=0.3)

# ================= 右栏顶: 本月方位 =================
mt = V.meta[M]; doors, nums = mt['doors'], mt['nums']
SIMP = {'開': '开', '傷': '伤', '驚': '惊'}; GOODN = set('1689'); GOODD = set('开休生')
cs = 20; gx, gy = SX, 46
cxn = gx + cs * 1.5
o.append(f'<path d="M{cxn - 4} {gy + cs * 3} L{cxn + 4} {gy + cs * 3} L{cxn} {gy + cs * 3 + 5.5} Z" fill="{FAINT}"/>')
for idx, pal in enumerate(R.GRID_POS):
    xx, yy = gx + (idx % 3) * cs, gy + (idx // 3) * cs
    xx, yy, ci = xx + 1, yy + 1, cs - 2                                 # 九个分开的格子 (间隔 2pt)
    if pal == 5:
        R_(xx, yy, ci, ci, '#E6E2DB'); T(xx + ci / 2, yy + 13, nums[5], 10, GRAY, 700, 'middle', NUM); continue
    R_(xx, yy, ci, ci, RED_PALE if pal == 6 else '#F1EEE8')
    n = nums[pal]; good = n in GOODN
    T(xx + ci / 2, yy + 8.5, n, 10 if good else 8.5, INK if good else FAINT, 700 if good else 400, 'middle', NUM)
    dr = SIMP.get(doors[pal], doors[pal])
    T(xx + ci / 2, yy + 17, dr, 8, GOLD if dr in GOODD else FAINT, 400, 'middle', SANS)
kx = gx + cs * 3 + 18
for i, (a_, b_) in enumerate([(E('U.M.DIR'), ''), (E('U.M.WEALTH'), 'NW'), (E('U.M.LP'), DIR[__import__('profile').P['destiny']]), (E('U.M.DIG'), '× N · W · SW · NE')]):
    yb = gy + 7.2 + i * 17.3
    if i == 0: T(kx, yb, a_, 7.5, SOFT, 400, ls=1.5)
    else: T(kx, yb, a_, 8, SOFT); T(kx + 67, yb, b_, 9, INK, 600)

# ================= 月格 =================
for i, nmw in enumerate(WK):
    R_(GX + i * CWd, 116, CWd, 14, INK); T(GX + i * CWd + CWd / 2, 126, nmw, 7.5, '#FFFFFF', 700, 'middle', NUM, 1.2)
def cell_data(dt):
    v = days[dt.isoformat()]; seals = sx.get(dt.isoformat(), {})
    ks = sorted(seals, key=lambda k: (not seals[k], '天乙九天生门'.index(k)))
    hl = 'jq' if dt in R.JIEQI_LABELS else ('fest' if (dt in R.FESTIVALS or v['lun'] in ('初一', '十五')) else None)
    return dict(day=dt.day, jx=v['jx'], tier=v['tier'], hard=avoid.get(dt.isoformat()) or [],
                marks=[(t.replace('×', ''), k) for t, k in v['marks']][:2], lun=lun_cn(dt, v['lun']), lun_hl=hl, gz=v['gz'],
                seals=[(V.CH[k], seals[k]) for k in ks])
for i, dt in enumerate(V.month_dates()):
    fx, fy = GX + (i % 7) * CWd, GY + (i // 7) * CHd
    if dt.month != M: R_(fx, fy, CWd, CHd, None, HAIR); continue
    o.append(CE.cell_e(fx, fy, 1.0, cell_data(dt), 'V'))

# ================= 右栏 =================
def ji_mark(k, y, pk=False, xj=None):
    v = days[k]; xj = SX + C_JI if xj is None else xj
    if avoid[k]: T(xj + 5.5, y, '×', 11, INK, 700, 'middle', NUM)
    elif v['tier'] in ('大吉', '吉'):
        dj = v['tier'] == '大吉'
        R_(xj, y - 9, 11, 11, RED if dj else ('#FFFFFF' if pk else RED_PALE)); T(xj + 5.5, y - 0.6, '吉', 8, '#FFFFFF' if dj else RED, 700, 'middle', SANS)
    T(xj + 14, y, v['jx'], 8, RED if v['jx'] in V.JC_GOOD else INK, 400, fam=SANS)
def yiji(k, y, x0, bg=PAPER):
    for j, (n, t) in enumerate(yiji_of(date.fromisoformat(k))):
        o.append(icon(n, x0 + j * IC_P, y - 7.3, IC_SZ, RED if t == '宜' else INK, bg=bg))
TAG = 8
def tag(x, y, g):
    R_(x - 2, y - TAG * 0.98, TAG * 2 + 4, TAG * 1.36, TINT_A, GOLD_L, 0.5); T(x, y, g, TAG, GOLD, 700, fam=SANS)
def hour_cols(y, g, sl, size, col, w):
    tag(SX + C_GE, y, g); T(SX + C_HR, y, V.hh(sl[0]), size, col, w, fam=NUM); T(SX + C_DIR + 2, y, DIR.get(sl[1], sl[1]), size, col, w)

T(SX, 127, E('U.M.SANH'), 11, INK, 700)
T(SX + SW, 126.5, E('U.M.SANH2'), 7.5, SOFT, 400, 'end', ls=0.4)
R_(SX, 133, SW, 0.5, INK)
if not keys: T(SX, 152, E('R.NONE'), 8.5, GRAY)
y = 153 + (0 if keys else 22); pitch = max(34, min(38, 300 // max(1, len(keys))))
_used = {}; AVAIL = SW - C_SEAL
for i, k in enumerate(keys):
    seals = sx[k]; cs_ = V.seal_list(seals); pk = any(seals.values())
    rbg = FILL_S if pk else TINT_A
    R_(SX - 4, y - 15.5, SW + 8, min(34, pitch - 2.5), rbg)
    d = date.fromisoformat(k)
    T(SX + C_DATE, y, str(d.day), 16, INK, 700, 'end', NUM, -0.3)
    for j, c in enumerate(cs_):
        R_(SX + C_SEAL + j * 12.5, y - 9.5, 11, 11, '#FFFFFF' if pk else FILL_S)
        T(SX + C_SEAL + j * 12.5 + 5.5, y - 1.1, c, 8, GOLD, 700, 'middle', SERIF)
    ji_mark(k, y, pk)
    if pk: T(SX + C_DATE, y + 13.5, E('U.M.PEAK'), 6.5, INK, 700, 'end', NUM, 0.6)
    yiji(k, y, SX + C_ICON, rbg)
    if avoid[k]:
        main, sub = TXT_CLASH, ''
        T(SX + C_GE, y, '× ' + ' · '.join(AVOID.get(a, a) for a in avoid[k]), 8.5, INK, 700)
    else:
        kws = []
        for c in cs_:
            n_ = _used.get(c, 0); _used[c] = n_ + 1; kws.append(KW[c][n_ % 3])
        if pk: main, sub = TXT_PEAK, ''
        elif len(cs_) == 1: main, sub = kws[0], ZHU[cs_[0]]
        else: main, sub = ' / '.join(kws), ''
        face = V.FACE2[cs_[0]]; hs = V.top_hours(k, face)
        if hs: g, sl = hs[0]; hour_cols(y, g, sl, 8.5, INK if pk else GOLD, 700)
    msz = 8
    while w_en(main, msz) > AVAIL and msz > 6.5: msz -= 0.25
    if sub and w_en(main, msz) + 8 + w_en(sub, 7) > AVAIL: sub = ''       # 英文太长: 主旨让位
    o.append(f'<text x="{SX + C_SEAL}" y="{y + 13.5}" font-family="{EN}" font-size="{msz}"><tspan fill="{INK}">{main}</tspan>'
             + (f'<tspan fill="{GRAY if pk else SOFT}" font-size="7">   {sub}</tspan>' if sub else '') + '</text>')
    y += pitch
y2 = y - 2
room = int((574 - (y2 + 34)) // 17) + 1
cand = [k for k in mkeys if k not in sx and days[k]['tier'] in ('大吉', '吉') and not avoid[k]]
cand.sort(key=lambda k: (days[k]['tier'] != '大吉', k)); pick = sorted(cand[:max(room, 0)])
if pick:
    T(SX, y2 + 8, E('U.M.TSH'), 11, INK, 700); T(SX + SW, y2 + 7.5, E('U.M.TSH2'), 7.5, SOFT, 400, 'end', ls=0.4)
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
os.makedirs('pages_en', exist_ok=True); os.makedirs('prev_en', exist_ok=True)
base = f'pages_en/{M:02d}'
open(base + '.html', 'w', encoding='utf-8').write(
    f'<!doctype html><meta charset="utf-8"><style>@page{{size:842pt 595pt;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>{svg}')
import out as _OUT; _OUT.emit(f'{base}.html', f'prev_en/{M:02d}')
print('ok', M, len(keys), s2)
