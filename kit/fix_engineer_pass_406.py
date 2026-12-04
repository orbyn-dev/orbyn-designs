#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 406: Issues saved views (app parity row F68), seven Planned frames on page 2. Idempotent; --dry-run.
The app shell, header and rows are copied at run time from the page 1 frame issues-list-built, which this script never changes."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 406 (app origin/main 8cabd74bd).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))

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
def fail(m): print('Pass 406: '+m); sys.exit(1)

IDS = ['issues-views-empty','issues-views-menu','issues-views-save','issues-views-save-refused',
       'issues-views-applied','issues-views-row-menu','issues-views-failed']
TITLES = {
 'issues-views-empty': 'Issues: saved views, none yet',
 'issues-views-menu': 'Issues: the saved views menu',
 'issues-views-save': 'Issues: save the current filters',
 'issues-views-save-refused': 'Issues: a view that cannot be saved',
 'issues-views-applied': 'Issues: a view applied, then edited',
 'issues-views-row-menu': 'Issues: rename or delete a view',
 'issues-views-failed': 'Issues: views that cannot be saved or read'}

# ---------- shared pieces ----------
def ic(n, cls='ic sm'): return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, n)
RED = 'color:var(--red);font-size:12px'
SUM = 'Open · label bug · assignee riley · sort Updated'
VIEWS = [('My open bugs', SUM), ('Needs triage', 'Open · unassigned · sort Created'), ('Closed this month', 'Closed · sort Updated')]
MORE = '<span class="icb" role="button" aria-label="More about %s" style="width:24px;height:24px;flex:none">' + ic('i-more') + '</span>'

def view_row(name, summ, active=False, more_on=False, h=44):
    chk = '<span class="cs">' + ic('i-check2') + '</span>' if active else '<span class="cs"></span>'
    more = MORE % name
    if more_on: more = more.replace('class="icb"', 'class="icb on"')
    return ('<div class="mi%s" role="menuitemradio" aria-checked="%s" style="height:%dpx;gap:8px">%s'
            '<span style="display:flex;flex-direction:column;line-height:1.25;min-width:0;flex:1"><span style="color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>'
            '<small class="t3" style="font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</small></span>%s</div>'
            % (' on' if active else '', 'true' if active else 'false', h, chk, name, summ, more))
def act_row(label, icon, dis=False):
    return '<div class="mi" role="menuitem"%s style="gap:9px%s">%s%s</div>' % (' aria-disabled="true"' if dis else '', ';opacity:.45' if dis else '', ic(icon), label)

def menu(inner, w=360, top=98, right=28, label='Views', extra=''):
    return '<div class="menu" role="dialog" aria-label="%s" style="right:%dpx;top:%dpx;width:%dpx%s">%s</div>' % (label, right, top, w, extra, inner)

def field(value, error=None, focus=True, h=36):
    cls = 'fld' + (' error' if error else '') + (' focus' if focus and not error else '')
    v = '<span class="v">%s</span>' % value if value else '<span class="ph">Name</span>'
    return ('<div class="%s"><label>Name</label><div class="inp" style="height:%dpx">%s</div>%s</div>'
            % (cls, h, v, '<span style="%s">%s</span>' % (RED, error) if error else ''))
def save_form(value, summ=SUM, error=None, save_on=True, after=None, w=360, extra_style=''):
    btn = '<span class="btn sm" role="button">Save</span>' if save_on else '<span class="btn sm dis" role="button" aria-disabled="true">Save</span>'
    inner = ('<div style="display:flex;flex-direction:column;gap:10px;padding:8px 8px 6px">' + field(value, error) +
             '<span class="t3" style="font-size:12px;line-height:1.4">' + summ + '</span>'
             '<div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost sm" role="button">Cancel</span>' + btn + '</div>' +
             ('<span style="%s">%s</span>' % (RED, after) if after else '') + '</div>')
    return inner

