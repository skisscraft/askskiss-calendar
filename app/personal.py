"""个人化文案与资料：由 engine.Person + 全年数据生成 profile（中英两版）。"""
from datetime import date
import qimen as Q
import engine as E

STEMS = Q.STEMS
EL_EN = {'木': 'Wood', '火': 'Fire', '土': 'Earth', '金': 'Metal', '水': 'Water'}
DIR_EN = {'北': 'N', '南': 'S', '东': 'E', '西': 'W', '东北': 'NE', '东南': 'SE', '西北': 'NW', '西南': 'SW'}
TRI = {1: '坎', 8: '艮', 3: '震', 4: '巽', 9: '离', 2: '坤', 7: '兑', 6: '乾'}
MON_EN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
TYPE_CN = {'天乙': '天乙', '九天': '九天', '生门': '生门'}
TYPE_EN = {'天乙': 'Divine Light', '九天': 'Divine Blessing', '生门': 'Divine Force'}
SEAL = {'天乙': '符', '九天': '天', '生门': '生'}

def cnum(n):
    D = '零一二三四五六七八九'
    if n < 10: return D[n]
    t, u = divmod(n, 10)
    return ('' if t == 1 else D[t]) + '十' + (D[u] if u else '')

# ---------- 十神 ----------
TG_CN = {('比', 1): '比肩', ('比', 0): '劫财', ('食', 1): '食神', ('食', 0): '伤官', ('财', 1): '偏财', ('财', 0): '正财',
         ('官', 1): '七杀', ('官', 0): '正官', ('印', 1): '偏印', ('印', 0): '正印'}
TG_EN = {'比肩': 'Friend', '劫财': 'Rob Wealth', '食神': 'Eating God', '伤官': 'Hurting Officer', '正财': 'Direct Wealth',
         '偏财': 'Indirect Wealth', '正官': 'Direct Officer', '七杀': 'Seven Killings', '正印': 'Direct Resource', '偏印': 'Indirect Resource'}
TG_AB = {'比肩': 'F', '劫财': 'RW', '食神': 'EG', '伤官': 'HO', '正财': 'DW', '偏财': 'IW', '正官': 'DO', '七杀': '7K', '正印': 'DR', '偏印': 'IR'}
def ten_god(dm, s):
    same = STEMS.index(dm) % 2 == STEMS.index(s) % 2
    return TG_CN[(E.relation(E.S_EL[dm], E.S_EL[s]), int(same))]
MAIN = dict(zip('子丑寅卯辰巳午未申酉戌亥', '癸己甲乙戊丙丁己庚辛戊壬'))

THEME_CN = {'比肩': '有主见，得同伴之助，适合独立推进', '劫财': '合作与竞争并存，宜守财', '食神': '利表达与创作，宜乐享生活',
            '伤官': '利突破与展示才华，说话留余地', '正财': '利稳定收入，宜务实理财', '偏财': '外缘机遇多，适合开拓',
            '正官': '责任与规矩当头，利考核与升迁', '七杀': '压力与挑战较大，宜果断应对', '正印': '利学习进修，易得长辈贵人相助',
            '偏印': '利钻研静守'}
HID_CN = {'比肩': '有主见，得同伴之助', '劫财': '同辈竞争，宜守财', '食神': '利表达，宜放松', '伤官': '锋芒易露，说话留余地',
          '正财': '收入宜稳守', '偏财': '外缘机遇偏多', '正官': '规矩与责任加重', '七杀': '暗有压力，宜沉着',
          '正印': '得长辈照应', '偏印': '利钻研，宜静守'}
THEME_EN = {'比肩': 'self-reliant and well supported — advance independently', '劫财': 'cooperation and rivalry coexist — guard your resources',
            '食神': 'expression and creative work flourish — savour life', '伤官': 'break new ground and display your talent, yet temper your words',
            '正财': 'favours steady income and prudent finance', '偏财': 'outside opportunities abound — a season to expand',
            '正官': 'duty and structure lead; favours reviews and promotion', '七杀': 'pressure and challenge intensify — act decisively',
            '正印': 'favours learning, with support from elders and mentors', '偏印': 'favours research and quiet mastery'}
