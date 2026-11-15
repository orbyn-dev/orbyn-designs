#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 8: the 26 frames PR #259 left open (input-*, attention-*, explorer-default,
explorer-conflict-states, explorer-threads-files-pair), plus the Products Research rulings on `plan`, `subagents` and the
failed marker.
Compared with the real app (orbyn-dev/orbyn-engineering origin/main f0d5b80e, read only: web/src/features/workspace/explorer/*,
web/src/styles/explorer.css, web/src/features/thread/composer/ComposerBar.tsx, web/src/styles/model-picker.css,
web/src/features/workspace/sidebar/SidebarChrome.tsx, web/src/features/settings/sections/GeneralSection.tsx).
  - plan: the Plan ready bar is neutral (no amber bar); the header status, the thread row dot and the project count that
    were amber for Plan ready are neutral (the code's amber follows an approval or a limit)
  - subagents: while a turn runs the code disables the model, effort and access controls (opacity .6): drawn dimmed
  - failed marker: the phone thread list's "failed" word is red like the x beside it (head rule `.thr .m.fail`); the phone
    action sheet's "Failed" is red (`.fail` instead of the muted `.t4`)
  - the 26 frames: claims checked, no text or label edit was needed (see the pull request)
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_group8_pass.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()


def span(sid):
    m = re.search(r'<section id="%s"[^>]*>.*?</section>' % re.escape(sid), src, re.S)
    if not m:
        sys.exit('missing section ' + sid)
    return m.start(), m.end()


def edit(sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]


def sub1(sec, old, new, what=''):
    """Replace one exact string; a second run finds the new text and skips."""
    if new in sec:
        return sec
    if sec.count(old) != 1:
        sys.exit('expected exactly one %r in section (%s), found %d' % (old[:70], what, sec.count(old)))
    return sec.replace(old, new)


# ---- head: a failed word in the phone thread list is red (`.thr .m` is more specific than `.fail`)
OLD_CSS = '.thr .m.amber{color:var(--amber-text)}'
NEW_CSS = OLD_CSS + '\n.thr .m.fail{color:var(--red)}'
if NEW_CSS not in src:
    if src.count(OLD_CSS) != 1:
        sys.exit('head rule not found once')
    src = src.replace(OLD_CSS, NEW_CSS)


def phone(sec):
    return sub1(sec, '<span class="m">failed</span>', '<span class="m fail">failed</span>', 'phone failed')


def phone_sheet(sec):
    return sub1(sec, '<span class="t4">Failed</span>', '<span class="fail">Failed</span>', 'sheet Failed')


def plan(sec):
    sec = sub1(sec, '<span class="status" style="color:var(--amber-text)"><span class="dot amber"></span>Plan ready</span>',
               '<span class="status">Plan ready</span>', 'plan status')
    sec = sub1(sec, 'orbyn-engineering<span class="n amber">1</span><span class="pa"', 'orbyn-engineering<span class="pa"', 'plan count')
    sec = sub1(sec, '<span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span>',
               '<span class="nm">Project icon picker</span><span class="n">2m</span>', 'plan row')
    sec = sub1(sec, 'border:1px solid var(--amber-line);border-radius:12px;background:var(--amber-bg);font-size:13px;flex:none"><b style="font-weight:500;color:var(--amber-text)">Plan ready</b>',
               'border:1px solid var(--line2);border-radius:12px;background:var(--main);font-size:13px;flex:none"><b style="font-weight:500">Plan ready</b>', 'plan bar')
    sec = sub1(sec, 'Suggest changes puts the cursor in the composer to reply.</p>',
               'Suggest changes puts the cursor in the composer to reply. The bar and the thread marks are neutral, as the app draws them.</p>', 'plan p')
    return sec


def subagents(sec):
    old = ('<span class="pick">Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span><span class="pick"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span>'
           '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>')
    new = old.replace('<span class="pick">', '<span class="pick" style="opacity:.6">').replace('<span class="pick"><svg', '<span class="pick" style="opacity:.6"><svg')
    sec = sub1(sec, old, new, 'subagents picks')
    sec = sub1(sec, 'The key hint under the field is Planned.</p>',
               'While the turn runs the model, effort and access controls are dimmed, as the app disables them. The key hint under the field is Planned.</p>', 'subagents p')
    return sec


edit('phone', phone)
edit('tc-phone-sheet', phone_sheet)
edit('plan', plan)
edit('subagents', subagents)


# ---------------------------------------------------------------------------------------------------------------
# By-eye defects in the 26 frames (each opened full in Light, Dark and Dim before the edit)
COUNT_OLD = '<span class="nm">orbyn-engineering</span><span class="n amber">1</span>'
COUNT_NEW = '<span class="nm">orbyn-engineering</span><span class="n amber">2</span>'
PLANNED = '<span class="st planned" style="margin-left:6px">Planned</span>'
AFTER = '<span class="sbb-label">After the beta</span>'
BADGE = '<i class="pe-badge"></i>'


def two_waiting(sec):
    """Two thread rows carry the amber Needs you dot, so the project's Needs you count says 2, not 1."""
    return sub1(sec, COUNT_OLD, COUNT_NEW, 'needs-you count')


def input_multiline(sec):
    # the commit text was cut with an ellipsis in the editor lines
    sec = sub1(sec, '<span class="pe-st">"Keep next inside the app</span>', '<span class="pe-st">"Fix next redirect</span>', 'multiline l1')
    sec = sub1(sec, '<span class="pe-st">so <span class="pe-sl">//evil.com goes to / and</span> paths inside still work</span>',
               '<span class="pe-st">so <span class="pe-sl">//evil.com goes to /</span></span>', 'multiline l2')
    return sec


def input_flag(sec):
    # the line already holds -m, so its long form is left out (as the text says), and only "--" is typed
    return sub1(sec, '<span class="pe-n"><span class="pe-hit">--m</span>essage</span><span class="pe-d">-m  Use the given message</span>',
                '<span class="pe-n"><span class="pe-hit">--</span>verbose</span><span class="pe-d">-v  Show the diff in the message editor</span>', 'flag row')


def input_none(sec):
    sec = sub1(sec, '<small>↵ still runs the line as typed. Your line stays as typed.</small>', '<small>↵ still runs the line as typed.</small>', 'none small')
    sec = sub1(sec, 'The editor does not replace what was typed with a guess, and it opens a list for a word it does not know when ⇥ is pressed.',
               'The editor does not replace what was typed with a guess; ⇥ on a word it does not know opens this one-row list.', 'none p')
    return sec


def input_narrow(sec):
    sec = sub1(sec, 'the Shell / Ask engine switch keeps its icons', 'the Shell / Engine / Suggest switch keeps its icons', 'narrow p')
    sec = sub1(sec, '<div class="pe-pop" role="listbox" style="width:300px">', '<div class="pe-pop" role="listbox" style="width:calc(100% - 24px)">', 'narrow pop')
    old = ('<span class="on" role="radio" aria-checked="true" aria-label="Shell" title="Shell"><svg class="ic xs" aria-hidden="true"><use href="#i-term"/></svg></span>'
           '<span class="" role="radio" aria-checked="false" aria-label="Ask engine" title="Ask engine"><svg class="ic xs" aria-hidden="true"><use href="#i-sparkle"/></svg></span>')
    new = ('<span class="" role="radio" aria-checked="false" aria-label="Shell" title="Shell"><svg class="ic xs" aria-hidden="true"><use href="#i-term"/></svg></span>'
           '<span class="" role="radio" aria-checked="false" aria-label="Engine" title="Engine"><svg class="ic xs" aria-hidden="true"><use href="#i-sparkle"/></svg></span>'
           '<span class="on" role="radio" aria-checked="true" aria-label="Suggest" title="Suggest"><svg class="ic xs" aria-hidden="true"><use href="#i-info"/></svg></span>')
    return sub1(sec, old, new, 'narrow switch')


def attention_settings(sec):
    sec = sub1(sec, '<b>Open at launch</b>', '<b>Open at launch' + PLANNED + '</b>', 'settings launch')
    sec = sub1(sec, '<b>Send anonymous crash reports</b>', '<b>Send anonymous crash reports' + PLANNED + '</b>', 'settings crash')
    # inside the window the label takes the window's own tokens (the page token is dark on a dark window)
    tag = '<span class="sbb-label" style="margin-left:6px;color:var(--t2);border-color:var(--line2)">After the beta</span>'
    sec = sub1(sec, '<b>Terminal agents waiting for you</b>', '<b>Terminal agents waiting for you' + tag + '</b>', 'settings row 1')
    sec = sub1(sec, '<b>Quiet time before it counts as waiting</b>', '<b>Quiet time before it counts as waiting' + tag + '</b>', 'settings row 2')
    sec = sub1(sec, 'the other rows are in the app.</p>',
               'Open at launch and Send anonymous crash reports are Planned (the app has neither row today); the other rows are in the app.</p>', 'settings p')
    return sec


def attention_badge(sec):
    # the text says the header button carries the dot while the drawer is closed; here the drawer is open
    sec = two_waiting(sec)
    return sub1(sec, '<span class="icb" role="button" aria-label="Terminal" title="Terminal: waiting for you" style="position:relative"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>' + BADGE + '</span>',
                '<span class="icb" role="button" aria-label="Terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg></span>', 'badge header dot')


def attention_many(sec):
    sec = two_waiting(sec)
    return sub1(sec, '<small>Overwrite auth/redirect.ts with the new version? (y/N)</small>', '<small>Overwrite auth/redirect.ts? (y/N)</small>', 'many q')


def attention_narrow(sec):
    # the text says the marks are the same: the terminal button carries the amber dot
    return sub1(sec, '<span class="icb" role="button" aria-label="Terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg></span>',
                '<span class="icb" role="button" aria-label="Terminal" title="Terminal: waiting for you" style="position:relative"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>' + BADGE + '</span>', 'narrow dot')


def explorer_default(sec):
    sec = sub1(sec, 'U untracked; a folder with changes shows no letter.', 'U untracked, ! conflicted; a folder with changes shows no letter.', 'explorer letters')
    return sub1(sec, 'the file menu opens it in your favourite editor.',
                'the file menu also has Open in an outside editor (when one is installed), Add to this thread, Copy path and Copy relative path.', 'explorer menu')


def explorer_conflict(sec):
    return sub1(sec, 'amber is Needs you and red is failed, and no answer is waiting on the person (see Changes: conflict).',
                'amber is Needs you and red is failed, and a conflict is not a Needs you item (see Changes: conflict).', 'conflict p')


for sid in ('attention-thread', 'attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-notification', 'attention-notification-password'):
    edit(sid, two_waiting)
edit('attention-badge', attention_badge)
edit('attention-many', attention_many)
edit('attention-narrow', attention_narrow)
edit('attention-settings', attention_settings)
edit('input-multiline', input_multiline)
edit('input-completions-flag', input_flag)
edit('input-completions-none', input_none)
edit('input-narrow', input_narrow)
edit('explorer-default', explorer_default)
edit('explorer-conflict-states', explorer_conflict)

open(PATH, 'w', encoding='utf-8').write(src)