# ---------- the desktop shell, copied from issues-list-built ----------
def parts(p1):
    m = re.search(r'<section id="issues-list-built">((?:(?!</section>).)*)</section>', p1, re.S)
    if not m: fail('missing section issues-list-built on page 1')
    s = m.group(0)
    a = s.index('<div class="app uni has-side">'); b = s.index('<div class="tbx">')
    head = s[a:b]
    t0 = s.index('<div class="tbl">') + len('<div class="tbl">'); t1 = s.index('</main>')
    body = s[t0:t1]
    if not body.endswith('</div></div></div></div>'): fail('unexpected tail of the issues-list-built table')
    body = body[:-len('</div></div></div>')]
    pieces = re.split(r'(?=<div class="tr")', body)
    pieces = [x for x in pieces if x]
    if len(pieces) != 6: fail('expected a header and 5 rows in issues-list-built, found %d pieces' % len(pieces))
    return head.replace('<div class="app uni has-side">', '<div class="app uni has-side" style="height:540px">', 1), pieces[0], pieces[1:]

def pill(txt, on): return '<span class="pill%s">%s</span>' % (' on' if on else '', txt)
def toolbar(tab='open', search=None, nfilt=0, vlabel='Views', von=False, sw=150):
    tabs = pill('Open · 3', tab == 'open') + pill('Closed · 2', tab == 'closed') + pill('All', tab == 'all')
    sv = '<span class="v">%s</span>' % search if search else '<span class="fph">Search issues</span>'
    flt = 'Filters' + (' · %d' % nfilt if nfilt else '')
    vl = '<span style="max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>' % vlabel
    return ('<div class="tbx"><div class="tbp">' + tabs + '</div><div class="tbr"><div class="fld sr" style="width:%dpx"><div class="inp">' % sw + ic('i-search') + sv + '<kbd>/</kbd></div></div>'
            '<span class="sel" aria-haspopup="menu" aria-label="Filter by tracker"><span class="pl" style="background:var(--sel);color:var(--t1)">·</span>&nbsp;All trackers' + ic('i-down') + '</span>'
            '<span class="sel">' + ic('i-sliders') + flt + '</span>'
            '<span class="sel">Sort: Updated' + ic('i-down') + '</span>'
            '<span class="sel%s" aria-haspopup="menu" aria-label="Views">' % (' on' if von else '') + ic('i-layers') + vl + ic('i-down') + '</span></div></div>')
def chips(items, shown, total='3 open issues'):
    c = ''.join('<span class="pillx" style="height:24px;padding:0 6px 0 10px">%s <span class="icb" role="button" aria-label="Remove %s" style="width:16px;height:16px">%s</span></span>' % (t, t, ic('i-x')) for t in items)
    return ('<div style="display:flex;gap:6px;padding:0 28px 8px;align-items:center;flex-wrap:wrap">' + c +
            '<span class="t3" style="font-size:12px">%d of %s</span><span class="ghost sm" style="margin-left:auto">Clear filters</span></div>' % (shown, total))

def stage(P, tb, chip_html, rows_idx, menus):
    head, hdr, rows = P
    tbl = hdr + ''.join(rows[i] for i in rows_idx)
    return ('<div class="stage">' + head + tb + chip_html + '<div class="pad" style="padding-top:0"><div class="tbl">' + tbl + '</div></div></div>'
            + menus + '</main></div></div></div>')

# states: rows are 0 #412 (bug, auth, riley), 1 #409, 2 #405 (bug), 3 #391 closed, 4 #388 closed
def applied_state(P, menus, vlabel='My open bugs', von=True):
    return stage(P, toolbar(search=None, nfilt=2, vlabel=vlabel, von=von), chips(['label:bug', 'assignee:riley'], 1), [0], menus)
def plain_state(P, menus, vlabel='Views', von=True):
    return stage(P, toolbar(vlabel=vlabel, von=von), '', [0, 1, 2], menus)
def filtered_state(P, menus, vlabel='Views', von=True):
    return stage(P, toolbar(nfilt=2, vlabel=vlabel, von=von), chips(['label:bug', 'assignee:riley'], 1), [0], menus)

