"""个人月历引擎：任意生辰 → 全年日数据（吉凶、建除、冲合、硬避、农历、奇门吉时、三胜日）

规则全部从迪文 2027 数据回归而来（regress_engine.py 逐日比对）。
"""
from datetime import date, timedelta
from lunar_python import Solar
import qimen as Q
import zhirun as Z
import natal as N

STEMS, BRANCHES = Q.STEMS, Q.BRANCHES
S_EL = dict(zip(STEMS, '木木火火土土金金水水'))
B_EL = dict(zip(BRANCHES, '水土木木土火火土金金土水'))
GEN = {'木': '火', '火': '土', '土': '金', '金': '水', '水': '木'}          # 生
CTRL = {'木': '土', '土': '水', '水': '火', '火': '金', '金': '木'}         # 克
JX = '建除满平定执破危成收开闭'
JX_SCORE = {'成': 1, '开': 1, '危': -1, '破': -2, '闭': -2}
LIUHE = {frozenset(p) for p in ('子丑', '寅亥', '卯戌', '辰酉', '巳申', '午未')}
HAI = {frozenset(p) for p in ('子未', '丑午', '寅巳', '卯辰', '申亥', '酉戌')}
XING = {frozenset(p) for p in ('寅巳', '巳申', '寅申', '丑戌', '戌未', '丑未', '子卯')}
def chong(a, b): return (BRANCHES.index(a) - BRANCHES.index(b)) % 12 == 6

# ---------- 本命 ----------
def pillars(d, hh=None, mm=0):
    s = Solar.fromYmdHms(d.year, d.month, d.day, 12 if hh is None else hh, mm, 0)
    l = s.getLunar()
    p = {'year': l.getYearInGanZhiExact(), 'month': l.getMonthInGanZhiExact(), 'day': l.getDayInGanZhi(),
         'hour': None if hh is None else l.getTimeInGanZhi()}
    if hh is not None and hh == 23:                     # 奇门/八字日柱按当日（23 点算当日子时，与 QimenX 一致）
        p['day'] = Q.gz_name(Q.day_gz(d))
    return p

def relation(dm, el):
    """el 对日主 dm(五行) 的十神大类"""
    if el == dm: return '比'
    if GEN[el] == dm: return '印'
    if GEN[dm] == el: return '食'
    if CTRL[dm] == el: return '财'
    return '官'

def dm_strength(p):
    """简式旺衰：月令 + 天干地支同党/异党计分；>0 为身强"""
    dm = S_EL[p['day'][0]]
    mon = B_EL[p['month'][1]]
    s = 3 if relation(dm, mon) in ('比', '印') else -3
    for k in ('year', 'month', 'hour'):
        if p.get(k):
            s += 1 if relation(dm, S_EL[p[k][0]]) in ('比', '印') else -1
    for k in ('year', 'day', 'hour'):
        if p.get(k):
            s += 1 if relation(dm, B_EL[p[k][1]]) in ('比', '印') else -1
    return s

def stem_weights(p):
    """日干五行对本命的喜忌分：身弱 印比 +2、食 0、财 -1、官 -2；身强镜像"""
    dm = S_EL[p['day'][0]]
    weak = dm_strength(p) <= 0
    W = ({'印': 2, '比': 2, '食': 0, '财': -1, '官': -2} if weak else
         {'印': -1, '比': -2, '食': 2, '财': 2, '官': 1})
    return {s: W[relation(dm, S_EL[s])] for s in STEMS}, weak

def life_gua(year_solar, male):
    """八宅命卦（年以立春为界）"""
    y = year_solar
    n = (100 - y % 100) % 9 if y < 2000 else (99 - y % 100) % 9
    if not male:
        n = (y % 100 - 4) % 9 if y < 2000 else (y % 100 + 6) % 9
    n = n or 9
    if n == 5: n = 2 if male else 8
    gua = {1: '坎', 2: '坤', 3: '震', 4: '巽', 6: '乾', 7: '兑', 8: '艮', 9: '离'}[n]
    group = '东四命' if gua in '坎震巽离' else '西四命'
    return gua, group

