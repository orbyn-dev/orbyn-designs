"""Crew: the Cursor "Reviewer only" frames follow the merged app (pass 76, 2026-11-22).

Frames crew-cursor-reviewer-only and crew-cursor-reviewer-only-narrow (kit/fix_crew_cursor_reviewer_only.py) were drawn before orbyn-engineering #1166 and #1170. They
carried an invented tooltip ("Cursor can run writing briefs only after Orbyn's confinement check passes ...") and a Planned status. The code says (app origin/main e9086f73b):
  crates/orbyn-core/src/agents/engines/notice.rs   crew_role(): an engine that never asks (Cursor on the host) is reviewer_only with REVIEWER_ONLY_REASON =
                                                   "Not yet confined for writing work"; an engine Orbyn cannot gate gets "Orbyn cannot ask before it acts".
  web/src/features/cursorthread/CrewRole.tsx       the chip "Reviewer only" with an info icon; the reason is its title (tooltip) and nothing else.
  web/src/features/crew/autopilot/approvals/EngineTiers.tsx   the chip sits under the tier side; the button is "Map it" (small, only on a row with no saved tier).
  docs/cursor-thread-contract.md ("Crew")          Cursor is reviewer_only only on the engine host (ORBYN_ENGINE_HOST_CURSOR=1); the router refuses a writing pick.
No code reads a confinement probe yet, so lifting the limit is Planned. Status is Beta (built, no real Cursor turn has run), as on the Engineer page frames engine-picker-crew-tiers and
acp-status-crew-tiers, which this page now agrees with.

Executed by crew.py (exec in its namespace, last, after fix_crew_cursor_reviewer_only.py has built the two frames), so it edits SECTIONS. Idempotent: crew.py rebuilds the page from
its sources; each replacement asserts how many places it changes, and a frame already carrying the new text is left alone. Run alone: python3 kit/fix_crew_cursor_reviewer_tooltip.py
"""
import os as _ct_os
import re as _ct_re

