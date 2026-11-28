#!/usr/bin/env python3
"""Engineer, pass 221: the Files explorer's create, rename and delete (parity R1) and the "Float pages agents open" setting row (H43), each drawn as the app draws its neighbours.

Read against the app (origin/main 929bda5ce, via git fetch and git show only; see audit/pass-221-explorer-ops.md for every claim, test title and verdict).

  engineer-designs.html:
    R1 menus     explorer-op-menu-folder, -menu-file, -menu-worktree.
    R1 create    explorer-op-new-file, -new-file-typing, -new-file-invalid, -new-file-exists, -new-file-created, -new-folder, -new-folder-created.
    R1 rename    explorer-op-rename, -rename-typing, -rename-exists, -rename-open-file.
    R1 delete    explorer-op-delete-file, -delete-open, -deleted-open, -delete-folder, -delete-folder-items.
    R1 refused   explorer-op-refused-session, -refused-link, -refused-large, -refused-gone.
    R1 keys      explorer-op-keyboard.   R1 narrow  explorer-op-narrow.
    H43          s-x-chat-float-off, s-x-chat-float-on (Settings > Chat; the app has no Browser-section row for it).
  3 existing frames get one sentence each, no redraw: explorer-file-menu, explorer-keyboard, browser-float-agent.

Idempotent: does nothing once the pin "Pass 221 (app origin/main 929bda5ce)" is in engineer-designs.html. --out-eng PATH writes there and leaves the artifact alone.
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
PIN = 'Pass 221 (app origin/main 929bda5ce)'
if PIN in E:
    print('already applied: nothing to do')
    sys.exit(0)

S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S)}
TOC = re.search(r'<nav class="toc".*?</nav>', E, re.S).group(0)
NOT_RUN = 'Read from the source with git show; the app was not run.'


def caption_of(s):
    return re.search(r'<p>.*?</p>', s, re.S)


# ------------------------------------------------------------------------------------------------ pieces of the existing explorer frame (explorer-file-tab)
BASE = S['explorer-file-tab']
NARROW = S['explorer-narrow']
KBD = S['explorer-keyboard']
STAGE_HEAD = BASE[BASE.index('<div class="stage">'):BASE.index('<div class="x2tree"')]
STAGE_HEAD_N = NARROW[NARROW.index('<div class="stage">'):NARROW.index('<div class="x2tree"')]
assert STAGE_HEAD.count('grid-template-columns:224px') == 1 and STAGE_HEAD_N.count('grid-template-columns:180px') == 1
MID = BASE[BASE.index('<div class="nav" style="margin-top:auto">'):BASE.index('<aside class="panel">')]
assert MID == NARROW[NARROW.index('<div class="nav" style="margin-top:auto">'):NARROW.index('<aside class="panel">')]
_p0 = BASE.index('<aside class="panel">')
PANEL = BASE[_p0:BASE.index('</aside>', _p0) + len('</aside>')]
# the base draws a Planned bar for changed lines; these frames are not about it
PANEL = re.sub(r'<b style="position:absolute;left:6px[^>]*></b>', '', PANEL)
PANEL = re.sub(r'<span class="st planned" style="position:absolute[^>]*>.*?</span>', '', PANEL)
PANEL = PANEL.replace(' pd-chg', '')
assert 'Planned' not in PANEL and 'pd-chg' not in PANEL and PANEL.count('redirect.ts') == 4, PANEL.count('redirect.ts')
MID = MID.replace('class="pick" style="opacity:.6"', 'class="pick"')   # the dimmed pickers fall below 4.5:1; these frames draw them undimmed
assert 'opacity:.6' not in MID
TAIL = '</main></div>%s</div></div></section>'

TREE_OPEN = '<div class="x2tree" role="tree" aria-label="Projects, worktrees and files">'
_a = BASE.index(TREE_OPEN)
_b = BASE.index('<div class="x2r" role="treeitem" style="--d:3"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-down"/></svg><svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg><span class="nm">auth</span>')
HEAD_ROWS = BASE[_a:_b]                       # project, Threads, three threads, Worktrees, main, fix/login
_c = BASE.index('<div class="x2r" role="treeitem" style="--d:2"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-right"/></svg><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg><span class="nm">feat/crew-map</span>')
TAIL_ROWS = BASE[_c:BASE.index('<div class="nav" style="margin-top:auto">')]
N_HEAD = HEAD_ROWS.count('class="x2r') + HEAD_ROWS.count('class="nav sub')
assert N_HEAD == 8, N_HEAD
assert TAIL_ROWS.endswith('</div>') and TAIL_ROWS.count('role="treeitem"') == 3
# the tree's own closing tag is the last </div> of TAIL_ROWS


def ic(name, cls='sm'):
    return '<svg class="ic %s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, name)


def chev(open_):
    return '<svg class="ic xs chv2" aria-hidden="true"><use href="#i-%s"/></svg>' % ('down' if open_ else 'right')


def row(d, label, kind='file', open_=False, on=False, foc=False, mopen=False, letter=None, extra_cls='', dim=False):
    cls = 'x2r' + (' on' if on else '') + (' foc' if foc else '') + (' mopen' if mopen else '') + extra_cls
    lead = (chev(open_) + ic('folder')) if kind == 'dir' else ic('doc')
    tail = '<span class="xm %s">%s</span>' % (letter.lower(), letter) if letter else ''
    return '<div class="%s" role="treeitem" style="--d:%d"%s>%s<span class="nm">%s</span>%s</div>' % (
        cls, d, ' aria-expanded="%s"' % ('true' if open_ else 'false') if kind == 'dir' else '', lead, label, tail)


def note(d, text):
    return '<div class="x2r" style="--d:%d"><span class="nm t3">%s</span></div>' % (d, text)


SEL = 'background:color-mix(in srgb,var(--blue) 32%,transparent);border-radius:2px'
CARET = '<span aria-hidden="true" style="width:1px;height:13px;background:var(--t1);display:inline-block;margin-left:1px"></span>'


def field(d, kind, label, text='', selected='', err=False, caret=True, end=False):
    """The inline name field, in the row's own place: the row's icon, then a field the width of the row (the Devices tab rename's idiom)."""
    lead = ic('folder') if kind == 'dir' else ic('doc')
    border = 'var(--red)' if err else 'var(--t2)'
    inner = ('<span style="%s">%s</span>' % (SEL, selected) if selected else '') + text + (CARET if caret else '')
    if kind == 'dir':
        lead = '<span style="width:11px;flex:none" aria-hidden="true"></span>' + lead
    return ('<div class="x2r" role="treeitem" style="--d:%d">%s<span role="textbox" aria-label="%s"%s style="flex:1;min-width:0;display:flex;align-items:center;height:20px;padding:0 6px;%s'
            'border-radius:6px;background:var(--main);color:var(--t1);border:1px solid %s;box-shadow:0 0 0 3px var(--sel);overflow:hidden;white-space:nowrap">%s</span></div>'
            % (d, lead, label, ' aria-invalid="true"' if err else '', 'justify-content:flex-end;' if end else '', border, inner))


def err_row(d, text):
    return ('<div class="x2banner err" role="alert" style="margin:2px 6px 4px calc(8px + %d * 13px);padding:5px 8px 6px;font-size:11.5px"><span class="berr">%s</span></div>' % (d, text))


def tree(auth_rows, below=None, auth_open=True, mopen_cur=False):
    """The project as explorer-file-tab draws it, with the folder `auth` of the open thread's own worktree opened on `auth_rows`."""
    if below is None:
        below = row(3, 'web', 'dir') + row(3, 'docs', 'dir') + row(3, 'AGENTS.md') + row(3, 'package.json')
    return HEAD_ROWS + row(3, 'auth', 'dir', open_=auth_open) + auth_rows + below + TAIL_ROWS


AUTH = [row(4, 'redirect.ts', letter='M', on=True), row(4, 'redirect.test.ts', letter='M'), row(4, 'session.ts')]
Y0 = 341      # top of the first tree row in the 864 px window (checked by eye on the render)
PITCH = 25


def menu(idx, items, label, indent=2, width=244):
    height = 10 + sum(9 if it == '-' else 31 for it in items)
    top = Y0 + (idx + 1) * PITCH + 3
    if top + height > 850:   # no room under the row: the menu opens above it, as every menu does
        top = Y0 + idx * PITCH - height - 3
    out = '<div class="menu" role="menu" aria-label="%s" style="left:%dpx;top:%dpx;width:%dpx">' % (label, indent, top, width)
    for it in items:
        if it == '-':
            out += '<div class="msep"></div>'
            continue
        name, icon, key = it[:3]
        red = len(it) > 3 and it[3] == 'red'
        out += '<div class="mi%s" role="menuitem" tabindex="0">%s%s<span class="k">%s</span></div>' % (' red' if red else '', ic(icon), name, key)
    return out + '</div>'


def toast(text):
    return '<div class="toast" role="status" style="width:340px"><span>%s</span></div>' % text


def dialog(title, body, buttons, kvs=()):
    card = ''
    if kvs:
        card = '<div class="card" style="gap:4px">%s</div>' % ''.join('<div class="kv"><span>%s</span><b>%s</b></div>' % kv for kv in kvs)
    return ('<div class="scrim"><div class="dlg" role="alertdialog" aria-label="%s" style="width:460px"><h4>%s</h4><p>%s</p>%s<div class="acts">%s</div></div></div>' % (title, title, body, card, buttons))


FOCUS = 'outline:2px solid var(--t1);outline-offset:2px'
CANCEL = '<span class="ghost" role="button" style="%s">Cancel</span>' % FOCUS
OK_ONLY = '<span class="btn" role="button" style="%s">OK</span>' % FOCUS


def delete_btn(text='Delete'):
    return '<span class="danger" role="button">%s</span>' % text


# ------------------------------------------------------------------------------------------------ the file tab's editor, in the states these frames need
def panel(name='redirect.ts', body=None, unsaved=False):
    p = PANEL.replace('redirect.ts', name)
    if unsaved:   # editor-unsaved's marks: a dot on the tab, Unsaved beside the name, an active Save, Unsaved in the status bar
        for old, new in [
            ('aria-label="%s" title="%s"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg></span>' % (name, name),
             'aria-label="%s, unsaved changes" title="%s, unsaved"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><i class="pd-tdot"></i></span>' % (name, name)),
            ('<span class="ghost dis" style="height:26px;padding:0 10px;font-size:12px" title="Save ⌘S">Save</span>', '<span class="btn" style="height:26px;padding:0 10px;font-size:12px" title="Save ⌘S">Save</span>'),
            ('<span class="pha"', '<span class="t2" style="margin-left:8px;font-size:12px">Unsaved</span><span class="pha"'),
            ('<span class="end">Saved</span>', '<span class="end">Unsaved</span>')]:
            assert p.count(old) == 1, old[:60]
            p = p.replace(old, new)
    if body is None:
        return p
    i = p.index('<div class="pbody x2-pbody">')
    return p[:i] + '<div class="pbody x2-pbody">' + body + '</div></aside>'


CRUMB = '<div class="x2crumb">' + ic('folder') + '<span>auth</span>' + ic('right', 'xs') + '<b style="color:var(--t1);font-weight:500">%s</b></div>'


def empty_file(name):
    return ('<div class="pd-ed">' + CRUMB % name + '<div class="pd-code"><div class="pd-l pd-cur"><i>1</i><code></code></div></div>'
            '<div class="pd-es"><span>Ln 1, Col 1</span><span>TypeScript · UTF-8 · LF · 2 spaces</span><span class="end">Saved</span></div></div>')


def gone_file(name):
    return ('<div class="pd-ed">' + CRUMB % name + '<div style="flex:1;display:grid;place-items:center;padding:24px;text-align:center">'
            '<p style="margin:0;font-size:14px;color:var(--t2)" role="status">This file isn’t in this checkout.</p></div></div>')


# ------------------------------------------------------------------------------------------------ captions
WEB = ('Web: no screen calls rpcWritesApi.mutateFile (R1): the tree rows have no create, rename or delete, and the file menu offers only Open, Open in an outside editor, Add to this thread, '
       'Copy path, Copy relative path and Reveal (Explorer.tsx openMenu); a folder row has no menu at all.')
OWN = 'The entries are offered only on the open thread’s own worktree (the service route is the thread’s: POST /api/threads/{id}/files/mutate); another worktree’s rows stay read-only as explorer-readonly-worktree draws them.'
CORE_T = 'crates/orbyn-core/src/project/explorer/tests/write.rs'
RPC_T = 'crates/orbynd/tests/rpc_writes.rs'
T_CRUD = (RPC_T + ' “a_threads_file_mutate_creates_renames_and_deletes” (create_directory, create_file, move and delete each answer 204 and the audit records file.mutate), web/e2e/real/rpc-files.spec.ts (create, move and delete over the real service), '
          'web/src/api/rpcWrites.test.ts “posts each action as the service’s tagged body, with the person key”')
T_OCC = (CORE_T + ' “occupied_destinations_and_nonempty_deletion_preserve_data” and ' + RPC_T + ' “file_mutate_never_overwrites_an_existing_file_by_move” (each refuses and keeps both files; the sentence is not asserted)')
T_ESC = (RPC_T + ' “file_mutate_refuses_paths_outside_the_checkout_and_git_metadata” (400 for ../escape, .git/config, src/.Git/hooks/pre-commit, /etc/passwd, the root, .git; the sentence is not asserted)')
SVC_BASE = 'Service: create, rename (move) and delete work on a file or an empty folder in the thread’s checkout, never over an existing name, never through a link, never outside the checkout or in .git; every effect is audited as file.mutate.'

NEW = {}    # id -> (title, label, caption, body-html)
AFTER = {}  # id -> existing sibling it follows (or a new id)


def add(sid, title, cap, body, after, label='Planned'):
    assert sid not in NEW
    NEW[sid] = (title, label, cap, body)
    AFTER[sid] = after


def frame(rows, panel_html=None, overlay_app='', overlay_main='', narrow=False, extra_before=''):
    head = STAGE_HEAD_N if narrow else STAGE_HEAD
    return (extra_before + head + rows + MID + (panel_html or panel()) + overlay_main + (TAIL % overlay_app))


# ------------------------------------------------------------------------------------------------ menus
idx_auth = N_HEAD          # auth is row N_HEAD; its children follow
FOLDER_ITEMS = [('New file', 'plus', ''), ('New folder', 'folder', ''), '-', ('Rename', 'edit', 'F2'), ('Delete…', 'trash', '⌘⌫', 'red'), '-',
                ('Copy path', 'copy', ''), ('Copy relative path', 'copy', '')]
rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M') + row(4, 'session.ts'),
            below=row(3, 'web', 'dir', mopen=True) + row(3, 'docs', 'dir') + row(3, 'AGENTS.md') + row(3, 'package.json'))