HID_EN = {'比肩': 'A hidden Friend star lends conviction and loyal allies.', '劫财': 'A hidden Rob Wealth star stirs rivalry; guard your resources.',
          '食神': 'A hidden Eating God star eases the pace; enjoy the work.', '伤官': 'A hidden Hurting Officer sharpens your edge; choose words with care.',
          '正财': 'A hidden Direct Wealth star steadies income.', '偏财': 'A hidden Indirect Wealth opens further outside opportunities.',
          '正官': 'A hidden Direct Officer adds duty and structure.', '七杀': 'A hidden Seven Killings brings quiet pressure; stay composed.',
          '正印': 'A hidden Direct Resource brings support from elders.', '偏印': 'A hidden Indirect Resource rewards deep, quiet study.'}
PIL_CN = {'year': '年支', 'month': '月支', 'day': '日支', 'hour': '时支'}
PIL_EN = {'year': 'Year', 'month': 'Month', 'day': 'Day', 'hour': 'Hour'}
REL_CN = {('冲', 'day'): '日支逢冲，宜多与伴侣沟通家事', ('冲', 'year'): '年支逢冲，外部环境多变', ('冲', 'hour'): '时支逢冲，计划易临时变动',
          ('冲', 'month'): '月支逢冲，工作环境易有变动', ('合', 'day'): '与日支相合，人缘与家运皆顺', ('合', 'year'): '与年支相合，外援易得',
          ('合', 'hour'): '与时支相合，行事顺遂', ('合', 'month'): '与月支相合，事业助力多', ('害', 'day'): '与日支相害，留意暗耗与误会',
          ('害', 'year'): '与年支相害，留意小人', ('害', 'hour'): '与时支相害，防细节有失', ('害', 'month'): '与月支相害，防同事间摩擦',
          ('伏', None): '月支伏吟，旧事重来，宜自省'}
REL_EN = {('冲', 'day'): 'The Day branch is clashed; keep family matters in open dialogue.',
          ('冲', 'year'): 'The Year branch is clashed — expect a shifting environment.',
          ('冲', 'hour'): 'The Hour branch is clashed; plans may change at short notice.',
          ('冲', 'month'): 'The Month branch is clashed; expect changes at work.',
          ('合', 'day'): 'Combines with the Day branch — harmony at home and with others.',
          ('合', 'year'): 'Combines with the Year branch — outside help comes easily.',
          ('合', 'hour'): 'Combines with the Hour branch — matters flow smoothly.',
          ('合', 'month'): 'Combines with the Month branch — support in your career.',
          ('害', 'day'): 'Harms the Day branch; beware hidden drains and misunderstandings.',
          ('害', 'year'): 'Harms the Year branch; stay alert to petty people.',
          ('害', 'hour'): 'Harms the Hour branch — mind the details.',
          ('害', 'month'): 'Harms the Month branch; watch for friction with colleagues.',
          ('伏', None): 'The branch repeats (Fu Yin): old matters resurface; a time to reflect.'}

def month_relation(per, b):
    order = [k for k in ('day', 'hour', 'year', 'month') if k in per.nb]
    for kind, test in (('冲', lambda x: E.chong(b, x)), ('合', lambda x: frozenset((b, x)) in E.LIUHE),
                       ('害', lambda x: frozenset((b, x)) in E.HAI)):
        for k in order:
            if test(per.nb[k]): return (kind, k)
    if b in per.nb.values(): return ('伏', None)
    return None

def month_summaries(per):
    cn, en = {}, {}
    for m in range(1, 13):
        gz = Q.gz_name(Q.month_gz(date(2027, m, 15)))
        tg, tgb = ten_god(per.dm, gz[0]), ten_god(per.dm, MAIN[gz[1]])
        rel = month_relation(per, gz[1])
        a = f'月干{gz[0]}为{tg}，{THEME_CN[tg]}'
        b = REL_CN[rel] if rel else (f'月支藏{tgb}，{HID_CN[tgb]}' if tgb != tg else '')
        cn[f'M{m:02d}.summary'] = a + ('；' + b if b else '') + '。'
        t = THEME_EN[tg]; t = t[0].upper() + t[1:]
        b = REL_EN[rel] if rel else (HID_EN[tgb] if tgb != tg else '')
        en[f'M{m:02d}.summary'] = f'{TG_EN[tg]} month: {THEME_EN[tg]}.' + (' ' + b if b else '')
    return cn, en

# ---------- 八宅 ----------
BZ = {'坎': '东南 东 南 北 西 西北 东北 西南', '离': '东 东南 北 南 东北 西南 西 西北', '震': '南 北 东南 东 西南 东北 西北 西',
      '巽': '北 南 东 东南 西北 西 西南 东北', '乾': '西 东北 西南 西北 东南 北 东 南', '坤': '东北 西 西北 西南 东 南 东南 北',
      '艮': '西南 西北 西 东北 南 东 北 东南', '兑': '西北 西南 东北 西 北 东南 南 东'}