if 'SECTIONS' not in globals():
    import runpy as _ct_runpy
    _ct_runpy.run_path(_ct_os.path.join(_ct_os.path.dirname(_ct_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_CT_IDS = ('crew-cursor-reviewer-only', 'crew-cursor-reviewer-only-narrow')
_CT_OLD_TIP = 'Cursor can run writing briefs only after Orbyn’s confinement check passes for it under the engine host; until then it reviews only.'
_CT_NEW_TIP = 'Not yet confined for writing work'
_CT_OLD_SMALL = ('Connects over ACP. Not mapped yet, so it is treated as Builder and marked “not mapped” wherever its tier shows. '
                 'Role limit: it can only review. Crew sends writing briefs to other engines.')
_CT_NEW_SMALL = 'Connects over ACP. Not mapped yet, so it is treated as Builder and marked “not mapped” wherever its tier shows.'
_CT_OLD_NAME = '<b>Cursor <span class="cwpv">Planned</span></b>'
_CT_NEW_NAME = '<b>Cursor</b>'
_CT_OLD_MAP = '<span class="sv">Builder · not mapped <u>Map it</u></span>'
_CT_NEW_MAP = ('<span style="display:flex;gap:8px;align-items:center"><span class="sv">Builder · not mapped</span>'
               '<span class="ghost sm" role="button">Map it</span></span>')
_CT_OLD_W = ('right:0;bottom:12px;width:340px;', 'left:0;bottom:12px;width:min(340px,100%);')
_CT_NEW_W = ('right:0;bottom:12px;width:max-content;max-width:340px;', 'left:0;bottom:12px;width:max-content;max-width:min(340px,100%);')

_CT_DESC = (
    'Beta. In Settings › Crew, under Engine tiers, Cursor carries a Crew role limit, “Reviewer only”: Crew may give it review briefs and no brief that writes. '
    'It is a limit on the engine’s Crew role, not a tier, so it is a separate chip with an info icon beside the tier row (Builder, not mapped, Map it), as on the Engineer page '
    '(engine-picker-crew-tiers, acp-status-crew-tiers). The reason is a tooltip only, drawn open here: “Not yet confined for writing work”, the service’s own reason for Cursor, '
    'with no engine name and no full stop (crew_role_reason, notice.rs, docs/cursor-thread-contract.md). An engine Orbyn cannot ask before gets “Orbyn cannot ask before it acts” instead. '
    'Built: the service sends reviewer_only with that reason for Cursor on the engine host, EngineTiers.tsx draws the chip with the reason as its title (CrewRole.tsx; #1166, #1170), '
    'the router refuses a writing pick of the engine, and a reviewer lane may use it. It applies only while Cursor runs on the engine host (ORBYN_ENGINE_HOST_CURSOR=1); with the flag off Cursor '
    'is the plain ACP engine of settings-crew-worker-provider, with no limit. Map it is a small button on a row with no saved tier, as the code draws it; mapping a tier does not lift the limit. '
    'Planned: the confinement check that would lift it (no code reads one yet). No real Cursor turn has run. The rest of the page is as in settings-crew-worker-provider-any. Sample: engine names are examples.')
_CT_DESC_N = ' In a 640 px window the chip sits under the tier and the tooltip under the chip.'

_CT_DONE = {'changed': []}
for _ct_k, _ct_id in enumerate(_CT_IDS):
    _ct_narrow = _ct_k == 1
    _ct_at = next(i for i, s in enumerate(SECTIONS) if s[1] == _ct_id)
    _g, _i, _t, _d, _s = SECTIONS[_ct_at]
    _ct_want_d = _CT_DESC + (_CT_DESC_N if _ct_narrow else '')
    if _d == _ct_want_d and _CT_NEW_TIP in _s and _CT_OLD_TIP not in _s:
        continue  # already applied
    # title: Planned to Beta, once
    assert _t.count('Planned)') == 1 and 'Beta)' not in _t, (_ct_id, _t)
    _t = _t.replace('Planned)', 'Beta)')
    # description: the old one is the build of fix_crew_cursor_reviewer_only.py; a different text means the sources moved
    assert _d.startswith('Planned. In the engine tier list under Engine tiers, Cursor carries a role limit') and _CT_OLD_TIP in _d, (_ct_id, 'description moved')
    _d = _ct_want_d
    # stage: the tooltip twice (title attribute and open tooltip), the row text, the Planned pill, the button, the tooltip box
    assert _s.count(_CT_OLD_TIP) == 2, (_ct_id, _s.count(_CT_OLD_TIP))
    _s = _s.replace(_CT_OLD_TIP, _CT_NEW_TIP)
    for _old, _new in ((_CT_OLD_SMALL, _CT_NEW_SMALL), (_CT_OLD_NAME, _CT_NEW_NAME), (_CT_OLD_MAP, _CT_NEW_MAP), (_CT_OLD_W[_ct_k], _CT_NEW_W[_ct_k])):
        assert _s.count(_old) == 1, (_ct_id, _old[:60], _s.count(_old))
        _s = _s.replace(_old, _new)
    # the tooltip is one line now: the room kept under the row shrinks by 32 px, and so does the frame
    assert _s.count('position:relative;padding-bottom:84px') == 1, _ct_id
    _s = _s.replace('position:relative;padding-bottom:84px', 'position:relative;padding-bottom:52px')
    _s, _ct_n = _ct_re.subn(r'(<div class="app uni[^"]*" style="[^"]*?height:)(\d+)px', lambda m: m.group(1) + str(int(m.group(2)) - 32) + 'px', _s, count=1)
    assert _ct_n == 1, _ct_id
    assert _s.count('<div') == _s.count('</div>'), _ct_id
    SECTIONS[_ct_at] = (_g, _i, _t, _d, _s)
    _CT_DONE['changed'].append(_ct_id)
print('crew cursor reviewer tooltip: changed', len(_CT_DONE['changed']), ':', ', '.join(_CT_DONE['changed']) or 'none (already applied)')