idx_web = N_HEAD + 1 + 3
add('explorer-op-menu-folder', 'Left bar: folder menu',
    'Planned: the web draws no menu on a folder row today (ExplorerRow.tsx opens a menu only for a file or a worktree). Right click on a folder of the open thread’s own worktree: New file and New folder create inside it, Rename and Delete… act on it, '
    'and the two copies are the file menu’s. Delete… is red and ends in the three dots because it asks first (explorer-op-delete-folder). The shortcuts are the Planned ones of explorer-op-keyboard. '
    + OWN + ' ' + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows, overlay_main=menu(idx_web, FOLDER_ITEMS, 'Folder actions', indent=2)), 'explorer-file-menu')

FILE_ITEMS = [('Open', 'doc', '↵'), ('Open in an outside editor', 'edit', '⌥↵'), ('Add to this thread', 'clip', '@'), '-', ('Rename', 'edit', 'F2'), ('Delete…', 'trash', '⌘⌫', 'red'), '-',
              ('Copy path', 'copy', ''), ('Copy relative path', 'copy', ''), ('Reveal in Finder', 'folder', '')]
rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M', mopen=True) + row(4, 'session.ts'))
add('explorer-op-menu-file', 'Left bar: file menu with Rename and Delete',
    'Planned: this is explorer-file-menu with two entries added after the open-and-add group: Rename (F2) and Delete… (⌘⌫ on a Mac, Delete elsewhere), a separator above and below them. A file of the thread’s own worktree only; the menu of a file in another worktree or project '
    '(explorer-other-worktree-file-menu) stays as it is. The row stays marked while its menu is open. ' + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows, overlay_main=menu(N_HEAD + 1 + 1, FILE_ITEMS, 'File actions', indent=2)), 'explorer-op-menu-folder')

