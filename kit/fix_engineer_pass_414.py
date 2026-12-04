#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 414: 24 frames are Beta after app #2554 (merge 9733bdd34; #2559 added web/e2e/model-picker-width.spec.ts): approval, question, subagents, banners, git, model-picker, model-picker-scroll-end, model-picker-narrow, composer-no-effort, composer-menus, composer-menus-engine, palette, tasks, task-new, thread-tools, thread-tools-problem, thread-tools-codex, thread-tools-empty, thread-tools-loading, shell-console, shell-reading, shell-ledger, shell-thread-row-actions, shell-project-controls. Page 1 only. plan (Removed) and thread-details-reading (held) are not touched. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 414 (app origin/main 9733bdd34).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))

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
def fail(m): print('Pass 414: '+m); sys.exit(1)
def find(text, i):
    for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, text, re.S):
        if 'Moved to <a' not in m.group(0): return m
    fail('missing section '+i)
def rep(sec, old, new, fid):
    if sec.count(old) != 1: fail('%s: expected 1 of %r, found %d' % (fid, old[:80], sec.count(old)))
    return sec.replace(old, new)

BETA = '<span class="sbb-label">Beta</span>'
W = 'web/src/features/'
E2E = 'web/e2e/model-picker-width.spec.ts'
E2E_TITLE = "the model picker with Claude's two paths is at most 320 px wide in a 600 px window and wider in a 1200 px one"
PK = W+'thread/composer/ModelPicker.frames.test.tsx'
CP = W+'thread/composer/Composer.frames.test.tsx'
TT = W+'tools/ToolsTab.frames.test.tsx'
SH = 'web/src/app/shell.frames.test.tsx'
SB = W+'workspace/sidebar/Sidebar.frames.test.tsx'
ST = W+'settings/scheduled-tasks/ScheduledTasks.frames.test.tsx'
TH = W+'thread/'
CLAUDE_2 = 'Since app #1245 the Claude engine is drawn as two sections here, Claude (SDK) and Claude (CLI), with one chip each, a state word and the helper line under each name (claude-path-picker-sdk; ModelPicker.tsx sectionsOf), and the picker is '

