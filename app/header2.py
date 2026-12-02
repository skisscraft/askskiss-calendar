# -*- coding: utf-8 -*-
"""月页左上表头 · 中英共用固定几何 (2026-11-25)
大字月名放进固定框 (左 LX, 宽 LW); 红点与三行文字一律从 TX 起, 上下沿对齐框的墨迹上下沿 (TOP/BOT)。
中文: 「九月」等 36pt (最宽「十一月」决定框宽)；英文: 「09」 44pt Inter (墨迹高度与中文相当)。"""
from PIL import ImageFont
_IB = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 200)
_IR = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 200)
_CB = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 200, index=2)
_CR = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 200, index=2)
def ink(text, size, font):
    l, t, r, b = font.getbbox(text, anchor='ls'); return l / 200 * size, t / 200 * size, r / 200 * size, b / 200 * size
import os
_V = os.environ.get('HDR', '2')
CN_SIZE, EN_SIZE, MB = (36, 44, 90) if _V == '1' else (44, 54, 94)
LX = 28
_, _t0, _, _b0 = ink('0', EN_SIZE, _IB)
TOP, BOT = MB + _t0, MB + _b0                                   # 框的墨迹上下沿 (以数字 0 为准)
LW = max(max(ink(s, CN_SIZE, _CB)[2] for s in ('十一月', '十二月')), ink('00', EN_SIZE, _IB)[2])
TX = LX + LW + 16                                               # 红点与文字的固定起点

def label_svg(text, cn, T):
    """画大字月名: 墨迹上下居中于 TOP/BOT"""
    font, size = (_CB, CN_SIZE) if cn else (_IB, EN_SIZE)
    l, t, r, b = ink(text, size, font)
    base = (TOP + BOT) / 2 - (t + b) / 2
    T(LX - l, base, text, size, '#141414', 700)

def lines_y(line1, line1_font, line1_size, s1, s1_font, s1_size, s2, s2_font):
    """三行基线: 首行字顶 = TOP, 末行字底 = BOT, 中行上下视觉间距相等"""
    _, t1, _, b1 = ink(line1, line1_size, line1_font)
    _, t3, _, b3 = ink(s1, s1_size, s1_font)
    _, t2, _, b2 = ink(s2, 8.5, s2_font)
    y1 = TOP - t1; y3 = BOT - b3
    y2 = ((y1 + b1) + (y3 + t3) - t2 - b2) / 2
    return y1, y2, y3

def fit(s1, font, maxw=562):
    sz = 10
    while font.getlength(s1) / 200 * sz > maxw - TX and sz > 8.5: sz -= 0.25
    return sz

# ---- 新三行: 标题 → 摘要(英文可两行) → 统计 ----
LEAD_T, LEAD_S, LEAD_B = 15.5, 13.5, 15       # 标题→摘要, 摘要行距, 摘要→统计
def wrap(text, font, size, width, cn):
    """按宽度断行; 英文按词, 中文按字 (标点不放行首)"""
    if font.getlength(text) / 200 * size <= width: return [text]
    if cn:
        out, cur = [], ''
        for ch in text:
            if font.getlength(cur + ch) / 200 * size > width and ch not in '，。；：、）」':
                out.append(cur); cur = ch
            else: cur += ch
        return out + [cur]
    ws = text.split(' ')
    W = lambda t: font.getlength(t) / 200 * size
    two = [(max(W(' '.join(ws[:k])), W(' '.join(ws[k:]))), k) for k in range(1, len(ws))]
    ok = [x for x in two if x[0] <= width]
    if ok: k = min(ok)[1]; return [' '.join(ws[:k]), ' '.join(ws[k:])]      # 两行时取最均衡的断点
    out, cur = [], ''
    for w in ws:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) / 200 * size > width and cur: out.append(cur); cur = w
        else: cur = t
    return out + [cur]
def block(title_font, title_size, title_sample, s1, s1_font, cn, maxw=562):
    """返回 (标题基线, 摘要各行[(基线, 文)], 摘要字号, 统计基线): 标题字顶 = 月名字顶"""
    _, t1, _, _ = ink(title_sample, title_size, title_font)
    yt = TOP - t1
    sz = 10
    lines = wrap(s1, s1_font, sz, maxw - TX, cn)
    while len(lines) > 2 and sz > 8.5:
        sz -= 0.25; lines = wrap(s1, s1_font, sz, maxw - TX, cn)
    ys = [yt + LEAD_T + i * LEAD_S for i in range(len(lines))]
    return yt, list(zip(ys, lines)), sz, ys[-1] + LEAD_B