BZ_STAR = ['生气', '天医', '延年', '伏位', '祸害', '六煞', '五鬼', '绝命']
BZ_EN = {'生气': 'Sheng Qi', '天医': 'Tian Yi', '延年': 'Yan Nian', '伏位': 'Fu Wei', '祸害': 'Huo Hai', '六煞': 'Liu Sha', '五鬼': 'Wu Gui', '绝命': 'Jue Ming'}
def bazhai(gua, d): return BZ_STAR[BZ[gua].split().index(d)]

# ---------- 年度 ----------
YEAR_GZ = '丁未'
PHRASE = {'印': ('火势透干，暖局生身', 'Rising Fire warms the chart'), '比': ('同气相助，根基得固', 'kindred Fire steadies your roots'),
          '食': ('才华外露，利表达开创', 'talent finds its voice'), '财': ('财星透出，利开拓求财', 'wealth comes into view'),
          '官': ('官杀透干，压力与机遇并至', 'pressure meets opportunity')}
def year_verdict(per):
    s = per.sw[YEAR_GZ[0]] + {2: 1, 0: 0, -1: -1, -2: -1, 1: 1}[per.sw[[x for x in STEMS if E.S_EL[x] == E.B_EL[YEAR_GZ[1]]][0]]]
    return 3 if s >= 3 else 2 if s >= 1 else 1 if s >= 0 else 0

def year_copy(per):
    dm, el = per.dm, E.S_EL[per.dm]
    rel = E.relation(el, E.S_EL[YEAR_GZ[0]])
    v = year_verdict(per)
    pc, pe = PHRASE[rel]
    vc = ['宜守不宜攻', '宜守成蓄力', '有利', '大利'][v]
    ve = ['a year to hold firm', 'a steady year', 'a favourable year', 'an auspicious year'][v]
    fav = [k for k, w in sorted(((x, per.sw[x]) for x in STEMS[::2]), key=lambda t: -t[1]) if w > 0]
    fav_el = ''.join(dict.fromkeys(E.S_EL[x] for x in fav))[:2]
    fav_en = ' and '.join(EL_EN[c] for c in fav_el)
    adv_c = ['宜守不宜攻，谨慎决策', '宜守成蓄力，稳中求进', '宜稳中求进', '宜进取，忌犹豫'][v]
    adv_e = ['hold back and decide with care', 'consolidate and advance step by step', 'advance steadily', 'advance with conviction'][v]
    head2_cn = f'{pc}，{vc}{dm}{el}日主。' if v >= 2 else f'{pc}，{dm}{el}日主{vc}。'
    head2_en = f'{pe[0].upper() + pe[1:]} — {ve} for {dm} {EL_EN[el]}.'
    mb = per.p['month'][1]
    chart_cn = f'{dm}{el}生于{mb}月，喜{fav_el}{"帮扶" if per.weak else "疏通"}。{YEAR_GZ}年{pc}，{adv_c}。'
    chart_en = (f'{dm} {EL_EN[el]} born in the {mb} month thrives on {fav_en}. '
                f'In {YEAR_GZ}, {pe}: {adv_e}.')
    return {'Y.HEAD2': head2_cn, 'Y.CHART': chart_cn}, {'Y.HEAD2': head2_en, 'Y.CHART': chart_en}