WT_ITEMS = [('New thread here', 'plus', ''), ('New file', 'plus', ''), ('New folder', 'folder', ''), '-', ('Copy path', 'copy', '')]
rows = (HEAD_ROWS.replace('<div class="x2r cur" role="treeitem" style="--d:2">', '<div class="x2r cur mopen" role="treeitem" style="--d:2">', 1)
        + row(3, 'auth', 'dir', open_=True) + ''.join(AUTH) + row(3, 'web', 'dir') + row(3, 'docs', 'dir') + row(3, 'AGENTS.md') + row(3, 'package.json') + TAIL_ROWS)
assert rows.count('cur mopen') == 1
add('explorer-op-menu-worktree', 'Left bar: worktree menu with New file and New folder',
    'Planned: the worktree row of the open thread’s own folder (the one marked Current worktree) gains New file and New folder, which create at the top of the worktree, between New thread here and Copy path. '
    'The menu of another worktree (explorer-worktree-menu) keeps New thread here and Copy path only: it is read-only for this thread and its rows get no create entries. The toolbar’s New file (+) button, which explorer-threads-files-pair draws as Planned, creates in the folder of the selected row, or at the top of this worktree when none is. '
    'The root itself can never be renamed or deleted: the service answers “That path is outside this worktree.” for the empty path. ' + SVC_BASE + ' Tests: ' + T_CRUD + ', ' + T_ESC + '. ' + WEB,
    frame(rows, overlay_main=menu(N_HEAD - 1, WT_ITEMS, 'Worktree actions', indent=2)), 'explorer-op-menu-file')

