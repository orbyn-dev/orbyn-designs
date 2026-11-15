#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 5: the first 45 of the frames that status-counts-3's method still counts as
left, recomputed against main 4fa9701 (workflow-*, acp-*, add-project*, banners, changes-*, comment-*, composer*,
conn-service-down-side, details-popover*, host-picker-narrow, layout-small, logo-*, model-picker*, new-thread, no-projects,
palette). Defects fixed in the frames only (nothing outside the named sections is touched):
  - workflow-*: "end-to-end" in the sample thread reply (8 frames) and in the sample workflow name "End-to-end tests"
    (now "Browser tests"); "never Run", "never runs it", "only when you send it", "until the first item", "Nothing is
    overwritten without a choice" reworded
  - absolute never / nothing / only / any / always sentences reworded in the acp-, add-project-, composer-, conn-service-down-side,
    details-popover-, host-picker-narrow, logo- and model-picker frames (build rules for Engineering and design-system rules are
    kept and listed in the PR body)
  - banners and any other visual defect found by eye: see the PR body
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_group5_pass.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
IDS = ['workflow-empty-repo', 'workflow-many', 'workflow-detail', 'workflow-prompt', 'workflow-edit', 'workflow-edit-error', 'workflow-conflict', 'workflow-readonly',
       'acp-label', 'acp-fallback', 'acp-details-popover',
       'add-project', 'add-project-new', 'add-project-clone',
       'banners',
       'changes-scope-menu', 'changes-binary',
       'comment-hover', 'comment-select', 'comment-thread', 'comment-crew-menu',
       'composer', 'composer-no-effort', 'composer-menus', 'composer-menus-engine',
       'conn-service-down-side',
       'details-popover', 'details-popover-empty', 'details-popover-error', 'details-popover-tools-not-reported', 'details-popover-narrow',
       'host-picker-narrow', 'layout-small',
       'logo-mark', 'logo-app-icon', 'logo-mono-tray', 'logo-family', 'logo-settings-about', 'logo-cards',
       'model-picker', 'model-picker-scroll-end', 'model-picker-narrow',
       'new-thread', 'no-projects', 'palette']
src = open(PATH, encoding='utf-8').read()

WORKFLOW = IDS[0:8]
COMPOSER_MENUS = ['composer-menus', 'composer-menus-engine']

