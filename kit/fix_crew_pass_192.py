"""Crew pass 192: fixes from the by-eye check of pass 190 (app origin/main 86c142516, git show only; tests read, not run).

  kc9-skill-proposal-confirm, -confirm-refused   the dialog row "Default selection / The skill joins it" is the app's "Default profile / Threads on it can use the skill"
                                                 (ProposalsSection.tsx ApproveConfirm; section.test.tsx asserts the second sentence).
  kc9 frames with the card's Applies to / Would be saved in rows (8)   "Would be saved in" no longer orphans "in" on its own line (non-breaking space before "in").
  kc9-skill-proposal-dismiss-confirm             the "Don't propose this pattern again" box is drawn unticked (a mute is opt-in); the Planned pill stays.
  kc10-notify-approval, -task-lost               captions only: the app emits the same sentence as title and body (text.ts takes the title from the kind and the body from the
                                                 service's fixed reason); the pictures already match the app, so they stay.
  kc10-notify-settings-denied, -denied-narrow    captions only: the switch reads On because it is the app preference; DeviceNotifications.tsx keeps it on under the blocked line.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 192 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_192.py
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK192 = 'Pass 192 note.'
_PRE192 = list(SECTIONS)
_IDS192 = [s[1] for s in _PRE192]


def _idx192(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass192: frame not found once', i, len(hits))
    return hits[0]


def _sub192(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass192: replace count', n, count, old[:100])
    return s.replace(old, new)


def _edit192(i, note=None, stage=None):
    k = _idx192(i)
    g, kid, t, d, s = SECTIONS[k]
    assert _MARK192 not in d
    SECTIONS[k] = (g, kid, t, d + ' ' + _MARK192 + ' ' + note, s if stage is None else stage)


def _apply192():
    # 1. approve confirm: the app's row
    _OLD = '<span>Default selection</span><b>The skill joins it</b>'
    _NEW = '<span>Default profile</span><b>Threads on it can use the skill</b>'
    for _i in ('kc9-skill-proposal-confirm', 'kc9-skill-proposal-confirm-refused'):
        _s = SECTIONS[_idx192(_i)][4]
        _edit192(_i, 'The dialog row that read “Default selection / The skill joins it” is now the app’s own row, “Default profile / Threads on it can use the skill” '
                     '(ApproveConfirm in web/src/features/crew/lessons/proposals/ProposalsSection.tsx, asserted by section.test.tsx), so the dialog says Default profile like the card does. '
                     'Read at app origin/main 86c142516, git show only.', _sub192(_s, _OLD, _NEW))
    # 4. the orphaned "in"
    _WB_OLD = '<span>Would be saved in</span>'
    _WB_NEW = '<span>Would be saved&nbsp;in</span>'
    _wb = [s[1] for s in SECTIONS if _WB_OLD in s[4]]
    assert _wb == ['kc9-skill-proposal-card', 'kc9-skill-proposal-card-narrow', 'kc9-skill-proposal-confirm', 'kc9-skill-proposal-confirm-refused',
                   'kc9-skill-proposal-approve-moved-on', 'kc9-skill-proposal-dismiss-confirm', 'kc9-skill-proposal-stale'], ('pass192: frames with the label', _wb)
    for _i in _wb:
        _k = _idx192(_i)
        _s = SECTIONS[_k][4]
        _s = _sub192(_s, _WB_OLD, _WB_NEW, _s.count(_WB_OLD))
        if _i in ('kc9-skill-proposal-confirm', 'kc9-skill-proposal-confirm-refused'):
            g, kid, t, d, _ = SECTIONS[_k]
            SECTIONS[_k] = (g, kid, t, d + ' The label “Would be saved in” no longer leaves “in” alone on a line.', _s)
        else:
            _edit192(_i, 'The card’s label “Would be saved in” no longer leaves “in” alone on a line (a non-breaking space before “in”).', _s)
    # 3. dismiss confirm: unticked
    _k = _idx192('kc9-skill-proposal-dismiss-confirm')
    g, kid, t, d, s = SECTIONS[_k]
    _TICK = ('<span role="checkbox" aria-checked="true" aria-label="Don’t propose this pattern again" style="width:15px;height:15px;border-radius:4px;background:var(--t1);color:var(--main);'
             'display:inline-flex;align-items:center;justify-content:center;flex:none"><svg class="ic sm" style="width:11px;height:11px" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7"/></svg></span>')
    _BOX = ('<span role="checkbox" aria-checked="false" aria-label="Don’t propose this pattern again" style="width:15px;height:15px;border-radius:4px;background:transparent;'
            'box-shadow:inset 0 0 0 1.5px var(--t2);display:inline-flex;flex:none"></span>')
    s = _sub192(s, _TICK, _BOX)
    SECTIONS[_k] = (g, kid, t, d + ' The “Don’t propose this pattern again” box is drawn unticked: a mute is opt-in, so it starts off. The Planned pill stays; the app has no such box.', s)
    # 2. notify: the app repeats the sentence
    _edit192('kc10-notify-approval', 'The title and the line below it are the same sentence, one without its full stop: the app really emits both (web/src/features/crew/notify/text.ts takes the title from the kind and the line '
             'from the service’s fixed reason, “A command waits for your approval.”; text.test.ts asserts both), so the picture keeps them. Tell Eng 1: the line adds nothing; a notice could leave it out or carry the task’s name.')
    _edit192('kc10-notify-task-lost', 'The title “Stopped: its worker stopped twice” and the line “The worker stopped twice.” say the same thing: the app emits both (text.ts, the kind’s title and the service’s fixed reason; '
             'text.test.ts asserts the title and its own reason), so the picture keeps them. Tell Eng 1: the line repeats the title.')
    # 5. settings denied
    for _i in ('kc10-notify-settings-denied', 'kc10-notify-settings-denied-narrow'):
        _edit192(_i, 'The switch reads On because it is the app’s preference, not the computer’s permission: DeviceNotifications.tsx keeps it on and draws the blocked line under it, '
                 'and its test “says how to allow notifications when the computer blocks them, and keeps the switch on” asserts both. The picture stays as drawn.')
    # guards
    _CH = {'kc9-skill-proposal-confirm', 'kc9-skill-proposal-confirm-refused', *_wb, 'kc9-skill-proposal-dismiss-confirm', 'kc10-notify-approval', 'kc10-notify-task-lost',
           'kc10-notify-settings-denied', 'kc10-notify-settings-denied-narrow'}
    assert [s[1] for s in SECTIONS] == _IDS192
    for _a, _b in zip(_PRE192, SECTIONS):
        if _a[1] not in _CH:
            assert _a == _b, ('pass192: another section changed', _a[1])
        else:
            assert _a[:3] == _b[:3] and _b[3].count(_MARK192) == 1, ('pass192: head or mark', _a[1], _a[:3] == _b[:3], _b[3].count(_MARK192))
    assert not any('Default selection</span>' in s[4] for s in SECTIONS)
    assert not any('<span>Would be saved in</span>' in s[4] for s in SECTIONS)
    assert 'aria-checked="true" aria-label="Don’t propose' not in SECTIONS[_idx192('kc9-skill-proposal-dismiss-confirm')][4]
    print('crew pass 192: %d frames edited' % len(_CH))


if any(_MARK192 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 192: already applied, nothing to do')
else:
    _apply192()
