#!/usr/bin/env python3
"""Retire editor-tab-menu (Engineer): Eng 1 ruled that pc-d27-tab-menu (PR #380) REPLACES it, so only one tab menu frame remains.

Convention followed: the one used for the `plan` frame (kit/fix_engineer_warp_beta_b.py, PR #376): the section keeps its id, its h2 gets the "Removed" label, the description says what replaced it,
the drawing is replaced by one dashed notice, and the TOC link reads "(removed)". Nothing else was retired by deleting a section and its TOC link in this page's recent kits.
Also fixed, because they pointed at the old menu as live: editor-default (names the menu frame), editor-open-outside (drew the old menu, with Reveal in the left bar, behind the picker: now the menu of
pc-d27-tab-menu), and the sentence in pc-d27-tab-menu that said it replaces the old frame. Idempotent; `--out PATH` writes elsewhere.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src


def sec(s, i):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), s, re.S)
    assert m, i
    return m


# 1. the retired frame
STUB = ('<section id="editor-tab-menu"><h2>Editor: the tab’s more menu and the editor picker<span class="sbb-label">Removed</span></h2><p>Replaced by “Editor tab menu: Copy contents” (pc-d27-tab-menu), which follows the app: '
        'Copy path, Copy relative path, Copy contents, Add file to message, Open in an outside editor and Close tab, with no Reveal in the left bar. The frame keeps its id and is not built. '
        'The editor picker it also showed is drawn in editor-open-outside.</p><div class="stage"><div style="padding:24px 28px;border:1px dashed var(--rule);border-radius:12px;max-width:640px;color:var(--ink2);font-size:13.5px;line-height:1.6">'
        '<b>Removed.</b> What this frame drew (the ⋯ menu with Reveal in the left bar and no Copy contents) is replaced by pc-d27-tab-menu.</div></div></section>')
m = sec(out, 'editor-tab-menu')
if m.group(0) != STUB:
    assert 'Reveal in the left bar' in m.group(0) or 'Removed' in m.group(0)
    out = out[:m.start()] + STUB + out[m.end():]
OLD_T, NEW_T = '<a href="#editor-tab-menu">Editor: the tab’s more menu and the editor picker</a>', '<a href="#editor-tab-menu">Editor: the tab’s more menu and the editor picker (removed)</a>'
if OLD_T in out:
    assert out.count(OLD_T) == 1
    out = out.replace(OLD_T, NEW_T)
assert out.count(NEW_T) == 1

# 2. editor-default names the live frame
m = sec(out, 'editor-default')
a, b = '⋯ menu (editor-tab-menu)', '⋯ menu (pc-d27-tab-menu)'
if a in m.group(0):
    assert m.group(0).count(a) == 1
    out = out[:m.start()] + m.group(0).replace(a, b) + out[m.end():]
assert b in sec(out, 'editor-default').group(0)

# 3. editor-open-outside draws the menu of pc-d27-tab-menu behind the picker
ic = lambda n: '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n  # noqa: E731
mi = lambda i, t, k='', on=False: '<div class="mi%s" role="menuitem">%s%s<span class="k">%s</span></div>' % (' on' if on else '', ic(i), t, k)  # noqa: E731
OLD_MENU = ('<div class="menu" role="menu" aria-label="Editor tab" style="right:84px;top:120px;width:240px;left:auto">' + mi('copy', 'Copy path') + mi('copy', 'Copy relative path') + mi('folder', 'Reveal in the left bar')
            + '<div class="msep"></div>' + mi('edit', 'Open in an outside editor', 'Cursor ›', True) + '<div class="msep"></div>' + mi('x', 'Close tab') + '</div>')
NEW_MENU = ('<div class="menu" role="menu" aria-label="Editor tab" style="right:84px;top:120px;width:240px;left:auto">' + mi('copy', 'Copy path') + mi('copy', 'Copy relative path') + '<div class="msep"></div>'
            + mi('copy', 'Copy contents') + mi('clip', 'Add file to message') + '<div class="msep"></div>' + mi('edit', 'Open in an outside editor', 'Cursor ›', True) + '<div class="msep"></div>' + mi('x', 'Close tab') + '</div>')
m = sec(out, 'editor-open-outside')
t = m.group(0)
if OLD_MENU in t:
    t = t.replace(OLD_MENU, NEW_MENU)
    assert t.count('style="right:330px;top:176px;') == 1
    t = t.replace('style="right:330px;top:176px;', 'style="right:330px;top:217px;')
    out = out[:m.start()] + t + out[m.end():]
t = sec(out, 'editor-open-outside').group(0)
assert NEW_MENU in t and 'Reveal in the left bar' not in t

# 4. pc-d27-tab-menu no longer says "replaces"
m = sec(out, 'pc-d27-tab-menu')
A = 'This menu replaces the one drawn in “Editor: the tab’s more menu and the editor picker”, which has no Reveal in the left bar here: the app does not offer it yet.'
B = 'This is the only tab menu frame: it replaced “Editor: the tab’s more menu and the editor picker” (editor-tab-menu, now removed), which had Reveal in the left bar, an item the app does not offer.'
if A in m.group(0):
    out = out[:m.start()] + m.group(0).replace(A, B) + out[m.end():]
assert B in sec(out, 'pc-d27-tab-menu').group(0)

# nothing may name editor-tab-menu as live any more: its own section, its TOC link and the two notices
live = [mm.start() for mm in re.finditer('editor-tab-menu', out)]
assert len(live) == 3, len(live)  # its own id, its TOC href, and the pc-d27-tab-menu sentence that says it was removed
assert out.count('<section id="') == src.count('<section id="') and out.count('</nav>') == 1
if out == src:
    print('editor-tab-menu already retired: nothing to do')
    sys.exit(0)
open(OUT or PATH, 'w', encoding='utf-8').write(out)
print('editor-tab-menu retired (%s)' % (OUT or 'in place'))
