#!/usr/bin/env python3
"""Sidebar update sources for Engineering issue #537 (2026-11-19): one PROPOSED frame, update-sources, drawn by Luan (luannn010, designs PR #330).
His branch edited artifacts/engineer-designs.html by hand; the kit scripts patch that file, so his section (with its own <style>) is kept exactly as he drew it in
kit/engineer_update_sources_537.html and inserted here before update-current, with one TOC link after "Updates" and the screen count +1.

Reviewed against the app code (read only, orbyn-engineering origin/main): web/src/features/workspace/app-chrome/Updates.tsx (availableCount, UpdatePill, the dialog's row order),
web/src/styles/shell.css (.update-pill: 28px, one line), web/src/features/workspace/sidebar/SidebarChrome.tsx (sidebar 180 to 420 px, default 224),
crates/orbyn-core/src/operations/updates.rs (app_status: a build with no channel is `unconfigured`, can_apply false), crates/orbyn-contracts/src/updates.rs. Fixes on top of his markup
(each asserted by count):
  1. the frame is Planned: today the pill reads "Updates available · N" and names nothing; "(Planned)" in the title and the description says what is built;
  2. the sources follow the order of the Update everything dialog the pill opens (App, Engines, Library), not App, Library, Engines;
  3. "Server update" was wrong for the no-count state: the pill has no count when only an app update exists that cannot be applied here (`manualOnly`), which is a server or a desktop whose runs are still active. It reads "App update";
  4. today's pill is fixed at 28px on one line; his pill was meant to wrap, but the page's `.app .pillx{white-space:nowrap}` still applied, so nothing wrapped and the longest label ran out of the pill at 180px.
     The pill now wraps between sources (each source is one unbreakable piece), a 180px excerpt (the narrowest sidebar) draws it, and the description and note say #537 changes today's one-line rule;
  5. the note says the no-count state and that Updating n/m and Update failed stay as they are.
Run: python3 kit/fix_engineer_update_sources.py. Idempotent: does nothing when update-sources is already in the page.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

if '<section id="update-sources">' in src:
    print('update-sources already present: nothing to do')
    sys.exit(0)

sec = open(os.path.join(HERE, 'engineer_update_sources_537.html'), encoding='utf-8').read()
assert sec.startswith('<section id="update-sources">') and sec.endswith('</section>') and sec.count('<section') == 1


def sub(text, old, new, count):
    if text.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:80], text.count(old)))
    return text.replace(old, new)


SRC3 = '<span class="usrc">App 1</span> · <span class="usrc">Engines 2</span> · <span class="usrc">Library 1</span>'
SRC2 = '<span class="usrc">Engines 1</span> · <span class="usrc">Library 1</span>'
# 1. Planned, and what is built today
sec = sub(sec, '<h2>Sidebar updates by source</h2>', '<h2>Sidebar updates by source (Planned)</h2>', 1)
sec = sub(sec, '<p>Proposed for #537. The existing neutral pill names its sources and opens Update everything. A build without an update channel shows only Skills library and engine notices that are present.</p>',
          '<p>Planned, proposed for #537. Today the pill reads “Updates available · N” and names nothing: N counts each engine with an update, the Skills library when it is behind, and the app only when it can be applied here. '
          'The proposed pill names the sources, in the order the Update everything dialog lists them (App, Engines, Library), and opens that dialog. A build without an update channel never counts the app, so it shows only the Skills library and engine notices that are present. '
          'Unlike today’s pill (28px, one line) the proposed one grows to a second line when the names do not fit.</p>', 1)
# 2. order
sec = sub(sec, '<figcaption>Configured desktop · App, library and engines</figcaption>', '<figcaption>Configured desktop · App, engines and library</figcaption>', 1)
sec = sub(sec, 'aria-label="Updates available: 1 app, 1 Skills library, 2 engines"', 'aria-label="Updates available: 1 app, 2 engines, 1 Skills library"', 1)
sec = sub(sec, '<span>App 1 · Library 1 · Engines 2</span>', '<span>App 1 · Engines 2 · Library 1</span>', 1)
sec = sub(sec, '<figcaption>No update channel · Library and engine</figcaption>', '<figcaption>No update channel · Engines and library</figcaption>', 1)
sec = sub(sec, 'aria-label="Updates available: 1 Skills library, 1 engine"', 'aria-label="Updates available: 1 engine, 1 Skills library"', 1)
sec = sub(sec, '<span>Library 1 · Engines 1</span>', '<span>Engines 1 · Library 1</span>', 1)
sec = sub(sec, '<span>App 1 · Engines 2 · Library 1</span>', '<span>' + SRC3 + '</span>', 1)
sec = sub(sec, '<span>Engines 1 · Library 1</span>', '<span>' + SRC2 + '</span>', 1)
sec = sub(sec, '@media(max-width:280px){#update-sources .source-grid{grid-template-columns:minmax(0,1fr)}}\n</style>',
          '@media(max-width:280px){#update-sources .source-grid{grid-template-columns:minmax(0,1fr)}}\n#update-sources .pillx{white-space:normal}\n#update-sources .pillx .usrc{white-space:nowrap}\n</style>', 1)
# 3. the no-count state
sec = sub(sec, '<figcaption>Configured server · Manual release</figcaption>', '<figcaption>An app update this build can’t apply · No count (a server, or runs still active)</figcaption>', 1)
sec = sub(sec, 'aria-label="Server update"', 'aria-label="App update available"', 1)
sec = sub(sec, '<span>Server update</span>', '<span>App update</span>', 1)
# 4. the narrowest sidebar
narrow = ('<figure class="source-sample" style="max-width:180px"><figcaption>Narrowest sidebar (180px) · App, engines and library</figcaption><div class="app" style="width:180px">'
          '<button class="pillx" type="button" aria-label="Updates available: 1 app, 2 engines, 1 Skills library"><svg class="ic sm" aria-hidden="true"><use href="#i-download"/></svg><span>' + SRC3 + '</span></button>'
          '<div class="nav"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div></div></figure>\n')
sec = sub(sec, '</div>\n<p class="note">Each excerpt is the existing sidebar foot at 224px.', narrow + '</div>\n<p class="note">Each excerpt is the existing sidebar foot at 224px.', 1)
# 5. the note
sec = sub(sec, 'Each excerpt is the existing sidebar foot at 224px.', 'Each excerpt is the existing sidebar foot at 224px (the default width; the sidebar runs from 180 to 420px).', 1)
sec = sub(sec, 'A configured server can still expose its existing manual release instructions. The pill can wrap at enlarged text sizes. Keep progress and failure states on the existing pill.',
          'With only an app update that cannot be applied here (a server, or a desktop whose runs are still active) the pill has no count today and would read App update; the dialog keeps its reason. '
          'The proposed pill wraps at 180px and at enlarged text sizes: today’s rule is a fixed 28px height on one line, so #537 changes it to a minimum height. Updating n/m and Update failed stay on the existing pill, unchanged.', 1)

# insert
at = src.index('<section id="update-current">')
assert src.count('<section id="update-current">') == 1
out = src[:at] + sec + src[at:]
toc_old = '<a href="#update">Updates</a><a href="#update-current">'
out = sub(out, toc_old, '<a href="#update">Updates</a><a href="#update-sources">Sidebar updates by source (Planned)</a><a href="#update-current">', 1)
m = re.search(r'(\d+) screens, each drawn', out)
assert m
n = int(m.group(1))
assert src.count('<section id=') == n and out.count('<section id=') == n + 1, (n, src.count('<section id='))
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + 1), 1)
open(PATH, 'w', encoding='utf-8').write(out)
print('update-sources added: %d -> %d screens' % (n, n + 1))
