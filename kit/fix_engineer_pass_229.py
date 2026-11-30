#!/usr/bin/env python3
"""Engineer, pass 229: the comment peek card and a new project's icon and publish.

Page 1 (artifacts/engineer-designs.html) is frozen: it is read only, never written.
The seven new frames go to artifacts/engineer-designs-2.html, using kit/page2.py the
way kit/fix_engineer_pass_227.py does.

Page 2:
  group "Editor: the comment peek card"
    editor-comment-peek          the inline thread card removed, the card overlaid under line 16
    editor-comment-peek-stale    the out-of-date comment's picture, same card treatment
    editor-comment-peek-flip     the dot and card moved to line 29, the card above the line
    editor-comment-peek-narrow   the narrow editor picture, the stale card at the editor width
  group "Add a project: icon and publish at creation"
    add-project-new-options      the New project dialog with the Icon row and an unchecked publish box
    add-project-new-publish      the same with the box checked and Create and publish…
    add-project-new-no-host      the same without the publish row

The pictures are read from page 1: editor-comment, editor-comment-out-of-date,
editor-narrow and add-project-new. Page 1's sections are not edited.

Idempotent via the pin "Pass 229 (app origin/main 7bc0331ec)" in PAGE 2. All counts
asserted; page 1 is byte-identical; page 2's existing sections are byte-identical.
--out-page2 PATH is for a dry run only.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

PIN = 'Pass 229 (app origin/main 7bc0331ec)'
END = 'Sample data. Pass 229 note.'
GROUP_A = 'Editor: the comment peek card'
GROUP_B = 'Add a project: icon and publish at creation'
EXISTING = [
    's-x-maint-requests',
    's-x-maint-requests-empty',
    's-x-maint-requests-error',
    's-x-maint-process-paused',
    's-x-maint-pause-failed',
]
MAX_GROWTH = 130000


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if arg('--out-page2'):
    page2.PAGE2 = os.path.abspath(arg('--out-page2'))


def sub1(s, old, new, what=''):
    assert s.count(old) == 1, (what or old[:120], s.count(old))
    return s.replace(old, new)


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


# ------------------------------------------------------------------------------------------------ page 1, read only
page1_before = open(page2.PAGE1, encoding='utf-8').read()
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry the skeleton'
assert page1_before.startswith('<title>Orbyn Engineer Designs</title>')
page1_sha = hashlib.sha256(page1_before.encode('utf-8')).hexdigest()
P1 = page2.read_sections(page1_before)
P1_IDS = list(P1)
assert len(P1_IDS) == len(set(P1_IDS)), 'page 1 section ids are not unique'
assert len(P1_IDS) == 1733, len(P1_IDS)
for sid in ('editor-comment', 'editor-comment-out-of-date', 'editor-narrow', 'add-project-new'):
    assert sid in P1, sid

# The card is a .menu: page 1's popover class. Its 0 0 0 1px ring is the 1 px
# edge; the radius, background and drop shadow come from the same rule, so the
# card follows Light, Dark and Dim without this pass adding a colour.
assert '.menu{position:absolute;background:var(--main);border-radius:12px;' in page1_before
assert 'box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2)' in page1_before
assert '.app[data-th="dark"] .menu,.app[data-th="dim"] .menu' in page1_before


def source_stage(sid):
    sec = P1[sid]
    stage = sec[sec.index('<div class="stage">'):sec.rindex('</section>')]
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    assert stage.count('<div class="stage">') == 1, sid
    assert stage.count(' id="') == 0, sid
    assert stage.count('<section') == 0, sid
    return stage


def line_html(stage, number):
    """The one pd-l line with this number, as page 1 draws it."""
    found = re.findall(
        r'<div class="pd-l[^"]*"><i[^>]*>%d</i><code>.*?</code></div>' % number,
        stage, re.S)
    assert len(found) == 1, (number, len(found))
    return found[0]


def inline_card(stage, number):
    """The inline .cmt2 thread card that follows a line, as page 1 draws it."""
    line = line_html(stage, number)
    at = stage.index(line) + len(line)
    assert stage.startswith('<div class="cmt2">', at), number
    row = stage.index('<div class="row">', at)
    end = stage.index('</div>', row) + len('</div>')
    end = stage.index('</div>', end) + len('</div>')
    card = stage[at:end]
    assert card.startswith('<div class="cmt2">') and card.endswith('</div></div>'), number
    assert card.count('<div class="cmt2">') == 1, number
    return line, card


def relativize(stage):
    """The overlay's containing block: the editor area, not the page."""
    assert stage.count('<div class="pd-code">') == 1
    return sub1(stage, '<div class="pd-code">',
                '<div class="pd-code" style="position:relative">', 'pd-code')


