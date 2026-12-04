#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 407: crew-designs escape Dashboard. Fixes the frames that disagree with GET /api/crew/escapes/report (wire shape and the
service's rules) and adds the Dashboard states a builder needs as new Planned frames, ids escape-dashboard-*. Idempotent; --dry-run;
--out-crew PATH."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 407 (app origin/main cfaae3a85).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P3 = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))

def rd(p):
    with open(p, encoding='utf-8', newline='') as f: return f.read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad.append(t)
def bad(x): b=Bal(); b.feed(x); return len(b.bad)+len(b.st)
def dups(x):
    ids=re.findall(r'\sid="([^"]+)"',x); return {i for i in ids if ids.count(i)>1}
def fail(m): print('Pass 407: '+m); sys.exit(1)
def find(text, i):
    for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, text, re.S):
        if 'Moved to <a' not in m.group(0): return m
    fail('missing section '+i)
def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

# ---------------------------------------------------------------- markup helpers (same classes as escape-dashboard)
def planned(why):
    return '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="%s">Planned</span>' % why
WHY = 'Planned: no web page reads GET /api/crew/escapes/report yet (the report is built on the service, app #2477)'
def ic(n): return '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n
def n_(x): return format(x, ',')
def pct(c, m): return '%.1f%%' % (100.0 * c / m)
ASOF = '<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">%s</span>'
def seg(on):
    return '<span class="cwseg">' + ''.join('<span class="%s">%s days</span>' % ('on' if on == d else '', d) for d in (30, 60, 90)) + '</span>'
def head(project, on, busy=False):
    return ('<div class="t10hd"><b>Dashboard</b>' + planned(WHY) + '<span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span>'
            '<span class="t10sp"><span class="t10sel">' + ic('folder') + project + ic('down') + '</span>' + seg(on) + '</span></div>')
def tile(label, big, sub='', foot='', extra='', cls=''):
    return ('<div class="t10c %s"><span class="t10l">%s</span>%s%s%s%s</div>' % (
        cls, label, big, ('<span class="t10s">%s</span>' % sub) if sub else '', extra, ('<span class="t10f">%s</span>' % foot) if foot else '')).replace('t10c ">', 't10c">')
def big(v, small=''): return '<span class="t10b">%s%s</span>' % (v, ('<small>%s</small>' % small) if small else '')
def lines(pairs): return '<div class="t10e">' + ''.join('<span><i>%s</i><b>%s</b></span>' % p for p in pairs) + '</div>'
def bars(weeks):
    mx = max(w[1] for w in weeks) or 1
    out = []
    for lab, m, p, c in weeks:
        out.append('<div title="week of %s: %d merges, %d confirmed, %d possible"><i style="height:%d%%">%s</i><em>%d</em><em>%s</em></div>' % (
            lab, m, c, p, round(100.0 * m / mx), ('<b style="height:%d%%"></b>' % round(100.0 * c / m)) if c and m else '', m, lab))
    return '<div class="t10bars" role="img" aria-label="Merges and confirmed escapes per week">' + ''.join(out) + '</div>'
def week_lines(weeks):
    return lines([('Week of %s' % lab, '%s%s' % ('%d confirmed' % c if c else '', (' · ' if c and p else '') + ('%d possible' % p if p else ''))) for lab, m, p, c in weeks if c or p])
COLS5 = 'minmax(0,1.3fr) minmax(0,.8fr) minmax(0,.8fr) minmax(0,1fr) minmax(0,1.3fr)'
def rate_cell(row, mn):
    key, m, c, p, d = row
    if m is None or m < mn: return '<div style="color:var(--t3)">Not enough merges yet<small>%s of the %d needed</small></div>' % ('%s merges' % n_(m) if m is not None else 'merges', mn)
    return '<div><b>%s</b></div>' % pct(c, m)
def table(first, rows, mn, cols=COLS5):
    h = '<div class="aptb" style="grid-template-columns:%s"><div class="h">%s</div><div class="h">Merges</div><div class="h">Confirmed</div><div class="h">Possible · dismissed</div><div class="h">Rate</div>' % (cols, first)
    for r in rows:
        key, m, c, p, d = r
        h += '<div><b>%s</b></div><div>%s</div><div>%s</div><div>%d · %d</div>%s' % (key, n_(m), n_(c), p, d, rate_cell(r, mn))
    return h + '</div>'