# ------------------------------------------------------------------------------------------------ new file
NEW_CAP = ('The row is where the file will be: first under the folder it is created in, at its own indent, with the file icon and a field the width of the row. Enter creates, Escape or a click elsewhere leaves nothing behind (an empty name is not sent). ')
rows = tree(field(4, 'file', 'New file name') + ''.join(AUTH))
add('explorer-op-new-file', 'New file: empty name',
    'Planned: New file (menu, toolbar +, or on the selected folder) opens an empty name field at the top of the folder (here auth). ' + NEW_CAP
    + 'The service creates an empty file (create_new, so it can never overwrite); a name with / names a path, which the service accepts only inside folders that already exist (what it answers otherwise was not checked), so the field is for one name. ' + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows), 'explorer-op-menu-worktree')

rows = tree(field(4, 'file', 'New file name', 'redirect.spec.ts') + ''.join(AUTH))
add('explorer-op-new-file-typing', 'New file: typing a name',
    'Planned: the name as it is typed, in the field’s own text colour, with the field ringed like the other focused fields (--t2 border, 3 px --sel ring). Nothing is checked while typing: the service decides on Enter, so every refusal comes back as one line under the field (the next two frames). '
    'While the request is out the field is disabled and keeps the text. ' + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows), 'explorer-op-new-file')

rows = tree(field(4, 'file', 'New file name', '.git', err=True, caret=False) + err_row(4, 'That path is outside this worktree.') + ''.join(AUTH))
add('explorer-op-new-file-invalid', 'New file: a name the service refuses',
    'Planned: Enter on a name the service refuses leaves the field open, red-ringed, with the service’s own sentence under it: “That path is outside this worktree.” It is the one sentence the service gives for .git (in any case), .., a backslash, a control character, an absolute path and the worktree root, and for the library’s and Orbyn’s own data folders; '
    'it reads oddly for a bad name, which is the service’s wording (Planned: the web may say it earlier for .git, but never invents a different reason). Typing again clears the line. Tests: ' + T_ESC + '. ' + SVC_BASE + ' ' + WEB,
    frame(rows), 'explorer-op-new-file-typing')

rows = tree(field(4, 'file', 'New file name', 'session.ts', err=True, caret=False) + err_row(4, 'The destination already exists.') + ''.join(AUTH))
add('explorer-op-new-file-exists', 'New file: the name exists',
    'Planned: a file or folder of that name is already there: the service refuses with “The destination already exists.” and leaves the existing one untouched. Two creates of the same name at once have one winner and one of these (the service takes one action at a time). '
    'The same sentence is the answer for a new folder and for a rename onto an existing name (explorer-op-rename-exists); a case-only rename counts as existing on a case-insensitive disk such as macOS. '
    'Tests: ' + T_OCC + '; ' + CORE_T + ' “concurrent_creates_have_one_winner”, “a_case_only_rename_is_refused_as_an_existing_destination_where_case_folds”. ' + SVC_BASE + ' ' + WEB,
    frame(rows), 'explorer-op-new-file-invalid')

rows = tree(row(4, 'redirect.ts', letter='M') + row(4, 'redirect.test.ts', letter='M') + row(4, 'redirect.spec.ts', letter='U', on=True) + row(4, 'session.ts'))
add('explorer-op-new-file-created', 'New file: created',
    'Planned: the field becomes the file’s row in its sorted place, selected, with the letter U (untracked) once the next Git status read lands; the file opens as an editor tab, empty and ready to type in, so a person who creates a file is in it (explorer-file-tab draws the tab). '
    'The service answers 204 with no body; the tree is read again when it announces that the project’s files changed (explorer.changed), the same path the explorer already uses for an agent’s edits. '
    + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows, panel_html=panel('redirect.spec.ts', body=empty_file('redirect.spec.ts'))), 'explorer-op-new-file-exists')

# ------------------------------------------------------------------------------------------------ new folder
rows = tree(field(4, 'dir', 'New folder name', 'components') + ''.join(AUTH))
add('explorer-op-new-folder', 'New folder: typing a name',
    'Planned: New folder opens the same field with a folder icon. Enter creates it with create_directory, which makes one folder only (its parent must exist); a name that exists, or a name the service refuses, answers as for a file: “The destination already exists.” and “That path is outside this worktree.” under the field. '
    'Empty and refused states are the ones of explorer-op-new-file, explorer-op-new-file-invalid and explorer-op-new-file-exists. ' + SVC_BASE + ' Tests: ' + T_CRUD + ', ' + T_OCC + '. ' + WEB,
    frame(rows), 'explorer-op-new-file-created')

