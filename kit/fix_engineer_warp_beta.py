#!/usr/bin/env python3
"""Warp features in the beta (Engineer Designs), pass 41 (2026-11-21).

Owner ruling (2026-11-21, via the lead): W2 smart input, W3 plain English, W8 execution profiles, W9 workflows / prompts / env sets,
W10 CLI-agent attention and W7's Review and comments tab are in the beta. The code decides what exists: none of these is built yet
(orbyn-engineering origin/main 604e3f2e1: no profile store, no Library, no input editor, no waiting detection, no Review tab), so each
frame stays a design for the build and carries no label, the way the other unbuilt beta frames do (no "After the beta" pill, no
"Target design" note, no "Planned" pill). Items the ruling does not cover keep their labels (Open at launch, Send anonymous crash
reports, Crew views, the "New terminal" pill in workflow-run-result).

Changes artifacts/engineer-designs.html only, inside these sections, by exact counted substitutions:
- 11 input-*, 9 english-*, 12 attention-*: the "After the beta" pill in the title, the "Target design" note, the pills on the zsh tab (and on
  two attention-settings rows). english-shell and english-engine gain the decision line (the check is always shown); the english notes state
  the rule: the decision line, the Shell / Engine / Suggest switch and Undo.
- 9 profile-*: the Planned pills and sentences go; Hands-off becomes Cheap (Careful / Fast / Cheap); no read-only mode (none was drawn).
- 18 workflow-* + the 5 other + menus: the Library is in the beta. Saving goes to Personal (on this computer) only; Orbyn writes nothing into
  a repository (hard rule 4). The Repo tab becomes "From repo", read-only: Run, Insert and Apply work, Edit becomes Copy to Personal.
  "Insert into the terminal line" and "Apply to a terminal" are drawn (the input from W2 exists in the beta).
- 8 review-comments-*: Planned pill and sentence, and the "needs a tab the app does not have" note, go. The + menus of 5 other frames lose the
  Review and comments Planned pill and gain the Library item; 2 notes follow.
Run: python3 kit/fix_engineer_warp_beta.py. Idempotent: on an applied page every edit is checked as done, nothing is written and the file is
byte-identical. Counts are asserted; a half-applied page stops with an error. Outside the listed sections the page is byte-identical.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src0 = open(PATH, encoding='utf-8').read()
src = src0

INPUT = ['single', 'multiline', 'history', 'history-empty', 'completions', 'completions-flag', 'completions-path', 'completions-loading', 'completions-none', 'paste', 'narrow']
ENGLISH = ['shell', 'engine', 'detected', 'proposed', 'undo', 'signedout', 'offline', 'redacted', 'narrow']
ATTENTION = ['settings', 'thread', 'answer', 'answer-yesno', 'password', 'cleared', 'badge', 'many', 'toast', 'notification', 'notification-password', 'narrow']
PROFILE = ['list', 'editor', 'duplicate', 'none', 'invalid', 'in-use', 'narrow', 'picker-composer', 'picker-crew']
WORKFLOW = ['launcher', 'repo', 'personal', 'empty-repo', 'empty-personal', 'many', 'detail', 'insert', 'run', 'run-error', 'run-result', 'prompt', 'env', 'env-apply',
            'edit', 'edit-error', 'conflict', 'readonly', 'narrow']
REVIEW = ['empty', 'drafts', 'mixed', 'pr', 'narrow', 'send-confirm', 'send-confirm-message', 'sent']
MENUS = ['explorer-non-git', 'panel-launcher-menu', 'panel-launcher-crew', 'device-launcher', 'device-launcher-disabled', 'panel-tabs-narrow']

SENTINEL_SEC = 'input-single'
touched = set()
applied = already = 0
mode = None  # 'apply' or 'verify'


def span(text, sid):
    m = '<section id="%s">' % sid
    if text.count(m) != 1:
        sys.exit('section %s found %d times' % (sid, text.count(m)))
    a = text.index(m)
    return a, text.index('</section>', a) + len('</section>')


def edit(sid, old, new, n=1, marker=None):
    """Literal old -> new inside one section, n times. In verify mode the edit must be done already (old gone, new present)."""
    global src, applied, already
    a, b = span(src, sid)
    sec = src[a:b]
    c = sec.count(old)
    if mode == 'verify':
        if (c != 0 and not marker) or (new and sec.count(marker or new) < 1):
            sys.exit('%s: half-applied page: %r (old %d, new %d)' % (sid, old[:60], c, sec.count(marker or new) if new else -1))
        already += 1
        return
    if c != n:
        sys.exit('%s: %r found %d times, expected %d' % (sid, old[:70], c, n))
    src = src[:a] + sec.replace(old, new) + src[b:]
    touched.add(sid)
    applied += 1


def edre(sid, pat, repl, n=1, marker=None):
    """Regex pat -> repl inside one section, n times."""
    global src, applied, already
    a, b = span(src, sid)
    sec = src[a:b]
    c = len(re.findall(pat, sec, re.S))
    if mode == 'verify':
        if c != 0 or (marker and sec.count(marker) < 1):
            sys.exit('%s: half-applied page: regex %r (found %d)' % (sid, pat[:60], c))
        already += 1
        return
    if c != n:
        sys.exit('%s: regex %r found %d times, expected %d' % (sid, pat[:70], c, n))
    src = src[:a] + re.sub(pat, repl, sec, flags=re.S) + src[b:]
    touched.add(sid)
    applied += 1


a0, b0 = span(src, SENTINEL_SEC)
mode = 'verify' if 'After the beta' not in src[a0:b0] else 'apply'

SVG = '<svg class="ic xs" aria-hidden="true"><use href="#i-%s"/></svg>'

# ================================================================ W2 input, W3 plain English, W10 attention: labels off
H2_LABEL = '<span class="sbb-label">After the beta</span>'
TAB_PILL = '<span class="sbb-label" style="margin:0 0 0 6px;font-size:11px;color:var(--t2);border-color:var(--line2)">After the beta</span>'
NOTE_SHELL = ' <span class="sbb-note">Target design: the beta runs app-run blocks, not an interactive shell.</span>'
NOTE_TERM = ' <span class="sbb-note">Target design: the beta has no interactive terminal tabs.</span>'
for k in INPUT:
    sid = 'input-' + k
    edit(sid, H2_LABEL, '', 1)
    edit(sid, NOTE_SHELL, '', 1)
    edit(sid, TAB_PILL, '', 1)
for k in ENGLISH:
    sid = 'english-' + k
    edit(sid, H2_LABEL, '', 1)
    edit(sid, NOTE_SHELL, '', 1)
    edit(sid, TAB_PILL, '', 1)
for k in ATTENTION:
    sid = 'attention-' + k
    edit(sid, H2_LABEL, '', 1)
    if k != 'settings':
        edit(sid, NOTE_TERM, '', 1)
edit('attention-badge', TAB_PILL, '', 1)
ROW_PILL = '<span class="sbb-label" style="margin-left:6px;color:var(--t2);border-color:var(--line2)">After the beta</span>'
edit('attention-settings', ROW_PILL, '', 2)
edit('attention-settings',
     'The two terminal rows are After the beta (W10, target design: the beta has no interactive terminal tabs); Open at launch',
     'The two terminal rows are W10; Open at launch', 1)

# ---- W3: the check is always shown (decision line + switch + Undo)
NOTE_ROW = '<div class="pe-note">' + SVG % 'term' + '<span><b>Shell mode.</b> This runs in the shell as typed. Nothing is sent to Claude Code.</span></div>'
edit('english-shell', '</div></div><div class="pe-ifoot"><span class="pe-key"><b>↵</b>Run in the shell</span>',
     '</div></div>' + NOTE_ROW + '<div class="pe-ifoot"><span class="pe-key"><b>↵</b>Run in the shell</span>', 1, marker=NOTE_ROW)
NOTE_ROW2 = ('<div class="pe-note">' + SVG % 'sparkle' + '<span><b>Engine mode.</b> This goes to Claude Code as a message.</span>'
             '<span class="pe-r"><span class="t3" style="font-size:12px">Undo for 10 s after sending</span></span></div>')
a_, b_ = span(src, 'english-engine')
_sec = src[a_:b_]
_old = '<div class="pe-ifoot"><span class="pe-key"><b>↵</b>Send to Claude Code</span>'
if mode == 'apply':
    if _sec.count(_old) != 1 or _sec.count('<div class="pe-note">') != 0:
        sys.exit('english-engine: foot anchor %d, notes %d' % (_sec.count(_old), _sec.count('<div class="pe-note">')))
    src = src[:a_] + _sec.replace(_old, NOTE_ROW2 + _old) + src[b_:]
    touched.add('english-engine')
    applied += 1
else:
    if _sec.count(NOTE_ROW2) != 1:
        sys.exit('english-engine: half-applied page')
    already += 1
edit('english-shell', 'This is W3: a local check that is shown and does not send silently.',
     'This is W3: a local check that is shown and does not send silently. The decision line under the line is always there: in Shell mode it says the line runs in the shell as typed and that nothing is sent to the engine.', 1, marker='The decision line under the line is always there')
edit('english-engine', 'The terminal is not touched.',
     'The terminal is not touched. The decision line says the line goes to the engine as a message and that Undo is offered for 10 seconds after it is sent (see english-undo).', 1, marker='that Undo is offered for 10 seconds')
edit('english-detected', 'a sent prompt can be taken back (see english-undo).',
     'a sent prompt can be taken back (see english-undo). The decision line is the note under the line, and the switch above it overrides the check at any time.', 1, marker='overrides the check at any time')
edit('english-undo', 'The thread shows the sent message at once.',
     'The thread shows the sent message at once. Undo is there after every send to the engine, whether it came from Engine mode or from a confirmed suggestion.', 1, marker='Undo is there after every send')

# ================================================================ W8 profiles
OLD_LEAD = ('Execution profiles are Planned: Settings › Crew in the app is the list of Crew settings (budget, questions that can wait, review windows, digest, engine tiers; '
            'crew/settings/crew.tsx) and has no profiles, no profile editor and no Default profile. ')
for k in ['list', 'editor', 'duplicate', 'none', 'invalid', 'in-use']:
    edit('profile-' + k, OLD_LEAD, '', 1)
PILL_HDR = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
for k in ['list', 'none', 'invalid', 'in-use']:
    edit('profile-' + k, PILL_HDR, '', 1)
PILL_DLG = '<span class="st planned" style="margin-left:10px"><i class="sd"></i>Planned</span>'
edit('profile-editor', PILL_DLG, '', 1)
edit('profile-duplicate', PILL_DLG, '', 1)
edit('profile-duplicate', '<span class="st planned" style="margin-left:8px" title="Planned: the app has no execution profiles, so no code sets this default"><i class="sd"></i>Planned</span>', '', 1)
edit('profile-duplicate', ' and is Planned: the app has no execution profiles, so no code sets or reads this default.', '.', 1)
edit('profile-narrow', '<span class="st planned" style="margin-left:6px">Planned</span>', '', 1)
edit('profile-narrow', ' Profiles are Planned.', '', 1)
edit('profile-picker-composer', '<span class="st planned" style="margin-left:6px">Planned</span>', '', 1)
edit('profile-picker-composer', ' The picker and profiles are Planned.', '', 1)
# Careful / Fast / Cheap (there is no read-only mode)
edit('profile-list', 'Careful (Supervised), Fast (Auto) and Hands-off (Full access).', 'Careful (Supervised), Fast (Auto) and Cheap (Auto edits, on the Scout tier).', 1)
CHEAP_ROW_OLD = '<span><b>Hands-off</b></span><span>Claude Code</span><span>Lead</span><span>Full access</span><span>Full</span>'
CHEAP_ROW_NEW = '<span><b>Cheap</b></span><span>Claude Code</span><span>Scout</span><span>Auto edits</span><span>Off</span>'
for k in ['list', 'invalid', 'in-use']:
    edit('profile-' + k, CHEAP_ROW_OLD, CHEAP_ROW_NEW, 1)
edit('profile-none', 'Start from Hands-off', 'Start from Cheap', 1)
edit('profile-none', 'Careful, Fast and Hands-off', 'Careful, Fast and Cheap', 1)
edit('profile-narrow', '<b>Hands-off</b><small>Claude Code · Lead · Full access · Autopilot Full</small>', '<b>Cheap</b><small>Claude Code · Scout · Auto edits · Autopilot Off</small>', 1)
edit('profile-picker-composer', '<b>Hands-off</b><small>Claude Code · Lead · Full access · Autopilot Full</small>', '<b>Cheap</b><small>Claude Code · Scout · Auto edits · Autopilot Off</small>', 1)

# ================================================================ W9 Library
LIB_PILL = '<span class="st planned" style="margin-left:8px;height:20px"><i class="sd"></i>Planned</span>'
LIB_SENT = ' The Library is Planned: the beta app has no workflows, prompts or env sets yet, so the Library header carries a small Planned pill; the rest of the frame is the design.'
for k in WORKFLOW:
    sid = 'workflow-' + k
    if k == 'launcher':
        continue
    edit(sid, LIB_PILL, '', 1)
    if k in ('personal',):
        edit(sid, LIB_SENT, ' Personal is the only place Orbyn saves to: it writes nothing into a repository.', 1)
    else:
        edit(sid, LIB_SENT, '', 1)
# launcher: the menu items
edit('workflow-launcher', ' The Library is Planned: the beta app has no workflows, prompts or env sets yet, so its item in the menu carries a small Planned pill; the rest of the frame is the design.', '', 1)
edit('workflow-launcher', '<span class="k"><span class="st planned" style="margin-left:8px;height:20px"><i class="sd"></i>Planned</span></span></div>', '<span class="k"></span></div>', 1)
REV_MENU_PILL = 'Review and comments<span class="st planned" style="margin-left:auto;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span></div>'
REV_MENU_NEW = 'Review and comments<span class="k"></span></div>'
edit('workflow-launcher', REV_MENU_PILL, REV_MENU_NEW, 1)

# tabs and notes: From repo is read-only; Personal is the only place Orbyn saves
for k in ['repo', 'personal', 'empty-repo', 'empty-personal', 'many', 'narrow']:
    edre('workflow-' + k, r'>Repo · (\d+)</span>', r'>From repo · \1</span>', 1, marker='>From repo · ')
WHERE_OLD = '<code>.orbyn/</code> in orbyn-engineering on fix/login · shared through Git'
WHERE_NEW = 'Read from <code>.orbyn/</code> in orbyn-engineering on fix/login · read-only, shared through Git'
edit('workflow-repo', WHERE_OLD, WHERE_NEW, 1)
edit('workflow-empty-repo', WHERE_OLD, WHERE_NEW, 1)
edit('workflow-repo',
     'The Repo tab lists what the team keeps in <code>.orbyn/</code> in this repository: workflows (saved commands), prompts (saved text for the engine) and env sets (named variables), grouped by kind. A note under the tabs says where the files live and that Git shares them.',
     'The From repo tab lists what the team already keeps in <code>.orbyn/</code> in this repository: workflows (saved commands), prompts (saved text for the engine) and env sets (named variables), grouped by kind. A note under the tabs says where the files are read from and that they are read-only.', 1)
edit('workflow-repo', 'Orbyn writes and reads these files; committing them is up to the person.',
     'Orbyn only reads these files: it never writes, creates or commits anything in the repository. What the person saves goes to Personal, on this computer.', 1)
edit('workflow-empty-repo', '<b style="color:var(--t1);font-weight:600;font-size:13.5px">No shared items yet</b>', '<b style="color:var(--t1);font-weight:600;font-size:13.5px">No team items in this repo</b>', 1)
edit('workflow-empty-repo',
     'Workflows, prompts and env sets saved here live in <code>.orbyn/</code> and travel with the repo’s Git history, so the whole team has them.',
     'Orbyn shows the workflows, prompts and env sets your team already keeps in <code>.orbyn/</code>. It only reads them and never creates or changes anything in the repo. Save your own in Personal.', 1)
edit('workflow-empty-repo', 'New item</span>', 'New personal item</span>', 1)
edit('workflow-empty-repo',
     'An empty Repo tab says what goes here and where the files will be written, and offers New item. It does not create <code>.orbyn/</code> until an item is saved.',
     'An empty From repo tab says the repository has no team items and that Orbyn only reads there: it never creates <code>.orbyn/</code>. It offers New personal item, which saves on this computer.', 1)

# detail pages of a repo item: read-only, Copy to Personal instead of Edit
FILE_RE = r'<span>File</span>(<div class="pe-path"><code>\.orbyn/(?:workflows|prompts|env)/[a-z-]+\.(?:yml|md)</code><span class="st" style="height:20px">)Committed</span>'
FILE_NEW = r'<span>From the repo</span>\1Read-only</span>'
EDIT_RE = r'<span class="ghost">(<svg[^>]*>)<use href="#i-edit"/></svg>Edit</span>'
EDIT_NEW = r'<span class="ghost">\1<use href="#i-copy"/></svg>Copy to Personal</span>'
for k in ['detail', 'insert', 'run', 'run-error', 'run-result', 'readonly']:
    edre('workflow-' + k, FILE_RE, FILE_NEW, 1, marker='<span>From the repo</span>')
    if k == 'readonly':
        edre('workflow-readonly', r'<span class="ghost dis">(<svg[^>]*>)<use href="#i-edit"/></svg>Edit</span>', EDIT_NEW, 1, marker='Copy to Personal')
    else:
        edre('workflow-' + k, EDIT_RE, EDIT_NEW, 1, marker='Copy to Personal')
edre('workflow-prompt', r'<span>File</span>(<div class="pe-path"><code>\.orbyn/prompts/review-open-redirects\.md</code>)', r'<span>From the repo</span>\1', 1, marker='<span>From the repo</span>')
edre('workflow-prompt', EDIT_RE, EDIT_NEW, 1, marker='Copy to Personal')
edre('workflow-env', EDIT_RE, EDIT_NEW, 1, marker='Copy to Personal')
edre('workflow-env-apply', EDIT_RE, EDIT_NEW, 1, marker='Copy to Personal')

edit('workflow-detail',
     'where it runs, the file it is saved in and whether that file is committed, and the last run.',
     'where it runs, where it comes from and the last run. This one comes from the repo, so it is read-only: Orbyn reads the file and never writes it.', 1)
edit('workflow-detail', 'Edit opens the editor. More has Duplicate, Move to Personal and Delete.',
     'Copy to Personal makes a copy on this computer that can be edited. More has Copy to Personal and Copy the command. A workflow in Personal shows “Only on this computer” instead of the file and has Edit and Delete.', 1)
edit('workflow-prompt', 'the parameter table and the file.', 'the parameter table and where it comes from.', 1)
edit('workflow-prompt',
     'A repo file that has been edited but not committed says so, so a teammate knows the shared copy is different.',
     'This one is a repo file, so it is read-only; if it has been changed in the working tree but not committed, the page says so, so a teammate knows the shared copy is different. Copy to Personal makes a copy that can be edited.', 1)

# insert into the terminal line (W2's input is in the beta)
INS_ITEM = '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>Insert into the terminal line<span class="k"></span></div>'
a_, b_ = span(src, 'workflow-insert')
_sec = src[a_:b_]
_anchor = 'Insert into the composer<span class="k"></span></div>'
if mode == 'apply':
    if _sec.count(_anchor) != 1 or 'Insert into the terminal line<span' in _sec:
        sys.exit('workflow-insert: menu anchor %d' % _sec.count(_anchor))
    src = src[:a_] + _sec.replace(_anchor, _anchor + INS_ITEM) + src[b_:]
    touched.add('workflow-insert')
    applied += 1
else:
    if _sec.count(INS_ITEM) != 1:
        sys.exit('workflow-insert: half-applied page')
    already += 1
edit('workflow-insert',
     'Insert into the terminal line (it lands in the input line and waits for ↵) needs the interactive terminal and comes after the beta; the menu has the composer and Copy in the beta.',
     'Insert into the terminal line puts it in the input line and waits for ↵. The menu has the composer, the terminal line and Copy.', 1)
edit('workflow-run-result',
     'in the beta a block is a command Orbyn runs, so there is no prompt line (typed commands come after the beta)',
     'a block for a command Orbyn runs has no prompt line', 1)
edit('workflow-env', 'Plain (in the repo) is committed in .orbyn/ and shown;', 'Plain (in the repo) is read from .orbyn/ and shown;', 1)
edit('workflow-env', 'The repo file does not contain a secret’s value, just its name, so committing an env set does not carry it. Apply to a terminal… is for a shell you type in and comes after the beta; in the beta an env set is applied when a workflow runs (its Environment field).',
     'The repo file does not contain a secret’s value, just its name; each person adds the value on their own computer. Apply to a terminal… sets the variables for a shell you type in; an env set is also applied when a workflow runs (its Environment field). The set is read-only because it comes from the repo; Copy to Personal makes one that can be edited.', 1)
edit('workflow-env-apply',
     'In the beta an env set is applied when a workflow runs (its Environment field); applying one to a shell you type in comes after the beta, with the interactive terminal.',
     'An env set is also applied when a workflow runs (its Environment field); this dialog applies one to a shell you type in.', 1)
edit('workflow-env-apply', 'Applies to commands Orbyn runs. Values are not written to disk, and secrets stay hidden in blocks.',
     'Applies to the commands run in that terminal until it closes. Values are not written to disk, and secrets stay hidden in blocks.', 1)

# create or edit: always Personal, on this computer
SAVE_OLD = ('<div class="pe-fld"><span>Save to</span><span class="pe-seg"><span class="on">Repo (.orbyn/)</span><span class="">Personal</span></span>'
            '<small>Saving to the repo writes a file; committing it is up to you.</small></div>')
SAVE_NEW = ('<div class="pe-fld"><span>Saved to</span><span class="pe-sub" style="font-size:12.5px">Personal, only on this computer. Orbyn writes nothing into your repository.</span></div>')
edit('workflow-edit', SAVE_OLD, SAVE_NEW, 1)
edit('workflow-conflict', SAVE_OLD, SAVE_NEW, 1)
edit('workflow-edit',
     'declare each parameter (type, choices, default, required) and choose where to save it: the repo or this computer. Saving to the repo writes the file in <code>.orbyn/</code> and says so; Orbyn does not commit it.',
     'declare each parameter (type, choices, default, required) and save it. It always saves to Personal, on this computer, and says so; Orbyn writes nothing into a repository. An item from the repo is edited by copying it to Personal first.', 1)
edit('workflow-edit-error', 'a name that is already used in that place', 'a name that is already used in Personal', 1)
edit('workflow-edit-error', 'already exists in the repo.', 'already exists in Personal.', 1)
edit('workflow-conflict',
     'If the item’s file changes on disk while it is open in the editor (a pull, another editor), a note says so and keeps what the person typed. Reload from disk discards the edits and shows the new file; Compare shows the two side by side; Save writes the person’s version over the file after one more confirmation.',
     'If the item changes while it is open in the editor (it was saved from another Orbyn window), a note says so and keeps what the person typed. Reload discards the edits and shows the saved version; Compare shows the two side by side; Save mine replaces the saved version after one more confirmation.', 1)
edit('workflow-conflict',
     '<b>This file changed on disk</b> since you opened it, for example after a <span class="mono" style="font:11.5px var(--mono)">git pull</span>. Your edits are kept here.',
     '<b>This item changed</b> since you opened it, for example in another Orbyn window. Your edits are kept here.', 1)
edit('workflow-conflict', 'Reload from disk</span>', 'Reload</span>', 1)

# another worktree's items
edit('workflow-readonly',
     'for example to copy one. They are read-only unless the thread runs in that worktree, the same rule as the file editor: the banner says so and offers “Start a thread here”. Run and Edit are off; Insert and Copy still work. The terminal belongs to this thread’s worktree, which is why Run is off.',
     'for example to copy one to Personal. Like the repo’s own items they are read-only. The banner says whose they are and offers “Start a thread here”, which is the way to run them in that worktree. Run is off because the terminal belongs to this thread’s worktree; Insert, Copy and Copy to Personal still work.', 1)
edit('workflow-readonly',
     '<b>Read-only · not this thread’s worktree.</b> This is <code>feat/crew-map</code>. Insert and Copy work; Run and Edit are off.',
     '<b>Another worktree’s items.</b> This is <code>feat/crew-map</code>. Insert, Copy and Copy to Personal work; Run is off.', 1)

# ================================================================ W7 Review and comments
for k in ['drafts', 'mixed', 'pr', 'narrow']:
    sid = 'review-comments-' + k
    edit(sid, '<span class="st planned" style="margin-left:6px">Planned</span>', '', 1)
    edit(sid, ' The tab is Planned.', '', 1)
for k in ['send-confirm', 'send-confirm-message', 'sent']:
    edit('review-comments-' + k, ' Target: needs a Review and comments tab, which the app does not have yet.', '', 1)

# + menus of other frames: Review and comments is no longer Planned, and the Library is in the list
LIB_ITEM = '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-book"/></svg>Library<span class="k"></span></div>'
for sid in ['explorer-non-git', 'panel-launcher-menu', 'panel-launcher-crew', 'device-launcher', 'device-launcher-disabled']:
    edit(sid, REV_MENU_PILL, REV_MENU_NEW, 1)
    a_, b_ = span(src, sid)
    _sec = src[a_:b_]
    _anchor = '<use href="#i-plug"/></svg>Tools<span class="k"></span></div>'
    if mode == 'apply':
        if _sec.count(_anchor) != 1 or LIB_ITEM in _sec:
            sys.exit('%s: Tools anchor %d' % (sid, _sec.count(_anchor)))
        src = src[:a_] + _sec.replace(_anchor, _anchor + LIB_ITEM) + src[b_:]
        touched.add(sid)
        applied += 1
    else:
        if _sec.count(LIB_ITEM) != 1:
            sys.exit('%s: half-applied page' % sid)
        already += 1
edit('explorer-non-git',
     'The launcher in the app lists Changes, Browser, Activity, Side chat, Tools and Open file…; Review and comments and Crew views are Planned.',
     'The launcher lists Changes, Browser, Activity, Side chat, Review and comments, Tools, Library and Open file…; Crew views is Planned.', 1)
edit('panel-launcher-menu',
     'The app lists Changes, Browser, Activity, Side chat, Tools and Open file…; Review and comments and Crew views remain Planned and carry a small Planned pill.',
     'The list is Changes, Browser, Activity, Side chat, Review and comments, Tools, Library and Open file…; Crew views remains Planned and carries a small Planned pill.', 1)
edit('panel-tabs-narrow',
     'Changes, Browser, Activity, Side chat, Tools and Open file… (Review and comments and the Crew views are Planned)',
     'Changes, Browser, Activity, Side chat, Review and comments, Tools, Library and Open file… (the Crew views are Planned)', 1)

# ================================================================ checks
if mode == 'verify':
    print('Warp beta frames already applied: %d edits checked as done, nothing written' % already)
    sys.exit(0)

CHANGED_OK = set(['input-' + k for k in INPUT] + ['english-' + k for k in ENGLISH] + ['attention-' + k for k in ATTENTION] + ['profile-' + k for k in PROFILE]
                 + ['workflow-' + k for k in WORKFLOW] + ['review-comments-' + k for k in REVIEW] + MENUS)
assert touched <= CHANGED_OK, sorted(touched - CHANGED_OK)

# bytes outside the touched sections identical
SEC_RE = re.compile(r'<section id="([^"]+)">.*?</section>', re.S)
parts0 = SEC_RE.split(src0)
parts1 = SEC_RE.split(src)
assert len(parts0) == len(parts1), 'section count changed'
for i in range(0, len(parts0), 2):
    assert parts0[i] == parts1[i], 'bytes outside sections changed'
for i in range(1, len(parts0), 2):
    assert parts0[i] == parts1[i], 'section id changed'
changed = {m0.group(1) for m0, m1 in zip(SEC_RE.finditer(src0), SEC_RE.finditer(src)) if m0.group(0) != m1.group(0)}
assert changed == touched, (sorted(changed ^ touched))


class _Depth(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.d = 0
        self.low = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'div':
            self.d += 1

    def handle_endtag(self, tag):
        if tag == 'div':
            self.d -= 1
            self.low = min(self.low, self.d)


for sid in sorted(touched):
    a, b = span(src, sid)
    p = _Depth()
    p.feed(src[a:b])
    assert (p.d, p.low) == (0, 0), (sid, p.d, p.low)

# no label left on the frames of the ruling (other than the ones the ruling does not cover)
for sid in sorted(touched):
    a, b = span(src, sid)
    sec = src[a:b]
    assert 'Target design: the beta' not in sec, sid
    if sid.startswith(('input-', 'english-', 'attention-')):
        assert sec.count('After the beta') == 0, sid
    if sid.startswith(('profile-', 'workflow-', 'review-comments-')) and sid not in MENUS:
        assert 'Hands-off' not in sec and 'Saving to the repo' not in sec and 'writes the file' not in sec, sid

open(PATH, 'w', encoding='utf-8').write(src)
print('applied %d edits in %d sections; bytes outside those sections unchanged' % (applied, len(touched)))
