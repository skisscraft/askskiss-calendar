"""个人月历 API — FastAPI。生成由 build.py 完成（Python + rsvg-convert）。"""
import os, re, json, time, uuid, shutil, threading, traceback
from datetime import date
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import build, engine as E, qimen as Q

JOBS = os.environ.get('JOBS_DIR', '/tmp/calendar-jobs'); os.makedirs(JOBS, exist_ok=True)
TTL = int(os.environ.get('JOB_TTL', 6 * 3600))
SLOTS = threading.Semaphore(int(os.environ.get('MAX_PARALLEL', 1)))
STATE = {}
HITS = {}                                   # ip → [时间戳]，简单限流
RATE = int(os.environ.get('RATE_PER_HOUR', 10)); QMAX = int(os.environ.get('QUEUE_MAX', 8))

app = FastAPI(title='askSkiss Personal Calendar')
app.add_middleware(CORSMiddleware, allow_origins=os.environ.get('ALLOWED_ORIGINS', '*').split(','),
                   allow_methods=['GET', 'POST'], allow_headers=['*'])

class Birth(BaseModel):
    date: str = Field(pattern=r'^\d{4}-\d{2}-\d{2}$')
    time: str | None = Field(default=None, pattern=r'^([01]\d|2[0-3]):[0-5]\d$')
class Order(Birth):
    male: bool = True
    name: str = Field(default='', max_length=16)

def _parse(b: Birth):
    try: d = date.fromisoformat(b.date)
    except ValueError: raise HTTPException(422, 'invalid date')
    if not (date(1901, 2, 5) <= d <= date(2026, 12, 31)): raise HTTPException(422, 'date out of range')
    return d, b.time

def _cleanup():
    now = time.time()
    for jid in list(STATE):
        if now - STATE[jid]['t'] > TTL:
            shutil.rmtree(os.path.join(JOBS, jid), ignore_errors=True); STATE.pop(jid, None)

@app.get('/health')
def health(): return {'ok': True}

@app.post('/api/preview')
def preview(b: Birth):
    d, tm = _parse(b)
    hh, mm = (None, 0) if not tm else map(int, tm.split(':'))
    per = E.Person(d, hh, mm, True, '')
    sx = E.build_sanxing(per, date(2027, 1, 1), date(2027, 12, 31))
    return {'pillars': per.p, 'dm': per.dm, 'dm_el': E.S_EL[per.dm],
            'palaces': {k: Q.DIR[v] for k, v in per.palaces.items()},
            'days': len(sx), 'peaks': sum(1 for v in sx.values() if '峰' in v['types'].values())}

def _work(jid, d, tm, male, name):
    job = os.path.join(JOBS, jid)
    try:
        with SLOTS:
            STATE[jid]['status'] = 'running'
            prof = build.prepare(job, d, tm, male, name)
            build.render(job)
        STATE[jid].update(status='done', summary={'pillars': prof['pillars'], 'face': prof['face'], 'name': name})
    except Exception:
        traceback.print_exc(); STATE[jid]['status'] = 'error'

@app.post('/api/generate')
def generate(o: Order, req: Request):
    _cleanup()
    d, tm = _parse(o)
    ip = (req.headers.get('x-forwarded-for') or (req.client.host if req.client else '')).split(',')[0].strip()
    now = time.time(); h = [t for t in HITS.get(ip, []) if now - t < 3600]
    if len(h) >= RATE: raise HTTPException(429, 'too many requests')
    if sum(1 for v in STATE.values() if v['status'] in ('queued', 'running')) >= QMAX: raise HTTPException(503, 'busy')
    HITS[ip] = h + [now]
    name = re.sub(r'[<>&"\'\\/]', '', o.name).strip()
    jid = uuid.uuid4().hex[:16]
    STATE[jid] = {'status': 'queued', 't': time.time()}
    threading.Thread(target=_work, args=(jid, d, tm, o.male, name), daemon=True).start()
    return {'id': jid}

@app.get('/api/job/{jid}')
def job(jid: str):
    if jid not in STATE: raise HTTPException(404)
    s = STATE[jid]; return {'status': s['status'], 'summary': s.get('summary')}

@app.get('/api/job/{jid}/pdf/{lang}')
def pdf(jid: str, lang: str):
    if jid not in STATE or STATE[jid]['status'] != 'done' or lang not in ('cn', 'en'): raise HTTPException(404)
    nm = STATE[jid].get('summary', {}).get('name') or ''
    fn = (f'2027个人月历{("_" + nm) if nm else ""}.pdf' if lang == 'cn' else f'2027 Personal Calendar{(" - " + nm) if nm else ""}.pdf')
    return FileResponse(os.path.join(JOBS, jid, f'calendar_{lang}.pdf'), media_type='application/pdf', filename=fn)