rows = tree(row(4, 'components', 'dir', open_=True, on=True) + note(5, 'This folder is empty.') + ''.join(AUTH))
add('explorer-op-new-folder-created', 'New folder: created',
    'Planned: the folder’s row appears in its sorted place, unfolded and selected, with the explorer’s own note “This folder is empty.” (Explorer.test.tsx “says a folder with nothing in it is empty, not an error”) under it. Git does not list an empty folder, so it carries no letter; '
    'it stays empty until something is created in it, and it is the only kind of folder Delete… will remove (explorer-op-delete-folder). ' + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows), 'explorer-op-new-folder')

# ------------------------------------------------------------------------------------------------ rename
SESSION_SEL = field(4, 'file', 'Rename session.ts', '.ts', selected='session')
rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M') + SESSION_SEL)
add('explorer-op-rename', 'Rename: the row becomes a field',
    'Planned: Rename (F2 or the menu entry) turns the row into the same field with the name in it and the part before the extension selected, so typing replaces “session” and keeps “.ts”. The change letter hides while editing. '
    'Enter renames, Escape cancels, and a name that is empty or unchanged just closes the field without a request. The service renames with move: the destination folder is the row’s own, so the file stays where it is. '
    + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows), 'explorer-op-new-folder-created')

rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M') + field(4, 'file', 'Rename session.ts', 'session-store.ts'))
add('explorer-op-rename-typing', 'Rename: typing a name',
    'Planned: the new name as it is typed; the request goes on Enter. While it is out the field is disabled. After it succeeds the row takes its sorted place under the new name, selected, and the tree is read again. '
    'Git sees a rename of a tracked file as the old path gone and a new file, so the letter of the new row is whatever the next Git status read says; nothing here predicts R. ' + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows), 'explorer-op-rename')

rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M') + field(4, 'file', 'Rename session.ts', 'redirect.ts', err=True, caret=False)
            + err_row(4, 'The destination already exists.'))
add('explorer-op-rename-exists', 'Rename: the name exists',
    'Planned: renaming onto a name that is taken is refused with “The destination already exists.”; nothing is overwritten and the source keeps its name. The field stays open with the text so the person can change it or press Escape. '
    'The other refusals of a rename are the ones of explorer-op-new-file-invalid (“That path is outside this worktree.”), explorer-op-refused-link and explorer-op-refused-large. Tests: ' + T_OCC + '. ' + SVC_BASE + ' ' + WEB,
    frame(rows), 'explorer-op-rename-typing')

rows = tree(row(4, 'redirect-next.ts', on=True) + row(4, 'redirect.test.ts', letter='M') + row(4, 'session.ts'))
add('explorer-op-rename-open-file', 'Rename: a file open in a tab',
    'Planned: the tab of a renamed file follows it: the same tab, the same scroll position and unsaved text, now named redirect-next.ts in the strip, the header and the path line under it. Today a file tab is keyed by its path (fileTabId), so a rename would leave a tab on a path that no longer exists, '
    'which the viewer answers with “This file isn’t in this checkout.” (explorer-op-deleted-open); retargeting the tab to the new path is what the web must add with the caller. A rename of a folder retargets every open tab under it the same way. '
    + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows, panel_html=panel('redirect-next.ts')), 'explorer-op-rename-exists')

# ------------------------------------------------------------------------------------------------ delete
rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M') + row(4, 'session.ts', mopen=True))
add('explorer-op-delete-file', 'Delete: confirm a file',
    'Planned: Delete… asks first. The service removes the file from disk for good: it is not moved to the Trash and nothing can undo it (the service calls remove_file; there is no trash or undo route), so the dialog says both. '
    'The red button names what it removes, Cancel has focus (the worktree delete dialog’s idiom, s-x-worktrees-delete), and Escape cancels. A file Git tracks can be brought back from Git, an untracked one cannot. '
    + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows, overlay_app=dialog('Delete session.ts?', 'It is removed from disk, not moved to the Trash. This can’t be undone.', CANCEL + delete_btn('Delete session.ts'),
                                   kvs=[('Where', 'auth/session.ts'), ('Open in', 'no tab')])), 'explorer-op-rename-open-file')

rows = tree(row(4, 'redirect.ts', letter='M', on=True, mopen=True) + row(4, 'redirect.test.ts', letter='M') + row(4, 'session.ts'))
add('explorer-op-delete-open', 'Delete: a file open in a tab',
    'Planned: when the file is open the dialog says so and says what happens to its tab: it stays, and shows “This file isn’t in this checkout.” (explorer-op-deleted-open), the viewer’s own answer to a path the service no longer has. '
    'Unsaved text in the tab (x-files-edit, editor-unsaved) is lost with the file, which the line says; the button is the same. Nothing is closed for the person. ' + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows, panel_html=panel(unsaved=True), overlay_app=dialog('Delete redirect.ts?', 'It is removed from disk, not moved to the Trash. This can’t be undone.', CANCEL + delete_btn('Delete redirect.ts'),
                                   kvs=[('Where', 'auth/redirect.ts'), ('Open in', '1 tab, with unsaved changes that go with it')])), 'explorer-op-delete-file')

