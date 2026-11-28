"""Crew pass 219: no Crew tab strip shows its sample usage text cut to an ellipsis.

Pass 217 (#584) put a Review tab into every Crew tab strip. In 80 frames the usage text at the right of the strip no longer fits and the
strip's own `text-overflow: ellipsis` cut it ("...2h 14..."). The app (web/src/features/crew/autopilot/review/review.css, `.crew-end`) does cut
this text with an ellipsis when it does not fit, but hides it below a 640 px container (`@container (max-width: 640px)`), so a drawn frame
must not show a cut text that the app would have shown whole. The kit's strip CSS (kit/crew.py `.cwtabs .end`) is the app's rule and stays.

What this pass changes (existing ids and order stay; no frame is added; only the usage text inside the strip, nothing else, no caption):
  77 frames with the sidebar open       "claude 412k of 1M tokens" becomes "claude 412k of 1M" (the text is 354 px, the room 352 px; it becomes 314 px).
  crew-budget-exhausted                 "codex 800k of 800k . opencode 500k of 500k . claude 412k of 1M" (365 px) is drawn with "/" (330 px).
  report-proof, report-preview-evidence the nine tabs and the Planned pill leave 65 and 25 px: no wording fits, so the usage text is hidden,
                                        the way the app hides it in its narrower layout.
Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds no old text and changes nothing.
Alone: python3 kit/fix_crew_pass_219.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP219

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)


class _Bal219(_HP219):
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


def _balance219(html):
    p = _Bal219()
    p.feed(html)
    return p.bad, len(p.stack)


_SEP219 = ' \u00b7 '
_LONG219 = 'claude 412k of 1M tokens' + _SEP219 + 'codex 62% of its weekly limit' + _SEP219 + '2h 14m'
_SHORT219 = 'claude 412k of 1M' + _SEP219 + 'codex 62% of its weekly limit' + _SEP219 + '2h 14m'
_EXH_OLD219 = 'codex 800k of 800k' + _SEP219 + 'opencode 500k of 500k' + _SEP219 + 'claude 412k of 1M'
_EXH_NEW219 = 'codex 800k/800k' + _SEP219 + 'opencode 500k/500k' + _SEP219 + 'claude 412k/1M'
_SHORTEN219 = (
    'crew-sidebar-row', 'crew-map', 'crew-map-many', 'crew-map-problems', 'crew-map-selected',
    'crew-map-open-board-missing', 'crew-budget-start', 'kc8-resumed-card', 'kc8-resumed-stopped-again',
    'kc8-stopped-reasons', 'kc8-stopped-could-not-start-dismissed', 'crew-header-redaction-off', 'crew-board',
    'crew-card-reassign', 'crew-card-cancel', 'crew-card-addcheck', 'crew-card-answer', 'crew-board-many',
    'crew-board-drag', 'crew-board-moved', 'crew-header-redaction-off-board', 'join-create', 'join-command',
    'join-waiting', 'join-joined', 'join-revoke', 'join-expired', 'join-revoked', 'lease-list', 'lease-request',
    'lease-granted', 'lease-transfer', 'lease-conflict', 'lease-expired', 'lease-blocked', 'lanes-many',
    'needsyou-inbox', 'needsyou-inbox-off', 'needsyou-batch', 'needsyou-approval', 'needsyou-conflict',
    'needsyou-empty', 'needsyou-reading', 'needsyou-many', 'needsyou-stop', 'kc8-resumed-inbox',
    'needsyou-background', 'watch-needsyou', 'needsyou-daily-budget-stop', 'needsyou-daily-budget-stop-no-reset',
    'needsyou-could-not-start', 'kc4-low-disk-task-row', 'kc4-low-disk-task-row-mb', 'needsyou-source-error',
    'join-remote', 'join-used', 'join-command-other', 'contract-node-alert', 'tag-board', 'crew-start-prefilled',
    'crew-start-profile-invalid', 'crew-budget-from-settings', 'crew-budget-none-dialog', 'crew-start-independent',
    'crew-start-redaction-off', 'crew-budget-set-table', 'needsyou-demoted', 'capacity-paused-board',
    'capacity-paused-card', 'backtest-lane-picker', 'needs-one-source-board', 'needs-one-source-inbox',
    'needs-one-source-merge-gate-waiting', 'needs-one-source-working-board', 'needs-one-source-cleared',
    'kc2-close-lead-could-not-stop', 'kc2-close-lead-could-not-stop-board'
)
_EXHAUSTED219 = 'crew-budget-exhausted'
_HIDE219 = ('report-proof', 'report-preview-evidence')


def _end219(text, style=''):
    return '<span class="end"%s>%s</span>' % (style, text)


def _apply219():
    assert len(_SHORTEN219) == 77 and len(set(_SHORTEN219)) == 77, 'pass219: id list'
    pre = list(SECTIONS)
    ids = [s[1] for s in pre]
    swaps = {}
    for sid in _SHORTEN219:
        swaps[sid] = (_end219(_LONG219), _end219(_SHORT219))
    swaps[_EXHAUSTED219] = (_end219(_EXH_OLD219), _end219(_EXH_NEW219))
    for sid in _HIDE219:
        swaps[sid] = (_end219(_LONG219), _end219(_LONG219, ' style="display:none"'))
    changed = 0
    for k, (g, kid, t, d, s) in enumerate(pre):
        if kid not in swaps:
            continue
        old, new = swaps[kid]
        assert s.count(old) == 1, ('pass219: usage text not found exactly once', kid, s.count(old))
        s2 = s.replace(old, new)
        assert _balance219(s2) == _balance219(s), ('pass219: html.parser balance', kid)
        assert len(s2) != len(s) and s2.replace(new, old) == s, ('pass219: bytes outside the usage text changed', kid)
        SECTIONS[k] = (g, kid, t, d, s2)
        changed += 1
    assert changed == len(swaps) == 80, ('pass219: frames changed', changed)
    assert [s[1] for s in SECTIONS] == ids and len(SECTIONS) == len(pre), 'pass219: ids or order'
    by = {s[1]: s for s in pre}
    for sec in SECTIONS:
        if sec[1] not in swaps:
            assert sec == by[sec[1]], ('pass219: untouched frame changed', sec[1])
        else:
            assert sec[2] == by[sec[1]][2] and sec[3] == by[sec[1]][3], ('pass219: title or caption changed', sec[1])
    print('crew pass 219: %d frames edited (%d usage texts shortened, 1 drawn with a slash, %d hidden below the app narrow rule), %d screens, existing ids stable' % (
        changed, len(_SHORTEN219), len(_HIDE219), len(SECTIONS)))


if any(_end219(_LONG219) in _s_[4] and _s_[1] in _SHORTEN219 for _s_ in SECTIONS) or any(_end219(_EXH_OLD219) in _s_[4] for _s_ in SECTIONS):
    _apply219()
else:
    print('crew pass 219: already applied, nothing to do')
