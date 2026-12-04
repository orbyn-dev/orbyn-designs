#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 413: fifteen frames are Beta after app #2551 (quit, quit-twice, connect-agent, connect-agent-ready, add-project, add-project-new, add-project-clone, trust, no-projects, new-thread, dialog-switch-branch, dialog-switch-branch-create, dialog-base-directory, dialog-base-directory-empty, dialog-base-directory-error), and update-notes and update-notes-library, already Beta, also cite the new test. Page 1 only. layout-minimum, startup-*, update-current and the Planned frames stay as they are. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 413 (app origin/main 9733bdd34).'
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
def fail(m): print('Pass 413: '+m); sys.exit(1)
def find(text, i):
    for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, text, re.S):
        if 'Moved to <a' not in m.group(0): return m
    fail('missing section '+i)
def rep(sec, old, new, fid):
    if sec.count(old) != 1: fail('%s: expected 1 of %r, found %d' % (fid, old[:80], sec.count(old)))
    return sec.replace(old, new)

BETA = '<span class="sbb-label">Beta</span>'
F = 'web/src/features/'
THREAD = 'the thread page behind the dialog (sidebar, “Fix login redirect”, the approval card, the Changes panel and its “Planned” Create pull request tag)'
# id: (test file, exact test title, h2 text, caption edits, frame-specific gaps)
FRAMES = {
 'quit': (F+'workspace/app-chrome/QuitConfirmation.test.tsx',
  'quit: Hold ⌘Q draws the key, the title, the working-agent note and the filling meter',
  'Quit while agents run', [],
  'only that the meter element is drawn, not its fill or its animation; the overlay’s position; the macOS-only gate (no test shows ⌘Q doing nothing outside macOS or outside the desktop app); the notes for no agent and for one agent (the test counts 2 agents); that Quit at once shows no dialog (a separate test reads it, not this frame test) and that the Quit menu item quits at once; and ' + THREAD + '.'),
 'quit-twice': (F+'workspace/app-chrome/QuitConfirmation.test.tsx',
  'quit-twice: Press ⌘Q twice draws the key, the title and the stop note, with no meter',
  'Quit while agents run, press twice', [],
  'the second press quitting and Hold mode’s second press restarting the hold (no test presses twice); the overlay’s position; the macOS-only gate; the note for no agent (the test counts 2 agents); and ' + THREAD + '.'),
 'connect-agent': (F+'onboarding/WelcomeWizard.test.tsx',
  'connect-agent: lists Claude Code ready, Codex with its sign-in command and the ACP registry, with Check again, Back and Continue',
  'Connect an agent', [],
  'the sidebar behind the page; the three stepper dots (only the name “Step 1 of 3” is read); the agent tiles; what Open and Copy do (the test reads that the Copy button exists); that signing in stays in the agent’s own CLI; “Not installed” with “Install X, then check again.” (read only as engineReadiness text in a unit test, not drawn by this test) and “Looking for agents…” (read by welcome-agents-checking); and “Copied”.'),
 'connect-agent-ready': (F+'onboarding/WelcomeWizard.test.tsx',
  'connect-agent-ready: with every agent ready there is no Check again, and Continue is the forward step',
  'Connect an agent: everything found', [],
  'the heading “Connect an agent”, “Step 1 of 3”, the stepper dots and “Pick at least one. You can add more in Settings · Providers.” (this test reads only the three rows, Check again, Back and Continue); the sidebar behind the page; the agent tiles; and what Open does.'),
 'add-project': (F+'workspace/palette/AddProjectPalette.frames.test.tsx',
  "add-project: filters the typed folder's subfolders with Git or Folder, then New project, Clone a repository and Browse this computer",
  'Add a project', [],
  'the active-row highlight (the stage draws the first folder row selected; the test reads no selection); the outcome of Browse this computer (only its ⌘O or Ctrl O hint is read) and of pressing a folder row, New project or Clone a repository from this view; that a typed folder is added in place and not copied; and the sidebar behind the palette (projects, threads, counts).'),
 'add-project-new': (F+'workspace/palette/AddProjectPalette.frames.test.tsx',
  'add-project-new: names the folder, says where it is created, and offers Cancel and Create project',
  'Add a project: New project', [],
  'the Icon row, Automatic and Choose (built, and read by other tests, NewProjectDialog.noPublish.test.tsx and AddProjectPalette.publish.test.tsx, but not by this frame test); where the base-directory Change link leads (the test reads that a link named Change is visible); the case with no base directory chosen; and the sidebar behind the dialog.'),
 'add-project-clone': (F+'workspace/palette/AddProjectPalette.frames.test.tsx',
  'add-project-clone: takes a Git URL or owner/name, says where it is cloned and offers Cancel and Clone',
  'Add a project: Clone a repository', [],
  'the case with no base directory set (the hint then says “your base directory” and the test always sets one); the clone itself and the progress row in the sidebar (no clone is started); and the sidebar behind the dialog.'),
 'trust': (F+'onboarding/TrustFolder.test.tsx',
  'trust: the page asks Trust orbyn-engine?, warns what agents may do, shows the Path and offers Don’t trust and Trust folder',
  'Trust this folder', [],
  'that the folder is asked about only once (the test draws the page and does not reopen it); the sidebar behind the page; and the other surface, the repos TrustDialog, which has its own test with no frame claim and is not cited here. A browser tab without the person key says the desktop app is needed (a separate test).'),
 'no-projects': (F+'onboarding/NoProjects.frames.test.tsx',
  'no-projects: draws the empty home with its one clear action and the two other ways in',
  'No projects yet', [],
  'that Add a folder is drawn as the primary action (the test reads the three buttons in order, New project, Clone a repository, Add a folder, and that each opens its add-project view, not their styles); the descriptions in the caption’s parentheses (the stage draws none); and the sidebar behind the page.'),
 'new-thread': (F+'onboarding/DraftViewFrame.test.tsx',
  'new-thread: asks what to build in the project, offers the suggestions, the message box, the checkout and the access mode',
  'New thread', [],
  'the checkout row is only half covered: the test mocks useDraftCheckout (no worktree), so it reads the button named “Current checkout” with a menu, but not the branch text “main” and not the This worktree or New worktree labels; the model and effort pills (“Opus 5.5”, “High”: the test mocks no model defaults and reads neither); “or start without a project”; that the suggestions only fill the message; the closed side panel; and the sidebar behind the page.'),
 'dialog-switch-branch': (F+'thread/GitControl.test.tsx',
  'dialog-switch-branch: lists the current branch first with Current, then the others with Remote only, the hint and the close X',
  'Dialog without a footer: Switch branch',
  [(' Ahead counts: Planned, waits on an app PR. The build draws none (thread/GitControl.tsx).', '')],
  'the check icon on the current row (only the row’s text and that it is disabled are read); the backdrop and Escape rule and focus returning to the opener (no test closes the dialog); that choosing a row switches and closes; the “2 ahead” count; the Changes panel behind it (Working tree, “+4 −3”, main to fix/login) and the rest of ' + THREAD + '.'),
 'dialog-switch-branch-create': (F+'thread/GitControl.test.tsx',
  'dialog-switch-branch-create: a name that matches no branch ends the list in a Create row with Enter and the create hint, and keeps the close X',
  'Switch branch: create a branch', [],
  'the Create row beside partial matches (the test types “fix/login-2”, which no branch contains, so no match is listed; “fix” against “fix/login” is not tried; another test of the file presses Enter and reads the create call); the plus icon; the backdrop and Escape rule; and ' + THREAD + '.'),
 'dialog-base-directory': (F+'settings/projects/BaseDirectoryDialog.test.tsx',
  'dialog-base-directory: draws the intro, Up one level, the editable path, the folder rows with chevrons, Cancel focused and Use this folder, and no close X',
  'Dialog with a footer: Base directory', [],
  'the focus ring and the dialog width; that the fixture path is ~/Documents/Github-frame-a while the stage draws ~/Documents/Github; that a row opens its folder, that a typed path jumps on Enter (read by other tests of the file) and on leaving the field (not read); the chevrons are counted as two icons per row, not seen; and ' + THREAD + '.'),
 'dialog-base-directory-empty': (F+'settings/projects/BaseDirectoryDialog.test.tsx',
  'dialog-base-directory-empty: says No folders here. and keeps Use this folder enabled',
  'Base directory: empty folder', [],
  'the focus ring and the dialog width; that the fixture path is ~/Documents/Github-frame-b while the stage draws ~/Documents/Github; the intro line (read by the first frame test, not this one); and ' + THREAD + '.'),
 'dialog-base-directory-error': (F+'settings/projects/BaseDirectoryDialog.test.tsx',
  'dialog-base-directory-error: says Couldn’t read this folder. with Try again, and Use this folder is disabled',
  'Base directory: couldn’t read the folder', [],
  'the empty path field and the disabled Up one level after a failed first browse (this test reads neither; “Use this folder” disabled and “Try again” are read, and a separate test shows Try again recovering); the focus ring and the dialog width; the intro line; and ' + THREAD + '.'),
}
ORDER = list(FRAMES)

