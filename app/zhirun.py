"""置闰法 (超神接气) 时盘定局 —— 对照 JY 出生时盘用"""
from datetime import date, timedelta
import qimen as Q

_SLOTS = None
def _build():
    """每 15 天一个「上元符头」(甲子/己卯/甲午/己酉) 开一个节气槽；超神 >9 天到芒种/大雪置闰"""
    jq = [(t, n) for t, n in Q.jieqi_list()]
    from datetime import datetime
    # 起点: 1901 年附近第一个上元符头, 找最近的节气对齐
    d = date(1901, 1, 1)
    while Q.day_gz(d) % 15 != 0: d += timedelta(1)          # 甲子(0)/己卯(15)/甲午(30)/己酉(45)
    # 最近节气
    i = min(range(len(jq)), key=lambda k: abs((jq[k][0].date() - d).days))
    slots = []
    while d < date(2100, 6, 1):
        off = (jq[i][0] - datetime(d.year, d.month, d.day)).total_seconds() / 86400   # >0 = 超神
        slots.append((d, jq[i][1], off))
        nm = jq[i][1]
        if nm in ('芒种', '大雪') and off > 9 and not (len(slots) > 1 and slots[-2][1] == nm):
            pass                                             # 闰: 下一槽重复本节气
        else:
            i += 1
        d += timedelta(15)
    return slots

def term_zr(d):
    global _SLOTS
    if _SLOTS is None: _SLOTS = _build()
    s = [x for x in _SLOTS if x[0] <= d][-1]
    return s[1], s[2]

def hour_chart_zr(d, hb):
    dg = Q.day_gz(d)
    base = {0: 0, 5: 0, 1: 12, 6: 12, 2: 24, 7: 24, 3: 36, 8: 36, 4: 48, 9: 48}[dg % 10]
    hg = (base + hb) % 60
    term, off = term_zr(d)
    yuan = ((dg % 15) // 5)                                  # 上0 中1 下2
    ju = Q.JU[term][yuan]; yang = term in Q.YANG_TERMS
    c = Q.cast(ju, yang, hg); c.update(ju=ju, yang=yang, hg=hg, term=term, off=off)
    return c