rows = tree(row(4, 'redirect.test.ts', letter='M') + row(4, 'session.ts'))
add('explorer-op-deleted-open', 'Delete: the tab after the file is gone',
    'Planned: the tab stays where it was and its body says “This file isn’t in this checkout.” (FileViewer.tsx: a 404 from the read draws Empty with that title); Save is disabled and the person closes the tab themselves. The row is gone from the tree after the service announces the change. '
    'Git still lists the file as deleted in Changes if it was tracked. ' + SVC_BASE + ' Tests: ' + T_CRUD + '. Web: the 404 sentence is the app’s today; no test names it, and nothing deletes a file from the tree. ' + WEB,
    frame(rows, panel_html=panel(body=gone_file('redirect.ts'))), 'explorer-op-delete-open')

rows = tree(row(4, 'components', 'dir', open_=False, mopen=True) + ''.join(AUTH))
add('explorer-op-delete-folder', 'Delete: confirm an empty folder',
    'Planned: a folder can be deleted only while it is empty (the service: “Only empty folders can be deleted.”, and it never deletes recursively). The tree knows it is empty when its level has been read and holds no rows (“This folder is empty.”), so Delete… on it opens this dialog. '
    'Same wording as a file: removed from disk, no Trash, no undo. ' + SVC_BASE + ' Tests: ' + CORE_T + ' “occupied_destinations_and_nonempty_deletion_preserve_data” (a non-empty folder is refused), ' + RPC_T + ' “a_threads_file_mutate_creates_renames_and_deletes” (an empty folder is deleted). ' + WEB,
    frame(rows, overlay_app=dialog('Delete components?', 'The folder is empty. It is removed from disk, not moved to the Trash. This can’t be undone.', CANCEL + delete_btn('Delete components'),
                                   kvs=[('Where', 'auth/components'), ('Holds', '0 items')])), 'explorer-op-deleted-open')

rows = tree(''.join(AUTH), below=row(3, 'web', 'dir', mopen=True) + row(3, 'docs', 'dir') + row(3, 'AGENTS.md') + row(3, 'package.json'))
add('explorer-op-delete-folder-items', 'Delete: a folder with items',
    'Planned: the service deletes no folder that holds anything (“Only empty folders can be deleted.”) and there is no recursive delete, so Delete… on a folder with items does not offer a red button. The dialog says why, with the count the tree has read (here 14 items in web, a sample) and the service’s own sentence, and its one button closes it. '
    'The count is the loaded level’s rows; a level not read yet has none, and the dialog then says only the sentence. Emptying a folder is done by deleting what is in it, one by one. '
    + SVC_BASE + ' Tests: ' + CORE_T + ' “occupied_destinations_and_nonempty_deletion_preserve_data” and ' + RPC_T + ' “file_mutate_refuses_paths_outside_the_checkout_and_git_metadata” (delete src, a non-empty folder, answers 400; the sentence is not asserted). ' + WEB,
    frame(rows, overlay_app=dialog('web can’t be deleted', 'It holds 14 items. Only empty folders can be deleted.', OK_ONLY, kvs=[('Where', 'web'), ('Holds', '14 items')])), 'explorer-op-delete-folder')

# ------------------------------------------------------------------------------------------------ refusals the service gives
rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M') + row(4, 'session.ts'))
add('explorer-op-refused-session', 'Create, rename or delete: the thread is running',
    'Planned: while a run is going in the folder (this thread’s own, another thread’s in the same folder, or an open engine console) the service refuses every create, rename and delete with “This worktree has an active session.”, and nothing changes. '
    'The thread here is waiting for approval, which the design takes to be a run in progress (not checked against the service). The refusal is a toast, “Couldn’t rename it.” and the service’s sentence (the pattern of “Couldn’t open it.” in Explorer.tsx); the field closes and the old name returns. '
    'A person’s own terminal does not count. '
    'Tests: ' + CORE_T + ' “untrusted_unknown_and_running_targets_refuse_mutation” and “an_open_engine_console_blocks_writes_like_a_running_session” cover the worktree route; the thread route shares the same check (refuse_active_sessions) and no test sends a thread mutate during a run. ' + SVC_BASE + ' ' + WEB,
    frame(rows, overlay_main=toast('Couldn’t rename it. This worktree has an active session.')), 'explorer-op-delete-folder-items')

rows = tree(row(4, 'redirect.ts', letter='M') + row(4, 'redirect.test.ts', letter='M') + field(4, 'file', 'Rename session.ts', 'session-old.ts', err=True, caret=False)
            + err_row(4, 'File actions refuse links and special files.'))
add('explorer-op-refused-link', 'Rename or delete: a link',
    'Planned: the service never renames, moves or deletes a link (symbolic link, junction) or a special file (device, pipe), and never works through one that leaves the checkout; it answers “File actions refuse links and special files.” and touches nothing, outside or inside. '
    'Shown on a rename of session.ts, which is a link here (an inline line under the field); a delete answers the same as a toast. The tree draws a link as a file or a folder like any other entry, so the person learns it here; whether it can draw a link mark is not decided. '
    'Tests: ' + RPC_T + ' “file_mutate_through_a_link_that_leaves_the_checkout_touches_nothing_outside” (400, nothing outside touched; the sentence is not asserted), ' + CORE_T + ' “links_and_folder_moves_carrying_git_are_refused”. ' + SVC_BASE + ' ' + WEB,
    frame(rows), 'explorer-op-refused-session')

