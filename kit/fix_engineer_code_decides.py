#!/usr/bin/env python3
"""Engineer Designs: six rulings where THE CODE DECIDES. Compared with the real app (orbyn-dev/orbyn-engineering origin/main
0e88cdad, read only: web/src/features/workspace/sidebar/SidebarChrome.tsx, features/thread/composer/{ComposerField,ComposerBar,
Composer}.tsx, features/thread/SideChatPanel.tsx, features/platform/PhoneView.tsx, features/pulls/{list,detail,model}/*,
features/pulls/pulls.css, features/settings/sections/GeneralSection.tsx, styles/model-picker.css). Only <section> frames change.

  1. Pull requests row of the left bar: the code's NavRow draws a label and an icon, no count (SidebarChrome.tsx). The "2"
     badge is removed in every frame; the four pr-list frames that described a count say the row has none.
  2. Placeholders. The thread composer, the side chat composer (Composer side) and the new-thread draft all use
     ComposerField's "Ask anything. @ files, $ skills, / commands" (a pending approval and a down service have their own
     text). "Reply" exists only in the paired phone's sample (PhoneView.tsx, frame `phone`) and in a review thread
     (PullConversation.tsx): kept there. "Write a message", "Ask on the side", "Reply" elsewhere become the code's text.
     The side chat's empty intro and the Snap Shot sentence have no code: Planned pills.
  2b. A pending approval in the thread: the composer reads "Type a reply to decline with feedback" (Claude engines,
     decline_feedback true) or "Send a message to decline and redirect the agent" (ComposerField.tsx pendingHere).
  4. Amber outside Needs you. The code uses the warning token for: a review asked of you (pull-mine act), Changes on your own
     pull request (pull-rword act, banner warn only when own), Needs you. The Review gate, its log and the audit findings are
     not in the code: neutral. A pill that the code draws in chip ink (the phone row's Changes requested) is neutral.
  5. s-general, s-search and settings-account-gate-off: Open at launch and Send anonymous crash reports are not in
     GeneralSection.tsx: Planned pills on those two elements.
  6. While a turn runs (thread.active_run !== null) ComposerBar passes disabled={busy} to the model, effort, access and Plan
     controls; .composer-control:disabled is opacity .6. Every composer of a thread that has an active run (header Working,
     Needs you, Waiting for you or on you; or a Stop button in the composer) draws its picks at .6. A side chat composer
     follows its own thread: only a Stop button in it dims it.
  7. Changes scope button: the scope menu is Changes, Uncommitted, Latest turn, Turn, Commits (orbyn-code
     DiffPanel.tsx; the base pair main origin/main is the Changes scope): Branch and Thread become Changes in the four
     frames that still drew them.
  8. ACP registry (AcpRegistry.tsx): field "Search the registry", button "Install"; Qwen Code is in no code or mock
     data and is removed (example-agent stays: the frame says it is an example).
Idempotent: an edit that is already applied is skipped. From the repository root:
  python3 kit/fix_engineer_code_decides.py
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


def sub1(sec, old, new, what='', n=1):
    """Replace old by new (n times). A second run skips: old is gone, or new contains old and is already there."""
    if old in new and new in sec:
        return sec
    if old not in sec:
        if new in sec:
            return sec
        sys.exit('%r not found (%s)' % (old[:80], what))
    if sec.count(old) != n:
        sys.exit('expected %d x %r in section (%s), found %d' % (n, old[:80], what, sec.count(old)))
    return sec.replace(old, new)


def sub_opt(sec, old, new, what='', n=1):
    """Like sub1, but old being gone is fine (a later step may have changed new again); the final checks catch leftovers."""
    if old not in sec:
        return sec
    return sub1(sec, old, new, what, n)


def section_ids():
    return re.findall(r'<section id="([^"]+)"', src)


PLANNED = '<span class="st planned" style="margin-left:6px">Planned</span>'
DEFAULT = 'Ask anything. @ files, $ skills, / commands'

# ------------------------------------------------------------------ 1. Pull requests count
PR_COUNT = re.compile(r'(<div class="nav[^"]*">(?:<svg class="ic"[^>]*><use href="#i-pr"/></svg>)Pull requests)'
                      r'<span class="?n"?>2</span>(</div>)')
n_pr = 0
for sid in section_ids():
    a, b = span(sid)
    sec = src[a:b]
    new, k = PR_COUNT.subn(lambda m: m.group(1) + m.group(2), sec)
    if k:
        n_pr += k
        src = src[:a] + new + src[b:]

COUNT_SENT = 'The Pull requests count in the left bar is the number of open pull requests that need you; it is hidden when there are none or when there is no data.'
COUNT_NEW = 'The Pull requests row in the left bar has no count: the app draws the label and the icon only.'
for sid in ('pr-list-none', 'pr-tb-default', 'pr-list-signedout'):
    edit(sid, lambda s: sub1(s, COUNT_SENT, COUNT_NEW, sid))
edit('pr-list-no-review-data', lambda s: sub1(
    s, 'The Pull requests count in the left bar is hidden here: without review data the app cannot tell which pull requests need you.',
    'The Pull requests row in the left bar has no count here or anywhere: the app draws the label and the icon only.', 'no review data'))

# ------------------------------------------------------------------ 2. placeholders
PH = '<span class="phd">%s</span>'
for sid in ('shell-reading', 'thread-details-reading', 't-gate'):      # a thread composer on the desktop
    edit(sid, lambda s: sub_opt(s, PH % 'Reply', PH % DEFAULT, sid))
for sid in ('tc-phone-list', 'tc-phone-sheet', 'tc-phone-needs-you'):   # the thread on a phone: the same composer, two sets of picks
    edit(sid, lambda s: sub_opt(s, PH % 'Reply', PH % DEFAULT, sid, n=2))
edit('x-phone-stream', lambda s: sub_opt(sub_opt(s, PH % 'Reply', PH % DEFAULT, 'x-phone-stream reply'),
                                      PH % 'Write a message', PH % DEFAULT, 'x-phone-stream write'))
edit('x-chat-offline', lambda s: sub_opt(s, PH % 'Write a message', PH % DEFAULT, 'x-chat-offline'))
for sid in ('tc-side-chat', 'tc-side-needs-you', 'x-side-streaming', 'x-side-error', 'x-side-empty'):
    edit(sid, lambda s: sub_opt(s, PH % 'Ask on the side', PH % DEFAULT, sid))
# the side chat's empty intro and the Snap Shot sentence are not in the code
edit('x-side-empty', lambda s: sub1(
    s, 'color:var(--t1)">Ask on the side</b>',
    'color:var(--t1)">Ask on the side<span class="st planned" style="margin-left:8px;vertical-align:middle">Planned</span></b>', 'side empty intro'))
edit('snapshot-no-thread', lambda s: sub1(
    s, '<span>Ask anything. A captured window is waiting in the draft.</span>',
    '<span>Ask anything. A captured window is waiting in the draft.<span class="st planned" style="margin-left:8px;vertical-align:middle">Planned</span></span>',
    'snapshot sentence'))

def block_end(sec, i):
    depth = 0
    for t in re.finditer(r'<(/?)div\b[^>]*>', sec[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return i + t.end()
    sys.exit('unbalanced div')


# 2b. A pending approval in the thread changes the composer's text (ComposerField: pendingHere.length > 0): a Claude engine
#     (decline_feedback true) reads "Type a reply to decline with feedback", the others "Send a message to decline and
#     redirect the agent". Every composer drawn under a pending approval (Deny in its own region: the thread or the side
#     panel) takes it; the phone frame tc-phone-needs-you draws the approval as a sheet below, so both its composers do.
PEND_CLAUDE = 'Type a reply to decline with feedback'
PEND_OTHER = 'Send a message to decline and redirect the agent'
PHD_DEFAULT = '<span class="phd">%s</span>' % DEFAULT


def pending_composers(sec, sid):
    out, pos, k = [], 0, 0
    for m in re.finditer(r'<div class="ecomp[^"]*"[^>]*>', sec):
        if m.start() < pos:
            continue
        e = block_end(sec, m.start())
        block = sec[m.start():e]
        aside = sec.rfind('<aside class="panel"', 0, m.start()) > sec.rfind('</aside>', 0, m.start())
        region = sec.rfind('<aside class="panel"', 0, m.start()) if aside else 0
        pending = '>Deny<' in sec[region:m.start()] or sid == 'tc-phone-needs-you'
        if pending and PHD_DEFAULT in block:
            other = re.search(r'class="pick"[^>]*>(?!Opus)[A-Z]', block) and not re.search(r'class="pick"[^>]*>(?:High|Supervised)', block)
            text = PEND_OTHER if other else PEND_CLAUDE  # a block with no pick (the phone) is the same Opus thread
            block = block.replace(PHD_DEFAULT, '<span class="phd">%s</span>' % text)
            k += 1
        out.append(sec[pos:m.start()] + block)
        pos = e
    out.append(sec[pos:])
    return ''.join(out), k


pending_ids = []
for sid in section_ids():
    a, b = span(sid)
    sec = src[a:b]
    new, k = pending_composers(sec, sid)
    if k:
        pending_ids.append(sid)
        src = src[:a] + new + src[b:]

# ------------------------------------------------------------------ 4. amber only where the code uses the warning token
ST_WARN = re.compile(r'<span class="st warn">')


def neutral_st(sec, words):
    for w in words:
        sec = sub1(sec, '<span class="st warn"><i class="sd"></i>%s</span>' % w, '<span class="st"><i class="sd"></i>%s</span>' % w, w)
    return sec


def t_gate(sec):
    sec = neutral_st(sec, ['Changes requested'])
    return sub1(sec, '<div class="step" style="color:var(--amber-text)">', '<div class="step">', 't-gate step')


edit('t-gate', t_gate)
edit('t-gate-log', lambda s: neutral_st(s, ['Blocked']))
edit('t-audit', lambda s: sub1(s, '<span class="st warn"><i class="sd"></i>Open</span>', '<span class="st"><i class="sd"></i>Open</span>', 't-audit Open', n=3))


def x_gate_selected(sec):
    sec = sub1(sec, '<span class="pillx amber">', '<span class="pillx">', 'gate pill')
    return sub1(sec, 'High severity needs a decision, so it is amber.',
                'The gate is not in the app, so its states take no colour: amber is only for Needs you.', 'gate p')


edit('x-gate-selected', x_gate_selected)
edit('pr-phone-list', lambda s: sub1(
    sub1(s, '<span class="pillx amber" style="margin-left:6px">Changes requested</span>', '<span class="pillx" style="margin-left:6px">Changes requested</span>', 'phone pill'),
    'One column of rows with the same states.',
    'One column of rows with the same states. Changes requested is a neutral label; amber is only for a review asked of you and for changes on your own pull request.',
    'phone p'))
edit('pr-detail-changes', lambda s: sub1(
    s, 'Changes requested need you, so amber.',
    'Changes requested on your own pull request need you, so amber; on someone else’s the banner stays ink.', 'detail changes p'))

# ------------------------------------------------------------------ 5. Settings General rows the code does not have
for sid in ('s-general', 's-search', 'settings-account-gate-off'):
    edit(sid, lambda s: sub1(s, '<b>Open at launch</b>', '<b>Open at launch' + PLANNED + '</b>', sid + ' launch'))
for sid in ('s-general', 'settings-account-gate-off'):
    edit(sid, lambda s: sub1(s, '<b>Send anonymous crash reports</b>', '<b>Send anonymous crash reports' + PLANNED + '</b>', sid + ' crash'))
edit('s-general', lambda s: sub1(
    s, 'Open at launch and Send anonymous crash reports have no app setting yet.',
    'Open at launch and Send anonymous crash reports are Planned: the app has neither row today.', 's-general p'))
edit('settings-account-gate-off', lambda s: sub1(
    s, 'Shown here on General; every other Settings page looks the same without the Account item.',
    'Shown here on General; every other Settings page looks the same without the Account item. Open at launch and Send anonymous crash reports are Planned: the app has neither row today.', 'gate-off p'))

# ------------------------------------------------------------------ 6. controls disabled while a turn runs
BUSY = re.compile(r'(Working|Needs you|Waiting for you|Waiting on you)')
OPEN_MENU = {'profile-picker-composer', 'provider-picker', 'provider-picker-narrow'}  # a picker menu is open: cannot be while busy


def header_busy(sec):
    sts = re.findall(r'<span class="status"[^>]*>(.*?)(?=<div class="acts")', sec)
    return any(BUSY.match(re.sub(r'<[^>]+>', '', x).strip()) for x in sts)


def in_aside(sec, i):
    return sec.rfind('<aside class="panel"', 0, i) > sec.rfind('</aside>', 0, i)


def dim_picks(block):
    block = re.sub(r'<span class="pick( on)?">', lambda m: '<span class="pick%s" style="opacity:.6">' % (m.group(1) or ''), block)
    return block


def dim_composers(sec, sid):
    hb = header_busy(sec) and sid not in OPEN_MENU
    out, pos, changed = [], 0, 0
    for m in re.finditer(r'<div class="ecomp[^"]*"[^>]*>', sec):
        if m.start() < pos:
            continue
        e = block_end(sec, m.start())
        block = sec[m.start():e]
        stop = 'aria-label="Stop"' in block
        if (stop or (hb and not in_aside(sec, m.start()))) and 'class="pick' in block:
            nb = dim_picks(block)
            if nb != block:
                changed += 1
            out.append(sec[pos:m.start()] + nb)
        else:
            out.append(sec[pos:m.start()] + block)
        pos = e
    out.append(sec[pos:])
    return ''.join(out), changed


dimmed = []
for sid in section_ids():
    a, b = span(sid)
    sec = src[a:b]
    new, k = dim_composers(sec, sid)
    if new != sec:
        dimmed.append(sid)
        src = src[:a] + new + src[b:]

SENT = ' While a turn runs the model, effort and access picks are dimmed, as the app disables them.'
for sid, anchor in (('shell-console', None), ('explorer-default', None)):
    a, b = span(sid)
    sec = src[a:b]
    if SENT.strip() in sec:
        continue
    m = re.search(r'</p>', sec)
    if not m:
        sys.exit('no p in ' + sid)
    src = src[:a] + sec[:m.start()] + SENT + sec[m.start():] + src[b:]

# ------------------------------------------------------------------ 7. Changes scope labels (orbyn-code DiffPanel.tsx scope menu)
# The scope menu is Changes, Uncommitted, Latest turn, Turn, Commits; a scope that compares with the base (the main origin/main
# pair) is "Changes". Thread and Branch are not scopes.
for sid, word in (('changes-file-menu', 'Branch'), ('changes-more-files', 'Branch'), ('changes-compare-menu', 'Branch'),
                  ('changes-wide', 'Thread')):
    edit(sid, lambda s: sub1(s, 'aria-label="Scope: %s">%s<svg' % (word, word), 'aria-label="Scope: Changes">Changes<svg', sid))

# ------------------------------------------------------------------ 8. ACP registry (AcpRegistry.tsx)
# Search field "Search the registry", button "Install" (installed rows: "Remove…"). Qwen Code is in no code or mock data.
def acp(sec):
    sec = sub1(sec, 'Add puts one in Providers', 'Install puts one in Providers', 'acp p')
    sec = sub1(sec, '</svg>Find an agent</div>', '</svg>Search the registry</div>', 'acp search')
    sec = sub1(sec, '<span class="btn">Add</span>', '<span class="btn">Install</span>', 'acp install', n=sec.count('<span class="btn">Add</span>') or 1)
    q = re.search(r'<div class="tr" style="[^"]*"><span><span class="pl"[^>]*>Q</span></span><span><b style="font-weight:500">Qwen Code</b>.*?</span></div>', sec)
    if q:
        sec = sec[:q.start()] + sec[q.end():]
    return sec


edit('s-x-acp-registry', acp)

# ------------------------------------------------------------------ checks
for sid in section_ids():
    a, b = span(sid)
    sec = src[a:b]
    if PR_COUNT.search(sec):
        sys.exit('pull request count left in ' + sid)
    if re.search(r'Pull requests<span class="?n"?>', sec):
        sys.exit('count markup left in ' + sid)
    for bad in ('<span class="phd">Write a message</span>', '<span class="phd">Ask on the side</span>'):
        if bad in sec:
            sys.exit(bad + ' left in ' + sid)
    if '<span class="phd">Reply</span>' in sec and sid != 'phone':
        sys.exit('Reply left in ' + sid)
open(PATH, 'w', encoding='utf-8').write(src)
print('pending-approval composers in', len(pending_ids), 'sections this run | pr rows changed this run', n_pr, '| composers dimmed in', len(dimmed), 'sections this run')
