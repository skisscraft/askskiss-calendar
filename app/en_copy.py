# -*- coding: utf-8 -*-
"""英文文案稿读取: copy_2027_en.md 中 `ID` … → 文字　【限 N】"""
import re, os
_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'copy_2027_en.md')
D = {}
for ln in open(_P, encoding='utf-8'):
    m = re.match(r'- `([^`]+)`.*?→ (.*?)\s*【[^】]*】\s*$', ln.rstrip('\n'))
    if m: D[m.group(1)] = m.group(2).strip()
from profile import P as _PF
D.update(_PF.get('copy_en', {}))
def E(k, default=None):
    if k not in D and default is None: raise KeyError(k)
    return D.get(k, default)