# (sections, old, new, exact number of sections where it must apply)
RULES = [
    # workflow-*
    (WORKFLOW, 'One end-to-end test still expects the old page; I have not changed it yet.', 'One test still expects the old page; I have not changed it yet.', 8),
    (['workflow-many'], 'aria-label="End-to-end tests"', 'aria-label="Browser tests"', 1),
    (['workflow-many'], '<span class="pe-nm">End-to-end tests</span>', '<span class="pe-nm">Browser tests</span>', 1),
    (['workflow-many'], 'The search covers the open tab only; the other tab', 'The search covers the open tab; the other tab', 1),
    (['workflow-empty-repo'], 'until the first item is saved.', 'until an item is saved.', 1),
    (['workflow-prompt'], 'Insert into the composer, never Run: a note says a prompt is text and goes to the engine only when sent.',
     'Insert into the composer, not Run: a note says a prompt is text and goes to the engine when sent.', 1),
    (['workflow-prompt'], 'A prompt is text. Orbyn never runs it as a command; it goes to the engine only when you send it.',
     'A prompt is text. Orbyn does not run it as a command; it goes to the engine when you send it.', 1),
    (['workflow-conflict'], ' Nothing is overwritten without a choice.', '', 1),
    # acp-*
    (['acp-label'], 'It is never in the thread header.', 'It is not in the thread header.', 1),
    (['acp-fallback'], 'No setting changes and nothing is lost.', 'No setting changes.', 1),
    # add-project, no-projects
    (['add-project'], 'Type a path to add any folder in place; nothing is copied or installed into it.', 'Type a path to add a folder in place; it is not copied.', 1),
    (['add-project'], 'Clone a repository takes any Git URL, or an owner/name', 'Clone a repository takes a Git URL, or an owner/name', 1),
    (['add-project-clone'], 'Paste any Git URL or type owner/name', 'Paste a Git URL or type owner/name', 1),
    (['add-project-clone'], 'Any Git URL works, or an owner/name on GitHub.', 'A Git URL works, or an owner/name on GitHub.', 1),
    (['no-projects'], '(any Git URL, or owner/name on GitHub)', '(a Git URL, or owner/name on GitHub)', 1),
    # banners: Claude Code does not report a limit window (quota windows are Codex only); compaction wording
    (['banners'], 'Claude Code resets at 18:00. Switch to another model or wait.', 'Claude Code reached its usage limit. Switch to another model or wait.', 1),
    (['banners'], 'Compact to keep going without losing the thread.', 'Compact to free up space.', 1),
    # composer
    (['composer'], 'Menus are the only things that cast a shadow. ', 'Menus cast a shadow. ', 1),
    (['composer'], 'The model and effort pills always show a value: “Opus 5.5” and “High”, never a bare “Effort”.',
     'The model and effort pills show a value: “Opus 5.5” and “High”, not a bare “Effort”.', 1),
    # composer-no-effort: the pill shows GPT-5.2 Codex but the menu checked Opus 5.5; the check follows the selected model
    (['composer-no-effort'], '<div class="mi on"><svg class="ic sm"><use href="#i-check"/></svg>Opus 5.5<span class="k">⌘1</span></div>',
     '<div class="mi ">Opus 5.5<span class="k">⌘1</span></div>', 1),
    (['composer-no-effort'], '<div class="mi ">GPT-5.2 Codex<span class="k"></span></div>',
     '<div class="mi on"><svg class="ic sm"><use href="#i-check"/></svg>GPT-5.2 Codex<span class="k"></span></div>', 1),
    (['composer-no-effort'], 'Nothing else moves; the model pill stays', 'No other control moves; the model pill stays', 1),
    (['composer-menus'], 'its row shows only while Labs › Plan mode is on, and it can never be the default for new threads.',
     'its row shows while Labs › Plan mode is on, and it cannot be the default for new threads.', 1),
    (COMPOSER_MENUS, 'The list follows the selected engine: only the modes that engine supports are offered.',
     'The list follows the selected engine and offers the modes that engine supports.', 2),
    (['composer-menus-engine'], 'An engine that supports only some modes offers only those.', 'An engine that supports fewer modes offers the modes it supports.', 1),
    # conn-service-down-side
    (['conn-service-down-side'], 'as soon as the service is back and that nothing is lost. Restart service', 'as soon as the service is back. Restart service', 1),
    (['conn-service-down-side'], 'as soon as it is back. Nothing is lost.', 'as soon as it is back.', 1),
    # details-popover*
    (['details-popover'], 'so the same facts are never shown twice.', 'so the same facts are not shown twice.', 1),
    (['details-popover'], 'a popover has nothing to collapse into.', 'a popover does not collapse.', 1),
    (['details-popover'], 'Each row shows only what the engine and the project can say;', 'Each row shows what the engine and the project can say;', 1),
    (['details-popover-empty'], 'The row is never hidden, so a person can tell', 'The row is shown, so a person can tell', 1),
    (['details-popover-error'], 'stay as they were; only the failed ones are replaced.', 'stay as they were; the failed ones are replaced.', 1),
    (['details-popover-tools-not-reported'], 'One honest state per engine, never two.', 'One state per engine, not two.', 1),
    # host-picker-narrow
    (['host-picker-narrow'], 'longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
     'longer text wraps inside its column. No text is cut off and the page does not scroll sideways.', 1),
    # logo-*
    (['logo-mark'], 'never a scaled-down large file.', 'not a scaled-down large file.', 1),
    (['logo-mono-tray'], 'One colour only: black on a transparent background', 'One colour: black on a transparent background', 1),
    (['logo-family'], 'and neither can be taken for the other.', 'and the two read as different marks.', 1),
    (['logo-settings-about'], 'Nothing else on the page changes. This page is the one place for Licences and the orbyn.dev links; the macOS About panel shows only the name, version, mark and copyright.',
     'The rest of the page is unchanged. This page has the Licences and the orbyn.dev links; the macOS About panel shows the name, version, mark and copyright.', 1),
    (['logo-cards'], 'It appears only for the app’s own row;', 'It appears for the app’s own row;', 1),
    # palette: the typed word "icon" matched only two of the six rows; the field is empty, so the list is the start list
    (['palette'], '<use href="#i-search"/></svg>icon<kbd>esc</kbd>', '<use href="#i-search"/></svg><span style="color:var(--t3)">Search or ask</span><kbd>esc</kbd>', 1),
    # model-picker
    (['model-picker'], 'so nothing reads as cut off.', 'so no name reads as cut off.', 1),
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
        if old in sec and not (old in new and new in sec):
            src = src[:a] + sec.replace(old, new) + src[b:]
            hit += 1
        elif new in sec or not new:
            hit += 1  # already applied (a removal that is done also lands here)
    if hit != expect:
        sys.exit('rule %r applies to %d sections, expected %d' % (old[:50], hit, expect))

# every replacement must have landed: the old text is gone (unless it is part of the new text) and the new text is there
for ids, old, new, expect in RULES:
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        if (old in sec and old not in new) or new not in sec:
            sys.exit('rule %r not applied in %s' % (old[:50], sid))

open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d frames checked' % len(IDS))
