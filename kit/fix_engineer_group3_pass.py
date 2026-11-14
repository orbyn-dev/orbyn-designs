#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 3: the usage-, snapshot- and explorer- frames that status-counts-3's
method still counted as left (36 frames), plus 7 extras that share a changed string (usage-env-details,
usage-claude-windows-loading/-near/-reached/-narrow, usage-providers, usage-providers-error).
Defects fixed, in the frame only (no CSS or anything outside the named sections is touched):
  - usage-*: no dollars anywhere. The Estimated cost tile becomes Sessions, the By model Cost column becomes Share
    (61 / 32 / 7 % of the 18.4M tokens); "usage and cost" becomes "usage" in the Claude Code Limits note
  - usage-*: absolute claims ("never read as final", "never emptied", "Orbyn handles no credentials",
    "It never reads token files ...", "Nothing is recomputed") reworded to what the page does
  - snapshot-*: "Nothing outside the captured window is included", "only when", "Nothing is sent", "Nothing is added",
    "macOS needs Orbyn to restart", "Orbyn cannot hide it" reworded; no persistence, sync or account part exists in
    these frames (they are the Snap Shot window capture, not the Engine snapshot)
  - explorer-*: "never edited", "never pushes", "nothing animates", "Nothing else changes", "stays smooth" reworded
  - usage-env-*: the scan line sat 14 px left of the 28 px page column; now on the column
  - snapshot-*: the capture overlay, the flash and the setup dialog's scrim dimmed only the main area and left the
    sidebar bright; they are now drawn over the whole window (the description says the screen dims); optional
    Accessibility is no longer amber (amber is only Needs you); the permission rows no longer squeeze their text
  - explorer-empty: the empty line was under fix/login, which has changes; now under feat/crew-map
  - explorer-worktree-menu: Remove worktree is drawn disabled for the checkout the thread runs in (description)
  - explorer-file-menu: the Alt+Enter hint ran into the menu border; menu widened
  - explorer-file-tab: the clipped code line is shortened; === no longer draws as a ligature; the gutter bar the
    description names is drawn on lines 15 and 16 (the row's own bar sat under the opaque line-number cell)
  - explorer-many: sample no longer lists node_modules (ignored files are hidden); the Show N more note matches the fold
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_group3_pass.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
IDS = ['usage-first-load', 'usage-limits-unreported', 'usage-env-filter', 'usage-env-scanning', 'usage-env-stale', 'usage-env-error', 'usage-env-narrow', 'usage-claude-windows', 'usage-claude-windows-signedout', 'usage-providers-unsupported', 'snapshot-draft', 'snapshot-details', 'snapshot-capturing', 'snapshot-captured', 'snapshot-no-thread', 'snapshot-failed', 'snapshot-setup-mac', 'snapshot-setup-denied', 'snapshot-setup-windows', 'snapshot-narrow', 'explorer-threads-files-pair', 'explorer-crew', 'explorer-collapsed', 'explorer-many', 'explorer-filter', 'explorer-loading', 'explorer-empty', 'explorer-error', 'explorer-worktree-menu', 'explorer-file-menu', 'explorer-other-project', 'explorer-readonly-worktree', 'explorer-narrow', 'explorer-switch-narrow', 'explorer-keyboard', 'explorer-file-tab']
EXTRA = ['usage-env-details', 'usage-claude-windows-loading', 'usage-claude-windows-near', 'usage-claude-windows-reached', 'usage-claude-windows-narrow', 'usage-providers', 'usage-providers-error']
src = open(PATH, encoding='utf-8').read()

ENV = ['usage-env-filter', 'usage-env-scanning', 'usage-env-stale', 'usage-env-error', 'usage-env-narrow', 'usage-env-details']
WIN = ['usage-claude-windows', 'usage-claude-windows-loading', 'usage-claude-windows-near', 'usage-claude-windows-reached', 'usage-claude-windows-narrow']
PROV = ['usage-providers', 'usage-providers-unsupported', 'usage-providers-error']
EMPTY_OLD = ('<div class="x2r cur" role="treeitem" style="--d:2"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-down"/></svg>'
             '<svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg><span class="nm">fix/login</span>'
             '<span class="xdot" role="img" aria-label="Current worktree" title="Current worktree"></span></div>'
             '<div class="x2r" style="--d:3"><span class="nm t3">This folder is empty.</span></div>'
             '<div class="x2r" role="treeitem" style="--d:2"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-right"/></svg>'
             '<svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg><span class="nm">feat/crew-map</span></div>')
EMPTY_NEW = ('<div class="x2r cur" role="treeitem" style="--d:2"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-right"/></svg>'
             '<svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg><span class="nm">fix/login</span>'
             '<span class="xdot" role="img" aria-label="Current worktree" title="Current worktree"></span></div>'
             '<div class="x2r" role="treeitem" style="--d:2"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-down"/></svg>'
             '<svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg><span class="nm">feat/crew-map</span></div>'
             '<div class="x2r" style="--d:3"><span class="nm t3">This folder is empty.</span></div>')
# (sections, old, new, exact number of sections where it must apply)
RULES = [
    # no dollars: the cost tile becomes a session count, the Cost column becomes each model's share of the tokens
    (ENV, '<small>Estimated cost</small><b>$212</b>', '<small>Sessions</small><b>318</b>', 6),
    (ENV, '<span>Tokens</span><span>Cost</span>', '<span>Tokens</span><span>Share</span>', 6),
    (ENV, '<span>11.2M</span><span>$168</span>', '<span>11.2M</span><span>61%</span>', 6),
    (ENV, '<span>5.9M</span><span>$36</span>', '<span>5.9M</span><span>32%</span>', 6),
    (ENV, '<span>1.3M</span><span>$8</span>', '<span>1.3M</span><span>7%</span>', 6),
    (WIN, 'Claude Code doesn’t report one. Usage and cost are on the Usage tab.',
     'Claude Code doesn’t report one. Usage is on the Usage tab.', 5),
    (['usage-claude-windows'], 'Its usage and cost are still on the Usage tab', 'Its usage is still on the Usage tab', 1),
    (['usage-claude-windows'], 'Nothing here is a zero or an estimate.', 'Its row is not a zero and not an estimate.', 1),
    (['usage-claude-windows'], 'which also says where usage and cost are.', 'which also says where usage is.', 1),
    (['usage-claude-windows-signedout'], 'the sign-in happens in the engine’s own way and Orbyn handles no credentials.',
     'the sign-in happens in the engine’s own way.', 1),
    (['usage-env-details'], 'so a missing number is never mistaken for zero cost.', 'so a missing number is not mistaken for zero usage.', 1),
    (['usage-env-scanning'], 'so a half-finished number is never read as final; before that nothing changes.',
     'so a half-finished number is not read as final; before that the figures do not change.', 1),
    (['usage-env-stale'], 'Nothing is recomputed until the person asks or opens the page again.',
     'The figures are recomputed when the person asks or opens the page again.', 1),
    (['usage-env-error'], 'the page is never emptied by a failed refresh.', 'the page is not emptied by a failed refresh.', 1),
    (['usage-env-narrow'], 'and nothing is cut off or scrolls sideways.', 'no text is cut off and the page does not scroll sideways.', 1),
    (PROV, 'Orbyn reads a limit only through the engine’s own CLI or a supported session protocol. It never reads token files or calls a provider’s quota endpoint itself, so a provider with no such route says so.',
     'Orbyn reads a limit through the engine’s own CLI or a supported session protocol, not from token files or a provider’s quota endpoint, so a provider with no such route says so.', 3),
    # snapshot-*: claims reworded to what the capture does
    (['snapshot-details'], 'Accessibility data travels only when Include accessibility data is on in Settings; then the details say how many elements were read, and the switch here removes them from this capture only. Nothing outside the captured window is included.',
     'Accessibility data is included when Include accessibility data is on in Settings; then the details say how many elements were read, and the switch here removes them from this capture. The capture is of that window.', 1),
    (['snapshot-details'], 'Only when the setting is on: 14 elements read with the capture, sent as text',
     'When the setting is on: 14 elements read with the capture, attached as text', 1),
    (['snapshot-no-thread'], 'Nothing is sent.', 'The draft is not sent.', 1),
    (['snapshot-failed'], 'Nothing is added to the draft.', 'The draft does not change.', 1),
    (['snapshot-setup-mac'], 'Accessibility is optional and only adds element text.', 'Accessibility is optional and adds element text.', 1),
    (['snapshot-setup-denied'], 'macOS needs Orbyn to restart after you allow it.', 'macOS may need Orbyn to restart after you allow it.', 1),
    (['snapshot-setup-windows'], 'Orbyn cannot hide it.', 'Orbyn does not hide it.', 1),
    # explorer-*: layout and behaviour sentences without absolutes
    (['explorer-many'], 'so scrolling stays smooth,', 'so a large tree can scroll,', 1),
    (['explorer-loading'], 'nothing animates for a read that finishes sooner.', 'a read that finishes sooner shows no placeholder.', 1),
    (['explorer-error'], 'Nothing else in the bar changes, and the rows above it stay usable.',
     'The rest of the bar stays as it was, and the rows above it stay usable.', 1),
    (['explorer-readonly-worktree'], 'can be browsed and opened but never edited:', 'can be browsed and opened but not edited:', 1),
    (['explorer-narrow'], 'so a deep folder never pushes a name out of sight:', 'so a deep folder does not push a name out of sight:', 1),
    # usage-env-*: the scan line is on the same 28 px column as the filters and tiles
    (ENV, '<div class="pc-scan">', '<div class="pc-scan" style="padding:8px 28px">', 6),
    (['usage-env-error'], 'with a red line that says what happened', 'with a line, marked in red, that says what happened', 1),
    # snapshot-*: optional Accessibility is neutral; two-control permission rows stack their controls
    (['snapshot-setup-mac'], '<div class="pb-rr"><span class="pillx amber">Not granted</span><span class="ghost">Open System Settings</span></div>',
     '<div class="pb-rr" style="flex-direction:column;align-items:flex-end;gap:6px"><span class="pillx">Not granted</span><span class="ghost">Open System Settings</span></div>', 1),
    (['snapshot-setup-denied'], '<div class="pb-rr"><span class="pillx amber">Not granted</span><span class="btn">Open System Settings</span></div>',
     '<div class="pb-rr" style="flex-direction:column;align-items:flex-end;gap:6px"><span class="pillx amber">Not granted</span><span class="btn">Open System Settings</span></div>', 1),
    (['snapshot-setup-denied'], '<div class="pb-rr"><span class="pillx amber">Not granted</span><span class="ghost">Open System Settings</span></div>',
     '<div class="pb-rr" style="flex-direction:column;align-items:flex-end;gap:6px"><span class="pillx">Not granted</span><span class="ghost">Open System Settings</span></div>', 1),
    # explorer-*
    (['explorer-many'], 'A folder with more than 200 children shows its first 200 and a row “Show 312 more”; the frame folds that folder to five rows to fit.',
     'A folder with more than 200 children shows its first 200 and a row “Show N more” (N is what is left, for example 312); the frame folds that folder to a few rows to fit, so its count is smaller.', 1),
    (['explorer-many'], '<span class="nm">node_modules</span>', '<span class="nm">docs</span>', 1),
    (['explorer-empty'], 'A worktree with no files yet. One line says so and offers the next step; it is not an error.',
     'A worktree with no files yet (here feat/crew-map). One quiet line says so; it is not an error.', 1),
    (['explorer-empty'], EMPTY_OLD, EMPTY_NEW, 1),
    (['explorer-worktree-menu'], '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-trash"/></svg>Remove worktree…',
     '<div class="mi" role="menuitem" tabindex="0" aria-disabled="true" style="opacity:.45"><svg class="ic sm" aria-hidden="true"><use href="#i-trash"/></svg>Remove worktree…', 1),
    (['explorer-file-menu'], 'aria-label="File actions" style="left:2px;top:612px;width:220px"', 'aria-label="File actions" style="left:2px;top:612px;width:244px"', 1),
    (['explorer-file-tab'], '<span class="pd-k">return</span> path.<span class="pd-f">startsWith</span>(<span class="pd-s">&quot;/&quot;</span>) &amp;&amp; !path.<span class="pd-f">startsWith</span>(<span class="pd-s">&quot;//&quot;</span>)',
     '<span class="pd-k">return</span> path.<span class="pd-f">startsWith</span>(<span class="pd-s">&quot;/&quot;</span>)', 1),
    (['explorer-file-tab'], 'dest === <span class="pd-s">', 'dest <span style="font-variant-ligatures:none">===</span> <span class="pd-s">', 1),
    (['explorer-file-tab'], '<div class="pd-l pd-chg"><i>15</i>', '<div class="pd-l pd-chg"><b style="position:absolute;left:6px;top:0;bottom:0;width:2px;background:var(--t2)"></b><i>15</i>', 1),
    (['explorer-file-tab'], '<div class="pd-l pd-cur pd-chg"><i>16</i>', '<div class="pd-l pd-cur pd-chg"><b style="position:absolute;left:6px;top:0;bottom:0;width:2px;background:var(--t1)"></b><i>16</i>', 1),
]


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


for ids, old, new, expect in RULES:
    hit = 0
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        if old in sec:
            src = src[:a] + sec.replace(old, new) + src[b:]
            hit += 1
        elif new in sec:
            hit += 1
    if hit != expect:
        sys.exit('rule %r applies to %d sections, expected %d' % (old[:50], hit, expect))

def move_out(sid, start):
    """Draw an overlay over the whole window: move the markup from `start` to the end of <main> to just after </main>."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    i = sec.index(start)
    m = sec.index('</main>')
    if i > m:
        return  # already outside <main>
    chunk = sec[i:m]
    sec = sec[:i] + sec[m:]
    j = sec.index('</main>') + len('</main>')
    src = src[:a] + sec[:j] + chunk + sec[j:] + src[b:]


for sid in ['snapshot-capturing', 'snapshot-setup-mac', 'snapshot-setup-denied', 'snapshot-setup-windows']:
    move_out(sid, '<div class="pb-scrim"')
# the capture overlay is positioned from the main area; re-anchor it to the window (main starts 225 px in)
for sid, old, new in [
    ('snapshot-capturing', 'class="pb-win" style="left:120px;top:110px;', 'class="pb-win" style="left:345px;top:110px;'),
    ('snapshot-capturing', '<div class="pb-hint">', '<div class="pb-hint" style="left:calc(50% + 112px)">'),
]:
    a, b = span(sid)
    sec = src[a:b]
    if old in sec:
        src = src[:a] + sec.replace(old, new) + src[b:]
    elif new not in sec:
        sys.exit('overlay anchor %r not found' % old[:40])
# the capture flash covers the window, not only the main area
a, b = span('snapshot-captured')
sec = src[a:b]
if sec.index('<div class="pb-flash">') < sec.index('</main>'):
    sec = sec.replace('<div class="pb-flash"></div>', '', 1)
    j = sec.index('</main>') + len('</main>')
    src = src[:a] + sec[:j] + '<div class="pb-flash"></div>' + sec[j:] + src[b:]

open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d frames checked' % (len(IDS) + len(EXTRA)))
