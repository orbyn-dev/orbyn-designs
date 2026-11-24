"""Crew pass 171: the head, intro, banner, switch row and filters above the Lessons list drawn as LessonsList.tsx draws them, in every frame that embeds the list.
Executed by crew.py (exec in its namespace, LAST, after pass 170). Ids, order, groups and count are stable (no frame is removed).

Frames: the lessons-list family of pass 169 (lessons-list, -use-off, -hidden, -empty, -loading, -error, -deleted-undo, -deleted, -list-narrow)
and the eight kc9-skill-proposal-* frames of pass 170 (-card, -card-narrow, -confirm, -approved, -dismiss-confirm, -dismissed, -stale, -none).
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (HEAD never moved). Tests read, not run.

One helper builds the block (_top171). It is used for all 17 frames, so the markup is the same everywhere:
  head       Lessons, Preview, (Planned pill), Sample data (the design's own tag, kept as pass 169 kept it), This device only, project chip   (LessonsList.tsx cx-t10hd)
  intro      the app's paragraph, class lsintro
  banner     a column, bold title then the sentence, no icon (cx-cwbn cx-lsbanner)
  switch row Use lessons in <name>, the app's sentence, the switch and On or Off (SwitchRow)
  filters    two chips, All lessons and Hidden (over 50) with its count, then Add a lesson with no icon (cx-lsfilters; the Button passes no icon)
What the eight kc9 frames drew before: a "Crew › Lessons" title, a separate tags row, an icon on the banner, a segmented (segx) filter, a plus icon on Add a lesson.
The lessons-* frames of pass 169 already had the head, banner and chips; they lose the plus icon on Add a lesson, and their intro paragraph gets the class the app gives it (no pixel changes there).
In the two narrow frames the app's container query (max-width 460px) also takes the auto margin off Add a lesson; the picture does the same (class nr).

The helper's output for the lessons-* frames is asserted equal to what pass 169 drew (apart from the plus icon and the intro class), so the two families cannot drift.
Idempotent: a second exec finds the Pass 171 note and does nothing. Alone: python3 kit/fix_crew_pass_171.py
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_LIST171 = ['lessons-list', 'lessons-use-off', 'lessons-hidden', 'lessons-empty', 'lessons-loading', 'lessons-error', 'lessons-deleted-undo', 'lessons-deleted', 'lessons-list-narrow']
_KC9_171 = ['kc9-skill-proposal-' + s for s in ('card', 'card-narrow', 'confirm', 'approved', 'dismiss-confirm', 'dismissed', 'stale', 'none')]
_NARROW171 = ('lessons-list-narrow', 'kc9-skill-proposal-card-narrow')
_MARK171 = 'Pass 171:'

if '.lsintro{' not in CSS:
    CSS += """