def h5(t, right='Open the escape log'): return '<h5 class="t10h5">%s<span class="t10r">%s</span></h5>' % (t, right)
def fbx(title, text): return '<div class="fbx"><h6>%s</h6><p>%s</p></div>' % (title, text)
def banner(text, cls='', acts='', icon='info'): return '<div class="cwbn %s" style="margin:0">%s<span>%s</span>%s</div>' % (cls, ic(icon), text, ('<span class="acts">%s</span>' % acts) if acts else '')
def sk(*w): return ''.join('<span class="t10sk" style="width:%d%%"></span>' % x for x in w)

SAMPLE = ' Sample data: projects, engines, areas, merges, dates and counts are examples.'
# ---------------------------------------------------------------- sample data
W60 = [('7 Sep', 2, 0, 0), ('14 Sep', 4, 0, 0), ('21 Sep', 5, 0, 0), ('28 Sep', 3, 0, 0), ('5 Oct', 6, 0, 0), ('12 Oct', 4, 0, 0),
       ('19 Oct', 5, 0, 0), ('26 Oct', 5, 1, 0), ('2 Nov', 4, 1, 3)]
W90 = [('3 Aug', 1, 0, 0), ('10 Aug', 3, 0, 0), ('17 Aug', 4, 1, 0), ('24 Aug', 5, 0, 1), ('31 Aug', 4, 0, 0), ('7 Sep', 4, 0, 0),
       ('14 Sep', 4, 0, 0), ('21 Sep', 5, 0, 0), ('28 Sep', 3, 0, 0), ('5 Oct', 6, 0, 0), ('12 Oct', 4, 0, 0), ('19 Oct', 5, 0, 0),
       ('26 Oct', 5, 1, 0), ('2 Nov', 4, 1, 3)]
W60_LOW = [('7 Sep', 0, 0, 0), ('14 Sep', 1, 0, 0), ('21 Sep', 0, 0, 0), ('28 Sep', 1, 0, 0), ('5 Oct', 0, 0, 0), ('12 Oct', 1, 0, 0),
           ('19 Oct', 1, 0, 0), ('26 Oct', 0, 0, 0), ('2 Nov', 2, 0, 1)]
assert sum(w[1] for w in W60) == 38 and sum(w[1] for w in W90) == 57 and sum(w[1] for w in W60_LOW) == 6
ENG60 = [('claude', 21, 2, 1, 1), ('codex', 12, 1, 1, 0), ('opencode', 5, 0, 0, 0)]
ENG90 = [('claude', 31, 3, 2, 2), ('codex', 18, 1, 1, 0), ('opencode', 8, 0, 0, 0)]
AREA60 = [('web/app', 17, 0, 1, 0), ('web/auth', 14, 3, 1, 0), ('docs/guides', 9, 0, 0, 1), ('web/api', 6, 0, 0, 0)]
ENG_LOW = [('claude', 4, 1, 0, 0), ('codex', 2, 0, 0, 0)]
AREA_LOW = [('web/feed', 3, 1, 0, 0), ('web/cal', 2, 0, 0, 0), ('docs/notes', 1, 0, 0, 0)]
assert sum(r[1] for r in ENG60) == 38 and sum(r[2] for r in ENG60) == 3 and sum(r[3] for r in ENG60) == 2 and sum(r[4] for r in ENG60) == 1
assert sum(r[1] for r in ENG90) == 57 and sum(r[2] for r in ENG90) == 4 and sum(r[3] for r in ENG90) == 3 and sum(r[4] for r in ENG90) == 2
assert sum(r[1] for r in ENG_LOW) == 6 and sum(r[2] for r in ENG_LOW) == 1
# 16 areas of a large repo, busiest first (merges, then escapes, then key)
CUT = [('crates/core', 1920, 288), ('web/app', 1610, 190), ('web/auth', 1244, 171), ('crates/store', 980, 150), ('web/api', 842, 118),
       ('packages/ui', 760, 76), ('crates/api', 655, 74), ('web/settings', 548, 61), ('docs/guides', 431, 58), ('tests/e2e', 377, 40),
       ('web/feed', 290, 31), ('scripts/ci', 204, 22), ('infra/deploy', 133, 12), ('docs/api', 61, 6), ('tools/lint', 24, 2), ('web/legacy', 9, 1)]
CUT_ROWS = [(k, m, c, round(c * 2.75), round(c * 0.4)) for k, m, c in CUT]
CUT_TOT = (1412, 3602, 531)  # window totals count every area, cut or not; each escape is in one area, so the shown rows sum to at most these
assert all(sum(r[i] for r in CUT_ROWS) <= CUT_TOT[i - 2] for i in (2, 3, 4)), 'cut-list rows exceed the window totals'
assert len(CUT_ROWS) == 16 and [r[1] for r in CUT_ROWS] == sorted([r[1] for r in CUT_ROWS], reverse=True)

