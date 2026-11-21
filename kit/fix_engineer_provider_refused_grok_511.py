#!/usr/bin/env python3
"""Providers: the refused Grok row sits under Not found (Engineering issue #511, 2026-11-21), drawn by Luan (luannn010, designs PR #352).
His branch edited artifacts/engineer-designs.html by hand; the kit scripts patch that file, so his two edits to provider-list-more are replayed here as exact
old-to-new replacements (his words kept).

Reviewed against the app code (read only, orbyn-engineering origin/main): crates/orbyn-core/src/agents/provider_list.rs (`list`: a program found under Grok's name that is not
xAI's CLI becomes an unregistered entry with group NotFound, label NotFound, openable false and the note "Found a program named grok at <path>, but it is not xAI's Grok CLI. Orbyn does
not use it. Get xAI's own Grok Build from xAI's official page."; the sort is InUse, Found, More, CantStart, NotFound, Planned; PLANNED is Pi, Muse Code and ZCode),
web/src/features/settings/providers/providerLabels.ts (GROUPS and their headings: In use, Found on this computer, More engines, Found, can't start, Not found, Not built yet),
ProviderTable.tsx (an entry with no registered engine draws only its name, note and labels: no Open, no switch). His frame matches the code: the heading, the row, the pill, the
sentence, the order. One thing it left behind, fixed here (each asserted by count):
  1. ZCode is in the code's Not built yet group (it has no program and no engine behind it), next to Pi and Muse Code; the frames drew it under More engines (provider-extras) or not at all
     (provider-list-more). provider-extras now has a Not built yet group for it and provider-list-more lists it after Muse Code; the provider-extras description says so.
  2. both sections had one `</div>` too many before </main> and one too few before </section> (the same slip as the other Providers and Settings frames, which this
     script leaves alone): the closing is moved, the page renders the same, and the two sections are now balanced for html.parser.
Run: python3 kit/fix_engineer_provider_refused_grok_511.py. Idempotent: does nothing when provider-list-more already has a Not found group.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()


def section(text, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S)
    assert m, sid
    return m


if '>Not found</div><div class="tbl">' in section(src, 'provider-list-more').group(0):
    print('provider-list-more already has the Not found group: nothing to do')
    sys.exit(0)


def sub(text, old, new, count):
    if text.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:80], text.count(old)))
    return text.replace(old, new)


ROW = '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto">'
PL = '<span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>'
PILL = '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end"><span class="st planned">Planned</span></span><span></span></div>'
ZROW = (ROW + (PL % 'Z') + '<span><b style="font-weight:400;color:var(--t1)">ZCode</b><br><small class="t3" style="font-size:12px">Uses a private protocol. Not built.</small></span>' + PILL)

# --- provider-list-more
old_sec = section(src, 'provider-list-more').group(0)
sec = old_sec
# his edit 1: the description
sec = sub(sec, 'an app and a program Orbyn cannot start as an agent (Grok: a program of that name that is not xAI’s Grok CLI is refused here, with where to get the real one) and engines that are not built.',
          'an app Orbyn cannot start as an agent, a missing engine (Grok: a different program named grok was found and refused, so xAI’s Grok CLI stays under Not found, with where to get the real one) and engines that are not built.', 1)
# his edit 2: Grok gets its own group
sec = sub(sec, '<span></span></div>' + ROW + (PL % 'Gr'),
          '<span></span></div></div><div class="grp" style="padding:18px 0 4px">Not found</div><div class="tbl">' + ROW + (PL % 'Gr'), 1)
# fix 1: ZCode after Muse Code, in Not built yet
muse_end = 'Muse Code speaks its own protocol, not ACP. Orbyn has no driver for it yet.</small></span>' + PILL
sec = sub(sec, muse_end, muse_end + ZROW, 1)
out = src.replace(old_sec, sec)

# --- provider-extras (fix 1)
old_ex = section(out, 'provider-extras').group(0)
ex = old_ex
ex = sub(ex, '<span></span></div>' + ZROW + '</div>',
         '<span></span></div></div><div class="grp" style="padding:18px 0 4px">Not built yet</div><div class="tbl">' + ZROW + '</div>', 1)
ex = sub(ex, 'Cline’s effort flag and ZCode’s private protocol are not built. Each row says exactly that.',
         'Cline’s effort flag is not built, and ZCode, which uses a private protocol, has no engine at all: it is listed under Not built yet. Each row says exactly that.', 1)
out = out.replace(old_ex, ex)

# fix 2: one stray close before </main>, one missing before </section>
TAIL = '</div></div></div></div></div></div></main></div></div></section>'
for sid in ('provider-list-more', 'provider-extras'):
    cur = section(out, sid).group(0)
    assert cur.endswith(TAIL) or cur.endswith('</div></div></div></div></div></div></div></main></div></div></section>'), sid
    fixed = cur[:-len('</main></div></div></section>')] [:-len('</div>')] + '</main></div></div></div></section>'
    out = out.replace(cur, fixed)
assert out.count('<section id=') == src.count('<section id=')
open(PATH, 'w', encoding='utf-8').write(out)
print('Grok under Not found; ZCode under Not built yet in provider-list-more and provider-extras')
