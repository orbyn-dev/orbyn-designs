"""Crew pass 170: the lessons list embedded in the eight kc9-skill-proposal-* frames redrawn to the app's list (LessonsList.tsx), as pass 169 drew it in lessons-list.
Executed by crew.py (exec in its namespace, LAST, after pass 169). Ids, order, groups and count are stable (no frame is removed).

Frames: kc9-skill-proposal-card, -card-narrow, -confirm, -approved, -dismiss-confirm, -dismissed, -stale, -none.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main ab1c3ba5f; HEAD never moved). Tests read, not run.

What changes in each frame (nothing else does; the KC9 card, confirm, toasts, the Beta line and the caveat sentence stay as pass 166/167 left them):
1. The two groups are drawn as the built list draws them: heading with "N of 50" / "N of 20" and no Planned pill, the app's sentence, then rows (the lesson's text, a line of source, "Learned day"
   and what it reached, a scope chip, an Off chip when turned off, Open). The Learned from / Learned · used / Applies to table (and, in the narrow frame, its cards) is gone: no ids line, no clock time.
   The sample is this proposal's own: three repeated failures behind redirect-checks, a revert, a correction, an Off lesson, two for all repositories. The rows are the ones that were there, redrawn.
2. The group-full note and the "Workers run as you" line under the groups are gone (the list does not draw them), as in pass 169.
3. kc9-skill-proposal-approved: the three lessons behind the new skill carry the green "Now a skill" chip with the skill's name and "not used now, it is a skill" (the app draws both in LessonRow).
   No test asserts either on a list row, so each chip carries a small Planned pill (lead's instruction for this pass).
4. The captions' sentence that called the list a "design" with a Planned pill on each group heading is replaced by what is true now. The narrow frame's own sentence is replaced too.

Idempotent: a second exec finds the Pass 170 note in the captions and does nothing. Alone: python3 kit/fix_crew_pass_170.py
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_KC9_170 = ['kc9-skill-proposal-' + s for s in ('card', 'card-narrow', 'confirm', 'approved', 'dismiss-confirm', 'dismissed', 'stale', 'none')]
_NARROW170 = 'kc9-skill-proposal-card-narrow'
_APPROVED170 = 'kc9-skill-proposal-approved'
_MARK170 = 'Pass 170:'

if '.lsskill{' not in CSS:
    CSS += """