class Person:
    def __init__(s, d, hh=None, mm=0, male=True, name=''):
        s.birth, s.hh, s.mm, s.male, s.name = d, hh, mm, male, name
        s.p = pillars(d, hh, mm)
        s.dm = s.p['day'][0]
        s.sw, s.weak = stem_weights(s.p)
        hb = None if hh is None else ((hh + 1) // 2) % 12
        r = N.natal_sanxing(d, hb)
        s.palaces = {'光': r['光'], '福': r['福'], '力': r['力']}
        c = r['chart']
        st = s.dm                                                         # 命宫 = 天盘日干所落宫
        if st == '甲':                                                    # 甲遁于旬首六仪
            g = Q.gz_index(s.p['day']); st = Q.XUN_YI[g - g % 10]
        dmp = next(pp for pp, v in c['tian'].items() if st in v)
        s.destiny = dmp if dmp != 5 else 2
        ys = d.year if (d.month, d.day) >= _lichun(d.year) else d.year - 1
        s.gua, s.group = life_gua(ys, male)
        s.nb = {k: s.p[k][1] for k in ('year', 'month', 'day', 'hour') if s.p.get(k)}

def _lichun(y):
    t = next(t for t, n in Q.jieqi_list() if n == '立春' and t.year == y)
    return (t.month, t.day)

# ---------- 逐日 ----------
def year_gz_at(d):
    l = Solar.fromYmdHms(d.year, d.month, d.day, 23, 59, 0).getLunar()
    return l.getYearInGanZhiExact()

_JQD = None
def lunar_str(d):
    global _JQD
    if _JQD is None: _JQD = {t.date(): n for t, n in Q.jieqi_list()}
    if d in _JQD: return _JQD[d]
    l = Solar.fromYmd(d.year, d.month, d.day).getLunar()
    fe = [f for f in l.getFestivals() if f in ('腊八节', '除夕', '元宵节', '端午节', '中秋节', '七夕节', '重阳节')]
    if fe: return fe[0].replace('节', '') if fe[0] != '春节' else '春节'
    if l.getDay() == 1: return '初一'
    if l.getDay() == 15: return '十五'
    m = l.getMonthInChinese() + '月'
    return ('闰' if l.getMonth() < 0 else '') + m + l.getDayInChinese()

def branch_score(per, b):
    """对本命地支的冲合害伏刑；返回 (分, 标记, 冲日支?)"""
    nb = per.nb; sc = 0; marks = []; hit_day = False
    for k, x in nb.items():                                       # 冲：逐柱，日支 -2
        if chong(b, x):
            if k == 'day':
                sc -= 2; hit_day = True
            else:
                sc -= 1
    for x in sorted(set(nb.values()), key=BRANCHES.index):
        if chong(b, x):
            marks.append(('×冲' if x == nb['day'] else '冲') + x)
    he = [x for x in sorted(set(nb.values()), key=BRANCHES.index) if frozenset((b, x)) in LIUHE]
    if he: sc += 1
    marks += ['合' + x for x in he]
    if frozenset((b, nb['day'])) in HAI:
        sc -= 1; marks.append('害' + nb['day'])
    if b in [nb[k] for k in ('month', 'day', 'hour') if k in nb]:
        sc -= 1; marks.append(b + '伏')
    if any(frozenset((b, x)) in XING for x in set(nb.values()) if x != b):
        sc -= 1
    return sc, marks, hit_day

MARK_KIND = lambda m: 'good' if m.startswith('合') else ('mid' if m.startswith('害') or m.endswith('伏') else 'bad')

def build_days(per, start, end):
    out = {}
    d = start
    while d <= end:
        g = Q.day_gz(d); gz = Q.gz_name(g); st, br = gz
        mg = Q.gz_name(Q.month_gz(d)); yg = year_gz_at(d)
        jx = JX[(BRANCHES.index(br) - BRANCHES.index(mg[1])) % 12]
        bs, marks, hit = branch_score(per, br)
        score = JX_SCORE.get(jx, 0) + per.sw[st] + bs
        hard = []
        if hit: hard.append('冲')
        if chong(br, mg[1]): hard.append('月破')
        if chong(br, yg[1]): hard.append('岁破')
        tier = '避' if hard else ('大吉' if score >= 3 else '吉' if score >= 1 else '平' if score >= -2 else '避')
        ge = []
        for hb in range(12):
            c = Z.hour_chart_zr(d, hb)
            for nm, pal in Q.formations(c):
                ge.append({'hb': hb, 'hg': Q.gz_name(c['hg']), 'pal': pal, 'dir': Q.DIR.get(pal, '中'), 'ge': nm})
        out[d.isoformat()] = {'y': d.year, 'm': d.month, 'd': d.day, 'gz': gz, 'jx': jx, 'score': score,
                              'tier': tier, 'marks': [[m, MARK_KIND(m)] for m in marks], 'lun': lunar_str(d),
                              'ge': ge, 'hard': hard}
        d += timedelta(1)
    return out

def build_sanxing(per, start, end):
    out = {}; d = start
    while d <= end:
        t = Q.sanxing(d, target=per.palaces)
        if t:
            dc = Q.day_chart(d)
            out[d.isoformat()] = {'gz': Q.gz_name(Q.day_gz(d)), 'ju': ('阳' if dc['yang'] else '阴') + str(dc['ju']),
                                  'types': {{'光': '天乙', '福': '九天', '力': '生门'}[k]: v for k, v in t.items()}}
        d += timedelta(1)
    return out