# Already Beta: keep the label, add the new test to the cited tests.
OLD = "App.test.tsx: ‘expands What’s new for rows with an update: app notes and the incoming library changes’). "
APP = 'web/src/app/App.test.tsx: ‘expands What\'s new for rows with an update: app notes and the incoming library changes’ and ‘%s’). Not asserted: pixels, colours, motion; %s '
PILL = 'the sidebar pill wording “App 1 · Engines 2 · Library 1” and its accessible name (the test data has one engine, so the tests read “App 1 · Engines 1 · Library 1” and “1 app, 1 engine, 1 Skills library”)'
EXTEND = {
 'update-notes': ('update-notes: opening What’s new on the app row shows its release notes inline and leaves the other rows collapsed',
  PILL + '; the stage’s Goose row and its versions (0.42.1 → 0.43.0, 2.1.318 → 2.1.320: the test data reads 0.1.0 → 0.2.0 and 2.1.14 → 2.1.20); the three release-note lines (the test reads “Faster thread loading” and “Fixes terminal resize on Windows”); markdown rendering and the missing “Release notes” label; the 8-character library versions (read only by the library frame test); the dialog growing; “Restarts the app”, “Not now” and “Update everything” (read by update-current, not here); and ' + THREAD + '.'),
 'update-notes-library': ('update-notes-library: opening What’s new on the Skills library row lists the count, then each change with its short id',
  PILL + '; the stage’s three changes, “3 new changes” and “1b7e4d92” (the test lists two changes, “a1b2c3d Add statechart review guidance” and “d4e5f6a Tighten worktree cleanup rules”, and the row “8ede3c40 → a1b2c3d0”), so the 7-character ids and the 8-character versions are asserted but not the stage’s sample text; the Goose row and its versions; markdown rendering; the dialog growing; and ' + THREAD + '.'),
}

