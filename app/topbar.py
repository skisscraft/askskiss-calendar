# -*- coding: utf-8 -*-
"""全书统一顶栏: 左 丁未年 2027 · 右 命盘 · 下方通栏细线 (x 30–812, y 40)"""
from cell_svg import _t, SANS
from profile import P as _PF
INK, GRAY, SOFT, FAINT, HAIR, GOLD = '#141414', '#6E6A63', '#9A958C', '#B5B0A6', '#E6E2DB', '#8A6A22'
L, R = 30, 812
def topbar():
    dot = (' · ', FAINT, 400)
    tb = _PF['topbar_cn']; sp = '\u2002\u2002'
    spans = [(tb['dm'], INK, 700), dot, (tb['pillars'].replace('  ', sp), GOLD, 700), dot,
             ('命宫 ', SOFT, 400), (tb['dest'], INK, 700), dot, (tb['gua'] + ' ', SOFT, 400), (tb['grp'], INK, 700)]
    nm = _PF.get('name') or ''
    return (_t(L, 32, '丁未年 2027' + (f'　{nm}' if nm else ''), 9.5, INK, SANS, 700, 'start', 1.5)
            + f'<text x="{R}" y="32" font-family="{SANS}" font-size="8.5" text-anchor="end">'
            + ''.join(f'<tspan fill="{c}" font-weight="{w}">{t}</tspan>' for t, c, w in spans) + '</text>'
            + f'<rect x="{L}" y="40" width="{R - L}" height="0.5" fill="{HAIR}"/>')