def line_markers(stage):
    """Every editor line's gutter text, in order: numbers, or + for the hover row."""
    return re.findall(r'<div class="pd-l[^"]*"><i[^>]*>([^<]*)</i>', stage)


# The card content, from page 1. The label is muted; the text is the comment.
BASIC = ('<span style="font-size:12px;color:var(--t2);white-space:normal">Also allow relative '
         'paths like <span class="mono" style="font-size:11.5px">./settings</span>.</span>')
# The same emphasis page 1's editor-comment-out-of-date uses for the stale line.
OUT_OF_DATE = ('<span class="t3" style="display:flex;align-items:center;gap:6px">'
               '<svg class="ic xs" aria-hidden="true"><use href="#i-alert"/></svg>'
               'Out of date: the file was edited</span>')
WAS = ('<span class="t3 mono" style="font-size:11.5px;white-space:normal;overflow-wrap:anywhere">'
       'Was: return inside(next) ? next : &quot;/&quot;</span>')
STALE = BASIC + OUT_OF_DATE + WAS
assert STALE.count('Out of date: the file was edited') == 1
assert STALE.count('Was: return inside(next) ? next : &quot;/&quot;') == 1
for body in (BASIC, STALE):
    assert 'Agent' not in body and 'Reply' not in body and 'Resolve' not in body
    assert 'Sent to the agent' not in body


def card(line, body, style):
    out = ('<div class="menu cmt-peek" role="dialog" aria-modal="false" '
           'aria-label="Comment on line %d" tabindex="-1" style="%s">'
           '<span class="t3" style="font-size:11.5px">You</span>%s'
           '<span class="ghost sm" role="button" style="align-self:flex-start">Remove comment</span>'
           '</div>' % (line, style, body))
    assert out.count('role="dialog"') == 1
    assert out.count('aria-label="Comment on line %d"' % line) == 1
    assert out.count('Remove comment') == 1
    assert out.count('role="button"') == 1
    assert 'Reply' not in out and 'Resolve' not in out and 'Agent' not in out
    assert 'Sent to the agent' not in out
    # The menu class is page 1's popover: its 0 0 0 1px ring is the 1 px edge,
    # and the radius, background and drop shadow (theme-aware in dark and dim)
    # come from that class. This pass sets no colour, border or shadow of its own.
    assert 'class="menu cmt-peek"' in out
    assert 'border:' not in out and 'box-shadow' not in out
    return out


STYLE_BELOW_16 = 'left:44px;top:99px;width:420px;padding:10px 12px;gap:8px'
STYLE_ABOVE_29 = 'left:44px;bottom:calc(100% - 327px);width:420px;padding:10px 12px;gap:8px'
# The narrow editor's code column is 277 px (331 px pd-code less the 44 px gutter
# and 10 px right padding); 8 px each side leaves 261 px, starting 8 px right of
# the gutter. The card stays below line 21: there is room below it here.
STYLE_BELOW_21 = 'left:52px;top:194px;width:261px;padding:10px 12px;gap:8px'


def pressed_line(line, number):
    """Keep the line's dot and make it the active one: the page's t1 token."""
    old = '<i>%d</i>' % number
    assert line.count(old) == 1
    return line.replace(
        old, '<i style="--t2:var(--t1)" aria-label="Comment on line %d, open">%d</i>' % (number, number))


# ------------------------------------------------------------------------------------------------ frame 1
stage = source_stage('editor-comment')
line16, cmt = inline_card(stage, 16)
assert 'pd-cur pd-dot' in line16 and 'pd-chg' not in line16
line16_on = pressed_line(line16, 16)
stage = sub1(stage, line16 + cmt, line16_on + card(16, BASIC, STYLE_BELOW_16),
             'frame 1 inline card')
