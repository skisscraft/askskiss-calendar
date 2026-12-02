#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
迪文 2027 丁未年 · 私人通书日历生成器
====================================
输入:
  data2027.json                  日级主数据(日柱/建除/农历/打分/层级,由时家奇门引擎预计算)
  <三胜日报告>.xlsx               S/A 级三胜日 + 吉格时辰速查(附件《迪文2027三胜日全年度报告》)
输出:
  pages/*.page                   13 个页面 (年度总览 + 12 个月)
  calendar.kanva.pptd            主入口文件

用法:
  python3 regenerate_calendar.py [三胜日报告.xlsx路径]

.kanva.pptd 格式要点 (kimi-design DSL, YAML):
  主入口: {version, title, size:[842,595], customFonts:[], theme:{colors}, pages:[...]}
  页面文件: {pageType:'content', background:{type:'solid',color}, elements:[...]}
  元素两种:
    文本: {elementId, elementType:'text', bounds:[x,y,w,h],
           content:{text, fontSize, color, bold, align:[h,v], wrap, fontFamily,
                    letterSpacing?, textDirection?('vertical')}}
    形状: {elementId, elementType:'shape', bounds:[...], shapeName:'rect',
           fill:{type:'solid',color}?, border:{style:'solid',width,color}?}
  富文本: content.text 可用 '<p style="text-align:right"><span style="color:#XXXXXX">字</span></p>'
"""

import json, yaml, re, os, sys, shutil
from datetime import date, timedelta
import openpyxl

# ============================ 路径 ============================
BASE = os.path.dirname(os.path.abspath(__file__))
DATA_JSON = os.path.join(BASE, 'data2027.json')
XLSX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, '迪文2027三胜日全年度报告.xlsx')
OUT_PAGES = os.path.join(BASE, 'pages')
OUT_PPTD = os.path.join(BASE, 'calendar.kanva.pptd')

# ============================ 样式常量 ============================
INK    = '#141414'   # 正文/凶
GRAY   = '#6E6A63'   # 次级
FAINT  = '#B9B4AA'   # 幽灵/极弱
GOLD   = '#A8842F'   # 大吉角标/旺方
GOLDDK = '#7A5F1E'   # 深金文字(时辰方位)
GOLDBG = '#F4EDDC'   # 淡金格(A级三胜日)
RED    = '#C0392B'   # 吉/警示
RED_L  = '#C97C6C'   # 建除吉(成/开)
HAIR   = '#E3DFD8'   # 细线
PAPER  = '#FCFBF8'
DEEPGOLD = '#C8963E' # S级高峰日深金底
MIDGOLD  = '#D8C391' # A级条目圆点
HEI = '思源黑体'

MON_CN = ['一月','二月','三月','四月','五月','六月','七月','八月','九月','十月','十一月','十二月']
MON_EN = ['JANUARY','FEBRUARY','MARCH','APRIL','MAY','JUNE','JULY','AUGUST','SEPTEMBER','OCTOBER','NOVEMBER','DECEMBER']
MON_GZ = ['辛丑','壬寅','癸卯','甲辰','乙巳','丙午','丁未','戊申','己酉','庚戌','辛亥','壬子']
SHORT_NOTE = {'景':'文书','杜':'冥想','死':'守静','開':'开创','生':'求财','休':'休整','傷':'竞逐'}
DOOR_COLOR = {'死':INK,'驚':GRAY,'傷':GRAY}
SIMP = {'開':'开','傷':'伤','驚':'惊'}             # 门名统一简体
DIRN = {1:'北',2:'西南',3:'东',4:'东南',5:'中',6:'西北',7:'西',8:'东北',9:'南'}
GRID_POS  = [4,9,2,3,5,7,8,1,6]                     # 宫格顺序: 巽南坤 / 震中兑 / 艮坎乾
GRID_FILL = {0:'#F0EEE9',1:'#F0EEE9',2:'#F0EEE9',4:INK,5:'#F9EEEC',6:GOLD,8:'#F7F1E3'}  # idx3,7 仅线框
NUM_COLOR = {4:'#FFFFFF',6:INK,8:GOLDDK}
NUM7 = {1:'3',8:'1',3:'5',4:'6',9:'2',2:'4',7:'9',6:'8',5:'7'}  # 2027 流年飞星 七赤入中

FESTIVALS = {date(2027,1,15):'腊八', date(2027,2,5):'除夕', date(2027,2,20):'元宵',
             date(2027,6,9):'端午', date(2027,8,8):'七夕', date(2027,9,15):'中秋',
             date(2027,10,8):'重阳'}
JQ_DATES = [('小寒',date(2027,1,5)),('大寒',date(2027,1,20)),
 ('立春',date(2027,2,4)),('雨水',date(2027,2,19)),('惊蛰',date(2027,3,6)),('春分',date(2027,3,21)),
 ('清明',date(2027,4,5)),('谷雨',date(2027,4,20)),('立夏',date(2027,5,6)),('小满',date(2027,5,21)),
 ('芒种',date(2027,6,6)),('夏至',date(2027,6,21)),('小暑',date(2027,7,7)),('大暑',date(2027,7,23)),
 ('立秋',date(2027,8,8)),('处暑',date(2027,8,23)),('白露',date(2027,9,8)),('秋分',date(2027,9,23)),
 ('寒露',date(2027,10,8)),('霜降',date(2027,10,23)),('立冬',date(2027,11,7)),('小雪',date(2027,11,22)),
 ('大雪',date(2027,12,7)),('冬至',date(2027,12,22)),('小寒',date(2028,1,6)),('大寒',date(2028,1,20))]
JIEQI_LABELS = {dd:n for n,dd in JQ_DATES}

# ============================ 元素构造 ============================
def T(eid, x,y,w,h, text, size, color, bold=False, align='left', valign='top',
      font=HEI, ls=None, wrap=False, vert=False):
    c = dict(text=text, fontSize=size, color=color, bold=bold,
             align=[align,valign], wrap=wrap, fontFamily=font)
    if ls is not None: c['letterSpacing'] = ls
    if vert: c['textDirection'] = 'vertical'
    return dict(elementId=eid, elementType='text', bounds=[x,y,w,h], content=c)

def S(eid, x,y,w,h, fill=None, border=None):
    e = dict(elementId=eid, elementType='shape', bounds=[x,y,w,h], shapeName='rect')
    if fill: e['fill'] = dict(type='solid', color=fill)
    if border: e['border'] = dict(style='solid', width=0.5, color=border)
    return e

# ============================ 数据载入 ============================
def load_days():
    data = json.load(open(DATA_JSON, encoding='utf-8'))
    days = data['days']
    meta = {int(k): v for k, v in data['meta'].items()}
    for m in meta:
        for f in ('doors', 'gods', 'stars', 'nums'):
            meta[m][f] = {int(k): v for k, v in meta[m][f].items()}
    # 2028-01-08..10 幽灵日补录(仅格子上用)
    STEMS='甲乙丙丁戊己庚辛壬癸'; BRANCHES='子丑寅卯辰巳午未申酉戌亥'
    CN_='〇一二三四五六七八九'
    def cn(n):
        t,o = divmod(n,10); return ['初','十','廿','三'][t]+CN_[o]
    for extra in [date(2028,1,8), date(2028,1,9), date(2028,1,10)]:
        idx = (54 + (extra-date(2000,1,1)).days) % 60
        n = (extra-date(2027,12,28)).days + 1
        days[extra.isoformat()] = dict(y=2028, m=1, d=extra.day,
            gz=STEMS[idx%10]+BRANCHES[idx%12], jx='平', score=0, tier='平',
            marks=[], lun=f'腊月{cn(n)}', ge=[])
    return days, meta

MON_EN_PARSE = {'Jan':1,'Feb':2,'Mar':3,'Apr':4,'May':5,'Jun':6,'Jul':7,
                'Aug':8,'Sep':9,'Oct':10,'Nov':11,'Dec':12}
def parse_date(s):
    d,m,y = s.split()
    return date(int(y), MON_EN_PARSE[m], int(d)).isoformat()

def parse_hours(cell):
    out = []
    if not cell or str(cell).strip() in ('—',''): return out
    for part in str(cell).split('、'):
        mm = re.match(r'(\d{2}):00–(\d{2}):00·(.+)', part.strip())
        if mm: out.append((f'{int(mm.group(1))}–{int(mm.group(2))}', mm.group(3)))
    return out

def load_sanxing(xlsx_path):
    """返回 (s_days:set, a_days:set, hours_lut:dict)"""
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    s_days, a_days = set(), set()
    for row in wb['高峰日精选（9天）'].iter_rows(min_row=4, values_only=True):
        if row[1]: s_days.add(parse_date(row[1]))
    for row in wb['2027三胜日（37天）'].iter_rows(min_row=4, values_only=True):
        if row[1]: a_days.add(parse_date(row[1]))
    a_days -= s_days
    hours_lut = {}
    for row in wb['吉格时辰速查（全年）'].iter_rows(min_row=4, values_only=True):
        if not row[1]: continue
        hours_lut[parse_date(row[1])] = {
            '返首': parse_hours(row[4]), '跌穴': parse_hours(row[5]), '守门': parse_hours(row[6])}
    return s_days, a_days, hours_lut

def pick_hour(iso, hours_lut):
    """优先 返首>跌穴>守门; 同格多时优先白天 05–20 点"""
    h = hours_lut.get(iso, {})
    for ge in ('返首','跌穴','守门'):
        lst = h.get(ge, [])
        if lst:
            day = [x for x in lst if 5 <= int(x[0].split('–')[0]) < 20]
            return ge, (day[0] if day else lst[0])
    return None, None

def is_conflict(iso, days):
    v = days[iso]
    return v['tier'] == '避' or v['jx'] in ('破','闭')

# ============================ 右栏条目模型 ============================
def month_sidebar_entries(m, days, s_days, a_days, hours_lut):
    """S级 -> A级(均按日期) -> 另荐1条(普通日,返首>跌穴>守门,避/破/闭除外)"""
    entries = []
    month_isos = sorted(k for k,v in days.items() if v['y']==2027 and v['m']==m)
    entries += [('S', k) for k in month_isos if k in s_days]
    entries += [('A', k) for k in month_isos if k in a_days]
    normal = [k for k in month_isos if k not in s_days and k not in a_days]
    def nrank(k):
        v = days[k]
        if v['tier']=='避' or v['jx'] in ('破','闭'): return (-1, 0)
        ge,_ = pick_hour(k, hours_lut)
        return ({'返首':2,'跌穴':1,'守门':0}.get(ge,-1),
                {'大吉':2,'吉':1,'平':0}.get(v['tier'],0))
    cands = sorted(normal, key=lambda k: nrank(k), reverse=True)
    if cands and nrank(cands[0])[0] >= 0:
        entries.append(('N', cands[0]))
    return entries

# ============================ 页头部 ============================
def build_header(m, days):
    E = []
    E.append(T('hd-kicker',34,26,300,10,'私人通书 · 丁未年 2027',8,GRAY,ls=3))
    name = MON_CN[m-1]
    E.append(T('hd-cn',34,40,len(name)*40+6,46,name,40,INK,bold=True))
    sq_x = 34 + len(name)*40 + 12
    E.append(S('hd-sq',sq_x,56,13,13,fill=RED))
    E.append(T('hd-en',sq_x+22,58,180,13,MON_EN[m-1],10,GRAY,font='Arial',ls=4))
    mdays = [date(2027,m,dd) for dd in range(1,(date(2027,m+1,1)-date(2027,m,1)).days+1)] if m<12 \
            else [date(2027,12,dd) for dd in range(1,32)]
    first_l = days[mdays[0].isoformat()]['lun']; last_l = days[mdays[-1].isoformat()]['lun']
    E.append(T('hd-sub',sq_x+22,74,240,10,f'{MON_GZ[m-1]}月 · {first_l} — {last_l}',7.5,FAINT,ls=1))
    E.append(T('hd-id1',492,34,316,13,'己土日主 · 命宫 乾（西北） · 坤命 西四',9.5,INK,align='right'))
    E.append(T('hd-id2',492,50,316,11,'庚申 · 丁亥 · 己亥 · 癸酉',8,GRAY,align='right',ls=1.5))
    # 图例: 大吉 / 吉 / ×避 / 峰(高峰)
    E.append(S('lg0',608,72,9,9,fill=GOLD));     E.append(T('lgt0',621,70,28,11,'大吉',8,GRAY))
    E.append(S('lg1',664,72,9,9,fill=RED));      E.append(T('lgt1',677,70,20,11,'吉',8,GRAY))
    E.append(T('lg2',712,70,12,12,'×',10,INK,align='center'))
    E.append(T('lgt2',725,70,20,11,'避',8,GRAY))
    E.append(S('lg4',758,72,9,9,fill=DEEPGOLD)); E.append(T('lgt4',771,70,28,11,'高峰',8,GRAY))
    E.append(S('lg3',608,87,9,9,fill=GOLDBG))
    E.append(T('lgt3',621,85,190,11,'淡金格＝三胜日 · 深金格＝高峰日',8.5,GRAY))
    return E

def build_weekbar():
    E = []
    for i, nm in enumerate('一二三四五六日'):
        x = 34 + i*78
        E.append(S(f'wd{i}',x,124,78,16,fill=INK))
        E.append(T(f'wd{i}t',x,124,78,16,nm,9,'#FFFFFF',bold=True,align='center',valign='middle'))
    return E

# ============================ 日期格子 ============================
def month_grid_dates(m):
    first = date(2027,m,1)
    start = first - timedelta(days=first.weekday())   # 周一开头
    return [start+timedelta(days=i) for i in range(42)]

def month_rows(m):
    md = month_grid_dates(m)
    return 6 if any(d.month == m for d in md[35:]) else 5

def build_cells(m, days, s_days, a_days):
    E = []
    md = month_grid_dates(m)
    ch = 88 if month_rows(m) == 5 else 75           # 六行月份(2027: 五月/八月)压缩格高
    scale = ch/88.0
    for i, dt in enumerate(md):
        fx = 34 + (i%7)*78
        fy = 140 + (i//7)*ch
        ghost = dt.month != m
        cid = f'd{dt.month:02d}{dt.day:02d}'
        v = days[dt.isoformat()]
        E.append(S(f'{cid}-fr',fx,fy,78,ch,border=HAIR))
        if ghost:
            E.append(T(f'{cid}-n',fx+8,fy+5,44,25,str(dt.day),20,FAINT,bold=True,font='Arial'))
            E.append(T(f'{cid}-lun',fx+8,fy+int(72*scale),42,10,v['lun'],7.5,FAINT))
            continue
        iso = dt.isoformat()
        is_S, is_A = iso in s_days, iso in a_days
        conflict = is_conflict(iso, days)
        if is_S:   E.append(S(f'{cid}-bg',fx,fy,78,ch,fill=DEEPGOLD))
        elif is_A: E.append(S(f'{cid}-bg',fx,fy,78,ch,fill=GOLDBG))
        E.append(T(f'{cid}-n',fx+8,fy+5,44,25,str(dt.day),20,INK,bold=True,font='Arial'))
        # 标记优先级: 避× > 峰(S) > 大吉金角 > 吉红角
        if conflict:
            E.append(T(f'{cid}-x',fx+61,fy+8,12,12,'×',10,INK,bold=True,align='center'))
        elif is_S:
            E.append(T(f'{cid}-feng',fx+60,fy+4,16,12,'峰',8.5,INK,bold=True,align='center'))
        elif v['tier'] == '大吉':
            E.append(S(f'{cid}-sq',fx+63,fy+9,9,9,fill=GOLD))
        elif v['tier'] == '吉':
            E.append(S(f'{cid}-sq',fx+63,fy+9,9,9,fill=RED))
        jx = v['jx']
        jc = RED_L if jx in ('成','开') else (INK if jx in ('破','闭') else GRAY)
        E.append(T(f'{cid}-jx',fx+26,fy+9,26,10,jx,7.5,jc,align='center'))
        if v['marks']:
            spans = ''.join(f'<span style="color:{ {"bad":INK,"mid":GRAY,"good":GOLDDK}[k] }">{t}</span>'
                            for t,k in v['marks'])
            E.append(T(f'{cid}-ev',fx+8,fy+int(36*scale),62,10,
                       f'<p style="text-align:right">{spans}</p>',7.5,INK,align='right'))
        E.append(T(f'{cid}-gz',fx+48,fy+int(48*scale),22,int(36*scale),v['gz'],11,INK,
                   align='center',valign='bottom',vert=True))
        lun = v['lun']
        lc = INK if dt in JIEQI_LABELS else (GOLDDK if lun in ('初一','十五') or dt in FESTIVALS else GRAY)
        E.append(T(f'{cid}-lun',fx+8,fy+int(72*scale),48,10,lun,7.5,lc))
    return E

# ============================ 右栏 ============================
def build_sidebar(m, days, meta, s_days, a_days, hours_lut):
    E = []
    E.append(S('vline',600,124,0.75,456,fill=HAIR))
    E.append(T('sb-h1',616,124,120,16,'本月吉时',13,INK,bold=True))
    E.append(T('sb-h1m',616,128,192,9,'吉时 · 方位 · 格',7,FAINT,align='right',ls=2))
    entries = month_sidebar_entries(m, days, s_days, a_days, hours_lut)
    PITCH = 22
    MAX_ROWS = 11                                    # 148+10*22+11 = 379 < 398
    if len(entries) > MAX_ROWS and entries[-1][0] == 'N':
        entries = entries[:-1]
    assert len(entries) <= MAX_ROWS, f'{m}月右栏 {len(entries)} 条超出'
    for i,(kind,iso) in enumerate(entries):
        if kind=='N' and i>0:
            E.append(S('pk-div',616,148+i*PITCH-6,192,0.5,fill=HAIR))
        y0 = 148 + i*PITCH
        v = days[iso]
        bc = DEEPGOLD if kind=='S' else (MIDGOLD if kind=='A' else None)
        if bc: E.append(S(f'sb{i}-b',616,y0+3,6,6,fill=bc))
        ge, slot = pick_hour(iso, hours_lut)
        conflict = is_conflict(iso, days)
        if kind=='N':
            E.append(T(f'sb{i}-l',628,y0,120,11,f"另荐 {v['m']}/{v['d']} {v['gz']}",8,GRAY))
        else:
            E.append(T(f'sb{i}-l',628,y0,44,11,f"{v['m']}/{v['d']}",8.5,INK,bold=True,font='Arial'))
            E.append(T(f'sb{i}-g',660,y0+0.5,44,10,v['gz'],7.5,GRAY))
        if conflict:
            body = f'{ge} {slot[0]}·{slot[1]}' if slot else ''
            right = (f'<p style="text-align:right"><span style="color:{GRAY}">{body}</span>'
                     f'<span style="color:{INK}"><b> 避</b></span></p>')
            E.append(T(f'sb{i}-r',690,y0+1,118,10,right,7.5,INK,align='right'))
        elif slot:
            hr, dr = slot
            gc = GOLDDK if kind!='N' else GRAY
            right = (f'<p style="text-align:right"><span style="color:{gc}">{ge}</span>'
                     f'<span style="color:{GRAY}"> {hr}·{dr}</span></p>')
            E.append(T(f'sb{i}-r',690,y0+1,118,10,right,7.5,INK,align='right'))
    # 飞星奇门宫格 (24px, 固定位置)
    gy0 = 398
    E.append(T('sb-h2',616,gy0,192,14,'本月吉方 · 飞星奇门',11,INK,bold=True))
    mt = meta[m]; doors, nums = mt['doors'], mt['nums']
    gx0, gy1, C = 676, gy0+22, 24
    for idx, pal in enumerate(GRID_POS):
        gx, gy = gx0+(idx%3)*C, gy1+(idx//3)*C
        if idx in GRID_FILL:
            cell = S(f'g3-{idx}',gx,gy,C,C,fill=GRID_FILL[idx])
            if idx==8: cell['border'] = dict(style='solid',width=0.5,color=GOLDDK)
            E.append(cell)
        else:
            E.append(S(f'g3-{idx}f',gx,gy,C,C,border=HAIR))
        if idx==4:
            E.append(T('g3-4s',gx,gy+2,C,8,'中宫',5.5,'#999999',align='center'))
            E.append(T('g3-4t',gx,gy+11,C,12,nums[5],9.5,'#FFFFFF',bold=True,align='center',font='Arial'))
            continue
        dr = doors[pal]
        E.append(T(f'g3-{idx}m',gx,gy+1,C,8,f'{SIMP.get(dr,dr)}门',6,INK if idx==6 else DOOR_COLOR.get(dr,INK),align='center'))
        E.append(T(f'g3-{idx}d',gx,gy+8,C,7,DIRN[pal],5,INK if idx==6 else GRAY,align='center'))
        E.append(T(f'g3-{idx}s',gx,gy+13,C,11,nums[pal],9.5,NUM_COLOR.get(idx,INK),bold=True,align='center',font='Arial'))
        if idx==6:
            E.append(S('g3-6k',gx+18,gy+2,5,5,fill=INK))
    ly = gy1 + 3*C + 16
    def legend(i, yy, sqc, a, b):
        E.append(S(f'sl{i}',616,yy+2,6,6,fill=sqc))
        E.append(T(f'sl{i}a',628,yy,72,10,a,7,INK))
        if b: E.append(T(f'sl{i}b',700,yy,108,9,b,6.5,GRAY))
    legend(0, ly, GOLD, '旺方 · 西', '九紫当运 × 天医方')
    legend(1, ly+15, INK, '命宫 · 西北', f"{doors[6]}门宜{SHORT_NOTE[doors[6]]}")
    legend(2, ly+30, INK, '四吉 东北·西北·西·西南', '')
    legend(3, ly+45, RED, '太岁西南 · 岁破东北', '三煞西 · 五黄东 · 忌动土')
    if mt['foot']:
        E.append(T('sb-foot',616,ly+62,192,9,mt['foot'],6.5,FAINT))
    E.append(S('sb-div',616,588,192,0.75,fill=INK))
    return E

# ============================ 月份页面 ============================
def build_month_page(m, days, meta, s_days, a_days, hours_lut):
    E = (build_header(m,days) + build_weekbar() + build_cells(m,days,s_days,a_days)
         + build_sidebar(m,days,meta,s_days,a_days,hours_lut))
    md = month_grid_dates(m)
    used = 42
    while used > 35 and all(d.month != m for d in md[used-7:used]):
        used -= 7
    def ghost_year(mo):
        if mo==12: return 2026 if m==1 else 2027
        if mo==1:  return 2028 if m==12 else 2027
        return 2027
    def rowof(e):
        mm = re.match(r'd(\d{2})(\d{2})-', e['elementId'])
        if not mm: return None
        mo, dy = int(mm.group(1)), int(mm.group(2))
        try: dt = date(ghost_year(mo), mo, dy)
        except ValueError: return 0
        start = date(2027,m,1) - timedelta(days=date(2027,m,1).weekday())
        return (dt-start).days
    return dict(pageType='content', background=dict(type='solid',color=PAPER),
                elements=[e for e in E if rowof(e) is None or rowof(e) < used])

# ============================ 年度总览页 ============================
def build_annual_page(days):
    daji = {}
    for k,v in days.items():
        if v['tier']=='大吉' and v['y']==2027:
            daji.setdefault(v['m'],[]).append((v['d'],v['gz']))
    for m in daji: daji[m].sort()
    E = []
    E.append(T('hd-kicker',34,26,300,10,'私人通书 · 丁未年 2027',8,GRAY,ls=3))
    E.append(T('hd-cn',34,40,166,46,'全年总览',40,INK,bold=True))
    E.append(S('hd-sq',202,56,13,13,fill=RED))
    E.append(T('hd-en',224,58,200,13,'YEAR AT A GLANCE',10,GRAY,font='Arial',ls=4))
    E.append(T('hd-sub',224,74,300,10,'丁未年 · 火土之年 · 大利己土日主',7.5,FAINT,ls=1))
    E.append(T('hd-id1',492,34,316,13,'己土日主 · 命宫 乾（西北） · 坤命 西四',9.5,INK,align='right'))
    E.append(T('hd-id2',492,50,316,11,'庚申 · 丁亥 · 己亥 · 癸酉',8,GRAY,align='right',ls=1.5))
    E.append(T('an-note1',492,64,316,9,'金格＝三胜日（宜大事 · 启动 · 签约）｜深金＝高峰日',7.5,GRAY,align='right'))
    E.append(T('an-note2',492,75,316,9,'右栏吉时＝当日最佳时段',7.5,GRAY,align='right'))
    E.append(T('an-h1',34,118,300,16,'流年九宫 · 七赤入中',13,INK,bold=True))
    E.append(T('an-h1m',34,122,366,9,'ANNUAL FLYING STARS',7,FAINT,align='right',ls=2))
    off_x, off_y, C = 64, 150, 48
    grid3 = [(0,0,4),(1,0,9),(2,0,2),(0,1,3),(1,1,5),(2,1,7),(0,2,8),(1,2,1),(2,2,6)]
    fills = {8:GOLD, 7:'#F9EEEC', 6:'#F7F1E3'}
    for col,row,pal in grid3:
        gx, gy = off_x+col*C, off_y+row*C
        if pal==5:
            E.append(S('an-g5',gx,gy,C,C,fill=INK))
            E.append(T('an-g5s',gx,gy+4,C,12,'中宫',8,'#999999',align='center'))
            E.append(T('an-g5t',gx,gy+22,C,20,NUM7[5],20,'#FFFFFF',bold=True,align='center',font='Arial'))
            continue
        cell = S(f'an-g{pal}',gx,gy,C,C,fill=fills.get(pal,'#F0EEE9'))
        cell['border'] = dict(style='solid',width=0.75,color=GOLDDK if pal==8 else HAIR)
        E.append(cell)
        nc = GOLDDK if pal==6 else INK                # 东北金底用黑字
        E.append(T(f'an-g{pal}d',gx,gy+4,C,10,DIRN[pal],7.5,INK if pal==8 else GRAY,align='center'))
        E.append(T(f'an-g{pal}t',gx,gy+16,C,24,NUM7[pal],20,nc,bold=True,align='center',font='Arial'))
        if pal==8: E.append(S('an-g8k',gx+C-9,gy+4,7,7,fill=INK))
    ay = off_y + 3*C + 18
    E.append(S('an-l0',64,ay,7,7,fill=GOLD))
    E.append(T('an-l0t',76,ay-2,320,11,'旺方 · 西 — 九紫当运 × 天医方',9,INK))
    E.append(S('an-l1',64,ay+18,7,7,fill=DEEPGOLD))
    E.append(T('an-l1t',76,ay+16,320,11,'深金格＝高峰日 · 淡金格＝三胜日 · 共 37 天',9,INK))
    E.append(S('an-l2',64,ay+36,7,7,fill=INK))
    E.append(T('an-l2t',76,ay+34,320,11,'命宫 · 西北 — 四吉方 东北 西北 西 西南',9,INK))
    E.append(S('an-l3',64,ay+54,7,7,fill=RED))
    E.append(T('an-l3t',76,ay+52,320,11,'太岁西南 · 岁破东北 — 三煞西 · 五黄东 · 忌动土',9,INK))
    by = ay + 84
    E.append(T('an-h2',34,by,300,16,'本命局',13,INK,bold=True))
    E.append(T('an-h2m',34,by+4,366,9,'BIRTH CHART',7,FAINT,align='right',ls=2))
    for i,(lab,gz_,ss_) in enumerate([('年柱','庚申','伤官'),('月柱','丁亥','偏印'),
                                       ('日主','己亥','日元'),('时柱','癸酉','偏财')]):
        px = 34 + i*84
        E.append(T(f'an-p{i}l',px,by+28,72,10,lab,7.5,GRAY))
        E.append(T(f'an-p{i}g',px,by+40,72,22,gz_,17,INK if lab=='日主' else '#3A3833',bold=True,font='Arial'))
        E.append(T(f'an-p{i}s',px,by+64,72,10,ss_,7.5,GOLDDK if ss_!='日元' else FAINT))
    E.append(T('an-note',34,by+84,340,30,
               '己土生于亥月，喜火土帮扶。丁未年火势透干，暖局生身，\n为近年少有的顺遂之年 — 宜进取，忌犹豫。',8.5,GRAY))
    n_daji = sum(len(v) for v in daji.values())
    CNUM = '〇一二三四五六七八九'
    cn_n = (CNUM[n_daji//10] if n_daji>=20 else '') + ('十' if n_daji>=10 else '') + (CNUM[n_daji%10] if n_daji%10 else '')
    E.append(T('an-h3',430,118,378,16,f'全年大吉日 · {cn_n}日',13,INK,bold=True))
    E.append(T('an-h3m',700,122,108,9,'GOLDEN DAYS',7,FAINT,align='right',ls=2))
    y = 148
    for m in range(1,13):
        E.append(T(f'an-m{m}n',430,y,44,13,MON_CN[m-1],9.5,INK,bold=True))
        lst = daji.get(m,[])
        E.append(T(f'an-m{m}d',478,y+1,320,12,
                   '　'.join(f"{d} {g}" for d,g in lst) if lst else '—',8.5,GRAY))
        E.append(S(f'an-m{m}ln',430,y+20,378,0.5,fill=HAIR))
        y += 28
    E.append(T('an-use-h',430,y+10,378,13,'使用心法',10,INK,bold=True))
    E.append(T('an-use',430,y+28,378,44,
        '一 · 看日 — 深金＝高峰日，淡金＝三胜日，金角为大吉，红角为吉，黑×为避。\n'
        '二 · 选时 — 右栏为当日最佳吉时与方位，出自时家奇门逐时推演。\n'
        '三 · 用事 — 吉时内面向吉方，静坐冥想或启动要事，意念专注一事。',8,GRAY))
    E.append(S('an-div',410,118,0.75,456,fill=HAIR))
    E.append(S('an-btm',34,588,774,0.75,fill=INK))
    return dict(pageType='content', background=dict(type='solid',color=PAPER), elements=E)

# ============================ 主流程 ============================
def main():
    days, meta = load_days()
    s_days, a_days, hours_lut = load_sanxing(XLSX)
    assert len(s_days)==9 and len(a_days)==28, f'S/A 数量异常: {len(s_days)}/{len(a_days)}'
    os.makedirs(OUT_PAGES, exist_ok=True)
    names = ['1_jan','2_feb','3_mar','4_apr','5_may','6_jun','7_jul','8_aug','9_sep','10_oct','11_nov','12_dec']
    pages = ['pages/0_annual.page']
    with open(os.path.join(OUT_PAGES,'0_annual.page'),'w',encoding='utf-8') as f:
        yaml.safe_dump(build_annual_page(days), f, allow_unicode=True, sort_keys=False)
    for m in range(1,13):
        pg = build_month_page(m, days, meta, s_days, a_days, hours_lut)
        with open(os.path.join(OUT_PAGES, f'{names[m-1]}.page'),'w',encoding='utf-8') as f:
            yaml.safe_dump(pg, f, allow_unicode=True, sort_keys=False)
        pages.append(f'pages/{names[m-1]}.page')
        print(f'{m:2d}月: {len(pg["elements"])} 元素, 右栏 {sum(1 for e in pg["elements"] if re.fullmatch("sb[0-9]+-l", e["elementId"]))} 条')
    pptd = dict(version='v2', title='Diwen 2027 Calendar — Full Year (Swiss Extreme)',
                size=[842,595], customFonts=[],
                theme=dict(colors=dict(ink=INK, paper=PAPER)), pages=pages)
    with open(OUT_PPTD,'w',encoding='utf-8') as f:
        yaml.safe_dump(pptd, f, allow_unicode=True, sort_keys=False)
    print('完成 ->', OUT_PPTD)

if __name__ == '__main__':
    main()
