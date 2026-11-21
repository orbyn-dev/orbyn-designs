"""Frames for the merge dialog (as built) and the pull list at 800, 700, 640 and 580 px of window width.

Every function takes the page source `src` and returns HTML built from sections that are already on the page
(the chrome and the detail page behind the dialog, the list rows, the phone toolbar), so nothing is re-drawn by hand twice.
Called from kit/fix_engineer_pr_merge_columns.py."""
import re

CREW = '<span class="pf-crewrun pf-first" title="Made by a crew. Opens its run page."><svg class="ic sm" aria-hidden="true"><use href="#i-flow"/></svg> Crew run</span>'
AMBER = 'color:var(--amber-text)'


def ic(n, cls='ic sm', st=''):
    s = (' style="%s"' % st) if st else ''
    return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (cls, s, n)


def sec(src, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), src, re.S)
    assert m, sid
    return m.group(0)


# --------------------------------------------------------------------------- merge dialog

BODY_LINES = ['Login returns people to the page they came from.',
              '',
              '- Checks that next stays on this origin',
              '- Tests cover the redirect and the fallback']
ERROR_TEXT = 'Pull request #142 can’t be merged: the base branch policy requires two approvals.'


def _cb(on=False):
    # a checkbox, not a switch: only Remove agent credits is a switch in the app
    return '<span class="cbx%s">%s</span>' % (' on' if on else '', ic('check2') if on else '')


def _check_row(label, on=False):
    return '<div class="chk" style="min-height:30px"><span style="display:inline-flex">%s</span><span style="color:var(--t1);font-size:13px">%s</span></div>' % (_cb(on), label)


def _body_field(label='Commit message'):
    lines = ''.join('<div style="min-height:19px">%s</div>' % (l or '&nbsp;') for l in BODY_LINES)
    return ('<div style="display:flex;flex-direction:column;gap:4px"><span class="t3" style="font-size:12px;font-weight:500">%s</span>'
            '<div class="field" role="textbox" aria-multiline="true" aria-label="%s" style="display:block;height:auto;height:94px;align-items:flex-start;padding:8px 12px;border-radius:9px;color:var(--t1);font-size:13px;line-height:19px;overflow:hidden">%s</div></div>'
            % (label, label, lines))


def _method_field():
    return ('<div style="display:flex;flex-direction:column;gap:4px"><span class="t3" style="font-size:12px;font-weight:500">Merge method</span>'
            '<div class="field" role="combobox" aria-label="Merge method" aria-expanded="false" style="height:34px;border-radius:9px;color:var(--t1);font-size:13px;justify-content:space-between">'
            '<span>Squash and merge</span>%s</div></div>' % ic('down'))


def dialog(method='Squash and merge', *, select=False, body=True, auto=False, delete=False, busy=False, error=None):
    """The merge dialog as MergeDialog.tsx draws it, 440 px wide (the Dialog's own width)."""
    hint = '<p style="font-size:12.5px">%s #142 into main.</p>' % method
    parts = [hint]
    if select:
        parts.append(_method_field())
    if body:
        parts.append(_body_field())
    parts.append('<div style="display:flex;flex-direction:column;gap:0">%s%s'
                 '<div class="chk" style="min-height:30px"><span class="tgl" role="switch" aria-checked="false" aria-label="Remove agent credits" aria-describedby="merge-strip-hint"></span><span style="color:var(--t1);font-size:13px">Remove agent credits</span></div></div>'
                 % (_check_row('Merge when checks pass', auto), _check_row('Delete the branch', delete)))
    parts.append('<p id="merge-strip-hint" style="font-size:12px;margin-top:-6px">Strips agent credit lines from the commit message.</p>')
    if error:
        parts.append('<p role="alert" style="color:var(--red);font-size:12.5px">%s</p>' % error)
    go = 'Enable auto-merge' if auto else 'Merge'
    if busy:
        cancel = '<span class="ghost" aria-disabled="true" style="opacity:.55">Cancel</span>'
        ok = ('<span class="btn" role="button" aria-busy="true"><i class="spin" aria-label="Working" style="margin-right:6px;border-color:color-mix(in srgb,var(--btnt) 35%%,transparent);border-top-color:var(--btnt)"></i>%s</span>' % go)
    else:
        cancel = '<span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span>'
        ok = '<span class="btn" role="button">%s</span>' % go
    return ('<div class="scrim"><div class="dlg" style="width:440px" role="dialog" aria-label="Merge pull request"><h4>Merge pull request</h4>%s<div class="acts">%s%s</div></div></div>'
            % (''.join(parts), cancel, ok))