COMMON_WHY = ('No web page reads GET /api/crew/escapes/report yet and no web test draws it; the service is built and tested '
              '(app #2477, wire shape in docs/crew/escapes.md, “As built: the report”).')

def frames():
    F = []
    # 1. real figures
    body = (ASOF % 'As of Sat 7 Nov 2026, 17:00 · weeks start on Monday (UTC)'
            + '<div class="t10g t10two" style="grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)">'
            + tile('Merges and escapes by week', bars(W60), '', 'Bar height is the week’s merges; the dark part is its confirmed escapes. Possible escapes are listed here, not in the bar. A dismissed escape is in no weekly column.',
                   week_lines(W60), 't10big')
            + tile('Escapes', big('3', 'confirmed'), '2 possible · 1 dismissed, counted apart and never added', 'of 38 merges · last 60 days. Rates are per engine and per area, below')
            + '</div>'
            + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
            + tile('Why it got through', big('2', 'test gaps'), '', 'Confirmed escapes only', lines([('Tooling gap', '1'), ('Not set', '0')]))
            + tile('Checks from escapes', big('1', 'added'), '', 'Over this window’s escapes. A withdrawn check is in none of these', lines([('Being written', '1'), ('Failed', '0')]))
            + tile('Reverts', big('2', 'of 6 escapes'), 'came from a revert, in any state', 'Also counted in their own state above')
            + '</div>'
            + h5('By engine') + table('Engine', ENG60, 10)
            + h5('By area') + table('Area', AREA60, 10)
            + fbx('How the rate is counted', 'Rate is confirmed escapes over merges. Possible and dismissed escapes are left out. A row shows a rate from 10 merges, the stored minimum, and says Not enough merges yet under it. A merge counts in each area it touched, so area merges add up to more than the window’s merges.'))
    cap = ('Planned. The Dashboard with real figures: what the report gives for 60 days when the sample is enough. ' + COMMON_WHY +
           ' Weekly chart: one bar for every week the window touches, oldest first, each starting on a UTC Monday (week_start); the first week starts before the window, so it counts only merges from the window’s first day. A bar is merges, the dark part is confirmed escapes; possible escapes are listed under the chart; a dismissed escape is in no weekly column. The report has no project-wide rate, so none is drawn: a rate sits on each engine and area row, is confirmed escapes over merges, and shows from min_merges merges (10 here). Gaps (confirmed escapes only), checks (added, being written, failed; a withdrawn check is in none) and reverts (any state, also counted in its own state) are three tiles, counted apart. Areas are the first two folders of a path. Not drawn here: model and lane rows, a cut list, a low sample, the other windows, a loading or error state; each has its own frame.' + SAMPLE)
    F.append(('escape-dashboard-figures', 'Dashboard: escapes with real figures, 60 days (Planned)', cap, body, 1480))
    # 2. low sample
    body = (ASOF % 'As of Sat 7 Nov 2026, 17:00 · weeks start on Monday (UTC)'
            + banner('Fewer than 10 merges in the last 60 days (6). The counts are real; a rate on this few merges mostly says luck, so no row shows one.')
            + '<div class="t10g t10two" style="grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)">'
            + tile('Merges and escapes by week', bars(W60_LOW), '', 'Weeks with no merges are drawn as zeros, as the report sends them.', week_lines(W60_LOW), 't10big')
            + tile('Escapes', big('1', 'confirmed'), '0 possible · 0 dismissed, counted apart and never added', 'of 6 merges · last 60 days · not enough merges yet for a rate')
            + '</div>'
            + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
            + tile('Why it got through', big('1', 'test gap'), '', 'Confirmed escapes only', lines([('Tooling gap', '0'), ('Not set', '0')]))
            + tile('Checks from escapes', big('0', 'added'), '', 'Over this window’s escapes', lines([('Being written', '0'), ('Failed', '0')]))
            + tile('Reverts', big('0', 'of 1 escape'), 'came from a revert, in any state', 'Also counted in their own state')
            + '</div>'
            + h5('By engine') + table('Engine', ENG_LOW, 10)
            + h5('By area') + table('Area', AREA_LOW, 10))
    cap = ('Planned. A project under the minimum sample: 6 merges in the window, min_merges 10. Every row comes back with rate null and low_sample true, so every rate cell reads Not enough merges yet and says how many merges the row has of the minimum. The counts stay: 1 confirmed of 6 merges, zero for the rest. The service sends low_sample per row and min_merges and merges at the top; it sends no project-wide low_sample, so the banner is the page’s own test (merges below min_merges). The wording is the page’s too; the service gives only the flag and the numbers. A rate of 0.0% is not the same thing: a row with enough merges and no confirmed escape shows 0.0% (see escape-dashboard-figures, web/app). ' + COMMON_WHY + SAMPLE)
    F.append(('escape-dashboard-low-sample', 'Dashboard: a repo with few merges, no rate yet (Planned)', cap, body, 1270, 'orbyn-planner'))
    # 3. cut list
    body = (ASOF % 'As of Sat 7 Nov 2026, 17:00'
            + '<div class="t10g t10one">' + tile('Escapes', big('1,412', 'confirmed'), '3,602 possible · 531 dismissed, counted apart and never added', 'of 9,870 merges · last 60 days. These totals count every area, cut or not') + '</div>'
            + h5('By area') + table('Area', CUT_ROWS, 10)
            + banner('Showing the 16 busiest areas. More areas had merges in this window and are left out. Busiest first: most merges, then most escapes, then name.', icon='info'))
    cap = ('Planned. A list the report cut: by_area holds at most 16 rows (ESCAPE_REPORT_ROWS_MAX), busiest first by merges, then escapes, then key, and truncated is true when more groups existed. The line under the table says so in plain words. The report does not say how many groups were cut, so the line gives the 16 shown and never an “of N”. The totals above the table are the whole window’s, cut list or not. The same cap and the same truncated flag apply to by_engine (which also holds the model rows) and by_lane. The tail rows are low sample, since the cut keeps the busiest. ' + COMMON_WHY + SAMPLE)
    F.append(('escape-dashboard-cut-list', 'Dashboard: a long area list, cut at the busiest 16 (Planned)', cap, body, 1130, 'monorepo-legacy'))
    # 4. model and lane
    eng_rows = ('<div class="aptb" style="grid-template-columns:%s"><div class="h">Engine and model</div><div class="h">Merges</div><div class="h">Confirmed</div><div class="h">Possible · dismissed</div><div class="h">Rate</div>' % COLS5)
    NM = '<div style="color:var(--t3)">Not measured</div>'
    def eng(key, m, c, p, d): return '<div><b>%s</b></div><div>%d</div><div>%d</div><div>%d · %d</div><div><b>%s</b></div>' % (key, m, c, p, d, pct(c, m))
    def mod(name, c, p, d): return '<div style="padding-left:28px;color:var(--t2)">%s</div>%s<div>%d</div><div>%d · %d</div>%s' % (name, NM, c, p, d, NM)
    eng_rows += eng('claude', 21, 2, 1, 1) + mod('Sonnet 5.5', 1, 1, 1) + eng('codex', 12, 1, 1, 0) + mod('GPT-5.5', 1, 1, 0)
    eng_rows += '<div><b>opencode</b></div><div>5</div><div>0</div><div>0 · 0</div><div style="color:var(--t3)">Not enough merges yet<small>5 merges of the 10 needed</small></div></div>'
    lane = ('<div class="aptb" style="grid-template-columns:%s"><div class="h">Lane</div><div class="h">Merges</div><div class="h">Confirmed</div><div class="h">Possible · dismissed</div><div class="h">Rate</div>' % COLS5)
    for key, c, p, d in (('review', 2, 1, 0), ('security', 0, 1, 1), ('Unknown', 1, 0, 0)):
        lane += '<div><b>%s</b></div>%s<div>%d</div><div>%d · %d</div>%s' % (key, NM, c, p, d, NM)
    lane += '</div>'
    body = (ASOF % 'As of Sat 7 Nov 2026, 17:00'
            + h5('By engine and model') + eng_rows
            + h5('By lane') + lane
            + fbx('Why merges and rate read Not measured', 'A merge records an engine and its areas. It records no model and no lane, so there is nothing to divide an escape count by. A model and a lane are counted from the escapes alone, as they were copied onto each escape when it was logged. An escape with no model is in its engine row only; an escape with no lane is counted under Unknown.'))
    cap = ('Planned. Model and lane rows, escape counts only. The report puts the model rows in by_engine, after the engine rows, each with model set, merges null, rate null and low_sample true; the page lists each under its engine. The engine row above them is the one with merges and a rate. by_lane has one row per lane, merges null and no rate, and an escape with no lane is the key unknown, drawn as Unknown. Merges and Rate read Not measured on these rows, never a zero. The model rows count against the engine row: claude has 2 confirmed, of which 1 carries a model. Model rows share the engine list’s 16-row cap and its truncated flag. ' + COMMON_WHY + SAMPLE)
    F.append(('escape-dashboard-model-lane', 'Dashboard: by model and by lane, escape counts only (Planned)', cap, body, 900))
    # 5. window
    body = (ASOF % 'As of Sat 7 Nov 2026, 17:00 · weeks start on Monday (UTC)'
            + '<div class="t10g t10one">' + tile('Merges and escapes by week', bars(W90), '', '14 weeks: a 90 day window touches fourteen UTC Mondays here (30 days touches five, 60 days nine).', week_lines(W90), 't10big') + '</div>'
            + '<div class="t10g t10two">'
            + tile('Escapes', big('4', 'confirmed'), '3 possible · 2 dismissed, counted apart and never added', 'of 57 merges · last 90 days')
            + tile('Window', big('90 days'), 'The switch asks again with days=90', 'The figures above are for this window only. Nothing is added across windows')
            + '</div>'
            + h5('By engine') + table('Engine', ENG90, 10))
    cap = ('Planned. The window switch on the longest window. 30, 60 and 90 days are the only windows the report answers (60 when none is asked for); each press asks the report again with days=30, 60 or 90, and the figures replace those of the other window rather than add to them. A longer window touches more weeks: five UTC Mondays for 30 days, nine here for 60 and fourteen for 90, so the chart is a different length. The rates move with the merges: claude is 9.7% over 31 merges here, 9.5% over 21 in the 60 day frame. Loading and a refused window have their own frames (escape-dashboard-loading, escape-dashboard-refused). ' + COMMON_WHY + SAMPLE)
    F.append(('escape-dashboard-window', 'Dashboard: the 90 day window (Planned)', cap, body.replace('<div class="t10hd">', '<div class="t10hd">'), 900, 'orbyn-engineering', 90))
    # 6. loading
    body = (ASOF % 'Reading the last 90 days'
            + '<div class="t10g t10two" style="grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)" aria-busy="true">'
            + '<div class="t10c"><span class="t10l">Merges and escapes by week</span>' + sk(46, 78, 62) + '</div>'
            + '<div class="t10c"><span class="t10l">Escapes</span>' + sk(46, 78, 62) + '</div></div>'
            + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))" aria-busy="true">'
            + ''.join('<div class="t10c"><span class="t10l">%s</span>%s</div>' % (l, sk(46, 78)) for l in ('Why it got through', 'Checks from escapes', 'Reverts'))
            + '</div>'
            + h5('By engine', '') + '<div class="t10c" aria-busy="true">' + sk(70, 90, 54) + '</div>'
            + h5('By area', '') + '<div class="t10c" aria-busy="true">' + sk(70, 90, 54) + '</div>')
    cap = ('Planned. After a window press, or on first open, until the report answers: the tiles and tables hold placeholders and the figures of the other window are not kept, so a number is never read against the wrong window. The new window is already marked in the switch and the switch stays usable; the last press wins. The line under the title says which window is being read. A read is a local read that writes nothing. ' + COMMON_WHY + SAMPLE)
    F.append(('escape-dashboard-loading', 'Dashboard: reading a new window (Planned)', cap, body, 760, 'orbyn-engineering', 90))
    # 7. refused
    body = (ASOF % 'No window chosen'
            + banner('The Dashboard shows 30, 60 or 90 days. This project’s log window is 45 days, which the report does not take. Pick one of the three.', 'amber', '<span class="ghost">Show 60 days</span>', 'alert')
            + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
            + ''.join('<div class="t10c"><span class="t10l">%s</span><span class="t10b">—</span><span class="t10f">Shown once a window is chosen</span></div>' % l for l in ('Escapes by week', 'Escapes', 'By engine and area'))
            + '</div>')
    cap = ('Planned. The report refuses any window other than 30, 60 or 90: a days value of 45, text or empty, and a missing project, are 400 invalid_input, and nothing is counted. The switch cannot send those; the case that can reach the page is a window carried over from the log, because the log’s stored window (report_days) is any value from 1 to 365. The page then says which windows it can show, marks none in the switch and keeps every figure as a dash, never a zero. One button picks 60, the default. Amber is for what needs you; this is not a failure. ' + COMMON_WHY + SAMPLE)
    F.append(('escape-dashboard-refused', 'Dashboard: a window the report refuses (Planned)', cap, body, 520, 'orbyn-engineering', None))
    # 8. empty
    body = ('<div class="cwstate" style="margin:48px auto 0"><b>No merges in the last 60 days</b><p>Nothing reached the branch in this window, so there is nothing to count. When a merge lands it shows here by week, engine and area, and an escape against it counts from the week the merge landed. Try 90 days for a longer look.</p><span class="ghost" style="height:28px">Show 90 days</span></div>')
    cap = ('Planned. A known project with no merge in the window: merges 0, every count 0, empty lists, and a week row of zeros for every week the window touches. The page draws one line instead of an empty chart and empty tables. This is not the same as a project with merges and no escapes, which draws the figures frame with zero escapes and a rate of 0.0% on every row that has enough merges. An unknown project is refused with a 404 and is never served as an empty report, so it is not this state. ' + COMMON_WHY + SAMPLE)
    F.append(('escape-dashboard-empty', 'Dashboard: no merges in the window (Planned)', cap, body, 560, 'orbyn-engine'))
    # 9. error
    body = (banner('Can’t read the report. The escape log on this device can’t be read, so nothing is shown. Nothing was changed, and no escape was counted or removed.', 'red', '<span class="ghost">Copy the error</span><span class="btn">Try again</span>', 'alert')
            + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
            + ''.join('<div class="t10c"><span class="t10l">%s</span><span class="t10b">—</span><span class="t10f">Not shown while the report can’t be read</span></div>' % l for l in ('Escapes by week', 'Escapes', 'By engine and area'))
            + '</div>')
    cap = ('Planned. The report answers 500 unreadable when the escape log on this device is damaged. It fails closed: no half-read figures and no old numbers, so the tiles show a dash, not a zero. Red is only for the failure. Copy the error and Try again are the page’s two actions, the same as in the escape log’s error frame. An unknown project (404) reads “This project is not on this device” with the project chip still usable; it is not drawn separately. ' + COMMON_WHY + SAMPLE)
    F.append(('escape-dashboard-error', 'Dashboard: can’t read the report (Planned)', cap, body, 520))
    return F