# ---------- 三胜节奏 ----------
def _hard(days, k): return bool(days[k].get('hard'))
def rhythm(per, days, sx):
    yr = {k: v for k, v in sx.items() if k.startswith('2027')}
    def cnt(ms):
        c = {}
        for k in yr:
            if int(k[5:7]) in ms:
                for t in yr[k]: c[t] = c.get(t, 0) + 1
        return c
    def dom(ms):
        c = cnt(ms)
        if not c: return 'none'
        t, n = max(c.items(), key=lambda x: x[1])
        return t if n >= (0.55 if len(ms) == 1 else 0.6) * sum(c.values()) else 'mixed'
    groups = [[m] for m in range(1, 13)]
    def cost(i):
        a, b = groups[i], groups[i + 1]; da, db, dm = dom(a), dom(b), dom(a + b)
        if da == db == 'none': return 0
        if 'none' in (da, db): return 300 + len(a) + len(b)
        if dm != 'mixed': return len(a) + len(b) + (0 if da == db else 5)
        return 100 + len(a) + len(b) - (1 if 'mixed' in (da, db) else 0)
    while True:
        cs = [cost(i) for i in range(len(groups) - 1)]
        i = min(range(len(cs)), key=lambda j: cs[j])
        if len(groups) <= 7 and cs[i] >= 6: break
        if len(groups) <= 4: break
        groups[i:i + 2] = [groups[i] + groups[i + 1]]
    groups = [[dom(ms), ms] for ms in groups]
    seen = set(); rows_cn, rows_en = [], []
    for d, ms in groups:
        ks = sorted(k for k in yr if int(k[5:7]) in ms)
        lab_cn = f'{ms[0]}–{ms[-1]} 月' if len(ms) > 1 else f'{ms[0]} 月'
        lab_en = f'{MON_EN[ms[0]-1]}–{MON_EN[ms[-1]-1]}' if len(ms) > 1 else MON_EN[ms[0]-1]
        pool = [k for k in ks if d not in TYPE_CN or d in yr[k]]
        peaks = [k for k in pool if (yr[k].get(d) if d in TYPE_CN else any(yr[k].values()))]
        good = [k for k in pool if not _hard(days, k)]
        best = next((k for k in peaks if not _hard(days, k)), good[0] if good else None)
        first = d not in seen; seen.add(d)
        beat_cn = {'天乙': '定' if first else '复定', '九天': ('大发' if peaks else '发') if first else '再发',
                   '生门': '初收' if first else '再收', 'mixed': '并进', 'none': '休整'}[d]
        beat_en = {'天乙': 'Awaken' if first else 'Renew', '九天': 'Ascend' if first else 'Rise Again',
                   '生门': 'First Gains' if first else 'Harvest', 'mixed': 'Converge', 'none': 'Recharge'}[d]
        # 分布
        parts_cn, parts_en = [], []
        for t in ('天乙', '九天', '生门'):
            tk = [k for k in ks if t in yr[k]]
            if not tk: continue
            pk = [k for k in tk if yr[k][t]]
            ds = [f'{int(k[5:7])}/{int(k[8:])}' for k in tk]
            pks = '、'.join(f'{int(k[5:7])}/{int(k[8:])}' for k in pk[:3])
            if len(ks) <= 6: parts_cn.append(f'{t}{cnum(len(tk))}天（{"、".join(ds)}）' + (f'，含高峰 {pks}' if pk and len(pk) < len(tk) else ''))
            else: parts_cn.append(f'{t}{cnum(len(tk))}天' + (f'（高峰 {pks}）' if pk else ''))
            bym = {}
            for k in tk: bym.setdefault(int(k[5:7]), []).append(str(int(k[8:])))
            pke = ', '.join(f'{int(k[8:])} {MON_EN[int(k[5:7])-1]}' for k in pk[:3])
            if len(ks) <= 6: parts_en.append(f'{SEAL[t]} ×{len(tk)} (' + ' · '.join(f'{", ".join(v)} {MON_EN[m-1]}' for m, v in bym.items()) + ')')
            else: parts_en.append(f'{SEAL[t]} ×{len(tk)}' + (f' (peak {pke})' if pk else ''))
        dist_cn = '，'.join(parts_cn) if parts_cn else '无三胜日'
        dist_en = ' · '.join(parts_en) if parts_en else 'No 3 Victory Days'
        bc = f'{int(best[5:7])}/{int(best[8:])}' if best else ''
        be = f'{int(best[8:])} {MON_EN[int(best[5:7])-1]}' if best else ''
        HR = {'冲': '逢冲', '月破': '逢月破', '岁破': '逢岁破'}
        HRE = {'冲': 'clashed', '月破': 'Month Breaker', '岁破': 'Year Breaker'}
        okp = [k for k in peaks if not _hard(days, k)][:2]
        badp = [k for k in peaks if _hard(days, k)][:1]
        f_c = lambda k: f'{int(k[5:7])}/{int(k[8:])}'
        f_e = lambda k: f'{int(k[8:])} {MON_EN[int(k[5:7])-1]}'
        pick_c = '、'.join(map(f_c, okp)) if okp else bc
        pick_e = ' or '.join(map(f_e, okp)) if okp else be
        warn_c = ''.join(f'（{f_c(k)} {HR[days[k]["hard"][0]]}）' for k in badp)
        warn_e = ''.join(f' ({f_e(k)} {HRE[days[k]["hard"][0]]})' for k in badp)
        uniq = sum(1 for g in groups if g[0] == d) == 1
        top9 = d == '九天' and peaks and len(peaks) == max(sum(1 for k in yr if int(k[5:7]) in g[1] and yr[k].get('九天')) for g in groups)
        if d == '天乙':
            gist_cn = ('以正位收尾：年度复盘、拟定来年原则、拜会师长' if 12 in ms and not first else '以正位为主：立年度原则、拜师长、开始长期进修') + (f'；{pick_c} 宜定大事' if best and okp else '')
            gist_en = ('Close on Divine Light days: review the year, draft next year\'s principles, honour mentors' if 12 in ms and not first
                       else 'Divine Light first: set yearly principles, honour mentors, begin long-term study') + (f'; decide key matters on {pick_e}' if okp else '')
        elif d == '九天':
            gist_cn = ('全年最强发布窗口' if top9 else '发布窗口') + (f'：上线、官宣、重大申请宜择 {pick_c}' if best else '：上线、官宣、重大申请') + warn_c
            gist_en = ('Strongest Divine Blessing window' if top9 else 'Launch window') + (f': announce and apply on {pick_e}' if best else ': announce and apply') + warn_e
        elif d == '生门':
            gist_cn = ('全年唯一生门集中期' if uniq else '成交窗口') + '：重要谈判、报价、签约宜集中于此' + (f'，首选 {pick_c}' if best else '') + warn_c
            gist_en = ('The only cluster of Divine Force days' if uniq else 'A window to close') + ': concentrate key negotiations, quotes and signings here' + (f'; {pick_e} first' if best else '') + warn_e
        elif d == 'mixed':
            tp = [k for k in ks if yr[k].get('天乙') and not _hard(days, k)][:2]
            gist_cn = '三类俱全，定、发、收可并行' + (f'；{"、".join(map(f_c, tp))} 天乙高峰宜作关键决策' if tp else (f'；{bc} 宜作关键决策' if best else ''))
            gist_en = 'All three forces present — work them in parallel' + (f'; the Divine Light peak{"s" if len(tp) > 1 else ""} on {" and ".join(map(f_e, tp))} suit{"" if len(tp) > 1 else "s"} key decisions' if tp else (f'; {be} suits key decisions' if best else ''))
        else:
            gist_cn = ('全年唯一空月：' if uniq and len(ms) == 1 else '无三胜日：') + '复盘整理，不宜新开局'
            gist_en = ('The only quiet month: ' if uniq and len(ms) == 1 else 'A quiet stretch: ') + 'review, refine your systems, open nothing new'
        rows_cn.append((lab_cn, beat_cn, dist_cn, gist_cn)); rows_en.append((lab_en, beat_en, dist_en, gist_en))
    n = len(yr); npk = sum(1 for v in yr.values() if any(v.values()))
    cnt = {t: sum(1 for v in yr.values() if t in v) for t in ('天乙', '九天', '生门')}
    seq_c = [r[1] for r in rows_cn]; seq_e = [r[1] for r in rows_en]
    dd = lambda q: [x for i, x in enumerate(q) if i == 0 or x != q[i - 1]]
    note_cn = f'全年三胜日{cnum(n)}天，高峰{cnum(npk)}天：' + ' → '.join(dd(seq_c)) + '。'
    note_en = f'{n} days, {npk} peaks: ' + ' → '.join(dd(seq_e)) + '.'
    return rows_cn, rows_en, note_cn, note_en

