"""Engineer Designs: initials contrast, phone output sheet, one retired frame, Claude usage note rule.
Idempotent (every edit sets a fixed end state). Run from the repo root. Edits artifacts/engineer-designs.html only.

1. Initials on coloured fills (.av2, .pl, .pv .pl, .pjt .pi, .avatar) took white text: 1.74:1 on the Dark and Dim
   fills and 3.3-3.96:1 on the Light fills. They now take --avt (solid near-black); fills are unchanged.
2. tc-phone-sheet: the output scroller used class "scr", which .phone .scr (the scrim) positions absolutely, so the
   sheet's lines drew on top of each other. The frame now uses its own class "oscr". A lighter scrim in Dark and Dim.
3. usage-claude-windows-unavailable is retired: Claude Code is never asked for a window, so the state cannot occur.
4. Claude usage note rule written into the two frames that show it: short line only when Codex shows no window.
"""
import re

P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()


def rep(old, new, n=1):
    """Replace old by new exactly n times; no-op when already at the end state."""
    global s
    if old in s:
        assert s.count(old) == n, (old[:70], s.count(old))
        s = s.replace(old, new)
    else:
        assert new in s, ('missing end state', new[:70])


# ---- 1. initials ----
rep('.avatar{width:24px;height:24px;border-radius:50%;display:inline-grid;place-items:center;font-size:10.5px;font-weight:500;color:#fff;flex:none}',
    '.avatar{width:24px;height:24px;border-radius:50%;display:inline-grid;place-items:center;font-size:10.5px;font-weight:500;color:var(--avt);flex:none}')
rep('.av2{width:20px;height:20px;border-radius:50%;display:inline-grid;place-items:center;font-size:9px;font-weight:500;color:#fff;box-shadow:0 0 0 2px var(--main);flex:none}',
    ':root,.app,.phone{--avt:#0a0a0a}\n.av2{width:20px;height:20px;border-radius:50%;display:inline-grid;place-items:center;font-size:9px;font-weight:500;color:var(--avt);box-shadow:0 0 0 2px var(--main);flex:none}')
rep('width:18px;height:18px;border-radius:5px;display:inline-grid;place-items:center;font-size:10px;font-weight:500;color:#fff;flex:none;vertical-align:middle',
    'width:18px;height:18px;border-radius:5px;display:inline-grid;place-items:center;font-size:10px;font-weight:500;color:var(--avt);flex:none;vertical-align:middle')
rep('width:18px;height:18px;border-radius:5px;display:inline-grid;place-items:center;font-size:10px;font-weight:500;color:#fff}',
    'width:18px;height:18px;border-radius:5px;display:inline-grid;place-items:center;font-size:10px;font-weight:500;color:var(--avt)}')
rep('width:16px;height:16px;border-radius:5px;display:inline-grid;place-items:center;font-size:9.5px;font-weight:500;color:#fff}',
    'width:16px;height:16px;border-radius:5px;display:inline-grid;place-items:center;font-size:9.5px;font-weight:500;color:var(--avt)}')

# stacked reviewer chips: the second chip (with its 2px ring) covered the right half of the first one's letters ("R(")
rep('.avs .av2+.av2{margin-left:-6px}', '.avs .av2+.av2{margin-left:-2px}')

# pr-row-actions-hover: the Merge/Close cluster was painted in the page colour on a hovered (raised) row: a visible patch
rep('position:absolute;right:62px;top:5px;display:flex;gap:6px;background:var(--main);padding-left:10px',
    'position:absolute;right:62px;top:5px;display:flex;gap:6px;background:linear-gradient(var(--raise),var(--raise)),var(--main);padding-left:10px')

# ---- 2. phone sheet output scroller ----
i = s.index('<section id="tc-phone-sheet"')
j = s.index('</section>', i)
t = s[i:j]
t = t.replace('class="co scr"', 'class="co oscr"')
s = s[:i] + t + s[j:]
rep('.co.scr{max-height:260px;overflow:auto}', '.co.scr{max-height:260px;overflow:auto}\n.co.oscr{max-height:260px;overflow:auto}')

# the modal scrim over a red failed row read 4.43:1 in Dark; a lighter scrim in Dark and Dim keeps it at 4.5 or more
rep('.pscrim{position:absolute;inset:0;background:rgba(0,0,0,.16);z-index:3}',
    '.pscrim{position:absolute;inset:0;background:rgba(0,0,0,.16);z-index:3}\n.app[data-th="dark"] .pscrim,.app[data-th="dim"] .pscrim{background:rgba(0,0,0,.08)}')

# tc-phone-needs-you and tc-denied: "Reaches" and the host ran together ("Reachesgithub.com"): the row shrinks inside a flex line
rep('<div class="kv" style="height:auto;min-height:26px"><span>Reaches</span><b class="mono">github.com</b></div>',
    '<div class="kv" style="height:auto;min-height:26px;gap:10px"><span>Reaches</span><b class="mono">github.com</b></div>', 2)

# ---- 3. retire usage-claude-windows-unavailable ----
m = re.search(r'<section id="usage-claude-windows-unavailable">.*?</section>', s, re.S)
if m:
    s = s[:m.start()] + s[m.end():]
nav = '<a href="#usage-claude-windows-unavailable">Usage, Limits: Claude Code beside Codex</a>'
if nav in s:
    assert s.count(nav) == 1
    s = s.replace(nav, '')
assert 'usage-claude-windows-unavailable' not in s

# ---- 4. Claude usage note rule ----
RULE = ' The Claude Code note under the Limits rows is the short line (“Claude Code doesn’t report one.”) only when Codex is signed out or its window can’t be read; in every other case, a Codex window or no Codex at all, it is the long line, which also says where usage and cost are.'
m = re.search(r'Nothing here is a zero or an estimate\.( The Claude Code note under the Limits rows.*?)?</p>', s)
assert m
s = s[:m.start()] + 'Nothing here is a zero or an estimate.' + RULE + '</p>' + s[m.end():]
SO = 'Claude Code keeps its Not reported row, signed in or not.'
m = re.search(re.escape(SO) + r'( With [^<]*?its note is the short line, “Claude Code doesn’t report one\.”)?</p>', s)
assert m
s = s[:m.start()] + SO + ' With Codex signed out its note is the short line, “Claude Code doesn’t report one.”</p>' + s[m.end():]

open(P, 'w', encoding='utf-8').write(s)
print('ok')
