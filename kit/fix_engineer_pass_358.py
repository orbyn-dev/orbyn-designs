#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 358: built frames still labelled Planned or not for the beta, redrawn as the build draws them and captioned with their tests.
Beta: t3gap-issue-closed-date-not-planned, issue-create-template-picker, device-agent-off, host-cursor-crew-start-refused (+ -narrow), x-chat-long.
Planned or Not for the beta (caption only): x-chat-edit, x-chat-slash-none, tc-phone-needs-you, review-comments-narrow.
Idempotent; --dry-run; --out-page1/--out-page2; --print-hashes."""
import hashlib, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 358 (app origin/main e306c7492).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))

def rd(p):
    with open(p, encoding='utf-8', newline='') as f: return f.read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad.append(t)
def bad(x): b=Bal(); b.feed(x); return len(b.bad)+len(b.st)
def dups(x):
    ids=re.findall(r'\sid="([^"]+)"',x); return {i for i in ids if ids.count(i)>1}
def fail(m): print('Pass 358: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

def sha(x): return hashlib.sha256(x.encode()).hexdigest()[:16]
MAIN = re.compile(r'<main[^>]*>')
def swap_main(sec, digest, body, fid):
    m = MAIN.search(sec)
    if not m or sec.count('<main') != 1 or sec.count('</main>') != 1: fail(fid + ': main markers')
    a = m.end(); b = sec.index('</main>')
    if '--print-hashes' in sys.argv: print(fid, 'main', sha(sec[a:b]))
    if sha(sec[a:b]) != digest: fail(fid + ': the stage differs from the one this pass was written against')
    return sec[:a] + body + sec[b:]

def set_caption(sec, start, text, fid):
    a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
    old = sec[a:pe]
    if not old.startswith(start): fail(fid + ': caption starts differently')
    pins = re.search(r'((?: Pass \d+ \(app origin/main [0-9a-f]+\)\.)*)\s*$', old).group(1)
    return sec[:a] + text + pins + ' ' + PIN + sec[pe:]

def svg(i, cls='ic sm'): return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)
BE = '<span class="sbb-label">Beta</span>'
PLPILL = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'

# ---------------------------------------------------------------- t3gap-issue-closed-date-not-planned
SLASH = '<svg class="ic sm" aria-hidden="true" style="color:var(--t3)" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M6.5 17.5l11-11"/></svg>'
PLUS20 = lambda label: '<span class="icb" role="button" aria-label="%s" style="width:20px;height:20px">%s</span>' % (label, svg('i-plus'))
ISSUE = (
  '<div class="ecol"><div class="ph bar"><h3>Build for Windows on ARM</h3><span class="sub" style="display:inline-flex;align-items:center;gap:14px;flex-wrap:wrap"><span>#388 · GitHub · orbyn-dev/orbyn-engineering</span><span style="display:inline-flex;align-items:center;gap:6px">' + SLASH + 'Closed as not planned</span></span></div>'
  '<div class="cols"><div class="blk" style="gap:12px">'
  '<div style="display:flex;gap:8px;align-items:center"><span class="ghost" role="button">' + svg('i-share') + ' Open on GitHub</span><span class="btn" role="button">Start a thread</span></div>'
  '<div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px"><span class="av2" style="background:var(--c2)">SR</span><b style="font-weight:500">sam</b><span class="t3" style="font-size:12px">opened 3 weeks ago</span><span style="margin-left:auto"><span class="icb" role="button" aria-label="Edit description" title="Edit description">' + svg('i-edit') + '</span></span></div><span class="t2">Windows on ARM needs its own build target and a signed installer.</span></div>'
  '<div role="list" aria-label="Activity" style="display:flex;flex-direction:column;gap:6px;padding:0 4px"><div role="listitem" style="display:flex;align-items:center;gap:8px;min-width:0;color:var(--t3);font-size:12.5px"><i style="width:6px;height:6px;border-radius:50%;background:currentColor;flex:none"></i><span style="min-width:0;overflow-wrap:anywhere">sam closed this as not planned</span><span style="margin-left:auto;flex:none;font-size:12px;white-space:nowrap">9 days ago</span></div></div>'
  '<div class="card" style="gap:8px" role="group" aria-label="Comment"><span class="t3" style="font-size:12px">Comment</span><div class="field" style="height:auto;min-height:84px;align-items:flex-start;padding:10px 12px;color:var(--t1);line-height:1.5;white-space:pre-wrap"></div><div style="display:flex;align-items:center;justify-content:flex-end;gap:8px"><span class="t3" style="font-size:12px;margin-right:auto">0 of 64 KiB</span><span class="btn sm dis">Comment</span></div></div>'
  '</div><div class="blk" style="gap:10px"><div class="card" style="gap:2px">'
  '<div class="kv"><span>State</span><b><span style="display:inline-flex;align-items:center"><span class="sel" style="flex:none" aria-haspopup="menu" aria-label="State: Closed as not planned">' + SLASH + '&nbsp;Closed as not planned' + svg('i-down') + '</span></span></b></div>'
  '<div class="kv"><span>Tracker</span><b>GitHub</b></div><div class="kv"><span>Author</span><b>sam</b></div>'
  '<div class="kv"><span>Assignees</span><b style="display:flex;gap:6px;align-items:center"><span class="t3">None</span>' + PLUS20('Change assignees') + '</b></div>'
  '<div class="kv"><span>Labels</span><b style="display:flex;gap:4px;align-items:center"><span class="pillx" style="height:20px;padding:0 8px;gap:5px"><i style="width:7px;height:7px;border-radius:50%;background:var(--c3);flex:none"></i>feature</span>' + PLUS20('Change labels') + '</b></div>'
  '<div class="kv"><span>Opened</span><b>3 weeks ago</b></div><div class="kv"><span>Closed</span><b>9 days ago</b></div><div class="kv"><span>Updated</span><b>9 days ago</b></div></div>'
  '<div class="card" style="gap:8px" role="group" aria-label="Linked threads"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div><span class="t3" style="font-size:12.5px">No thread is linked to this issue yet.</span><div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:4px"><span class="ghost sm" role="button">' + svg('i-plus') + 'Start a thread from this issue</span><span class="ghost sm" role="button">Link to a thread…</span></div></div>'
  '</div></div></div>')

C_ISSUE = ("Beta (jsdom-tested; IssueDetail.test.tsx: ‘shows Opened under the facts, and a Closed row with its date only for a closed issue that has one’; TrackerRows.test.tsx: ‘a closed issue says Closed and the tracker's own name for how it closed’). "
  "An issue closed as not planned, drawn as IssueDetail.tsx draws it. The header carries the title, “#388 · GitHub · orbyn-dev/orbyn-engineering” and the state as a glyph and a word, Closed as not planned (stateWord reads the reason the tracker reports; a close with no reason reads plain Closed). "
  "Left column: Open on GitHub and Start a thread, the description with its pencil, the activity row “sam closed this as not planned” with its age on the right (a dot, the sentence and the time: no card, no heading, no count), and the comment box. "
  "Right column: the Facts in the build's order, State, Tracker, Author, Assignees, Labels, Opened, Closed, Updated, then Linked threads with its two buttons. The State row is the state button, with the glyph and the word, when the service offers state changes; where it does not the row is the glyph and word with a quiet Planned beside it (IssueStateMenu.tsx). "
  "The Closed row is drawn only for a closed issue the tracker gives a date for, and sits between Opened and Updated. "
  "The first test asserts Opened reads “days ago” and Closed reads “2 days ago” on a closed issue, and its two siblings ‘draws no Closed row for a closed issue the tracker gives no date for’ and ‘draws no Closed row for an open issue even when the tracker sends a date’ assert the row's absence. "
  "‘keeps a closed issue's page and says how it closed’ finds “Closed as not planned” on the page of a closed GitHub issue, ‘draws a not planned close as a row, with its time on the right’ asserts the activity sentence and its age, and the TrackerRows test asserts the Issues list row “Closed · Resolved” for an Azure DevOps issue closed with its own state name. "
  "No test renders this exact combination in one page: the mock's not-planned issue has no close date and its dated closed issue closed as completed. The Closed row depends only on a closed state and a date, and the word only on the reason, so each part is asserted alone; the order of the Facts rows, the sample names, ages and label are not asserted. "
  "Earlier versions drew an Activity card with its own heading and a Planned chip, a Repository row, “GitHub · github.com” in one Tracker row, a Planned chip on the state, and refresh and link icons in the header; the build draws none of them. "
  "The host is its own Host row between Tracker and Author, drawn only when the tracker reports one, and the header chip “Linked from N threads” appears only when an issue has a linked thread, so with none it is not drawn. The Back to Issues link above the columns is not drawn here. "
  "Closed as not planned needs the tracker to report the reason; where it gives none the state reads plain Closed (t3gap-issue-closed-date-detail). Nothing here is Not for the beta. "
  "Fields follow the Issues contract of the app (docs/issues.md); every name, number and label in the frame is a sample.")

# ---------------------------------------------------------------- issue-create-template-picker
GL_OLD = '<span class="pl" style="background:var(--sel);color:var(--t1)">LI</span>&nbsp;Linear · ORB'
GL_NEW = '<span class="pl" style="background:var(--sel);color:var(--t1)">GL</span>&nbsp;GitLab · group/app'
def mi(label, line, on):
    lead = '<span style="width:14px;flex:none;display:inline-flex">' + (svg('i-check2') if on else '') + '</span>'
    if line is None:
        return '<div class="mi%s" role="menuitem" style="gap:9px">%s<span style="flex:1;color:var(--t1)">%s</span></div>' % (' on' if on else '', lead, label)
    return ('<div class="mi" role="menuitem" style="height:auto;gap:9px;padding:6px 9px;overflow:hidden">%s<span style="display:flex;flex-direction:column;gap:1px;min-width:0;overflow:hidden"><span style="color:var(--t1)">%s</span><span class="t3" style="font-size:12px;overflow:hidden;text-overflow:ellipsis">%s</span></span></div>' % (lead, label, line))
MENU_NEW = ('<div class="menu" role="menu" aria-label="Template" style="left:36px;top:246px;width:calc(100% - 72px)">'
  + mi('Blank', None, True) + mi('Bug report', 'Something is broken', False) + mi('Plain request', None, False) + '</div>')
STEPS_OLD = 'Steps to reproduce:\n\nWhat I expected:\n\nWhat happened:'
TYPED_OLD = 'The popup closes when I press Escape before the list has loaded. Seen on 0.9.3.'

C_TPL = ("Beta (jsdom-tested; IssueCreate.test.tsx: ‘a template chosen over text the person wrote asks first: Keep my text leaves it, Replace puts the template in’). "
  "The New issue dialog on GitLab, drawn as IssueCreate.tsx draws it, in four states. 1: the Template field on Blank, with the hint “Fills the description. Asks before it replaces text you wrote.” (the test asserts the button “Template: Blank” and the hint). "
  "2: the menu open, Blank first and checked in a slot before the name, then each template by name with the tracker's own one line under it (“Something is broken” under Bug report; Plain request has none, so it is its name alone). "
  "3: a template chosen over an empty Description, which fills at once and stays an ordinary box. 4: text already written (“My own words”) and a template chosen over it: an alert row, “Replace what you wrote with “Bug report”?”, with Keep my text and Replace, and nothing is replaced until the person answers. "
  "The test types “My own words”, picks Bug report, asserts that alert, that the Description still reads “My own words”, presses Keep my text (the text stays and the alert goes), picks Blank and then Bug report again, presses Replace and finds the Description reading “Steps to reproduce:”, the alert gone. "
  "Its neighbours, both on GitLab: ‘draws the Template row only where the service offers templates, fills a missing description, and never merges the template's labels’ (the Description fills to “Steps to reproduce:”, the create carries the template id and no labels, and GitLab draws no Labels or Assignees rows because its candidates read is refused) and ‘shows each template's one line under its name in the Template menu, and nothing under a template the tracker gave none’. "
  "Earlier versions drew Linear with Bug report, Feature request and Question and a three-line Description; the frame now draws what the tests run, GitLab with Bug report and Plain request. "
  "Not asserted: the checkmark's place before the name, the order of the fields in the dialog, the Title text, the sample list behind the dialog, and the template's labels (never merged). "
  "Service: gitlab_tests.rs templates_list_entries_and_read_their_bodies; linear_tests.rs templates_are_the_teams_body_shaped_ones_with_label_names; github_write_tests.rs a_markdown_template_carries_its_front_matter_and_its_body; crew/tests/issues.rs an_unknown_template_id_is_invalid_and_creates_nothing. Not observed against a real tracker. "
  "Not for the beta: templates on Forgejo (its template files are not read yet) and Azure DevOps (no source); those trackers draw no Template field. A Linear or GitHub dialog also draws the Labels and Assignees rows where the service reads candidates, which this GitLab dialog does not. "
  "Every name, number and label in the frame is a sample. Source: web/src/features/issues/IssueCreate.tsx; docs/issues.md, “Create, comment, react, templates and project binding”.")

# ---------------------------------------------------------------- device-agent-off
DEV_PLANNED = '<span class="st planned" style="margin-left:8px;vertical-align:middle;height:20px"><i class="sd"></i>Planned</span>'
DEV_BETA = '<span class="st beta" style="margin-left:8px;vertical-align:middle;height:20px"><i class="sd"></i>Beta</span>'
SAY_END = 'or open the device yourself and I will read screenshots you attach.</div></div></div><div class="ecomp">'
SAY_NEW = 'or open the device yourself and I will read screenshots you attach.</div><div class="t3" style="font-size:12px">iPhone 16 · Running</div></div></div><div class="ecomp">'

C_DEV = ("Beta (jsdom-tested; DevicesToolsPreview.test.tsx: ‘draws agent access off with the failed call and no ask’; AgentDevice.test.tsx: ‘reads the real state, then turns access on and off with one write each’, ‘shows the service's refusal sentence and stays off’, ‘stays off with the service's install sentence until the pinned install exists’, ‘keeps the existing Planned note when the read is a 404’). "
  "Agent access is off by default and production resolves it off: the service refuses to turn it on until the pinned agent-device install exists, and a device request while it is off gets “Agent access is off.” (agent_access.rs, OFF_MESSAGE). Nothing asks and nothing opens, and the person can still use the device by hand. "
  "Drawn from the build: the Devices panel (DevicesPanel.tsx), whose bar reads Devices with a Beta pill in the devices view (it reads Planned only in the setup and tool-versions views), the tab row, the device bar and the stage note “No screenshot yet. The live screen is Planned.” with the Planned buttons and pills (DeviceView.tsx). "
  "The thread beside it is the stand-in the dev preview draws (DevicesToolsPreview.tsx): the failed call row, device_open with “Agent access is off”, the agent's reply, the line “iPhone 16 · Running” under it, and no permission card and no Waiting for you. "
  "The first test asserts that sentence and the reply, that no Allow once button is drawn and that Waiting for you is absent; it renders the preview, not a real thread header, and no web test sends an agent's real call into the refusal. "
  "Where the setting itself shows: Devices tab ⋯ › Agent access… opens the setup hub on its Agent access step with “Let agents use devices”, the switch and “Off. Agents cannot use devices.” (AgentDevice.tsx); the tests assert one write per press, the refusal and install sentences, a 404 read drawing a Planned pill with “Agent access is not available on this service yet; it always stays off.” and a disabled switch, and no switch in a browser tab with no person key. "
  "DevicesPanel.agentHold.test.tsx (‘draws no agent cursor on a grant alone’, ‘takes the device over from the agent that holds a grant, with one write’) covers a held grant, which this frame does not draw. "
  "Earlier versions drew a Planned pill on the Devices bar and no device line under the reply; the build draws a Beta pill and the line. "
  "Not for the beta: the agent's reply wording (a sample; the agent writes its own), and turning access on or an agent using a device, which wait on the agent-device integration (H42). "
  "The thread is the design's own header in this frame; the real thread draws the service's refusal in its ordinary failed-call row.")

# ---------------------------------------------------------------- host-cursor-crew-start-refused (+ -narrow)
RC_CHIP = '<span class="st warn"><i class="sd"></i>Needs you</span><span class="st planned">Planned</span></div>'
RC_CHIP_NEW = '<span class="st warn"><i class="sd"></i>Needs you</span></div>'
RC_ENG = '<div class="acs-cl"><div><b>Cursor</b><small>Cursor is reviewer only: Not yet confined for writing work.</small></div></div></div>'
RC_ENG_NEW = '<div class="acs-cl"><div><b>cursor</b><small>Cursor is reviewer only: Not yet confined for writing work.</small></div></div></div>'
RC_REVIEW = '<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">Cursor may still review</b><div class="acs-cl"><div><b>Reviewer lane</b><small>The router refuses only a writing pick. A reviewer lane may use Cursor.</small></div></div><p class="acs-mu">It stays reviewer only until the Cursor confinement check passes under the host prefix; no code reads that check yet.</p></div>'
RC_ACTS = '<span class="ghost sm" role="button">Choose another engine</span><span class="st planned">Planned</span></div>'
RC_ACTS_NEW = '<span class="ghost sm" role="button">Choose another engine</span></div>'

RC_COMMON = ("The Route card for a pinned engine that cannot write, drawn as RoutePinnedRefused.tsx draws it: “Why no engine was picked” with the Needs you chip; the amber box (“The pinned engine can’t take this task”, the service's own sentence, and “Nothing was started. The task keeps its place in Needs you, and Crew does not swap in another engine.”); "
  "the list “Every engine considered, and why not”, each row the engine's id as the service sends it (cursor, in small letters) with the service's sentence under it; Choose another engine as a plain button, drawn only where the screen has a way to pick one (RouteChoose.tsx passes it); and “Workers run as you, with your machine’s permissions.” "
  "Earlier versions drew a Planned chip beside Needs you and beside Choose another engine, a capital C on the engine name, and a “Cursor may still review” card; the build draws none of them. "
  "Cursor sits behind a flag: the service marks it reviewer_only, with the reason “Not yet confined for writing work”, only when ORBYN_ENGINE_HOST_CURSOR=1, and then a Crew task that pins Cursor to write is refused at its start (crew/filters.rs refuses a writing pick of a reviewer-only engine with RejectionWhy missing_capability and never swaps the engine; a reviewer lane may use it, crew/tests/reviewer_only.rs). "
  "The tests run the same sentence form on Codex (“Codex is reviewer only: Not yet confined for writing work.”) and on Kiro; no test renders Cursor. "
  "Not asserted here: the amber colour, and the second card the build adds under the list, “The service’s sentence for each engine that cannot be gated”, which the screen draws when an installed engine cannot be gated (CannotBeGated; this frame leaves it out). "
  "Not for the beta: a “Cursor may still review” card and a note about the Cursor confinement check; no code draws them. This router sentence is not unified with the chip's reason (the Reviewer only chip is drawn in crew-cursor-reviewer-only) or the thread notice: three wordings exist. Sample: the task is an example. ")
C_RC = ("Beta (jsdom-tested; RoutePinnedRefused.test.tsx: ‘draws the refusal reason, that nothing was started and Choose another engine for a pinned unmanaged engine (frame acp-status-crew-start-refused)’ and ‘draws the reviewer only sentence of the service for a pinned reviewer-only engine (frame acp-status-crew-start-refused)’). " + RC_COMMON +
  "Code read (app origin/main e306c7492): RoutePinnedRefused.tsx, RouteCard.tsx.")
C_RCN = ("Beta (jsdom-tested; RoutePinnedRefused.test.tsx: ‘draws one column that wraps in a narrow window with nothing cut: no two-column grid, the action after the list (frame acp-status-crew-start-refused-narrow)’, which asserts there is no two-column grid and that the card's children come in the order head, box, list, action, line; and the two tests named in acp-status-crew-start-refused for the sentences). " + RC_COMMON +
  "In a 560 px window the sentences wrap and nothing is cut: one column, so they can only wrap; jsdom does not measure the wrapping. Code read (app origin/main e306c7492): RoutePinnedRefused.tsx.")

# ---------------------------------------------------------------- x-chat-edit / x-chat-slash-none / tc-phone-needs-you / review-comments-narrow (captions)
C_EDIT = ("Not for the beta: Edit an earlier message and send it as a new branch. The old branch stays, and a switcher moves between them. "
  "What the app builds instead is Edit from here (MessageActions.tsx): a pencil in the hover actions under a message you sent, off while a turn runs. It opens “Edit from here?”, and Rewind goes back in the same thread to before that message, hides the messages from there on (the log keeps them), puts the original text back in the composer as a draft and, when “Also restore files to this point” is ticked, restores the files. "
  "It makes no new thread and no branch; a new thread comes only from “Fork from this response” on an assistant message. The built flow is drawn in rewind-edit-menu and rewind-edit-confirm. "
  "Tests (MessageActions.test.tsx): ‘edits a user message in the same thread without offering another fork action’, ‘says what a rewind hides and who goes back’, ‘turns Edit from here off while a turn runs, and keeps Copy’, ‘keeps assistant forks and whole-checkpoint restore’. "
  "This frame draws what is not built: the edit in place, Send as new branch, “The old answer stays on branch 1.”, the dimmed old answer and the branch switcher (“2 of 2”, previous and next, “· edited 14:06”). Nothing in the app switches between branches of a thread, so the frame stays Planned and Not for the beta. Code read (app origin/main e306c7492): MessageActions.tsx.")
C_SLASH = ("Not for the beta: No match says so, and offers to send it as plain text. "
  "No such state is built. Typing / lists the commands, local commands and (when the setting is on) skills whose names contain the text after it (suggestions.ts), and when none matches the list is empty and the menu is not drawn: Composer.tsx opens it only while matches has rows (menuOpen), and MentionMenu.tsx draws rows and nothing else, so there is no row that says no command matched and no line offering to send it as text. "
  "No test asserts a no-match slash. The frame's Commands list with “No command called /deploy” and “Press Enter to send it as text.” is the design only. Code read (app origin/main e306c7492): composer/Composer.tsx, composer/MentionMenu.tsx, composer/suggestions.ts.")
C_PHONE = ("Not for the beta: A command that needs approval shows an amber row in the thread and a sheet with large Allow and Deny buttons. Always allow is a separate, quieter button below them, so it is never hit by accident. "
  "Lead ruling (pass 358): there is no sheet. On a phone the build draws the same inline approval card as on the desktop (ApprovalCard.tsx: More, Always allow this command, Deny and Allow in one row, Allow the primary), and at 640 px or less, or with a coarse pointer, those buttons get a touch target of 44 px (web/src/styles/thread-ask.css:154-159, min-height var(--hit), which tokens.css sets to 44 px there). "
  "ApprovalCard.test.tsx covers the card (‘shows what it would run’, ‘asks once before always allowing, and Cancel sends nothing’, ‘offers no decisions on a closed approval’); no test asserts the 44 px targets, since they are CSS and jsdom cannot check them. "
  "The frame still draws the sheet on its second phone (large Allow and Deny, Always allow below): that is not built and not redrawn as the card in this pass. Code read (app origin/main e306c7492): ApprovalCard.tsx, thread-ask.css, tokens.css.")
C_REVIEW = ("Waits on an app PR: At the 320 px minimum the actions wrap under the text, the file path shortens from the left with an ellipsis, and Send all to engine moves to its own row. "
  "Built and jsdom-tested (ReviewPanel.test.tsx): the button reads Send all to engine when every draft shows and Send N to engine when a filter hides some, and sends only the drafts shown (ReviewPanel.tsx). ‘sends only the drafts the file filter shows, and says how many’ asserts Send all to engine, then, after filtering to one file, Send 2 to engine, and a dialog that reads “2 comments in 1 file” and holds the two drafts of that file only; ‘offers no send when the filter shows no draft’ asserts no send button then. "
  "Not covered: the 320 px layout. The path cut with an ellipsis and the buttons on their own row are CSS (review.css, a viewport media query, not the panel width), and jsdom cannot check them. They need a real-browser spec (Engineering 1), so the frame stays Planned.")

# ---------------------------------------------------------------- x-chat-long
LOAD_ROW = '<div style="align-self:center"><span class="ghost sm"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg>Load 126 earlier messages</span></div>'
PILL_OLD = '<span class="btn" style="box-shadow:0 4px 14px rgba(0,0,0,.18)"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>Jump to latest · 3 new</span>'
PILL_NEW = '<span class="ghost sm" role="button" style="gap:6px;background:var(--main);box-shadow:0 4px 14px rgba(0,0,0,.18),inset 0 0 0 1px var(--line2)"><svg class="ic" aria-hidden="true"><use href="#i-down"/></svg>Jump to latest</span>'
C_LONG = ("Beta (jsdom-tested; Transcript.test.tsx: ‘Jump to latest returns to the end from a far scroll’ scrolls a 300-turn thread up, finds the button, presses it, and asserts the view is back at the end, the button gone and the last answer in view; ‘lets go of the end for a jump to the top even when no earlier scroll event was seen’ and ‘follows a growing last row while pinned, and lets go once you scroll up’ assert the button appears once you leave the end). "
  "Transcript.tsx draws one small button, Jump to latest, with a down arrow before the words, at the bottom centre of the thread whenever the view is not following the end, and nothing when it is (thread.css, .jump). "
  "The thread keeps every message and mounts its rows as you scroll, so there is no “load earlier” step. "
  "Earlier versions drew a “Load 126 earlier messages” row at the top and “Jump to latest · 3 new” on the pill; the build draws neither. "
  "Not asserted: the button's place and look (CSS), the thin rail on the right, the Running word in the header, and the sample messages. "
  "Not for the beta: older messages loading on demand, and a count of the new messages on the pill.")

# ---------------------------------------------------------------- the edits
H = {  # id -> (old h2 tail, new h2 tail)
  't3gap-issue-closed-date-not-planned': ('Issue: closed as not planned, with its date<span class="sbb-label">Planned</span></h2>', 'Issue: closed as not planned, with its date' + BE + '</h2>'),
  'issue-create-template-picker': ('Issue: new issue, the template picker<span class="sbb-label">Planned</span></h2>', 'Issue: new issue, the template picker' + BE + '</h2>'),
  'device-agent-off': ('Device: agent access is off<span class="sbb-label">Planned</span></h2>', 'Device: agent access is off<span class="sbb-label">Planned</span></h2>'),
  'host-cursor-crew-start-refused': ('Crew: a pinned Cursor refused for a brief that writes<span class="sbb-label">Planned</span></h2>', 'Crew: a pinned Cursor refused for a brief that writes' + BE + '</h2>'),
  'host-cursor-crew-start-refused-narrow': ('Crew: a pinned Cursor refused for a brief that writes, in a narrow window<span class="sbb-label">Planned</span></h2>', 'Crew: a pinned Cursor refused for a brief that writes, in a narrow window' + BE + '</h2>'),
  'x-chat-long': ('Very long thread, jump to latest' + PLPILL + '</h2>', 'Very long thread, jump to latest' + BE + '</h2>'),
}
IDS = ['t3gap-issue-closed-date-not-planned', 'issue-create-template-picker', 'device-agent-off', 'host-cursor-crew-start-refused', 'host-cursor-crew-start-refused-narrow',
       'x-chat-edit', 'x-chat-long', 'x-chat-slash-none', 'tc-phone-needs-you', 'review-comments-narrow']
HASH = {'t3gap-issue-closed-date-not-planned': 'a6af4610e538b71b'}

def edit_rc(sec, fid):
    sec = rep(sec, RC_CHIP, RC_CHIP_NEW, fid)
    sec = rep(sec, RC_ENG, RC_ENG_NEW, fid)
    sec = rep(sec, RC_REVIEW, '', fid)
    sec = rep(sec, RC_ACTS, RC_ACTS_NEW, fid)
    return sec

def edit(sec, fid):
    if fid in H: sec = rep(sec, H[fid][0], H[fid][1], fid)
    if fid == 't3gap-issue-closed-date-not-planned':
        sec = swap_main(sec, HASH[fid], ISSUE, fid)
        sec = set_caption(sec, 'Waits on an app PR: Planned in part.', C_ISSUE, fid)
    elif fid == 'issue-create-template-picker':
        sec = rep(sec, GL_OLD, GL_NEW, fid, 4)
        a = sec.index('<div class="menu" role="menu" aria-label="Template"'); b = sec.index('</main>', a)
        if sha(sec[a:b]) != '7faf70065173050c': fail(fid + ': the menu differs from the one this pass was written against')
        sec = sec[:a] + MENU_NEW + sec[b:]
        sec = rep(sec, STEPS_OLD, 'Steps to reproduce:', fid)
        sec = rep(sec, '<span class="v">Feature request</span>', '<span class="v">Bug report</span>', fid)
        sec = rep(sec, 'Replace what you wrote with “Feature request”?', 'Replace what you wrote with “Bug report”?', fid)
        sec = rep(sec, TYPED_OLD, 'My own words', fid)
        sec = set_caption(sec, 'Waits on an app PR: Planned in part, on top of a built field.', C_TPL, fid)
    elif fid == 'device-agent-off':
        sec = rep(sec, DEV_PLANNED, DEV_BETA, fid)
        sec = rep(sec, SAY_END, SAY_NEW, fid)
        sec = set_caption(sec, 'Waits on an app PR: With Agent access off', C_DEV.replace('Beta (', 'Planned (Needs owner hardware: the thread is the dev preview stand-in; ', 1), fid)
    elif fid == 'host-cursor-crew-start-refused':
        sec = edit_rc(sec, fid)
        sec = set_caption(sec, 'Waits on an app PR: the service is ready', C_RC, fid)
    elif fid == 'host-cursor-crew-start-refused-narrow':
        sec = edit_rc(sec, fid)
        sec = set_caption(sec, 'Waits on an app PR: the service is ready', C_RCN, fid)
    elif fid == 'x-chat-edit':
        sec = set_caption(sec, 'Needs owner decision: Edit an earlier message', C_EDIT, fid)
    elif fid == 'x-chat-long':
        sec = rep(sec, LOAD_ROW, '', fid)
        sec = rep(sec, PILL_OLD, PILL_NEW, fid)
        sec = set_caption(sec, 'Needs owner decision: Older messages load on demand.', C_LONG, fid)
    elif fid == 'x-chat-slash-none':
        sec = set_caption(sec, 'Needs owner decision: No match says so', C_SLASH, fid)
    elif fid == 'tc-phone-needs-you':
        sec = set_caption(sec, 'Needs owner decision: A command that needs approval', C_PHONE, fid)
    elif fid == 'review-comments-narrow':
        sec = set_caption(sec, 'Waits on an app PR: At the 320 px minimum', C_REVIEW, fid)
    return sec

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 358: already applied'); return
    if done: fail('partly applied')
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) >= 16600000: fail('size guard')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