rows = tree(''.join(AUTH), below=field(3, 'dir', 'Rename web', 'web-app', err=True, caret=False) + err_row(3, 'This folder is too large to move here.') + row(3, 'docs', 'dir') + row(3, 'AGENTS.md') + row(3, 'package.json'))
add('explorer-op-refused-large', 'Rename: a folder too large to move',
    'Planned: the service looks through a folder before moving it (to be sure it carries no Git folder, link or protected entry) and refuses one with more than 20,000 entries: “This folder is too large to move here.” Nothing moves. Only a folder is checked; a file of any size, binary or text, renames and deletes like any other. '
    'A folder that holds a nested .git, or a link, is refused too (links: explorer-op-refused-link; a nested Git folder answers the outside-the-worktree sentence). Renaming a folder to a place inside itself answers “A folder cannot move inside itself.”, and a disk that cannot rename without overwriting answers “This folder’s file system cannot move files safely.” '
    'Tests: ' + CORE_T + ' “moving_a_folder_into_itself_by_another_spelling_says_so” (asserts “inside itself”), “a_folder_into_itself_is_refused_and_into_a_sibling_of_a_similar_name_is_not”, “a_file_system_without_exclusive_rename_gets_a_clear_error_and_no_fallback”; the 20,000 limit has no test. ' + SVC_BASE + ' ' + WEB,
    frame(rows), 'explorer-op-refused-link')

rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M'))
add('explorer-op-refused-gone', 'Delete or rename: the file is already gone',
    'Planned: something else removed or renamed the file between the last read and the action (another tool, a Git checkout, a second window), so the service has nothing to act on and answers “file or folder not found” (its words, lower case and with no full stop; the web’s toast puts them after “Couldn’t delete it.”). '
    'The tree is read again at once so the row goes. Concurrent actions inside Orbyn are taken one at a time and the loser sees this or “The destination already exists.”; changes made outside Orbyn are not locked against. '
    'Permission failures (a read-only file or folder) come back from the operating system as an “internal” error (status 500, “i/o error: …” in Core); what the route sends to the web for it was not checked, so this design does not draw one. '
    'Tests: ' + CORE_T + ' “a_disappeared_worktree_cannot_be_recreated_by_an_action”, “concurrent_creates_have_one_winner”; the not-found sentence itself is not asserted. ' + SVC_BASE + ' ' + WEB,
    frame(rows, overlay_main=toast('Couldn’t delete it. file or folder not found')), 'explorer-op-refused-large')

# ------------------------------------------------------------------------------------------------ keyboard
rows = tree(row(4, 'redirect.ts', letter='M', on=True) + row(4, 'redirect.test.ts', letter='M', foc=True) + row(4, 'session.ts'))
KB = ('<div class="x2kb"><span><kbd>↑</kbd><kbd>↓</kbd> move</span><span><kbd>↵</kbd> open as tab</span><span><kbd>F2</kbd> rename <span class="st planned" style="vertical-align:middle;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span></span>'
      '<span><kbd>⌘⌫</kbd> delete… <span class="st planned" style="vertical-align:middle;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span></span>'
      '<span><kbd>↵</kbd> create or rename, in the field <span class="st planned" style="vertical-align:middle;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span></span>'
      '<span><kbd>Esc</kbd> cancel the field or the dialog <span class="st planned" style="vertical-align:middle;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span></span></div>')
add('explorer-op-keyboard', 'Left bar: keyboard for create, rename and delete',
    'Planned: the explorer has no keyboard path for any of this today: Explorer.tsx onKey handles the arrows, Home, End, Enter, Space, @, the Menu key and Shift F10, and ↵ opens a file, so rename cannot take Enter (Finder’s key) here. '
    'F2 renames the focused row of the thread’s own worktree (also on a Mac), Delete… is ⌘⌫ on a Mac and Delete on Windows and Linux, and New file and New folder have no key of their own: they are in the menus and the toolbar. Inside the field Enter confirms and Escape cancels; in the dialog Enter presses the focused button, Cancel, and Escape cancels. '
    'The focused row keeps its 2 px ring; the menu and its entries are reached with the Menu key or Shift F10 as before. The shortcut labels in the menus come from formatShortcut, which writes ⌥↵ as Alt+Enter on Windows. '
    + SVC_BASE + ' Tests: none for the keys; ' + T_CRUD + '. ' + WEB,
    frame(rows, extra_before=KB), 'explorer-keyboard')

# ------------------------------------------------------------------------------------------------ narrow
rows = tree(row(4, 're…rect.ts', letter='M', on=True) + row(4, 're…test.ts', letter='M') + field(4, 'file', 'Rename session.ts', 'redirect.test.ts', err=True, caret=False, end=True)
            + err_row(4, 'The destination already exists.'))
add('explorer-op-narrow', 'Left bar: create, rename and delete at the minimum width',
    'Planned: at the 180 px minimum the field takes the row’s width and shows the end of a long name (the ending is the part that matters, as the row’s own middle ellipsis keeps it); the refusal under it wraps to two lines instead of shortening, since a sentence cut short is no use. '
    'The menus, dialogs and toasts are not tied to the left bar and draw as at the wide width (the toast and dialogs sit over the window). The folder menu’s entries are the same; the menu is clamped inside the window as every menu is. '
    + SVC_BASE + ' Tests: ' + T_CRUD + '. ' + WEB,
    frame(rows, narrow=True), 'explorer-narrow')

# ------------------------------------------------------------------------------------------------ H43: the settings row
CHAT = S['s-x-chat-display']
_pad = CHAT.index('<div class="pad"')


def srow(title, desc, ctl):
    return '<div class="srow"><div class="lab2"><b>%s</b>%s</div>%s</div>' % (title, '<small>%s</small>' % desc if desc else '', ctl)


def tgl(on, focus=False):
    return '<span class="tgl%s" role="switch" aria-checked="%s"%s></span>' % (' on' if on else '', 'true' if on else 'false', ' style="%s"' % FOCUS if focus else '')