/* Pass 170: the green "Now a skill" chip above a lesson's text (lessons.css .cx-lsskill, .cx-lsskillname) */
.lsskill{display:inline-flex;align-items:center;gap:4px;flex-wrap:wrap}
.lsskill u{color:var(--t1);font-size:11.5px;text-underline-offset:2px}
"""

# ---------------------------------------------------------------- the picture
_SKILL_TIP170 = ('Planned: the app draws the green “Now a skill” chip and the skill’s name above a lesson that became a skill (LessonsList.tsx, LessonRow), '
                 'but no test asserts it on a list row (a search of the web tests for “Now a skill” finds only the Skills page sentence)')
_SKILL_CHIP170 = _re.compile(r'^<span class="apchip ok" style="margin:0 4px 4px 0">Now a skill</span> <u style="[^"]*">([^<]+)</u><br>(.*)$', _re.S)
_H5_170 = _re.compile(r'<h5 class="t10h5">([^<]+)<span class="cwpv" style="[^"]*" title="Planned: this list is the Lessons list design \(lessons-list\)[^"]*">Planned</span>'
                      r'<span class="t10r" style="text-decoration:none">(\d+) of (\d+)</span></h5>')
_SUBP_170 = _re.compile(r'<p style="margin:0;color:var\(--t3\);font-size:12px;line-height:1\.5">([^<]*)</p>')


def _skill_html170(name):
    return '<span class="lsskill"><span class="apchip ok">Now a skill</span> <u>' + name + '</u>' + _pill169(_SKILL_TIP170, '2px') + '</span>'


def _rows_from_table170(table):
    cells = _children169(_inner169(table))
    assert cells[:5] == ['<div class="h">Lesson</div>', '<div class="h">Learned from</div>', '<div class="h">Learned · used</div>', '<div class="h">Applies to</div>', '<div class="h"></div>'], 'pass170: table header'
    body = cells[5:]
    assert body and len(body) % 5 == 0, 'pass170: table cells'
    rows = []
    for k in range(0, len(body), 5):
        c1, c2, c3, c4, c5 = [_inner169(c) for c in body[k:k + 5]]
        off = False
        m = _re.match(r'<span class="apchip dim" style="margin-bottom:4px">Off</span><br>(.*)$', c1, _re.S)
        if m:
            off, c1 = True, m.group(1)
        skill = None
        m = _SKILL_CHIP170.match(c1)
        if m:
            skill, c1 = m.group(1), m.group(2)
        assert '<' not in c1, ('pass170: text cell', c1)
        src = _re.match(r'<span class="apchip[^"]*">([^<]+)</span>', c2).group(1)
        day, used = _re.match(r'<b>([^<]+)</b><small>\d\d:\d\d</small><small>([^<]+)</small>$', c3).groups()
        scope = _re.match(r'<span class="apchip ">([^<]+)</span>$', c4).group(1)
        assert 'Open</span>' in c5
        row = _row169(c1, src, day, _strip_clock169(used), scope, off=off)
        if skill:
            row = row.replace('<div class="lsmain">', '<div class="lsmain">' + _skill_html170(skill), 1)
        rows.append(row)
    return rows


def _table_end170(p, tstart):
    depth = 0
    for t in _re.finditer(r'<(/?)div\b[^>]*>', p[tstart:]):
        depth += 1 if t.group(1) == '' else -1
        if depth == 0:
            return tstart + t.end()
    raise AssertionError('pass170: table does not close')


def _redraw_lists170(fid, p):
    narrow = fid == _NARROW170
    out, pos, groups = '', 0, 0
    for h5 in _H5_170.finditer(p):
        title, count, cap = h5.group(1), int(h5.group(2)), int(h5.group(3))
        glob = title == 'All repositories'
        assert cap == (20 if glob else 50) and (glob or title == 'This repository · orbyn-engineering'), ('pass170: group heading', fid, title, cap)
        sub = _SUB_ALL169 if glob else _SUB_REPO169 % 'orbyn-engineering'
        if narrow:
            # the old narrow frame has no sentence: the heading is followed by the cards
            mc = _re.match(r'((?:<div class="t14card">.*?<div style="display:flex"><span class="ghost"[^>]*>Open</span></div></div>)+)', p[h5.end():], _re.S)
            assert mc, ('pass170: narrow cards after heading', title)
            rows = _rows_from_cards169(mc.group(1))
            end = h5.end() + mc.end()
        else:
            ms = _SUBP_170.match(p, h5.end())
            assert ms and ms.group(1) == sub, ('pass170: group sentence', fid, title)
            assert p.startswith('<div class="aptb"', ms.end()), ('pass170: table after the sentence', fid, title)
            end = _table_end170(p, ms.end())
            rows = _rows_from_table170(p[ms.end():end])
        assert len(rows) == count, ('pass170: group count equals rows', fid, title, count, len(rows))
        out += p[pos:h5.start()] + _group169(title, str(count), cap, sub, rows)
        pos = end
        groups += 1
    assert groups == 2, ('pass170: two groups', fid, groups)
    p = out + p[pos:]
    assert len(_FOOT169.findall(p)) == 1, ('pass170: foot line', fid)
    p = _FOOT169.sub('', p)
    notes = len(_NOTE169.findall(p))
    assert notes == (0 if narrow else 1), ('pass170: group note', fid, notes)
    p = _NOTE169.sub('', p)
    return p


# ---------------------------------------------------------------- the captions
_OLD170 = _re.compile(r'The lessons list under the section is the lessons-list design and is not claimed here: a small Planned pill sits on each of its two group headings, '
                      r'and the page’s own Planned pill is gone because the page is built \(web/src/features/crew/lessons/live\.test\.tsx “groups the list by scope with its counts, and carries its intro and banner words”\)\. '
                      r'The built list draws each lesson as its text, a line of source, learned date and use, and a scope chip, with no Learned from column of task ids, and its second group says “A lesson here names path classes, never a path\.”')
_OLD_NARROW170 = 'The lessons list below it is the lessons-list design, drawn here as cards, and is not claimed. '
_NEW170 = ('The lessons list under the section is drawn as the built list draws it (LessonsList.tsx), in the same words as lessons-list: two groups with their counts out of 50 and 20 and the app’s sentence '
           '(the second says “A lesson here names path classes, never a path.”), and one row per lesson, its text, a line of its source, the day it was learned and what it reached (“Used in 2 briefs · last Sat 7 Nov”, or “Not used yet”), '
           'a scope chip, an Off chip when you turned it off, and Open. '
           'The test is web/src/features/crew/lessons/live.test.tsx “groups the list by scope with its counts, and carries its intro and banner words” (both group headings, the intro, the banner, the source words, “Used in 3 briefs · last ”, “Not used yet”, the scope chips); '
           'the sentences under the headings and the rows’ order are built and asserted by no test. The sample rows are this proposal’s own lessons (three repeated failures behind redirect-checks, a revert, a correction, one Off lesson, two for all repositories), not the ones in lessons-list. '
           'Gone from the picture, because the list does not draw them: the Learned from column of task ids (the ids are on a lesson’s card), the clock times, the note about a full group and the “Workers run as you” line; the small Planned pill on each group heading is gone with them. '
           'The head, the banner and the filters above the list are not part of this pass and are drawn as before.')
_NEW_NARROW170 = ('The lessons list below it is drawn as the built list draws it at this width: each row stacks, the text, the source line, the chips, and Open across the full width, as in lessons-list-narrow. '
                  'The stacking is the app’s container query (lessons.css, max-width 460px); no test names a width and jsdom has no layout, so the stacking is not claimed (lessons-list-narrow is Planned for the same reason), and whether a 640 px window is under 460 px is not checked. ')
_APPROVEDTXT170 = (' The lessons behind the new skill carry the green “Now a skill” chip and the skill’s name above their text, and their line reads “… not used now, it is a skill” (the first two say “Used in 2 briefs” and “Used in 1 brief” before it): '
                'LessonRow draws both, no test asserts them on a list row, so a small Planned pill sits beside each skill name. The picture is drawn from the code, not from a test.')
_NOTE170 = (' Pass 170: the lessons list in this frame is redrawn to the built list (it was the table of the earlier lessons-list design); the proposal, its dialogs and every other line are as pass 166 and 167 left them.')


def _caption170(fid, c):
    assert len(_OLD170.findall(c)) == 1, ('pass170: old list sentence', fid)
    c2 = _OLD170.sub(lambda m: _NEW170, c)
    if fid == _NARROW170:
        assert c2.count(_OLD_NARROW170) == 1, ('pass170: old narrow sentence', fid)
        c2 = c2.replace(_OLD_NARROW170, _NEW_NARROW170)
    if fid == _APPROVED170:
        a = 'The lessons list under the section is drawn as the built list'
        assert c2.count(a) == 1
        c2 = c2.replace(a, _APPROVEDTXT170.strip() + ' ' + a)
    c2 += _NOTE170
    assert '<' not in c2 and '>' not in c2, ('pass170: raw angle bracket', fid)
    assert c2.count('&') == c2.count('&amp;') + c2.count('&gt;') + c2.count('&lt;'), ('pass170: bare ampersand', fid)
    for w in ['is the lessons-list design', 'a small Planned pill sits on each of its two group headings', 'Learned from column of task ids, and its second group']:
        assert w not in c2, ('pass170: stale phrase', fid, w)
    assert 'Web-built and web-tested; the proposal routes are not built yet, so it draws nothing on a real service.' in c2, ('pass170: caveat sentence', fid)
    assert c2.startswith('Beta: built in the web and tested'), ('pass170: Beta line', fid)
    return c2


# stage heights: the redrawn list is shorter or taller than the table it replaces
_HEIGHT170 = {   # id -> (old, new): the list is shorter by what a browser measured (headless Chrome, Light), so the margin below the page stays as it was
    'kc9-skill-proposal-card': (2440, 2164), 'kc9-skill-proposal-card-narrow': (2440, 2193), 'kc9-skill-proposal-confirm': (2440, 2164),
    'kc9-skill-proposal-approved': (1890, 1638), 'kc9-skill-proposal-dismiss-confirm': (2440, 2164), 'kc9-skill-proposal-dismissed': (1740, 1464),
    'kc9-skill-proposal-stale': (2460, 2160), 'kc9-skill-proposal-none': (1740, 1464),
}


def _find170(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass170: frame not found once', i, len(hits))
    return hits[0]


_PRE170 = list(SECTIONS)
_ids170 = [s[1] for s in SECTIONS]

if _MARK170 in SECTIONS[_find170(_KC9_170[0])][3]:
    print('crew pass 170: already applied, nothing to do')
else:
    for _i in _KC9_170:
        k = _find170(_i)
        g, i, t, c, p = SECTIONS[k]
        assert c.startswith('Beta: built in the web and tested'), ('pass170: frame shape', _i)
        p2 = _redraw_lists170(_i, p)
        if _i in _HEIGHT170:
            old_h, new_h = _HEIGHT170[_i]
            assert p2.count('height:%dpx">' % old_h) == 1, ('pass170: stage height', _i)
            p2 = p2.replace('height:%dpx">' % old_h, 'height:%dpx">' % new_h)
        bal = _Bal169()
        bal.feed(p2)
        assert bal.bad == 0 and not bal.stack, ('pass170: unbalanced', _i)
        assert 'class="aptb"' not in p2 and 'class="t14card"' not in p2 and 'Learned from</div>' not in p2, ('pass170: the old list is still drawn', _i)
        assert p2.count('class="lsgroup"') == 2 and p2.count('Planned: this list is the Lessons list design') == 0, ('pass170: groups', _i)
        assert 'Workers run as you' not in p2 and 'When a group is full' not in p2, ('pass170: tail lines', _i)
        assert p2.count('>Now a skill<') == (3 if _i == _APPROVED170 else 0), ('pass170: skill chips', _i, p2.count('>Now a skill<'))
        SECTIONS[k] = (g, i, t, _caption170(_i, c), p2)

    # ---- asserts
    assert len(SECTIONS) == len(_PRE170) and [s[1] for s in SECTIONS] == _ids170, 'pass170: count, ids or order changed'
    for new, old in zip(SECTIONS, _PRE170):
        assert new[0] == old[0], ('pass170: group changed', new[1])
        if new[1] not in _KC9_170:
            assert new == old, ('pass170: another section changed', new[1])
        else:
            assert new[2] == old[2], ('pass170: title changed', new[1])
    print('crew pass 170: %d kc9-skill-proposal-* frames have the list redrawn to the app (%d screens, ids stable, nothing removed)' % (len(_KC9_170), len(SECTIONS)))