def narrow_body():
    def card(title, chips, sub):
        return '<div class="t14card"><b>%s</b><div class="t14r">%s</div><small>%s</small></div>' % (title, ''.join('<span class="apchip">%s</span>' % c for c in chips), sub)
    return ('<div style="display:flex"><span class="t10r" style="margin-left:0;white-space:nowrap;display:inline-flex;align-items:center;gap:2px" role="link" aria-label="Open the escape log"><span style="text-decoration:underline;text-underline-offset:2px">Open the escape log</span>' + ic('right') + '</span></div>'
            '<div class="t10hd"><b>Dashboard</b>' + planned(WHY) + '<span class="rtag lo">Sample data</span></div>'
            '<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span class="t10sel">' + ic('folder') + 'orbyn-engineering' + ic('down') + '</span>' + seg(60) + '</div>'
            + ASOF % 'As of Sat 7 Nov 2026, 17:00 · weeks start on Monday (UTC)'
            + '<div class="t10g t10two">' + tile('Escapes', big('3', 'confirmed'), '2 possible · 1 dismissed, apart', 'Of 38 merges · last 60 days')
            + tile('Reverts', big('2', 'of 6'), 'came from a revert', 'Also counted in their own state') + '</div>'
            + '<div class="t10g t10one">' + tile('Merges and escapes by week', bars(W60), '', 'Bar height is merges; the dark part is confirmed escapes.', week_lines(W60), 't10big') + '</div>'
            + '<div class="t10g t10two">' + tile('Why it got through', big('2', 'test gaps'), '', 'Tooling gap 1 · Not set 0')
            + tile('Checks from escapes', big('1', 'added'), '', 'Being written 1 · Failed 0') + '</div>'
            + h5('By engine', '')
            + card('claude', ['2 confirmed', '1 possible', '1 dismissed'], '21 merges · rate 9.5%')
            + card('codex', ['1 confirmed', '1 possible', '0 dismissed'], '12 merges · rate 8.3%')
            + card('opencode', ['0 confirmed', '0 possible', '0 dismissed'], '5 merges · Not enough merges yet (5 of the 10 needed)')
            + h5('By area', '')
            + card('web/app', ['0 confirmed', '1 possible', '0 dismissed'], '17 merges · rate 0.0%')
            + card('web/auth', ['3 confirmed', '1 possible', '0 dismissed'], '14 merges · rate 21.4%')
            + card('docs/guides', ['0 confirmed', '0 possible', '1 dismissed'], '9 merges · Not enough merges yet (9 of the 10 needed)')
            + card('web/api', ['0 confirmed', '0 possible', '0 dismissed'], '6 merges · Not enough merges yet (6 of the 10 needed)')
            + '<small style="color:var(--t3);font-size:11.5px">Model and lane rows, a cut list and the other windows are in their own frames.</small>')