stage = relativize(stage)
assert stage.count('class="cmt2"') == 0 and stage.count('Remove comment') == 1
assert stage.count('Agent') == 0 and stage.count('Reply') == 0 and stage.count('Resolve') == 0
assert stage.count('Sent to the agent') == 0
assert stage.count('aria-label="Comment on line 16"') == 1
assert stage.count('Comment on line 16, open') == 1 and stage.count('pd-dot') == 1
assert stage.count('top:99px') == 1 and stage.count('left:44px') == 1
FRAME1 = stage

# ------------------------------------------------------------------------------------------------ frame 2
stage = source_stage('editor-comment-out-of-date')
line16, cmt = inline_card(stage, 16)
assert 'pd-cur pd-dot' in line16
line16_on = pressed_line(line16, 16)
stage = sub1(stage, line16 + cmt, line16_on + card(16, STALE, STYLE_BELOW_16),
             'frame 2 inline card')
stage = relativize(stage)
assert stage.count('class="cmt2"') == 0 and stage.count('Remove comment') == 1
assert stage.count('Agent') == 0 and stage.count('Reply') == 0 and stage.count('Resolve') == 0
assert stage.count('Out of date: the file was edited') == 1
assert stage.count('Was: return inside(next) ? next : &quot;/&quot;') == 1
assert stage.count('aria-label="Comment on line 16"') == 1
assert stage.count('Comment on line 16, open') == 1 and stage.count('pd-dot') == 1
FRAME2 = stage

# ------------------------------------------------------------------------------------------------ frame 3
stage = source_stage('editor-comment')
line16, cmt = inline_card(stage, 16)
plain16 = sub1(line16, 'class="pd-l pd-cur pd-dot"', 'class="pd-l"', 'frame 3 old dot')
stage = sub1(stage, line16 + cmt, plain16, 'frame 3 inline card')
line29 = line_html(stage, 29)
assert 'pd-dot' not in line29 and 'pd-cur' not in line29
line29 = sub1(line29, '<div class="pd-l">', '<div class="pd-l pd-cur pd-dot">', 'frame 3 line 29')
line29 = pressed_line(line29, 29)
stage = sub1(stage, line_html(stage, 29), line29 + card(29, BASIC, STYLE_ABOVE_29),
             'frame 3 card')
stage = relativize(stage)
assert stage.count('class="cmt2"') == 0 and stage.count('Remove comment') == 1
assert stage.count('pd-dot') == 1 and 'Comment on line 29' in stage
assert stage.count('top:99px') == 0 and stage.count('bottom:calc(100% - 327px)') == 1
assert stage.count('Agent') == 0 and stage.count('Reply') == 0 and stage.count('Resolve') == 0
FRAME3 = stage

# ------------------------------------------------------------------------------------------------ frame 4
stage = source_stage('editor-narrow')
line21 = line_html(stage, 21)
assert 'pd-cur pd-chg pd-dot' in line21
plain21 = line21
line21 = pressed_line(line21, 21)
stage = sub1(stage, plain21, line21 + card(21, STALE, STYLE_BELOW_21), 'frame 4 card')
stage = relativize(stage)
assert stage.count('class="cmt2"') == 0 and stage.count('Remove comment') == 1
assert stage.count('pd-dot') == 1 and 'Comment on line 21' in stage
assert stage.count('Out of date: the file was edited') == 1
assert stage.count('Was: return inside(next) ? next : &quot;/&quot;') == 1
assert stage.count('width:261px') == 1 and stage.count('left:52px') == 1
FRAME4 = stage

# The inline card is gone and nothing else moved: every editor line 12 to 30 is
# still there, once, in order, and each frame has exactly one overlay.
for frame_id, frame in (('editor-comment-peek', FRAME1),
                        ('editor-comment-peek-stale', FRAME2),
                        ('editor-comment-peek-flip', FRAME3),
                        ('editor-comment-peek-narrow', FRAME4)):
    expected = [str(n) for n in range(12, 31)]
    if frame_id != 'editor-comment-peek-narrow':      # that picture has no hover + on 19
        expected = [str(n) for n in range(12, 19)] + ['+'] + [str(n) for n in range(20, 31)]
    assert line_markers(frame) == expected, (frame_id, line_markers(frame))
    assert frame.count('class="menu cmt-peek"') == 1, frame_id
    assert frame.count('role="dialog"') == 1, frame_id
    assert frame.count('pd-code" style="position:relative"') == 1, frame_id