def page_with(src, scrim_html, base_id='pr-detail-merge-dialog', method=None):
    """The detail page of pr-detail-merge-dialog with another scrim over it."""
    s = sec(src, base_id)
    a = s.index('<div class="stage">')
    k = s.index('<div class="scrim">')
    tail = '</main></div></div></div></section>'
    assert s.endswith(tail), s[-120:]
    pre = s[a:k]
    if method:
        # the merge menu chose the method, so the button behind the dialog names it
        assert pre.count('<span class="sel">Squash and merge<') == 1
        pre = pre.replace('<span class="sel">Squash and merge<', '<span class="sel">%s<' % method)
    return pre + scrim_html + tail[:-len('</section>')]


def list_with(src, scrim_html):
    s = sec(src, 'pr-row-actions-hover')
    a = s.index('<div class="stage">')
    assert '<div class="scrim">' not in s
    tail = '</main></div></div></div></section>'
    assert s.endswith(tail)
    return s[a:-len(tail)] + scrim_html + tail[:-len('</section>')]


# --------------------------------------------------------------------------- the merge menu as built

MENU_OLD = re.compile(r'<div class="menu" style="right:96px;top:412px;width:250px">.*?</div></div></main>', re.S)


def menu_html():
    return ('<div class="menu" role="menu" aria-label="Merge method" style="right:96px;top:412px;width:250px"><div class="mh2">Merge method</div>'
            '<div class="mi" role="menuitem" aria-current="true" style="color:var(--t1)">Squash and merge</div>'
            '<div class="mi" role="menuitem">Create a merge commit</div><div class="mi" role="menuitem">Rebase and merge</div><div class="msep"></div>'
            '<div class="mi" role="menuitem">%s Merge when checks pass</div><div class="mi" role="menuitem">%s Delete branch after merge</div></div>'
            % (ic('clock'), ic('trash')))


# --------------------------------------------------------------------------- list columns

# step: (name, container width, window width docked, window width drawer, tracks, title)
LADDER = [
    ('Full', '820 and up', '1100 and up', '876 to 899', '24 · title · 132 · 118 · 130 · 44 · 44', '248 and up'),
    ('Updated gone', '760 to 819', '1040 to 1099', '816 to 875', '24 · title · 132 · 118 · 130 · 44', '244 to 303'),
    ('Comments gone', '710 to 759', '990 to 1039', '766 to 815', '24 · title · 132 · 118 · 130', '250 to 299'),
    ('Checks icon, Reviewers 96', '590 to 709', '900 to 989', '646 to 765', '24 · title · 36 · 96 · 130', '248 to 367'),
    ('Reviewers gone', '544 to 589', 'none (docked from 900)', '600 to 645', '24 · title · 36 · 130', '310 to 355'),
    ('Phone list', 'under 600 window', 'none', 'under 600', '18 · title · 14 (rows only, no header)', 'whole row'),
]

ROWS = [
    ('Return to the page people came from', CREW + '#142 · fix/login · orbyn-engineering · riley', 'Ready to merge', False, 'pass', 'approved', '', False),
    ('Project icon picker', '#139 · feat/icon-picker · orbyn-engineering · mika', None, False, 'fail', 'changes', 'Review requested', False),
    ('Usage cost filters', '#138 · feat/usage-filters · orbyn-engineering · sam', None, False, 'run', None, '', False),
    ('Rename workspace', '#131 · chore/rename · orbyn-engineering · sam', 'Draft', False, 'none', 'none', '', True),
]


