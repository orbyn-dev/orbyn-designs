#!/usr/bin/env python3
"""Engineer, pass 254: the redaction count mark and the explorer file operations leave Planned.

App pull request #2102 built the count mark (app main 9595ab147), and app pull
request #2103 built the explorer's New, Rename and Delete operations (app main
9a7b0235e). The pin "Pass 254 (app origin/main 9a7b0235e)" is appended once to
each changed caption; app origin/main is now 9a7b0235e.

Page 1 (artifacts/engineer-designs.html), twenty-seven sections:

  redact-block        the h2 label is Beta. The caption opens "Beta. The dots and
                      the count line are built (app pull request #2102, app main
                      9595ab147)." and the pass-252 sentence that began
                      "Planned, not built, and marked in the picture:" now begins
                      "Built: the grey line under the output of a finished,
                      expanded block," and keeps the rest of its text. The
                      Planned pill in the pd-rb line is removed, the empty end
                      span stays, and the TOC link carries no marker.

  redact-chip         the h2 label is Beta. The caption opens "Beta. The “2
                      hidden” mark and its hover text are built (app pull request
                      #2102, app main 9595ab147). The chip is built:" and "The
                      mark is not built:" becomes "The mark is built:". Both
                      Planned pills are removed: the one after the composer
                      chips, and the one in the stage's pd-rb line. That pd-rb
                      line also drops its " · AWS access key, AWS secret key"
                      kinds text, so it matches redact-block's built count line
                      exactly; no "st planned" pill remains in redact-chip's
                      stage. The TOC link's " (Planned)" suffix is dropped.

  explorer-op-menu-file, explorer-op-menu-folder, explorer-op-menu-worktree,
  explorer-op-new-file, explorer-op-new-file-typing, explorer-op-new-file-invalid,
  explorer-op-new-file-exists, explorer-op-new-file-created, explorer-op-new-folder,
  explorer-op-new-folder-created, explorer-op-rename, explorer-op-rename-typing,
  explorer-op-rename-exists, explorer-op-rename-open-file, explorer-op-delete-file,
  explorer-op-delete-open, explorer-op-deleted-open, explorer-op-delete-folder,
  explorer-op-delete-folder-items, explorer-op-refused-session,
  explorer-op-refused-untrusted, explorer-op-refused-link,
  explorer-op-refused-large, explorer-op-refused-gone, explorer-op-keyboard

                      each h2 label "Planned" becomes "Beta", and the caption
                      opening "Planned: " becomes "Beta. Built in app pull request
                      #2103 (app main 9a7b0235e). " with the rest of the sentence
                      kept verbatim. The stale paragraph that begins "Web: no
                      screen calls rpcWritesApi.mutateFile (R1)" and ends "a
                      folder row has no menu at all." becomes the Built sentence.
                      explorer-op-refused-untrusted has a different Web sentence
                      ("Web: no screen calls the file actions yet (R1), so this
                      frame stays Planned like the others of this family."); it
                      is replaced the same way and printed as the one special
                      case. Any other caption without the standard paragraph is
                      printed and exits 1.

                      In every one of the twenty-five stages the toolbar button
                      aria-label/title "New file" becomes "New". In the file and
                      folder menu stages only, the Delete… entry loses its
                      <span class="k">Delete</span> shortcut; the F2 shortcut on
                      Rename stays, and the keyboard caption's sentence that
                      Delete is the key stays. The four drag and narrow frames
                      (explorer-op-drag-file, explorer-op-drag-inside,
                      explorer-op-drag-large, explorer-op-narrow) are not
                      touched.

Page 2 (artifacts/engineer-designs-2.html), one new Beta section:

  explorer-op-new-menu
                      title "Explorer: the New menu", in the page-2 group
                      "Explorer" (added with kit/page2.add_group when absent).
                      Its stage is the page-1 explorer-op-menu-folder stage with
                      no open-menu highlight, the folder menu replaced by a New
                      menu directly under the toolbar plus (left:2px; top:338px;
                      width:244px) with exactly New file and New folder, no
                      shortcuts and no separators. The toolbar plus is
                      aria-label New. The caption is the one in the task and ends
                      with the pass-254 pin. One new TOC link is added. Page 2
                      goes from 26 to 27 sections and from 9 to 10 groups.

Before the edits the page-1 target sections hold 4, 4, 2, 3, 3, 2, 2, 3, 2,
2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2 and 6 Planned words; after
them they hold 0, 0, 0, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
0, 0, 0, 0, 0 and 4. Every change is an exact replacement inside a target
section or its page-1 TOC link: all bytes outside them, every newline included,
are unchanged. Page 1 grows 3,008 bytes net (the sections by 3,018 and the
redact-chip TOC link shrinks by 10), well inside its 5,000-byte growth cap.
Page 2 grows 14,097 bytes, inside 16,000. Both pages stay balanced HTML.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. --dry-run exercises every assertion and writes nothing at all. A
second run prints "already applied" and writes nothing. If an exact string is
missing, the caption is printed and the script exits 1 without writing.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')

PIN = 'Pass 254 (app origin/main 9a7b0235e)'
PIN_SENTENCE = ' ' + PIN + '.'
APP_MAIN = '9a7b0235e'
APP_MAIN_COUNT = '9595ab147'

# Page 1, part A.
BLOCK = 'redact-block'
CHIP = 'redact-chip'
A_SIDS = (BLOCK, CHIP)
BLOCK_OPEN_OLD = 'Planned for what is drawn on top; the dots themselves are built.'
BLOCK_OPEN_NEW = (
    'Beta. The dots and the count line are built (app pull request #2102, '
    'app main 9595ab147).'
)
BLOCK_SENT_OLD = (
    'Planned, not built, and marked in the picture: the grey line under the '
    'output, '
)
BLOCK_SENT_NEW = (
    'Built: the grey line under the output of a finished, expanded block, '
)
CHIP_OPEN_OLD = (
    'Planned for the \u201c2 hidden\u201d mark and its hover text. The chip is '
    'built:'
)
CHIP_OPEN_NEW = (
    'Beta. The \u201c2 hidden\u201d mark and its hover text are built (app pull '
    'request #2102, app main 9595ab147). The chip is built:'
)
CHIP_MARK_OLD = 'The mark is not built:'
CHIP_MARK_NEW = 'The mark is built:'

PILL = ('<span class="st planned" style="margin-left:2px"><i class="sd"></i>'
        'Planned</span>')
BLOCK_PILL_OLD = '<span class="end">' + PILL + '</span>'
BLOCK_PILL_NEW = '<span class="end"></span>'
CHIP_PILL_CTX_OLD = (
    '</span></span>' + PILL + '</div><span class="phd">'
)
CHIP_PILL_CTX_NEW = '</span></span></div><span class="phd">'
CHIP_KINDS = ' · AWS access key, AWS secret key'
CHIP_PD_OLD = (
    '<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b>' +
    CHIP_KINDS + '</span><span class="end">' + PILL + '</span>'
)
CHIP_PD_NEW = (
    '<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b>'
    '</span><span class="end"></span>'
)

# Page 1, part B.
B_SIDS = (
    'explorer-op-menu-file',
    'explorer-op-menu-folder',
    'explorer-op-menu-worktree',
    'explorer-op-new-file',
    'explorer-op-new-file-typing',
    'explorer-op-new-file-invalid',
    'explorer-op-new-file-exists',
    'explorer-op-new-file-created',
    'explorer-op-new-folder',
    'explorer-op-new-folder-created',
    'explorer-op-rename',
    'explorer-op-rename-typing',
    'explorer-op-rename-exists',
    'explorer-op-rename-open-file',
    'explorer-op-delete-file',
    'explorer-op-delete-open',
    'explorer-op-deleted-open',
    'explorer-op-delete-folder',
    'explorer-op-delete-folder-items',
    'explorer-op-refused-session',
    'explorer-op-refused-untrusted',
    'explorer-op-refused-link',
    'explorer-op-refused-large',
    'explorer-op-refused-gone',
    'explorer-op-keyboard',
)
P1_TARGETS = A_SIDS + B_SIDS
B_OPEN_OLD = 'Planned: '
B_OPEN_OLD_DOT = 'Planned. '
B_OPEN_NEW = (
    'Beta. Built in app pull request #2103 (app main 9a7b0235e). '
)
B_WEB_START = 'Web: no screen calls rpcWritesApi.mutateFile (R1)'
B_WEB_TAIL = 'a folder row has no menu at all.'
B_WEB_OLD = (
    'Web: no screen calls rpcWritesApi.mutateFile (R1): the tree rows have no '
    'create, rename or delete, and the file menu offers only Open, Open in an '
    'outside editor, Add to this thread, Copy path, Copy relative path and '
    'Reveal (Explorer.tsx openMenu); a folder row has no menu at all.'
)
B_WEB_ALT = (
    'Web: no screen calls the file actions yet (R1), so this frame stays '
    'Planned like the others of this family.'
)
B_BUILT = (
    'Built: the explorer offers New, Rename and Delete on the open thread\u2019s '
    'own checkout only (none on another worktree or project, and none without '
    'the person key); the toolbar plus is one button named New that opens a menu '
    'with New file and New folder (explorer-op-new-menu); the service\u2019s '
    'refusal sentence is shown verbatim.'
)
TOOLBAR_OLD = '<i role="button" aria-label="New file" title="New file">'
TOOLBAR_NEW = '<i role="button" aria-label="New" title="New">'
DELETE_SHORTCUT = '<span class="k">Delete</span>'
DELETE_ENTRY_OLD = (
    '<div class="mi red" role="menuitem" tabindex="0"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-trash"/></svg>Delete\u2026' +
    DELETE_SHORTCUT + '</div>'
)
DELETE_ENTRY_NEW = DELETE_ENTRY_OLD.replace(DELETE_SHORTCUT, '')
DELETE_SIDS = ('explorer-op-menu-file', 'explorer-op-menu-folder')
F2 = 'Rename<span class="k">F2</span>'

# Page 1, tables of contents.
TOC_SUFFIX = ' (Planned)'

# Page 2, part C.
NEW_SID = 'explorer-op-new-menu'
NEW_TITLE = 'Explorer: the New menu'
NEW_GROUP = 'Explorer'
NEW_SOURCE = 'explorer-op-menu-folder'
NEW_CAPTION = (
    'Beta. The plus in the explorer\u2019s toolbar is one button named New. It '
    'opens this menu with New file and New folder; they create in the focused '
    'folder, or at the top of the current worktree when no folder is focused. '
    'Built in app pull request #2103 (app main 9a7b0235e). ' + PIN + '.'
)
NEW_MENU_STYLE = 'left:2px;top:338px;width:244px'
NEW_MENU = (
    '<div class="menu" role="menu" aria-label="New" style="' + NEW_MENU_STYLE +
    '"><div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-plus"/></svg>New file'
    '<span class="k"></span></div><div class="mi" role="menuitem" tabindex="0">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>New '
    'folder<span class="k"></span></div></div>'
)
GROUP_H = '<p class="group-h">%s</p>' % NEW_GROUP
LINK = '<a href="#%s">%s</a>' % (NEW_SID, NEW_TITLE)
LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

# Real section counts and sizes in the two artifacts, asserted before anything
# is edited.
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS_BEFORE = 26
EXPECTED_P2_SECTIONS_AFTER = 27
EXPECTED_P2_GROUPS_BEFORE = 9
EXPECTED_P2_GROUPS_AFTER = 10
P1_SECTION_DELTAS = {
    'redact-block': -31,
    'redact-chip': -116,
    'explorer-op-menu-file': 93,
    'explorer-op-menu-folder': 93,
    'explorer-op-menu-worktree': 122,
    'explorer-op-new-file': 122,
    'explorer-op-new-file-typing': 122,
    'explorer-op-new-file-invalid': 122,
    'explorer-op-new-file-exists': 122,
    'explorer-op-new-file-created': 122,
    'explorer-op-new-folder': 122,
    'explorer-op-new-folder-created': 122,
    'explorer-op-rename': 122,
    'explorer-op-rename-typing': 122,
    'explorer-op-rename-exists': 122,
    'explorer-op-rename-open-file': 122,
    'explorer-op-delete-file': 122,
    'explorer-op-delete-open': 122,
    'explorer-op-deleted-open': 122,
    'explorer-op-delete-folder': 122,
    'explorer-op-delete-folder-items': 122,
    'explorer-op-refused-session': 122,
    'explorer-op-refused-untrusted': 295,
    'explorer-op-refused-link': 122,
    'explorer-op-refused-large': 122,
    'explorer-op-refused-gone': 122,
    'explorer-op-keyboard': 122,
}
P1_SECTION_NET = 3018
P1_TOC_NET = -10
P1_NET = 3008
P2_NET = 14_097
GROWTH_LIMIT = 5_000
P2_GROWTH_LIMIT = 16_000
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 254 (app origin/main 9a7b0235e)'
assert PIN.count(APP_MAIN) == 1 and PIN.endswith(')')
assert not PIN.endswith('.') and PIN.count('Pass') == 1
assert len(PIN.encode('utf-8')) == 36, len(PIN.encode('utf-8'))
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.startswith(' ') and PIN_SENTENCE.endswith(PIN + '.')
assert PIN_SENTENCE.count(PIN) == 1
assert len(PIN_SENTENCE.encode('utf-8')) == 38

assert BLOCK == 'redact-block' and CHIP == 'redact-chip'
assert A_SIDS == ('redact-block', 'redact-chip')
assert len(B_SIDS) == 25 and len(set(B_SIDS)) == 25
assert len(P1_TARGETS) == 27 and len(set(P1_TARGETS)) == 27
assert not set(A_SIDS) & set(B_SIDS)
assert all(sid.startswith('explorer-op-') for sid in B_SIDS)
assert 'explorer-op-drag-file' not in B_SIDS
assert 'explorer-op-drag-inside' not in B_SIDS
assert 'explorer-op-drag-large' not in B_SIDS
assert 'explorer-op-narrow' not in B_SIDS

assert BLOCK_OPEN_OLD == ('Planned for what is drawn on top; the dots '
                          'themselves are built.')
assert BLOCK_OPEN_NEW == ('Beta. The dots and the count line are built (app pull '
                          'request #2102, app main 9595ab147).')
assert BLOCK_OPEN_OLD.count('Planned') == 1 and 'Beta' not in BLOCK_OPEN_OLD
assert BLOCK_OPEN_NEW.count('#2102') == 1 and BLOCK_OPEN_NEW.count(APP_MAIN_COUNT) == 1
assert BLOCK_OPEN_NEW.startswith('Beta. ') and BLOCK_OPEN_NEW.endswith('.')
assert BLOCK_SENT_OLD.startswith('Planned, not built, and marked in the picture: ')
assert BLOCK_SENT_OLD.endswith('the grey line under the output, ')
assert BLOCK_SENT_NEW.startswith('Built: the grey line under the output of a ')
assert BLOCK_SENT_NEW.endswith('finished, expanded block, ')
assert BLOCK_SENT_OLD.count('Planned') == 1
assert BLOCK_SENT_NEW.count('Planned') == 0
assert len(BLOCK_SENT_OLD.encode('utf-8')) == 79
assert len(BLOCK_SENT_NEW.encode('utf-8')) == 69
assert CHIP_OPEN_OLD == ('Planned for the \u201c2 hidden\u201d mark and its hover '
                         'text. The chip is built:')
assert CHIP_OPEN_NEW == ('Beta. The \u201c2 hidden\u201d mark and its hover text '
                         'are built (app pull request #2102, app main 9595ab147). '
                         'The chip is built:')
assert CHIP_OPEN_OLD.count('\u201c') == 1 and CHIP_OPEN_OLD.count('\u201d') == 1
assert CHIP_OPEN_NEW.count('\u201c') == 1 and CHIP_OPEN_NEW.count('\u201d') == 1
assert CHIP_OPEN_NEW.startswith('Beta. The \u201c2 hidden\u201d')
assert CHIP_OPEN_NEW.count('#2102') == 1 and CHIP_OPEN_NEW.count(APP_MAIN_COUNT) == 1
assert CHIP_MARK_OLD == 'The mark is not built:'
assert CHIP_MARK_NEW == 'The mark is built:'
assert CHIP_MARK_NEW == CHIP_MARK_OLD.replace('not ', '', 1)
assert CHIP_MARK_NEW.endswith(':')

assert PILL.count('style="margin-left:2px"') == 1
assert PILL.count('Planned') == 1
assert BLOCK_PILL_OLD == ('<span class="end">' + PILL + '</span>')
assert BLOCK_PILL_NEW == '<span class="end"></span>'
assert BLOCK_PILL_OLD.count(PILL) == 1
assert BLOCK_PILL_NEW.count(PILL) == 0
assert CHIP_PILL_CTX_OLD.count(PILL) == 1
assert CHIP_PILL_CTX_OLD.startswith('</span></span>')
assert CHIP_PILL_CTX_OLD.endswith('</div><span class="phd">')
assert CHIP_PILL_CTX_NEW == CHIP_PILL_CTX_OLD.replace(PILL, '', 1)
assert CHIP_PILL_CTX_NEW.count(PILL) == 0
assert CHIP_KINDS == ' · AWS access key, AWS secret key'
assert CHIP_PD_OLD == (
    '<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b>'
    ' · AWS access key, AWS secret key</span><span class="end">' + PILL +
    '</span>')
assert CHIP_PD_NEW == (
    '<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b>'
    '</span><span class="end"></span>')
assert CHIP_PD_OLD.count(CHIP_KINDS) == 1
assert CHIP_PD_NEW.count(CHIP_KINDS) == 0
assert CHIP_PD_OLD.count(PILL) == 1
assert CHIP_PD_NEW.count(PILL) == 0
assert CHIP_PD_OLD.count('AWS access key, AWS secret key') == 1
assert CHIP_PD_NEW.count('AWS access key, AWS secret key') == 0
assert CHIP_PD_OLD.count('class="st planned"') == 1
assert CHIP_PD_NEW.count('class="st planned"') == 0
assert CHIP_PD_NEW.endswith('<span class="end"></span>')
assert len(CHIP_PD_OLD.encode('utf-8')) == 215
assert len(CHIP_PD_NEW.encode('utf-8')) == 100
assert len(CHIP_PD_NEW.encode('utf-8')) < len(CHIP_PD_OLD.encode('utf-8'))

assert B_OPEN_OLD == 'Planned: ' and B_OPEN_OLD_DOT == 'Planned. '
assert len(B_OPEN_OLD) == len(B_OPEN_OLD_DOT) == 9
assert B_OPEN_NEW == ('Beta. Built in app pull request #2103 '
                      '(app main 9a7b0235e). ')
assert B_OPEN_NEW.startswith('Beta. Built in app pull request #2103 ')
assert B_OPEN_NEW.endswith('(app main 9a7b0235e). ')
assert B_OPEN_NEW.count('#2103') == 1 and B_OPEN_NEW.count(APP_MAIN) == 1
assert B_OPEN_NEW.count('Planned') == 0
assert B_WEB_START == 'Web: no screen calls rpcWritesApi.mutateFile (R1)'
assert B_WEB_TAIL == 'a folder row has no menu at all.'
assert B_WEB_OLD.startswith(B_WEB_START + ': the tree rows have no create, ')
assert B_WEB_OLD.endswith(B_WEB_TAIL)
assert len(B_WEB_OLD.encode('utf-8')) == 280
assert B_WEB_OLD.count(B_WEB_START) == 1 and B_WEB_OLD.count(B_WEB_TAIL) == 1
assert B_WEB_ALT == ('Web: no screen calls the file actions yet (R1), so this '
                     'frame stays Planned like the others of this family.')
assert B_WEB_ALT.count('Planned') == 1 and B_WEB_ALT.endswith('family.')
assert len(B_WEB_ALT.encode('utf-8')) == 107
assert B_BUILT.startswith('Built: the explorer offers New, Rename and Delete ')
assert B_BUILT.endswith('refusal sentence is shown verbatim.')
assert B_BUILT.count('\u2019') == 2 and B_BUILT.count("'") == 0
assert B_BUILT.count('explorer-op-new-menu') == 1
assert B_BUILT.count('file.mutate') == 0
assert len(B_BUILT.encode('utf-8')) == 326
assert B_WEB_START not in B_BUILT and B_WEB_TAIL not in B_BUILT
assert 'Planned' not in B_BUILT

assert TOOLBAR_OLD == '<i role="button" aria-label="New file" title="New file">'
assert TOOLBAR_NEW == '<i role="button" aria-label="New" title="New">'
assert TOOLBAR_NEW == TOOLBAR_OLD.replace('"New file"', '"New"')
assert TOOLBAR_NEW.count('aria-label="New"') == 1 and TOOLBAR_NEW.count('title="New"') == 1
assert 'New file' not in TOOLBAR_NEW
assert DELETE_SHORTCUT == '<span class="k">Delete</span>'
assert DELETE_ENTRY_OLD.count('Delete\u2026') == 1
assert DELETE_ENTRY_OLD.count(DELETE_SHORTCUT) == 1
assert DELETE_ENTRY_NEW == DELETE_ENTRY_OLD.replace(DELETE_SHORTCUT, '')
assert DELETE_ENTRY_NEW.count('Delete\u2026') == 1
assert DELETE_ENTRY_NEW.count('<span class="k">') == 0
assert DELETE_SIDS == ('explorer-op-menu-file', 'explorer-op-menu-folder')
assert all(sid in B_SIDS for sid in DELETE_SIDS)
assert F2 == 'Rename<span class="k">F2</span>'
assert F2.count('F2') == 1

assert TOC_SUFFIX == ' (Planned)'
assert TOC_SUFFIX.startswith(' ') and TOC_SUFFIX.endswith(')')

assert NEW_SID == 'explorer-op-new-menu'
assert NEW_TITLE == 'Explorer: the New menu'
assert NEW_GROUP == 'Explorer' and NEW_SOURCE in B_SIDS
assert '<' not in NEW_TITLE and '>' not in NEW_TITLE
assert NEW_CAPTION.startswith('Beta. The plus in the explorer\u2019s toolbar ')
assert NEW_CAPTION.endswith(' ' + PIN + '.')
assert NEW_CAPTION.count(PIN) == 1 and NEW_CAPTION.count('#2103') == 1
assert NEW_CAPTION.count('\u2019') == 1 and NEW_CAPTION.count("'") == 0
assert NEW_CAPTION.count('New file') == 1 and NEW_CAPTION.count('New folder') == 1
assert '<' not in NEW_CAPTION and '>' not in NEW_CAPTION
assert len(NEW_CAPTION.encode('utf-8')) == 308
assert NEW_MENU_STYLE == 'left:2px;top:338px;width:244px'
assert NEW_MENU.startswith('<div class="menu" role="menu" aria-label="New" ')
assert NEW_MENU.count('aria-label="New"') == 1
assert NEW_MENU.count('class="mi"') == 2
assert NEW_MENU.count('msep') == 0
assert NEW_MENU.count('role="menuitem"') == 2
assert NEW_MENU.count('>New file') == 1 and NEW_MENU.count('>New folder') == 1
assert re.search(r'<span class="k">[^<]', NEW_MENU) is None
assert 'Folder actions' not in NEW_MENU and 'Delete' not in NEW_MENU
assert NEW_MENU.count('width:244px') == 1
assert GROUP_H == '<p class="group-h">Explorer</p>'
assert LINK == ('<a href="#explorer-op-new-menu">Explorer: the New menu</a>')
assert LINK.count('<a href="#') == 1 and LINK.count('</a>') == 1
assert 'Planned' not in LINK

assert EXPECTED_P1_SECTIONS == 1733
assert EXPECTED_P2_SECTIONS_BEFORE == 26
assert EXPECTED_P2_SECTIONS_AFTER == 27
assert EXPECTED_P2_GROUPS_BEFORE == 9
assert EXPECTED_P2_GROUPS_AFTER == 10
assert len(P1_SECTION_DELTAS) == 27
assert sum(P1_SECTION_DELTAS.values()) == P1_SECTION_NET == 3018
assert P1_TOC_NET == -10
assert P1_NET == P1_SECTION_NET + P1_TOC_NET == 3008
assert P2_NET == 14_097
assert 0 < P1_NET < GROWTH_LIMIT
assert 0 < P2_NET < P2_GROWTH_LIMIT
assert P1_SECTION_DELTAS[BLOCK] == -31
assert P1_SECTION_DELTAS[CHIP] == -116
assert P1_SECTION_DELTAS['explorer-op-menu-file'] == 93
assert P1_SECTION_DELTAS['explorer-op-menu-folder'] == 93
assert P1_SECTION_DELTAS['explorer-op-refused-untrusted'] == 295
for _sid in B_SIDS:
    if _sid not in ('explorer-op-menu-file', 'explorer-op-menu-folder',
                    'explorer-op-refused-untrusted'):
        assert P1_SECTION_DELTAS[_sid] == 122, _sid


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
if DRY:
    WRITE1 = None
    WRITE2 = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
    WRITE2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)
assert WRITE2 is None or os.path.realpath(WRITE2) == os.path.realpath(READ2)


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    return s.replace(old, new, 1)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
            'meta', 'param', 'source', 'track', 'wbr'}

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


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    return sec


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return h2_end, p_end, cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def h2_label(sec, sid):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    assert m and m.group(1) in ('Planned', 'Beta'), (sid, 'h2 label')
    return m.group(1)


def outside_chunks(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        assert text.count(piece) == 1, (label, 'piece count', text.count(piece))
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, (label, 'overlapping allowed spans')
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def toc_link(text, sid, page):
    m = re.search(r'<nav class="toc".*?</nav>', text, re.S)
    assert m, (page, 'no TOC')
    nav = m.group(0)
    links = re.findall(r'<a href="#%s">.*?</a>' % re.escape(sid), nav, re.S)
    assert len(links) == 1, (page, sid, 'TOC link count', len(links))
    link = links[0]
    assert text.count('href="#%s"' % sid) == 1, (page, sid, 'href count')
    assert text.count('id="%s"' % sid) == 1, (page, sid, 'id count')
    return link


def toc_dropped(link):
    if link.endswith(TOC_SUFFIX + '</a>'):
        return link[:-len(TOC_SUFFIX + '</a>')] + '</a>'
    return link


def toc_restore(link, sid):
    """The old link this pass dropped the marker from (only redact-chip had one)."""
    if sid != CHIP:
        return link
    assert link.endswith('</a>'), link
    assert TOC_SUFFIX not in link, link
    return link[:-len('</a>')] + TOC_SUFFIX + '</a>'


SPECIAL = []
SPECIAL_PRINTED = set()


def note_special(sid):
    if sid not in SPECIAL:
        SPECIAL.append(sid)
    if sid not in SPECIAL_PRINTED:
        SPECIAL_PRINTED.add(sid)
        print('special handling: %s caption has a different Web sentence; '
              'it is replaced with the Built paragraph' % sid)


def measure_section(sec, sid):
    _, _, cap = caption_of(sec, sid)
    return {
        'planned': sec.count('Planned'),
        'label_planned': sec.count(LABEL_PLANNED),
        'label_beta': sec.count(LABEL_BETA),
        'toolbar_old': sec.count(TOOLBAR_OLD),
        'toolbar_new': sec.count(TOOLBAR_NEW),
        'delete_shortcut': sec.count(DELETE_SHORTCUT),
        'delete_entry': sec.count('Delete\u2026'),
        'f2': sec.count(F2),
        'pin': sec.count(PIN),
        'built': sec.count(B_BUILT),
        'pills': sec.count(PILL),
        'block_pill': sec.count(BLOCK_PILL_OLD),
        'block_pill_end': sec.count(BLOCK_PILL_NEW),
        'chip_pill_ctx': sec.count(CHIP_PILL_CTX_OLD),
        'chip_pd_old': sec.count(CHIP_PD_OLD),
        'chip_pd_new': sec.count(CHIP_PD_NEW),
        'stage_pills': sec.count('class="st planned"'),
        'stage_kinds': sec.count(CHIP_KINDS),
        'cap_old_open': cap.count(BLOCK_OPEN_OLD) + cap.count(CHIP_OPEN_OLD),
        'cap_new_open': cap.count(BLOCK_OPEN_NEW) + cap.count(CHIP_OPEN_NEW),
        'cap_old_sent': cap.count(BLOCK_SENT_OLD),
        'cap_new_sent': cap.count(BLOCK_SENT_NEW),
        'cap_old_mark': cap.count(CHIP_MARK_OLD),
        'cap_new_mark': cap.count(CHIP_MARK_NEW),
        'cap_web_start': cap.count(B_WEB_START),
        'cap_web_alt': cap.count(B_WEB_ALT),
        'cap_beta_open': cap.count(B_OPEN_NEW),
        'cap_planned_open': cap.count(B_OPEN_OLD),
        'cap_built': cap.count(B_BUILT),
    }


def section_state(sec, sid):
    cap = caption_of(sec, sid)[2]
    label = h2_label(sec, sid)
    if sid == BLOCK:
        new = (label == 'Beta' and cap.startswith(BLOCK_OPEN_NEW) and
               cap.count(BLOCK_SENT_OLD) == 0 and cap.count(BLOCK_SENT_NEW) == 1 and
               cap.count(PIN) == 1 and cap.endswith(' ' + PIN + '.') and
               sec.count(BLOCK_PILL_OLD) == 0 and sec.count(BLOCK_PILL_NEW) == 1)
        old = (label == 'Planned' and cap.startswith(BLOCK_OPEN_OLD) and
               cap.count(BLOCK_SENT_OLD) == 1 and cap.count(BLOCK_SENT_NEW) == 0 and
               cap.count(PIN) == 0 and sec.count(BLOCK_PILL_OLD) == 1 and
               sec.count(BLOCK_PILL_NEW) == 0)
    elif sid == CHIP:
        chip_stage = sec[sec.index('<div class="stage">'):]
        new = (label == 'Beta' and cap.startswith(CHIP_OPEN_NEW) and
               cap.count(CHIP_MARK_OLD) == 0 and cap.count(CHIP_MARK_NEW) == 1 and
               cap.count(PIN) == 1 and cap.endswith(' ' + PIN + '.') and
               sec.count(CHIP_PILL_CTX_OLD) == 0 and sec.count(PILL) == 0 and
               sec.count(BLOCK_PILL_OLD) == 0 and sec.count(BLOCK_PILL_NEW) == 1 and
               sec.count(CHIP_PD_OLD) == 0 and sec.count(CHIP_PD_NEW) == 1 and
               chip_stage.count(CHIP_KINDS) == 0 and
               chip_stage.count('class="st planned"') == 0)
        old = (label == 'Planned' and cap.startswith(CHIP_OPEN_OLD) and
               cap.count(CHIP_MARK_OLD) == 1 and cap.count(CHIP_MARK_NEW) == 0 and
               cap.count(PIN) == 0 and sec.count(CHIP_PILL_CTX_OLD) == 1 and
               sec.count(PILL) == 2 and sec.count(BLOCK_PILL_OLD) == 1 and
               sec.count(BLOCK_PILL_NEW) == 0 and sec.count(CHIP_PD_OLD) == 1 and
               chip_stage.count(CHIP_KINDS) == 1 and
               chip_stage.count('class="st planned"') == 2)
    else:
        new = (label == 'Beta' and cap.startswith(B_OPEN_NEW) and
               cap.count(B_BUILT) == 1 and cap.count(PIN) == 1 and
               cap.endswith(' ' + PIN + '.') and sec.count(TOOLBAR_OLD) == 0 and
               sec.count(TOOLBAR_NEW) == 1 and sec.count(DELETE_SHORTCUT) == 0)
        old = (label == 'Planned' and cap.startswith(B_OPEN_OLD) and
               cap.count(B_BUILT) == 0 and cap.count(PIN) == 0 and
               sec.count(TOOLBAR_OLD) == 1 and sec.count(TOOLBAR_NEW) == 0 and
               sec.count(DELETE_SHORTCUT) == (1 if sid in DELETE_SIDS else 0))
    if new:
        return 'new'
    if old:
        return 'old'
    return None


def build_new_caption(cap, sid):
    if sid == BLOCK:
        out = sub1(cap, BLOCK_OPEN_OLD, BLOCK_OPEN_NEW,
                   'page 1 redact-block caption opening')
        out = sub1(out, BLOCK_SENT_OLD, BLOCK_SENT_NEW,
                   'page 1 redact-block count sentence')
    elif sid == CHIP:
        out = sub1(cap, CHIP_OPEN_OLD, CHIP_OPEN_NEW,
                   'page 1 redact-chip caption opening')
        out = sub1(out, CHIP_MARK_OLD, CHIP_MARK_NEW,
                   'page 1 redact-chip mark sentence')
    else:
        assert cap.startswith(B_OPEN_OLD), (sid, 'caption opening', cap[:40])
        out = B_OPEN_NEW + cap[len(B_OPEN_OLD):]
        i = out.find(B_WEB_START)
        if i >= 0:
            assert out.count(B_WEB_START) == 1, (sid, 'Web start count')
            j = out.find(B_WEB_TAIL, i)
            assert j >= 0, (sid, 'Web tail missing')
            old_para = out[i:j + len(B_WEB_TAIL)]
            assert len(old_para) == 280, (sid, len(old_para))
            out = out[:i] + B_BUILT + out[j + len(B_WEB_TAIL):]
        else:
            # The one known caption with a different Web sentence.
            assert out.count(B_WEB_ALT) == 1, (
                sid, 'different Web sentence', out)
            out = out.replace(B_WEB_ALT, B_BUILT, 1)
            note_special(sid)
        assert B_WEB_START not in out, (sid, 'old Web paragraph remains')
        assert B_WEB_TAIL not in out, (sid, 'old Web tail remains')
    out = out + PIN_SENTENCE
    assert out.count(PIN) == 1, (sid, 'pin count', out.count(PIN))
    assert out.endswith(' ' + PIN + '.'), (sid, 'caption ending')
    return out


def verify_new_section(sec, sid):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert h2_label(sec, sid) == 'Beta', (sid, 'h2 label')
    assert sec.count(LABEL_PLANNED) == 0, (sid, 'Planned label remains')
    assert sec.count(LABEL_BETA) == 1, (sid, 'Beta label count')
    _, _, cap = caption_of(sec, sid)
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.endswith(' ' + PIN + '.'), (sid, 'pin is not the caption ending')
    assert sec.count(B_BUILT) == (0 if sid in A_SIDS else 1), (
        sid, 'Built paragraph count')
    if sid in B_SIDS:
        assert sec.count(TOOLBAR_OLD) == 0, (sid, 'old toolbar button remains')
        assert sec.count(TOOLBAR_NEW) == 1, (sid, 'new toolbar button count')
        assert sec.count(DELETE_SHORTCUT) == 0, (sid, 'Delete shortcut remains')
        assert sec.count(F2) == (1 if sid in DELETE_SIDS else 0), (
            sid, 'F2 shortcut', sec.count(F2))
    else:
        assert sec.count(TOOLBAR_OLD) == 1, (
            sid, 'the redaction stages keep their New file toolbar button')
        assert sec.count(TOOLBAR_NEW) == 0, (sid, 'unexpected New toolbar button')
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    if sid == BLOCK:
        assert cap.startswith(BLOCK_OPEN_NEW), (sid, 'caption opening')
        assert cap.count(BLOCK_OPEN_OLD) == 0, (sid, 'old caption opening')
        assert cap.count(BLOCK_SENT_OLD) == 0, (sid, 'old count sentence')
        assert cap.count(BLOCK_SENT_NEW) == 1, (sid, 'new count sentence')
        assert sec.count(BLOCK_PILL_OLD) == 0, (sid, 'old block pill')
        assert sec.count(BLOCK_PILL_NEW) == 1, (sid, 'empty end span')
        assert sec.count('Planned') == 0, (sid, 'Planned remains', sec.count('Planned'))
    elif sid == CHIP:
        chip_stage = sec[sec.index('<div class="stage">'):]
        assert cap.startswith(CHIP_OPEN_NEW), (sid, 'caption opening')
        assert cap.count(CHIP_OPEN_OLD) == 0, (sid, 'old caption opening')
        assert cap.count(CHIP_MARK_OLD) == 0, (sid, 'old mark sentence')
        assert cap.count(CHIP_MARK_NEW) == 1, (sid, 'new mark sentence')
        assert sec.count(CHIP_PILL_CTX_OLD) == 0, (sid, 'chip pill remains')
        assert sec.count(PILL) == 0, (sid, 'other pills changed', sec.count(PILL))
        assert sec.count(BLOCK_PILL_OLD) == 0, (sid, 'pd-rb pill remains')
        assert sec.count(BLOCK_PILL_NEW) == 1, (sid, 'empty pd-rb end span')
        assert sec.count(CHIP_PD_OLD) == 0, (sid, 'old pd-rb line remains')
        assert sec.count(CHIP_PD_NEW) == 1, (sid, 'new pd-rb line')
        assert chip_stage.count(CHIP_KINDS) == 0, (
            sid, 'AWS kinds remain in the stage', chip_stage.count(CHIP_KINDS))
        assert chip_stage.count('class="st planned"') == 0, (
            sid, 'a Planned pill remains in the stage')
        assert sec.count('AWS access key, AWS secret key') == 0, (
            sid, 'AWS kinds remain in the section')
        assert sec.count('Planned') == 0, (sid, 'Planned remains', sec.count('Planned'))
    else:
        assert cap.startswith(B_OPEN_NEW), (sid, 'caption opening')
        assert not cap.startswith(B_OPEN_OLD), (sid, 'old caption opening')
        assert cap.count(B_WEB_START) == 0, (sid, 'old Web paragraph')
        assert cap.count(B_WEB_ALT) == 0, (sid, 'old alternate Web sentence')
        assert cap.count(B_BUILT) == 1, (sid, 'Built paragraph count')


def build_new_section(sec, sid):
    cap = caption_of(sec, sid)[2]
    if sid == BLOCK:
        out = sub1(sec, LABEL_PLANNED, LABEL_BETA, 'page 1 label ' + sid)
        out = sub1(out, BLOCK_PILL_OLD, BLOCK_PILL_NEW,
                   'page 1 redact-block pill')
    elif sid == CHIP:
        out = sub1(sec, LABEL_PLANNED, LABEL_BETA, 'page 1 label ' + sid)
        out = sub1(out, CHIP_PD_OLD, CHIP_PD_NEW,
                   'page 1 redact-chip pd-rb line')
        out = sub1(out, CHIP_PILL_CTX_OLD, CHIP_PILL_CTX_NEW,
                   'page 1 redact-chip pill')
    else:
        out = sub1(sec, TOOLBAR_OLD, TOOLBAR_NEW, 'page 1 toolbar ' + sid)
        if sid in DELETE_SIDS:
            out = sub1(out, DELETE_ENTRY_OLD, DELETE_ENTRY_NEW,
                       'page 1 Delete shortcut ' + sid)
        else:
            assert out.count(DELETE_ENTRY_OLD) == 0, (
                sid, 'unexpected Delete shortcut')
        out = sub1(out, LABEL_PLANNED, LABEL_BETA, 'page 1 label ' + sid)
    new_cap = build_new_caption(cap, sid)
    out = set_caption(out, sid, cap, new_cap)
    verify_new_section(out, sid)

    # Reversing the exact replacements restores the section byte for byte.
    rev = reverse_section(out, sid)
    assert rev == sec, (sid, 'section changed beyond the exact replacements')
    return out


def reverse_section(sec, sid):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    new_cap = caption_of(sec, sid)[2]
    assert new_cap.endswith(PIN_SENTENCE), (sid, 'caption pin')
    old_cap = new_cap[:-len(PIN_SENTENCE)]
    if sid == BLOCK:
        old_cap = sub1(old_cap, BLOCK_OPEN_NEW, BLOCK_OPEN_OLD,
                       'reverse redact-block opening')
        old_cap = sub1(old_cap, BLOCK_SENT_NEW, BLOCK_SENT_OLD,
                       'reverse redact-block sentence')
        out = set_caption(sec, sid, new_cap, old_cap)
        out = sub1(out, LABEL_BETA, LABEL_PLANNED, 'reverse label ' + sid)
        out = sub1(out, BLOCK_PILL_NEW, BLOCK_PILL_OLD, 'reverse block pill')
    elif sid == CHIP:
        old_cap = sub1(old_cap, CHIP_OPEN_NEW, CHIP_OPEN_OLD,
                       'reverse redact-chip opening')
        old_cap = sub1(old_cap, CHIP_MARK_NEW, CHIP_MARK_OLD,
                       'reverse redact-chip mark')
        out = set_caption(sec, sid, new_cap, old_cap)
        out = sub1(out, LABEL_BETA, LABEL_PLANNED, 'reverse label ' + sid)
        out = sub1(out, CHIP_PILL_CTX_NEW, CHIP_PILL_CTX_OLD,
                   'reverse chip pill')
        out = sub1(out, CHIP_PD_NEW, CHIP_PD_OLD,
                   'reverse chip pd-rb line')
    else:
        assert old_cap.startswith(B_OPEN_NEW), (sid, 'reverse caption opening')
        old_cap = B_OPEN_OLD + old_cap[len(B_OPEN_NEW):]
        old_web = B_WEB_ALT if sid == 'explorer-op-refused-untrusted' else B_WEB_OLD
        old_cap = sub1(old_cap, B_BUILT, old_web, 'reverse Built sentence ' + sid)
        out = set_caption(sec, sid, new_cap, old_cap)
        out = sub1(out, LABEL_BETA, LABEL_PLANNED, 'reverse label ' + sid)
        out = sub1(out, TOOLBAR_NEW, TOOLBAR_OLD, 'reverse toolbar ' + sid)
        if sid in DELETE_SIDS:
            out = sub1(out, DELETE_ENTRY_NEW, DELETE_ENTRY_OLD,
                       'reverse Delete shortcut ' + sid)
    return out


def make_new_page2_section(source_sec):
    """The folder stage with the folder menu replaced by the New menu."""
    assert source_sec.startswith('<section id="%s">' % NEW_SOURCE)
    stage = source_sec[source_sec.index('<div class="stage">'):]
    assert stage.endswith('</section>')
    assert stage.count(' mopen') == 1, ('folder stage open-menu rows',
                                        stage.count(' mopen'))
    stage = stage.replace(' mopen', '', 1)
    assert 'mopen' not in stage, 'open-menu row remains'
    marker = '<div class="menu" role="menu" aria-label="Folder actions"'
    assert stage.count(marker) == 1, 'folder menu marker'
    at = stage.index(marker)
    end = stage.index('</div></main>', at) + len('</div>')
    old_menu = stage[at:end]
    assert old_menu.count('role="menuitem"') == 6, old_menu.count('role="menuitem"')
    assert old_menu.count('msep') == 2, old_menu.count('msep')
    assert old_menu.count('Delete\u2026') == 1
    assert old_menu.count('Rename<span class="k">F2</span>') == 1
    stage = stage[:at] + NEW_MENU + stage[end:]
    assert stage.count(marker) == 0, 'folder menu remains'
    assert stage.count('role="menu" aria-label="New"') == 1
    section = ('<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2>'
               '<p>%s</p>%s' % (NEW_SID, NEW_TITLE, NEW_CAPTION, stage))
    assert section.startswith('<section id="%s">' % NEW_SID)
    assert section.endswith('</section>')
    assert section.count('<section') == 1 and section.count('</section>') == 1
    assert section.count(' id="') == 1
    assert section.count(PIN) == 1
    assert section.count(NEW_CAPTION) == 1
    assert section.count(LABEL_BETA) == 1 and section.count(LABEL_PLANNED) == 0
    assert section.count(TOOLBAR_NEW) == 1 and section.count(TOOLBAR_OLD) == 0
    assert section.count(DELETE_SHORTCUT) == 0
    assert section.count(F2) == 0, 'the folder menu entries are replaced'
    assert section.count('Rename') == 0, 'the folder menu entries are replaced'
    assert section.count('mopen') == 0
    assert section.count('aria-label="New"') >= 2  # menu and toolbar button
    assert section.count('class="mi"') == 2
    assert section.count('msep') == 0
    assert section.count('Delete\u2026') == 0
    assert section.count('>New file') == 1 and section.count('>New folder') == 1
    assert re.search(r'<span class="k">[^<]', section) is None
    assert imbalance(section) == (0, 0), ('new section is unbalanced',
                                          imbalance(section))
    return section


# ------------------------------------------------------------------------------------------------ read both pages
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha = sha256(page2_bytes)
page2_len = len(page2_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
assert page2_before.startswith(page2.SKELETON_HEAD), 'not page 2'
assert page2_before.endswith(page2.SKELETON_TAIL), 'page 2 skeleton tail'
assert not page2_before.endswith('\n'), 'page 2 has a trailing newline'
ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, 'page 1 section ids are not unique'
assert len(ids2_before) in (EXPECTED_P2_SECTIONS_BEFORE,
                            EXPECTED_P2_SECTIONS_AFTER), len(ids2_before)
assert len(set(ids2_before)) == len(ids2_before), 'page 2 section ids are not unique'
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == len(ids2_before)
assert page2_before.count('</section>') == len(ids2_before)
for _sid in P1_TARGETS:
    assert ids1_before.count(_sid) == 1, _sid
    assert ids2_before.count(_sid) == 0, (_sid, 'on page 2')
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert imbalance(page1_before) == (0, 0), ('page 1 is unbalanced',
                                          imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), ('page 2 is unbalanced',
                                          imbalance(page2_before))

old = {sid: read_section(page1_before, sid) for sid in P1_TARGETS}

# The page-1 TOC links exist once each. Only redact-chip still carries the marker.
toc_old = {}
toc_new = {}
for _sid in P1_TARGETS:
    try:
        _link = toc_link(page1_before, _sid, 'page 1')
    except AssertionError as exc:
        _cap = caption_of(old[_sid], _sid)[2]
        missing('page 1', _sid, _cap, 'TOC link', '<a href="#%s">...</a>' % _sid,
                exc)
    toc_old[_sid] = _link
    toc_new[_sid] = toc_dropped(_link)
assert toc_old[BLOCK] == toc_new[BLOCK]
for _sid in B_SIDS:
    assert toc_old[_sid] == toc_new[_sid], (_sid, 'unexpected TOC marker',
                                            toc_old[_sid])

states = {}
for _sid in P1_TARGETS:
    _state = section_state(old[_sid], _sid)
    if _state is None:
        _cap = caption_of(old[_sid], _sid)[2]
        missing('page 1', _sid, _cap, 'section state',
                'a fully planned or fully applied section', 0)
    states[_sid] = _state
old_count = sum(1 for value in states.values() if value == 'old')
new_count = sum(1 for value in states.values() if value == 'new')
assert old_count + new_count == len(P1_TARGETS), states
if old_count not in (0, len(P1_TARGETS)):
    _sid = P1_TARGETS[0]
    _cap = caption_of(old[_sid], _sid)[2]
    missing('page 1', _sid, _cap, 'all target sections old or all applied',
            '%d old or %d new sections' % (len(P1_TARGETS), len(P1_TARGETS)),
            old_count)
APPLIED = old_count == 0
assert APPLIED == (new_count == len(P1_TARGETS))
if APPLIED:
    assert not toc_old[CHIP].endswith(TOC_SUFFIX + '</a>'), toc_old[CHIP]
    assert toc_old[CHIP] == toc_new[CHIP]
else:
    assert toc_old[CHIP].endswith(TOC_SUFFIX + '</a>'), toc_old[CHIP]
    assert toc_new[CHIP] != toc_old[CHIP]
    assert toc_restore(toc_new[CHIP], CHIP) == toc_old[CHIP]

if APPLIED:
    assert len(ids2_before) == EXPECTED_P2_SECTIONS_AFTER, len(ids2_before)
    assert ids2_before[-1] == NEW_SID, ids2_before[-1]
    ids2_existing = ids2_before[:-1]
else:
    assert len(ids2_before) == EXPECTED_P2_SECTIONS_BEFORE, len(ids2_before)
    assert NEW_SID not in ids2_before
    ids2_existing = list(ids2_before)
assert len(ids2_existing) == EXPECTED_P2_SECTIONS_BEFORE
old2 = {sid: read_section(page2_before, sid) for sid in ids2_existing}

# Page 2: the new section and its group are absent on the first run and present
# on a re-run. The group may already exist as the last group; add_group no-ops
# then. Any other state is printed and exits 1.
P2_NEW_MARKER = '<section id="%s">' % NEW_SID
P2_NEW_COUNT = page2_before.count(P2_NEW_MARKER)
P2_GROUP_COUNT = page2_before.count(GROUP_H)
P2_LINK_COUNT = page2_before.count('<a href="#%s">' % NEW_SID)
p2_groups = re.findall(r'<p class="group-h">(.*?)</p>', page2_before)
assert len(p2_groups) in (EXPECTED_P2_GROUPS_BEFORE, EXPECTED_P2_GROUPS_AFTER), p2_groups
if P2_GROUP_COUNT:
    assert P2_GROUP_COUNT == 1, P2_GROUP_COUNT
    assert p2_groups[-1] == NEW_GROUP, p2_groups[-1]
assert page2_before.count('<a href="#') == len(ids2_before), 'page 2 TOC links'
if APPLIED:
    if P2_NEW_COUNT != 1 or P2_GROUP_COUNT != 1 or P2_LINK_COUNT != 1:
        print('page 2: the new section, group or TOC link is missing while '
              'page 1 is already applied')
        print('page 2 new section: %d, group: %d, TOC link: %d'
              % (P2_NEW_COUNT, P2_GROUP_COUNT, P2_LINK_COUNT))
        sys.exit(1)
else:
    if P2_NEW_COUNT != 0 or P2_LINK_COUNT != 0:
        print('page 2: a new section or TOC link is present while page 1 is '
              'still planned')
        print('page 2 new section: %d, TOC link: %d'
              % (P2_NEW_COUNT, P2_LINK_COUNT))
        sys.exit(1)

# ------------------------------------------------------------------------------------------------ already applied
if APPLIED:
    # Reconstruct the planned sections from the applied ones by reversing the
    # same exact replacements, so the report and the byte checks still have the
    # old counts and the old page sizes.
    old_recon = {}
    new_secs = {}
    for _sid in P1_TARGETS:
        new_secs[_sid] = old[_sid]
        old_recon[_sid] = reverse_section(new_secs[_sid], _sid)
        assert build_new_section(old_recon[_sid], _sid) == new_secs[_sid], (
            _sid, 'reverse then forward does not restore the applied section')

    page1_old = page1_before
    for _sid in reversed(P1_TARGETS):
        page1_old = sub1(page1_old, new_secs[_sid], old_recon[_sid],
                         'reverse page 1 ' + _sid)
    toc_old_recon = {}
    for _sid in P1_TARGETS:
        _current = toc_link(page1_before, _sid, 'page 1')
        assert _current == toc_dropped(_current), (_sid, 'TOC marker remains')
        _old_link = toc_restore(_current, _sid)
        toc_old_recon[_sid] = _old_link
        if _old_link != _current:
            page1_old = sub1(page1_old, _current, _old_link,
                             'reverse page 1 TOC ' + _sid)
    assert len(section_ids(page1_old)) == EXPECTED_P1_SECTIONS
    assert page1_old.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_old.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_old.count(PIN) == 0, page1_old.count(PIN)
    assert page1_old.count(LABEL_PLANNED) == page1_before.count(
        LABEL_PLANNED) + len(P1_TARGETS), 'reconstructed page 1 labels'
    assert imbalance(page1_old) == (0, 0), ('reconstructed page 1 is unbalanced',
                                           imbalance(page1_old))
    assert blen(page1_before) - blen(page1_old) == P1_NET, (
        blen(page1_before) - blen(page1_old), P1_NET)
    for _sid in P1_TARGETS:
        assert measure_section(new_secs[_sid], _sid)['label_beta'] == 1, _sid
        assert measure_section(old_recon[_sid], _sid)['label_planned'] == 1, _sid

    # Page 2: strip the one section, one TOC link and one group heading to get
    # the original page 2 back.
    expected_new = make_new_page2_section(new_secs[NEW_SOURCE])
    assert P2_NEW_COUNT == 1 and page2_before.count(expected_new) == 1
    page2_old = page2_before
    page2_old = sub1(page2_old, expected_new, '', 'reverse page 2 section')
    page2_old = sub1(page2_old, LINK, '', 'reverse page 2 TOC link')
    page2_old = sub1(page2_old, GROUP_H + '\n  ', '', 'reverse page 2 group')
    assert len(section_ids(page2_old)) == EXPECTED_P2_SECTIONS_BEFORE
    assert page2_old.count('<section id=') == EXPECTED_P2_SECTIONS_BEFORE
    assert page2_old.count('</section>') == EXPECTED_P2_SECTIONS_BEFORE
    assert page2_old.count('<p class="group-h">') == EXPECTED_P2_GROUPS_BEFORE
    assert page2_old.count(PIN) == 0
    assert page2_old.startswith(page2.SKELETON_HEAD)
    assert page2_old.endswith(page2.SKELETON_TAIL)
    assert imbalance(page2_old) == (0, 0), ('reconstructed page 2 is unbalanced',
                                           imbalance(page2_old))
    assert blen(page2_before) - blen(page2_old) == P2_NET, (
        blen(page2_before) - blen(page2_old), P2_NET)

    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len, 'page 2 size changed on a re-run'
    print('already applied')
    page1_after = page1_before
    page2_after = page2_before
    page1_after_bytes = page1_bytes
    page2_after_bytes = page2_bytes
    page1_after_len = page1_len
    page2_after_len = page2_len
    page1_delta = 0
    page2_delta = 0
    new_section = expected_new
    toc_old = toc_old_recon
    old = old_recon
    page1_old_sha = sha256(page1_old)
    page2_old_sha = sha256(page2_old)
    counts1_before = {sid: measure_section(old_recon[sid], sid)
                      for sid in P1_TARGETS}
    counts1_after = {sid: measure_section(new_secs[sid], sid)
                     for sid in P1_TARGETS}
    counts2_before = {sid: measure_section(old2[sid], sid) for sid in ids2_existing}
    counts2_after = dict(counts2_before)
else:
    # -------------------------------------------------------------------------------------------- page 1 edit
    new_secs = {}
    for _sid in P1_TARGETS:
        _sec = old[_sid]
        _cap = caption_of(_sec, _sid)[2]
        try:
            new_secs[_sid] = build_new_section(_sec, _sid)
        except AssertionError as exc:
            print('page 1: missing exact string in section %s: %s'
                  % (_sid, exc))
            print('caption: %s' % _cap)
            sys.exit(1)

    page1_after = page1_before
    for _sid in P1_TARGETS:
        page1_after = sub1(page1_after, old[_sid], new_secs[_sid],
                           'page 1 section ' + _sid)
    for _sid in P1_TARGETS:
        if toc_new[_sid] != toc_old[_sid]:
            page1_after = sub1(page1_after, toc_old[_sid], toc_new[_sid],
                               'page 1 TOC ' + _sid)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, (
        'page 1 section ids or order changed')
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == len(P1_TARGETS), page1_after.count(PIN)
    assert page1_after.count(B_BUILT) == len(B_SIDS), page1_after.count(B_BUILT)
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(
        LABEL_PLANNED) - len(P1_TARGETS), (
        'Planned h2 labels outside the target sections changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(
        LABEL_BETA) + len(P1_TARGETS), (
        'Beta h2 labels outside the target sections changed')
    assert page1_after.count(TOOLBAR_OLD) == page1_before.count(
        TOOLBAR_OLD) - len(B_SIDS), 'old toolbar buttons outside the targets changed'
    assert page1_after.count(TOOLBAR_NEW) == page1_before.count(
        TOOLBAR_NEW) + len(B_SIDS), 'new toolbar buttons outside the targets changed'
    assert page1_after.count(DELETE_SHORTCUT) == page1_before.count(
        DELETE_SHORTCUT) - len(DELETE_SIDS), 'Delete shortcuts outside the targets changed'
    assert page1_after.count(F2) == page1_before.count(F2), 'F2 shortcuts changed'
    assert page1_after.count(PILL) == page1_before.count(PILL) - 3, (
        'Planned pills outside the targets changed')
    for _sid in P1_TARGETS:
        assert page1_after.count(toc_new[_sid]) == 1, (_sid, 'new TOC link count')
        assert page1_after.count('href="#%s"' % _sid) == 1, (_sid, 'href count')
        assert page1_after.count('id="%s"' % _sid) == 1, (_sid, 'id count')
        if toc_new[_sid] != toc_old[_sid]:
            assert page1_after.count(toc_old[_sid]) == 0, (_sid, 'old TOC link remains')

    for _sid in P1_TARGETS:
        verify_new_section(new_secs[_sid], _sid)
        assert measure_section(new_secs[_sid], _sid)['label_beta'] == 1, _sid

    _p1_old_pieces = [('page 1 ' + sid, old[sid]) for sid in P1_TARGETS]
    _p1_old_pieces += [('page 1 TOC ' + sid, toc_old[sid]) for sid in P1_TARGETS]
    _p1_new_pieces = [('page 1 ' + sid, new_secs[sid]) for sid in P1_TARGETS]
    _p1_new_pieces += [('page 1 TOC ' + sid, toc_new[sid]) for sid in P1_TARGETS]
    assert outside_chunks(page1_after, _p1_new_pieces) == outside_chunks(
        page1_before, _p1_old_pieces), (
        'page 1 bytes outside the target sections and TOC links changed')
    reverted = page1_after
    for _sid in reversed(P1_TARGETS):
        reverted = sub1(reverted, new_secs[_sid], old[_sid],
                        'reverse page 1 ' + _sid)
    for _sid in reversed(P1_TARGETS):
        if toc_new[_sid] != toc_old[_sid]:
            reverted = sub1(reverted, toc_new[_sid], toc_old[_sid],
                            'reverse page 1 TOC ' + _sid)
    assert reverted == page1_before, 'page 1 changed outside the target sections'
    assert page1_before.count('\n') == page1_after.count('\n'), (
        'page 1 newline count changed')
    assert page1_before.count('\r') == page1_after.count('\r'), (
        'page 1 carriage-return count changed')
    assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
        'page 1 trailing newline changed')

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    actual1_deltas = {sid: blen(new_secs[sid]) - blen(old[sid])
                      for sid in P1_TARGETS}
    assert actual1_deltas == P1_SECTION_DELTAS, actual1_deltas
    actual1_toc_delta = sum(blen(toc_new[sid]) - blen(toc_old[sid])
                            for sid in P1_TARGETS)
    assert actual1_toc_delta == P1_TOC_NET, (actual1_toc_delta, P1_TOC_NET)
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert abs(page1_delta) < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    assert page1_after_len < page1_len + GROWTH_LIMIT, (
        page1_after_len, page1_len, GROWTH_LIMIT)
    assert imbalance(page1_after) == (0, 0), (
        'page 1 is unbalanced after the edit', imbalance(page1_after))
    counts1_before = {sid: measure_section(old[sid], sid) for sid in P1_TARGETS}
    counts1_after = {sid: measure_section(new_secs[sid], sid)
                     for sid in P1_TARGETS}

    # -------------------------------------------------------------------------------------------- page 2 edit
    group_added = P2_GROUP_COUNT == 0
    if group_added:
        grouped = page2.add_group(NEW_GROUP, page2_before)
        assert grouped.count(GROUP_H) == 1, grouped.count(GROUP_H)
        assert re.findall(r'<p class="group-h">(.*?)</p>', grouped)[-1] == NEW_GROUP
    else:
        grouped = page2_before
    new_section = make_new_page2_section(new_secs[NEW_SOURCE])
    page2_after = page2.insert_section(grouped, new_section, None, NEW_TITLE)
    assert page2_after != page2_before
    assert page2_after.startswith(page2.SKELETON_HEAD)
    assert page2_after.endswith(page2.SKELETON_TAIL)
    assert not page2_after.endswith('\n')
    assert page2_after.count('<!doctype html>') == 1
    assert page2_after.count('</body></html>') == 1
    assert imbalance(page2_after) == (0, 0), (
        'page 2 is unbalanced after the edit', imbalance(page2_after))
    assert page2_after.count(PIN) == 1, page2_after.count(PIN)
    assert page2_after.count(LINK) == 1, page2_after.count(LINK)
    assert page2_after.count('<a href="#') == page2_before.count('<a href="#') + 1
    assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS_AFTER
    assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS_AFTER
    after_groups = re.findall(r'<p class="group-h">(.*?)</p>', page2_after)
    assert len(after_groups) == EXPECTED_P2_GROUPS_AFTER, after_groups
    assert after_groups[-1] == NEW_GROUP, after_groups[-1]
    assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)

    after_sections = page2.read_sections(page2_after)
    assert len(after_sections) == EXPECTED_P2_SECTIONS_AFTER, len(after_sections)
    assert list(after_sections) == ids2_existing + [NEW_SID], list(after_sections)
    assert set(after_sections) - set(old2) == {NEW_SID}
    assert after_sections[NEW_SID] == new_section
    for _sid in ids2_existing:
        assert after_sections[_sid] == old2[_sid], _sid
        assert after_sections[_sid].count(PIN) == 0, _sid

    nav_before = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
    nav_after = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
    assert nav_after == nav_before[:-len('</nav>')] + LINK + '</nav>', (
        'the TOC changed beyond the one new link')
    assert nav_after.count('<a href="#') == nav_before.count('<a href="#') + 1
    assert page2_after.count('<a href="#%s">' % NEW_SID) == 1
    assert page2_after.index(GROUP_H) < page2_after.index(new_section)
    assert page2_after.index(new_section) < page2_after.index('<p class="note">')

    stripped = page2_after
    stripped = sub1(stripped, new_section, '', 'strip page 2 section')
    stripped = sub1(stripped, LINK, '', 'strip page 2 TOC link')
    stripped = sub1(stripped, GROUP_H + '\n  ', '', 'strip page 2 group')
    assert stripped == page2_before, 'page 2 changed beyond the new section and link'

    page2_after_bytes = page2_after.encode('utf-8')
    page2_after_len = len(page2_after_bytes)
    page2_delta = page2_after_len - page2_len
    expected_p2_delta = blen(new_section) + blen(LINK)
    if group_added:
        expected_p2_delta += blen(GROUP_H + '\n  ')
    assert page2_delta == expected_p2_delta, (page2_delta, expected_p2_delta)
    assert page2_delta == P2_NET, (page2_delta, P2_NET)
    assert 0 < page2_delta < P2_GROWTH_LIMIT, page2_delta
    assert page2_after_len < PAGE2_LIMIT, page2_after_len
    counts2_before = {sid: measure_section(old2[sid], sid) for sid in ids2_existing}
    counts2_after = dict(counts2_before)


# ------------------------------------------------------------------------------------------------ reports
def report_p1(before, after, already, before_len, after_len, before_sha,
              after_sha, text):
    print('page 1 sections: %d%s'
          % (len(section_ids(text)), ' (unchanged)' if already else ''))
    for sid in P1_TARGETS:
        b, a = before[sid], after[sid]
        marker = 'dropped' if toc_old[sid] != toc_new[sid] else 'none'
        print('page 1 %s label: Planned -> Beta; Planned words %d -> %d; '
              'TOC marker %s' % (sid, b['planned'], a['planned'], marker))
        if sid in B_SIDS:
            print('page 1 %s toolbar button: New file %d -> %d, New %d -> %d; '
                  'Delete shortcut %d -> %d; F2 %d -> %d'
                  % (sid, b['toolbar_old'], a['toolbar_old'],
                     b['toolbar_new'], a['toolbar_new'],
                     b['delete_shortcut'], a['delete_shortcut'],
                     b['f2'], a['f2']))
        else:
            print('page 1 %s Planned pills: %d -> %d; pd-rb end span: %d -> %d; '
                  'stage Planned pills %d -> %d; AWS kinds %d -> %d'
                  % (sid, b['pills'], a['pills'],
                     b['block_pill_end'], a['block_pill_end'],
                     b['stage_pills'], a['stage_pills'],
                     b['stage_kinds'], a['stage_kinds']))
        print('page 1 %s section bytes: %d -> %d (%+d)'
              % (sid, blen(old[sid]), blen(new_secs[sid]),
                 blen(new_secs[sid]) - blen(old[sid])))
    print('page 1 target sections bytes delta: %+d' % P1_SECTION_NET)
    print('page 1 TOC link bytes delta: %+d' % P1_TOC_NET)
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: abs(delta) < %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, abs(after_len - before_len) < GROWTH_LIMIT,
             GROWTH_LIMIT - abs(after_len - before_len)))
    print('page 1 bytes outside the twenty-seven sections and TOC links: '
          'byte-identical%s' % (' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


def report_p2(before, after, already, before_len, after_len, before_sha,
              after_sha, text):
    print('page 2 sections: %d%s'
          % (len(section_ids(text)), ' (unchanged)' if already else ''))
    for sid in ids2_existing:
        b, a = before[sid], after[sid]
        print('page 2 %s Planned words: %d -> %d (untouched)'
              % (sid, b['planned'], a['planned']))
    print('page 2 group Explorer: %d (last group: %s)'
          % (text.count(GROUP_H), 'yes' if GROUP_H in text else 'no'))
    print('page 2 new section: %s (%s, Beta)'
          % (NEW_SID, NEW_TITLE))
    print('page 2 new section bytes: %d' % blen(new_section))
    print('page 2 TOC links: %d -> %d'
          % (EXPECTED_P2_SECTIONS_BEFORE, page2_after.count('<a href="#')))
    print('page 2 bytes before: %d' % before_len)
    print('page 2 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page 2 bytes delta: %+d' % (after_len - before_len))
    print('page 2 growth cap: abs(delta) < %d: %s (headroom %+d)'
          % (P2_GROWTH_LIMIT, abs(after_len - before_len) < P2_GROWTH_LIMIT,
             P2_GROWTH_LIMIT - abs(after_len - before_len)))
    print('page 2 sha256 before: %s' % before_sha)
    print('page 2 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


# ------------------------------------------------------------------------------------------------ write
if APPLIED:
    print('page 1 already applied: nothing written')
    print('page 2 already applied: nothing written')
elif DRY:
    print('dry run: nothing written')
else:
    write_text(WRITE1, page1_after)
    write_text(WRITE2, page2_after)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 updated: %s' % WRITE2)

# The bytes on disk are the ones just computed, and nothing else moved.
if APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 changed on a re-run'
elif DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
    assert sha256(open(WRITE1, 'rb').read()) == sha256(page1_after_bytes)
    assert sha256(open(WRITE2, 'rb').read()) == sha256(page2_after_bytes)
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_after_len

report_p1(counts1_before, counts1_after, APPLIED,
          page1_len - P1_NET if APPLIED else page1_len,
          page1_after_len,
          page1_old_sha if APPLIED else page1_sha,
          sha256(page1_after_bytes), page1_after)
report_p2(counts2_before, counts2_after, APPLIED,
          page2_len - P2_NET if APPLIED else page2_len,
          page2_after_len,
          page2_old_sha if APPLIED else page2_sha,
          sha256(page2_after_bytes), page2_after)
if SPECIAL:
    print('special handling: %s' % ', '.join(SPECIAL))
print('page 1 bytes: %d -> %d (%+d)'
      % (page1_len - P1_NET if APPLIED else page1_len, page1_after_len,
         P1_NET if APPLIED else page1_delta))
print('page 2 bytes: %d -> %d (%+d)'
      % (page2_len - P2_NET if APPLIED else page2_len, page2_after_len,
         P2_NET if APPLIED else page2_delta))
print('page 1 sha256: %s' % sha256(page1_after_bytes))
print('page 2 sha256: %s' % sha256(page2_after_bytes))
if APPLIED:
    print('second run: page 1 and page 2 byte-identical (nothing written)')