# id: (test file, exact test title(s), caption edits, frame-specific gaps, optional cite override)
FRAMES = {
 'approval': (TH+'ApprovalCard.approval.test.tsx',
  'approval: draws the command, the Why and Reaches lines and the four actions in order', [],
  'the kind icon; Allow running the command once, Deny declining and Cancel cancelling the run (no test clicks them: the second test opens More and reads its one item, Cancel, and opens the Always allow dialog); Always allow “for this engine” (the dialog is read for its title and “Applies in every project.”); Always allow sitting apart at the left (the test reads the button order, not the position); the reply field’s hint “Type a reply to decline with feedback”; the stage’s sidebar, thread text (“Read 4 files”, the edit, “npm test”), composer line and Changes panel. “Runs in” is read by the third test for a card the stage does not draw.', None),
 'question': (TH+'QuestionCard.frames.test.tsx',
  'question: draws The agent asks, numbered choices, Other answer, Attach a file, Dismiss and a Submit answers that waits for an answer', [],
  'Enter submitting, a typed answer replacing a picked choice, Dismiss telling the agent that no answer is coming and Submit answers sending the picks (the test reads Dismiss as enabled, Submit answers as disabled until the key 2 picks a choice, and nothing is sent); the small amber dot on the label and the amber thread in the sidebar; the card sitting above the composer under the thread; the “Recommended” tag (Planned, not drawn); the stage’s sidebar, thread text, the composer’s “Ask anything. @ files, $ skills, / commands” and the Changes panel.', None),
 'subagents': (TH+'Subagents.frames.test.tsx',
  'subagents: draws one chip per subagent with its name and status word, and queued rows with their four actions', [],
  'the second queued row (“Use the same rule for the OAuth callback”) is drawn inside the composer in the frame, without its own label or action buttons, while the test reads two full queued rows; the spinner, check and x icons (the test reads data-state running, running, done, and no failed chip); Enter queueing and ⌘↵ steering (no key is pressed) and the Settings swap; the Queue send button and the stop button with an empty field (the composer is not rendered); the dimmed model, effort and access pickers while the turn runs; the “⌘↵ Steer · ↵ Queue” hint (Planned); the three “Subagent” tool rows in the thread, “Read 4 files” and the edit; the stage’s sidebar, composer line and Changes panel.', None),
 'banners': (TH+'ThreadBanners.frames.test.tsx',
  'banners: draws the limit in amber with its actions, a failure with Retry and Dismiss, and the context-full line with Compact now', [],
  'the word “amber” in the test title: the caption says the limit stays in neutral ink, and the test asserts no colour for any banner; the reset time (“Resets Fri, 3:40 PM”: the test reads only “Rate limited” and the engine’s message), the countdown, “Cancel auto-resume” and “Wake now” (not rendered by the test); the failure card’s “Run failed” heading, its “ECONNRESET” detail line, its red styling and the dismiss icon’s look (the test reads the engine’s message, Retry and the button “Dismiss error”); the three banners stacked in one thread as the stage draws them (the test renders each alone and unmounts it); the thread header, the user message and the composer line.', None),
 'git': (TH+'GitControl.frames.test.tsx',
  'git: the Git button opens the commit and push menu and the dialog asks for a message and writes nothing until confirmed', [],
  'Publish repository drawn dimmed (the test reads its name, not its state); the dialog’s paragraph (“Review and confirm your changes. Leave text blank to auto-generate…”) and the line about a blank commit message or PR title using the thread title (the test reads the Commit message field’s placeholder, Cancel and Commit and push); that confirming writes (the test asserts only that nothing was written before it); the worktree line under the thread title (Path, Branch, Setup and “Setup npm ci finished”: the test renders the Git menu for a thread with no worktree); the stage’s thread text, composer line and sidebar.', None),
 'model-picker': (PK,
  'model-picker: draws the search, one chip per provider, Claude as two paths with their notes, and each model with its line', [],
  'OpenCode (the test lists Claude and Codex only, so the OpenCode chip, its Preview section and the Qwen3 Coder and DeepSeek V3.2 rows are not asserted); the Running word beside Claude (SDK) (only “Ready” is read in each Claude group); the 480 px width (the test reads the class has-claude-paths; ' + E2E + ' checks only that the picker is wider than 470 px in a 1200 px window); the check mark itself (aria-selected is read, on the chosen path only); chips filtering the list and the search filtering across providers (nothing is typed or clicked); the scroll and the soft fade at the bottom (the scroll-end test reads the fade attributes); the star and the number hint (only a Favorites chip is asserted absent); the composer’s pills (“Opus 5.5”, “High”, “Supervised”, of which the test clicks the model pill only) and the sidebar.', None),
 'model-picker-scroll-end': (PK,
  'model-picker-scroll-end: the list shows its top fade and no bottom fade at the end, with 8 px under the last row', [],
  'the fades drawn (the test reads only the attributes data-above and data-below that the scroll sets, on a list whose sizes the test fixes, and the padding rule “0 5px 8px” from the stylesheet text); the look of the fades, the last row being fully visible and the scrollbar thumb at the bottom; the 480 px width; the picker’s rows and notes in the stage (read by the model-picker test, not by this one); OpenCode; the composer’s pills and the sidebar.', None),
 'model-picker-narrow': (PK,
  'model-picker-narrow: keeps its chips on one scrolling row while Claude is listed (the 320 px width is measured in e2e/model-picker-width.spec.ts)',
  [('When the window is 640 px wide or less the picker is 300 px wide (320 px while the Claude engine is listed, as drawn here).',
    'In a narrow window the picker with Claude’s two paths, as drawn here, is at most 320 px wide (measured in a 600 px window; wider in a 1200 px one).'),
   ('and the picker is 320 px wide while Claude is listed;', 'and the picker is at most 320 px wide in a narrow window while Claude is listed;')],
  'the chips scrolling sideways when they do not fit, the fade at the right edge, a chip cut at the edge and the notes shortened with an ellipsis (the test reads that the toolbar “Provider” sits in the element with the class model-chips-row and holds four chips, All, Claude (SDK), Claude (CLI) and Codex, with no overflow or scroll measured); the OpenCode chip and its rows (the test lists no OpenCode engine); the rows and notes in the stage (read by the model-picker test); the 640 px breakpoint, the 300 px width without Claude’s two paths and a width of exactly 320 px (' + E2E + ' says it does not assert the picker without the two paths, and reads only “at most 320 px” at 600 px); the “320 px” label.',
  PK+', ‘model-picker-narrow: keeps its chips on one scrolling row while Claude is listed (the 320 px width is measured in e2e/model-picker-width.spec.ts)’; for the width only, the browser test '+E2E+', ‘'+E2E_TITLE+'’, which computes the picker’s width at 600 px and at 1200 px against the mock service'),
 'composer-no-effort': (CP,
  'composer-no-effort: an engine with no effort setting hides the effort pill and keeps the model pill and the access mode', [],
  'the open model menu in the stage (the test never opens it, so GPT-5.2 Codex being checked in the picker, the check mark and the absence of number hints are not asserted; the picker’s rows are read by the model-picker test with Claude chosen); OpenCode, Running and the 480 px width of that picker; the file chips (“screenshot.png”, “auth/redirect.ts”), the mention menu (Files and Skills lists) and the typed “Add tests for @auth/redir”; “No other control moves” (positions are not read); the Send button is read but not drawn separately; the sidebar.', None),
 'composer-menus': (CP,
  'composer-menus: the access menu lists the offered modes with a note for the chosen one, and a typed / lists the commands that match', [],
  'where the Permissions popover sits (the test opens it from the “Permissions: Supervised” button and reads its contents, not its place); the icons and the icon-only drawing with tooltips (the test reads the four aria-labels; the icons are approximations); the descriptions beside /compact and /cost (“Summarise to free context”, “This thread’s usage”: only the command names are read); that the list has no headings; the sentences on Full access, crew workers, effort above Permissions and the saved-mode fallback; the stage’s “Opus 5.5” and “High” pills (the test’s thread is Codex with GPT-5.2 Codex); the sidebar.', None),
 'composer-menus-engine': (CP,
  'composer-menus-engine: an engine with fewer modes offers only the modes it supports', [],
  'where the Permissions popover sits and the icons (approximations); the typed “/co” list drawn in this stage (this test types nothing; the list is read by composer-menus); the descriptions beside /compact and /cost; the saved-mode fallback to Supervised; the stage’s “Opus 5.5” and “High” pills (the test’s thread is Codex with GPT-5.2 Codex); the sidebar.', None),
 'palette': (W+'workspace/palette/CommandPalette.frames.test.tsx',
  'palette: lists the actions, one row per settings section, then threads with their age, and names its keys in the footer', [],
  'the Welcome and Welcome steps rows (five of the seven action rows are read: Toggle theme, New thread, New thread in..., Add project and Restart agent session); settings sections beyond General, Appearance, Chat and Threads; the other thread rows in the stage, “Usage cost filters 1d” and “Settings scoped rows 2d”, and the newest-first order (the test has one thread, “Calendar feed token”, 3h); typing narrowing the list, pull-request rows from two typed characters, “New thread in...” listing the projects and message search (the test types nothing); the search field’s placeholder; the Changes panel behind it with its scope header, the approval card and the rest of the thread.', None),
 'tasks': (ST,
  'tasks: draws the Scheduled tasks page with its New task button and a table of Task, When, Last run and On', [],
  'the stage’s sample rows and strings (“Triage new issues”, “Update dependencies”, “Weekly security audit”, “Changelog draft”, their projects, the When strings such as “Weekdays at 09:00”, “Started 3 hr. ago”, “Started 4 days ago”, “Failed · limit” and the dash): the test reads only the five column heads (the fifth, Actions, is not drawn as a named head in the stage), “Every 30 min” on the fixture’s “Daily review” row, that each row has a switch, an Edit button and a line under its name, and that each Last run starts with a dash, “Started” or “Failed · ”; the check mark and the red of a failed run; the empty state having no header button; the “done” and “Needs you” states (Planned); the sidebar.', None),
 'task-new': (ST,
  'task-new: the New scheduled task form asks for a name, what to do, a project and a schedule, and At a time adds the time and the days', [],
  'the 07:00 default (the stage draws 07:00; the test reads 09:00 after At a time is chosen); the filled-in values (“Weekly dependency check”, the instruction text, the project orbyn-planner) and an enabled Save task (the test reads Save task as disabled on an empty form); which days are checked and “none means every day” beyond the group name; the follow-up fields of From a webhook and After another thread (only the four options are read); the page behind the dialog and the sidebar.', None),
 'thread-tools': (TT,
  'thread-tools: lists the groups with their counts, each entry with its line and a status word, no switches, and Skills with Open Skills', [],
  'the group counts other than Skills (39): Built-in 11 is drawn (the fixture gives 3), and Orbyn 5, Your MCP servers 2, Connectors 2 and Plugins 1 are not read; the rows postgres-dev (drawn as “9 tools”; the fixture’s line is “Read-only queries on the dev database”), Google Drive and orbyn-skills; the gear button, the link “Tools and connectors settings” and groups collapsing; the card row of the Details popover with its chevron and second line (the test renders only the tab); the avatar “C”; the stage’s thread text, composer line, sidebar and side-panel strip.', None),
 'thread-tools-problem': (TT,
  'thread-tools-problem: a failed server says why with Details, a connector offers Sign in, and the card row names both on its second line', [],
  'the card row: the frame does not draw it (the test reads “1 needs sign-in · 1 failed” in the class tg-card-bad, which stands for red, and no amber case here); the tinted rows on the two entries (CSS); the github line as drawn, “26 tools · repos, issues and pull requests” (the thread-tools test reads that row as exactly “Repos, issues and pull requests”); the postgres-dev line “Read-only queries on the dev database”; that Sign in opens the provider’s page (the test reads the link’s href, https://claude.ai/settings/connectors, and clicks nothing); “Check again lives in Settings” and nothing retrying by itself; the counts Built-in 11, Orbyn 5, Connectors 2, Plugins 1 and Skills 39 and their rows; the stage’s thread text, composer line and sidebar.', None),
 'thread-tools-codex': (TT,
  'thread-tools-codex: leaves out the built-in group with one quiet line, counts a starting entry beside the ready ones, and names Codex in the header', [],
  'the time in “Codex · checked 14:02” (the test reads “Codex · checked”) and the refresh button; the card row: the frame does not draw it (the test reads “8 ready · 1 starting” and “1 needs sign-in” in the class amb, which stands for amber); the lines of filesystem (“14 tools · read files in the project”), GitHub, Gmail, Google Calendar and orbyn-skills, and their Ready words; the Sign in button for Gmail (the test reads “Needs sign-in” and the Open Skills link, not a Sign in link); the counts Orbyn 5, Your MCP servers 1, Connectors 3, Plugins 1 and Skills 39; the note naming another unreported group (only “Codex doesn’t report its built-in tools.” is read); the “GPT-5.5” and “X” marks; the stage’s thread text, composer line and sidebar.', None),
 'thread-tools-empty': (TT,
  'thread-tools-empty: before the first run it says nothing was reported and when it fills in, and still offers Skills', [],
  'the card row: the frame does not draw it (the test reads “Shown once this engine has run” on it, and plain grey is not asserted); the “Not reported by {Engine}” state and its sentence (not tested); the tab’s look; the stage’s thread text, composer line and sidebar.', None),
 'thread-tools-loading': (TT,
  ['thread-tools-loading: draws no skeleton for a quick answer, a skeleton after 400 ms, and the rows when it arrives',
   'thread-tools-loading: when the engine does not answer the tab says so with Try again, and the card row says it could not read'], [],
  'the group names staying while the skeleton shows (the test reads the class tg-skel and, after the answer, the region “Your MCP servers”); the look of the skeleton; the grey bar in place of the count on the card row (the test does not render the card row while loading); the reason under “Couldn’t read the tools.” (the test’s message “Claude did not answer.” is not read); the failure state and the card row “Couldn’t read” are asserted by the second test but this stage draws neither; “Claude Code · reported when this run started” while waiting; the stage’s thread text, composer line and sidebar.', None),
 'shell-console': (SH,
  'shell-console: draws the sidebar, the thread with its Details, Terminal and side panel buttons, and a side panel that starts with no tabs and opens them from +', [],
  'the empty panel’s text (“Nothing open”, “Add a tab with +, or open a file from the left bar.”) and its three choices Changes, Browser and Tools (the test reads no tablist and the open + menu, not the empty state); the + menu is read for five names only, Changes, Browser, Activity, Side chat and Tools, so the list may hold more entries (the test checks that Details is absent, not that Review and Crew are, nor the order or the length); the icon tabs in fixed slots, their hover names, the active tab’s line and its ⋯ menu; the thread in the stage (the test opens t-done: the waiting approval card, “Waiting for you” and the thread text are not read); the terminal drawer (only the Terminal button is read); the sentences on project icons, the collapse chevron, Snooze and Settle, dimmed pickers and the sidebar’s resizing (its separator values are read by the shell-project-controls test; double click and keeping the width are not).', None),
 'shell-reading': (SH,
  'shell-reading: folds the sidebar away, keeps its toggle in the title bar beside back and forward, and floats the side panel as a drawer headed by Back to thread', [],
  'the float itself: the panel stays data-mode="docked" in the test and the Reading layout’s CSS floats it; the 680 px column, the roomier lines and the larger type; the 44 px title bar on one centre line and the traffic lights; Git and Details looking the same and a button filled only while its panel is open; Maximise filling the window and Close (only the three button labels and the order are read; Back to thread is clicked); the title, branch and status in the bar and the More button; “on a wide window” (the test sets a 1400 px viewport but asserts no width rule); reopening the sidebar from the toggle; the stage’s thread text and approval card (the test opens t-done).', None),
 'shell-ledger': (SH,
  'shell-ledger: lists the threads by what they need under Needs you, Failed, Running and Done today, keeps the nav below them, and has no side panel', [],
  'the rows in the stage and their reasons and chips (“Project icon picker approval”, “Fix login redirect question”, “Rebuild search index terminal”, “Flaky E2E shard planner”, “Usage cost filters”, “Calendar feed token planner”, “Footer links site”) and the group counts (the test strips the digits); the title-bar count “3 waiting on you” (the test reads the words “waiting on you”, not the number or the wording for one thread); the Needs you strip above the transcript (“Needs you · Install browser-image-compression”, Show); the Details popover; the thread text and the approval card, which the test opens as t-approval but does not read; denser rows, the title having priority over the chip, Snooze and Settle floating on hover, the saved order and drag; the “Pull requests” link is read below the groups, and the other nav links (Crew, Preview, Usage, Settings) are not.', None),
 'shell-thread-row-actions': (SB,
  'shell-thread-row-actions: every thread row carries Snooze and Settle after its age, the open row too, and the title keeps its own span', [],
  'the hover and focus reveal (the test reads that the two buttons are in each row after the age, with the tooltips “Snooze” and “Settle”; whether they are hidden at rest is CSS and is not read); the soft fade and the floating over the right edge; the open row’s status staying visible at rest; the strip staying on for rows selected together; swipe left and long-press on touch; the context menu and the thread header’s ⋯ menu; the stage’s four example rows and captions (“Usage cost filters” under the pointer, “Settings scoped rows 2d”: the test renders two threads in one project), the thread view and the sidebar around them.', None),
 'shell-project-controls': (SB,
  'shell-project-controls: Projects get search, filter and add buttons, a chosen-icon or swatch per project, and a New thread in project plus', [],
  'the chosen icon (the fixture project has none: the test reads the colour swatch on orbyn-engineering, while the stage draws a chosen icon there and on orbyn-engine); the 8 px size of the swatch; the collapse chevron on hover and the keyboard-focus rings on the add button and on the plus (not simulated); the plus on orbyn-planner and its tooltip (only the plus of orbyn-engineering is read) and the third project orbyn-engine (the test has two projects); “Projects” as a label; the resize rail being invisible at rest; the Changes panel behind it with its scope header, and the stage’s thread text and approval card.', None),
}
ORDER = list(FRAMES)
GUARD_UNTOUCHED = ['plan', 'thread-details-reading']