# ------------------------------------------------------------------------------------------------ the New project dialog
CREATED = ('<span class="t3" style="font-size:12px">Created in '
           '<span class="mono">~/Documents/Github</span>, your base directory. '
           '<span class="link">Change</span></span>')
CREATES = ('<span class="t3" style="font-size:12px">Creates a folder with a README and an '
           'initial commit, so worktrees work.</span>')
ICON_ROW = ('<div style="display:flex;align-items:center;justify-content:space-between;gap:12px">'
            '<label>Icon</label>'
            '<span class="sel" style="height:30px;padding-left:6px">'
            '<span class="pv"><span class="pl" style="background:var(--c1)">O</span></span>'
            'Automatic<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>'
            '</span></div>')
PUBLISH = 'Publish to GitHub as a private repository'
PUBLISH_OFF = ('<span class="chk" style="font-size:12px"><span class="cbx"></span>%s</span>'
               % PUBLISH)
PUBLISH_ON = ('<span class="chk" style="font-size:12px"><span class="cbx on">'
              '<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg></span>%s</span>'
              % PUBLISH)
CREATE_PROJECT = '<span class="btn">Create project</span>'
CREATE_PUBLISH = '<span class="btn">Create and publish…</span>'


def new_project_stage(publish):
    """publish is None (no row), False (unchecked) or True (checked)."""
    stage = source_stage('add-project-new')
    assert stage.count(CREATED) == 1 and stage.count(CREATES) == 1
    assert stage.count(CREATE_PROJECT) == 1 and stage.count(CREATE_PUBLISH) == 0
    stage = sub1(stage, CREATED, CREATED + ICON_ROW, 'icon row')
    if publish is not None:
        stage = sub1(stage, CREATES, CREATES + (PUBLISH_ON if publish else PUBLISH_OFF),
                     'publish row')
    if publish is True:
        stage = sub1(stage, CREATE_PROJECT, CREATE_PUBLISH, 'publish button')
    assert stage.count(ICON_ROW) == 1 and stage.count('>Icon</label>') == 1
    assert stage.count('Automatic') == 1
    if publish is None:
        assert stage.count(PUBLISH) == 0 and stage.count('class="cbx') == 0
        assert stage.count(CREATE_PROJECT) == 1
    elif publish is False:
        assert stage.count(PUBLISH) == 1 and stage.count('class="cbx"') == 1
        assert stage.count('class="cbx on"') == 0 and stage.count(CREATE_PROJECT) == 1
    else:
        assert stage.count(PUBLISH) == 1 and stage.count('class="cbx on"') == 1
        assert stage.count('class="cbx"') == 0 and stage.count(CREATE_PUBLISH) == 1
        assert stage.count(CREATE_PROJECT) == 0
    assert stage.count('<div class="dlg"') == 1 and stage.count('<div class="scrim">') == 1
    return stage


FRAME5 = new_project_stage(False)
FRAME6 = new_project_stage(True)
FRAME7 = new_project_stage(None)

# ------------------------------------------------------------------------------------------------ the seven sections
NEW = {}       # id -> (title, caption, stage)
AFTER = {}     # id -> page-1 sibling it would follow; page 2 appends when absent


def caption(text):
    text = text.strip()
    assert not any(c in text for c in '<>—'), text
    cap = 'Planned. ' + text + ' ' + PIN + '. ' + END
    assert cap.startswith('Planned. ') and cap.endswith(END)
    assert cap.count(PIN) == 1
    assert '<' not in cap and '>' not in cap and '—' not in cap
    assert cap.count('Sample data. Pass 229 note.') == 1
    return cap


def add_frame(sid, title, text, stage, after):
    assert sid not in NEW
    cap = caption(text)
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    NEW[sid] = (title, cap, stage)
    AFTER[sid] = after


A_ORDER = ['editor-comment-peek', 'editor-comment-peek-stale',
           'editor-comment-peek-flip', 'editor-comment-peek-narrow']
B_ORDER = ['add-project-new-options', 'add-project-new-publish', 'add-project-new-no-host']

