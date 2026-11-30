"""Crew pass 223: the page-check frames draw the error outcome.

The service records an `error` outcome when the browser host cannot load the page or runs out of
time (crates/orbyn-core/src/crew/browser.rs; tests/page_host.rs
a_host_that_cannot_answer_or_sends_no_png_is_an_error_not_a_pass). The four wide page-check frames
drew pass, fail and skipped only. This pass adds a fourth run after skipped to each of them, and one
more errored run at the end of the narrow frame.

What this pass changes (no frame is added or removed; ids stay):
  pagecheck-preview, pagecheck-a11y, pagecheck-performance, pagecheck-visual
      the fourth stacked run: an Errored run after skipped. The row says `error`, carries the
      existing info icon in amber, the kind's own check id, "no exit code · 3 s · commit a41c9e2",
      and the service sentence as its reason line. The same sentence is listed under Not verified.
      performance uses the timeout sentence; the other three use the load sentence.
      The picture grows by one error card; title becomes "passed, failed, skipped and error".
  pagecheck-narrow-window
      one more card at the end: the Preview kind errored, with the load sentence. The window grows
      from 1580 to 1782 so the fifth card is whole; title and Planned mark are unchanged.
  all five
      one caption sentence: what an error run records and which sentence is the reason.

Planned stays: the web draws no error row for these kinds yet (FlowRunCheck carries no page
evidence), and this pass draws the state the service records, not a built screen.

The error card is the same height as the other cards' rows plus Not verified, about 190 px. This
pass cannot render, so the four wide heights grow by exactly 190 px and the narrow window by one
card and its 12 px stack gap (1580 + 190 + 12 = 1782); the narrow frame keeps the old bottom slack.

Executed by crew.py (exec in its namespace, LAST, after pass 220). Idempotent: a second exec finds
the mark "Pass 223 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_223.py
"""
import os as _os
from html.parser import HTMLParser as _HP223

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK223 = 'Pass 223 note.'
_PRE223 = list(SECTIONS)
_IDS223 = [s[1] for s in _PRE223]
_WIDE223 = ('pagecheck-preview', 'pagecheck-a11y', 'pagecheck-performance', 'pagecheck-visual')
_NARROW223 = 'pagecheck-narrow-window'
_FRAMES223 = _WIDE223 + (_NARROW223,)


class _Bal223(_HP223):
    VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'rect', 'line', 'use', 'polyline', 'polygon', 'ellipse'}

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


def _balance223(html):
    p = _Bal223()
    p.feed(html)
    return p.bad, len(p.stack)


# ---------------------------------------------------------------- the error run
# checks.rs and browser.rs name the two error sentences the service records; the frames draw them
# word for word. The performance run is the timeout one so both sentences appear once.
_LOAD223 = 'The browser could not load the page.'
_TIMEOUT223 = 'The browser ran out of time and was stopped.'

# key -> (service kind, check id, sentence, the row's Proves line)
_ERROR223 = {
    'preview': ('preview', 'chk-preview', _LOAD223, 'The login page loads with no console errors.'),
    'a11y': ('accessibility_audit', 'chk-a11y', _LOAD223, 'The login page has no accessibility violations.'),
    'performance': ('performance_budget', 'chk-perf', _TIMEOUT223, 'The login page’s largest paint stays under the limit.'),
    'visual': ('visual_compare', 'chk-visual', _LOAD223, 'The login page matches the design frame login-page.'),
}


def _row223(key):
    kind, cid, sentence, proves = _ERROR223[key]
    return ('<div class="pf-chk">%s<div><b>error</b> <small style="display:inline"><span style="%s;overflow-wrap:anywhere">%s: %s</span></small>'
            '<small>%s</small><small style="color:var(--t2)">%s</small>'
            '<div class="pf-p"><i>Proves:</i> %s</div></div></div>'
            % (_ic207('info', 'var(--amber)'), _MONO207, kind, cid, _facts207('3 s'), sentence, proves))


def _card223(key):
    return _card207('Errored run', '0 of 1 passed', _row223(key), '', _ERROR223[key][2])


# ---------------------------------------------------------------- heights
# _H207's four heights were measured without the error card. Rendering is not possible here, so
# each wide frame grows by the height of one error card: +190 px.
_ERRCARD_H223 = 190
_NARROW_H223 = 1580 + _ERRCARD_H223 + 12