# ---------- phone ----------
def phone(sheet, title='Issues'):
    return ('<div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div><div class="ttl" style="font-size:19px">Issues</div>'
            '<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden"><span class="pill on">Open · 3</span><span class="pill">Closed · 2</span><span class="pill">All</span></div>'
            '<div class="list"><div class="prow"><b style="font-weight:500"><span class="t3" style="font-weight:400;margin-right:6px">#412</span>Login sends people back to /home</b>'
            '<span class="t3" style="font-size:12px;display:block;max-width:100%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">GitHub · opened by riley</span>'
            '<span style="display:flex;gap:6px;align-items:center"><span class="pillx">Open</span><span class="pillx" style="height:20px;padding:0 8px;gap:5px"><i style="width:7px;height:7px;border-radius:50%;background:var(--c4);flex:none"></i>bug</span><span class="t3" style="font-size:12px;margin-left:auto">4m</span></span></div></div>'
            '<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div>' + sheet + '</div>')
def sheet(title, body, h, foot=''):
    return ('<div class="bsheet" style="height:%dpx" role="dialog" aria-label="%s"><div class="grab"></div><div class="sh"><b style="font-weight:500">%s</b></div>'
            '<div class="sbody" style="padding:6px 8px 0;overflow:hidden;display:flex;flex-direction:column;gap:1px">%s</div>%s</div>' % (h, title, title, body, foot))
def phone_stage(*phones): return '<div class="stage"><div class="phonepair">' + ''.join(phones) + '</div></div>'

# ---------- captions ----------
RULES = ('Views live on this device, in the browser: nothing is sent to the service and nothing is shared; shared views are Not for the beta. '
         'There is one list of views for the whole Issues page, because the list is flat across trackers. A view stores the state tab, the label, the assignee, the search text and the sort, and not the tracker. '
         'At most 20 views. A name is up to 40 characters and unique ignoring case.')
TAIL = ' Sort is drawn as offered; issue-write-not-offered draws it Planned. Not built, and no tests exist. Every name and number in the frame is a sample. '

