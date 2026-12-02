# -*- coding: utf-8 -*-
"""英文版统一顶栏 (与 topbar.py 同位: 左年份 · 右命盘 · y=40 通栏细线)"""
from cell_en import _t
from en_copy import E
from profile import P as _PF
INK, FAINT, SOFT, GOLD, HAIR = '#141414', '#B5B0A6', '#9A958C', '#8A6A22', '#E6E2DB'
EN = "Inter, 'Noto Sans CJK SC'"
def topbar_en():
    dot = (' · ', FAINT, 400)
    spans = [(E('U.TOP.DM') + ' ', SOFT, 400), (E('U.TOP.DMV'), INK, 700), dot, (_PF['topbar_cn']['pillars'].replace('  ', '\u2002\u2002'), GOLD, 700), dot,
             (E('U.TOP.LP') + ' ', SOFT, 400), (_PF['topbar_en']['dest'], INK, 700), dot, (E('U.TOP.GUA') + ' ', SOFT, 400), (E('U.TOP.GUAV'), INK, 700)]
    nm = _PF.get('name') or ''
    return (_t(30, 32, E('U.TOP.L') + (f'  ·  {nm}' if nm else ''), 9.5, INK, EN, 700, 'start', 1)
            + f'<text x="812" y="32" font-family="{EN}" font-size="8.5" text-anchor="end">'
            + ''.join(f'<tspan fill="{c}" font-weight="{w}">{t}</tspan>' for t, c, w in spans) + '</text>'
            + f'<rect x="30" y="40" width="782" height="0.5" fill="{HAIR}"/>')