# ---------------------------------------------------------------- edits to existing frames
OLDCOLS = '<div class="h">Escaped</div><div class="h">How</div><div class="h">Checks from them</div>'
NEWCOLS = '<div class="h">Merges</div><div class="h">Confirmed</div><div class="h">Rate</div>'
ED = [
 ('escape-dashboard', [
  (OLDCOLS, NEWCOLS, 2),
  ('<b>claude · Sonnet 5.5</b>', '<b>claude</b>', 1), ('<b>codex · GPT-5.5</b>', '<b>codex</b>', 1), ('<b>opencode · DeepSeek V4</b>', '<b>opencode</b>', 1),
  ('<span class="t10l">Escape rate</span>', '<span class="t10l">Confirmed escapes</span>', 1),
  ('<span class="t10s">of merges got past review and checks</span>', '<span class="t10s">of the window’s merges. A rate is per engine and per area, below</span>', 1),
  ('a rate will show from 10 merges and count confirmed escapes only (possible ones stay apart)', 'a group will show a rate from the stored minimum of merges (10 until someone stores another) and the rate will count confirmed escapes only (possible and dismissed ones stay apart)', 1),
  ('Pass 394 (app origin/main 018ab5eb0).</p>', 'Pass 394 (app origin/main 018ab5eb0). Pass 407 note. The table columns now match what a report row gives (key, merges, confirmed, possible and dismissed, rate), where they said How and Checks from them, which a row does not carry (reverts and checks are counted for the window as a whole). Rows are keyed by engine; a model is its own row, drawn in escape-dashboard-model-lane, where this frame named engine and model together. The second tile reads Confirmed escapes because the report has no project-wide rate. This frame stays the state before the page reads the report; the states with figures are the Planned frames escape-dashboard-figures, -low-sample, -cut-list, -model-lane, -window, -loading, -refused, -empty, -error and -narrow. ' + PIN + '</p>', 1),
 ]),
 ('escape-settings', [
  ('Each escape counts against the engine and the area (the first two folders of a path) of the merge, and the model once the merge records one. Display only: nothing reads the counts.',
   'Each escape counts against the engine, area, model and lane copied onto it when it was logged; the area is the first two folders of a path. A merge records an engine and areas only, so merges are counted by engine and area. Display only: nothing reads the counts.', 1),
  ('<span class="sv ro">Engine · area · model when recorded</span>', '<span class="sv ro">Engine · area · model · lane</span>', 1),
  ('A group needs this many merges before a rate is shown. No rate is shown in v1', 'A group needs this many merges before a rate is shown (1 to 1,000; the report withholds a rate under it). No page draws a rate yet', 1),
  ('Opened from the Settings link in the escape log’s header', 'Pass 407 note. The stored window is 1 to 365 days, but the report answers only 30, 60 or 90; a stored window outside those is refused there (escape-dashboard-refused). ' + PIN + ' Opened from the Settings link in the escape log’s header', 1),
 ]),
 ('escape-log', [
  ('an engine under 10 merges says low sample.', 'an engine under the stored minimum (10 by default; the log’s own min_merges field, 1 to 1,000) says low sample.', 1),
  ('The model is not drawn: the merge does not record one yet.', 'The model is not drawn: a merge records none, an escape carries the model copied onto it when it was logged, and the report counts it (escape-dashboard-model-lane); this table does not draw it. Pass 407 (app origin/main cfaae3a85).', 1),
 ]),
 ('escape-low-sample', [
  ('under the 10 a rate needs, so', 'under the 10 a rate needs (the stored min_merges, 10 by default; the log carries it), so', 1),
  ('Built: the log. Sample data: the repo, engines', 'Built: the log. Pass 407 (app origin/main cfaae3a85). Sample data: the repo, engines', 1),
 ]),
]

