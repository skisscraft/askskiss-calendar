# -*- coding: utf-8 -*-
"""文案稿读取: copy_2027.md 中 `ID` … → 文字　【限 N】; 程序生成部分自动剥除。"""
import re, os
_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'copy_2027.md')
_D, LIM = {}, {}
for ln in open(_P, encoding='utf-8'):
    m = re.match(r'- `([^`]+)`.*?→ (.*?)\s*【(?:限 (\d+)|格式[^】]*)】\s*$', ln.rstrip('\n'))
    if not m: continue
    k, v, lim = m.group(1), m.group(2).strip(), m.group(3)
    if k.startswith('M') and k.endswith('.summary'): v = re.split(r'\s+三胜日', v)[0].strip()   # 剥掉程序生成的第二行
    _D[k] = v
    if lim: LIM[k] = int(lim)
from profile import P as _PF
_D.update(_PF.get('copy_cn', {}))
def C(k, default=None):
    return _D.get(k, default)
ALL = _D
