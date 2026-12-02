#!/usr/bin/env python3
"""个人月历一键生成：python3 build.py <jobdir> <YYYY-MM-DD> [HH:MM|-] [M|F] [name]
产出 jobdir/calendar_cn.pdf, calendar_en.pdf"""
import sys, os, json, subprocess, time
from datetime import date, timedelta
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import engine as E, personal as PS, qimen as Q, zhirun as Z

RANK = {'返首': 0, '跌穴': 1, '守门': 2}
def _hours(d):
    h = []
    for hb in range(12):
        for g, p in Q.formations(Z.hour_chart_zr(d, hb)):
            a, b = (2 * hb - 1) % 24, (2 * hb + 1) % 24
            h.append((g, (f'{a:02d}–{b:02d}', '西南' if Q.DIR.get(p, '中') == '中' else Q.DIR[p])))
    return h
def best_hour(iso, face):
    c = [x for x in _hours(date.fromisoformat(iso)) if 7 <= int(x[1][0].split('–')[0]) <= 19]
    c.sort(key=lambda x: (x[1][1] != face, RANK[x[0]], int(x[1][0].split('–')[0])))
    return c[0] if c else ('', ('', face))

def prepare(job, bd, tm, male, name):
    os.makedirs(job, exist_ok=True)
    hh, mm = (None, 0) if tm in (None, '', '-') else map(int, tm.split(':'))
    per = E.Person(bd, hh, mm, male, name)
    days = E.build_days(per, date(2026, 12, 28), date(2028, 1, 10))
    sx = E.build_sanxing(per, date(2027, 1, 1), date(2027, 12, 31))
    sx2 = {k: {t: v == '峰' for t, v in x['types'].items()} for k, x in sx.items()}
    meta = json.load(open(os.path.join(BASE, 'meta2027.json'), encoding='utf-8'))
    json.dump({'days': days, 'meta': meta}, open(os.path.join(job, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    prof = PS.build_profile(per, days, sx2, best_hour)
    json.dump(prof, open(os.path.join(job, 'profile.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return prof

def render(job, langs=('cn', 'en'), workers=4):
    from concurrent.futures import ThreadPoolExecutor
    job = os.path.abspath(job)
    env = dict(os.environ, CAL_JOB=job, CAL_FAST='1')
    cache = os.path.join(job, '_v7cache.json')
    if os.path.exists(cache): os.remove(cache)
    def run(a):
        r = subprocess.run([sys.executable, os.path.join(BASE, a[0])] + a[1:], cwd=job, env=env, capture_output=True, text=True)
        if r.returncode: raise RuntimeError(f'{a}: {r.stderr[-800:]}')
    for L in langs:
        for d in (f'pages_{L}', f'prev_{L}'): os.makedirs(os.path.join(job, d), exist_ok=True)
    run(['annual_cn.py'])                                    # 先跑一页，建立缓存
    tasks = [[f'month_{L}.py', str(m)] for L in langs for m in range(1, 13)] + \
            [[f'{p}_{L}.py'] for L in langs for p in ('annual', 'guide', 'guide2')]
    with ThreadPoolExecutor(workers) as ex: list(ex.map(run, tasks))
    import re
    for L in langs:
        pages = ['00_annual', '00_guide', '00_guide2'] + [f'{m:02d}' for m in range(1, 13)]
        bodies = []
        for p in pages:
            h = open(os.path.join(job, f'pages_{L}', p + '.html'), encoding='utf-8').read()
            bodies.append(h[h.index('<svg'):h.rindex('</svg>') + 6])
        html = ('<!doctype html><meta charset="utf-8"><style>@page{size:842pt 595pt;margin:0}html,body{margin:0}'
                'svg{display:block;page-break-after:always;break-after:page}svg:last-child{page-break-after:auto}</style>' + ''.join(bodies))
        hp = os.path.join(job, f'calendar_{L}.html'); open(hp, 'w', encoding='utf-8').write(html)
        subprocess.run([os.environ.get('CHROME', 'google-chrome'), '--headless', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage', '--no-pdf-header-footer',
                        f'--print-to-pdf={os.path.join(job, f"calendar_{L}.pdf")}', f'file://{hp}'], check=True, capture_output=True)

if __name__ == '__main__':
    job, bd = sys.argv[1], date.fromisoformat(sys.argv[2])
    tm = sys.argv[3] if len(sys.argv) > 3 else None
    male = (sys.argv[4] if len(sys.argv) > 4 else 'M').upper().startswith('M')
    name = sys.argv[5] if len(sys.argv) > 5 else ''
    t = time.time(); prepare(job, bd, tm, male, name); print('prepare', round(time.time() - t, 1), 's')
    t = time.time(); render(job); print('render', round(time.time() - t, 1), 's')
