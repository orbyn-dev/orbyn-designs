"""Crew pass 169: the remaining 28 lessons-* frames judged against the built web (labels, words, the list redrawn to the app's structure).
Executed by crew.py (exec in its namespace, LAST, after pass 168). Ids, order, groups and count are stable (no frame is removed).

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main ab1c3ba5f; HEAD never moved). Tests read, not run.

Rule (lead): the app's words win. Beta only where the web draws it AND a named test covers it; otherwise Planned. A small Planned pill goes on an element the app does not draw
(inside a Beta frame); an element that is built but untested gets a caption note, no pill.

1. 25 frames go Beta (TOC suffix, caption head, file and test names, the stale title pill dropped: the page, its read and the service routes exist).
   lessons-edit-saving, lessons-list-narrow and lessons-edit-narrow stay Planned (built, but no test asserts the saving state or a width); their stale title pill now says that.
2. The list is redrawn to LessonsList.tsx in the 9 list-family frames (lessons-list, -use-off, -hidden, -empty, -loading, -error, -deleted-undo, -deleted, -list-narrow):
   head (Lessons, Preview, This device only, project chip), banner as a column with no icon, filter chips, groups "This repository · name  N of 50" and "All repositories  N of 20" with the
   app's sentence, and one row per lesson (text, a source / learned / used line, a scope chip, Off, Open). No Learned from column, no ids line, no clock times; the group-full note and the
   "Workers run as you" line (not drawn by the list) are removed; the empty state is the app's single box; the loading frame has 3 lines; the error banner is the app's.
3. Card family: the stale title pill goes; lessons-card and lessons-left-out keep their Fingerprint and Seen rows, each with a small Planned pill (the read carries neither, so the card does not draw them);
   the correction frames lose the sentence "Crew never promotes one by itself." from What happened (the app's sentence for a correction ends at "marked as yours.").
4. The Lessons row of Settings > Crew (lessons-settings-row) loses its Planned pill and its disabled button.

The 8 kc9-skill-proposal-* frames that embed the old list are NOT touched (their captions and pill tips describe the old design); see audit/pass-169-lessons-labels.md.

Idempotent: a second exec finds the Beta caption and does nothing. Alone: python3 kit/fix_crew_pass_169.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP169

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA169 = 'ab1c3ba5f'
_L169 = 'web/src/features/crew/lessons/'
_B169 = 'Beta: built in the web and tested (read at origin/main ' + _SHA169 + ').'
_CODE169 = ' The picture was compared with the code and the tests (tests read, not run), not with the running app.'
_ROUTES169 = ' The service serves the lesson routes (crates/orbynd/src/routes/crew_lessons.rs, tested in crew_lessons_tests.rs).'

CSS += """
/* Pass 169: the Lessons list as LessonsList.tsx draws it (lessons.css .cx-ls*) */
.cwbn.lsbanner{flex-direction:column;align-items:flex-start;gap:3px;line-height:1.45}
.cwbn.lsbanner b,.cwbn.lsread b{font-weight:500;color:var(--t1)}
.cwbn.lsread{align-items:flex-start}
.lsfilters{display:flex;gap:8px;align-items:center;flex-wrap:wrap;min-width:0}
.lschip{display:inline-flex;align-items:center;height:26px;padding:0 11px;border-radius:999px;background:var(--raise);color:var(--t3);font-size:12px;white-space:nowrap}
.lschip.on{background:var(--main);color:var(--t1);box-shadow:inset 0 0 0 1px var(--line2)}
.lsadd{margin-left:auto}
.lsgroup{display:flex;flex-direction:column;gap:6px;min-width:0}
.lssub{margin:0;color:var(--t3);font-size:12px;line-height:1.45}
.lsrows{display:flex;flex-direction:column;min-width:0;overflow:hidden;border-radius:12px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line2)}
.lsrow{display:flex;gap:12px;align-items:flex-start;justify-content:space-between;padding:10px 12px;border-top:1px solid var(--line);min-width:0}
.lsrow:first-child{border-top:0}
.lsrow .ghost{flex:none;margin-left:0;height:24px;font-size:11.5px;padding:0 9px;justify-content:center}
.lsmain{display:flex;flex-direction:column;gap:4px;min-width:0}
.lsmain>b{font-weight:500;color:var(--t1);font-size:12.5px;line-height:1.4;overflow-wrap:anywhere}
.lsmeta{display:flex;gap:6px;flex-wrap:wrap;color:var(--t3);font-size:11.5px;line-height:1.4}
.lstags{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.lsnote{color:var(--t3);font-size:11.5px}
.lsrow.nr{flex-direction:column;align-items:stretch}
.lsrow.nr .ghost{align-self:stretch;height:26px}
"""

# ---------------------------------------------------------------- the 28 frames
_DONE168 = ['lessons-card-hidden-by-cap', 'lessons-card-not-in-brief-cap', 'lessons-card-not-in-brief-skill', 'lessons-card-not-in-brief-switch-off']
_PLANNED169 = ['lessons-edit-saving', 'lessons-list-narrow', 'lessons-edit-narrow']
_LIST169 = ['lessons-list', 'lessons-use-off', 'lessons-hidden', 'lessons-empty', 'lessons-loading', 'lessons-error',
            'lessons-deleted-undo', 'lessons-deleted', 'lessons-list-narrow']
_TARGET169 = [s[1] for s in SECTIONS if s[1].startswith('lessons-') and s[1] not in _DONE168]
assert len(_TARGET169) == 28, ('pass169: expected 28 lessons-* frames to judge', len(_TARGET169))

_TITLE_PILL169 = _re.compile(r'<span class="cwpv" style="height:16px;(?:margin-left:6px;)?vertical-align:middle;white-space:nowrap" title="Planned: no code stores, reads or serves a lesson[^"]*">Planned</span>')


def _pill169(tip, margin='6px'):
    return ('<span class="cwpv" style="height:16px;margin-left:' + margin + ';vertical-align:middle;white-space:nowrap" title="' + tip + '">Planned</span>')


# ---------------------------------------------------------------- list redraw helpers
def _children169(frag):
    """Top-level <div> elements of a fragment (the cells of the old table), by depth counting."""
    out, depth, start = [], 0, None
    for m in _re.finditer(r'<(/?)div\b[^>]*>', frag):
        if m.group(1) == '':
            if depth == 0:
                start = m.start()
            depth += 1
        else:
            depth -= 1
            assert depth >= 0, 'pass169: unbalanced divs in a table'
            if depth == 0:
                out.append(frag[start:m.end()])
    assert depth == 0, 'pass169: unbalanced divs at the end of a table'
    return out


def _inner169(div):
    return div[div.index('>') + 1:div.rindex('</div>')]


def _strip_clock169(s):
    return _re.sub(r', \d\d:\d\d', '', s)


def _row169(text, source, learned, used, scope, off=False, note=False, narrow=False):
    tags = '<span class="apchip ">' + scope + '</span>'
    if off:
        tags += '<span class="apchip dim">Off</span>'
    if note:
        tags += '<small class="lsnote">Hidden: over the limit, never used.</small>'
    return ('<div class="lsrow' + (' nr' if narrow else '') + '"><div class="lsmain"><b>' + text + '</b><div class="lsmeta"><span>' + source + '</span><span>·</span><span>Learned ' + learned
            + '</span><span>·</span><span>' + used + '</span></div><div class="lstags">' + tags + '</div></div>'
            '<span class="ghost" role="button" style="height:24px;font-size:11.5px;padding:0 9px">Open</span></div>')


def _rows_from_table169(table, hidden=False):
    inner = _inner169(table)
    cells = _children169(inner)
    assert cells[:5] == ['<div class="h">Lesson</div>', '<div class="h">Learned from</div>', '<div class="h">Learned · used</div>', '<div class="h">Applies to</div>', '<div class="h"></div>'], 'pass169: table header'
    body = cells[5:]
    assert len(body) % 5 == 0 and body, 'pass169: table cells'
    rows = []
    for k in range(0, len(body), 5):
        c1, c2, c3, c4, c5 = [_inner169(c) for c in body[k:k + 5]]
        off = hidd = False
        m = _re.match(r'<span class="apchip dim" style="margin-bottom:4px">(Off|Hidden)</span><br>(.*)$', c1, _re.S)
        if m:
            off, hidd = m.group(1) == 'Off', m.group(1) == 'Hidden'
            c1 = m.group(2)
        c1 = _re.sub(r'<small>Hidden: over \d+ for [^<]*</small>$', '', c1)
        assert '<' not in c1, ('pass169: text cell', c1)
        src = _re.match(r'<span class="apchip[^"]*">([^<]+)</span>', c2).group(1)
        day, used = _re.match(r'<b>([^<]+)</b><small>\d\d:\d\d</small><small>([^<]+)</small>$', c3).groups()
        scope = _re.match(r'<span class="apchip ">([^<]+)</span>$', c4).group(1)
        assert 'Open</span>' in c5
        assert hidd == hidden, ('pass169: hidden chip mismatch', c1)
        rows.append(_row169(c1, src, day, _strip_clock169(used), scope, off=off, note=hidd))
    return rows


def _rows_from_cards169(frag):
    cards = _re.findall(r'<div class="t14card">(.*?)<div style="display:flex"><span class="ghost"[^>]*>Open</span></div></div>', frag, _re.S)
    assert cards, 'pass169: narrow cards'
    rows = []
    for c in cards:
        text = _re.match(r'<span style="color:var\(--t1\);font-size:12\.5px;line-height:1\.45">([^<]+)</span>', c).group(1)
        chips = _re.findall(r'<span class="apchip[^"]*">([^<]+)</span>', _re.search(r'<div class="t14r">(.*?)</div>', c, _re.S).group(1))
        off = 'Off' in chips
        chips = [x for x in chips if x != 'Off']
        assert len(chips) == 2, ('pass169: narrow chips', chips)
        small = _re.search(r'<small>Learned (\w{3} \d+ \w{3}), \d\d:\d\d · ([^<]+)</small>', c)
        rows.append(_row169(text, chips[0], small.group(1), _strip_clock169(small.group(2)), chips[1], off=off, narrow=True))
    return rows


_SUB_REPO169 = 'Go into briefs for work in %s only. A lesson here may name a path of the repository.'
_SUB_ALL169 = 'Go into briefs for work in every repository on this device. A lesson here names path classes, never a path.'
_H5169 = _re.compile(r'<h5 class="t10h5">([^<]+)<span class="t10r" style="text-decoration:none">([^<]+)</span></h5>')


def _group169(title, count, cap, sub, rows):
    return ('<div class="lsgroup"><h5 class="t10h5">' + title + '<span class="t10r" style="text-decoration:none">' + count + ' of ' + str(cap) + '</span></h5><p class="lssub">' + sub
            + '</p><div class="lsrows">' + ''.join(rows) + '</div></div>')


_HEAD169 = _re.compile(
    r'<h3 style="margin:0;font-size:16px;font-weight:500;color:var\(--t1\)">Crew › Lessons<span class="cwpv">Preview</span>(?:PILL)?</h3>'
    r'<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span>'
    r'(?:<span style="margin-left:auto">(<span class="t10sel">.*?</span>)</span>|(<span class="t10sel">.*?</span>))</div>'.replace('PILL', _TITLE_PILL169.pattern), _re.S)
_BANNER169 = _re.compile(
    r'<div class="cwbn " style="margin:0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><span><b>Lessons are data, not rules\.</b> ([^<]*)</span></div>')
_FILTERS169 = _re.compile(
    r'<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">(?:<span class="segx" role="radiogroup" aria-label="Show">'
    r'<span role="radio" aria-checked="(true|false)"(?: class="on")?>All lessons</span><span role="radio" aria-checked="(true|false)"(?: class="on")?>(Hidden \(over 50\) · \d+)</span></span>)?'
    r'<span style="margin-left:auto">(<span class="btn" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add a lesson</span>)</span></div>')
_FOOT169 = _re.compile(r'<p class="t11n" style="margin:2px 0 0;display:flex;gap:6px;align-items:flex-start;color:var\(--t3\);font-size:12px;line-height:1\.45"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><span>Workers run as you, with your machine’s permissions\.</span></p>')
_NOTE169 = _re.compile(r'<p style="margin:0;color:var\(--t3\);font-size:12px;line-height:1\.5">(?:When a group is full, Crew hides[^<]*|Hidden lessons are the oldest ones that were never used\.[^<]*)</p>')
_APP_SWITCH169 = ('When it is on, a brief for this repository gets its active lessons first, then the ones for all repositories, newest first, at most 5 and 1,500 characters. '
                  'Turning it off stops both from reaching its briefs; Crew keeps learning and writing lessons here.')
_EMPTY_P169 = ('Nothing has been learned on this device yet. A lesson is written by a failure that repeats (2 tasks of one repository within 60 days), an escape or a revert you confirm, '
               'or a correction you type. You can also add one by hand.')


# the stage is as tall as the redrawn list (the earlier table was taller)
_HEIGHT169 = {'lessons-list': (1690, 1240), 'lessons-use-off': (1690, 1240), 'lessons-hidden': (1360, 910), 'lessons-deleted-undo': (1610, 1200),
              'lessons-deleted': (1610, 1160), 'lessons-list-narrow': (1800, 1530)}


def _redraw_list169(fid, p, planned_tip=None):
    narrow = fid == 'lessons-list-narrow'
    if fid in _HEIGHT169:
        old_h, new_h = _HEIGHT169[fid]
        assert p.count('height:%dpx">' % old_h) == 1, ('pass169: stage height', fid)
        p = p.replace('height:%dpx">' % old_h, 'height:%dpx">' % new_h)
    # head: Lessons, Preview, (Planned), tags, project chip
    m = _HEAD169.search(p)
    assert m and len(_HEAD169.findall(p)) == 1, ('pass169: head', fid)
    chip = m.group(1) or m.group(2)
    pill = _pill169(planned_tip) if planned_tip else ''
    head = ('<div class="t10hd"><b>Lessons</b><span class="cwpv">Preview</span>' + pill + '<span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span><span class="t10sp">' + chip + '</span></div>')
    p = p[:m.start()] + head + p[m.end():]
    # banner
    assert len(_BANNER169.findall(p)) == 1, ('pass169: banner', fid)
    p = _BANNER169.sub(lambda mm: '<div class="cwbn lsbanner" style="margin:0"><b>Lessons are data, not rules.</b><span>' + mm.group(1) + '</span></div>', p)
    # the foot line the list does not draw, and the group notes
    assert len(_FOOT169.findall(p)) == (0 if fid in ('lessons-loading', 'lessons-error', 'lessons-hidden') else 1), ('pass169: foot', fid)
    p = _FOOT169.sub('', p)
    p = _NOTE169.sub('', p)
    # the switch's own sentence is always the app's
    if fid == 'lessons-use-off':
        m2 = _re.search(r'<small>It is off, so no lesson reaches a brief[^<]*</small>', p)
        assert m2, 'pass169: use-off sentence'
        p = p[:m2.start()] + '<small>' + _APP_SWITCH169 + '</small>' + p[m2.end():]
    if fid in ('lessons-loading', 'lessons-error'):
        assert not _FILTERS169.search(p)
    else:
        m3 = _FILTERS169.search(p)
        if m3:
            all_on = m3.group(1) == 'true' if m3.group(1) else True
            hid = m3.group(3) or 'Hidden (over 50) · 0'
        else:
            all_on, hid = True, 'Hidden (over 50) · 0'
        add = m3.group(4) if m3 else None
        if not m3:
            m3 = _re.search(r'<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap"><span style="margin-left:auto">(<span class="btn"[^>]*>.*?Add a lesson</span>)</span></div>', p, _re.S)
            assert m3, ('pass169: filters', fid)
            add = m3.group(1)
        chips = ('<div class="lsfilters"><span role="button" aria-pressed="' + ('true' if all_on else 'false') + '" class="lschip' + (' on' if all_on else '') + '">All lessons</span>'
                 '<span role="button" aria-pressed="' + ('false' if all_on else 'true') + '" class="lschip' + ('' if all_on else ' on') + '">' + hid + '</span><span class="lsadd">' + add + '</span></div>')
        p = p[:m3.start()] + chips + p[m3.end():]
    # groups
    if fid == 'lessons-empty':
        m4 = _re.search(r'<div class="fbx" role="status"><h6>Nothing learned yet</h6><p>[^<]*</p></div><div style="display:flex;flex-direction:column;gap:8px">(?:<div class="t14card">.*?</div>){3}</div>', p, _re.S)
        assert m4, 'pass169: empty state'
        p = p[:m4.start()] + '<div class="cwstate" style="margin:32px auto 0;flex:none"><b>Nothing learned yet</b><p>' + _EMPTY_P169 + '</p></div>' + p[m4.end():]
    elif fid == 'lessons-loading':
        bars = _re.findall(r'<span aria-hidden="true" style="display:block;height:14px;width:\d+%;border-radius:6px;background:var\(--raise\)"></span>', p)
        assert len(bars) == 4, 'pass169: loading bars'
        p = p.replace(bars[3], '', 1)
    elif fid == 'lessons-error':
        old = _re.search(r'<div class="cwbn red" style="margin:0"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg><span>Can’t read the lessons\. [^<]*</span>(<span class="acts">.*?</span></span>)</div><small style="color:var\(--t3\)">unreadable: [^<]*</small>', p, _re.S)
        assert old, 'pass169: error banner'
        p = (p[:old.start()] + '<div class="cwbn red lsread" style="margin:0" role="alert"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg><span><b>Can’t read the lessons</b>'
             '<span style="display:block">Nothing was changed. unreadable: The lessons on this device can’t be read.</span></span>' + old.group(1) + '</div>' + p[old.end():])
    else:
        hidden = fid == 'lessons-hidden'
        n_groups = 0
        pos = 0
        outp = ''
        for h5 in _H5169.finditer(p):
            title, count = h5.group(1), h5.group(2)
            rest = p[h5.end():]
            if narrow:
                mc = _re.match(r'((?:<div class="t14card">.*?<div style="display:flex"><span class="ghost"[^>]*>Open</span></div></div>)+)', rest, _re.S)
                assert mc, ('pass169: narrow cards after heading', title)
                rows = _rows_from_cards169(mc.group(1))
                end = h5.end() + mc.end()
            else:
                mp = _re.match(r'<p style="margin:0;color:var\(--t3\);font-size:12px;line-height:1\.5">[^<]*</p>(<div class="aptb"[^>]*>)', rest)
                assert mp, ('pass169: group sentence and table', fid, title)
                tstart = h5.end() + mp.end() - len(mp.group(1))
                tend = None
                depth = 0
                for t in _re.finditer(r'<(/?)div\b[^>]*>', p[tstart:]):
                    depth += 1 if t.group(1) == '' else -1
                    if depth == 0:
                        tend = tstart + t.end()
                        break
                rows = _rows_from_table169(p[tstart:tend], hidden)
                end = tend
            glob = title == 'All repositories'
            n = len(rows)
            cap = 20 if glob else 50
            if not hidden:
                want = int(_re.match(r'(\d+) of', count).group(1))
                assert want == n, ('pass169: group count equals rows', fid, title, want, n)
            else:
                want = int(_re.match(r'(\d+) hidden', count).group(1))
                assert want == n, ('pass169: hidden count equals rows', fid, title, want, n)
            sub = _SUB_ALL169 if glob else _SUB_REPO169 % 'orbyn-engineering'
            outp += p[pos:h5.start()] + _group169(title, str(n), cap, sub, rows)
            pos = end
            n_groups += 1
        assert n_groups == 2, ('pass169: two groups', fid, n_groups)
        p = outp + p[pos:]
    return p


# ---------------------------------------------------------------- card family helpers
_FP169 = _re.compile(r'(<span>Fingerprint</span><b>[^<]*)(</b>)')
_SEEN169 = _re.compile(r'(<span>Seen</span><b>[^<]*)(</b>)')
_FP_TIP169 = 'Planned: the lesson read carries no fingerprint, so the built card does not draw this row (LessonCard.tsx WhereItCameFrom has no Fingerprint row)'
_SEEN_TIP169 = 'Planned: the lesson read carries no count of tasks it was seen on, so the built card does not draw this row (LessonCard.tsx WhereItCameFrom has no Seen row)'

_NO_PROMOTE169 = 'marked as yours. Crew never promotes one by itself.'

# ---------------------------------------------------------------- captions
_T169 = dict(
    entry='“is drawn after one answered probe, with its words, and opening it only navigates”',
    entry_pos='“puts the Lessons row after Escapes”',
    group='“groups the list by scope with its counts, and carries its intro and banner words”',
    open='“names a row and opens its card with the id and the repository in the address”',
    loading='“keeps the head and the banner while loading, and draws no changing control”',
    hidden='“reads under the Hidden filter and says why a lesson is hidden”',
    off='“keeps every row readable with the switch off”',
    put='“sends the switch’s PUT once per own click, with the repository and the chosen value”',
    empty='“says what an empty list means, and offers the Add a lesson button”',
    nohidden='“says No hidden lessons when the Hidden filter is empty”',
    error='“fails in one red banner that changes nothing, and Try again reads the list again”',
    undo_draw='“is drawn over the list and takes the delete back, reading the list again”',
    undo_count='“counts the service’s window down and goes away when it shuts”',
    card='“draws the lesson, its evidence ids, how it is used and the person’s actions”',
    sources='“draws the evidence text of a confirmed escape, a revert and a person’s correction”',
    links='“links a task to its thread and an escape to the Escapes page, and leaves a revert as plain text”',
    hand='“says a lesson added by hand has no task, escape or revert behind it”',
    saved_once='“says Saved once on the card the Add page opened”',
    isoff='“says a lesson is off and left out of two briefs, and offers Turn on”',
    on='“turns a disabled lesson back on”',
    edit='“edits the text with PATCH, counting characters, and says Saved.”',
    refused='“keeps the typed text and says the scan refused it, in the contract’s exact sentence”',
    failed='“keeps the typed text when the save failed, and Try again sends it again”',
    promote='“promotes through its confirm, with where the lesson would apply, and draws the answer”',
    promote_refused='“refuses a promotion the contract refuses, sending nothing, and offers Edit”',
    move='“moves a global lesson back to this repository through its confirm”',
    delete='“deletes at once, with no confirm, and leaves the list to draw its Undo toast”',
    delete_net='“says to check the service when a delete could not reach it, as every other write does”',
    add_form='“draws the form, its scope choice and its 300-character count, and sends nothing yet”',
    add_ok='“adds a lesson for this repository and opens its card”',
    add_global='“adds one for all repositories without naming a repository”',
    add_refused='“keeps the text and says the scan refused it, staying on the form”',
    add_failed='“keeps the text when the service refused the write, and Try again sends it again”',
)
_CARDF169 = _L169 + 'card.test.tsx'
_LIVEF169 = _L169 + 'live.test.tsx'
_ADDF169 = _L169 + 'add.test.tsx'
_UNDOF169 = _L169 + 'undo.test.tsx'
_ENTRYF169 = _L169 + 'entry.test.tsx'
_UNTESTED_CARD169 = ' Built and asserted by no test: the Learned row; the picture follows LessonCard.tsx (WhereItCameFrom).'
_LISTCOPY169 = (' The list draws no ids line and no clock time: its source word, the day it was learned and what it reached are all it says about a lesson, so the earlier picture’s Learned from column of task, escape and revert ids is gone '
                '(the ids are on the card). The group-full note and the “Workers run as you” line the earlier picture drew under the list are not drawn by the page and are gone too.')
_PROPOSALS169 = (' The page draws a Skill proposals section above the groups once its own read answers; the service has no such route yet, so a real service answers 404 and the section is not drawn (kc9-skill-proposal-card draws it).')

# id -> (head text after the label line, tail marker list). Heads are new text; the tail is the old caption from the first marker found.
_HEADS169 = {
    'lessons-settings-row': (
        'The Lessons row of Settings › Crew, after Escapes: its sentence and an Open Lessons button, no value drawn from a project. LessonsEntry.tsx draws it only once one probe read of the first visible project’s lessons has answered 200: '
        'while that read runs, when it answers 404 not_found or fails, with Crew Preview off or with no project, nothing is drawn; opening it only navigates, the row sends nothing. CrewSettings.tsx routes each page by crewPage, '
        'so Lessons adds a route and a row and no top-level destination, Crew tab or sidebar entry. Test: ' + _ENTRYF169 + ' ' + _T169['entry'] + ' (the row’s first sentence, the one probe read, Open Lessons sets #/settings/crew/lessons) and '
        + _T169['entry_pos'] + ' (the row follows Escapes). The rest of the row’s sentence is asserted by no test; it is the app’s words. The other two rows are drawn as in settings-crew. The earlier Planned pill and the disabled Open Lessons button are gone: the row is built and opens a page.'
        + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-list': (
        'The Lessons page as LessonsList.tsx draws it: the head (Lessons, the Preview chip, This device only, the project chip), the intro, the “Lessons are data, not rules.” banner, the per-repository Use lessons switch (on by default under Preview), '
        'the filters (All lessons, Hidden (over 50) with its count) and Add a lesson, then two groups, This repository (the project in the chip) and All repositories, each with its count out of its cap (50 and 20) and its own sentence about where its lessons go. '
        'A row is the lesson’s text, a line with its source word, the day it was learned and what it reached (“Used in 2 briefs · last Sat 7 Nov”, or “Not used yet”), a scope chip, an Off chip when you turned it off, and Open, which shows the card '
        '(where Edit, Turn off, Promote and Delete are; Delete has no confirm dialog, only a toast with Undo, lessons-deleted-undo). One row is Off: it stays and goes into no brief. Turned off, the switch stops lessons reaching that repository’s briefs, '
        'this repository’s and All repositories alike, and Crew keeps learning and writing them (lessons-use-off). When a group is full Crew hides the oldest lesson that was never used and never deletes one; they are read under Hidden (over 50) (lessons-hidden). '
        'Lessons are added to the brief after routing: the route is chosen first, from the brief without them, and the router and the score never read one (crates/orbyn-core/src/crew/README.md, Rules to keep). '
        'Test: ' + _LIVEF169 + ' ' + _T169['group'] + ' (both group headings, 1 of 50 and 1 of 20, the intro, the banner, the source words, “Used in 3 briefs · last ”, “Not used yet”, the scope chips) and ' + _T169['open'] + ' (Open). '
        'Built and asserted by no test: the switch’s sentence, the two group sentences and the filters’ look. ' + _LISTCOPY169 + _PROPOSALS169 + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-use-off': (
        'The list with the Use lessons switch off for orbyn-engineering: no lesson reaches a brief for this repository, neither its own nor the All repositories ones, and the lessons already learned stay here and can still be read, edited and deleted. '
        'The switch stops lessons reaching briefs and nothing else: Crew keeps learning and writing lessons for this repository, so turning the switch on again finds them, and the switch’s sentence says so. The sentence is the same on and off; only the word beside the switch changes (On, Off). '
        'Another repository has its own switch. Lessons are added after routing, so the switch never changes the route (README, Rules to keep). Test: ' + _LIVEF169 + ' ' + _T169['off'] + ' (the switch is not checked, the Off lesson is still readable, its Off chip) and '
        + _T169['put'] + ' (one PUT per click with the repository and the chosen value). The earlier picture’s longer sentence (“It is off, so no lesson reaches a brief …”) is not drawn by the page and is gone.' + _LISTCOPY169 + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-hidden': (
        'The Lessons page under the Hidden (over 50) filter. When a group is full (50 for a repository, 20 for all repositories) Crew hides the oldest lesson that was never used and never deletes one; this filter is where a hidden lesson is read. '
        'The list shows only the hidden ones, the groups keep their own sentences, each row says why it is hidden (“Hidden: over the limit, never used.”) and a group’s count reads as the page draws it, the rows shown out of the cap (3 of 50 and 1 of 20 here). '
        'A hidden lesson goes into no brief. The filter’s count is the service’s own (4 here). Test: ' + _LIVEF169 + ' ' + _T169['hidden'] + ' (the button “Hidden (over 50) · 1”, the filter=hidden read, the row, the note). '
        'The service’s hidden filter and its count are tested in crates/orbynd/src/routes/crew_lessons_tests.rs “the_hidden_filter_lists_over_cap_lessons_and_the_counts_keep_them_apart”. Built and asserted by no test: the rows’ order and the groups’ counts under the filter. '
        'The earlier picture’s Hidden chip, its longer per-row reason, its “3 hidden” counts, its own group sentences and its closing sentence are not drawn by the page and are gone.' + _LISTCOPY169 + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-empty': (
        'The empty Lessons page: the head, the banner, the switch, the filters and Add a lesson stay, and one box says “Nothing learned yet” with the app’s sentence: nothing has been learned on this device yet, a lesson is written by a failure that repeats '
        '(2 tasks of one repository within 60 days), an escape or a revert you confirm, or a correction you type, and you can also add one by hand. Add a lesson writes one by hand (lessons-add), so the page does not need a task to start. '
        'Test: ' + _LIVEF169 + ' ' + _T169['empty'] + ' (the heading, the first sentence, the Add a lesson button). The earlier picture’s three cards (a failure that repeats, an escape or a revert you confirm, a correction you type) are not drawn by the page and are gone, '
        'as is its “Workers run as you” line. Under the Hidden filter the page says “No hidden lessons” instead (' + _T169['nohidden'] + '); no frame draws that.' + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-loading': (
        'The Lessons page while the lessons are read from this device: the head and the banner stay, three grey lines stand where the rows will be (the page draws them only if the wait outlasts 400 ms; the label “Reading lessons” is read at once), '
        'and no control that changes anything is drawn: no switch, no filters, no Add a lesson. Test: ' + _LIVEF169 + ' ' + _T169['loading'] + ' (the banner, the status “Reading lessons”, no switch, no Add a lesson button). The earlier picture drew four lines; the page draws three.'
        + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-error': (
        'The Lessons page when the read fails: one red banner titled “Can’t read the lessons” says “Nothing was changed.” and the service’s own “code: message” (a sample here); Copy the error copies that line and Try again reads once more. '
        'No lesson is drawn, because an old list could show one you deleted. Test: ' + _LIVEF169 + ' ' + _T169['error'] + ' (the title, “Nothing was changed.”, the code and message, Copy the error, Try again, the second read). '
        'The earlier picture’s “The lessons on this device can’t be read, so none is shown.” and the separate line under the banner are not drawn by the page and are gone; the code “unreadable” is the test’s own sample, not a code the service has.'
        + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-deleted-undo': (
        'The list right after Delete is pressed on the lesson’s card, with no confirm dialog before it (the toast with Undo is the only safeguard, as ruled): the lesson is gone from the list (5 of 50 now) and a toast says “Lesson deleted · Undo”, '
        'with a thin bar that empties over the service’s own window (10 seconds, 7 s left here). The list draws its own toast, from the service’s undo_until, with the countdown bar and role=status; the app’s shared toast has no countdown. '
        'It sits at the bottom right of the window; the frame is drawn as tall as the list, so the toast sits at its foot. Undo puts the lesson back and the list reads again. After the window Delete is final. For a lesson learned from a repeated failure, Crew remembers the fingerprint, '
        'so the same failure does not write the lesson again. Test: ' + _UNDOF169 + ' ' + _T169['undo_count'] + ' (“Lesson deleted ·”, Undo, 10 s then 7 s, gone when it shuts) and ' + _T169['undo_draw'] + '; ' + _CARDF169 + ' ' + _T169['delete']
        + ' (one DELETE, no dialog, back to the list). The picture’s timing is a sample.' + _LISTCOPY169 + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-deleted': (
        'The list after a delete, once the Undo toast (lessons-deleted-undo) has closed; no dialog came before it: the lesson is gone for good, and the repository group counts 5 of 50. Nothing on the page says “deleted”: the toast said it, and a delete is final after it. '
        'For a lesson learned from a repeated failure, the fingerprint is remembered, so the same failure does not write the lesson again. Test: ' + _UNDOF169 + ' ' + _T169['undo_count'] + ' (the toast goes away when its window shuts) and ' + _LIVEF169 + ' ' + _T169['group']
        + ' (the groups and their counts); ' + _CARDF169 + ' ' + _T169['delete'] + '. No test draws the list with one row fewer after a real delete; it is these pieces together.' + _LISTCOPY169 + _ROUTES169 + _CODE169, [' Sample data:']),
    'lessons-list-narrow': (
        'The Lessons page in a narrow window (640 px), where the settings list is behind the sidebar toggle. The switch stays on top, then the filters and Add a lesson, and each row stacks: the text, the source line, the chips, and Open across the full width. '
        'The groups keep their headings and sentences. The stacking is the app’s container query (lessons.css, max-width 460px: a row becomes a column and Add a lesson loses its auto margin); whether the page’s container is under 460 px in a 640 px window is not checked, '
        'and no test names a width (jsdom has no layout). So the layout is Planned by this page’s rule; the words in each row are the list’s (lessons-list: ' + _LIVEF169 + ' ' + _T169['group'] + '). The small Planned pill on the title carries that.'
        + _LISTCOPY169 + _ROUTES169 + _CODE169, [' Sample data:']),
}

_CARD_HEADS169 = {
    'lessons-card': (
        'a lesson’s card, opened from a row (Back to Lessons returns to the list). It shows the full text, where it came from, when it was learned and where it applies, how it is used, and Edit, Turn off, Promote to all repositories and Delete. '
        'Delete acts at once and shows a toast with Undo alone (lessons-deleted-undo): there is no confirm dialog. Test: ' + _CARDF169 + ' ' + _T169['card'] + ' (the text, the source chip, the Source ids, “What happened”, Updated, the scope chip and name, State, Used, Given to, Checked, Never read by, Did it help, Kept, the four buttons, Back to Lessons) and '
        + _T169['links'] + ' (a task id opens its thread). The Fingerprint row and the Seen row (“on 2 tasks within 60 days”) are design intent: the read carries neither (Lesson has no fingerprint or seen count and evidence is ids only), LessonCard.tsx draws neither, '
        'and each carries a small Planned pill here. The fingerprint line may show a test’s name and a repo-relative path (here web/nav/redirect.test.ts), never an absolute path; this is the lead’s ruling for KC5. The fingerprint is for you; a brief gets the lesson’s text only.'
        + _UNTESTED_CARD169 + _ROUTES169 + _CODE169),
    'lessons-from-escape': (
        'a lesson’s card when the source is an escape you confirmed. The source link reads “Escape &lt;id&gt;” and opens the Escapes page; the read carries ids only, so there is no display name. Test: ' + _CARDF169 + ' ' + _T169['sources'] + ' (the Confirmed escape chip, “You confirmed this escape on …”, “Escape 9be4410”) and '
        + _T169['links'] + ' (the escape id links to the Escapes page).'),
    'lessons-from-revert': (
        'a lesson’s card when the source is a revert a person made. Test: ' + _CARDF169 + ' ' + _T169['sources'] + ' (the Revert chip, the “You reverted this merge on …” sentence with the rule, “Revert 3b9f2c1”) and ' + _T169['links'] + ' (a revert id is plain text).'),
    'lessons-from-correction': (
        'a lesson’s card when the source is your correction (the card does not say which kind of correction it was), here promoted to All repositories by you. Test: ' + _CARDF169 + ' ' + _T169['sources'] + ' (the Your correction chip, “The lesson is the words you typed, capped, and it is marked as yours.”, the task id) and '
        + _T169['move'] + ' (a global lesson offers Move back to one repository). Built and asserted by no test: the Applies to row’s “every repository on this device” line for a global lesson. The earlier picture added “Crew never promotes one by itself.” to What happened; the app’s sentence ends at “marked as yours.”, so it is gone.'),
    'lessons-disabled': (
        'a lesson you turned off: it stays on the page with an Off chip and a line saying it goes into no brief; Turn on puts it back. A turned-off lesson is kept as it is and is never deleted by Crew. Test: ' + _CARDF169 + ' ' + _T169['isoff']
        + ' (the “This lesson is off.” banner, the Off chip, the State sentence “Off: stays here and does not go into a brief”, Turn on) and ' + _T169['on'] + '.'),
    'lessons-left-out': (
        'a lesson’s card after one task started without it. At crew_start the only check that can fail a lesson is the answer-key check: a lesson with a secret never gets that far, because it is refused when it is written. '
        'When a lesson matches the task’s checks it is left out of that one brief and the task starts without it. The card says “Left out of 1 brief: it matched that task’s checks.” and counts the briefs only: the read carries left_out_of as a count. '
        'The lesson stays, stays on, and goes into other briefs; nothing is deleted or turned off. Test: ' + _CARDF169 + ' ' + _T169['isoff'] + ' asserts the banner “Left out of 2 briefs: it matched that task’s checks.” and the row “2 briefs. That task started without it” '
        '(plural, on an Off lesson); the singular and an on lesson are the same code, asserted by no test. The Fingerprint and Seen rows are design intent and carry a small Planned pill (see lessons-card).'),
    'lessons-edit': (
        'editing in place on the card: the text becomes a box with its count against the 300-character cap, and Save and Cancel. Saving marks the lesson as edited by you and runs the secret scan again. What it was learned from, and when, cannot be edited. '
        'Where a lesson applies is not a choice here: widening it is Promote and narrowing it is Move back to one repository, two separate person actions with their own confirmations (lessons-promote-confirm, lessons-move-back-confirm). Test: ' + _CARDF169 + ' ' + _T169['edit']
        + ' (the intro, the text in the box, “84 of 300 characters” then “44 of 300 characters”, “Nothing is saved until you press Save.”, one PATCH with the text and the revision).'),
    'lessons-edit-saving': (
        'the card while the edit is sent: the box stays as typed, both buttons are inert and Save reads Saving…; the line beside them says it is saving to this device. The pending label is not dimmed, because it is the text that says what is happening. '
        'EditLesson in LessonCard.tsx draws this (the box is read-only, Cancel and Save are disabled, the hint reads “Saving to this device.”), but no test asserts the saving state: the edit tests assert the form before and the “Saved.” line after. '
        'So the frame stays Planned by this page’s rule; the small Planned pill on the title carries that.'),
    'lessons-edit-error': (
        'the card when a save fails: one red banner, “Can’t save the lesson”, with the service’s own message verbatim, or, when the service can’t be reached, “Check that the Orbyn service is running. Your changes are still here, and nothing was saved.”; Try again sends the text as it is now. '
        'Test: ' + _CARDF169 + ' ' + _T169['failed'] + ' (the title, the service’s message, the typed text kept, Try again sends it again). The unreachable-service sentence is built (saveFailureDetail in LessonParts.tsx) and asserted only for a delete (' + _T169['delete_net'] + '), not for an edit.'),
    'lessons-edit-refused': (
        'the card when the secret scan refuses the edited text, in the lead’s exact words: “Not saved: this looks like it holds a secret. Edit it and save again.” The box keeps what you typed and is outlined red, and nothing was saved. '
        'A lesson with a secret is never stored: it is refused when it is written (an edit here, or Add a lesson), so there is no held or redacted lesson. At crew_start the only check that can fail a lesson is the answer-key check, and then the lesson is left out of that one brief (lessons-left-out). '
        'Test: ' + _CARDF169 + ' ' + _T169['refused'] + ' (the alert’s sentence, the typed text still in the box, no “Saved.”). The red outline is built (cx-err) and asserted by no test.'),
    'lessons-edit-saved': (
        'the card after a successful save: a green line says it is saved on this device, the text is the new one and Updated shows the time of the save (updated_at; a later turn off or promotion moves it too, there is no separate edit moment). '
        'What it was learned from, and when, are unchanged. “From now on” is all the line claims: whether a brief already running keeps what it was given is an open question for Engineering 2. Test: ' + _CARDF169 + ' ' + _T169['edit']
        + ' (“Saved.”, “The lesson is changed on this device.”, the new text, one PATCH). The line’s second sentence (“Briefs that start from now on get this text.”) is asserted for an added lesson (' + _T169['saved_once'] + ') and its other branch (“It is not in the next brief; the card says why.”) by “does not say briefs get the text when the saved lesson is not in the next brief”.'),
    'lessons-add': (
        'Add a lesson, opened from the button on the Lessons page. It reuses the edit frame’s box and count (lessons-edit) and adds the one thing an edit has not: where the lesson applies, This repository (orbyn-engineering) or All repositories. '
        'A lesson for All repositories names path classes only, never a path, as Promote does (lessons-promote-refused). Save runs the secret scan, and a lesson with a secret is not stored (lessons-add-error). '
        'A lesson you add by hand counts against the same limits (300 characters, 50 for a repository, 20 for all). It is the fourth way to write a lesson, after a repeated failure, an escape or revert you confirm and a correction you type. '
        'Test: ' + _ADDF169 + ' ' + _T169['add_form'] + ' (the heading, the intro, the two scope choices with This repository checked, the helper sentence, “0 of 300 characters”, the hint, Save disabled), ' + _T169['add_ok'] + ' and ' + _T169['add_global']
        + '. The picture shows text typed and Save enabled; the test draws the empty form and then types.'),
    'lessons-add-error': (
        'the add page when the secret scan refuses the text, in the lead’s exact words: “Not saved: this looks like it holds a secret. Edit it and save again.” The box keeps what you typed and is outlined red, and nothing was saved: a lesson with a secret is never stored, whether it is added or edited (lessons-edit-refused). '
        'A service that can’t be reached looks as lessons-edit-error does, with the same Try again. Test: ' + _ADDF169 + ' ' + _T169['add_refused'] + ' (the alert’s sentence, the text kept, still on the form) and ' + _T169['add_failed'] + '.'),
    'lessons-add-saved': (
        'the card of a lesson you added by hand, right after Save: a green line says it is on this device, the text is the one you typed and Learned from says Added by you, with no task, escape or revert behind it. '
        'It is on, so briefs that start from now on get it. It can be edited, turned off, promoted and deleted like any other (lessons-card). Test: ' + _CARDF169 + ' ' + _T169['saved_once'] + ' (“Saved.” and “The lesson is on this device. Briefs that start from now on get this text.”) and '
        + _T169['hand'] + ' (“Added by you”, “Added by you · no task, escape or revert behind it”).'),
    'lessons-promote-confirm': (
        'the confirmation over the card when you press Promote to all repositories. Only a person promotes; Crew never does it by itself. A lesson for all repositories goes into briefs in every repository on this device, so the dialog says that and shows what changes. '
        'A promoted lesson can be moved back to one repository, also only by a person (lessons-move-back-confirm), so the choice is not a trap. The button is the plain one, not red: nothing is lost. Test: ' + _CARDF169 + ' ' + _T169['promote']
        + ' (the title, “Would apply to”, “This repository (orbyn-engineering)”, “Crew never promotes one by itself”, Promote lesson sends one POST with the revision, the card then offers Move back). Built and asserted by no test: the Lesson and Now applies to rows of the dialog.'),
    'lessons-promote-refused': (
        'the card after Promote is refused: a lesson for all repositories names path classes only, never a path, so a lesson that names one is refused until you edit the text. The banner says so and offers Edit. '
        'It does not name the path: the read carries names_path as a yes or no only. The wording is the Designer’s ruling of 2026-11-24: “It names a path, so it can’t apply to all repositories. Edit the text first.” Test: ' + _CARDF169 + ' ' + _T169['promote_refused']
        + ' (the title, the sentence, no POST, no dialog, Edit opens the box).'),
    'lessons-move-back-confirm': (
        'the confirmation over the card when you press Move back to one repository on a lesson that applies to All repositories. Only a person does this; Crew never moves a lesson by itself. After it, briefs in other repositories stop getting the lesson and a brief for orbyn-engineering still does. '
        'The repository it returns to (here the one it was learned in) is the repository the page is open on: the app sends it with the write (demote with repo). The button is the plain one, not red: nothing is lost, and Promote puts it back (lessons-promote-confirm). Test: ' + _CARDF169 + ' ' + _T169['move']
        + ' (the title, “Would apply to”, “This repository (orbyn-engineering)”, Move lesson back sends repo and the revision, the card then offers Promote). Built and asserted by no test: the dialog’s sentence, the Lesson, Learned from and Now applies to rows. '
        'The earlier picture added “Crew never promotes one by itself.” to What happened; the app’s sentence ends at “marked as yours.”, so it is gone.'),
    'lessons-edit-narrow': (
        'the edit state below 640 px: the same box, count and buttons in one column. The edit form is built (EditLesson in LessonCard.tsx), but no test names a width and jsdom has no layout, so this layout is drawn from the code and not asserted: '
        'the frame stays Planned by this page’s rule, and the small Planned pill on the title carries that. The words are the edit frame’s (lessons-edit: ' + _CARDF169 + ' ' + _T169['edit'] + ').'),
}
_CARD_TAIL169 = [' Pass 150:', ' Pass 146:', ' Pass 156:', ' Sample data:']
_FRAME_MARK169 = ' Pass 169: judged against the web at origin/main ' + _SHA169 + '; '

_PLANNED_TIP169 = {
    'lessons-edit-saving': 'Planned: built (EditLesson in LessonCard.tsx draws the saving state) but no test asserts it',
    'lessons-list-narrow': 'Planned: the stacked rows come from the app’s CSS (container query at 460 px) and no test names a width',
    'lessons-edit-narrow': 'Planned: drawn from the code; no test names a 640 px window',
}


def _tail169(c, markers):
    best = None
    for mk in markers:
        k = c.find(mk)
        if k != -1 and (best is None or k < best):
            best = k
    assert best is not None, 'pass169: tail marker not found'
    # a few old tails carry a raw <id> that the browser swallows as a tag: written as text here
    return c[best:].replace('<id>', '&lt;id&gt;')


class _Bal169(_HP169):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path', 'circle', 'rect', 'line', 'use', 'stop', 'polyline', 'polygon', 'ellipse'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.bad = 0

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.bad += 1


def _find169(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass169: frame not found once', i, len(hits))
    return hits[0]


_PRE169 = list(SECTIONS)
_ids169 = [s[1] for s in SECTIONS]
_MARKED169 = SECTIONS[_find169('lessons-list')][3].startswith(_B169)

if _MARKED169:
    print('crew pass 169: already applied, nothing to do')
else:
    for _i in _TARGET169:
        k = _find169(_i)
        g, i, t, c, p = SECTIONS[k]
        assert c.startswith('Planned, not built:') and t.endswith(' (Planned)'), ('pass169: frame shape', _i)
        planned = _i in _PLANNED169
        # --- the picture
        if _i in _LIST169:
            assert len(_TITLE_PILL169.findall(p)) == 1, ('pass169: title pill not found once', _i)
            p2 = _redraw_list169(_i, p, _PLANNED_TIP169.get(_i))
            if _i != 'lessons-list-narrow':
                assert len(_TITLE_PILL169.findall(p2)) == 0
        else:
            assert len(_TITLE_PILL169.findall(p)) == 1, ('pass169: title pill not found once', _i)
            if planned:
                p2 = _TITLE_PILL169.sub(lambda mm: _pill169(_PLANNED_TIP169[_i]), p)
            else:
                p2 = _TITLE_PILL169.sub('', p)
            if _i == 'lessons-settings-row':
                assert p2.count('aria-disabled="true">Open Lessons</span>') == 1
                p2 = p2.replace('<span class="ghost" style="height:26px;font-size:12px;padding:0 10px" aria-disabled="true">Open Lessons</span>', '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px">Open Lessons</span>')
                assert 'aria-disabled="true">Open Lessons<' not in p2
            if _i == 'lessons-card':
                assert p2.count('height:830px">') == 1, 'pass169: card stage height'
                p2 = p2.replace('height:830px">', 'height:850px">')   # the Planned pill wraps the Fingerprint row onto a second line
            if _i in ('lessons-card', 'lessons-left-out'):
                assert len(_FP169.findall(p2)) == 1 and len(_SEEN169.findall(p2)) == 1, ('pass169: fingerprint and seen rows', _i)
                p2 = _FP169.sub(lambda mm: mm.group(1) + _pill169(_FP_TIP169) + mm.group(2), p2)
                p2 = _SEEN169.sub(lambda mm: mm.group(1) + _pill169(_SEEN_TIP169) + mm.group(2), p2)
            if _i in ('lessons-from-correction', 'lessons-move-back-confirm'):
                assert p2.count(_NO_PROMOTE169) == 1, ('pass169: correction sentence', _i)
                p2 = p2.replace(_NO_PROMOTE169, 'marked as yours.')
        bal = _Bal169()
        bal.feed(p2)
        assert bal.bad == 0 and not bal.stack, ('pass169: unbalanced', _i)
        # --- the caption
        if _i in _HEADS169:
            head, marks = _HEADS169[_i]
            label = 'Planned: built in the web, but no test asserts what this frame shows (read at origin/main ' + _SHA169 + ').' if planned else _B169
            c2 = label + ' ' + head + _tail169(c, marks)
        else:
            head = _CARD_HEADS169[_i]
            label = 'Planned: built in the web, but no test asserts what this frame shows (read at origin/main ' + _SHA169 + ').' if planned else _B169
            # head is the new description; the old tail (Pass 150 / 156 notes and sources) stays
            c2 = label + ' ' + head[0].upper() + head[1:] + _tail169(c, _CARD_TAIL169)
            if _i == 'lessons-settings-row':
                pass
        c2 += ' Pass 169: ' + ('stays Planned; ' if planned else 'Beta; ') + 'the page’s stale Planned pill (it said no code stores, reads or serves a lesson) is gone because the page, its read and the service routes exist.'
        assert '<' not in c2 and '>' not in c2, ('pass169: raw angle bracket', _i)
        assert c2.count('&') == c2.count('&amp;') + c2.count('&gt;') + c2.count('&lt;'), ('pass169: bare ampersand', _i)
        for w in ['Planned, not built', 'The built list does not draw the ids line', 'Open button is drawn beside the Planned pill', 'the position is a proposal for Engineering 1']:
            assert w not in c2, ('pass169: stale phrase', _i, w)
        t2 = t if planned else t[:-len(' (Planned)')]
        SECTIONS[k] = (g, i, t2, c2, p2)

    # ---- asserts
    assert len(SECTIONS) == len(_PRE169) and [s[1] for s in SECTIONS] == _ids169, 'pass169: count, ids or order changed'
    for new, old in zip(SECTIONS, _PRE169):
        assert new[0] == old[0], ('pass169: group changed', new[1])
        if new[1] not in _TARGET169:
            assert new == old, ('pass169: another section changed', new[1])
    assert not any(s[4].count('Planned: no code stores, reads or serves a lesson') for s in SECTIONS if s[1].startswith('lessons-')), 'pass169: a stale title pill is left'
    assert not any('Learned from</div>' in SECTIONS[_find169(i)][4] for i in _LIST169), 'pass169: the old table is still drawn'
    print('crew pass 169: %d lessons-* frames judged (%d Beta, %d Planned), %d list-family pictures redrawn to the app; screens %d, ids stable, nothing removed'
          % (len(_TARGET169), len(_TARGET169) - len(_PLANNED169), len(_PLANNED169), len(_LIST169), len(SECTIONS)))
