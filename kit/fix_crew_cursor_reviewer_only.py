"""Crew: Cursor is "Reviewer only" for writing briefs (Planned), two frames beside the Worker provider frames of Settings > Crew.
Executed by crew.py after fix_crew_entry_back.py, so it works on the sections that kit built. Idempotent: a frame already present is skipped; every replacement asserts the text it replaces and how often it occurs.
Alone: `python3 kit/fix_crew_cursor_reviewer_only.py` (it then execs crew.py's namespace itself).

Why (read from orbyn-engineering origin/main, docs/engine-host-protocol.md): a pooled Cursor host cannot carry a per-run confinement prefix, so a Crew writing worker on Cursor is refused until the host is
started under the prefix per run; a family passes a confinement probe before Crew routes writing briefs to it. Cursor's SDK also never asks before acting. Until then Cursor can take reviewing briefs only.
The existing Worker provider frames draw what the app does today (built, change #691, Cursor connects over ACP) and are left as they are; the new frames are Planned and sit beside them.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_CR = {'new': []}
_OLD_ROW = ('<div><b>Cursor</b><small>Connects over ACP. Not mapped yet, so it is treated as Builder and marked “not mapped” wherever its tier shows.</small></div>'
            '<span class="sv"%s>Builder · not mapped <u>Map it</u></span>')
_NEW_ROW = ('<div><b>Cursor <span class="cwpv">Planned</span></b><small>Reviews only. Crew can’t confine a Cursor run that writes, so it sends writing briefs to other engines.</small></div>'
            '<span class="sv"%s>Reviewer only</span>')
_DESC = ('Planned. In the engine tier list under Engine tiers, Cursor reads “Reviewer only” for writing briefs: Crew may give it review briefs and never a brief that writes. '
         'The reason is Crew’s own rule, not a setting: Cursor runs through the engine host, where one pooled host cannot carry the confinement a writing run needs, and Cursor’s SDK never asks before acting. '
         'The row has no Map it: there is no tier to map while it writes nothing. The Planned pill is on the row because the beta draws Cursor as an ACP engine with a mapped tier (settings-crew-worker-provider). '
         'The rest of the page is as in settings-crew-worker-provider-any. Sample: engine names are examples.')
_DESC_N = ' In a 640 px window the value sits under the row’s text.'


def _cr_add(src_id, new_id, title, extra, style):
    if any(_s[1] == new_id for _s in SECTIONS):
        return
    k = next(i for i, s in enumerate(SECTIONS) if s[1] == src_id)
    g, i, t, d, h = SECTIONS[k]
    old, new = _OLD_ROW % style, _NEW_ROW % style
    assert h.count(old) == 1, (src_id, h.count(old))
    h = h.replace(old, new)
    assert h.count('<div') == h.count('</div>'), new_id
    SECTIONS.insert(k + 1, (g, new_id, title, _DESC + extra, h))
    _CR['new'].append(new_id)


_cr_add('settings-crew-worker-provider-any', 'crew-cursor-reviewer-only', 'Settings › Crew: Cursor is Reviewer only for writing briefs (Planned)', '', '')
_cr_add('settings-crew-worker-provider-narrow', 'crew-cursor-reviewer-only-narrow', 'Settings › Crew: Cursor is Reviewer only, in a narrow window (640 px, Planned)', _DESC_N,
        ' style="justify-self:start"')
print('crew cursor reviewer only: new', len(_CR['new']), ':', ', '.join(_CR['new']))