def _title(title, meta, state, muted):
    pill = ('<span class="pillx" style="margin-left:8px;height:18px;font-size:11px;flex:none">%s</span>' % state) if state else ''
    return ('<span style="display:block;min-width:0"><span style="display:flex;align-items:center;min-width:0">'
            '<b style="font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0"%s>%s</b>%s</span>'
            '<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s</span></span>'
            % (' class="t3"' if muted else '', title, pill, meta))


def _checks(kind, icon_only):
    if icon_only:
        return {
            'pass': '<span class="res" aria-label="Passing" title="Passing">%s</span>' % ic('check'),
            'fail': '<span class="res red" aria-label="Failing · e2e (macOS)" title="Failing · e2e (macOS)">%s</span>' % ic('x'),
            'run': '<span class="res blue" aria-label="Running · 2 of 4" title="Running · 2 of 4"><i class="spin" aria-label="Working"></i></span>',
            'none': '<span class="t3" aria-label="No checks" title="No checks">—</span>'}[kind]
    return {
        'pass': '<span class="res">%s Passing</span>' % ic('check'),
        'fail': '<span class="res red">%s Failing</span>' % ic('x'),
        'run': '<span class="res blue"><i class="spin" aria-label="Working"></i>Running · 2 of 4</span>',
        'none': '<span class="t3">No checks</span>'}[kind]


def _revs(kind):
    avs = '<span class="avs"><span class="av2" style="background:var(--c1)">RC</span><span class="av2" style="background:var(--c2)">SR</span></span>'
    if kind == 'none':
        return '<span class="t3">—</span>'
    if kind == 'approved':
        return avs + '<span class="t3" style="margin-left:6px;font-size:11.5px">Approved</span>'
    if kind == 'changes':
        return avs + '<span style="margin-left:6px;font-size:11.5px;%s">Changes</span>' % AMBER
    return avs + '<span class="t3" style="margin-left:6px;font-size:11.5px">+1</span>'


def _yours(text):
    return '<span><span style="%s">%s</span></span>' % (AMBER, text) if text else '<span><span class="t3">—</span></span>'


def _pr(muted):
    return '<span>%s</span>' % ic('pr', st='color:var(--t3)' if muted else '')


def table(step):
    """step: 'wide2' (Comments gone), 'narrow3' (icon, 96/130), 'narrow4' (Reviewers gone)."""
    grid, head = {
        'wide2': ('24px minmax(0,1fr) 132px 118px 130px', ['', 'Title and state', 'Checks', 'Reviewers', 'Your review']),
        'narrow3': ('24px minmax(0,1fr) 36px 96px 130px', ['', 'Title and state', None, 'Reviewers', 'Your review']),
        'narrow4': ('24px minmax(0,1fr) 36px 130px', ['', 'Title and state', None, 'Your review']),
    }[step]
    icon_only = step != 'wide2'
    h = ''.join('<span aria-label="Checks">%s</span>' % ic('check') if c is None else '<span>%s</span>' % c for c in head)
    out = '<div class="tbl"><div class="tr h" style="grid-template-columns:%s">%s</div>' % (grid, h)
    for title, meta, state, _a, ck, rv, your, muted in ROWS:
        cells = [_pr(muted), _title(title, meta, state, muted), '<span class="tcell">%s</span>' % _checks(ck, icon_only)]
        if step != 'narrow4':
            cells.append('<span class="tcell">%s</span>' % _revs(rv))
        cells.append(_yours(your))
        out += '<div class="tr" style="grid-template-columns:%s">%s</div>' % (grid, ''.join(cells))
    return out + '</div>'


def phone_rows():
    out = '<div class="tbl" role="list">'
    for title, meta, state, _a, ck, _rv, _y, muted in ROWS:
        chk = {'pass': '<span class="res" aria-label="Passing" title="Passing">%s</span>' % ic('check'),
               'fail': '<span class="res red" aria-label="Failing · e2e (macOS)" title="Failing · e2e (macOS)">%s</span>' % ic('x'),
               'run': '<span class="res blue" aria-label="Running · 2 of 4" title="Running · 2 of 4"><i class="spin" aria-label="Working"></i></span>',
               'none': '<span class="t3" aria-label="No checks" title="No checks">—</span>'}[ck]
        cells = ['<span>%s</span>' % ic('pr', st='color:var(--t3)' if muted else ''), _title(title, meta, state, muted), '<span class="tcell">%s</span>' % chk]
        out += '<div class="tr" role="listitem" style="grid-template-columns:18px minmax(0,1fr) 14px">%s</div>' % ''.join(cells)
    return out + '</div>'


