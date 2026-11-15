"""Engineer Designs: every Files-state left bar shows the Tools group expanded, like the explorer-* frames and the Threads view.

PR #175 made the nav rows (Tools included) identical in the Threads and Files views, but only the explorer-* frames were
changed. 202 other frames reuse the Files left bar (device-*, workflow-*, changes-*, block-*, editor-*, ...) and still showed the
folded "Tools 6" row (<div class="nav x2tools">). Here the folded row is replaced by the same Tools block the Threads view draws
(copied from shell-console, as fix_left_bar_tools.py does), and the window of each such frame is TOOLS_DELTA px taller so the
tree and the main area keep the room they had. No absolutely positioned element sits next to the sidebar bottom in these frames
(checked by script), so nothing else moves. The two ledger-layout frames (shell-ledger, thread-details-ledger) put Usage between Pull requests and Crew: they now read Pull requests, Crew, Usage, Settings, like every other sidebar.

Idempotent: a frame without the folded row is left alone, so a second run changes nothing.
Run from the repo root:  python3 kit/fix_files_bar_tools.py [artifact ...]"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_left_bar_tools import tools_block, TOOLS_DELTA  # noqa: E402

FOLDED = re.compile(r'<div class="nav x2tools">.*?</div>', re.S)
APP = re.compile(r'<div class="app([^"]*)"([^>]*)>')


def taller(sec):
    """Add TOOLS_DELTA px to the height of the window (first .app) of one section."""
    m = APP.search(sec)
    assert m, 'no .app in section'
    attrs = m.group(2)
    st = re.search(r' style="([^"]*)"', attrs)
    if st:
        css = st.group(1)
        h = re.search(r'(?<![-\w])height:\s*(\d+)px', css)
        if h:
            css2 = css[:h.start()] + 'height:%dpx' % (int(h.group(1)) + TOOLS_DELTA) + css[h.end():]
        else:
            css2 = css.rstrip(';') + ';height:%dpx;' % (700 + TOOLS_DELTA)
        attrs2 = attrs[:st.start()] + ' style="%s"' % css2 + attrs[st.end():]
    else:
        attrs2 = attrs + ' style="height:%dpx"' % (700 + TOOLS_DELTA)
    tag = '<div class="app%s"%s>' % (m.group(1), attrs2)
    return sec[:m.start()] + tag + sec[m.end():]


def fix_engineer(s):
    tb = tools_block(s)
    edits = []
    for m in re.finditer(r'<section id="([^"]+)"[^>]*>.*?</section>', s, re.S):
        sid, sec = m.group(1), m.group(0)
        if 'nav x2tools' not in sec:
            continue
        new = FOLDED.sub(lambda _: tb, sec)
        if new == sec:
            continue
        new = taller(new)
        edits.append((m.start(), m.end(), new, sid))
    for a, b, new, _ in reversed(edits):
        s = s[:a] + new + s[b:]
    return s, [e[3] for e in edits]


LEDGER = ('shell-ledger', 'thread-details-ledger')
USAGE_CREW = re.compile(r'(<div class="nav">(?:<svg.*?</svg>)?Usage</div>)(<div class="nav">(?:<svg.*?</svg>)?Crew<span class="n">Preview</span></div>)', re.S)


def fix_ledger(s):
    """The ledger layout's bottom nav listed Usage between Pull requests and Crew: Crew goes directly after Pull requests."""
    n = 0
    for sid in LEDGER:
        m = re.search(r'<section id="%s"[^>]*>.*?</section>' % sid, s, re.S)
        if not m:
            continue
        sec = m.group(0)
        pr = sec.find('Pull requests')
        new_tail = USAGE_CREW.sub(lambda g: g.group(2) + g.group(1), sec[pr:], count=1)
        if new_tail != sec[pr:]:
            s = s[:m.start()] + sec[:pr] + new_tail + s[m.end():]
            n += 1
    return s, n


TREE_OLD = '<div class="tpanel" style="width:240px;height:auto;padding:8px">'
TREE_NEW = ('<div class="tpanel" style="width:240px;height:auto;padding:8px;box-shadow:none;'
            'border:1px solid var(--line2);border-radius:12px;background:var(--main)">')
APP_OLD = '<div class="cmp-demo"><div class="app" data-th="light"><div class="tpanel"'
APP_NEW = '<div class="cmp-demo"><div class="app" data-th="light" style="overflow:visible;border-radius:0"><div class="tpanel"'


def fix_components(s):
    """Components explorer-tree: the tree card is the only child of its .app demo, and .app clips with overflow:hidden and a 16 px
    radius, which cut away the card's 12 px corners: in Dark and Dim only the straight edges showed, as a broken border. The demo
    .app no longer clips, and the card has one uniform 1 px --line2 border (no extra ring), like the state cards under it."""
    m = re.search(r'<section id="explorer-tree"[^>]*>.*?</section>', s, re.S)
    if not m or TREE_OLD not in m.group(0):
        return s, 0
    sec = m.group(0).replace(TREE_OLD, TREE_NEW, 1).replace(APP_OLD, APP_NEW, 1)
    return s[:m.start()] + sec + s[m.end():], 1


def main(paths):
    for p in paths:
        s = open(p, encoding='utf-8').read()
        if p.endswith('engineer-designs.html'):
            s, ids = fix_engineer(s)
            s, nl = fix_ledger(s)
            print(p, len(ids), 'ledger swaps', nl)
            if '--list' in sys.argv:
                print('\n'.join(ids))
        elif p.endswith('components.html'):
            s, n = fix_components(s)
            print(p, n)
        else:
            continue
        open(p, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    main(args or ['artifacts/engineer-designs.html', 'artifacts/components.html'])