/* Pass 171: the intro paragraph (lessons.css .cx-lsintro) and the narrow Add a lesson (the container query takes its auto margin off) */
.lsintro{margin:0;color:var(--t3);font-size:12.5px;line-height:1.5}
.lsadd.nr{margin-left:0}
"""

_PLUS171 = '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>'
_INTRO_OLD171 = '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">'
_PILL171 = r'(<span class="cwpv" style="height:16px;[^"]*" title="[^"]*">Planned</span>)'
_CHIP171 = r'(<span class="t10sel">(?:(?!</span>).)*</span>)'


# ---------------------------------------------------------------- the one helper
def _head171(chip, pill=''):
    return ('<div class="t10hd"><b>Lessons</b><span class="cwpv">Preview</span>' + pill + '<span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span>'
            '<span class="t10sp">' + chip + '</span></div>')


def _intro171(text):
    return '<p class="lsintro">' + text + '</p>'


def _banner171(text):
    return '<div class="cwbn lsbanner" style="margin:0"><b>Lessons are data, not rules.</b><span>' + text + '</span></div>'


def _switch171(name, sentence, on):
    return ('<div class="cwdlgx"><div class="setrow"><div><b>Use lessons in ' + name + '</b><small>' + sentence + '</small></div>'
            '<span style="display:flex;align-items:center;gap:8px;white-space:nowrap"><span class="tgl' + (' on' if on else '') + '" role="switch" aria-checked="' + ('true' if on else 'false')
            + '" aria-label="Use lessons in ' + name + '"></span><span style="font-size:12px;color:var(--t2)">' + ('On' if on else 'Off') + '</span></span></div></div>')


def _filters171(all_on, hidden_label, narrow=False):
    return ('<div class="lsfilters"><span role="button" aria-pressed="' + ('true' if all_on else 'false') + '" class="lschip' + (' on' if all_on else '') + '">All lessons</span>'
            '<span role="button" aria-pressed="' + ('false' if all_on else 'true') + '" class="lschip' + ('' if all_on else ' on') + '">' + hidden_label + '</span>'
            '<span class="lsadd' + (' nr' if narrow else '') + '"><span class="btn" style="height:26px;font-size:12px">Add a lesson</span></span></div>')


def _top171(prm, narrow=False):
    s = _head171(prm['chip'], prm['pill']) + _intro171(prm['intro']) + _banner171(prm['banner'])
    if prm['switch']:
        s += _switch171(*prm['switch'])
    if prm['filters']:
        s += _filters171(prm['filters'][0], prm['filters'][1], narrow)
    return s


# ---------------------------------------------------------------- reading what a frame drew before (both earlier forms)
_HEAD_L171 = _re.compile(r'<div class="t10hd"><b>Lessons</b><span class="cwpv">Preview</span>' + _PILL171 + r'?<span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span>'
                         r'<span class="t10sp">' + _CHIP171 + r'</span></div>')
_HEAD_K171 = _re.compile(r'<h3 style="margin:0;font-size:16px;font-weight:500;color:var\(--t1\)">Crew › Lessons<span class="cwpv">Preview</span></h3>'
                         r'<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span>'
                         r'(?:<span style="margin-left:auto">' + _CHIP171 + r'</span>|' + _CHIP171 + r')</div>')
_INTRO_RE171 = _re.compile(_re.escape(_INTRO_OLD171) + r'([^<]*)</p>|<p class="lsintro">([^<]*)</p>')
_BANNER_L171 = _re.compile(r'<div class="cwbn lsbanner" style="margin:0"><b>Lessons are data, not rules\.</b><span>([^<]*)</span></div>')
_BANNER_K171 = _re.compile(r'<div class="cwbn " style="margin:0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><span><b>Lessons are data, not rules\.</b> ([^<]*)</span></div>')
_SWITCH171 = _re.compile(r'<div class="cwdlgx"><div class="setrow"><div><b>Use lessons in ([^<]*)</b><small>([^<]*)</small></div>'
                         r'<span style="display:flex;align-items:center;gap:8px;white-space:nowrap"><span class="tgl( on)?" role="switch" aria-checked="(true|false)" aria-label="Use lessons in [^"]*"></span>'
                         r'<span style="font-size:12px;color:var\(--t2\)">(On|Off)</span></span></div></div>')
_FILT_L171 = _re.compile(r'<div class="lsfilters"><span role="button" aria-pressed="(true|false)" class="lschip( on)?">All lessons</span>'
                         r'<span role="button" aria-pressed="(true|false)" class="lschip( on)?">(Hidden \(over 50\) · \d+)</span>'
                         r'<span class="lsadd(?: nr)?"><span class="btn" style="height:26px;font-size:12px">(?:' + _re.escape(_PLUS171) + r')?Add a lesson</span></span></div>')
_FILT_K171 = _re.compile(r'<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap"><span class="segx" role="radiogroup" aria-label="Show">'
                         r'<span role="radio" aria-checked="(true|false)"( class="on")?>All lessons</span><span role="radio" aria-checked="(true|false)"( class="on")?>(Hidden \(over 50\) · \d+)</span></span>'
                         r'<span style="margin-left:auto"><span class="btn" style="height:26px;font-size:12px">' + _re.escape(_PLUS171) + r'Add a lesson</span></span></div>')


def _read_top171(fid, p):
    """-> (start, end, params, legacy) for the head .. filters block of a frame; legacy is True for the kc9 form."""
    ml, mk = _HEAD_L171.search(p), _HEAD_K171.search(p)
    assert (ml is None) != (mk is None), ('pass171: head found once', fid, bool(ml), bool(mk))
    legacy = mk is not None
    m = mk or ml
    assert len(_HEAD_L171.findall(p)) + len(_HEAD_K171.findall(p)) == 1, ('pass171: more than one head', fid)
    chip = (m.group(1) or m.group(2)) if legacy else m.group(2)
    pill = '' if legacy else (m.group(1) or '')
    pos = m.end()
    mi = _INTRO_RE171.match(p, pos)
    assert mi, ('pass171: intro follows the head', fid)
    pos = mi.end()
    mb = (_BANNER_K171 if legacy else _BANNER_L171).match(p, pos)
    assert mb, ('pass171: banner follows the intro', fid)
    pos = mb.end()
    prm = {'chip': chip, 'pill': pill, 'intro': mi.group(1) if mi.group(1) is not None else mi.group(2), 'banner': mb.group(1), 'switch': None, 'filters': None}
    ms = _SWITCH171.match(p, pos)
    if ms:
        assert ms.group(5) == ('On' if ms.group(3) else 'Off') and (ms.group(4) == 'true') == bool(ms.group(3)), ('pass171: switch state', fid)
        prm['switch'] = (ms.group(1), ms.group(2), bool(ms.group(3)))
        pos = ms.end()
        mf = (_FILT_K171 if legacy else _FILT_L171).match(p, pos)
        assert mf, ('pass171: filters follow the switch', fid)
        if legacy:
            all_on = mf.group(1) == 'true'
            assert (mf.group(2) is not None) == all_on and (mf.group(3) == 'true') == (not all_on) and (mf.group(4) is not None) == (not all_on), ('pass171: filter state', fid)
        else:
            all_on = mf.group(1) == 'true'
            assert (mf.group(2) is not None) == all_on and (mf.group(3) == 'true') == (not all_on) and (mf.group(4) is not None) == (not all_on), ('pass171: filter state', fid)
        prm['filters'] = (all_on, mf.group(5))
        pos = mf.end()
    else:
        assert fid in ('lessons-loading', 'lessons-error'), ('pass171: switch row missing', fid)
    return m.start(), pos, prm, legacy


def _redraw171(fid, p):
    start, end, prm, legacy = _read_top171(fid, p)
    narrow = fid in _NARROW171
    new = _top171(prm, narrow)
    if not legacy:
        # pass 169's markup, as it was drawn: the new block must equal it apart from the plus icon on Add a lesson, the intro's class and (narrow) the Add button's margin
        old = p[start:end]
        want = old.replace(_PLUS171, '').replace(_INTRO_OLD171, '<p class="lsintro">')
        if narrow:
            want = want.replace('<span class="lsadd">', '<span class="lsadd nr">')
        assert new == want, ('pass171: the helper does not reproduce the lessons-* block', fid)
    return p[:start] + new + p[end:], prm, legacy


# ---------------------------------------------------------------- the captions
_OLD_SENT171 = 'The head, the banner and the filters above the list are not part of this pass and are drawn as before.'
_NEW_SENT171 = ('The head, intro, banner, switch row and filters above the list are drawn as LessonsList.tsx draws them, in the same markup as lessons-list: the head is Lessons, Preview, This device only and the project chip '
                '(“Sample data” is the design’s own tag); the banner has its title above the sentence and no icon; the filter is two chips, All lessons and Hidden (over 50) with its count; Add a lesson has no plus icon. '
                'Tests (live.test.tsx): “groups the list by scope with its counts, and carries its intro and banner words” (intro, banner), “sends the switch’s PUT once per own click, with the repository and the chosen value” (the switch) '
                'and “reads under the Hidden filter and says why a lesson is hidden” (the chip “Hidden (over 50) · 1”); the switch’s sentence and the filters’ look are asserted by no test.')
_NARROW_ADD171 = ' In this narrow frame Add a lesson also loses its auto margin, as the app’s container query (lessons.css, max-width 460px) does; no test names a width, so that is not claimed.'
_NOTE_K171 = (' Pass 171: head, intro, banner, switch row and filters redrawn to LessonsList.tsx (before: a “Crew › Lessons” title over a tags row, an icon on the banner, a segmented filter, a plus icon on Add a lesson); nothing below them changed.')
_NOTE_L171 = (' Pass 171: Add a lesson has no plus icon, as the app draws it (LessonsList.tsx gives its Button none); the head, intro, banner, switch row and filters are drawn by the same helper as in the eight kc9-skill-proposal frames.')


def _caption171(fid, c):
    assert _MARK171 not in c, ('pass171: already noted', fid)
    if fid in _KC9_171:
        assert c.count(_OLD_SENT171) == 1, ('pass171: old sentence', fid)
        c2 = c.replace(_OLD_SENT171, _NEW_SENT171 + (_NARROW_ADD171 if fid in _NARROW171 else ''))
        c2 += _NOTE_K171
    else:
        c2 = c + _NOTE_L171
    assert '<' not in c2 and '>' not in c2, ('pass171: raw angle bracket', fid)
    assert c2.count('&') == c2.count('&amp;') + c2.count('&gt;') + c2.count('&lt;'), ('pass171: bare ampersand', fid)
    assert 'are not part of this pass' not in c2, ('pass171: stale phrase', fid)
    if fid in _KC9_171:
        assert 'Web-built and web-tested; the proposal routes are not built yet, so it draws nothing on a real service.' in c2, ('pass171: caveat sentence', fid)
        assert c2.startswith('Beta: built in the web and tested'), ('pass171: Beta line', fid)
    return c2


# stage heights of the kc9 frames: the new head is shorter than the title, tags row, iconed banner and segmented filter it replaces (measured in headless Chrome, Light)
_HEIGHT171 = {   # id -> (old, new): everything under the head moves up by what the head lost (18 px, 19 in -stale), so the margin below the page stays as it was
    'kc9-skill-proposal-card': (2164, 2146), 'kc9-skill-proposal-card-narrow': (2193, 2175), 'kc9-skill-proposal-confirm': (2164, 2146),
    'kc9-skill-proposal-approved': (1638, 1620), 'kc9-skill-proposal-dismiss-confirm': (2164, 2146), 'kc9-skill-proposal-dismissed': (1464, 1446),
    'kc9-skill-proposal-stale': (2160, 2141), 'kc9-skill-proposal-none': (1464, 1446),
}

_OVERLAY171 = {'kc9-skill-proposal-confirm': (1300, 1282), 'kc9-skill-proposal-dismiss-confirm': (1300, 1282)}


def _find171(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass171: frame not found once', i, len(hits))
    return hits[0]


_PRE171 = list(SECTIONS)
_ids171 = [s[1] for s in SECTIONS]

if _MARK171 in SECTIONS[_find171(_KC9_171[0])][3]:
    print('crew pass 171: already applied, nothing to do')
else:
    _seen171 = []
    for _i in _LIST171 + _KC9_171:
        k = _find171(_i)
        g, i, t, c, p = SECTIONS[k]
        p2, prm, legacy = _redraw171(_i, p)
        if _i in _HEIGHT171:
            old_h, new_h = _HEIGHT171[_i]
            assert p2.count('height:%dpx">' % old_h) == 1, ('pass171: stage height', _i)
            p2 = p2.replace('height:%dpx">' % old_h, 'height:%dpx">' % new_h)
            if _i in _OVERLAY171:
                # the dialog's scrim pads it down from the top of the stage; it moves up with the content so it covers the list as it did
                old_o, new_o = _OVERLAY171[_i]
                assert p2.count('class="cwov" style="align-items:flex-start;padding-top:%dpx' % old_o) == 1, ('pass171: dialog offset', _i)
                p2 = p2.replace('class="cwov" style="align-items:flex-start;padding-top:%dpx' % old_o, 'class="cwov" style="align-items:flex-start;padding-top:%dpx' % new_o)
        bal = _Bal169()
        bal.feed(p2)
        assert bal.bad == 0 and not bal.stack, ('pass171: unbalanced', _i)
        assert 'class="segx"' not in p2.split('class="lsfilters"')[0][-3000:] and 'Crew › Lessons' not in p2 and '#i-plus' not in p2.split('Add a lesson')[0][-200:], ('pass171: old markup left', _i)
        assert p2.count('class="t10hd"') == 1 and p2.count('class="lsintro"') == 1 and p2.count('class="cwbn lsbanner"') == 1 and p2.count('>Add a lesson<') == (0 if prm['filters'] is None else 1), ('pass171: block counts', _i)
        # the words are the app's
        assert prm['banner'].startswith('A worker gets at most 5 of them as text added to its brief after the route is chosen.'), ('pass171: banner words', _i)
        assert prm['intro'].startswith('What Crew has learned on this device. A lesson comes from a failure that repeated,'), ('pass171: intro words', _i)
        if prm['switch']:
            assert prm['switch'][0] == 'orbyn-engineering' and prm['switch'][1].startswith('When it is on, a brief for this repository gets its active lessons first,'), ('pass171: switch words', _i)
        # the lessons-* captions are only noted when the picture changed there (a plus icon went); loading and error change only by the intro's class, with no pixel change
        note = (_i in _KC9_171) or (prm['filters'] is not None)
        SECTIONS[k] = (g, i, t, _caption171(_i, c) if note else c, p2)
        _seen171.append((_i, prm, p2))

    # one helper, one markup: the blocks of all 17 frames differ only by their state (switch on or off, which chip is on, the hidden count, the Planned pill, the narrow margin)
    def _norm171(s):
        s = _re.sub(r' on"', '"', s)
        s = _re.sub(r'aria-pressed="(true|false)"', 'aria-pressed="x"', s)
        s = _re.sub(r'aria-checked="(true|false)"', 'aria-checked="x"', s)
        s = _re.sub(r'>(On|Off)</span></span></div></div>', '>x</span></span></div></div>', s)
        s = _re.sub(r'Hidden \(over 50\) · \d+', 'Hidden', s)
        s = _re.sub(_PILL171, '', s)
        s = s.replace('lsadd nr', 'lsadd')
        return s
    _ref171 = None
    for _i, prm, p2 in _seen171:
        if prm['filters'] is None:
            continue
        a = p2.index('<div class="t10hd">')
        b = p2.index('Add a lesson</span></span></div>', a)
        blk = _norm171(p2[a:b])
        _ref171 = _ref171 or blk
        assert blk == _ref171, ('pass171: markup differs between frames', _i)
    assert _ref171 and len(_seen171) == 17

    # ---- asserts
    assert len(SECTIONS) == len(_PRE171) and [s[1] for s in SECTIONS] == _ids171, 'pass171: count, ids or order changed'
    _touched171 = set(_LIST171 + _KC9_171)
    for new, old in zip(SECTIONS, _PRE171):
        assert new[0] == old[0] and new[2] == old[2], ('pass171: group or title changed', new[1])
        if new[1] not in _touched171:
            assert new == old, ('pass171: another section changed', new[1])
    print('crew pass 171: head, intro, banner, switch row and filters drawn as LessonsList.tsx draws them in %d frames (9 lessons-*, 8 kc9-skill-proposal-*); %d screens, ids stable, nothing removed' % (len(_touched171), len(SECTIONS)))
