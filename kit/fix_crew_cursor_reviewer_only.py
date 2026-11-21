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
_TIP = 'Cursor can run writing briefs only after Orbyn’s confinement check passes for it under the engine host; until then it reviews only.'
_INFO = '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
_OLD_ROW = ('%s<div><b>Cursor</b><small>Connects over ACP. Not mapped yet, so it is treated as Builder and marked “not mapped” wherever its tier shows.</small></div>'
            '<span class="sv"%s>Builder · not mapped <u>Map it</u></span>')


def _row_open(narrow):
    base = '<div class="setrow sub"%s>'
    return base % (' style="grid-template-columns:minmax(0,1fr)"' if narrow else '')


def _new(narrow):
    old_open = _row_open(narrow)
    new_open = '<div class="setrow sub" style="position:relative;padding-bottom:84px%s">' % (';grid-template-columns:minmax(0,1fr)' if narrow else '')
    tip_pos = 'left:0;bottom:12px;width:min(340px,100%)' if narrow else 'right:0;bottom:12px;width:340px'
    sv_style = ' style="justify-self:start"' if narrow else ''
    body = ('<div><b>Cursor <span class="cwpv">Planned</span></b><small>Connects over ACP. Not mapped yet, so it is treated as Builder and marked “not mapped” wherever its tier shows. '
            'Role limit: it can only review. Crew sends writing briefs to other engines.</small></div>'
            '<span style="display:flex;flex-direction:column;align-items:%s;gap:6px"><span class="sv">Builder · not mapped <u>Map it</u></span>'
            '<span class="cwpv" style="height:22px;gap:5px;margin-left:0;color:var(--t1)" title="%s" tabindex="0">%s Reviewer only</span></span>'
            '<span role="tooltip" style="position:absolute;%s;padding:8px 12px;border-radius:10px;background:var(--main);box-shadow:0 8px 24px rgba(0,0,0,.16),0 0 0 1px var(--line2);'
            'font-size:12px;line-height:1.4;color:var(--t1)">%s</span>' % ('flex-start' if narrow else 'flex-end', _TIP, _INFO, tip_pos, _TIP))
    old = old_open + '<div><b>Cursor</b><small>Connects over ACP. Not mapped yet, so it is treated as Builder and marked “not mapped” wherever its tier shows.</small></div><span class="sv"%s>Builder · not mapped <u>Map it</u></span>' % sv_style
    return old, new_open + body


_DESC = ('Planned. In the engine tier list under Engine tiers, Cursor carries a role limit, “Reviewer only”: Crew may give it review briefs and never a brief that writes. '
         'It is a limit on the engine’s Crew role, not a tier: the tier row (Builder, not mapped, Map it) is unchanged, and the limit is a separate chip under it. Hover or focus on the chip shows why: '
         '“Cursor can run writing briefs only after Orbyn’s confinement check passes for it under the engine host; until then it reviews only.” The tooltip is drawn open. '
         'The reason is Crew’s own rule, not a setting: a pooled Cursor host cannot carry the confinement a writing run needs (docs/engine-host-protocol.md), and Cursor’s SDK never asks before acting. '
         'The limit goes when the confinement probe passes for Cursor (Eng 2 builds it); Cursor is then a Builder again with the tier the person mapped. '
         'The Planned pill is on the row because the beta draws Cursor with no limit (settings-crew-worker-provider). The rest of the page is as in settings-crew-worker-provider-any. Sample: engine names are examples.')
_DESC_N = ' In a 640 px window the chip sits under the tier and the tooltip under the chip.'


def _cr_add(src_id, new_id, title, extra, narrow):
    if any(_s[1] == new_id for _s in SECTIONS):
        return
    k = next(i for i, s in enumerate(SECTIONS) if s[1] == src_id)
    g, i, t, d, h = SECTIONS[k]
    old, new = _new(narrow)
    assert h.count(old) == 1, (src_id, h.count(old))
    h = h.replace(old, new)
    # the row is 84 px taller (room for the open tooltip): the frame grows by as much
    h, nh = _re.subn(r'(<div class="app uni[^"]*" style="[^"]*?height:)(\d+)px', lambda m: m.group(1) + str(int(m.group(2)) + 84) + 'px', h, count=1)
    assert nh == 1, new_id
    assert h.count('<div') == h.count('</div>'), new_id
    SECTIONS.insert(k + 1, (g, new_id, title, _DESC + extra, h))
    _CR['new'].append(new_id)


_cr_add('settings-crew-worker-provider-any', 'crew-cursor-reviewer-only', 'Settings › Crew: Cursor has a Reviewer only role limit (Planned)', '', False)
_cr_add('settings-crew-worker-provider-narrow', 'crew-cursor-reviewer-only-narrow', 'Settings › Crew: Cursor has a Reviewer only role limit, in a narrow window (640 px, Planned)', _DESC_N, True)
print('crew cursor reviewer only: new', len(_CR['new']), ':', ', '.join(_CR['new']))