def apply(sec, fid):
    path, title, h2t, edits, gaps = FRAMES[fid]
    sec = rep(sec, '<h2>%s</h2>' % h2t, '<h2>%s%s</h2>' % (h2t, BETA), fid)
    for o, n_ in edits: sec = rep(sec, o, n_, fid)
    if sec.count('</h2><p>') != 1: fail('%s: caption does not follow the h2' % fid)
    if 'Beta (jsdom-tested' in sec: fail('%s: already has a Beta caption' % fid)
    head = 'Beta (jsdom-tested; %s, ‘%s’). Not asserted: pixels, colours, motion; %s ' % (path, title, gaps)
    sec = sec.replace('</h2><p>', '</h2><p>' + head, 1)
    pe = sec.index('</p>', sec.index('</h2>'))
    return sec[:pe].rstrip() + ' ' + PIN + sec[pe:]

def extend(sec, fid):
    title, gaps = EXTEND[fid]
    if sec.count('sbb-label">Beta<') != 1: fail('%s: expected the Beta label' % fid)
    sec = rep(sec, OLD, APP % (title, gaps), fid)
    pe = sec.index('</p>', sec.index('</h2>'))
    return sec[:pe].rstrip() + ' ' + PIN + sec[pe:]

def main():
    page = rd(P1); orig = page
    done = 0
    for fid in ORDER + list(EXTEND):
        m = find(page, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        page = page[:m.start()] + (apply(sec, fid) if fid in FRAMES else extend(sec, fid)) + page[m.end():]
    if done == len(ORDER) + len(EXTEND): print('Pass 413: already applied'); return
    if done: fail('partly applied')
    if bad(page) != bad(orig): fail('HTML balance changed')
    if dups(page) - dups(orig): fail('new duplicate ids')
    if len(page.encode()) > 16600000: fail('page 1 too large')
    print(os.path.basename(P1), len(orig.encode()), '->', len(page.encode()))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as fh: fh.write(page)
main()
