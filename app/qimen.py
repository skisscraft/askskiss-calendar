#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""奇门遁甲 转盘排盘引擎 (时盘 / 日盘 / 月盘)
- 地盘: 戊己庚辛壬癸丁丙乙, 起于局宫, 阳顺阴逆 (1→9)
- 值符: 旬首遁仪所在宫的原星; 随起盘干(甲用遁仪)转到其地盘宫; 中五寄坤二
- 值使: 原门, 自旬首宫起按起盘干支离旬首步数沿 1..9 阳顺阴逆走 (含中五, 落五寄坤)
- 九星/八门沿外八宫环转; 天禽随天芮; 八神 阳顺阴逆
"""
from datetime import date, datetime, timedelta
from lunar_python import Solar

STEMS = '甲乙丙丁戊己庚辛壬癸'; BRANCHES = '子丑寅卯辰巳午未申酉戌亥'
YI = '戊己庚辛壬癸丁丙乙'
RING = [1, 8, 3, 4, 9, 2, 7, 6]                  # 坎艮震巽离坤兑乾 (顺时针)
STAR0 = {1: '蓬', 8: '任', 3: '冲', 4: '辅', 9: '英', 2: '芮', 7: '柱', 6: '心', 5: '禽'}
DOOR0 = {1: '休', 8: '生', 3: '伤', 4: '杜', 9: '景', 2: '死', 7: '惊', 6: '开'}
GODS = ['符', '蛇', '阴', '合', '虎', '玄', '地', '天']
XUN_YI = {0: '戊', 10: '己', 20: '庚', 30: '辛', 40: '壬', 50: '癸'}
DIR = {1: '北', 2: '西南', 3: '东', 4: '东南', 6: '西北', 7: '西', 8: '东北', 9: '南'}

def gz_index(gz): return next(i for i in range(60) if STEMS[i % 10] + BRANCHES[i % 12] == gz)
def gz_name(i): return STEMS[i % 10] + BRANCHES[i % 12]
def day_gz(d): return (54 + (d - date(2000, 1, 1)).days) % 60
def step(p, yang): return p % 9 + 1 if yang else (p - 2) % 9 + 1
def outer(p): return 2 if p == 5 else p

def cast(ju, yang, gz):
    """返回 {di, tian, star, door, god, fu_pal, shi_pal}  宫号 1-9 (外八宫)"""
    di = {}; p = ju
    for s in YI:
        di[p] = s; p = step(p, yang)
    pal_of = {v: k for k, v in di.items()}
    yi = XUN_YI[gz - gz % 10]
    org = pal_of[yi]; org_o = outer(org)
    stem = STEMS[gz % 10]
    fu_pal = outer(pal_of[yi if stem == '甲' else stem])
    sh = RING.index(fu_pal) - RING.index(org_o)
    star, tian = {}, {}
    for p0 in RING:
        p1 = RING[(RING.index(p0) + sh) % 8]
        star[p1] = STAR0[p0]
        tian[p1] = di[p0] + (di[5] if p0 == 2 else '')      # 禽随芮, 带中五干
    p = org
    for _ in range(gz % 10): p = step(p, yang)
    shi_pal = outer(p)
    dsh = RING.index(shi_pal) - RING.index(org_o)
    door = {RING[(RING.index(p0) + dsh) % 8]: DOOR0[p0] for p0 in RING}
    i0 = RING.index(fu_pal)
    god = {RING[(i0 + (k if yang else -k)) % 8]: g for k, g in enumerate(GODS)}
    dio = {q: di[q] for q in RING}                              # 地盘不带中五 (方法文档: 仅芮宫天盘含中宫干)
    return dict(di=dio, tian=tian, star=star, door=door, god=god, fu_pal=fu_pal, shi_pal=shi_pal)

def where(chart, kind, val):
    return next((p for p, v in chart[kind].items() if v == val), None)

# ---------------- 时盘 · 拆补法 ----------------
JU = {'冬至': (1, 7, 4), '小寒': (2, 8, 5), '大寒': (3, 9, 6), '立春': (8, 5, 2), '雨水': (9, 6, 3), '惊蛰': (1, 7, 4),
      '春分': (3, 9, 6), '清明': (4, 1, 7), '谷雨': (5, 2, 8), '立夏': (4, 1, 7), '小满': (5, 2, 8), '芒种': (6, 3, 9),
      '夏至': (9, 3, 6), '小暑': (8, 2, 5), '大暑': (7, 1, 4), '立秋': (2, 5, 8), '处暑': (1, 4, 7), '白露': (9, 3, 6),
      '秋分': (7, 1, 4), '寒露': (6, 9, 3), '霜降': (5, 8, 2), '立冬': (6, 9, 3), '小雪': (5, 8, 2), '大雪': (4, 7, 1)}
YANG_TERMS = ['冬至', '小寒', '大寒', '立春', '雨水', '惊蛰', '春分', '清明', '谷雨', '立夏', '小满', '芒种']
_JQ = None
def jieqi_list():
    global _JQ
    if _JQ is None:
        out = []
        for y in range(1900, 2101):
            for name, s in Solar.fromYmd(y, 6, 1).getLunar().getJieQiTable().items():
                nm = {'DONG_ZHI': '冬至', 'XIAO_HAN': '小寒', 'DA_HAN': '大寒', 'LI_CHUN': '立春', 'YU_SHUI': '雨水',
                      'JING_ZHE': '惊蛰'}.get(name, name)
                if nm in JU:
                    out.append((datetime(s.getYear(), s.getMonth(), s.getDay(), s.getHour(), s.getMinute()), nm))
        _JQ = sorted(set(out))
    return _JQ

def term_at(dt):
    return [x for x in jieqi_list() if x[0] <= dt][-1]

def hour_chart(d, hb, exact=True):
    """d 当日, hb 0=子..11=亥 (子时归当日)"""
    dg = day_gz(d)
    base = {0: 0, 5: 0, 1: 12, 6: 12, 2: 24, 7: 24, 3: 36, 8: 36, 4: 48, 9: 48}[dg % 10]
    hg = (base + hb) % 60
    t = datetime(d.year, d.month, d.day) + timedelta(hours=2*hb) if exact else datetime(d.year, d.month, d.day, 12)
    _, term = term_at(t)
    futou = dg - dg % 5
    yuan = {'子': 0, '午': 0, '卯': 0, '酉': 0, '寅': 1, '申': 1, '巳': 1, '亥': 1}.get(BRANCHES[futou % 12], 2)
    ju = JU[term][yuan]; yang = term in YANG_TERMS
    c = cast(ju, yang, hg); c.update(ju=ju, yang=yang, hg=hg, term=term)
    return c

def formations(c):
    out = []
    for p in RING:
        t, b = c['tian'][p], c['di'][p]
        if '戊' in t and '丙' in b: out.append(('返首', p))
        if '丙' in t and '戊' in b: out.append(('跌穴', p))
    p = c['shi_pal']
    if '丁' in c['tian'][p] or '丁' in c['di'][p]: out.append(('守门', p))
    return out

# ---------------- 日盘 / 月盘 ----------------
# JY 日盘规则 (2026-11-21 修正, 见项目文档 三胜日引擎修正_JY日盘规则.md):
#   按当天所在中气段定基数 (交节当天即算新段): 阳遁 冬至1 雨水7 谷雨4 / 阴遁 夏至9 处暑3 霜降6
#   n = 日柱六十甲子序号 (甲子=0); 阳: 局=基数+n, 阴: 局=基数−n (1–9 循环); 阴阳在冬至/夏至当天切换
ZQ = {'冬至': 1, '雨水': 7, '谷雨': 4, '夏至': 9, '处暑': 3, '霜降': 6}
_ZQL = None
def _zq():
    global _ZQL
    if _ZQL is None: _ZQL = [(t.date(), n) for t, n in jieqi_list() if n in ZQ]
    return _ZQL
def day_ju_JY(d):
    _, n = [x for x in _zq() if x[0] <= d][-1]
    base, yang, k = ZQ[n], n in ('冬至', '雨水', '谷雨'), day_gz(d)
    return ((base - 1 + k) % 9) + 1 if yang else ((base - 1 - k) % 9) + 1, yang
def day_ju(d): return day_ju_JY(d)[0]
def day_yang(d): return day_ju_JY(d)[1]
def day_chart(d):
    ju, yang = day_ju_JY(d)
    c = cast(ju, yang, day_gz(d)); c.update(ju=ju, yang=yang); return c
JIE = ['小寒', '立春', '惊蛰', '清明', '立夏', '芒种', '小暑', '立秋', '白露', '寒露', '立冬', '大雪']
def month_gz(d):
    """节当日起换月 (与建除口径一致)"""
    t = [x for x in jieqi_list() if x[1] in JIE and x[0].date() <= d][-1]
    s = Solar.fromYmdHms(t[0].year, t[0].month, t[0].day, 23, 59, 0)
    return gz_index(s.getLunar().getMonthInGanZhiExact())
def month_chart(d):
    c = cast(7, False, month_gz(d)); c.update(ju=7, yang=False); return c

COMBO = {'光': ('生', '天'), '福': ('生', '符'), '力': ('天', '符')}   # 天乙 / 九天 / 生门
def comp_pal(c, k):
    return where(c, 'door', '生') if k == '生' else where(c, 'god', '天' if k == '天' else '符')
def sanxing(d, target={'光': 4, '福': 4, '力': 8}):
    """返回 {类: '峰'|'胜'}"""
    dc, mc = day_chart(d), month_chart(d); out = {}
    for k, (a, b) in COMBO.items():
        P = target[k]
        da, db = comp_pal(dc, a) == P, comp_pal(dc, b) == P
        ma, mb = comp_pal(mc, a) == P, comp_pal(mc, b) == P
        if da and db and k != '力': out[k] = '峰'
        elif (da and mb) or (db and ma): out[k] = '胜'
    return out
