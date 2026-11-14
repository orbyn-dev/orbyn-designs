#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 4: the english-, preview-, layout-, conn-, question-, dialog- and s- frames
that status-counts-3's method still counted as left (48 frames; list in IDS). Defects fixed, in the frame only (no CSS or
anything outside the named sections is touched):
  - english-*: the eight frames draw the interactive shell input (Shell / Engine / Suggest switch). In the beta a terminal
    block is a command the app runs itself, so they get the After the beta label and the closing sentence used on the
    input-* frames; "One end-to-end test" in the mock reply is "One test"; absolutes (never silent, always sends, cannot
    be mistaken, nothing runs, only suggests, sends nothing, never runs it by itself) reworded
  - layout-breakpoints: the breakpoint bar and the table rules were invisible (the tokens they use exist only inside .app);
    the wrapper now defines them from the page tokens
  - s-x-acp-states: OpenCode is a provider of its own and is not in the ACP Registry list; its row is removed and the
    description says so
  - preview-more-clear-confirm: the dim covered only the main area and the side panel; it now covers the whole window
    (sidebar and title bar), as in every other dialog frame
  - conn-service-*: the thread row in the sidebar kept the Working spinner while the thread is Paused or Restarting
  - s-x-task-notify: the frame was 18 px wider than the page column (padding added to the width); the Planned sentence read
    "Planned it needs ..."
  - question-rich-*, s-*, preview-more-*, conn-defs, dialog-*: absolute claims (never, nothing, only, always) reworded
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_group4_pass.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
IDS = ['english-shell', 'english-engine', 'english-detected', 'english-proposed', 'english-undo', 'english-signedout', 'english-offline', 'english-narrow',
       'preview-more-menu', 'preview-more-appearance', 'preview-more-zoom', 'preview-more-clear-confirm', 'preview-more-clear-done', 'preview-more-moved', 'preview-more-window', 'preview-more-narrow',
       'layout-breakpoints', 'layout-small-panel', 'layout-minimum', 'layout-phone',
       'conn-defs', 'conn-service-down', 'conn-service-down-plain', 'conn-service-down-files', 'conn-service-down-activity', 'conn-service-restart', 'conn-remote',
       'question-rich-markdown', 'question-rich-image', 'question-rich-remote', 'question-rich-inert', 'question-rich-narrow',
       'dialog-switch-branch', 'dialog-switch-branch-create', 'dialog-base-directory', 'dialog-base-directory-empty', 'dialog-base-directory-error', 'dialog-sent-files',
       's-about', 's-x-appearance-env', 's-x-provider-states', 's-x-acp-states', 's-x-tasks-states', 's-x-source-states', 's-x-maint-diag-states', 's-x-maint-updates', 's-x-maint-updates-states', 's-x-task-notify']
src = open(PATH, encoding='utf-8').read()

ENGLISH = IDS[0:8]
CONN_DOWN = ['conn-service-down', 'conn-service-down-plain', 'conn-service-down-files', 'conn-service-down-activity', 'conn-service-restart']
LABEL = '<span class="sbb-label">After the beta</span>'
NOTE = ' <span class="sbb-note">Target design: the beta runs app-run blocks, not an interactive shell.</span>'
SPIN = '<span class="n"><i class="spin" aria-label="Working"></i></span></div><div class="nav pr">'
BP_OLD = '<div style="display:flex;flex-direction:column;gap:14px;max-width:1100px"><div class="bpbar"'
BP_NEW = ('<div style="display:flex;flex-direction:column;gap:14px;max-width:1100px;--raise:color-mix(in srgb,var(--ink) 4%,transparent);'
          '--sel:color-mix(in srgb,var(--ink) 8%,transparent);--line:var(--rule);--t1:var(--ink);--t2:var(--ink);--t3:var(--ink2)"><div class="bpbar"')
OC_ROW = ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 110px"><span><span class="pl" style="background:var(--sel);color:var(--t1)">O</span></span>'
          '<span><b style="font-weight:500">OpenCode</b><br><span class="t3" style="font-size:12px">SST</span></span><span><span class="btn">Add</span></span></div>')

