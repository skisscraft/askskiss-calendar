#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v7 月页 · Swiss 极简 (字体统一 Noto Sans SC / 水印 Noto Serif SC)
字阶(A4 母版):  月名 46/粗 › 日期 20/粗 › 建除 8.5 › 农历 7.5 › 干支 7/淡
颜色:  金=奇门(三胜水印·吉时)  红=通书(吉圆印·宜建除)  黑=凶(×·忌建除)
用法:  python3 mockup_v3.py <月>
"""
import sys, re, os, yaml, openpyxl
from datetime import date, timedelta
M = int(sys.argv[1]) if len(sys.argv) > 1 else 2
sys.argv = sys.argv[:1]
import regenerate_calendar as R

INK, GRAY, LIGHT, FAINT, HAIR, PAPER = '#141414', '#6E6A63', '#9A958C', '#C9C4BA', '#E6E2DB', '#FCFBF8'
RED, RED_PALE = '#C0392B', '#F4D9D3'
GOLD_TXT, WM, WM_PEAK, TINT_PEAK = '#8A6A22', '#E3D3A8', '#C9A75A', '#F6EFDC'
HEI, SERIF = '思源黑体', 'Noto Serif SC'
CIRCLE = 'ellipse'
T, S = R.T, R.S
def C(eid, x, y, d, fill): e = S(eid, x, y, d, d, fill); e['shapeName'] = CIRCLE; return e
def rich(*parts, align='left'):
    return f'<p style="text-align:{align}">' + ''.join(
        f'<span style="color:{c}">{"<b>"+t+"</b>" if b else t}</span>' for t, c, b in parts) + '</p>'

# ---------------- 数据 ----------------
B = '子丑寅卯辰巳午未申酉戌亥'; JC = '建除满平定执破危成收开闭'
JC_GOOD = set('除危定执成开')                      # 建满平收黑 · 除危定执黄 · 成开皆可用 · 闭破不相当
JIE = [('2026-12-07','子'),('2027-01-05','丑'),('2027-02-04','寅'),('2027-03-06','卯'),('2027-04-05','辰'),
       ('2027-05-06','巳'),('2027-06-06','午'),('2027-07-07','未'),('2027-08-08','申'),('2027-09-08','酉'),
       ('2027-10-08','戌'),('2027-11-07','亥'),('2027-12-07','子'),('2028-01-06','丑')]
def jianchu(iso, gz): return days[iso]['jx']
def hard_avoid(iso, gz): return days[iso].get('hard', [])

WMK = {'天乙光明': ('天乙', 'CHIEF'), '天乙特殊高峰': ('天乙', 'CHIEF'),
       '神明福佑': ('九天', 'NINE HEAVENS'), '福佑特殊高峰': ('九天', 'NINE HEAVENS'),
       '神圣力量': ('生门', 'LIFE DOOR')}
FACE = None  # set below from profile
def load_sx():
    wb = openpyxl.load_workbook(R.XLSX, data_only=True); out = {}
    for row in wb['2027三胜日（37天）'].iter_rows(min_row=4, values_only=True):
        if not row[1]: continue
        iso = R.parse_date(row[1]); d = {}
        for nm in re.findall('|'.join(WMK), row[6]):
            k = WMK[nm][0]; d[k] = d.get(k, False) or ('高峰' in nm)
        out[iso] = d
    return out
import qimen as Q
import zhirun as Z   # JY 时盘 = 置闰法 (2026-11-28 QimenX 验证)
from profile import P as PF, DATA as _DATA
R.DATA_JSON = _DATA
days, meta = R.load_days()
def _build():
    sx, hours = {}, {}
    KEY = {'光': '天乙', '福': '九天', '力': '生门'}
    d = date(2026, 12, 28)
    while d <= date(2028, 1, 10):
        s = Q.sanxing(d, target={k: int(v) for k, v in PF['palaces'].items()})
        if s: sx[d.isoformat()] = {KEY[k]: v == '峰' for k, v in s.items()}
        h = {'返首': [], '跌穴': [], '守门': []}
        for hb in range(12):
            for g, p in Q.formations(Z.hour_chart_zr(d, hb)):
                h[g].append((f'{(2*hb-1) % 24}–{(2*hb+1) % 24}', Q.DIR[p]))
        hours[d.isoformat()] = h
        d += timedelta(1)
    return sx, hours
import json as _json, profile as _PR
_CACHE = os.path.join(_PR.JOB, '_v7cache.json')
if os.path.exists(_CACHE):
    sx, hours = _json.load(open(_CACHE, encoding='utf-8'))
else:
    sx, hours = _build()
    _json.dump([sx, hours], open(_CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
# 月盘门 (方位图): 用新引擎当月 15 日的月盘
for m in range(1, 13):
    mc = Q.month_chart(date(2027, m, 15)); meta[m]['doors'] = {p: {'伤': '傷', '惊': '驚', '开': '開'}.get(x, x) for p, x in mc['door'].items()}
RANK = {'返首': 0, '跌穴': 1, '守门': 2}
def fixdir(d): return '西南' if d == '中' else d                       # 中宫寄坤
def best_hour(iso, face=None):
    c = [(g, (t, fixdir(d))) for g, lst in hours.get(iso, {}).items() for t, d in lst]
    if not c: return None, None
    day = lambda t: 7 <= int(t.split('–')[0]) <= 19
    c.sort(key=lambda x: (not day(x[1][0]), x[1][1] != face, RANK[x[0]], int(x[1][0].split('–')[0])))
    return c[0]
def hh(t): a, b = t.split('–'); return f'{int(a):02d}–{int(b):02d}'
EN3 = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

# ---------------- 版面常量 ----------------
GX, CW = 34, 72                      # 左栏: 月格 7×72 = 504 (34–538)
SX, SW = 568, 240                    # 右栏: 568–808
TINT_A, FILL_S = '#F8F0D8', '#E2C362' # 淡香槟金 / 浅亮金
WM_A, WM_S = '#EEE2BF', '#EFD892'    # 水印: 只比底色深/亮一级
TYPES = {'符': ('天乙', 'DIVINE LIGHT', '修身 · 放下 · 创意'),
         '天': ('九天', 'DIVINE BLESSING', '启动 · 发布 · 许愿'),
         '生': ('生门', 'DIVINE FORCE', '谈判 · 签约 · 说服')}
GE_USE = {'返首': '争取 · 发布 · 面试', '跌穴': '收成 · 等结果', '守门': '钱财 · 掌控'}
CH = {'天乙': '符', '九天': '天', '生门': '生'}
FACE2 = PF['face_seal']; FACE = PF['face']
WD = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
def month_dates():
    """固定五行 35 格; 第六行的日期回绕填入第一行同列 (如 5/31 放在 5/3 上方)"""
    f = date(2027, M, 1); s = f - timedelta(days=f.weekday())
    dd = [s + timedelta(days=i) for i in range(42)]
    out = dd[:35]
    for i in range(35, 42):
        if dd[i].month == M: out[i - 35] = dd[i]
    return out
def seal_ch(seals): return CH[sorted(seals, key=lambda s: not seals[s])[0]]

def header(E):
    E.append(T('kicker', 34, 26, 300, 9, '私人通书 · 丁未年 2027', 7, GRAY, ls=3))
    nm = R.MON_CN[M-1]
    E.append(T('cn', 34, 40, len(nm)*36+6, 42, nm, 36, INK, bold=True))
    x = 34 + len(nm)*36 + 12
    E.append(S('sq', x, 54, 11, 11, fill=RED))
    E.append(T('en', x+19, 55, 200, 11, R.MON_EN[M-1], 8.5, GRAY, font='Arial', ls=4))
    md = sorted(d for d in month_dates() if d.month == M)
    E.append(T('sub', x+19, 70, 220, 9,
               f'{R.MON_GZ[M-1]}月 · {days[md[0].isoformat()]["lun"]} — {days[md[-1].isoformat()]["lun"]}', 6.5, FAINT, ls=1))
    # 右栏顶: 命盘 + 图例
    E.append(T('id1', SX, 28, SW, 11, '己土日主 · 命宫 乾（西北） · 坤命 西四', 8.5, INK, align='right'))
    E.append(T('id2', SX, 42, SW, 9, '庚申 · 丁亥 · 己亥 · 癸酉', 7, GRAY, align='right', ls=1.5))
    y = 70; x = SX + 6
    E.append(S('lg1', x, y, 9, 9, fill=RED)); E.append(T('lg1a', x, y+0.4, 9, 8, '吉', 5.5, '#FFFFFF', bold=True, align='center'))
    E.append(T('lg1t', x+12, y, 22, 9, '大吉', 7, GRAY)); x += 38
    E.append(S('lg2', x, y, 9, 9, fill=RED_PALE)); E.append(T('lg2a', x, y+0.4, 9, 8, '吉', 5.5, RED, bold=True, align='center'))
    E.append(T('lg2t', x+12, y, 12, 9, '吉', 7, GRAY)); x += 28
    E.append(T('lg3', x, y-1, 9, 10, '×', 8, INK, bold=True)); E.append(T('lg3t', x+10, y, 12, 9, '避', 7, GRAY)); x += 28
    E.append(T('lg4', x, y, 140, 9, rich(('红字建除', RED, False), ('＝宜  ', GRAY, False), ('黑字', INK, False), ('＝慎', GRAY, False)), 7, GRAY))
    y = 85; x = SX + 6
    E.append(S('lg5', x, y, 9, 9, fill=TINT_A)); E.append(T('lg5t', x+12, y, 34, 9, '三胜日', 7, GRAY)); x += 46
    E.append(S('lg6', x, y, 9, 9, fill=FILL_S)); E.append(T('lg6t', x+12, y, 34, 9, '高峰日', 7, GRAY)); x += 48
    E.append(T('lg7', x, y, 150, 9, rich(('符', GOLD_TXT, True), (' 天乙  ', GRAY, False), ('天', GOLD_TXT, True),
               (' 九天  ', GRAY, False), ('生', GOLD_TXT, True), (' 生门', GRAY, False)), 7, GRAY))

def flystar(E):
    """飞星奇门迁到左栏顶部, 月名右侧"""
    mt = meta[M]; doors, nums = mt['doors'], mt['nums']
    SIMP = {'開': '开', '傷': '伤', '驚': '惊'}; GOODN = set('1689'); GOODD = set('开休生')
    cs = 22; gx = 538 - 112 - cs*3; gy = 30
    E.append(T('fs-h', gx, gy-3, cs*3, 8, '本月方位', 6.5, GRAY, align='center', ls=2))
    gy += 9
    for idx, pal in enumerate(R.GRID_POS):
        x, yy = gx + (idx % 3)*cs, gy + (idx//3)*cs
        if pal == 5:
            E.append(S('g5', x, yy, cs, cs, fill=INK))
            E.append(T('g5t', x, yy+5, cs, 12, nums[5], 10, '#FFFFFF', bold=True, align='center', font='Arial')); continue
        E.append(S(f'g{pal}', x, yy, cs, cs, fill='#F7EEEB' if pal == 7 else None, border=HAIR))
        n = nums[pal]; good = n in GOODN
        E.append(T(f'g{pal}s', x, yy+2, cs, 12, n, 10 if good else 8, INK if good else FAINT, bold=good, align='center', font='Arial'))
        dr = SIMP.get(doors[pal], doors[pal])
        E.append(T(f'g{pal}m', x, yy+14, cs, 6, dr, 5, GOLD_TXT if dr in GOODD else FAINT, align='center'))
    kx = gx + cs*3 + 10
    for i, t in enumerate([rich(('粗数', INK, True), (' 吉星', GRAY, False)),
                           rich(('金字', GOLD_TXT, False), (' 吉门', GRAY, False)),
                           rich(('粉格', INK, False), (' 旺方 西', GRAY, False)),
                           rich(('命宫', INK, False), (' 西北', GRAY, False)),
                           rich(('忌动土', INK, False), (' 东 西 西南 东北', GRAY, False))]):
        E.append(T(f'fk{i}', kx, gy + 1 + i*13, 102, 8, t, 6, INK))

WM_EN = {'符': ('DIVINE', 'LIGHT'), '天': ('DIVINE', 'BLESSING'), '生': ('DIVINE', 'FORCE')}
def seal_list(seals):                                   # 高峰类在前
    return [CH[k] for k in sorted(seals, key=lambda k: (not seals[k], '天乙九天生门'.index(k)))]

def grid(E):
    for i, nm in enumerate('一二三四五六日'):
        x = GX + i*CW
        E.append(S(f'wd{i}', x, 116, CW, 14, fill=INK))
        E.append(T(f'wd{i}t', x, 116, CW, 14, nm, 7.5, '#FFFFFF', bold=True, align='center', valign='middle'))
    md = month_dates(); top = 130; ch = (584 - top) // 5
    for i, dt in enumerate(md):
        fx, fy = GX + (i % 7)*CW, top + (i//7)*ch
        iso = dt.isoformat(); cid = f'c{i:02d}'
        if dt.month != M:
            E.append(S(f'{cid}-fr', fx, fy, CW, ch, border=HAIR)); continue
        v = days[iso]; seals = sx.get(iso, {}); peak = any(seals.values())
        if seals:
            E.append(S(f'{cid}-bg', fx, fy, CW, ch, fill=FILL_S if peak else TINT_A))
            col = WM_S if peak else WM_A; cs_ = seal_list(seals)
            blk = 26 + 2 + 7*2                              # 字 + 两行英文
            y0 = fy + (ch - blk) / 2 - 2
            if len(cs_) == 1:
                c = cs_[0]
                E.append(T(f'{cid}-wm', fx, y0, CW, 28, c, 26, col, bold=True, align='center', font=SERIF))
                for j, w in enumerate(WM_EN[c]):
                    E.append(T(f'{cid}-we{j}', fx, y0+29+j*7, CW, 7, w, 6, col, bold=True, align='center', ls=1))
            else:                                       # 两类: 并排小一号, 英文只留类别词
                E.append(T(f'{cid}-wm', fx, y0+3, CW, 24, ''.join(cs_), 20, col, bold=True, align='center', font=SERIF, ls=2))
                E.append(T(f'{cid}-we0', fx, y0+29, CW, 7, 'DIVINE', 6, col, bold=True, align='center', ls=1))
                E.append(T(f'{cid}-we1', fx, y0+36, CW, 7, ' · '.join(WM_EN[c][1] for c in cs_), 5.5, col, bold=True, align='center'))
        E.append(S(f'{cid}-fr', fx, fy, CW, ch, border=HAIR))
        E.append(T(f'{cid}-n', fx+7, fy+5, 40, 20, str(dt.day), 17, INK, bold=True))
        jx = v['jx']
        E.append(T(f'{cid}-jx', fx + 7 + 10*len(str(dt.day)) + 3, fy+9, 12, 9, jx, 6.5, RED if jx in JC_GOOD else INK))
        if hard_avoid(iso, v['gz']):
            E.append(T(f'{cid}-x', fx+CW-19, fy+5, 13, 14, '×', 12, INK, bold=True, align='center'))
        elif v['tier'] in ('大吉', '吉'):
            big = v['tier'] == '大吉'
            E.append(S(f'{cid}-j', fx+CW-19, fy+7, 13, 13, fill=RED if big else RED_PALE))
            E.append(T(f'{cid}-jt', fx+CW-19, fy+8, 13, 11, '吉', 8, '#FFFFFF' if big else RED, bold=True, align='center'))
        for j, (t, k) in enumerate(v['marks'][:2]):    # 冲合害伏: 一项一行, 去掉 ×(避已由右上 × 表示)
            E.append(T(f'{cid}-ev{j}', fx+CW-34, fy+23+j*8.5, 28, 8, t.replace('×', ''), 6,
                       {'bad': INK, 'mid': GRAY, 'good': GOLD_TXT}[k], align='right'))
        base = fy + ch - 6
        E.append(T(f'{cid}-gz', fx+CW-17, base-20, 12, 20, v['gz'], 8.5, INK, align='center', valign='bottom', vert=True))
        lun = v['lun']; jq = dt in R.JIEQI_LABELS; fest = dt in R.FESTIVALS
        E.append(T(f'{cid}-lun', fx+7, base-9, 44, 9, lun, 6.5, INK if jq else (GOLD_TXT if fest or lun in ('初一','十五') else GRAY),
                   bold=jq, valign='bottom'))

def top_hours(iso, face=None, n=2):
    """白天(07–21 起)可用的吉格时段, 落宫=三胜方位者优先, 再按 返首>跌穴>守门; 每个时辰只取一个"""
    c = [(g, (t, fixdir(d))) for g, lst in hours.get(iso, {}).items() for t, d in lst
         if 7 <= int(t.split('–')[0]) <= 19]
    c.sort(key=lambda x: (x[1][1] != face, RANK[x[0]], int(x[1][0].split('–')[0])))
    out, seen = [], set()
    for g, sl in c:
        if sl[0] in seen: continue
        seen.add(sl[0]); out.append((g, sl))
    return out[:n]

def sidebar(E):
    E.append(S('vline', 552, 116, 0.75, 468, fill=HAIR))
    E.append(T('s1h', SX, 114, 150, 15, '本月三胜日', 12, INK, bold=True))
    E.append(T('s1e', SX, 118, SW, 8, '吉时 · 背靠方位 · 用途', 6.5, FAINT, align='right', ls=1.5))
    keys = sorted(k for k in sx if date.fromisoformat(k).month == M and k.startswith('2027'))
    y = 140; pitch = min(42, (548 - y) // max(1, len(keys)))
    y_end = 140 + pitch*len(keys)
    for i, k in enumerate(keys):
        v = days[k]; d = date.fromisoformat(k); seals = sx[k]; cs_ = seal_list(seals); pk = any(seals.values())
        av = hard_avoid(k, v['gz'])
        if i: E.append(S(f'e{i}l', SX, y-5, SW, 0.5, fill=HAIR))
        E.append(T(f'e{i}d', SX, y, 26, 15, str(d.day), 13, INK, bold=True))
        E.append(T(f'e{i}m', SX+25, y+5, 34, 8, f'{EN3[d.month-1]}  {WD[d.weekday()]}', 6.5, FAINT, ls=0.5))
        if pk: E.append(T(f'e{i}p', SX+64, y+4, 26, 9, '高峰', 6.5, GOLD_TXT, bold=True))
        gx = SX
        for j, c in enumerate(cs_):
            pc = seals[{v_: k_ for k_, v_ in CH.items()}[c]]
            E.append(S(f'e{i}s{j}', gx, y+19, 9, 9, fill=FILL_S if pc else TINT_A))
            E.append(T(f'e{i}s{j}t', gx, y+19.3, 9, 8, c, 6, '#FFFFFF' if pc else GOLD_TXT, bold=True, align='center', font=SERIF))
            gx += 11
        label = ' · '.join(TYPES[c][0] for c in cs_) + ('' if len(cs_) > 1 else ' · ' + TYPES[cs_[0]][2])
        E.append(T(f'e{i}t', gx+2, y+19, 110, 8, label, 6.5, GRAY))
        if av:
            E.append(T(f'e{i}r1', SX+100, y+2, SW-100, 11, '× ' + ' · '.join(av), 9, INK, bold=True, align='right'))
            E.append(T(f'e{i}r2', SX+100, y+19, SW-100, 8, '不宜启动，可静修', 6.5, GRAY, align='right'))
        else:
            face = FACE2[cs_[0]]; hs = top_hours(k, face)
            for j, (g, sl) in enumerate(hs):
                same = sl[1] == face
                if j == 0:
                    E.append(T(f'e{i}r1', SX+92, y+2, SW-92, 11, rich((g + '  ', GOLD_TXT, False), (hh(sl[0]), GOLD_TXT, True),
                               ('  ·  ', FAINT, False), (sl[1], GOLD_TXT, same), align='right'), 9, INK, align='right'))
                else:
                    E.append(T(f'e{i}r2', SX+100, y+19, SW-100, 8, rich((f'{g}  {hh(sl[0])}  ·  {sl[1]}', '#B39552', same), align='right'),
                               6.5, GRAY, align='right'))
        y += pitch
    # ---- 第二区: 通书吉日 (轻一级) ----
    y2 = y_end + 14
    room = (540 - (y2 + 26)) // 17
    if room >= 2:
        cand = [k for k, v in days.items() if v['y'] == 2027 and v['m'] == M and k not in sx
                and v['tier'] in ('大吉', '吉') and not hard_avoid(k, v['gz'])]
        cand.sort(key=lambda k: (days[k]['tier'] != '大吉', k))
        pick = sorted(cand[:room])
        if pick:
            E.append(T('s2h', SX, y2, 120, 12, '通书吉日', 10, INK, bold=True))
            E.append(T('s2e', SX, y2+3, SW, 8, '八字喜用 · 建除 · 冲合', 6.5, FAINT, align='right', ls=1.5))
            E.append(S('s2l', SX, y2+17, SW, 0.5, fill=INK))
            yy = y2 + 25
            for j, k in enumerate(pick):
                v = days[k]; d = date.fromisoformat(k); big = v['tier'] == '大吉'
                E.append(T(f'n{j}d', SX, yy, 18, 11, str(d.day), 9.5, INK, bold=True, font='Arial'))
                E.append(T(f'n{j}m', SX+19, yy+2, 40, 8, f'{EN3[d.month-1]}  {WD[d.weekday()]}', 6, FAINT, font='Arial', ls=0.5))
                E.append(S(f'n{j}c', SX+62, yy+1.5, 8.5, 8.5, fill=RED if big else RED_PALE))
                E.append(T(f'n{j}ct', SX+62, yy+1.8, 8.5, 8, '吉', 5, '#FFFFFF' if big else RED, bold=True, align='center'))
                E.append(T(f'n{j}j', SX+76, yy+1.5, 30, 8, f'{v["jx"]}日', 6.5, RED if v['jx'] in JC_GOOD else GRAY))
                g, sl = best_hour(k)
                if sl:
                    E.append(T(f'n{j}r', SX+100, yy+1, SW-100, 9,
                               rich((g + ' ', GRAY, False), (hh(sl[0]), GOLD_TXT, False), ('  ·  ' + sl[1], GRAY, False), align='right'), 7, INK, align='right'))
                yy += 17
    # 底注
    dj = [k for k, v in days.items() if v['y'] == 2027 and v['m'] == M and v['tier'] == '大吉' and not hard_avoid(k, v['gz'])]
    fy = 546
    E.append(S('fl', SX, fy, SW, 0.5, fill=INK))
    if dj:
        E.append(T('fdj', SX, fy+6, SW, 9, rich(('本月大吉  ', RED, True),
                   ('   '.join(f'{date.fromisoformat(k).day} {EN3[M-1]}' for k in sorted(dj)), INK, False)), 7, INK))
    E.append(T('fge', SX, fy+18, SW, 8, rich(('返首', GOLD_TXT, True), (' 争取 发布 面试   ', GRAY, False), ('跌穴', GOLD_TXT, True),
               (' 收成 等结果   ', GRAY, False), ('守门', GOLD_TXT, True), (' 钱财 掌控   ', GRAY, False), ('粗', GOLD_TXT, True), ('＝落在三胜方位', GRAY, False)), 6, GRAY))
    E.append(T('fnote', SX, fy+29, SW, 8, '背靠：坐于该方位，背朝该方向；出行则于吉时朝该方向出发', 6, FAINT))

E = []; header(E); flystar(E); grid(E); sidebar(E)
for e in E:                                             # 字体统一: 黑体/英文/数字 → Noto Sans SC
    c = e.get('content')
    if c and c.get('fontFamily') in ('思源黑体', 'Arial'): c['fontFamily'] = 'Noto Sans SC'
os.makedirs('pages_v7', exist_ok=True)
fn = f'pages_v7/{M:02d}_{EN3[M-1].lower()}.page'
yaml.safe_dump(dict(pageType='content', background=dict(type='solid', color=PAPER), elements=E),
               open(fn, 'w', encoding='utf-8'), allow_unicode=True, sort_keys=False)
print(fn, len(E))