def ladder_table(current):
    """The column widths per step, inside the stage under the window, so it is part of the frame."""
    cols = '168px 150px 120px 120px minmax(0,1fr) 96px'
    head = ['Step', 'List width', 'Window, sidebar docked', 'Window, sidebar a drawer', 'Columns (px): lead · title · Checks · Reviewers · Your review · Comments · Updated', 'Title (px)']
    cells = ''.join('<div class="h">%s</div>' % h for h in head)
    for name, cw, wd, wr, tracks, title in LADDER:
        on = ' style="background:var(--raise)"' if name == current else ''
        cells += ''.join('<div%s>%s</div>' % (on, v) for v in (('<b style="font-weight:500;color:var(--t1)">%s</b>' % name), cw, wd, wr, tracks, title))
    return ('<div style="max-width:1100px;margin-top:18px;--raise:color-mix(in srgb,var(--ink) 4%%,transparent);--line:var(--rule);--t1:var(--ink);--t2:var(--ink);--t3:var(--ink2)">'
            '<div class="bptbl" style="grid-template-columns:%s;font-size:12px">%s</div></div>' % (cols, cells))


def _chrome(src, width, height=470):
    """Title bar of a window below 900 px: the sidebar is a drawer, so only its button shows (layout-minimum)."""
    s = sec(src, 'layout-minimum')
    a = s.index('<div class="app uni has-side collapsed"')
    b = s.index('<div class="ebody"')
    head = s[a:b]
    head = re.sub(r'style="width:\d+px;height:700px"', 'style="width:%dpx;height:%dpx"' % (width, height), head, count=1)
    assert 'width:%dpx;height:%dpx' % (width, height) in head
    return head


def _page_head(src, phone=False):
    s = sec(src, 'pr-list-narrow-900')
    a = s.index('<div class="ph bar">')
    b = s.index('<div class="pad"')
    return s[a:b]


def _phone_toolbar(src):
    s = sec(src, 'pr-tb-phone')
    a = s.index('<div style="padding:0 16px 8px;display:flex;gap:6px;align-items:center">')
    b = s.index('<div class="list">', a)
    blk = s[a:b]
    # the search row, the pills and the project, filter and sort row (the chips row is for an active filter)
    parts = re.split(r'(?=<div class="hsw">)', blk)
    tb = parts[0] + parts[1] + parts[2]
    return tb.replace('Filters · 2', 'Filters').replace('class="sel on"', 'class="sel"')


def narrow_frame(src, width, step):
    chrome = _chrome(src, width, 440 if step != 'phone' else 580)
    head = _page_head(src)
    if step == 'phone':
        # the window under 600 px: refresh icon only in the bar, the phone toolbar, rows without a header, 16 px sides
        head = head[:head.index('<div class="tbx narrow">')]
        head = re.sub(r'<div class="acts">.*?</div>', '', head, count=1, flags=re.S)
        assert 'Refresh' not in head
        body = '<div style="--bg:var(--main)">%s</div><div class="pad" style="padding:0 16px 24px;gap:0">%s</div>' % (_phone_toolbar(src), phone_rows())
    else:
        body = '<div class="pad" style="padding-top:0">%s</div>' % table(step)
    cur = {'wide2': 'Comments gone', 'narrow3': 'Checks icon, Reviewers 96', 'narrow4': 'Reviewers gone', 'phone': 'Phone list'}[step]
    return ('<div class="stage">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain" style="grid-template-columns:minmax(0,1fr);position:relative"><div class="ecol">%s%s</div></main></div></div>%s</div>'
            % (chrome, head, body, ladder_table(cur)))