add_frame('editor-comment-peek', 'Editor: comment peek card',
          'The comment peek card, as agreed for the app\'s editor. It opens from the comment dot in the '
          'gutter (click, or Enter or Space when the dot has focus), sits under the commented line and '
          'covers the lines below it without moving them. It closes on Esc (focus returns to the dot), '
          'on a click away, and when another dot opens; one card is open at a time. It is a non-modal '
          'dialog labelled “Comment on line 16”; focus goes to the card and Tab stays inside it until it '
          'closes. It holds the author, “You”, the comment and Remove comment, which acts at once with no '
          'confirmation because the comment is the person’s own unsent note. There is no reply and no '
          'Resolve: these comments are composer chips that ride the next message and the agent has not '
          'answered them. The list of comments under the editor stays. editor-comment, drawn earlier on '
          'page 1, shows the inline design the app does not build.',
          FRAME1, 's-x-maint-stop-confirm')
add_frame('editor-comment-peek-stale', 'Editor: comment peek card, out of date',
          'The peek card for a comment whose lines changed. It keeps the comment text and says “Out of '
          'date: the file was edited”, with “Was:” and the line as it was when the comment was written, '
          'and Remove comment as the one act. The comment is not moved to other lines and an edit later '
          'does not bring it back; a comment whose lines are all still there, unchanged and in one block, '
          'follows them to their new numbers instead.',
          FRAME2, 'editor-comment-peek')
add_frame('editor-comment-peek-flip', 'Editor: comment peek card near the bottom edge',
          'When there is less room below the commented line inside the editor than the card’s height, the '
          'card flips above the line and is anchored to the line’s top. The side and width stay the same.',
          FRAME3, 'editor-comment-peek-stale')
add_frame('editor-comment-peek-narrow', 'Editor: comment peek card in a narrow window',
          'In a narrow window the card takes the editor’s width minus 8 px on each side and keeps its '
          'position under the line, or above it when there is no room below. The long “Was:” line wraps.',
          FRAME4, 'editor-comment-peek-flip')

add_frame('add-project-new-options', 'Add a project: New project with an icon and a publish choice',
          'A new project can have an icon and an optional private publish at creation. The Icon row uses '
          'the same picker as the project’s icon setting and starts on Automatic (no icon chosen). The '
          'publish checkbox is unchecked by default and is shown only when GitHub is signed in.',
          FRAME5, 's-x-maint-diag-states')
add_frame('add-project-new-publish', 'Add a project: New project, publish checked',
          'With the box checked, Create makes the project, then opens the existing Publish repository flow '
          'already set to Private and to the project’s name; nothing is published until the person presses '
          'Publish there. The button says “Create and publish…” so the next step is not a surprise.',
          FRAME6, 'add-project-new-options')
add_frame('add-project-new-no-host', 'Add a project: New project, no git host signed in',
          'When no git host is signed in, the publish row is not drawn at all, not disabled; the Icon row '
          'stays.',
          FRAME7, 'add-project-new-publish')

assert len(NEW) == 7, len(NEW)
assert list(NEW) == A_ORDER + B_ORDER, list(NEW)
assert len(A_ORDER) == 4 and len(B_ORDER) == 3


def section(sid):
    title, cap, stage = NEW[sid]
    return ('<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p>%s</section>'
            % (sid, title, cap, stage))


NEW_SECTIONS = {sid: section(sid) for sid in NEW}
for sid, sec in NEW_SECTIONS.items():
    assert sec.startswith('<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2>'
                          % (sid, NEW[sid][0])), sid
    assert sec.count(' id="') == 1, sid
    assert sec.count('<section') == 1 and sec.endswith('</section>'), sid
    assert re.findall(r'sbb-label">([^<]*)</span>', sec) == ['Planned'], sid
    assert sec.count(PIN) == 1, sid
    cap = sec[sec.index('<p>') + 3:sec.index('</p>')]
    assert cap.startswith('Planned. ') and cap.endswith(END), sid
    assert '<' not in cap and '>' not in cap and '—' not in cap, sid
    assert imbalance(sec) == (0, 0), (sid, imbalance(sec))
    assert sec.count('Sample data. Pass 229 note.') == 1, sid

for sid, sec in NEW_SECTIONS.items():
    assert sid not in P1, (sid, 'already on page 1')
ids = re.findall(r'<section id="([^"]+)">', ''.join(NEW_SECTIONS.values()))
assert len(ids) == 7 and len(set(ids)) == 7