def apply(sec, fid):
    path, title, edits, gaps, cite = FRAMES[fid]
    m = re.search(r'<h2>((?:(?!</h2>).)*)</h2>', sec)
    if not m or 'sbb-label' in m.group(0): fail('%s: h2 missing or already labelled' % fid)
    sec = rep(sec, m.group(0), '<h2>' + m.group(1) + BETA + '</h2>', fid)
    for o, n_ in edits: sec = rep(sec, o, n_, fid)
    if sec.count('</h2><p>') != 1: fail('%s: caption does not follow the h2' % fid)
    if 'Beta (jsdom-tested' in sec: fail('%s: already has a Beta caption' % fid)
    if cite is None:
        titles = [title] if isinstance(title, str) else title
        for t in titles:
            if not t.startswith(fid + ': '): fail('%s: title does not start with the frame id' % fid)
        cite = path + ', ' + ' and '.join('‘%s’' % t for t in titles)
    head = 'Beta (jsdom-tested; %s). Not asserted: pixels, colours, motion; %s ' % (cite, gaps)
    sec = sec.replace('</h2><p>', '</h2><p>' + head, 1)
    pe = sec.index('</p>', sec.index('</h2>'))
    return sec[:pe].rstrip() + ' ' + PIN + sec[pe:]

def main():
    page = rd(P1); orig = page
    done = 0
    for fid in ORDER:
        m = find(page, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        page = page[:m.start()] + apply(sec, fid) + page[m.end():]
    if done == len(ORDER): print('Pass 414: already applied'); return
    if done: fail('partly applied')
    if bad(page) != bad(orig): fail('HTML balance changed')
    if dups(page) - dups(orig): fail('new duplicate ids')
    if page.count(BETA) != orig.count(BETA) + len(ORDER): fail('Beta label count is not +%d' % len(ORDER))
    if page.count(PIN) != len(ORDER): fail('pin count')
    for fid in GUARD_UNTOUCHED:
        for m0 in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % fid, orig, re.S):
            if m0.group(0) not in page: fail('%s changed' % fid)
    if len(page.encode()) > 16600000: fail('page 1 too large')
    print(os.path.basename(P1), len(orig.encode()), '->', len(page.encode()))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as fh: fh.write(page)
main()
