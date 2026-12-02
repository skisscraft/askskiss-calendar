# -*- coding: utf-8 -*-
"""宜忌图标: 实心剪影 (10×10 画板)。红=宜, 黑=忌, 只显示当日相关的类别。
图形刻意与常见通书图标区分: 开市=市集摊位, 立约=折角文书, 会友=双人剪影, 出行=飞机,
嫁娶=心形, 迁居=搬运货车, 修造=油漆滚筒 (装修), 动土=铲子 (破土)。"""
P = {   # (路径, 填充规则, 旋转角度)
    '开市': ('M1.2 1 H8.8 L9.8 3.2 H0.2 Z M0.2 3.2 a1.2 1.2 0 0 0 2.4 0 Z M2.6 3.2 a1.2 1.2 0 0 0 2.4 0 Z M5 3.2 a1.2 1.2 0 0 0 2.4 0 Z M7.4 3.2 a1.2 1.2 0 0 0 2.4 0 Z'
             ' M1.4 4.2 H2.2 V6.2 H1.4 Z M7.8 4.2 H8.6 V6.2 H7.8 Z M0.5 6.2 H9.5 V7.1 H0.5 Z M1.2 7.1 H8.8 V9.7 H1.2 Z M3 7.9 V8.9 H7 V7.9 Z', 'nonzero', 0),
    '立约': ('M1.8 0.8 H6.3 L8.2 2.7 V9.2 H1.8 Z M6.3 0.8 V2.7 H8.2 Z M3.2 4.3 H6.8 V5.2 H3.2 Z M3.2 6.4 H5.8 V7.3 H3.2 Z', 'evenodd', 0),
    '会友': ('M2.6 0.9 a1.75 1.75 0 1 1 -0.01 0 Z M0.1 9.7 C0.1 5.4 4.8 5.4 4.8 9.7 Z M7.4 0.9 a1.75 1.75 0 1 1 -0.01 0 Z M5.2 9.7 C5.2 5.4 9.9 5.4 9.9 9.7 Z', 'nonzero', 0),
    '出行': ('M5 0.3 C5.6 0.3 5.9 1.1 5.9 2 V3.9 L9.7 6.3 V7.4 L5.9 6.1 V8.2 L7.1 9.1 V9.8 L5 9.2 L2.9 9.8 V9.1 L4.1 8.2 V6.1'
             ' L0.3 7.4 V6.3 L4.1 3.9 V2 C4.1 1.1 4.4 0.3 5 0.3 Z', 'nonzero', 45),          # 飞机
    '嫁娶': ('M5 9 C1 6.5 0.4 3.4 2.3 2 C3.6 1.1 4.6 1.9 5 2.9 C5.4 1.9 6.4 1.1 7.7 2 C9.6 3.4 9 6.5 5 9 Z', 'nonzero', 0),
    '迁居': ('M0.3 2.2 H6.4 V7.3 H0.3 Z M6.8 3.9 H8.4 L9.7 5.6 V7.3 H6.8 Z M7.3 4.4 V5.6 H9 L8.1 4.4 Z'
             ' M2.1 7.6 a0.95 0.95 0 1 1 -0.01 0 Z M2.1 8.2 a0.35 0.35 0 1 0 0.01 0 Z M7.9 7.6 a0.95 0.95 0 1 1 -0.01 0 Z M7.9 8.2 a0.35 0.35 0 1 0 0.01 0 Z', 'evenodd', 0),
    '修造': ('M1.6 0.8 H6.8 Q7.4 0.8 7.4 1.4 V2.8 Q7.4 3.4 6.8 3.4 H1.6 Q1 3.4 1 2.8 V1.4 Q1 0.8 1.6 0.8 Z'
             ' M7.4 1.75 H9.2 V5.2 H5.3 V6.2 H4.5 V4.4 H8.4 V2.45 H7.4 Z M4.1 6.2 H5.7 V9.6 Q5.7 10 5.3 10 H4.5 Q4.1 10 4.1 9.6 Z', 'nonzero', 45),
    '动土': ('M3.4 0.2 H6.6 V1.5 H5.65 V5.1 H4.35 V1.5 H3.4 Z M2.7 5.1 H7.3 V7.7 C7.3 9 6.1 9.8 5 10 C3.9 9.8 2.7 9 2.7 7.7 Z',
             'nonzero', 45),                                                                       # 铲子
}
LAYER = {
    '会友': [('M6.9 0.7 a1.55 1.55 0 1 1 -0.01 0 Z M4.6 8.8 C4.8 6.2 5.8 4.9 6.9 4.9 C8.5 4.9 9.9 6.1 9.9 8 V8.8 Z', 'nonzero', 0),
             ('M3.9 1.4 a1.95 1.95 0 1 1 -0.01 0 Z M0.2 10 V8.9 C0.2 6.9 1.9 5.7 3.9 5.7 C5.9 5.7 7.6 6.9 7.6 8.9 V10 Z', 'nonzero', 1)],
    '立约': [('M1 0.6 H5.6 L7.4 2.4 V9 H1 Z M5.6 0.6 V2.4 H7.4 Z M2.4 3.9 H6 V4.8 H2.4 Z M2.4 5.8 H5 V6.7 H2.4 Z', 'evenodd', 0),
             ('M7.3 5.4 a2.3 2.3 0 1 1 -0.01 0 Z', 'nonzero', 1), ('M6.6 7 H8 V8.4 H6.6 Z', 'nonzero', 2)],   # 文书 + 圆印
}
ORDER = ['开市', '立约', '会友', '出行', '嫁娶', '迁居', '修造', '动土']
YI = {'开市': {'开市'}, '立约': {'立券', '交易'}, '会友': {'会亲友'}, '出行': {'出行'},
      '嫁娶': {'嫁娶', '纳采', '订盟'}, '迁居': {'移徙', '入宅'},
      '修造': {'修造', '盖屋', '上梁', '竖柱', '起基'}, '动土': {'动土', '破土'}}
RED, INK = '#C0392B', '#141414'

def icon(name, x, y, size, color, sw=None, bg='#FCFBF8'):
    if name in LAYER:
        k = size / 10; out = []
        for d, rule, knock in LAYER[name]:
            if knock == 2: out.append(f'<path d="{d}" fill="{bg}"/>'); continue      # 镂空
            st = f' stroke="{bg}" stroke-width="0.9" paint-order="stroke"' if knock else ''
            out.append(f'<path d="{d}" fill="{color}" fill-rule="{rule}"{st}/>')
        return f'<g transform="translate({x:.2f},{y:.2f}) scale({k:.4f})">' + ''.join(out) + '</g>'
    return _icon(name, x, y, size, color)
def _icon(name, x, y, size, color):
    k = size / 10; d, rule, rot = P[name]
    r = f' rotate({rot} 5 5)' if rot else ''
    return f'<path d="{d}" transform="translate({x:.2f},{y:.2f}) scale({k:.4f}){r}" fill="{color}" fill-rule="{rule}"/>'

def yiji_of(d):
    """[(类别, '宜'|'忌')]，按固定顺序；同类既宜又忌时以忌为准"""
    from lunar_python import Solar
    l = Solar.fromYmd(d.year, d.month, d.day).getLunar()
    yi, ji = set(l.getDayYi()), set(l.getDayJi())
    out = []
    for n in ORDER:
        if YI[n] & ji: out.append((n, '忌'))
        elif YI[n] & yi: out.append((n, '宜'))
    return out

def yi_of(d): return [n for n, t in yiji_of(d) if t == '宜']