# ------------------------------------------------------------------------------------------------ page 2
assert os.path.exists(page2.PAGE2), 'page 2 is missing'
# The file on main was built before page 2 carried the platform skeleton. Read
# and later write the same HTML string, upgraded first, so the frame insertions
# happen inside the body and never after </body></html>.
p2_disk_bytes_before = os.path.getsize(page2.PAGE2)
page2_before = page2.upgrade_page2_skeleton()
assert page2_before.startswith(page2.SKELETON_HEAD)
assert page2_before.endswith(page2.SKELETON_TAIL)
assert page2_before.count('<!doctype html>') == 1
assert page2_before.count('<title>Orbyn Engineer Designs 2</title>') == 1
p2_after_upgrade_bytes = os.path.getsize(page2.PAGE2)
P2_BEFORE = page2.read_sections(page2_before)
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
nav_before = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
new_links = ''.join('<a href="#%s">%s</a>' % (sid, NEW[sid][0]) for sid in NEW)
assert new_links.count('<a href="#') == 7


def report(page2_text, p2_bytes_before, p2_after_upgrade, p2_bytes_after, growth):
    P2 = page2.read_sections(page2_text)
    print('page 1 unchanged:', open(page2.PAGE1, 'rb').read() == page1_before.encode('utf-8'))
    print('page 1 sections:', len(P1), '(unchanged)')
    print('page 2 sections:', len(P2), list(P2))
    print('page 2 bytes on disk before:', p2_bytes_before)
    print('page 2 bytes after skeleton upgrade:', p2_after_upgrade)
    print('page 2 bytes after:', p2_bytes_after)
    print('page 2 growth:', growth, 'bytes (under 130,000)')
    print('page 2 first 60:', page2_text[:60])
    print('page 2 last 40:', page2_text[-40:])
    print('doctype count:', page2_text.count('<!doctype html>'))
    print('title count:', page2_text.count('<title>Orbyn Engineer Designs 2</title>'))
    on_page1 = [sid for sid in NEW if sid in P1]
    print('seven ids on page 1:', len(on_page1), on_page1)
    print('group headings:', [g for g in (GROUP_A, GROUP_B) if page2_text.count('>%s</p>' % g) == 1])
    print('pin count in page 2:', page2_text.count(PIN))


if PIN in page2_before:
    # A re-run: the pin means the seven sections were written. Verify all of
    # them, then leave page 2 alone.
    assert len(P2_BEFORE) == 12, len(P2_BEFORE)
    assert list(P2_BEFORE) == EXISTING + A_ORDER + B_ORDER, list(P2_BEFORE)
    for sid, sec in NEW_SECTIONS.items():
        assert P2_BEFORE[sid] == sec, sid
    nav = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
    assert nav == nav_before
    assert nav.count(new_links) == 1
    for sid in NEW:
        assert nav.count('<a href="#%s">%s</a>' % (sid, NEW[sid][0])) == 1, sid
    assert page2_before.count(PIN) == 7, page2_before.count(PIN)
    assert page2_before.count('<p class="group-h">%s</p>' % GROUP_A) == 1
    assert page2_before.count('<p class="group-h">%s</p>' % GROUP_B) == 1
    assert open(page2.PAGE1, 'rb').read() == page1_before.encode('utf-8')
    print('page 2 already applied: nothing to do')
    report(page2_before, p2_disk_bytes_before, p2_after_upgrade_bytes,
           p2_after_upgrade_bytes, 0)
    sys.exit(0)

assert len(P2_BEFORE) == 5, len(P2_BEFORE)
assert list(P2_BEFORE) == EXISTING, list(P2_BEFORE)
assert page2_before.count(PIN) == 0
assert page2_before.count('<p class="group-h">%s</p>' % GROUP_A) == 0
assert page2_before.count('<p class="group-h">%s</p>' % GROUP_B) == 0
assert nav_before.count('<a href="#') == 5 and nav_before.count(new_links) == 0
assert page2_before.count('<p class="note">') == 1

page2_after = page2.add_group(GROUP_A, page2_before)
for sid in A_ORDER:
    page2_after = page2.insert_section(page2_after, NEW_SECTIONS[sid], AFTER[sid], NEW[sid][0])
page2_after = page2.add_group(GROUP_B, page2_after)
for sid in B_ORDER:
    page2_after = page2.insert_section(page2_after, NEW_SECTIONS[sid], AFTER[sid], NEW[sid][0])