def chat_page(on, focus):
    seg = lambda opts, cur: '<span class="segx">%s</span>' % ''.join('<span%s>%s</span>' % (' class="on"' if o == cur else '', o) for o in opts)
    g1 = (srow('Timestamp format', '', seg(['System default', '12-hour', '24-hour'], 'System default'))
          + srow('Word wrap', 'Wrap long lines in code', tgl(True))
          + srow('Keep checkout and branch visible', 'In the composer’s context line', tgl(True))
          + srow('Show skills in the slash menu', '', tgl(True))
          + srow('Float pages agents open', 'Float a page over the chat instead of replacing the panel', tgl(on, focus))
          + srow('Open Changes after large turns', 'Opens the Changes panel by itself', tgl(True)))
    g2 = srow('Open links in', '', seg(['System browser', 'Browser panel'], 'System browser'))
    return '<div class="pad" style="gap:0px">' + g1 + '<div style="height:18px"></div>' + g2 + '</div>'


def chat_frame(on, focus):
    head = CHAT[CHAT.index('<div class="stage">'):_pad]
    return head + chat_page(on, focus) + '</div></div></div></main></div></div></div></section>'


SETTING_CAP_COMMON = ('The row is in Settings > Chat, in the group after Timestamp format, between “Show skills in the slash menu” and “Open Changes after large turns” (ChatSection.tsx); the settings index lists only Browser profiles under Browser, so the row is not among the Browser settings, and “Let agents use the browser” is a separate switch in Threads. '
                      'Find a setting finds it as “Float pages agents open” (settingsSearch.ts, id chat-float-pages-agents-open). It is a switch with one help line, “Float a page over the chat instead of replacing the panel”, off by default (defaults.ts autoFloatPreview: false), '
                      'kept with the other interface preferences on this device (savedPrefs.ts), and changes the moment it is flipped (no Save). ')
add('s-x-chat-float-off', 'Chat settings: Float pages agents open, off',
    'Planned: built in the web, no test names the row (PreferenceSections.test.tsx and DeviceChoices.test.tsx render ChatSection but assert other rows), so it is labelled Planned until one does. Off is the default and what the app draws: nothing floats by itself, and a page an agent opens waits in the Browser panel. '
    'The switch is shown with keyboard focus (2 px ring in --t1, offset 2 px), reached with Tab and flipped with Space. ' + SETTING_CAP_COMMON + 'The effect when it is on is browser-float-agent.',
    chat_frame(False, True), 's-x-chat-display')
add('s-x-chat-float-on', 'Chat settings: Float pages agents open, on',
    'Planned: same row switched on (the dark track and the knob at the right, like the rows around it). Effect (PreviewFloat.tsx): when an agent opens a page and the Browser panel is not showing, that page floats over the chat in the mini player (browser-float-agent); with the panel showing, or for a page the thread has already seen, nothing floats. '
    'While the switch is on the open thread asks the service for its pages every 3 seconds, which it does not when the switch is off and no page floats. The switch is not per thread: it applies to every thread on this device. No test covers the effect either (newAgentTab and the setting are in no test). ' + SETTING_CAP_COMMON,
    chat_frame(True, False), 's-x-chat-float-off')

# ------------------------------------------------------------------------------------------------ assemble sections
NEWSET = set(NEW)
SETTINGS = {'s-x-chat-float-off', 's-x-chat-float-on'}


def section(sid, title, label, cap, body):
    cap = cap.rstrip()
    if not cap.endswith('.'):
        cap += '.'
    cap += ' ' + NOT_RUN + ' ' + PIN + '.'
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s' % (sid, title, label, cap, body)


NEW_SECTIONS = {sid: section(sid, v[0], v[1], v[2], v[3]) for sid, v in NEW.items()}
assert len(NEW_SECTIONS) == 27, len(NEW_SECTIONS)

# ------------------------------------------------------------------------------------------------ three existing captions
CHANGED = {}


def set_caption(s, extra):
    cap = caption_of(s)
    p = cap.group(0)
    return s[:cap.start()] + p[:-len('</p>')].rstrip() + ' ' + extra + ' ' + PIN + '.</p>' + s[cap.end():]


CHANGED['explorer-file-menu'] = set_caption(S['explorer-file-menu'], 'Pass 221: the app has no Rename or Delete entry, and a folder row has no menu; explorer-op-menu-file, explorer-op-menu-folder and explorer-op-menu-worktree draw the entries the web needs before it can call the service’s create, rename and delete.')
CHANGED['explorer-keyboard'] = set_caption(S['explorer-keyboard'], 'Pass 221: the app has no key for rename or delete and no inline name field; explorer-op-keyboard draws F2, the delete key and the field’s Enter and Escape as Planned.')
CHANGED['browser-float-agent'] = set_caption(S['browser-float-agent'], 'Pass 221: the setting row is drawn in s-x-chat-float-off and s-x-chat-float-on (Settings > Chat, not the Browser section); no test covers it yet.')
for sid, new in CHANGED.items():
    assert new != S[sid]

# ------------------------------------------------------------------------------------------------ assemble the file
out_e = E
for sid, new in CHANGED.items():
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out_e, re.S)
    out_e = out_e[:m.start()] + new + out_e[m.end():]
toc = TOC
for sid in NEW:  # NEW is in dependency order: each id follows an existing section or one inserted earlier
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
    assert re.findall(r'sbb-label">([^<]*)', b[sid]) == ['Planned'], sid
for i in CHANGED:
    assert imbalance(b[i]) == (0, 0) and b[i].count(PIN) == 1, i
new_ids = [i for sid in NEW for i in re.findall(r' id="([^"]+)"', b[sid])]
assert sorted(new_ids) == sorted(NEW), 'a new section carries an id besides its own'

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out_e)
print('new (%d): %s' % (len(NEW), ', '.join(NEW)))
print('changed (%d): %s' % (len(CHANGED), ', '.join(CHANGED)))
