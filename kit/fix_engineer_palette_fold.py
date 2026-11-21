#!/usr/bin/env python3
"""Palette pull request rows (A37), Android fold and hinge controls (H25, H24 in 2D) and the unclosed span in pr-detail-checks (pass 43).

Three items in one page, all drawn after the frames they belong to. Sources read (orbyn-engineering origin/main, read only):
web/src/features/workspace/palette/CommandPalette.tsx and pullSearch.test.tsx (#897), docs/parity.md rows A37, H24, H25,
output/harness-crew/eng1-parity-triage-2026-11-21.md. Code decides.

(1) A37, BUILT in web (#897, partial: not run against the real orbynd). The palette lists open pull requests under the heading "Pull requests" once two
characters are typed (MESSAGE_SEARCH_MIN = 2; the list is read once, from pullsApi.list("open"), then filtered in the browser). A row is a thread-style row:
GitPullRequest icon, the title, "#number". A row is found by title, project name or head branch (every typed word must appear in "title project branch").
The group sits after Threads and before Messages. Not in "New thread in..." and not in Go to file or Search in project. A pick is remembered by id and time only.
The code has no hint for the first character, no loading line and no error line: with one character the group is simply absent, while the list is read the
group is absent, and when the read fails the group is absent and nothing says why. "No results" shows only when the whole palette has no row.
New (8): palette-prs-title, -project, -branch, -one-char, -empty (built); -narrow (built); -loading, -unreadable (Planned: the app draws nothing there).
Edited in place: `palette` (the placeholder is "Search threads, pull requests and commands"; the description names the pull request rows).

(2) H25 + H24 (2D only), PLANNED: the app has no device panel at all (docs/parity.md H20 to H27 and H31 are open; H25 and H24 are N/A there, and no code names
adb emu fold or a hinge). Drawn as the plan for a build: the Android Emulator console takes `fold` and `unfold`; the hinge angle is the 1 to 179 degrees of a
half-open foldable. The controls show only for an AVD that reports itself foldable; any other AVD, and every iOS simulator, shows the rail exactly as
device-input-android does, with no placeholder and no disabled button. The 3D model of H24 stays excluded (no 3D).
New (10): device-fold-picker, -unfolded, -working, -folded, -unfolded-again, -none, -error, -narrow, -hinge, -hinge-narrow.

(3) pr-detail-checks: the `<span style="margin-left:auto;display:flex;...">` that holds Copy log, Re-run, Fix in a thread and their Planned pills was never
closed; the header row's `</div>` ended it. `</span>` now goes directly before that `</div>`. Browsers closed the span at the same place, so no pixel moves
(checked by DOM-independent pixel hashes in three themes, see audit/pass-42-palette-fold.md).

(4) Lead ruling (terminal is in the beta): the "After the beta" pill on the tab strip of the 16 block-* and 3 redact-* frames that carry it is removed.
(5) Lead ruling (web #920, RIGHT_TABS): Review and comments is the last built-in panel tab. The six + menus move its row after Tools,\nand the two strips of panel-tabs-narrow swap Review and Tools; texts and the tooltip follow.\nTitle pills (block-fullscreen, redact-block) are other features and stay.

Run: python3 kit/fix_engineer_palette_fold.py. Idempotent per item (each does nothing once present); counts asserted; every other byte is unchanged.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
out = src

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class _Stack(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st, self.err = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.st.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.st and self.st[-1] == tag:
            self.st.pop()
        else:
            self.err.append(tag)


def balanced(html):
    p = _Stack()
    p.feed(html)
    p.close()
    return not p.err and not p.st


def sec_span(text, i):
    a = text.index('<section id="%s">' % i)
    assert text.count('<section id="%s">' % i) == 1, i
    return a, text.index('</section>', a) + len('</section>')


def sec(i):
    a, b = sec_span(src, i)
    return src[a:b]


def sub(text, old, new, count=1):
    if text.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:100], text.count(old)))
    return text.replace(old, new)


def ic(name, cls='ic sm', style=''):
    return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (cls, (' style="%s"' % style) if style else '', name)


def raw_icon(paths, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true" viewBox="0 0 24 24">%s</svg>' % (cls, paths)


PLANNED = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
NEW_PAL = ['palette-prs-title', 'palette-prs-project', 'palette-prs-branch', 'palette-prs-one-char', 'palette-prs-empty', 'palette-prs-narrow',
           'palette-prs-loading', 'palette-prs-unreadable']
NEW_DEV = ['device-fold-picker', 'device-fold-unfolded', 'device-fold-working', 'device-fold-folded', 'device-fold-unfolded-again', 'device-fold-none',
           'device-fold-error', 'device-fold-narrow', 'device-fold-hinge', 'device-fold-hinge-narrow']
done = {'rev': False, 'term': False, 'span': False, 'palette': False, 'pal': False, 'dev': False}

# ------------------------------------------------------------------ (3) the unclosed span
a, b = sec_span(out, 'pr-detail-checks')
s3 = out[a:b]
if balanced(s3):
    done['span'] = True
else:
    OLD = ('<span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg>Fix in a thread</span>'
           '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span></div>')
    NEWS = OLD[:-len('</div>')] + '</span></div>'
    s3 = sub(s3, OLD, NEWS, 1)
    assert balanced(s3), 'pr-detail-checks is still not balanced'
    out = out[:a] + s3 + out[b:]

# ------------------------------------------------------------------ (4) terminal is in the beta: the tab-strip pill goes (lead ruling)
TERM_PILL = '<span class="sbb-label" style="margin:0 0 0 6px;font-size:11px;color:var(--t2);border-color:var(--line2)">After the beta</span>'
TERM_IDS = re.findall(r'<section id="((?:block|redact)-[^"]+)"', out)
TERM_IDS = [i for i in TERM_IDS if TERM_PILL in out[sec_span(out, i)[0]:sec_span(out, i)[1]]]
if TERM_IDS:
    assert len(TERM_IDS) == 19, len(TERM_IDS)
    for i in TERM_IDS:
        a, b = sec_span(out, i)
        t = out[a:b]
        assert t.count(TERM_PILL) == 1, i
        out = out[:a] + t.replace(TERM_PILL, '') + out[b:]
        assert balanced(out[a:a + len(t) - len(TERM_PILL)]) == balanced(t), i
    done['term'] = False
else:
    done['term'] = True

# ------------------------------------------------------------------ (5) Review and comments is the last panel tab (lead ruling; web #920 RIGHT_TABS)
# Code order: Changes, Browser, Activity, Side chat, Tools, Linked threads, Review and comments. The + menu has no Linked threads row, so the row goes after Tools.
REV_ITEM = '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg>Review and comments<span class="k"></span></div>'
TOOLS_ITEM = '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-plug"/></svg>Tools<span class="k"></span></div>'
MENU_IDS = ['explorer-non-git', 'panel-launcher-menu', 'panel-launcher-crew', 'workflow-launcher', 'device-launcher', 'device-launcher-disabled']
REV_DONE = REV_ITEM + TOOLS_ITEM
if all(REV_DONE not in out[slice(*sec_span(out, i))] for i in MENU_IDS) and all(TOOLS_ITEM + REV_ITEM in out[slice(*sec_span(out, i))] for i in MENU_IDS):
    done['rev'] = True
else:
    done['rev'] = False
    for i in MENU_IDS:
        a, b = sec_span(out, i)
        t = out[a:b]
        t = sub(t, REV_DONE, TOOLS_ITEM + REV_ITEM, 1)
        out = out[:a] + t + out[b:]
    for i, n in (('explorer-non-git', 1), ('panel-launcher-menu', 1), ('panel-tabs-narrow', 1)):
        a, b = sec_span(out, i)
        t = sub(out[a:b], 'Side chat, Review and comments, Tools', 'Side chat, Tools, Review and comments', n)
        out = out[:a] + t + out[b:]
    a, b = sec_span(out, 'panel-tabs-narrow')
    t = out[a:b]
    def tab(name, on):
        return '<span class="ptab%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">' % (' on' if on else '', 'true' if on else 'false', name, name)
    def seg(name, on):
        m = re.search(re.escape(tab(name, on)) + '.*?</span>', t, re.S)
        return m.group(0)
    for on in (False, True):
        rv = seg('Review', on)
        tl = seg('Tools', False)
        assert t.count(rv + tl) == 1
        t = t.replace(rv + tl, tl + rv)
    # the tooltip under the active Review slot follows it one slot (34 px) to the right
    t = sub(t, 'left:112px;top:44px">Review and comments', 'left:146px;top:44px">Review and comments', 1)
    t = sub(t, 'The panel starts with no tabs', 'Review and comments is always the last built-in tab, after Linked threads, so a saved layout keeps its order. The panel starts with no tabs', 1)
    out = out[:a] + t + out[b:]
    a, b = sec_span(out, 'panel-launcher-menu')
    t = sub(out[a:b], 'remains Planned and carries a small Planned pill.', 'remains Planned and carries a small Planned pill. Review and comments is the last tab of the strip, after Linked threads.', 1)
    out = out[:a] + t + out[b:]

# ------------------------------------------------------------------ (1a) the palette frame itself
a, b = sec_span(out, 'palette')
p0 = out[a:b]
if 'Search threads, pull requests and commands' in p0:
    done['palette'] = True
else:
    p1 = sub(p0, '<span style="color:var(--t3)">Search threads and commands</span>', '<span style="color:var(--t3)">Search threads, pull requests and commands</span>')
    p1 = sub(p1, 'finds actions, settings sections and threads in one list, and typing narrows it.',
             'finds actions, settings sections and threads in one list, and typing narrows it. From two typed characters it also lists open pull requests (palette-prs-title and the frames after it).')
    p1 = sub(p1, 'then threads, newest first, with their age.', 'then threads, newest first, with their age; with a query, open pull requests come after the threads.')
    assert balanced(p1) == balanced(p0)
    out = out[:a] + p1 + out[b:]

# ------------------------------------------------------------------ (1b) palette-prs-* frames
PAL_BASE = sec('palette')


def pal_frame(fid, title, desc, menu, narrow=False):
    t = PAL_BASE
    i = t.index('<div class="scrim"')
    head = t[:i]
    s = head.index('<div class="stage">')
    head = '<section id="%s"><h2>%s</h2><p>%s</p>' % (fid, title, desc) + head[s:]
    if narrow:
        head = sub(head, '<div class="app uni has-side">', '<div class="app uni has-side collapsed" style="width:640px;height:700px">')
        head = sub(head, 'aria-label="Hide sidebar"', 'aria-label="Show sidebar"')
        head = sub(head, '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">', '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">')
        head = re.sub(r'<aside class="side">.*?</aside>', '', head, count=1, flags=re.S)
        head = re.sub(r'<aside class="panel">.*?</aside>', '', head, count=1, flags=re.S)
        assert '<aside' not in head
    html = head + '<div class="scrim" style="background:rgba(0,0,0,.08)"></div>' + menu + '</div></div></section>'
    assert html.startswith('<section id="%s">' % fid) and html.count('<section') == 1
    assert balanced(html), fid
    return html


FOOT = ('<div style="display:flex;gap:14px;padding:8px 9px 2px;margin-top:6px;border-top:1px solid var(--line);font-size:11.5px;color:var(--t3)">'
        '<span><kbd>↑</kbd><kbd>↓</kbd> Navigate</span><span><kbd>Enter</kbd> Select</span><span><kbd>Esc</kbd> Close</span></div>')
LABEL = 'min-width:0;overflow:hidden;text-overflow:ellipsis'


def prow(icon, label, meta='', on=False, plain=False):
    k = '<span style="flex:none;margin-left:14px;font-size:11.5px;color:var(--t2)">%s</span>' % meta if plain else '<span class="k" style="flex:none">%s</span>' % meta
    return '<div class="mi%s">%s<span style="%s">%s</span>%s</div>' % (' on' if on else '', ic(icon), LABEL, label, k)


def group(name, rows):
    return '<div class="mh2">%s</div>' % name + ''.join(rows)


def pal_menu(query, body, narrow=False):
    w, top = (560, 56) if narrow else (600, 64)
    field = ('<span style="color:var(--t1)">%s</span><i class="pb-caret" aria-hidden="true"></i>' % query) if query else '<span style="color:var(--t3)">Search threads, pull requests and commands</span>'
    return ('<div class="menu" role="dialog" aria-label="Command palette" style="left:50%%;top:%dpx;transform:translateX(-50%%);width:%dpx;padding:8px">' % (top, w) +
            '<div class="search" style="height:40px;background:var(--main);box-shadow:0 0 0 1px var(--line2);color:var(--t1)">' + ic('search') + field + '</div>' + body + FOOT + '</div>')


NOTE_PRS = ' The row is the thread row with a pull request icon and #number; it shows no project or branch, those only help it match.'
THREAD_ICON = 'chat'
frames = []


def addf(fid, html):
    frames.append((fid, re.search(r'<h2>(.*?)</h2>', html).group(1), html))


T_ICON = [prow(THREAD_ICON, 'Project icon picker', '1d', on=True)]
P_ICON = [prow('pr', 'Icon sizes in the project list', '#151'), prow('pr', 'Project icon picker', '#139')]
M_ICON = [prow('text', 'The icon picker needs a fallback when a project has no icon', 'Project icon picker', plain=True)]
addf('palette-prs-title', pal_frame(
    'palette-prs-title', 'Command palette: pull requests found by title',
    'Built in web (#897). After two characters, open pull requests appear under a Pull requests heading, after Threads and before Messages. Here “icon” finds the thread Project icon picker and two pull requests by their titles. '
    'Rows with the title at the start of a word come first, then the person’s most recent picks; the list holds the first 50 rows.' + NOTE_PRS,
    pal_menu('icon', group('Threads', T_ICON) + group('Pull requests', P_ICON) + group('Messages', M_ICON))))

addf('palette-prs-project', pal_frame(
    'palette-prs-project', 'Command palette: pull requests found by project',
    'Built in web (#897). The project’s name is searched too, so “planner” lists the pull request #3 although its title does not say planner (it is in orbyn-planner). The two planner threads match the same way. Every typed word has to be found somewhere in title, project or branch.' + NOTE_PRS,
    pal_menu('planner', group('Threads', [prow(THREAD_ICON, 'Calendar feed token', '3h', on=True), prow(THREAD_ICON, 'Flaky E2E shard', '5h')]) +
             group('Pull requests', [prow('pr', 'Calendar feed token', '#3')]))))

addf('palette-prs-branch', pal_frame(
    'palette-prs-branch', 'Command palette: pull requests found by branch',
    'Built in web (#897). The head branch is searched, so “fix/login” lists #142 whose title is “Return to the page people came from”, next to the thread on the same branch. The branch is not shown in the row.' + NOTE_PRS,
    pal_menu('fix/login', group('Threads', [prow(THREAD_ICON, 'Fix login redirect', '1h', on=True)]) +
             group('Pull requests', [prow('pr', 'Return to the page people came from', '#142')]))))

addf('palette-prs-one-char', pal_frame(
    'palette-prs-one-char', 'Command palette: one character typed',
    'Built in web (#897). With one character the Pull requests group is absent: the pull request list is read only once a second character is typed, and the app draws no hint about it. The other groups narrow as before. '
    'A hint line (“Type two characters to search pull requests”) is not drawn: the code has none, and it is an open question whether it should.',
    pal_menu('k', group('Settings', [prow('gear', 'Keybindings', on=True)]) +
             group('Threads', [prow(THREAD_ICON, 'Calendar feed token', '3h'), prow(THREAD_ICON, 'Flaky E2E shard', '5h'), prow(THREAD_ICON, 'Project icon picker', '1d')]))))

addf('palette-prs-empty', pal_frame(
    'palette-prs-empty', 'Command palette: nothing found',
    'Built in web (#897). When no row matches in any group, the list says “No results” and the footer stays. A query that matches only pull requests still shows them under their heading, and a query with no pull request match shows no empty Pull requests heading: a group is drawn only when it has a row.',
    pal_menu('zq', '<p style="margin:0;padding:22px 9px;text-align:center;color:var(--t2)">No results</p>')))

NARROW_PR = 'Show the project icon in the pull request list when a project has one'
addf('palette-prs-narrow', pal_frame(
    'palette-prs-narrow', 'Command palette: pull requests in a narrow window',
    'Built in web (#897). In a 640 px window the palette is 560 px wide. A long pull request title is cut with an ellipsis and #number stays whole at the end of the row, as the thread age does.',
    pal_menu('icon', group('Threads', T_ICON) + group('Pull requests', [prow('pr', NARROW_PR, '#162', on=False), prow('pr', 'Project icon picker', '#139')]), narrow=True), narrow=True))

SPIN_ROW = ('<div role="status" style="display:flex;align-items:center;gap:9px;height:30px;padding:0 9px;color:var(--t2)"><i class="spin" aria-hidden="true"></i>'
            'Looking for pull requests…</div>')
addf('palette-prs-loading', pal_frame(
    'palette-prs-loading', 'Command palette: reading pull requests (Planned)',
    'Planned: the app draws nothing here. After the second character the pull request list is read once from the Pull requests page’s list, and until it arrives the group is simply missing, so rows appear after the person has already started to choose. '
    'Drawn: the heading with one quiet line, the way a list says it is still loading elsewhere, and the other groups usable at once. Whether the line should show at all, or only after a delay, is an open question.',
    pal_menu('icon', group('Threads', T_ICON) + group('Pull requests', [SPIN_ROW]))))

ALERT_ROW = ('<div role="status" style="display:flex;align-items:center;gap:9px;padding:6px 9px;color:var(--t2)">' + ic('alert', 'ic sm', 'color:var(--red);flex:none') +
             '<span style="flex:1;min-width:0">Couldn’t read pull requests. Threads and commands still work.</span><span class="ghost" role="button">Retry</span></div>')
addf('palette-prs-unreadable', pal_frame(
    'palette-prs-unreadable', 'Command palette: pull requests can’t be read (Planned)',
    'Planned: the app draws nothing here. When the list call fails, for example signed out of GitHub or offline, the group is missing and nothing says why. Drawn: one line under the Pull requests heading that says what failed and that the rest works, with Retry; '
    'the reasons stay on the Pull requests page (pr-list-error, pr-list-signedout, pr-list-offline).',
    pal_menu('icon', group('Threads', T_ICON) + group('Pull requests', [ALERT_ROW]))))

# ------------------------------------------------------------------ (2) device fold frames
FOLD = raw_icon('<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M7.5 10.5l2 1.5-2 1.5M16.5 10.5l-2 1.5 2 1.5"/>')
UNFOLD = raw_icon('<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M9.5 10.5l-2 1.5 2 1.5M14.5 10.5l2 1.5-2 1.5"/>')
HINGE = raw_icon('<path d="M4 19h13M4 19 15 6M9.5 19a5.5 5.5 0 0 0-1.9-4.1"/>')
BUSY = '<i class="spin" aria-hidden="true"></i>'
WIDE = sec('device-input-android')
NARROWB = sec('device-narrow-panel')
PHONE_APP = ('<div class="pb-app"><div class="pb-sb"><span>9:41</span><span class="pb-punch"></span></div><div class="pb-ttl">Sign in</div>'
             '<span class="pb-f">Email</span><span class="pb-f">Password</span><span class="pb-b">Sign in</span><span class="pb-lnk">Forgot your password?</span></div><span class="pb-home"></span>')


def rbtn(icon, label, title=None, extra='', on=False, disabled=False, focus=False):
    st = ''
    if disabled:
        st = ' aria-disabled="true"'
    cls = 'icb' + (' on' if on else '')
    sty = ''
    if focus:
        sty = ' style="outline:2px solid var(--t1);outline-offset:1px"'
    elif disabled:
        sty = ' style="opacity:.45"'
    return '<span class="%s" role="button" aria-label="%s" title="%s"%s%s>%s</span>' % (cls, label, title or label, st, sty, icon)


def rail(narrow, fold='unfolded', foldable=True, focus=None, busy=False, hinge_on=False):
    """fold: 'unfolded' shows the Fold button, 'folded' shows Unfold."""
    items = [rbtn(ic('left'), 'Back'), rbtn(ic('home'), 'Home'), rbtn(ic('layers'), 'Recents'), rbtn(ic('refresh'), 'Rotate'), rbtn(ic('bolt'), 'Power')]
    sep = '<span class="pb-rsep"></span>' if not narrow else ''
    second = []
    if foldable:
        if not narrow:
            items.append(sep)
        target = second if narrow else items
        if busy:
            target.append(rbtn(BUSY, 'Folding' if fold == 'unfolded' else 'Unfolding', disabled=True))
        elif fold == 'unfolded':
            target.append(rbtn(FOLD, 'Fold', 'Fold the device', focus=(focus == 'fold')))
        else:
            target.append(rbtn(UNFOLD, 'Unfold', 'Unfold the device', focus=(focus == 'fold')))
        h = rbtn(HINGE, 'Hinge angle', 'Hinge angle', on=hinge_on, disabled=busy)
        target.append(h.replace('role="button"', 'role="button" aria-haspopup="dialog"', 1))
    if not narrow:
        items.append(sep)
    (second if narrow else items).extend([rbtn(ic('keyboard'), 'Type text'), rbtn(ic('sliders'), 'Device tools')])
    if narrow:
        row = 'display:flex;gap:4px;justify-content:center'
        return ('<div class="pb-rail" style="flex-direction:column;align-items:center" role="toolbar" aria-label="Device controls" aria-orientation="horizontal">'
                '<div style="%s">%s</div><div style="%s">%s</div></div>' % (row, ''.join(items), row, ''.join(second)))
    return '<div class="pb-rail" role="toolbar" aria-label="Device controls" aria-orientation="vertical">%s</div>' % ''.join(items)


def bar(narrow, name='Pixel Fold', ver='Android 15', menu_on=False, extra=''):
    dsel = ('<span class="pb-dsel%s" role="button" aria-haspopup="menu" aria-label="Choose a device">%s<b>%s</b><span class="t3">%s</span>%s</span>'
            % (' on' if menu_on else '', ic('phone'), name, ver, ic('down')))
    shots = '' if narrow else (rbtn(ic('scan'), 'Take a screenshot') + rbtn(ic('rec'), 'Record'))
    return '<div class="pb-bar">' + dsel + '<span class="pb-sp"></span>' + extra + '<span class="st "><i class="sd"></i>Running</span>' + shots + rbtn(ic('more'), 'Device menu') + '</div>'


def phone(kind, narrow):
    """kind: open (inner display), folded (outer display), half (130 degrees), plain (a normal phone)."""
    if kind == 'open':
        w, h = (220, 262) if narrow else (280, 262)
        return '<div class="pb-phone and" style="width:%dpx;height:%dpx;border-radius:18px" role="img" aria-label="Device screen, unfolded">%s</div>' % (w, h, PHONE_APP)
    if kind == 'folded':
        w, h = (120, 280) if narrow else (130, 290)
        return '<div class="pb-phone and" style="width:%dpx;height:%dpx;border-radius:22px" role="img" aria-label="Device screen, folded">%s</div>' % (w, h, PHONE_APP.replace('class="pb-punch"', 'class="pb-punch" style="margin-right:20px"'))
    if kind == 'half':
        w = 220 if narrow else 280
        hh = 112 if narrow else 116
        top = ('<div style="height:%dpx;overflow:hidden"><div class="pb-app" style="padding-top:8px"><div class="pb-sb" style="padding-bottom:6px"><span>9:41</span><span class="pb-punch"></span></div>'
               '<div class="pb-ttl" style="margin:0">Sign in</div><span class="pb-f" style="height:26px">Email</span></div></div>' % hh)
        bot = ('<div style="height:%dpx;overflow:hidden"><div class="pb-app" style="padding-top:12px"><span class="pb-f" style="height:26px">Password</span><span class="pb-b" style="height:28px">Sign in</span>'
               '<span class="pb-lnk">Forgot your password?</span></div></div>' % hh)
        hinge = '<div aria-hidden="true" style="height:6px;background:var(--line2)"></div>'
        return ('<div class="pb-phone and" style="width:%dpx;height:%dpx;border-radius:18px;display:flex;flex-direction:column" role="img" aria-label="Device screen, half open at 130 degrees">%s%s%s</div>'
                % (w, hh * 2 + 16, top, hinge, bot))
    w, h = (150, 300) if narrow else (192, 392)
    return '<div class="pb-phone and" style="width:%dpx;height:%dpx" role="img" aria-label="Device screen">%s</div>' % (w, h, PHONE_APP)


def stage(narrow, kind, **rk):
    col = ' style="flex-direction:column;align-items:center;gap:8px"' if narrow else ''
    return '<div class="pb-stage"%s>%s%s</div>' % (col, phone(kind, narrow), rail(narrow, **rk))


def foot(inner):
    return '<div class="pb-foot" role="status" style="color:var(--t2)">%s</div>' % inner


def errline(text):
    return ('<div role="alert" style="display:flex;align-items:flex-start;gap:8px;margin:0 10px 10px;padding:10px 12px;border-radius:12px;background:var(--red-bg);font-size:12.5px;color:var(--t1)">'
            + ic('alert', 'ic sm', 'color:var(--red);flex:none;margin-top:1px') + '<span style="flex:1;min-width:0;overflow-wrap:anywhere">%s</span>' % text +
            '<span class="ghost" role="button" style="flex:none">Try again</span></div>')


def thread(say, tabname='Pixel Fold'):
    you = ('Check how the sign-in screen looks on the foldable emulator, open and folded.' if tabname == 'Pixel Fold'
           else 'Open the sign-in screen on the Android emulator and check that the keyboard does not cover the button.')
    return ('<div class="tl"><div class="col"><div class="you">' + you + '</div>'
            '<div class="steps"><div class="step">' + ic('phone') + 'Opened <span class="t2">' + tabname + ' · Android 15</span></div>'
            '<div class="step">' + ic('eye') + 'Took a screenshot of the device</div></div><div class="say">' + say + '</div></div></div>')


def dev_frame(base, narrow, fid, title, desc, wrap_inner, say, tabname='Pixel Fold', menu='', width_attr=None):
    t = base
    # heading and description
    s = t.index('<div class="stage">')
    t = '<section id="%s"><h2>%s</h2><p>%s</p>' % (fid, title, desc) + t[s:]
    # thread
    j, k = t.index('<div class="tl">'), t.index('<div class="ecomp">')
    t = t[:j] + thread(say, tabname) + t[k:]
    # panel: names, then the wrap
    pa = t.index('<aside class="panel"')
    pb = t.index('</aside>', pa)
    panel = t[pa:pb]
    panel = panel.replace('Pixel 8', tabname).replace('iPhone 16', tabname)
    if not narrow:
        panel = sub(panel, '<aside class="panel">', '<aside class="panel" style="width:420px">')
    w0 = panel.index('<div class="pb-wrap">')
    panel = panel[:w0] + '<div class="pb-wrap">' + wrap_inner + '</div></div>'
    t = t[:pa] + panel + t[pb:]
    if menu:
        t = sub(t, '</aside></main>', '</aside>' + menu + '</main>')
    assert balanced(t), fid
    assert t.count('<section') == 1
    return t


TAIL_NOTE = (' The Device tab is Planned: the app has no device panel yet (H20 to H27 and H31 are open). Fold is H25 and the hinge is the 2D part of H24; the 3D model of H24 is not drawn (no 3D).')
SAY_OPEN = 'The form fits the open screen. I will look at the folded screen next.'
SAY_FOLD = 'Folded, the fields are narrower and Sign in stays in view.'

# AVD picker with the Foldable tag
FOLDABLE_TAG = '<span class="st" style="margin-right:4px;height:18px;padding:0 7px;font-size:10.5px">Foldable</span>'
PICKER = ('<div class="menu" role="menu" aria-label="Devices" style="right:12px;top:124px;width:370px"><div class="mh2">Android Emulator</div>'
          '<div class="mi on" role="menuitem">' + ic('phone') + '<span class="pb-rl" style="flex:1;min-width:0"><b>Pixel Fold · API 35</b></span>' + FOLDABLE_TAG + '<span class="k">Running</span></div>'
          '<div class="mi" role="menuitem">' + ic('phone') + '<span class="pb-rl" style="flex:1;min-width:0"><b>Pixel 8 · API 35</b></span><span class="k">Shut down</span></div>'
          '<div class="mi" role="menuitem">' + ic('phone') + '<span class="pb-rl" style="flex:1;min-width:0"><b>Pixel 9 Pro Fold · API 35</b></span>' + FOLDABLE_TAG + '<span class="k">Shut down</span></div>'
          '<div class="msep"></div><div class="mi" role="menuitem">' + ic('plus') + ' Create a device…</div><div class="mi" role="menuitem">' + ic('gear') + ' Setup and tools…</div></div>')

addd = []


def addv(fid, html):
    addd.append((fid, re.search(r'<h2>(.*?)</h2>', html).group(1), html))


def wrap(narrow, kind, name='Pixel Fold', ver='Android 15', bottom='', **rk):
    return bar(narrow, name, ver) + stage(narrow, kind, **rk) + bottom


addv('device-fold-picker', dev_frame(
    WIDE, False, 'device-fold-picker', 'Device: foldable devices in the list (Planned)',
    'Planned. The device menu marks an Android Emulator device that reports itself foldable with a small Foldable tag. That tag is the only sign: the Fold and Hinge buttons exist only on a tab whose device carries it. '
    'Choosing Pixel Fold opens a Device tab that starts unfolded.' + TAIL_NOTE,
    bar(False, menu_on=True) + stage(False, 'open'), SAY_OPEN, menu=PICKER))

addv('device-fold-unfolded', dev_frame(
    WIDE, False, 'device-fold-unfolded', 'Device: a foldable device, unfolded (Planned)',
    'Planned. A foldable AVD starts unfolded and shows the large inner screen. Two buttons join the rail, between Power and Type text: Fold (the same as `adb emu fold`) and Hinge angle (next frames but one). '
    'Both have a name in the tooltip and for screen readers; Fold changes to Unfold when the device is folded.' + TAIL_NOTE,
    wrap(False, 'open'), SAY_OPEN))

addv('device-fold-working', dev_frame(
    WIDE, False, 'device-fold-working', 'Device: folding in progress (Planned)',
    'Planned. Fold was pressed and the emulator has not answered yet. The two buttons are dimmed and cannot be pressed again, the Fold icon becomes a spinner, and a line under the device says what is happening. The screen keeps its size until the emulator reports the new state. '
    'Folding is local and takes about a second, so the line only shows after 400 ms, like the device list.' + TAIL_NOTE,
    wrap(False, 'open', bottom=foot(BUSY + 'Folding Pixel Fold…'), busy=True), SAY_OPEN))

addv('device-fold-folded', dev_frame(
    WIDE, False, 'device-fold-folded', 'Device: folded, the outer screen (Planned)',
    'Planned. Folded, the device shows its narrow outer screen and the Fold button has become Unfold. Everything else on the rail works on the outer screen. The Hinge angle button stays enabled: choosing any angle other than Closed in its popover opens the device, the same as Unfold. '
    'The panel is 420 px wide in the fold frames, so the device name and its Android version fit the header.' + TAIL_NOTE,
    bar(False) + stage(False, 'folded', fold='folded'), SAY_FOLD))

addv('device-fold-unfolded-again', dev_frame(
    WIDE, False, 'device-fold-unfolded-again', 'Device: unfolded again (Planned)',
    'Planned. Unfold was pressed on the folded device. The large screen is back and the button is Fold again; keyboard focus stays on it, so Enter folds and unfolds in turn. A quiet line under the device confirms the new state to screen readers and sighted people alike, and goes after a few seconds.' + TAIL_NOTE,
    wrap(False, 'open', bottom=foot(ic('check2') + 'Unfolded Pixel Fold'), focus='fold'), SAY_OPEN))

addv('device-fold-none', dev_frame(
    WIDE, False, 'device-fold-none', 'Device: no fold controls on a normal phone (Planned)',
    'Planned. Pixel 8 is not foldable, so the rail is the Android rail of device-input-android and nothing else: no Fold, no Hinge angle, no dimmed placeholder. The same holds when no foldable AVD is installed at all, and for every iOS simulator. '
    'Nothing in the device list or the tab explains the missing buttons, because a phone has nothing to explain.' + TAIL_NOTE,
    bar(False, 'Pixel 8', 'Android 15') + stage(False, 'plain', foldable=False), 'The keyboard covers the Sign in button on this screen size. I will scroll the form up when the keyboard opens.', tabname='Pixel 8'))

ERR_TEXT = 'Couldn’t fold Pixel Fold. adb: device offline.'
addv('device-fold-error', dev_frame(
    WIDE, False, 'device-fold-error', 'Device: the fold command failed (Planned)',
    'Planned. adb did not take the command, for example because the emulator went offline between the press and the answer. The device stays unfolded, the buttons are back, and a red line under the device says what failed and quotes adb’s own message, with Try again. '
    'Nothing is retried by itself. The line stays until Try again, another fold press or a new device is chosen.' + TAIL_NOTE,
    bar(False) + stage(False, 'open') + errline(ERR_TEXT), SAY_OPEN))

addv('device-fold-narrow', dev_frame(
    NARROWB, True, 'device-fold-narrow', 'Device: fold controls in a narrow panel (Planned)',
    'Planned. At 320 px the rail is a row under the device, as in device-narrow-panel, and Fold and Hinge angle stay in it between Power and Type text; the row wraps instead of cutting a button off. The header still drops Screenshot and Record into the ⋯ menu. '
    'The device is drawn unfolded here and shrinks to fit; folded it is drawn at 120 px wide.' + TAIL_NOTE,
    bar(True) + stage(True, 'open', fold='unfolded'), SAY_OPEN))

HINGE_POP = ('<div class="menu" role="dialog" aria-label="Hinge angle" style="%s;width:270px;padding:12px 14px;gap:10px">'
             '<div style="display:flex;align-items:baseline;gap:8px"><b style="font-weight:500;color:var(--t1)">Hinge angle</b><span class="k" style="margin-left:auto;font-family:var(--mono);font-size:12px;color:var(--t1)">130°</span></div>'
             '<div role="slider" tabindex="0" aria-label="Hinge angle" aria-valuemin="1" aria-valuemax="179" aria-valuenow="130" aria-valuetext="130 degrees, half open" '
             'style="position:relative;height:20px;margin:2px 4px"><div style="position:absolute;left:0;right:0;top:8px;height:4px;border-radius:2px;background:var(--line2)"></div>'
             '<div style="position:absolute;left:0;width:72.5%%;top:8px;height:4px;border-radius:2px;background:var(--t1)"></div>'
             '<div style="position:absolute;left:calc(72.5%% - 8px);top:2px;width:16px;height:16px;border-radius:50%%;background:var(--main);box-shadow:0 0 0 2px var(--t1)"></div></div>'
             '<div style="display:flex;justify-content:space-between;font-size:11px;color:var(--t2)"><span>1°</span><span>180°</span></div>'
             '<div style="display:flex;gap:6px"><span class="ghost" role="button" style="flex:1;justify-content:center">Closed</span><span class="ghost" role="button" aria-pressed="true" '
             'style="flex:1;justify-content:center;background:var(--sel);color:var(--t1)">Half open</span><span class="ghost" role="button" style="flex:1;justify-content:center">Open</span></div>'
             '%s</div>')
HINGE_NOTE = '<div style="font-size:11.5px;color:var(--t2);line-height:1.4">Closed and Open are the Fold and Unfold buttons. The apps on the device lay themselves out around the hinge.</div>'

addv('device-fold-hinge', dev_frame(
    WIDE, False, 'device-fold-hinge', 'Device: hinge angle, half open (Planned)',
    'Planned. The Hinge angle button opens a small popover with one slider from 1° to 179° and three quick choices: Closed, Half open (130°) and Open. Closed and Open are what Fold and Unfold do, so the two controls never disagree. '
    'The device is drawn in two halves split by the hinge, which is how the half-open posture lays an app out. Arrow keys move the slider by 1°, Page Up and Page Down by 10°. This is the 2D version of H24: reuse of the H25 buttons, no 3D model.' + TAIL_NOTE,
    bar(False) + stage(False, 'half', hinge_on=True), 'In the half-open posture the form splits at the hinge: fields above, the Sign in button below.',
    menu=HINGE_POP % ('right:112px;top:410px', HINGE_NOTE)))

addv('device-fold-hinge-narrow', dev_frame(
    NARROWB, True, 'device-fold-hinge-narrow', 'Device: hinge angle in a narrow panel (Planned)',
    'Planned. At 320 px the hinge popover (270 px wide) opens in the empty space above the device and leaves out its one-line explanation so that it does not cover the screen. Nothing else changes: the same slider, the same three choices.' + TAIL_NOTE,
    bar(True) + stage(True, 'half', hinge_on=True), 'In the half-open posture the form splits at the hinge: fields above, the Sign in button below.',
    menu=HINGE_POP % ('right:12px;top:130px', '')))

# ------------------------------------------------------------------ insert the new frames, TOC, screen count
if '<section id="palette-prs-title">' in out:
    done['pal'] = True
    for n in NEW_PAL:
        assert out.count('<section id="%s">' % n) == 1, n
else:
    for n in NEW_PAL:
        assert '<section id="%s"' % n not in out, n
    a, b = sec_span(out, 'palette')
    out = out[:b] + '\n' + '\n'.join(f[2] for f in frames) + out[b:]
    anchor = '<a href="#palette">Command palette</a>'
    assert out.count(anchor) == 1
    out = out.replace(anchor, anchor + ''.join('<a href="#%s">%s</a>' % (f[0], f[1]) for f in frames), 1)
if '<section id="device-fold-unfolded">' in out:
    done['dev'] = True
    for n in NEW_DEV:
        assert out.count('<section id="%s">' % n) == 1, n
else:
    for n in NEW_DEV:
        assert '<section id="%s"' % n not in out, n
    a, b = sec_span(out, 'device-input-android')
    out = out[:b] + '\n' + '\n'.join(f[2] for f in addd) + out[b:]
    anchor = '<a href="#device-input-android">Device: Android controls</a>'
    assert out.count(anchor) == 1
    out = out.replace(anchor, anchor + ''.join('<a href="#%s">%s</a>' % (f[0], f[1]) for f in addd), 1)

assert len(frames) == 8 and len(addd) == 10
n_new = (0 if done['pal'] else len(frames)) + (0 if done['dev'] else len(addd))
m = re.search(r'(\d+) screens, each drawn', out)
n0 = int(m.group(1))
if n_new:
    assert src.count('<section id=') == n0 and out.count('<section id=') == n0 + n_new, (n0, out.count('<section id='))
    out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + n_new), 1)
ids = re.findall(r'<section id="([^"]+)"', out)
assert len(ids) == len(set(ids))
for i in NEW_PAL + NEW_DEV:
    assert out.count('href="#%s"' % i) == 1, i
if out == src:
    print('palette, fold and span: nothing to do')
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('palette fold: span fixed=%s, palette edited=%s, terminal pill removed from %d frames, %d new frames; %d -> %d screens' % (not done['span'], not done['palette'], len(TERM_IDS), n_new, n0, n0 + n_new))