# ---------- 一日示例 ----------
EX_CN = {'天乙': '定下方向：写下原则，请师长过目，吉时内定案', '九天': '对外昭告：定稿、官宣或递交申请，吉时内发出',
         '生门': '谈成一事：备好底线与方案，吉时内报价或签约'}
EX_EN = {'天乙': 'set your course: write your principles, review them with a mentor, commit within the hour',
         '九天': 'go public: finalise, announce or submit within the hour',
         '生门': 'close one deal: prepare your limits, then quote or sign within the hour'}

def build_profile(per, days, sx, best_hour):
    """best_hour(iso, face) -> (形, (时段, 方位)) 由页面引擎提供"""
    el = E.S_EL[per.dm]
    pal = per.palaces
    face = {'天乙': Q.DIR[pal['光']], '九天': Q.DIR[pal['福']], '生门': Q.DIR[pal['力']]}
    dest = Q.DIR[per.destiny]
    cn, en = month_summaries(per)
    y_cn, y_en = year_copy(per); cn.update(y_cn); en.update(y_en)
    rows_cn, rows_en, note_cn, note_en = rhythm(per, days, sx)
    cn['Y.RHYTHM.note'] = note_cn; en['Y.RHYTHM.note'] = note_en
    # 示例日
    yr = sorted(k for k in sx if k.startswith('2027'))
    cand = ([k for t in ('天乙', '九天', '生门') for k in yr if sx[k].get(t) and not days[k].get('hard')]
            or [k for k in yr if not days[k].get('hard')] or yr)
    if cand:
        k = cand[0]; t = sorted(sx[k], key=lambda x: not sx[k][x])[0]; pk = sx[k][t]
        g, (tm, dr) = best_hour(k, face[t])
        m, d = int(k[5:7]), int(k[8:])
        cn['G3.EX'] = f'例：{m} 月 {d} 日{t}{"高峰" if pk else "日"}，{tm} 时，背{face[t]}——{EX_CN[t]}。'
        en['G3.EX'] = (f'e.g. {d} {MON_EN[m-1]}, {TYPE_EN[t]}{" peak" if pk else ""}, {tm}, back to {DIR_EN[face[t]]} — {EX_EN[t]}.')
    # 方位
    by_dir = {}
    for t in ('天乙', '九天', '生门'): by_dir.setdefault(face[t], []).append(t)
    sandir_cn = ' · '.join(f'{d} {" ".join(ts)}' for d, ts in by_dir.items())
    sandir_en = ' · '.join(f'{DIR_EN[d]} {", ".join(TYPE_EN[t] for t in ts)}' for d, ts in by_dir.items())
    bz = bazhai(per.gua, '西北')
    wealth_cn = f'一白 × {bz}' + ('，亦为命宫' if dest == '西北' else '')
    wealth_en = f'1 White × {BZ_EN[bz]} ({bz})' + (', your Destiny Palace' if dest == '西北' else '')
    en['U.Y.WEALTH'] = f'Wealth Sector NW · {wealth_en}'
    en['U.Y.SANDIR'] = f'Victory Directions · {sandir_en}'
    gt = dict(zip('甲乙丙丁戊己庚辛壬癸', ['Yang Wood', 'Yin Wood', 'Yang Fire', 'Yin Fire', 'Yang Earth', 'Yin Earth',
                                       'Yang Metal', 'Yin Metal', 'Yang Water', 'Yin Water']))
    grp_en = 'West Group' if per.group == '西四命' else 'East Group'
    en['U.TOP.DMV'] = f'{per.dm} {gt[per.dm]}'
    en['U.TOP.GUAV'] = f'{per.gua} {grp_en}'
    pil = []
    for k, lab in (('year', '年柱'), ('month', '月柱'), ('day', '日主'), ('hour', '时柱')):
        gz = per.p.get(k)
        if not gz: pil.append((lab, '—', '时辰不详', 'unknown')); continue
        tg = '日元' if k == 'day' else ten_god(per.dm, gz[0])
        pil.append((lab, gz, tg, 'Self' if k == 'day' else TG_AB[tg]))
    return {
        'name': per.name, 'birth': per.birth.isoformat(), 'time': None if per.hh is None else f'{per.hh:02d}:{per.mm:02d}',
        'male': per.male, 'pillars': per.p, 'dm': per.dm, 'dm_el': el, 'weak': per.weak,
        'palaces': {k: v for k, v in pal.items()}, 'face': face, 'face_seal': {SEAL[t]: f for t, f in face.items()},
        'destiny': dest, 'destiny_tri': TRI[per.destiny], 'gua': per.gua, 'group': per.group,
        'topbar_cn': {'dm': f'{per.dm}{el}日主', 'pillars': '  '.join(per.p[k] for k in ('year', 'month', 'day', 'hour') if per.p.get(k)),
                      'dest': f'{TRI[per.destiny]} {dest}', 'gua': f'{per.gua}命', 'grp': per.group[:2]},
        'topbar_en': {'dest': f'{TRI[per.destiny]} {DIR_EN[dest]}'},
        'annual_cn': {'wealth': ('旺方 西北', wealth_cn), 'sandir': ('三胜方', sandir_cn), 'pillars': pil},
        'rhythm_cn': rows_cn, 'rhythm_en': rows_en,
        'copy_cn': cn, 'copy_en': en,
    }