def sections(P):
    out = {}
    def sec(i, cap, *stages):
        out[i] = '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s %s</p>%s</section>' % (i, TITLES[i], cap, PIN, ''.join(stages))
    VMENU = lambda rows, extra='': menu('<div class="mh2">Saved views</div>' + rows + extra)
    SAVE_ROW = act_row('Save current filters…', 'i-plus')
    three = lambda act=0, more=None: ''.join(view_row(n, s, active=(k == act), more_on=(k == more)) for k, (n, s) in enumerate(VIEWS))

    # 1 empty
    m = menu('<div class="mh2">Saved views</div><div style="padding:6px 9px 8px;color:var(--t3)">No saved views yet.</div><div class="msep"></div>' +
             act_row('Save current filters…', 'i-plus', dis=True) + '<div style="padding:2px 9px 6px;font-size:11.5px;color:var(--t3);padding-left:34px">Nothing to save: no filters set and the default sort.</div>', w=300)
    sec('issues-views-empty',
        'Planned. A Views control sits beside Sort in the Issues toolbar. Its menu with no saved views says “No saved views yet.” and offers “Save current filters…”, which is off here with the line “Nothing to save: no filters set and the default sort.” because the tab is Open, there is no search text, label or assignee, and the sort is Updated. The row is on whenever the tab is not Open, or any of search text, label or assignee is set, or the sort is not Updated. '
        'Not drawn: the phone, where the same menu sits in the Filters sheet (issues-views-menu), and the state when the browser cannot keep views (issues-views-failed). Rulings. ' + RULES + TAIL,
        plain_state(P, m))

    # 2 menu
    m = VMENU(three(0), '<div class="msep"></div>' + SAVE_ROW)
    sheet_body = ('<div class="mh2">Views</div>' + ''.join(view_row(n, s, active=(k == 0), h=52).replace('width:24px;height:24px', 'width:32px;height:32px') for k, (n, s) in enumerate(VIEWS)) +
                  '<div class="msep"></div>' + act_row('Save current filters…', 'i-plus').replace('gap:9px', 'gap:9px;height:44px'))
    sec('issues-views-menu',
        'Planned. The Views menu with three saved views (sample names). Each row shows the name and, under it, what the view stores; the applied view is marked with a check and the control reads its name; each row has a “⋯” that opens its row menu (issues-views-row-menu). “Save current filters…” is last. Choosing a row sets the state tab, label, assignee, search text and sort to the stored ones and the list follows. '
        'On a phone the tracker and the filters share one Filters sheet (issues-linear-list-narrow), so the views sit at the top of that sheet; the rest of the sheet is as in the filters frames and is not redrawn. ' + RULES + TAIL,
        applied_state(P, m), phone_stage(phone(sheet('Filters', sheet_body, 470))))

    # 3 save
    m = menu(save_form('My open bugs'), w=360, label='Save current filters')
    pbody = ('<div style="display:flex;flex-direction:column;gap:10px;padding:8px">' + field('My open bugs', h=40) + '<span class="t3" style="font-size:12px;line-height:1.4">' + SUM + '</span></div>')
    pfoot = '<div style="padding:12px 16px 22px;border-top:1px solid var(--line);display:flex;justify-content:flex-end;gap:8px"><span class="ghost">Cancel</span><span class="btn">Save</span></div>'
    sec('issues-views-save',
        'Planned. “Save current filters…” opens a small form under Views: a Name field, one line saying what is saved (here “' + SUM + '”), Cancel and Save. Save adds the view and the Views control then reads its name. The summary is the state tab, label, assignee, search text and sort as they are now, never the tracker. '
        'On a phone the same form opens as a sheet over the list. Not drawn: the keyboard, and the refusals (issues-views-save-refused). ' + RULES + TAIL,
        filtered_state(P, m), phone_stage(phone(sheet('Save current filters', pbody, 330, pfoot))))

    # 4 refused
    m1 = menu(save_form('my open bugs', error='A view with this name already exists.', save_on=False), label='Save current filters')
    m2 = menu(save_form('Triage this week', error='You have 20 saved views. Delete one to save another.', save_on=False), label='Save current filters')
    card = lambda f: '<div class="menu" role="dialog" aria-label="Save current filters" style="position:static;width:360px">%s</div>' % f
    cards = ('<div class="stage"><div class="app sheetonly" style="width:1160px;padding:28px;display:flex;gap:28px;align-items:flex-start;justify-content:center;background:var(--bg)">' +
             card(save_form('', error='The name cannot be empty.', save_on=False)) +
             card(save_form('Open bugs assigned to riley that still need a reply', error='The name is over 40 characters.', save_on=False)) + '</div></div>')
    sec('issues-views-save-refused',
        'Planned. The same form when the name cannot be used: one red sentence under the field, in the style of the title editor, and Save stays off until the name can be used. Drawn: a duplicate name (“A view with this name already exists.”, the comparison ignores case), then the limit, then an empty name (“The name cannot be empty.”) and a name over 40 characters (“The name is over 40 characters.”) side by side. '
        'The limit state keeps the form open so the person can still read it: “You have 20 saved views. Delete one to save another.” with Save off; deleting a view is in issues-views-row-menu. Not drawn: the phone sheet, which shows the same sentence under its field. ' + RULES + TAIL,
        filtered_state(P, m1), filtered_state(P, m2), cards)

    # 5 applied
    m2 = VMENU(three(0), '<div class="msep"></div>' + act_row('Update this view', 'i-refresh') + act_row('Save as new view…', 'i-plus'))
    sec('issues-views-applied',
        'Planned. A view applied: the Views control reads the view’s name and the tab, chips, search and sort match what the view stores. The first stage has the menu closed. The second stage, with the menu open, is the same page after the person removes the assignee chip: the control reads “My open bugs · edited”, the list grows from one issue to two, and the menu offers “Update this view” (stores the current filters under the same name) and “Save as new view…” (opens the name form, issues-views-save). '
        'Any change to the tab, label, assignee, search text or sort marks the view as edited; changing the tracker does not, because a view does not store it. A long name is cut with an ellipsis in the control. Not drawn: the phone. ' + RULES + TAIL,
        applied_state(P, '', von=False),
        stage(P, toolbar(nfilt=1, vlabel='My open bugs · edited', von=True, sw=130), chips(['label:bug'], 2), [0, 2], m2))

    # 6 row menu
    rm = menu('<div class="mi" role="menuitem" style="gap:9px">' + ic('i-edit') + 'Rename</div><div class="mi red" role="menuitem" style="gap:9px">' + ic('i-trash') + 'Delete</div>', w=140, top=208, right=36, label='Row menu')
    rename = ('<div style="padding:6px 9px 8px;display:flex;flex-direction:column;gap:8px">' + field('Needs triage', h=32) +
              '<div style="display:flex;justify-content:flex-end;gap:6px"><span class="ghost sm" role="button">Cancel</span><span class="btn sm" role="button">Save</span></div></div>')
    delete = ('<div style="padding:8px 9px 8px;display:flex;flex-direction:column;gap:8px"><span style="color:var(--t1)">Delete “Needs triage”?</span>'
              '<div style="display:flex;justify-content:flex-end;gap:6px"><span class="ghost sm" role="button">Cancel</span><span class="danger" role="button" style="height:26px;padding:0 10px;border-radius:8px;font-size:12px">Delete</span></div></div>')
    mk = lambda mid: VMENU(view_row(*VIEWS[0], active=True) + mid + view_row(*VIEWS[2]), '<div class="msep"></div>' + SAVE_ROW)
    sec('issues-views-row-menu',
        'Planned. The “⋯” on a row opens a row menu with Rename and Delete. Rename puts a name field in place of the row, with Save and Cancel; the name rules are the same as for a new view (issues-views-save-refused). Delete asks in place of the row: “Delete “Needs triage”?” with Cancel and Delete. Deleting cannot be undone, which is why it asks; it removes only the saved view from this device, and the filters on the page stay as they are. '
        'Drawn in three stages: the row menu, the rename form, the delete question. Not drawn: the phone. ' + RULES + TAIL,
        applied_state(P, mk(view_row(*VIEWS[1], more_on=True)) + rm), applied_state(P, mk(rename)), applied_state(P, mk(delete)))

    # 7 failed
    m1 = menu(save_form('Triage this week', after='Views can’t be saved in this browser. Nothing changed.'), label='Save current filters')
    warn = ('<div class="banner warn" style="margin:4px 2px 2px;padding:8px 10px;font-size:12px;gap:8px">' + ic('i-alert') +
            '<div style="flex:1;min-width:0">1 saved view couldn’t be read and was left out.</div><div class="end"><span class="ghost sm" role="button">Forget it</span></div></div>')
    m2 = VMENU(view_row(*VIEWS[0], active=True) + view_row(*VIEWS[2]), '<div class="msep"></div>' + warn + '<div class="msep"></div>' + SAVE_ROW)
    sec('issues-views-failed',
        'Planned. Two things that can go wrong with the browser’s own storage. First, Save when the browser refuses to keep it (storage off or full): the form stays open as typed and says “Views can’t be saved in this browser. Nothing changed.” under its buttons, in the red line of the other refused edits; nothing is added to the list. '
        'Second, a stored view that cannot be read: it is left out of the list, the menu says “1 saved view couldn’t be read and was left out.” and “Forget it” removes that stored entry from this browser. The views that can be read still work. Not drawn: the phone. ' + RULES + TAIL,
        filtered_state(P, m1), applied_state(P, m2))
    return out

def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    t2 = pages[P2]
    have = [i for i in IDS if '<section id="%s">' % i in t2]
    if len(have) == len(IDS) and all(PIN in re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t2, re.S).group(0) for i in IDS):
        print('Pass 406: already applied'); return
    if have: fail('partly applied: ' + ', '.join(have))
    new = sections(parts(pages[P1]))
    anchor = '</section><p class="group-h">Earlier screens (moved from page 1)</p>'
    if t2.count(anchor) != 1: fail('expected one group-h anchor, found %d' % t2.count(anchor))
    t2 = t2.replace(anchor, '</section>' + ''.join('\n  ' + new[i] for i in IDS) + '\n' + anchor[len('</section>'):], 1)
    toc_old = '<a href="#issue-write-new-with-scope">Issues: New issue, repository chosen</a>'
    if t2.count(toc_old) != 1: fail('expected one contents entry for issue-write-new-with-scope')
    t2 = t2.replace(toc_old, toc_old + ''.join('<a href="#%s">%s</a>' % (i, TITLES[i]) for i in IDS), 1)
    pages[P2] = t2
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids: %s' % sorted(dups(pages[q]) - dups(orig[q])))
    if pages[P1] != orig[P1]: fail('page 1 changed')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
