#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 2 (first half): welcome-, attention-, input- and mcpaccess- frames that
status-counts-3's method still counts as left (33 frames), plus one extra frame, sync-popover-sample-later.
The other three prefixes of the group (usage-, snapshot-, explorer-; 36 frames) are open for the next pass.
Defects fixed, in the frame only (no CSS or anything outside the named sections is touched):
  - "end-to-end" in the mock chat lines of 20 frames (input-*, attention-*): the product does not claim it
  - absolute claims we cannot back: "the shell stays the only thing that runs it", "never crosses devices",
    "searching never shows one on screen", "Nothing about the paste is sent anywhere"
  - welcome-agents, welcome-agents-none: "handles no credentials" / "keeps no keys" (absolute) -> "installs nothing itself"
  - attention-badge: the box-drawn engine console keeps its right edge after the shorter line
  - attention-toast: the open thread is Working, so its sidebar row shows the spinner, not an amber dot
  - attention-narrow: the description said the buttons stack; the frame keeps them on one row
  - sync-popover-sample-later: the "Trust data" sample row removed (trust data never syncs; the Crew ledger and the
    per-device autonomy tables stay on the device)
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_group2_pass.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
IDS = ['welcome-add-project', 'welcome-add-project-added', 'welcome-history', 'welcome-history-none', 'welcome-history-importing', 'welcome-access', 'welcome-agents', 'welcome-agents-none', 'welcome-agents-checking', 'welcome-agents-narrow', 'mcpaccess-sending', 'mcpaccess-narrow', 'attention-thread', 'attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-cleared', 'attention-badge', 'attention-many', 'attention-toast', 'attention-notification', 'attention-notification-password', 'attention-narrow', 'input-single', 'input-multiline', 'input-history', 'input-history-empty', 'input-completions', 'input-completions-flag', 'input-completions-loading', 'input-completions-none', 'input-paste', 'input-narrow']
EXTRA = ['sync-popover-sample-later']
src = open(PATH, encoding='utf-8').read()

ATT = [i for i in IDS if i.startswith('attention-')]
INP = [i for i in IDS if i.startswith('input-')]
TRUST_ROW = ('<div class="ac-zone later"><b>Trust data</b><span class="t3" style="font-size:12px">Paused</span>'
             '<small>Paused for this zone</small></div>')
# (sections, old, new, exact number of sections where it must apply)
RULES = [
    (INP, 'One end-to-end test still expects the old page after sign-in.',
     'One test still expects the old page after sign-in.', 10),
    (ATT, 'Run the login end-to-end tests with Claude Code', 'Run the login tests with Claude Code', 10),
    # the engine console box is drawn with box characters: pad so the right edge still lines up
    (['attention-badge'], 'fix the login end-to-end test', 'fix the login test' + ' ' * 11, 1),
    # the open thread is Working (header says so), so its sidebar row shows the spinner, not an amber dot
    (['attention-toast'], '<div class="nav sub on"><span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span></div>',
     '<div class="nav sub on"><span class="nm">Project icon picker</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>', 1),
    (['input-single'], 'and the shell stays the only thing that runs it', 'and the shell runs it', 1),
    (['input-history'], 'it never reaches other projects and never crosses devices',
     'it stays within this project on this computer', 1),
    (['input-history'], 'so searching never shows one on screen', 'so searching does not show one on screen', 1),
    (['input-paste'], 'Nothing about the paste is sent anywhere.', 'The held paste stays in the editor until it is run.', 1),
    (['welcome-agents'], 'Orbyn installs nothing and handles no credentials; the row says what to do in the engine’s own way',
     'Orbyn installs nothing itself and signing in happens in the engine’s own way; the row says what to do', 1),
    (['welcome-agents-none'], 'Orbyn installs nothing and keeps no keys.', 'Orbyn installs nothing itself.', 1),
    (['attention-narrow'], 'and stacks Open terminal and Answer here', 'and keeps Open terminal and Answer here on one row', 1),
    (EXTRA, TRUST_ROW, '', 1),
    (EXTRA, 'Workflows, prompts and trust data are not synced yet and never appear as rows in a real state. '
     'Execution profiles stay on each device and never sync, so they are not a row here either.',
     'Workflows and prompts are not synced yet and never appear as rows in a real state. Trust data (the Crew ledger '
     'and the per-device autonomy tables) and execution profiles stay on each device and never sync, so they are not '
     'rows here either.', 1),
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
        elif new and new in sec:
            hit += 1
        elif not new and old not in sec:
            hit += 1
    if hit != expect:
        sys.exit('rule %r applies to %d sections, expected %d' % (old[:50], hit, expect))
open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d frames checked' % (len(IDS) + len(EXTRA)))
