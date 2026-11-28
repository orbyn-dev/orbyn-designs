#!/usr/bin/env python3
"""Engineer, pass 222: Take control for a browser preview (parity H16), plan mode gone (B66) and the lead's rulings on the explorer frames of pass 221.

Read against the app (origin/main 929bda5ce, via git fetch and git show only; see audit/pass-222-h16-b66.md for every claim, test title and verdict).

  engineer-designs.html:
    H16  7 existing frames pb-h16-* get a true caption and label (Beta only for the Hand button and its refusal; the agent footer, the pause and the hand-back notice are Planned),
         the three that drew the agent's pointer as a blue circle now draw the cue the app draws (arrow and click ring, AgentCursor.tsx);
         3 new frames: pb-h16-agent-cursor (what the app shows today, Beta), pb-h16-error-back, pb-h16-refused-input (Planned).
    B66  frame `plan` (Removed) names the evidence; a scan of all three artifacts found no other plan entry to redraw.
    R1   explorer-op-refused-gone says "That file or folder was not found."; the menus and the keyboard frame drop the Cmd+Backspace shortcut (Delete only opens the confirmation);
         3 new frames for drag to move: explorer-op-drag-file, -drag-inside, -drag-large (Planned).
  crew-designs.html and components.html: nothing to change (no Take control frame, no plan entry), so there is no fix_crew_pass_222.py.

Idempotent: does nothing once the pin "Pass 222 (app origin/main 929bda5ce)" is in engineer-designs.html. --out-eng PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed and new sections identical; ids of existing sections and their order stable; each new section sits after its closest
sibling and has a table of contents entry."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


E = open(P_ENG, encoding='utf-8').read()
PIN = 'Pass 222 (app origin/main 929bda5ce)'
if PIN in E:
    print('already applied: nothing to do')
    sys.exit(0)

S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S)}
TOC = re.search(r'<nav class="toc".*?</nav>', E, re.S).group(0)
NOT_RUN = 'Read from the source with git show; the app was not run.'


def sub1(s, old, new):
    assert s.count(old) == 1, (old[:90], s.count(old))
    return s.replace(old, new)


def caption_of(s):
    return re.search(r'<p>.*?</p>', s, re.S)


def set_caption(s, text):
    cap = caption_of(s)
    return s[:cap.start()] + '<p>' + text + '</p>' + s[cap.end():]


def add_to_caption(s, extra):
    cap = caption_of(s)
    p = cap.group(0)
    return s[:cap.start()] + p[:-len('</p>')].rstrip() + ' ' + extra + ' ' + PIN + '.</p>' + s[cap.end():]


def set_label(s, old, new):
    assert s.count('<span class="sbb-label">%s</span>' % old) == 1
    return s.replace('<span class="sbb-label">%s</span>' % old, '<span class="sbb-label">%s</span>' % new)


# ================================================================================================ H16
SERVICE = ('Service: a tab’s control is one of two words, “human” while a person holds the page and “none” otherwise (PreviewTab.control, tabs.rs set_control), the same for every window that lists the tab; '
           'there is no agent-held, paused or handing-back state. Input needs the person to hold the page, else the service answers 400 “Take control of this page first.” '
           '(crates/orbynd/tests/preview.rs a_tab_streams_frames_and_a_person_must_take_it_to_click asserts the 400, not the sentence). '
           'An agent acts on a page with orbyn_preview_act (click, type, scroll) and orbyn_preview_evaluate behind the tool approval; those calls never read the control word, so taking control does not pause them '
           '(docs/architecture.md: taking control “does not suspend approved agent actions”; crates/orbynd/tests/preview.rs a_page_is_read_and_driven_by_an_agent).')
TAIL = ' Sample: names and page are examples. ' + NOT_RUN + ' ' + PIN + '.'
CTRL_TEST = 'web/src/features/panels/browser/BrowserPanel.control.test.tsx'

CAP = {}
CAP['pb-h16-human-hold'] = (
    'Beta',
    'Beta. With no agent on the page, Take control holds it for the person: the Hand button shows pressed, its label becomes Give control back, and the page takes clicks, keys, paste and the wheel '
    '(PageView.tsx forwards input only while the tab says human). Pressing it again gives control back; a quick second press sends nothing. The control word belongs to the tab, not to a window: '
    'every window that lists the tab shows it pressed once its list catches up, so this is not “this window only”. Web test: ' + CTRL_TEST + ' “says Give control back, pressed, while the person holds the page, and sends the hand-back once”. '
    + SERVICE + TAIL)
CAP['pb-h16-error'] = (
    'Beta',
    'Beta. If the service does not take the request, the panel says so in a red line under the address row, the Hand button stays unpressed and the page stays as it was; a double press sends one request. '
    'Web test: ' + CTRL_TEST + ' “shows a red line when taking control is refused, leaves the button unpressed and sends one request for a double press” (the line reads “Couldn’t take control. The service did not answer.”). '
    'The hand-back failing is pb-h16-error-back. ' + SERVICE + TAIL)
CAP['pb-h16-agent-active'] = (
    'Planned',
    'Planned. Two parts, one built. Built: when the agent clicks or scrolls on the page its pointer is drawn on the picture for about 0.7 s (the dwell and the click ring; AgentCursor.tsx, parity H6), '
    'and clears with a new page or a resize; this frame now draws it as the app does, an arrow with a ring, where it drew a blue circle before; what the app shows today is pb-h16-agent-cursor. '
    'Not built: the footer that says an agent is using the page and offers Take control (the Hand button is the only Take control today). The service gives the web no sign that an agent is on a tab '
    '(control is human or none; opened_by only says who opened it), so the footer needs a signal from the service first (parity H16 keeps it Planned). ' + SERVICE + TAIL)
CAP['pb-h16-agent-paused'] = (
    'Planned',
    'Planned, and not what the service does. The frame draws taking control pausing the agent: the footer “Paused. You are in control.” with Hand back (the words of the device panel’s paused footer, device-agent-paused), '
    'the agent’s next call waiting and the thread saying “Waiting for you”. Today nothing pauses: an approved agent click lands while the person holds the page, and the thread shows no waiting. '
    'The pressed Hand button is built (pb-h16-human-hold). The pause itself needs a service change (a wait the agent’s calls honour, a state the tab reports) and a ruling that the pause is wanted; until then this is a proposal. ' + SERVICE + TAIL)
CAP['pb-h16-handed-back'] = (
    'Planned',
    'Planned, and only meaningful with the pause of pb-h16-agent-paused. Hand back (or the pressed Hand button) returns the page; for a few seconds the footer says so with no button and the thread runs again. '
    'Today giving control back only sets the tab’s control to “none”: nothing in the footer or the thread changes, and the agent was never waiting. The pointer is drawn as the app draws it (arrow and ring). ' + SERVICE + TAIL)
CAP['pb-h16-agent-active-narrow'] = (
    'Planned',
    'Planned. In a 320 px panel the footer (pb-h16-agent-active, not built) keeps its text and its button on one line; the address row keeps the page address, Pick, the Hand button and ⋯. '
    'The pointer cue is drawn as the app draws it. ' + SERVICE + TAIL)
CAP['pb-h16-agent-paused-narrow'] = (
    'Planned',
    'Planned, as pb-h16-agent-paused: in a 320 px panel “Paused. You are in control.” and Hand back share one line. The service does not pause agent calls today. ' + SERVICE + TAIL)

CHANGED = {}
for sid, (label, text) in CAP.items():
    CHANGED[sid] = set_caption(set_label(S[sid], 'Beta', label), text)

# the agent's pointer as the app draws it (AgentCursor.tsx: lucide MousePointer2, 20 px, raised fill, primary stroke, one ring per click)
OLD_PTR = re.compile(r'<span style="position:absolute;left:(\d+)px;top:(\d+)px;width:24px;height:24px;border-radius:50%;border:2px solid var\(--blue-solid\);background:var\(--sel\);box-shadow:0 0 0 2px var\(--main\);z-index:2" aria-label="Agent pointer"></span>')
CURSOR_PATH = 'M4.037 4.688a.495.495 0 0 1 .651-.651l16 6.5a.5.5 0 0 1-.063.947l-6.124 1.58a2 2 0 0 0-1.438 1.435l-1.579 6.126a.5.5 0 0 1-.947.063z'


def pointer(m):
    return ('<span class="browser-agent-cursor" data-agent-browser-cursor aria-label="Agent pointer" style="position:absolute;left:%spx;top:%spx;z-index:2;color:var(--blue-solid)">'
            '<span style="position:absolute;left:-2px;top:-2px;width:16px;height:16px;box-sizing:border-box;border:2px solid currentColor;border-radius:50%%;opacity:.35;transform:scale(1.3)"></span>'
            '<svg class="ic" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" style="position:relative;fill:var(--main);stroke:currentColor;stroke-width:2;stroke-linejoin:round;filter:drop-shadow(0 1px 2px rgba(0,0,0,.25))"><path d="%s"/></svg></span>'
            % (m.group(1), m.group(2), CURSOR_PATH))


for sid in ('pb-h16-agent-active', 'pb-h16-handed-back', 'pb-h16-agent-active-narrow'):
    new, n = OLD_PTR.subn(pointer, CHANGED[sid])
    assert n == 1, (sid, n)
    CHANGED[sid] = new

NEW = {}      # id -> (title, label, caption, stage markup)
AFTER = {}    # id -> the existing id it follows

# --- pb-h16-agent-cursor: the agent acts and the person watches (what the app draws today)
src = OLD_PTR.sub(pointer, S['pb-h16-agent-active'])
foot = re.search(r'<div class="pb-foot">.*?</div>', src, re.S)
assert foot and src.count('class="pb-foot"') == 1
body = src[:foot.start()] + src[foot.end():]
body = body[body.index('<div class="stage">'):]
NEW['pb-h16-agent-cursor'] = (
    'Browser panel: an agent clicks while you watch', 'Beta',
    'Beta, for the pointer and the Hand button. While an agent acts on the page (orbyn_preview_act, click or scroll) its pointer is drawn on the picture for about 0.7 s, an arrow and, for a click, one ring (AgentCursor.tsx; '
    'it takes no input, so it cannot get in the way of a person’s). The person is watching: the Hand button is unpressed (“Take control”), the page ignores clicks and keys, and there is no footer. '
    'Web tests: web/src/features/panels/browser/AgentCursor.lifecycle.test.tsx and BrowserPanel.input.test.tsx “keeps the pointer stream and its cue across a navigation of the tab”; '
    'the Hand button is covered by ' + CTRL_TEST + '. The thread rows beside it are samples. ' + SERVICE + TAIL, body)
AFTER['pb-h16-agent-cursor'] = 'pb-h16-human-hold'

# --- pb-h16-error-back: giving control back is refused
body = S['pb-h16-error']
body = body[body.index('<div class="stage">'):]
body = sub1(body, 'Couldn’t take control. The service did not answer.', 'Couldn’t give control back. The service did not answer.')
HOLD = S['pb-h16-human-hold']
pressed = re.search(r'<span class="icb on" role="button" aria-pressed="true" aria-label="Give control back" title="Give control back" style="background:var\(--sel\);color:var\(--t1\)">', HOLD).group(0)
unpressed = '<span class="icb" role="button" aria-pressed="false" aria-label="Take control" title="Take control">'
body = sub1(body, unpressed, pressed)
NEW['pb-h16-error-back'] = (
    'Browser panel: give control back failed', 'Planned',
    'Planned: the same red line under the address row when handing the page back is refused, “Couldn’t give control back.” and the service’s reason; the Hand button stays pressed because the person still holds the page, '
    'and the line goes away on the next successful action. The web has this path (BrowserPanel.tsx handOver) but ' + CTRL_TEST + ' covers only the take-control refusal, so this frame stays Planned until a test names it. ' + SERVICE + TAIL, body)
AFTER['pb-h16-error-back'] = 'pb-h16-error'

# --- pb-h16-refused-input: the person typed into a page they no longer hold
hold_body = HOLD[HOLD.index('<div class="stage">'):]
tip = re.search(r'<div class="menu" role="tooltip" style="right:20px;top:150px;width:auto;padding:5px 9px;font-size:12px;color:var\(--t1\)">Give control back</div>', hold_body)
assert tip
body = hold_body[:tip.start()] + '<div class="toast" role="status" style="width:340px"><span>Couldn’t reach the page. Take control of this page first.</span></div>' + hold_body[tip.end():]
NEW['pb-h16-refused-input'] = (
    'Browser panel: the page is no longer yours', 'Planned',
    'Planned: this window still shows the page as held (its tab list has not caught up) but the service has handed it back, for instance from another window, so a key or click is refused with 400 “Take control of this page first.” '
    'and the panel’s toast says “Couldn’t reach the page.” followed by the service’s sentence (PageView.tsx send). The next tab list read unpresses the Hand button. A window that never took control sends nothing at all (PageView.tsx drops the input), so a plain watcher sees no message. '
    'No web test covers this toast, so it is Planned. ' + SERVICE + TAIL, body)
AFTER['pb-h16-refused-input'] = 'pb-h16-error-back'

# ================================================================================================ B66
CHANGED['plan'] = set_caption(S['plan'],
    'Plan mode is removed: the composer, Labs and the thread no longer have a Plan button, /plan, /default, a Shift+Tab switch, a Plan ready bar or Approve and start (web #900, B66). '
    'The frame keeps its id and is not built. The engine’s own plan output stays: the Plan card in tc-plan and the plan steps in the task list frames (PlanRow.tsx, “Updated plan”). '
    'Pass 222 checked every frame of engineer-designs, crew-designs and components for a Plan toggle or chip, /plan or /default, Shift+Tab, a plan approval card and “Plan” in a mode picker or the slash menu, and found none left to redraw; '
    'the Crew run page’s Plan stage (runpage-*, RunPage.tsx) and the proof’s Plan section (pf-plan) are not plan mode and stay. '
    'Web test: web/src/features/thread/composer/NoPlanMode.test.tsx (no Plan button in the composer bar, Shift+Tab patches nothing, /plan and /default go to the engine as ordinary text, the slash menu hides them even when the service lists them, no Plan in the narrow controls menu, no Plan mode switch in Labs or settings search). '
    'Service: migration 95 (drop_plan_mode.sql) drops the thread’s plan_mode column. ' + NOT_RUN + ' ' + PIN + '.')

# ================================================================================================ R1 rulings
# (1) the not-found sentence
OLD_TOAST = '<span>Couldn’t delete it. file or folder not found</span>'
g = sub1(S['explorer-op-refused-gone'], OLD_TOAST, '<span>Couldn’t delete it. That file or folder was not found.</span>')
g = sub1(g, 'answers “file or folder not found” (its words, lower case and with no full stop; the web’s toast puts them after “Couldn’t delete it.”)',
         'answers “That file or folder was not found.” (the lead’s ruling for pass 222; the service still says “file or folder not found”, lower case and with no full stop, until Engineering 2 changes its text, so the web’s toast, which puts the service’s words after “Couldn’t delete it.”, shows the old words until that lands)')
g = sub1(g, 'the not-found sentence itself is not asserted.', 'the not-found sentence itself is not asserted (a test for the new words belongs with the service change).')
CHANGED['explorer-op-refused-gone'] = add_to_caption(g, 'Pass 222: the sentence is the lead’s ruling.')

# (2) Delete only opens the confirmation; no Cmd+Backspace
DEL_MENU = 'Delete…<span class="k">⌘⌫</span>'
DEL_MENU_NEW = 'Delete…<span class="k">Delete</span>'
m = sub1(S['explorer-op-menu-file'], DEL_MENU, DEL_MENU_NEW)
m = sub1(m, 'Delete… (⌘⌫ on a Mac, Delete elsewhere)', 'Delete… (the Delete key on every system; ⌘⌫ is not used)')
CHANGED['explorer-op-menu-file'] = add_to_caption(m, 'Pass 222: the Delete key only opens the confirmation.')
CHANGED['explorer-op-menu-folder'] = add_to_caption(sub1(S['explorer-op-menu-folder'], DEL_MENU, DEL_MENU_NEW), 'Pass 222: the Delete key only opens the confirmation.')
k = S['explorer-op-keyboard']
k = sub1(k, 'Delete… is ⌘⌫ on a Mac and Delete on Windows and Linux,',
         'Delete… is the Delete key on every system (the key marked delete on a Mac keyboard; ⌘⌫ was proposed and is dropped by the lead’s ruling), and it only opens the confirmation (explorer-op-delete-file, explorer-op-delete-folder), which says the delete is permanent, with no Trash and no undo, and offers only an empty folder for deletion (explorer-op-delete-folder-items),')
k = sub1(k, '<kbd>⌘⌫</kbd> delete…', '<kbd>Delete</kbd> delete…')
CHANGED['explorer-op-keyboard'] = add_to_caption(k, 'Pass 222: ⌘⌫ is dropped.')
for i in ('explorer-op-delete-file', 'explorer-op-delete-open', 'explorer-op-delete-folder'):
    assert 'This can’t be undone.' in S[i] and 'not moved to the Trash' in S[i], i
assert 'Only empty folders can be deleted.' in S['explorer-op-delete-folder-items']
assert 'The folder is empty.' in S['explorer-op-delete-folder']

# (3) drag to move, drawn from explorer-op-refused-gone (tree, editor tab, toast)
BASE = S['explorer-op-refused-gone']


def row(depth, name, extra=''):
    m = re.search(r'<div class="x2r%s" role="treeitem" style="--d:%d"(?: aria-expanded="[a-z]+")?>(?:(?!</div>).)*<span class="nm">%s</span>(?:(?!</div>).)*</div>' % (extra, depth, re.escape(name)), BASE)
    assert m, name
    return m.group(0)


ROW_WEB = row(3, 'web')
ROW_LAST = row(4, 'redirect.test.ts')
FOLDER = '<svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>'
DOC = '<svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg>'
CHEV_R = '<svg class="ic xs chv2" aria-hidden="true"><use href="#i-right"/></svg>'
ROW_COMPONENTS = '<div class="x2r" role="treeitem" style="--d:4" aria-expanded="false">' + CHEV_R + FOLDER + '<span class="nm">components</span></div>'
DROP = 'background:var(--sel);box-shadow:inset 0 0 0 1.5px var(--t2)'
chip = ('<span role="img" aria-label="Dragging redirect.test.ts" style="position:absolute;left:108px;top:13px;z-index:6;display:flex;align-items:center;height:24px;padding:0 8px;border-radius:7px;'
        'background:var(--main);color:var(--t1);font-size:12px;box-shadow:0 6px 18px rgba(0,0,0,.18),0 0 0 1px var(--line2)">redirect.test.ts</span>')
assert ROW_WEB.count('style="') == 1 and ROW_WEB.endswith('</div>')
drop_web = ROW_WEB.replace('style="', 'style="' + DROP + ';', 1)[:-len('</div>')] + chip + '</div>'
TOAST = re.search(r'<div class="toast".*?</div>', BASE, re.S).group(0)
b1 = sub1(sub1(BASE, ROW_WEB, drop_web), TOAST, '')
b2 = sub1(sub1(BASE, ROW_LAST, ROW_LAST + ROW_COMPONENTS), OLD_TOAST, '<span>Couldn’t move it. A folder cannot move inside itself.</span>')
b3 = sub1(BASE, OLD_TOAST, '<span>Couldn’t move it. This folder is too large to move here.</span>')
BODY = {k: v[v.index('<div class="stage">'):] for k, v in (('b1', b1), ('b2', b2), ('b3', b3))}

MOVE = ('Service (crates/orbyn-core/src/project/explorer/write.rs, tests/write.rs): the move action takes the whole new path (here “web/redirect.test.ts” for a file dropped on “web”); it refuses a destination that exists (“The destination already exists.”), '
        'a folder that would land inside itself under any spelling (“A folder cannot move inside itself.”; tests moving_a_folder_into_itself_by_another_spelling_says_so and a_folder_into_itself_is_refused_and_into_a_sibling_of_a_similar_name_is_not, which also moves a folder into a sibling), '
        'a folder over 20,000 entries (“This folder is too large to move here.”; no test), a link, a folder carrying .git, a path outside the checkout and any move while a run or engine console is open in the folder; '
        'one action at a time, audited as file.mutate. There is no undo route: the way back is to drag it back. '
        'Web: no screen calls rpcWritesApi.mutateFile (R1) and nothing in the explorer accepts a drop; a file row of the thread’s own worktree is draggable today only to add it to the message (ExplorerRow.tsx sets the mention payload; a folder row is not draggable), '
        'and no web test covers a move. The toast prefix “Couldn’t move it.” is proposed, after “Couldn’t open it.”.')
NEW['explorer-op-drag-file'] = (
    'Left bar: drag a file onto a folder to move it', 'Planned',
    'Planned: while a file or a folder of the thread’s own worktree is dragged, the folder under the pointer that can take it is drawn as the selected row is, with a 1.5 px ring (here “web”), and the dragged name follows the pointer. '
    'Only folders of the same worktree highlight; a file row, another worktree’s folder, the folder the item is already in and the item’s own folder do not, and dropping there does nothing. Dropping sends one move to the new path inside the folder; the row takes its sorted place, '
    'an open tab follows the file as in explorer-op-rename-open-file, and the tree is read again. Escape cancels the drag before the drop. Not drawn: opening a collapsed folder by hovering, and the drag preview of several rows. ' + MOVE + ' ' + NOT_RUN + ' ' + PIN + '.',
    BODY['b1'])
AFTER['explorer-op-drag-file'] = 'explorer-op-refused-gone'
NEW['explorer-op-drag-inside'] = (
    'Left bar: a folder dropped inside itself', 'Planned',
    'Planned: dragging the folder “auth” onto its own sub-folder “components” (or onto “auth” itself) is refused by the service with “A folder cannot move inside itself.”; nothing moves, the tree stays as it was and the sentence shows in the toast after “Couldn’t move it.”. '
    'The tree cannot tell every spelling of the same place (a case-insensitive disk, a link), so the service decides and the web does not pre-empt it by hiding the drop target. ' + MOVE + ' ' + NOT_RUN + ' ' + PIN + '.',
    BODY['b2'])
AFTER['explorer-op-drag-inside'] = 'explorer-op-drag-file'
NEW['explorer-op-drag-large'] = (
    'Left bar: a folder too large to drop', 'Planned',
    'Planned: the service looks through a folder before moving it and refuses one with more than 20,000 entries, so dragging “web” onto “docs” answers “This folder is too large to move here.”, shown in the toast after “Couldn’t move it.”. Nothing moves. '
    'A file of any size moves like any other. The same toast carries “The destination already exists.” when the folder already holds an item of that name, and “This worktree has an active session.” while a run is going in the folder. ' + MOVE + ' ' + NOT_RUN + ' ' + PIN + '.',
    BODY['b3'])
AFTER['explorer-op-drag-large'] = 'explorer-op-drag-inside'


def section(sid, v):
    title, label, cap, body = v
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s' % (sid, title, label, cap.rstrip(), body)


NEW_SECTIONS = {sid: section(sid, v) for sid, v in NEW.items()}
assert len(NEW) == 6 and len(CHANGED) == 12, (len(NEW), len(CHANGED))
for sid, new in CHANGED.items():
    assert new != S[sid], sid

# ------------------------------------------------------------------------------------------------ assemble the file
out_e = E
for sid, new in CHANGED.items():
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out_e, re.S)
    out_e = out_e[:m.start()] + new + out_e[m.end():]
toc = TOC
for sid in NEW:  # in dependency order: each id follows an existing section or one inserted earlier
    after = AFTER[sid]
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(after), out_e, re.S)
    assert m, after
    out_e = out_e[:m.end()] + NEW_SECTIONS[sid] + out_e[m.end():]
    link = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(after), toc)
    assert link, after
    toc = toc[:link.end()] + '<a href="#%s">%s</a>' % (sid, NEW[sid][0]) + toc[link.end():]
assert out_e.count(TOC) == 1
out_e = out_e.replace(TOC, toc)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text):
    text = re.sub(r'<nav class="toc".*?</nav>', '', text, flags=re.S)
    return re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S))


a, b = sections(E), sections(out_e)
assert imbalance(out_e) == imbalance(E) == (0, 0), (imbalance(out_e), imbalance(E))
assert sorted(set(b) - set(a)) == sorted(NEW) and set(a) <= set(b)
assert [i for i in b if i in a] == list(a), 'order of existing sections changed'
assert sorted(i for i in a if a[i] != b[i]) == sorted(CHANGED)
assert outside(E) == outside(out_e), 'bytes outside the changed and new sections differ'
new_toc = re.search(r'<nav class="toc".*?</nav>', out_e, re.S).group(0)
stripped = new_toc
for sid in NEW:
    stripped = stripped.replace('<a href="#%s">%s</a>' % (sid, NEW[sid][0]), '')
assert stripped == TOC, 'the table of contents changed beyond the new entries'
keys = list(b)
for sid in NEW:
    assert keys[keys.index(AFTER[sid]) + 1] == sid, (sid, AFTER[sid])
    assert new_toc.count('<a href="#%s">' % sid) == 1
    assert imbalance(b[sid]) == (0, 0), sid
    assert b[sid].count('<div class="stage">') == 1 and b[sid].count('class="app ') == 1, sid
    assert b[sid].count(PIN) == 1, sid
    assert re.findall(r'sbb-label">([^<]*)', b[sid]) == [NEW[sid][1]], sid
for i in CHANGED:
    assert imbalance(b[i]) == (0, 0) and b[i].count(PIN) == 1, i
    assert len(re.findall(r'sbb-label">([^<]*)', b[i])) == 1, i
new_ids = [i for sid in NEW for i in re.findall(r' id="([^"]+)"', b[sid])]
assert sorted(new_ids) == sorted(NEW), 'a new section carries an id besides its own'
for i in ('explorer-op-menu-file', 'explorer-op-menu-folder'):
    assert '<span class="k">⌘⌫</span>' not in b[i]
assert '<kbd>⌘⌫</kbd>' not in b['explorer-op-keyboard']
assert 'file or folder not found</span>' not in b['explorer-op-refused-gone']
for i in ('pb-h16-agent-active', 'pb-h16-handed-back', 'pb-h16-agent-active-narrow', 'pb-h16-agent-cursor'):
    assert 'border-radius:50%;border:2px solid var(--blue-solid)' not in b[i] and 'data-agent-browser-cursor' in b[i], i

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out_e)
print('new (%d): %s' % (len(NEW), ', '.join(NEW)))
print('changed (%d): %s' % (len(CHANGED), ', '.join(CHANGED)))