P2_AFTER = page2.read_sections(page2_after)
assert list(P2_AFTER) == EXISTING + A_ORDER + B_ORDER, list(P2_AFTER)
assert len(P2_AFTER) == 12, len(P2_AFTER)
assert len(set(P2_AFTER)) == 12
assert not set(P2_AFTER) & set(P1_IDS), 'an id is on both pages'
assert page2_after.count(PIN) == 7, page2_after.count(PIN)
assert page2_after.count('<p class="group-h">%s</p>' % GROUP_A) == 1
assert page2_after.count('<p class="group-h">%s</p>' % GROUP_B) == 1
assert page2_after.count('<p class="note">') == 1
assert imbalance(page2_after) == (0, 0), imbalance(page2_after)

# Group A comes first and its four frames are in order, then group B and its three.
order = page2_after
at_a = order.index('<p class="group-h">%s</p>' % GROUP_A)
at_b = order.index('<p class="group-h">%s</p>' % GROUP_B)
assert at_a < order.index(NEW_SECTIONS[A_ORDER[0]]) < order.index(NEW_SECTIONS[A_ORDER[-1]]) < at_b
assert at_b < order.index(NEW_SECTIONS[B_ORDER[0]]) < order.index(NEW_SECTIONS[B_ORDER[-1]])

# Every existing section of page 2 is byte-identical, and the file differs only
# by the new sections, their two group headings and their seven links.
for sid in EXISTING:
    assert P2_AFTER[sid] == P2_BEFORE[sid], sid
stripped = page2_after
for sid in NEW:
    stripped = stripped.replace(NEW_SECTIONS[sid], '', 1)
for group in (GROUP_A, GROUP_B):
    stripped = stripped.replace('<p class="group-h">%s</p>\n  ' % group, '', 1)
stripped = stripped.replace(new_links, '', 1)
assert stripped == page2_before, 'page 2 changed beyond the new frames, headings and links'
head = page2_before[:page2_before.index('<nav class="toc"')]
foot = page2_before[page2_before.index('<p class="note">'):]
assert page2_after.startswith(head), 'page 2 head changed'
assert page2_after.endswith(foot), 'page 2 footer changed'

# The nav keeps every old link, then the seven new links, in picture order.
nav_after = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
assert nav_after == nav_before[:-len('</nav>')] + new_links + '</nav>', 'nav changed beyond the new links'
assert nav_after.count('<a href="#') == 12, nav_after.count('<a href="#')
pos = -1
for sid in NEW:
    link = '<a href="#%s">%s</a>' % (sid, NEW[sid][0])
    assert nav_after.count(link) == 1, sid
    at = nav_after.index(link)
    assert at > pos, sid
    pos = at
assert nav_after.count(page2.PAGE1_LINK) == 1

# The skeleton is present once and at the ends; the title is inside the body once.
assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert page2_after.count('<title>Orbyn Engineer Designs 2</title>') == 1

# Page 1 is frozen: it was never written, and its sections are the same set, in
# the same order, byte for byte. The platform wraps page 1, so it has no skeleton.
page1_after = open(page2.PAGE1, encoding='utf-8').read()
assert hashlib.sha256(page1_after.encode('utf-8')).hexdigest() == page1_sha
assert page1_after == page1_before
assert page2.read_sections(page1_after) == P1
assert page2.section_ids(page1_after) == P1_IDS

# ------------------------------------------------------------------------------------------------ write
after_bytes_text = page2_after.encode('utf-8')
p2_after_bytes = len(after_bytes_text)
growth = p2_after_bytes - p2_disk_bytes_before
assert growth > 0, growth
assert growth < MAX_GROWTH, growth
assert p2_after_bytes < 1000000, p2_after_bytes

if page2_after != page2_before:
    page2.write_page2(page2_after)
    assert os.path.getsize(page2.PAGE2) == p2_after_bytes
    print('page 2 updated')
else:
    print('page 2 already applied: nothing to do')

assert open(page2.PAGE1, 'rb').read() == page1_before.encode('utf-8')
assert open(page2.PAGE1, encoding='utf-8').read() == page1_before
report(page2_after, p2_disk_bytes_before, p2_after_upgrade_bytes,
       os.path.getsize(page2.PAGE2), growth)
print('new ids on page 1:', [sid for sid in NEW if sid in P1])
