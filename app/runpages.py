"""一次载入、逐页 fork 出图（省 CPU）：python3 runpages.py <workers> [cn en]
需在任务目录内执行，环境变量 CAL_JOB / CAL_FAST 由 build.py 设好。"""
import os, sys, runpy, contextlib, io, time
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
workers = int(sys.argv[1]) if len(sys.argv) > 1 else 1
langs = sys.argv[2:] or ['cn', 'en']
# 预载重模块（子进程共享）
sys.argv = [sys.argv[0], '1']
with contextlib.redirect_stdout(io.StringIO()):
    import mockup_v7 as V
import cell_svg, cell_en, cell_e, icons, summary, copytext, en_copy, topbar, topbar_en, header2  # noqa
from PIL import ImageFont  # noqa
pages = [(f'month_{L}.py', m) for L in langs for m in range(1, 13)] + \
        [(f'{p}_{L}.py', None) for L in langs for p in ('annual', 'guide', 'guide2')]
running, failed = {}, []
def reap():
    pid, st = os.wait()
    name = running.pop(pid)
    if st: failed.append(name)
for script, m in pages:
    while len(running) >= workers: reap()
    pid = os.fork()
    if pid == 0:
        try:
            if m is not None: V.M = m
            sys.argv = [script] + ([str(m)] if m is not None else [])
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(os.path.join(BASE, script), run_name='__main__')
            os._exit(0)
        except BaseException as e:
            import traceback; traceback.print_exc(); os._exit(1)
    running[pid] = (script, m)
while running: reap()
if failed:
    print('FAILED', failed, file=sys.stderr); sys.exit(1)
