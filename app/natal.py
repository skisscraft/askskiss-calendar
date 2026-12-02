"""本命三胜宫 (JY 口径, 2026-11-28 回归验证)

规则
- 本命盘 = 出生时盘，置闰法 (超神接气，芒种/大雪超神 >9 天置闰) —— 不是拆补
- 天乙 Divine Light = 本命时干在天盘所落宫 (时干为甲 → 用旬首六仪)
- 九天 Divine Blessing = 九天所落宫
- 生门 Divine Force = 生门所落宫
- 时辰不详: JY 按 00:00 (子时) 排；产品可选 mode='day' 用日盘代替
"""
from datetime import date
import qimen as Q
import zhirun as Z

def _tian_pal(c, stem):
    return next(p for p, v in c['tian'].items() if stem in v)

def natal_chart(d, hb=None, mode='jy'):
    """hb: 0=子..11=亥; None = 时辰不详 (mode 'jy' → 子时, 'day' → 日盘)"""
    if hb is None and mode == 'day':
        c = Q.day_chart(d); c['hg'] = Q.day_gz(d); c['src'] = 'day'; return c
    c = Z.hour_chart_zr(d, 0 if hb is None else hb); c['src'] = 'hour' if hb is not None else 'hour00'
    return c

def natal_sanxing(d, hb=None, mode='jy'):
    c = natal_chart(d, hb, mode)
    g = c['hg']; st = Q.STEMS[g % 10]
    if st == '甲': st = Q.XUN_YI[g - g % 10]
    return {'光': _tian_pal(c, st), '福': Q.where(c, 'god', '天'), '力': Q.where(c, 'door', '生'),
            'chart': c}

# JY 已知命例
CASES = [
    ('Diwen 1980-11-22 18:00', date(1980, 11, 22), 9, (4, 4, 8)),       # Thrive 2025 p4
    ('Robert 1980-09-03 时辰不详', date(1980, 9, 3), None, (9, 2, 8)),    # QiMen Explorer 2025 (scribd)
]
if __name__ == '__main__':
    for nm, d, hb, exp in CASES:
        r = natal_sanxing(d, hb); got = (r['光'], r['福'], r['力']); c = r['chart']
        print('OK ' if got == exp else 'XX ', nm, Q.gz_name(c['hg']), '阳' if c['yang'] else '阴', c['ju'],
              [Q.DIR[p] for p in got], 'JY', [Q.DIR[p] for p in exp])
