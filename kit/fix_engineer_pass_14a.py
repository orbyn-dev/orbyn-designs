#!/usr/bin/env python3
"""Engineer pass 14a (2026-11-18): by-eye pass over the next 40 frames of the worst-first ranking (rank-engineer-10), Light, Dark and Dim.
Compared with the real app (read only, orbyn-engineering origin/main 634a9a80: FileView.tsx, ChangedFiles.tsx, DiffPatch.tsx, DetailsPopover.tsx, DetailsRows.tsx, ...).

@@ITEMS@@

Idempotent: python3 kit/fix_engineer_pass_14a.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}
PLANNED = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
PLANNED_PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'
GHOST = '<span class="ghost" style="height:24px;padding:0 9px">%s</span>'


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new, count=1):
    """Exact replacement, asserted. Text that is already new is left alone; text that is neither old nor new stops the run."""
    if new and new in sec:
        return sec
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copy of %r, found %d' % (count, old[:60], sec.count(old)))
        return sec.replace(old, new)
    if new == '':
        return sec
    sys.exit('neither old nor new text found: %r' % old[:80])


# ---------------------------------------------------------------- A changes-binary: no sizes
def binary(sec):
    sec = rep(sec, '<span class="nm">assets/logo.png</span><span class="num">214 KB → 236 KB</span></div></div><div class="fh2">',
              '<span class="nm">assets/logo.png</span><span class="num"></span></div></div><div class="fh2">')
    sec = rep(sec, '<span class="nm">assets/logo.png</span><span class="num">214 KB → 236 KB</span><span class="icb"',
              '<span class="nm">assets/logo.png</span><span class="icb"')
    sec = rep(sec, 'A binary file shows its size before and after instead of lines, with Open to preview it when the type is known (images, PDFs).',
              'A binary file has no lines to count and its sizes are not reported, so its row and header end at the name. The file shows “Binary file changed.” with Open, which opens it in a tab.')
    return sec


edit('A binary file shows no sizes (FileView.tsx, ChangedFiles.tsx)', 'changes-binary', binary)

# ---------------------------------------------------------------- B changes-staged: Planned
def staged(sec):
    sec = rep(sec, 'In the Working tree scope the file list is grouped into Staged and Unstaged, each with its count.',
              'Planned, not in the app today: the Changes list is one list and has no Staged or Unstaged groups. The design: in the Working tree scope the file list is grouped into Staged and Unstaged, each with its count.')
    sec = rep(sec, 'color:var(--t3)">Staged · 1</div>', 'color:var(--t3)">Staged · 1' + PLANNED_PILL.replace('class="st planned"', 'class="st planned" style="margin-left:6px"') + '</div>')
    sec = rep(sec, 'color:var(--t3)">Unstaged · 1</div>', 'color:var(--t3)">Unstaged · 1' + PLANNED_PILL.replace('class="st planned"', 'class="st planned" style="margin-left:6px"') + '</div>')
    return sec


edit('B changes-staged description says Planned', 'changes-staged', staged)

# ---------------------------------------------------------------- C a review comment sits under a line of the new side
# DiffPatch.tsx: a comment can be made only on a line with a new number (a removed line numbers on the old side) and its chip is drawn under the row whose
# new number ends the comment. The frames drew the chip under the removed line 15; the text is about inside(), the added line 16. A comment that is not sent
# yet also has Remove comment (the sent one has none).
CHIP_ROW = ('<div class="l del"><i>15</i><b>−</b><code>  return &quot;/home&quot;</code></div>')
ADD15 = '<div class="l add"><i>15</i><b>+</b><code>  const next = req.query.next</code></div>'
ADD16 = '<div class="l add"><i>16</i><b>+</b><code>  return inside(next) ? next : &quot;/&quot;</code></div>'


def move_chip(sec, add_remove):
    a = sec.index('<div class="cmt2">')
    b = sec.index(ADD15)
    if a < sec.index(ADD16):  # chip still above the added lines
        chip = sec[a:b]
        if add_remove:
            chip = chip[:-len('</div>')] + '<div class="row">' + GHOST % 'Remove comment' + '</div></div>'
        sec = sec[:a] + sec[b:]
        sec = sec.replace(ADD16, ADD16 + chip, 1)
    return sec


edit('C comment chip under the added line it is about (DiffPatch.tsx)', 'comment-pending', lambda s: move_chip(s, True))
edit('C comment chip under the added line it is about (DiffPatch.tsx)', 'comment-thread', lambda s: move_chip(s, False))

# ---------------------------------------------------------------- D details-popover-error: the rows that did not fail stay
# DetailsPopover.tsx: read() replaces only the rows that load changes, servers and scripts; Pull requests, Automations, Tools, Limits and Open in an outside editor
# are drawn as always.
def details_error(sec):
    donor = src[span('details-popover')[0]:span('details-popover')[1]]
    start = donor.index('<div class="drow" role="button" tabindex="0" aria-label="Pull requests">')
    block = donor[start:donor.index('</div></div></main>', start)]
    for label in ('Local servers', 'Scripts'):  # the rows that read the failed data
        a = block.index('<div class="drow" role="button" tabindex="0" aria-label="%s">' % label)
        block = block[:a] + block[block.index('<div class="drow', a + 10):]
    return rep(sec, 'Try again</span></div></div></div></main>', 'Try again</span></div>' + block + '</div></div></main>')


edit('D details-popover-error keeps the rows that did not fail', 'details-popover-error', details_error)

# ---------------------------------------------------------------- E s-appearance: Reset to default only once a font is set
# Appearance.tsx FontRow: the Reset to default button is drawn only when value !== "".
def appearance(sec):
    sec = rep(sec, '<span class="tin ph" style="width:200px">Any installed font</span><span class="ghost sm">Reset to default</span></div>',
              '<span class="tin ph" style="width:200px">Any installed font</span></div>')
    sec = rep(sec, 'an empty field shows the placeholder and Reset to default returns to the app font.',
              'an empty field shows the placeholder and no button; once a font is set, Reset to default returns to the app font.')
    return sec


edit('E s-appearance: no Reset on an empty font field (Appearance.tsx FontRow)', 's-appearance', appearance)

# ---------------------------------------------------------------- F s-chat: no scope line
# SettingsPage.tsx draws the "Applies to this computer" line only for General and Maintenance (and the project/device sentence for the sections in SCOPE_LINE_SECTIONS);
# Chat has none.
SCOPE_LINE = '<div class="scope"><svg class="ic sm"><use href="#i-info"/></svg>Applies to this computer</div>'
edit('F s-chat: no "Applies to this computer" line (SettingsPage.tsx)', 's-chat', lambda sec: rep(sec, SCOPE_LINE, ''))

# ---------------------------------------------------------------- G s-diffs: three rows the app does not have are Planned
# DiffsSection.tsx draws Diff view, Ignore whitespace changes, Merge method (Ask, Merge, Squash, Rebase), Open pull request links here, Remove agent credits on merge
# and the Review guide rows. There is no word-level highlight switch, no pull request title and body setting, and no delete-the-branch setting (it is an option of
# one merge, in the merge dialog).
def diffs(sec):
    for title in ('Word-level highlights', 'Pull request title and body', 'Delete the branch after merge'):
        sec = rep(sec, '<b>%s</b>' % title, '<b>%s%s</b>' % (title, PLANNED))
    sec = rep(sec, 'The bar under the title says which project and which device these settings apply to.',
              'The bar under the title says which project and which device these settings apply to. In the app today this page has Diff view, Ignore whitespace changes, Merge method (Ask, Merge, Squash or Rebase), '
              'Open pull request links here, Remove agent credits on merge and the Review guide rows. The three rows marked Planned are drawn for what is meant to come: '
              'there is no word-level highlight switch, no setting for who writes the pull request title and body, and no delete-the-branch default (that is an option of a single merge).')
    return sec


edit('G s-diffs: Word-level highlights, PR title and body and Delete the branch are Planned (DiffsSection.tsx)', 's-diffs', diffs)

# ---------------------------------------------------------------- H s-labs: the three rows above Sidebar are Planned
# LabsSection.tsx has only Sidebar (Multiline rows) and Legacy (Plan mode, Context window indicator).
def labs(sec):
    for title in ('Agent cursor in the browser', 'Voice input', 'MCP apps in threads'):
        sec = rep(sec, '<b>%s</b>' % title, '<b>%s%s</b>' % (title, PLANNED))
    sec = rep(sec, 'Multiline rows, Plan mode and Context window indicator are sidebar and legacy options.',
              'In the app today Labs has three switches: Multiline rows (Sidebar), Plan mode and Context window indicator (Legacy). Agent cursor in the browser, Voice input and MCP apps in threads are Planned.')
    return sec


edit('H s-labs: Agent cursor, Voice input and MCP apps rows are Planned (LabsSection.tsx)', 's-labs', labs)

# ---------------------------------------------------------------- I s-threads follows Threads.tsx
# The row is "Settle idle threads" ("Move a thread out of the way after it has been idle", choices Never, After 1, 3, 7, 30 days), the naming row reads "From the first
# message", and there is no sidebar sort setting and no thread-costs switch (the order comes from the Layout choice in Appearance).
def threads(sec):
    sec = rep(sec, '<small>From the opening message</small>', '<small>From the first message</small>')
    sec = rep(sec, '<b>Archive threads after</b><small>Done and untouched</small></div><span class="sel">30 days<',
              '<b>Settle idle threads</b><small>Move a thread out of the way after it has been idle</small></div><span class="sel">After 30 days<')
    sec = rep(sec, '<b>Sort the sidebar</b>', '<b>Sort the sidebar%s</b>' % PLANNED)
    sec = rep(sec, '<b>Show thread costs in the sidebar</b>', '<b>Show thread costs in the sidebar%s</b>' % PLANNED)
    sec = rep(sec, 'Naming, archiving and how long threads stay.',
              'Naming, settling and how long threads stay. Sort the sidebar and Show thread costs in the sidebar are Planned: the app has no such settings today (the sidebar order follows the Layout choice in Appearance).')
    return sec


edit('I s-threads: Settle idle threads, first message, Planned sort and costs (Threads.tsx)', 's-threads', threads)

# @@MORE@@

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-70s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) <= 6 else ''))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
print('ALL', ' '.join(changed_all))