def main():
    text = rd(P3); orig = text
    ids = [f for f in ('figures', 'low-sample', 'cut-list', 'model-lane', 'window', 'loading', 'refused', 'empty', 'error', 'narrow')]
    new_ids = ['escape-dashboard-' + i for i in ids]
    base = find(text, 'escape-dashboard').group(0)
    if PIN in base:
        if all(('<section id="%s">' % i) in text for i in new_ids): print('Pass 407: already applied'); return
        fail('partly applied')
    for i in new_ids:
        if ('<section id="%s">' % i) in text: fail('partly applied: ' + i)
    a = base.index('<div class="stage">'); b = base.index('<div class="t14pg">') + len('<div class="t14pg">')
    HEAD = base[a:b]
    assert 'style="height:890px"' in HEAD
    wide_head_prefix = HEAD
    # narrow chrome: the log's narrow window, up to its content block
    nw = find(text, 'escape-narrow-window').group(0)
    na = nw.index('<div class="stage">'); nb = nw.index('<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0">')
    NHEAD = nw[na:nb] + '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0">'
    assert 'style="width:640px;height:1030px"' in NHEAD
    NTAIL = '</div></div></main></div></div></div></section>'
    secs = []
    for fr in frames():
        sid, title, cap, body, h = fr[:5]
        project = fr[5] if len(fr) > 5 else 'orbyn-engineering'
        on = fr[6] if len(fr) > 6 else 60
        hd = head(project, on)
        if sid == 'escape-dashboard-empty': hd = head(project, 60)
        if sid == 'escape-dashboard-error': hd = head(project, 60)
        h_ = HEAD.replace('style="height:890px"', 'style="height:%dpx"' % h)
        secs.append('<section id="%s"><h2>%s</h2><p>%s %s</p>%s%s%s%s' % (sid, title, cap, PIN, h_, hd, body, '</div></div></main></div></div></div></section>'))
    ncap = ('Planned. The Dashboard in a narrow window (640 px), the layout only. The tiles are two across, the weekly chart is full width, and each engine and area row becomes a card with the same facts as the table row: confirmed, possible and dismissed apart, merges, and the rate or Not enough merges yet. The model and lane rows, the cut list and the other windows follow the same rule in their own frames. The sidebar is behind the toggle. ' + COMMON_WHY + SAMPLE)
    secs.append('<section id="escape-dashboard-narrow"><h2>Dashboard in a narrow window, 640 px (Planned)</h2><p>%s %s</p>%s%s%s' % (ncap, PIN, NHEAD.replace('height:1030px', 'height:1600px'), narrow_body(), NTAIL))
    # edits to existing frames
    for fid, edits in ED:
        m = find(text, fid); sec = m.group(0)
        if fid == 'escape-dashboard':
            # exact block check: six name rows of three Not measured cells, two three-column heads
            if sec.count('<div><b>Not measured</b></div>') != 18: fail('escape-dashboard: expected 18 Not measured cells')
        for old, new, cnt in edits: sec = rep(sec, old, new, fid, cnt)
        text = text[:m.start()] + sec + text[m.end():]
    # the table keeps its four columns: key + Merges + Confirmed + Rate
    # insert new sections after escape-dashboard
    m = find(text, 'escape-dashboard')
    text = text[:m.end()] + '\n' + '\n'.join(secs) + text[m.end():]
    # table of contents
    toc_old = '<a href="#escape-dashboard">Dashboard: escapes by engine and by area (the Dashboard page is Planned)</a>'
    titles = {s_.split('<section id="')[1].split('"')[0]: re.search(r'<h2>(.*?)</h2>', s_).group(1) for s_ in secs}
    toc_new = toc_old + ''.join('<a href="#%s">%s</a>' % (i, titles[i]) for i in new_ids)
    text = rep(text, toc_old, toc_new, 'toc')
    n = len(new_ids)
    text = rep(text, ' 660 screens, each drawn', ' %d screens, each drawn' % (660 + n), 'count')
    if bad(text) != bad(orig): fail('HTML balance changed')
    if dups(text) - dups(orig): fail('new duplicate ids')
    for i in new_ids:
        if text.count('<section id="%s">' % i) != 1: fail('section count ' + i)
        if i not in re.findall(r'href="#([^"]+)"', text): fail('no TOC link ' + i)
    if text.count('<section id=') != orig.count('<section id=') + n: fail('section total')
    if len(text.encode()) > 16700000: fail('page too large')
    print(os.path.basename(P3), len(orig.encode()), '->', len(text.encode()), '(+%d sections)' % n)
    if DRY: print('dry run: nothing written'); return
    with open(P3, 'w', encoding='utf-8', newline='') as fh: fh.write(text)
main()