# (sections, old, new, exact number of sections where it must apply)
RULES = [
    # english-*: a mock reply, then the beta label
    (ENGLISH, 'One end-to-end test still expects the old page after sign-in.', 'One test still expects the old page after sign-in.', 6),
    # english-*: absolutes
    (['english-shell'], 'for the thread’s engine and nothing runs. The switch is always visible and ⌘/ flips it.',
     'for the thread’s engine and no command runs. The switch stays visible and ⌘/ flips it.', 1),
    (['english-shell'], 'This is W3: a local check, always shown, never silent. Suggest (the default) only offers a sentence to the engine; Shell never asks; Engine always sends to the engine.',
     'This is W3: a local check that is shown and does not send silently. Suggest (the default) offers a sentence to the engine; Shell does not ask; Engine sends to the engine.', 1),
    (['english-engine'], 'so it cannot be mistaken for a shell command.', 'so it reads differently from a shell command.', 1),
    (['english-engine'], 'and the foot says nothing runs in the shell.', 'and the foot says no command runs in the shell.', 1),
    (['english-engine'], '>Nothing runs in the shell<', '>No command runs in the shell<', 1),
    (['english-detected'], 'reads the line as it is typed and only suggests.', 'reads the line as it is typed and suggests.', 1),
    (['english-detected'], 'the line stays exactly as typed', 'the line stays as typed', 1),
    (['english-detected'], 'The switch above the line always shows Shell', 'The switch above the line shows Shell', 1),
    (['english-detected'], 'Nothing goes to the engine until the person confirms with ↵.', 'The line goes to the engine when the person confirms with ↵.', 1),
    (['english-detected'], 'The check runs on this computer and sends nothing; a sent prompt', 'The check runs on this computer; a sent prompt', 1),
    (['english-detected'], 'Suggest · nothing is sent until you confirm', 'Suggest · sent when you confirm', 1),
    (['english-detected'], '>Nothing is sent until you press ↵<', '>Sent when you press ↵<', 1),
    (['english-proposed'], 'never runs it by itself', 'does not run it by itself', 1),
    (['english-proposed'], 'whether it only reads', 'whether it reads or changes things', 1),
    (['english-proposed'], 'It only reads; it changes nothing.', 'It does not change files.', 1),
    (['english-proposed'], 'Nothing runs until you press Run', 'It does not run until you press Run', 1),
    (['english-signedout'], 'Nothing is sent anywhere.', 'The sentence is not sent.', 1),
    (['english-narrow'], '>Nothing runs<', '>No command runs<', 1),
    # layout-breakpoints: the bar and the rules used tokens that only exist inside .app
    (['layout-breakpoints'], BP_OLD, BP_NEW + '', 1),
    # s-x-acp-states: OpenCode is its own provider
    (['s-x-acp-states'], OC_ROW, '', 1),
    (['s-x-acp-states'], 'Offline keeps the last list it loaded and says when.',
     'Offline keeps the last list it loaded and says when. Agents that are providers of their own, such as Codex and OpenCode, are not in this list.', 1),
    # preview-more-*
    (['preview-more-moved'], 'The tab is never reloaded by the move, and closing the other panel returns the tab.',
     'The move does not reload the tab, and closing the other panel returns the tab.', 1),
    (['preview-more-clear-done'], 'and nothing is reloaded.', 'and the page is not reloaded.', 1),
    # conn-*: the thread is Paused or Restarting, not Working
    (CONN_DOWN, SPIN, '<span class="n"></span></div><div class="nav pr">', 5),
    (['conn-defs'], 'One rule: “offline” always means no network on this device.', 'One rule: “offline” means no network on this device.', 1),
    (['conn-defs'], 'None needed: everything resumes when the network returns.', 'None needed: work resumes when the network returns.', 1),
    # s-x-task-notify
    (['s-x-task-notify'], '<div class="app" style="height:auto;', '<div class="app" style="box-sizing:border-box;height:auto;', 1),
    (['s-x-task-notify'], 'there is no notification: <span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span> it needs a background runner in the desktop app.',
     'there is no notification. <span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span> A notification while the app is closed needs a background runner in the desktop app.', 1),
    # question-rich-*
    (['question-rich-image'], 'stay plain text, never an empty box.', 'stay plain text, not an empty box.', 1),
    (['question-rich-remote'], 'An image at a web address is never loaded into the card.', 'An image at a web address is not loaded into the card.', 1),
    (['question-rich-remote'], 'so a question can’t make Orbyn fetch anything from the web.', 'so a question does not make Orbyn fetch from the web.', 1),
    (['question-rich-inert'], 'Nothing here is hidden or executed.', 'The text is not hidden and is not run.', 1),
    (['question-rich-narrow'], 'and nothing is cut off or scrolls sideways.', 'no text is cut off and the page does not scroll sideways.', 1),
    # dialog-*
    (['dialog-switch-branch', 'dialog-sent-files'], 'a destructive confirm never closes on a backdrop tap', 'a destructive confirm does not close on a backdrop tap', 2),
    (['dialog-switch-branch', 'dialog-switch-branch-create'], 'Enter creates only when nothing matches at all', 'Enter creates the branch when nothing matches at all', 2),
    (['dialog-base-directory'], 'never on each keystroke', 'not on each keystroke', 1),
    (['dialog-sent-files'], 'nothing needs confirming, so', 'no confirmation is needed, so', 1),
    # s-*
    (['s-about'], 'Triage a problem starts a thread with a support playbook for this version; nothing is sent until you send it.',
     'Triage a problem starts a thread with a support playbook for this version; the thread is not sent until you send it.', 1),
    (['s-about'], 'Nothing is sent until you send it.', 'You choose when to send it.', 1),
    (['s-x-provider-states'], 'and Check again is always there.', 'and Check again is shown.', 1),
    (['s-x-tasks-states'], 'the empty-state button is the only one, and', 'the button in the empty state is the one to use, and', 1),
    (['s-x-maint-diag-states'], 'Nothing went wrong in the last 24 hours.', 'No problem was recorded in the last 24 hours.', 1),
    (['s-x-maint-updates'], 'asks only to restart.', 'asks to restart.', 1),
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
        if new and new in sec:
            hit += 1  # already applied (new may contain old)
        elif old in sec:
            src = src[:a] + sec.replace(old, new) + src[b:]
            hit += 1
        elif not new:
            hit += 1  # a removal that is already done
    if hit != expect:
        sys.exit('rule %r applies to %d sections, expected %d' % (old[:50], hit, expect))


# the After the beta label and the closing sentence on the interactive-shell frames (same markup as the input-* frames)
for sid in ENGLISH:
    a, b = span(sid)
    sec = src[a:b]
    if LABEL in sec:
        continue
    if sec.count('</h2><p>') != 1 or 'After the beta' in sec:
        sys.exit('english label: unexpected markup in %s' % sid)
    j = sec.index('</p>')
    sec = sec.replace('</h2><p>', LABEL + '</h2><p>', 1)
    j = sec.index('</p>')
    sec = sec[:j] + NOTE + sec[j:]
    src = src[:a] + sec + src[b:]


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


move_out('preview-more-clear-confirm', '<div class="pb-scrim"')

open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d frames checked' % len(IDS))