# ---------------------------------------------------------------- captions
# One plain-text sentence, no angle brackets and no em dash, ending before the new mark.
_ERROR_NOTE223 = (
    ' Error run: the service records outcome error when the browser host cannot load the page '
    '(“The browser could not load the page.”) or runs out of time (“The browser ran out of time and was stopped.”); '
    'the sentence is the row’s reason and it is also listed under Not verified; the host’s own detail goes to the log and is not shown. '
    'Wording agreed with Eng 2 on 30 Nov 2026. ' + _MARK223)


# ---------------------------------------------------------------- apply
def _idx223(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass223: frame not found once', i, len(hits))
    return hits[0]


def _apply223():
    assert len(_IDS223) == len(set(_IDS223)), 'pass223: duplicate ids before'
    assert all(i in _IDS223 for i in _FRAMES223), 'pass223: frame missing before'
    h207_old = {key: _H207[key] for key in _ERROR223}
    assert h207_old == {'preview': 1270, 'a11y': 1150, 'performance': 840, 'visual': 1230}, 'pass223: pass 207 heights moved'
    by = {s[1]: s for s in _PRE223}

    # the four wide frames: pass, fail, skipped, then the new errored run
    new_pics = {}
    for key, fn in _KINDS207.items():
        sid = 'pagecheck-' + key
        old_t = _TITLES207[sid]
        g, kid, t, d, s = by[sid]
        assert kid == sid and t == old_t, ('pass223: title before', sid, t)
        assert s == _window207([fn('pass'), fn('fail'), fn('skip')], False, h207_old[key]), ('pass223: picture before', sid)
        pic = _window207([fn('pass'), fn('fail'), fn('skip'), _card223(key)], False, h207_old[key] + _ERRCARD_H223)
        t2 = t.replace('passed, failed and skipped', 'passed, failed, skipped and error')
        assert t2 != t and t2.count('passed, failed, skipped and error') == 1, ('pass223: title text', sid)
        new_pics[sid] = (t2, pic)

    # the narrow frame: the same four cards, then the Preview kind errored
    g, kid, t, d, s = by[_NARROW223]
    assert kid == _NARROW223 and t == _TITLES207[_NARROW223], ('pass223: narrow title before', t)
    narrow_cards = [_KINDS207['preview']('skip'), _KINDS207['a11y']('fail'),
                    _KINDS207['performance']('fail'), _KINDS207['visual']('fail')]
    assert s == _window207(narrow_cards, True, 1580), 'pass223: narrow picture before'
    new_narrow = _window207(narrow_cards + [_card223('preview')], True, _NARROW_H223)
    new_pics[_NARROW223] = (t, new_narrow)

    # replace only those five sections, in place
    for sid in _FRAMES223:
        k = _idx223(sid)
        g, kid, t, d, s = SECTIONS[k]
        new_t, new_s = new_pics[sid]
        assert (g, kid) == (by[sid][0], by[sid][1]), ('pass223: group or id changed', sid)
        new_d = d + _ERROR_NOTE223
        assert new_d.count(_MARK223) == 1, ('pass223: mark', sid)
        assert '<' not in new_d and '>' not in new_d and '—' not in new_d, ('pass223: caption text', sid)
        assert _balance223(new_s) == (0, 0), ('pass223: html.parser balance', sid, _balance223(new_s))
        SECTIONS[k] = (g, kid, new_t, new_d, new_s)

    # the heights now on _H207 carry the one error card
    for key in _ERROR223:
        _H207[key] = h207_old[key] + _ERRCARD_H223

    # ids and order unchanged; only the five frames differ, every other section byte-identical
    assert [s[1] for s in SECTIONS] == _IDS223 and len(SECTIONS) == len(_PRE223), 'pass223: ids or order'
    changed = 0
    for sec in SECTIONS:
        old = by[sec[1]]
        if sec[1] in _FRAMES223:
            assert sec[0] == old[0] and sec[1] == old[1] and sec[2] == new_pics[sec[1]][0] and sec[4] == new_pics[sec[1]][1], ('pass223: changed frame', sec[1])
            assert sec[3] == old[3] + _ERROR_NOTE223 and sec != old, ('pass223: caption or no-op', sec[1])
            changed += 1
        else:
            assert sec == old, ('pass223: another section changed', sec[1])
    assert changed == len(_FRAMES223) == 5, ('pass223: frames changed', changed)
    print('crew pass 223: %d page-check frames draw the error run (%d wide + narrow), %d screens, ids stable' % (changed, len(_WIDE223), len(SECTIONS)))


if any(_MARK223 in _s_[3] for _s_ in SECTIONS):
    assert sum(_MARK223 in _s_[3] for _s_ in SECTIONS) == len(_FRAMES223), 'pass223: mark on some frames only'
    print('crew pass 223: already applied, nothing to do')
else:
    _apply223()
