#!/usr/bin/env python3
"""Engineer page, pass 186: the issue-write frames (F68) and the Clear all blocks frames (G17).

Read against the app (origin/main 08fa490d6, 26 Nov 2026) and docs:
  docs/issues.md (Issues, "Issue writes and list controls", "Create, comment, react, templates and project binding")
  and docs/command-blocks.md (Clear all blocks, the Person write merged in #1497).
  web/src/features/issues/: IssuesPage.tsx, IssueDetail.tsx, IssueComment.tsx, IssueEdit.tsx, IssueStateMenu.tsx,
  Planned.tsx, api.ts, http.ts, edit.ts, issues.css; tests IssueComment.test.tsx, IssueEdit.test.tsx,
  IssueDetail.test.tsx, http.test.ts.
  web/src/features/panels/terminal/TerminalDrawerBody.tsx (the tab menu), blocks/CommandBlocks.tsx.
Frames: new issue-write-* frames and new block-clear-* frames; five existing frames get the minimum edits
(issues-detail-built, issues-list-built, t3gap-issue-detail, t3gap-issue-detail-state-menu, block-menu) and the
TOC entries that go with them. Nothing is removed; every other existing section is asserted byte-identical.

Idempotent: does nothing once the pin "Pass 186 (app origin/main 08fa490d6)" is in the page.
--out PATH writes to PATH and leaves the artifact alone.
All counts asserted; bytes outside the changed sections are asserted identical."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
PIN = 'Pass 186 (app origin/main 08fa490d6)'
if PIN in src:
    print('already applied: nothing to do')
    sys.exit(0)

APP = 'app origin/main 08fa490d6'


# ---------------------------------------------------------------- helpers
def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new):
    assert text.count(old) == 1, (old[:150], text.count(old))
    return text.replace(old, new)


def div_at(s, pos):
    """The outerHTML of the div that starts at pos."""
    assert s.startswith('<div', pos), s[pos:pos + 60]
    depth = 0
    for m in re.finditer(r'<div\b|</div>', s[pos:]):
        depth += -1 if m.group(0) == '</div>' else 1
        if depth == 0:
            return s[pos:pos + m.end()]
    raise AssertionError('unbalanced div at %d' % pos)


def div_from(s, marker):
    pos = s.index(marker)
    start = s.rindex('<div', 0, pos)
    return div_at(s, start)


def ic(name, sm=True, style='', view=''):
    st = ' style="%s"' % style if style else ''
    vb = ' viewBox="%s"' % view if view else ''
    return ('<svg class="ic%s"%s aria-hidden="true"%s><use href="#i-%s"/></svg>'
            % (' sm' if sm else '', st, vb, name))


def icon_button(name, label, extra=''):
    return ('<span class="icb" role="button" aria-label="%s" title="%s"%s>%s</span>'
            % (label, label, extra, ic(name)))


def ghost(label, icon=None, sm=False, extra=''):
    return ('<span class="ghost%s" role="button"%s>%s%s</span>'
            % (' sm' if sm else '', extra, (ic(icon) if icon else ''), label))


def button(label, icon=None, sm=False, kind='btn', extra=''):
    return ('<span class="%s%s" role="button"%s>%s%s</span>'
            % (kind, ' sm' if sm else '', extra, (ic(icon) if icon else ''), label))


def planned_control(icon, label):
    """A control the design draws and the beta does not build: disabled, with the Planned pill."""
    return ('<span style="display:inline-flex;align-items:center;gap:6px">'
            '<span class="icb" role="button" aria-label="%s" title="%s is not available yet." style="width:20px;height:20px;opacity:.55">%s</span>'
            '<span class="st planned"><i class="sd"></i>Planned</span></span>' % (label, label, ic(icon)))


def av2(initials, color='var(--c1)'):
    return '<span class="av2" style="background:%s">%s</span>' % (color, initials)


def pill(text, dot=None):
    d = ('<i style="width:7px;height:7px;border-radius:50%;background:%s;flex:none"></i>' % dot) if dot else ''
    return '<span class="pillx" style="height:20px;padding:0 8px;gap:5px">%s%s</span>' % (d, text)


def kv(key, value, flex=False):
    style = ' style="display:flex;gap:4px;align-items:center"' if flex else ''
    return '<div class="kv"><span>%s</span><b%s>%s</b></div>' % (key, style, value)


OPEN_GLYPH = ic('rec')
CLOSED_GLYPH = ic('ok', style='color:var(--t3)')
NOT_PLANNED_GLYPH = ('<svg class="ic sm" aria-hidden="true" style="color:var(--t3)" viewBox="0 0 24 24">'
                     '<circle cx="12" cy="12" r="8.5"/><path d="M6.5 17.5l11-11"/></svg>')


def state_button_open():
    return ('<span style="display:inline-flex;align-items:center">'
            '<span class="sel" style="flex:none" aria-haspopup="menu" aria-label="State: Open">%s&nbsp;Open%s</span></span>'
            % (OPEN_GLYPH, ic('down')))


def state_planned_open():
    return ('<span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, Open">%s Open'
            '<span class="st planned"><i class="sd"></i>Planned</span></span>' % OPEN_GLYPH)


def state_text_open():
    return ('<span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, Open">%s Open</span>'
            % OPEN_GLYPH)


def label_pills():
    return ('<span class="pillx" style="height:20px;padding:0 8px;gap:5px">'
            '<i style="width:7px;height:7px;border-radius:50%;background:var(--c4);flex:none"></i>bug</span>'
            '<span class="pillx" style="height:20px;padding:0 8px;gap:5px">'
            '<i style="width:7px;height:7px;border-radius:50%;background:var(--c1);flex:none"></i>auth</span>')


def plus_live(label):
    return ('<span class="icb" role="button" aria-label="%s" style="width:20px;height:20px">%s</span>'
            % (label, ic('plus')))


def plus_planned(label):
    return ('<span class="icb" role="button" aria-label="%s" style="width:20px;height:20px;opacity:.55">%s</span>'
            '<span class="st planned"><i class="sd"></i>Planned</span>' % (label, ic('plus')))


def labels_live(extra=''):
    return label_pills() + plus_live('Change labels') + extra


def labels_planned(extra=''):
    return label_pills() + plus_planned('Change labels') + extra


def assignees_live(extra=''):
    return ('<span class="avs"><span class="av2" style="background:var(--c1)">RC</span></span>'
            + plus_live('Change assignees') + extra)


def assignees_planned(extra=''):
    return ('<span class="avs"><span class="av2" style="background:var(--c1)">RC</span></span>'
            + plus_planned('Change assignees') + extra)


def desc_card(body, pencil='live', who='riley', initials='RC', when='opened 2 days ago'):
    p = {'live': icon_button('edit', 'Edit description'),
         'planned': planned_control('edit', 'Edit description'),
         'none': ''}[pencil]
    return ('<div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px">'
            + av2(initials) + '<b style="font-weight:500">' + who + '</b>'
            '<span class="t3" style="font-size:12px">' + when + '</span>'
            '<span style="margin-left:auto;display:inline-flex;align-items:center;gap:6px">' + p + '</span></div>'
            + body + '</div>')


def comment_card(initials, color, who, when, body):
    return ('<div class="card" style="gap:6px"><div style="display:flex;align-items:center;gap:8px">'
            + av2(initials, color) + '<b style="font-weight:500">%s</b>'
            '<span class="t3" style="font-size:12px">%s</span></div>'
            '<span class="t2">%s</span></div>' % (who, when, body))


def facts(state_html, labels_html=None, assignees_html=None, after_labels='', after_assignees=''):
    return ('<div class="card" style="gap:2px">'
            + kv('State', state_html, flex=True)
            + kv('Tracker', 'GitHub · github.com')
            + kv('Author', 'riley')
            + kv('Assignees', assignees_html if assignees_html is not None else assignees_live(), flex=True)
            + after_assignees
            + kv('Labels', labels_html if labels_html is not None else labels_live(), flex=True)
            + after_labels
            + kv('Opened', '2 days ago')
            + kv('Updated', '4 min ago')
            + '</div>')


def linked_threads():
    return ('<div class="card" style="gap:6px"><div class="kv" style="height:auto">'
            '<b style="font-weight:500;color:var(--t1)">Linked threads</b></div>'
            '<div style="display:flex;justify-content:space-between;align-items:baseline">'
            '<b style="font-weight:500">Fix login redirect</b><span class="t3" style="font-size:12px">Running</span></div>'
            '<span class="t3" style="font-size:12px">Claude Code · fix/login</span>'
            + ghost('Start a thread from this issue', icon='plus', sm=True,
                    extra=' style="align-self:flex-start;margin-top:4px"')
            + '</div>')


def ecol(title, sub, acts, body):
    return ('<div class="ecol"><div class="ph bar"><h3>%s</h3><span class="sub">%s</span>'
            '<div class="acts">%s</div></div>%s</div>' % (title, sub, acts, body))


def cols(left, right):
    return ('<div class="cols"><div class="blk" style="gap:12px">%s</div>'
            '<div class="blk" style="gap:10px">%s</div></div>' % (left, right))


def actions_row(host='GitHub'):
    return ('<div style="display:flex;gap:8px;align-items:center">'
            '<span class="ghost" role="button">%s Open on %s</span>%s</div>'
            % (ic('share'), host, button('Start a thread')))


def gitlab_actions():
    return ('<div style="display:flex;gap:8px;align-items:center">'
            '<span class="ghost" role="button">%s Open in GitLab</span>%s</div>'
            % (ic('share'), button('Start a thread')))


def frame(sid, title, label, caption, main_html, height='800px'):
    return ('<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>'
            '<div class="stage"><div class="app uni has-side" style="height:%s">%s'
            '<main class="emain ">%s</main>%s'
            % (sid, title, label, caption, height, SHELL, main_html, TAIL))



def cap(block, caption):
    """Replace the section's one caption paragraph."""
    m = re.search(r'</h2><p>.*?</p>', block, re.S)
    assert m, block[:200]
    return block[:m.start()] + '</h2><p>' + caption + '</p>' + block[m.end():]


def head(block, title, label):
    m = re.search(r'<h2>.*?<span class="sbb-label">[^<]*</span></h2>', block, re.S)
    assert m, block[:200]
    return block[:m.start()] + '<h2>' + title + '<span class="sbb-label">' + label + '</span></h2>' + block[m.end():]


def rep(block, old, new):
    assert block.count(old) == 1, (old[:120], block.count(old))
    return block.replace(old, new)

# ---------------------------------------------------------------- the shell shared by the detail frames
BASE_DETAIL = sec(src, 'issues-detail-built').group(0)
_i = BASE_DETAIL.index('<main class="emain ">')
SHELL = BASE_DETAIL[BASE_DETAIL.index('<div class="tb">'):_i]           # window bar + ebody + sidebar
TAIL = '</div></div></div></section>'

NEW = []          # (anchor id, [section html, ...]) in document order
TOC = []          # (anchor id, [(id, title), ...])
EDITED = []       # (id, fn(block) -> block)

# ================================================================ FRAME SET
# ================================================================ the issue-write frames (F68)
# The page these frames draw: the built Issue page (app origin/main 08fa490d6) with two comments. Each frame swaps in
# the writer it is about: the create dialog, the comment box, an editor, a picker, the state menu or the reaction bar.
DESC_TEXT = ('<span class="t2">After sign-in the app opens <span class="code">/home</span> even when '
             '<span class="code">next</span> names another page. Steps: open <span class="code">/settings</span> '
             'signed out, sign in, and watch the address.</span>'
             '<span class="t2">Expected: the page that asked for sign-in.</span>')
COMMENTS = (comment_card('SR', 'var(--c2)', 'sam', '1 day ago',
                         'Reproduced. The redirect reads <span class="code">next</span> but never uses it.')
            + comment_card('MK', 'var(--c2)', 'mika', '4 hours ago',
                           'The picker has the same problem when it is opened from a link.'))
DETAIL_TITLE = 'Login sends people back to /home'
DETAIL_SUB = '#412 · GitHub · orbyn-dev/orbyn-engineering'
ISSUE_FRAMES = []            # (section html, TOC title) in TOC order


def add_issue(html, toc_title):
    ISSUE_FRAMES.append((html, toc_title))


def detail(left, right, actions=None):
    return cols((actions or actions_row()) + left, right)


def comment_box_ready(draft, count='1 of 64 KiB', placeholder=None):
    body = draft if draft else ''
    if placeholder:
        field = ('<div class="field" style="height:auto;min-height:84px;align-items:flex-start;padding:10px 12px;color:var(--t3)">'
                 + placeholder + '</div>')
    else:
        field = ('<div class="field" style="height:auto;min-height:84px;align-items:flex-start;padding:10px 12px;color:var(--t1);line-height:1.5;white-space:pre-wrap">'
                 + body + '</div>')
    return ('<div class="card" style="gap:8px" role="group" aria-label="Comment">'
            '<span class="t3" style="font-size:12px">Comment</span>'
            + field +
            '<div style="display:flex;align-items:center;justify-content:flex-end;gap:8px">'
            '<span class="t3" style="font-size:12px;margin-right:auto">' + count + '</span>'
            + button('Comment', sm=True) + '</div></div>')


def comment_box_refused(draft, error):
    return ('<div class="card" style="gap:8px" role="group" aria-label="Comment">'
            '<span class="t3" style="font-size:12px">Comment</span>'
            '<div class="field" style="height:auto;min-height:84px;align-items:flex-start;padding:10px 12px;color:var(--t1);line-height:1.5;white-space:pre-wrap">'
            + draft + '</div>'
            '<div style="display:flex;align-items:center;justify-content:flex-end;gap:8px">'
            '<span class="t3" style="font-size:12px;margin-right:auto">1 of 64 KiB</span>'
            + button('Comment', sm=True) + '</div>'
            '<span style="color:var(--red);font-size:12px">' + error + '</span></div>')


def comment_box_planned():
    return ('<div class="card" style="gap:8px" role="group" aria-label="Comment">'
            '<span class="t3" style="font-size:12px">Comment</span>'
            '<div class="field" style="height:auto;min-height:84px;align-items:flex-start;padding:10px 12px;color:var(--t3);background:var(--raise)">&nbsp;</div>'
            '<div style="display:flex;align-items:center;justify-content:flex-end;gap:8px">'
            '<span class="t3" style="font-size:12px;margin-right:auto">Commenting is not available in this version.</span>'
            '<span class="btn sm dis">Comment</span>'
            '<span class="st planned"><i class="sd"></i>Planned</span></div></div>')


COMMENT_DRAFT = 'The same happens from the settings link. Retrying with the cookie build.'

CAP_COMMENT = ('Beta. The comment box under the comments, as built (#1633, IssueComment.tsx): the label, the box, the count in KiB and one Comment button. '
               'One click is one POST /api/issues/item/comment through the page-wide one-write guard, so a second click, or another control’s write, sends nothing; '
               'the stored comment then shows after the tracker’s own comments, oldest first, and its count goes up by one. The text goes in as the body field, never '
               'as markup. A blank comment, or one over 64 KiB, is refused on this side before anything is sent; the count is bytes of UTF-8, not characters. A failed '
               'write loses nothing: the draft stays exactly as typed, the form says why and that nothing changed, and Comment sends the same text once more '
               '(issue-write-comment-refused). A first 404 or 405 that is not not_found is not a refusal of the write but “no such route”: the box goes back to Planned '
               'and stays there (issue-write-comment-planned). The write is Person-class: the desktop shell sends its person key; a browser tab with no shell gets 403 '
               'desktop_required, “This action is only available in the desktop app.”, in the same line. The page draws the box; the issue panel tab stays read-only. '
               'Not observed against a real tracker. Tests: IssueComment.test.tsx (one write; a second click while it is in flight sends nothing; two submits in one tick '
               'are one write; the text is sent exactly as typed and not trimmed; a failed write keeps the draft; a blank or over-64 KiB comment is refused before '
               'sending; a first “no such route” answer goes back to Planned). Source: ' + APP +
               ' (web/src/features/issues/IssueComment.tsx, http.ts, edit.ts, api.ts; docs/issues.md, “Create, comment, react”).')

CAP_COMMENT_REFUSED = ('Beta. A comment the tracker refuses: the form says why and that nothing changed, keeps the draft exactly as typed, and Comment is offered again — the '
                       'retry is one more click and one more write of the same text, never an automatic one. The reason is the service’s own sentence, never the tracker’s raw '
                       'reply (here “GitHub refused access to this repository.”; a rate-limited answer names when to try again, and an unreadable answer is “GitHub did not '
                       'answer.”). Nothing was posted, so nothing appears among the comments and the count is unchanged. A browser tab with no desktop shell gets 403 '
                       'desktop_required in the same line. A first 404 or 405 that is not not_found is not this state: the box goes back to Planned. Tests: '
                       'IssueComment.test.tsx, “a failed write loses nothing: the draft stays, the form says nothing changed, and the retry works”. Source: ' + APP +
                       ' (IssueComment.tsx, http.ts, edit.ts).')

CAP_COMMENT_PLANNED = ('Beta. The box when this service has no comment route: the first answer was a 404 or 405 that is not not_found, so commenting is not offered. The box is '
                       'kept and drawn disabled, the foot says “Commenting is not available in this version.”, Comment is off and a Planned note sits beside it; nothing is sent '
                       'and the state stays for the life of this client, so a service that does not offer commenting is never shown a success. This is the app’s built '
                       'behaviour (api.ts markNotOffered/useCommentRefused; Planned.tsx PlannedNote), not a target. A tracker refusal is a different state: the box stays live '
                       'and says nothing changed (issue-write-comment-refused). Tests: IssueComment.test.tsx, “a first write that meets ‘no such route’ says so and the box goes '
                       'back to Planned: no success is shown”. Source: ' + APP + ' (IssueComment.tsx, Planned.tsx, api.ts).')

add_issue(frame('issue-write-comment', 'Issue: a comment', 'Beta', CAP_COMMENT,
                ecol(DETAIL_TITLE, DETAIL_SUB, '',
                     detail(desc_card(DESC_TEXT) + COMMENTS + comment_box_ready(COMMENT_DRAFT),
                            facts(state_button_open()) + linked_threads()))),
          'Issue: a comment')
add_issue(frame('issue-write-comment-refused', 'Issue: a comment the tracker refused', 'Beta', CAP_COMMENT_REFUSED,
                ecol(DETAIL_TITLE, DETAIL_SUB, '',
                     detail(desc_card(DESC_TEXT) + COMMENTS
                            + comment_box_refused(COMMENT_DRAFT, 'GitHub refused access to this repository. Nothing changed.'),
                            facts(state_button_open()) + linked_threads()))),
          'Issue: a comment the tracker refused')
add_issue(frame('issue-write-comment-planned', 'Issue: commenting not offered', 'Beta', CAP_COMMENT_PLANNED,
                ecol(DETAIL_TITLE, DETAIL_SUB, '',
                     detail(desc_card(DESC_TEXT) + COMMENTS + comment_box_planned(),
                            facts(state_button_open()) + linked_threads()))),
          'Issue: commenting not offered')


# ---- issues-detail-built: the app now draws the comment box under the comments (built, #1633)
def edit_detail_built(block):
    block = cap(block, (
        'Beta. The page as the app draws it: the header is the title with “#412 · GitHub · owner/repo”; Open on GitHub and Start a thread; the description (its pencil opens '
        'the editor, issue-write-description); the comments as plain entries, oldest first (the first 50); then the comment box (#1633), which '
        'sends nothing until the person presses Comment. There are no activity events and no comment count. Facts: State, Tracker, Host when the tracker reports one, '
        'Author, Assignees and Labels with their built writers, Opened, Updated. Linked threads lists them and offers Start a thread from this issue. The writers are '
        'hidden until the service offers them: their frames are issue-write-comment (with -refused and -planned), issue-write-description, issue-write-labels, '
        'issue-write-assignees, issue-write-not-offered and t3gap-issue-detail-state-menu. Read against ' + APP +
        ': web features/issues, docs/issues.md, orbyn-contracts issues.rs, orbyn-core issues. Every name, number and label in the frame is a sample. The Linked pull '
        'requests card is not drawn: the app hides it unless the tracker reports a pull request (orbyn-engineering #1186); linked pull requests are Planned for the beta '
        '(t3gap-issue-linked-items). The earlier note that the page draws the card on every issue, saying “No pull request is linked to this issue.” when empty, is '
        'withdrawn.'))
    block = rep(block, 'opened from a link.</span></div></div><div class="blk" style="gap:10px">',
                'opened from a link.</span></div>'
                + comment_box_ready('', '0 of 64 KiB', placeholder='Write a comment')
                + '</div><div class="blk" style="gap:10px">')
    block = rep(block, '<span style="margin-left:auto"><span class="st planned"><i class="sd"></i>Planned</span></span>',
                '<span style="margin-left:auto">' + icon_button('edit', 'Edit description') + '</span>')
    block = rep(block, '<span class="avs"><span class="av2" style="background:var(--c1)">RC</span></span>'
                       '<span class="st planned"><i class="sd"></i>Planned</span></b></div>',
                '<span class="avs"><span class="av2" style="background:var(--c1)">RC</span></span>'
                + plus_live('Change assignees') + '</b></div>')
    block = rep(block, '<span class="st planned"><i class="sd"></i>Planned</span></b></div><div class="kv"><span>Opened</span>',
                plus_live('Change labels') + '</b></div><div class="kv"><span>Opened</span>')
    block = rep(block, '<span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, Open">'
                       '<svg class="ic sm" aria-hidden="true"><use href="#i-rec"/></svg> Open'
                       '<span class="st planned"><i class="sd"></i>Planned</span></span>',
                state_button_open())
    return block


EDITED.append(('issues-detail-built', edit_detail_built))


# ---- the create dialog (Planned: the web create is not built; the service create is built for all five trackers)
LB = sec(src, 'issues-list-built').group(0)
TBX = div_from(LB, 'class="tbx"')
PAD = div_from(LB, 'class="pad"')


def list_page(acts, extra=''):
    toolbar = TBX.replace('<span class="st planned"><i class="sd"></i>Planned</span>', '')
    return ('<div class="ecol"><div class="ph bar"><h3>Issues</h3><span class="sub">'
            '<span class="st beta"><i class="sd"></i>Beta</span></span><div class="acts">' + acts + '</div></div>'
            + toolbar + PAD + '</div>' + extra)


def new_issue_act():
    return '<span class="btn" role="button">' + ic('plus') + 'New issue</span>'


def fld(label, inner, hint=''):
    h = '<small class="hint">' + hint + '</small>' if hint else ''
    return '<div class="fld"><label>' + label + '</label><div class="inp">' + inner + '</div>' + h + '</div>'


def dlg(title, body, acts, width='560px'):
    return ('<div class="scrim"><div class="dlg" style="width:' + width + '"><h4>' + title + '</h4>'
            + body + '<div class="acts">' + acts + '</div></div></div>')


def tracker_row(name, badge, scope):
    return ('<span class="sel" aria-haspopup="menu" style="flex:none">'
            '<span class="pl" style="background:var(--sel);color:var(--t1)">' + badge + '</span>&nbsp;'
            + name + ' · ' + scope + ic('down') + '</span>')


def create_dialog(tracker_html, template_html, title_value, title_ph, desc_value, desc_ph,
                  labels_html=None, assignees_html=None, confirm='Create issue', error=''):
    body = (fld('Tracker', tracker_html) + template_html
            + fld('Title', '<span class="v">' + title_value + '</span>' if title_value else '<span class="ph">' + title_ph + '</span>')
            + '<div class="fld"><label>Description</label>'
            + ('<div class="field" style="height:auto;min-height:132px;align-items:flex-start;padding:10px 12px;color:var(--t1);line-height:1.5;white-space:pre-wrap">'
               + desc_value + '</div>' if desc_value else
               '<div class="field" style="height:auto;min-height:132px;align-items:flex-start;padding:10px 12px;color:var(--t3)">'
               + desc_ph + '</div>')
            + '</div>')
    if labels_html is not None:
        body += ('<div class="fld"><label>Labels</label><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">'
                 + labels_html + '</div></div>')
    if assignees_html is not None:
        body += ('<div class="fld"><label>Assignees</label><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">'
                 + assignees_html + '</div></div>')
    if error:
        body += '<span style="color:var(--red);font-size:12px">' + error + '</span>'
    acts = ghost('Cancel') + ('<span class="btn dis">' + confirm + '</span>' if title_value == '' else button(confirm))
    return dlg('New issue', body, acts)


NEW_TITLE = 'Login loops back to /home when next names a settings page'
DESC_FILLED = ('After sign-in with next pointing at a settings page the app opens /home instead. '
               'Steps: sign out, open any settings page, sign in, and watch the address. Expected: the settings page.')

CAP_NEW = ('Planned design; the web create is not built. The service side is built: POST /api/issues/item/create exists behind the Issues flag for all five trackers '
           '(#1521, #1535), Person-class, so the key is the desktop shell’s and a browser tab with no shell gets 403 desktop_required. One button in the Issues page '
           'bar — no new navigation — opens one dialog: Tracker and scope, an optional Template, Title, Description, Labels and Assignees, then Create issue. Title is '
           'one line of 1 to 256 characters; Description is 0 to 64 KiB; labels are names (at most 50) and assignees are the candidate ids from GET /api/issues/candidates '
           '(at most 25) — the two pickers the issue page builds (issue-write-labels, issue-write-assignees), opened from the dialog. Create issue is off until the title '
           'has a character, and while the one write is in flight every field is off and Cancel sends nothing. One call creates one issue; it answers the stored issue and '
           'the dialog closes onto its page. A timeout answers the service’s own “GitHub did not answer, so the issue was possibly created. Re-read the list before '
           'writing it again.”, and the page re-reads the list rather than sending again (issue-write-new-refused). A tracker whose label and people list is not built '
           '(GitLab, Forgejo, Azure DevOps and Linear answer 422 “… issue edits arrive in a later update.”) cannot offer the two pickers: the template frame, on GitLab, '
           'is the dialog without them, and the web slice needs a decision there. On GitHub templates are always [] (no issue-template endpoint yet, #1548), so the '
           'Template row is not drawn. Source: ' + APP + ' (docs/issues.md; web/src/features/issues/IssueEdit.tsx, Planned.tsx; crates/orbyn-core/src/issues/mod.rs).')

CAP_NEW_TEMPLATE = ('Planned design; the web template picker is not built. The service side is built: GET /api/issues/templates is a Local read (no person key) and answers '
                    'the tracker’s own templates, at most 50 with 16 KiB bodies (#1545). GitLab and Linear answer their own; GitHub, Forgejo and Azure DevOps answer [] '
                    '(no issue-template endpoint yet, #1548). The picker lists Blank first and the templates by name and description; choosing one fills a missing Description '
                    'and never replaces text the person typed, and the template’s labels are not added to the issue. A template id the tracker does not report answers 400 '
                    'invalid_input “Unknown issue template.”, so the dialog keeps its draft. This frame is a GitLab create: GitLab offers templates but not its label and '
                    'people list, so the Labels and Assignees rows are not drawn on this tracker — the create carries the title, description and template only. On GitHub '
                    '(issue-write-new) the same dialog has the two pickers and no Template row. Source: ' + APP + ' (docs/issues.md, “Create, comment, react, templates and '
                    'project binding”; crates/orbyn-core/src/issues/mod.rs, gitlab.rs, linear.rs; web/src/features/issues/contract.ts, generated/IssueTemplate.ts).')

CAP_NEW_REFUSED = ('Planned design; the web create is not built. The state that matters most: a create whose outcome is unknown. A timeout answers 502 tracker_unavailable '
                   'with the service’s own sentence, “GitHub did not answer, so the issue was possibly created. Re-read the list before writing it again.”, and the dialog '
                   'changes its one button from Create issue to Check the list: it closes and re-reads the Issues list, and it never sends the create again — one call '
                   'creates one issue, and a blind retry would file it twice. Other refusals (a 403, a 429, a 502 the tracker answered) change nothing and created nothing: '
                   'the dialog stays open with the service sentence and “Nothing changed.”, keeps the title, description and picks exactly as they were, and Create issue '
                   'sends the same draft once more. Tests behind the service sentence: '
                   'crates/orbyn-core/src/issues/github_write_tests.rs::a_create_that_gets_no_answer_says_the_issue_was_possibly_created and '
                   '::a_create_that_is_refused_keeps_the_refusals_meaning. Source: ' + APP + ' (docs/issues.md; crates/orbyn-core/src/issues/github.rs, mod.rs).')

add_issue(frame('issue-write-new', 'Issue: new issue', 'Planned', CAP_NEW,
                list_page(new_issue_act() + '<span class="upd">Updated 2 min ago</span>' + icon_button('refresh', 'Refresh')
                          + create_dialog(tracker_row('GitHub', 'GH', 'orbyn-dev/orbyn-engineering'), '',
                                          '', 'A one-line title', '', 'Add a description, or start from a template.',
                                          '<span class="t3" style="font-size:12px">None</span>'
                                          + ghost('Choose labels', icon='plus', sm=True),
                                          '<span class="t3" style="font-size:12px">None</span>'
                                          + ghost('Choose assignees', icon='plus', sm=True))),
                height='780px'),
          'Issue: new issue')
add_issue(frame('issue-write-new-template', 'Issue: new issue, a template chosen', 'Planned', CAP_NEW_TEMPLATE,
                list_page(new_issue_act() + '<span class="upd">Updated 2 min ago</span>' + icon_button('refresh', 'Refresh')
                          + create_dialog(tracker_row('GitLab', 'GL', 'group/app'),
                                          fld('Template', '<span class="v">Bug report</span>' + ic('down'),
                                              'Fills the Description when it is empty. The template’s labels are not added.'),
                                          NEW_TITLE, '', DESC_FILLED, '')),
                height='780px'),
          'Issue: new issue, a template chosen')
add_issue(frame('issue-write-new-refused', 'Issue: new issue, the tracker did not answer', 'Planned', CAP_NEW_REFUSED,
                list_page(new_issue_act() + '<span class="upd">Updated 2 min ago</span>' + icon_button('refresh', 'Refresh')
                          + create_dialog(tracker_row('GitHub', 'GH', 'orbyn-dev/orbyn-engineering'), '',
                                          NEW_TITLE, '', DESC_FILLED, '',
                                          '<span class="pillx">bug</span><span class="pillx">auth</span>'
                                          + ghost('Choose labels', icon='plus', sm=True),
                                          '<span class="av2" style="background:var(--c1)">RC</span>riley'
                                          + ghost('Choose assignees', icon='plus', sm=True),
                                          confirm='Check the list',
                                          error='GitHub did not answer, so the issue was possibly created. Re-read the list before writing it again.')),
                height='780px'),
          'Issue: new issue, the tracker did not answer')

# ---- the editors (Beta: built on origin/main, R15 PR3 #1593)
DESC_DRAFT = ('After sign-in the app opens /home even when next names another page. Steps: open /settings signed out, '
              'sign in, and watch the address.\n\nExpected: the page that asked for sign-in.')


def desc_editor(text, error='', count='1 of 64 KiB'):
    body = ('<div class="fld" style="gap:4px"><label>Description</label>'
            '<div class="field" style="height:auto;min-height:170px;align-items:flex-start;padding:10px 12px;color:var(--t1);line-height:1.5;white-space:pre-wrap">'
            + text + '</div></div>'
            '<div style="display:flex;align-items:center;gap:8px;justify-content:flex-end">'
            '<span class="t3" style="font-size:12px;margin-right:auto">' + count + '</span>'
            + ghost('Cancel', sm=True) + button('Save', sm=True) + '</div>'
            + ('<span style="color:var(--red);font-size:12px">' + error + '</span>' if error else ''))
    return desc_card(body, pencil='none')


def check_row(name, checked=False, unresolved=False, note=''):
    box = ('<span style="width:15px;height:15px;border-radius:4px;flex:none;display:grid;place-items:center;'
           'background:var(--t1);color:var(--main)">' + ic('check2') + '</span>' if checked else
           '<span style="width:15px;height:15px;border-radius:4px;flex:none;box-shadow:inset 0 0 0 1px var(--line2)"></span>')
    color = 'var(--t3)' if unresolved else 'var(--t1)'
    tail = ('<span class="t3" style="font-size:11.5px">' + note + '</span>') if note else ''
    return ('<span style="display:flex;align-items:center;gap:8px;padding:3px 4px;border-radius:6px;font-size:12.5px;color:'
            + color + '">' + box + name + tail + '</span>')


def picker(title, rows_html, problem='', error='', apply_off=True):
    inner = ('<b style="font-weight:500">' + title + '</b>'
             '<div class="fld"><div class="inp"><span class="ph">Filter ' + title.replace('Change ', '') + '</span></div></div>'
             '<div style="display:flex;flex-direction:column;gap:1px;max-height:208px;overflow:hidden">' + rows_html + '</div>'
             + ('<span style="color:var(--red);font-size:12px">' + problem + '</span>' if problem else '')
             + ('<span style="color:var(--red);font-size:12px">' + error + '</span>' if error else '')
             + '<div style="display:flex;justify-content:flex-end;gap:6px">'
             + ghost('Cancel', sm=True)
             + ('<span class="btn sm dis">Apply</span>' if apply_off else button('Apply', sm=True)) + '</div>')
    return ('<div style="display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--line);padding-top:8px;margin-top:4px">'
            + inner + '</div>')


CAP_DESCRIPTION = ('Beta. The description editor, built (#1593, IssueEdit.tsx): the pencil in the description header opens an inline form in place of the text — '
                   'label, box, the count in KiB, and Cancel and Save. Save is one POST /api/issues/item/update with the body field through the page-wide one-write '
                   'guard, so a second click, or another control’s write, sends nothing; the page then shows the issue the service answered, so the text and Updated '
                   'change only when the tracker stored it. The count is bytes of UTF-8, and over 64 KiB is refused on this side before anything is sent. Cancel or '
                   'Escape closes and sends nothing. Save is off while the draft equals the stored body, and while it is over the limit. A failed write keeps the '
                   'draft exactly as typed and says why and that nothing changed (issue-write-description-refused). While the service has not said it offers the '
                   'writes, the pencil is a disabled Planned pill instead (issue-write-not-offered). Tests: IssueEdit.test.tsx (one write with the new body and the page '
                   'shows the answer; a second click while it is in flight sends nothing; a failed write keeps the draft and the body; Cancel sends nothing; a body '
                   'over 64 KiB is refused and bytes are counted; hostile text goes back as typed; the pencil is a Planned pill while the writes are not offered). '
                   'Source: ' + APP + ' (web/src/features/issues/IssueEdit.tsx, edit.ts, http.ts, Planned.tsx).')

CAP_DESCRIPTION_REFUSED = ('Beta. An edit the tracker refuses: the form says why and that nothing changed, keeps the draft exactly as typed, and Save sends it once more '
                           'on the next click — nothing is retried automatically, and nothing on the page is replaced by a write that did not land (the description, '
                           'Updated and the facts stay the stored ones). The reason is the service’s own sentence, never the tracker’s raw reply (here “GitHub refused '
                           'access to this repository.”; “GitHub did not answer.” for an unreadable one, and a rate-limited answer names when to try again). A 404 or 405 '
                           'that is not not_found is not this state: the control goes back to Planned and keeps the draft. Tests: IssueEdit.test.tsx, “a failed write loses '
                           'nothing: the draft stays as typed, the form says nothing changed, and the body is as it was” and “a first write that meets ‘no such route’ says '
                           'so, keeps the draft, and the pencil goes back to Planned: no success is shown”. Source: ' + APP + ' (IssueEdit.tsx, edit.ts, http.ts).')

CAP_LABELS = ('Beta. The Labels row’s plus and the picker it opens, built (#1593, IssueEdit.tsx): the issue’s current labels first and checked, then the tracker’s '
              'candidates, one filter field and one Apply. The candidates are read when the picker opens (GET /api/issues/candidates, at most 200 of each, with the '
              'cut-short line when there were more) and the whole new set goes in one POST /api/issues/item/update — never one write per label. Labels travel as names, '
              'and Apply is off until the selection changes. More than 50 labels is refused on this side before anything is sent. A candidates read that fails says so '
              'with Retry and the picker stays; a failed write keeps the picker and the selection and says nothing changed. While the writes are not offered the plus is '
              'a Planned pill. GitLab, Forgejo, Azure DevOps and Linear answer 422 “… issue edits arrive in a later update.”, which the picker shows '
              '(issue-write-tracker-not-supported). Tests: IssueEdit.test.tsx (the candidates are read when it opens, the current ones are checked, Apply is one write '
              'with the whole set; a failed label write keeps the picker and the selection; more than 50 labels refused before sending; filtering and the cut-short '
              'note; a failed candidates read says so with Retry). Source: ' + APP + ' (IssueEdit.tsx, edit.ts, Planned.tsx).')

CAP_ASSIGNEES = ('Beta. The Assignees row’s plus and its picker: the same rules as labels, with the one difference the contract forces — a person is written by the '
                 'candidate’s id, never by a login typed by hand, so each checked row has to carry an id from the candidates read. The issue’s current assignees are '
                 'listed first; one whose login the candidates do not carry cannot be addressed: it is kept and checked, and it blocks Apply until it is unchecked, '
                 'which is said in the picker — it is never dropped silently. At most 25 assignees. While the writes are not offered the plus is a Planned pill. '
                 'Tests: IssueEdit.test.tsx, “changes the assignees by the id the candidates carry, not the login” and “an assignee the candidates cannot address blocks '
                 'Apply until it is unchecked: it is never dropped silently”. Source: ' + APP + ' (IssueEdit.tsx, edit.ts, http.ts).')

add_issue(frame('issue-write-description', 'Issue: edit the description', 'Beta', CAP_DESCRIPTION,
                ecol(DETAIL_TITLE, DETAIL_SUB, '',
                     detail(desc_editor(DESC_DRAFT) + COMMENTS,
                            facts(state_button_open()) + linked_threads()))),
          'Issue: edit the description')
add_issue(frame('issue-write-description-refused', 'Issue: an edit the tracker refused', 'Beta', CAP_DESCRIPTION_REFUSED,
                ecol(DETAIL_TITLE, DETAIL_SUB, '',
                     detail(desc_editor(DESC_DRAFT, error='GitHub refused access to this repository. Nothing changed.') + COMMENTS,
                            facts(state_button_open()) + linked_threads()))),
          'Issue: an edit the tracker refused')

LABEL_ROWS = ''.join([check_row('bug', checked=True), check_row('auth', checked=True), check_row('a11y'),
                      check_row('design'), check_row('docs'), check_row('perf'), check_row('tests')])
ASSIGNEE_ROWS = ''.join([check_row('riley', checked=True, unresolved=True),
                         check_row('sam · Sam Rivera', checked=False),
                         check_row('mika · Mika Tanaka', checked=False),
                         check_row('ada · Ada Okafor', checked=False)])

add_issue(frame('issue-write-labels', 'Issue: change labels', 'Beta', CAP_LABELS,
                ecol(DETAIL_TITLE, DETAIL_SUB, '',
                     detail(desc_card(DESC_TEXT) + COMMENTS,
                            facts(state_button_open(), labels_live(), after_labels=picker('Change labels', LABEL_ROWS, apply_off=False)) + linked_threads())),
                height='900px'),
          'Issue: change labels')
add_issue(frame('issue-write-assignees', 'Issue: change assignees, one cannot be addressed', 'Beta', CAP_ASSIGNEES,
                ecol(DETAIL_TITLE, DETAIL_SUB, '',
                     detail(desc_card(DESC_TEXT) + COMMENTS,
                            facts(state_button_open(), labels_live(), assignees_live(),
                            after_assignees=picker('Change assignees', ASSIGNEE_ROWS,
                                                   problem='Orbyn cannot address riley yet. Uncheck it to continue.')) + linked_threads())),
                height='900px'),
          'Issue: change assignees, one cannot be addressed')

# ---- the not-offered state (Beta: the app's built Planned pills)
CAP_NOT_OFFERED = ('Beta. The page while the service has not said it offers the writers — the candidates probe is still in flight, or it answered “no such route” (a 404 whose '
                   'code is not not_found, or a 405). The description pencil, the Labels plus and the Assignees plus are present but off, each with its Planned pill, the '
                   'State row is the state as text with its Planned note, and nothing opens and nothing is sent. A write or a sorted list that meets “no such route” puts '
                   'its control back here for the life of the client, so a service without the writers is never shown a success. The comment box is a separate write with '
                   'its own refusal and stays live. The probe reads GET /api/issues/candidates once with no query; against a service whose SPA fallback answered 404 not_found '
                   'the client once read that as a live route (#1530; an open fix is #1693) — the frames draw the intended states, not that bug. Tests: IssueDetail.test.tsx “shows '
                   'the description, labels and assignees controls as Planned while the service does not offer the writes: present, off, and nothing is sent”; '
                   'IssueEdit.test.tsx “while the service does not offer the writes the pencil is a Planned pill and nothing is sent”. Source: ' + APP +
                   ' (web/src/features/issues/IssueEdit.tsx, IssueStateMenu.tsx, Planned.tsx, api.ts).')

add_issue(frame('issue-write-not-offered', 'Issue: the issue writers not offered', 'Beta', CAP_NOT_OFFERED,
                ecol(DETAIL_TITLE, DETAIL_SUB, '',
                     detail(desc_card(DESC_TEXT, pencil='planned') + COMMENTS
                            + comment_box_ready('', '0 of 64 KiB', placeholder='Write a comment'),
                            facts(state_planned_open(), labels_planned(), assignees_planned()) + linked_threads()))),
          'Issue: the issue writers not offered')

# ---- a tracker that cannot edit yet (Beta: the service's 422 unsupported)
GITLAB_SUB = '#12 · GitLab · group/app'


def tracker_facts(state_html, labels_html=None, assignees_html=None, after_labels='', tracker='GitLab · gitlab.com'):
    return ('<div class="card" style="gap:2px">'
            + kv('State', state_html, flex=True)
            + kv('Tracker', tracker)
            + kv('Author', 'sam')
            + kv('Assignees', assignees_html if assignees_html is not None else assignees_live(), flex=True)
            + kv('Labels', labels_html if labels_html is not None else labels_live(), flex=True)
            + after_labels
            + kv('Opened', '3 days ago')
            + kv('Updated', '1 hour ago')
            + '</div>')


def unsupported_picker():
    return ('<div style="display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--line);padding-top:8px;margin-top:4px">'
            '<b style="font-weight:500">Change labels</b>'
            '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">'
            '<span class="t3" style="font-size:12px">Couldn’t read the labels. GitLab issue edits arrive in a later update.</span>'
            + ghost('Retry', sm=True) + '</div>'
            '<div style="display:flex;justify-content:flex-end;gap:6px">'
            + ghost('Cancel', sm=True) + '<span class="btn sm dis">Apply</span></div></div>')


CAP_NOT_SUPPORTED = ('Beta. A tracker that reads issues but cannot edit them yet: update, state, candidates and the list’s sort are built for GitHub only (#1593), and the '
                     'service answers 422 unsupported with its own sentence — “GitLab issue edits arrive in a later update.” (Core::editing_source) — before anything is '
                     'sent. The Labels plus is live (the route exists) and its picker says “Couldn’t read the labels.” with that sentence and Retry, Apply is off, and '
                     'nothing changed. The State row has no states list on these trackers, so it stays the state as text with the Planned note. Create, comment and react '
                     'are built for all five trackers, so those controls still work here. Tests: IssueEdit.test.tsx “a candidates read that fails says so with Retry, and the '
                     'retry reads again”; the sentence in crates/orbyn-core/src/issues/mod.rs (editing_source). Source: ' + APP +
                     ' (web/src/features/issues/IssueEdit.tsx, IssueStateMenu.tsx, api.ts; docs/issues.md, the four tracker sections).')

add_issue(frame('issue-write-tracker-not-supported', 'Issue: a tracker that cannot edit yet', 'Beta', CAP_NOT_SUPPORTED,
                ecol(DETAIL_TITLE, GITLAB_SUB, '',
                     detail(desc_card(DESC_TEXT, who='sam', initials='SR', when='opened 3 days ago')
                            + COMMENTS,
                            tracker_facts(state_planned_open(), labels_live(),
                                          after_labels=unsupported_picker()) + linked_threads(),
                            actions=gitlab_actions())),
                height='900px'),
          'Issue: a tracker that cannot edit yet')


# ---- the title editor (Planned: PR #1631 was closed for lack of a frame; the branch is available)
def title_bar():
    return ('<div class="ph bar"><span class="field" style="height:32px;flex:0 1 470px;min-width:260px">'
            '<span class="v">Login sends people back to /home</span></span>'
            '<span class="btn sm" role="button">Save</span><span class="ghost sm" role="button">Cancel</span>'
            '<span class="sub">#412 · GitHub · orbyn-dev/orbyn-engineering</span><div class="acts"></div></div>')


CAP_TITLE = ('Planned design; the app has no title editor. PR #1631 built one and was closed because no frame drew it — the branch feat/issue-title-editor and its tests are '
             'what a re-open would build, and this is the frame. The title is the page bar’s heading; its pencil turns that heading into an input in the same bar, with Save '
             'and Cancel beside it, so no card and no dialog is added and the rest of the page does not move. Save is one POST /api/issues/item/update with the title field '
             'through the page-wide one-write guard, so a second click, or another control’s write, sends nothing; the page shows the issue the service answered, so the '
             'heading and Updated change only when the tracker stored it. A title is one line of 1 to 256 characters, refused on this side otherwise; Cancel or Escape '
             'sends nothing; a failed write keeps the draft in the bar and says why and that nothing changed; a 404 or 405 that is not not_found puts the pencil back to its '
             'Planned pill. The issue panel tab and the list stay read-only. Tests on the branch: IssueEdit.test.tsx (the title’s own cases) and IssueDetail.test.tsx. '
             'Source: ' + APP + ' (docs/issues.md, “Issue writes and list controls”; web/src/features/issues/IssueDetail.tsx, IssueEdit.tsx; open branch '
             'feat/issue-title-editor, closed PR #1631).')


def reaction_chip(label, count):
    return ('<span class="pillx" style="height:24px;padding:0 9px;gap:6px">' + label
            + '<b style="font-weight:500;color:var(--t1)">' + str(count) + '</b></span>')


def reaction_menu():
    names = ['Thumbs up', 'Thumbs down', 'Laugh', 'Hooray', 'Confused', 'Heart', 'Rocket', 'Eyes']
    return ('<div class="menu" role="menu" aria-label="Add reaction" style="left:322px;top:302px;width:208px">'
            + ''.join('<div class="mi">' + n + '</div>' for n in names) + '</div>')


def reaction_bar():
    return ('<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:8px;margin-top:6px">'
            + reaction_chip('Thumbs up', 3) + reaction_chip('Heart', 1)
            + ghost('Add reaction', icon='plus', sm=True) + '</div>')


CAP_REACTIONS = ('Planned design; the web reaction control is not built. The service side is built: POST /api/issues/item/react, Person-class, for all five trackers (#1521, '
                 '#1535). The reaction is one of thumbs_up, thumbs_down, laugh, hooray, confused, heart, rocket, eyes; on true adds the person’s reaction and false takes it '
                 'back, both idempotent, and comment_id absent means the issue itself. The answer is the issue with the tracker’s reaction counts in its own words '
                 '(IssueDetail.reactions, absent when the tracker does not report them). Two contract facts shape the drawing: a plain detail read carries no reactions, so '
                 'the bar is only as fresh as the last write and a reload loses it — a read field is the fix; and the counts carry no “did I react”, so this frame draws add '
                 'only: the service can take a reaction back, the page cannot know which one is the person’s to take back. A tracker with fewer reactions refuses a value it '
                 'lacks with 400 naming the ones it has; Azure DevOps reacts on comments only and has six of the eight, so the menu should show a tracker’s own set once that '
                 'is known. Comment reactions are supported by the service but the answer carries no comment counts, so they are not drawn. The bar draws words, not emoji: '
                 'each chip is the tracker’s word mapped to its known name, and the menu lists the eight request values. Tests: '
                 'crates/orbyn-core/src/issues/github_write_tests.rs::a_reaction_can_be_added_and_taken_back_twice and '
                 '::a_react_on_a_gh_without_the_reactions_field_answers_without_counts; '
                 'crates/orbyn-core/src/issues/gitlab_tests.rs::a_reaction_is_added_once_taken_back_by_its_award_id_and_answered_with_counts. Source: ' + APP +
                 ' (docs/issues.md, “Create, comment, react”; crates/orbyn-contracts/src/issues.rs; web/src/generated/ReactIssue.ts, IssueDetail.ts).')

add_issue(frame('issue-write-title', 'Issue: edit the title', 'Planned', CAP_TITLE,
                '<div class="ecol">' + title_bar()
                + cols(actions_row() + desc_card(DESC_TEXT) + COMMENTS,
                       facts(state_button_open()) + linked_threads()) + '</div>',
                height='660px'),
          'Issue: edit the title')

REACTION_DESC = desc_card(DESC_TEXT + reaction_bar())

add_issue(frame('issue-write-reactions', 'Issue: reactions', 'Planned', CAP_REACTIONS,
                '<div class="ecol"><div class="ph bar"><h3>Login sends people back to /home</h3>'
                '<span class="sub">#412 · GitHub · orbyn-dev/orbyn-engineering</span><div class="acts"></div></div>'
                + cols(actions_row() + REACTION_DESC + COMMENTS,
                       facts(state_button_open()) + linked_threads()) + '</div>'
                + reaction_menu(),
                height='660px'),
          'Issue: reactions')

NEW.append(('t3gap-issue-start-thread', [s for s, _ in ISSUE_FRAMES]))
TOC.append(('t3gap-issue-start-thread',
            [(re.search(r'<section id="([^"]+)"', s).group(1), t) for s, t in ISSUE_FRAMES]))



# ================================================================ the Clear all blocks frames (G17)
TAB_MENU = sec(src, 'x-term-menu').group(0)
END_CONFIRM = sec(src, 'x-term-end-confirm').group(0)
RUNNING = sec(src, 'x-term-running').group(0)
BLOCK_FRAMES = []


def clone_block(block, sid, title, label, caption):
    block = re.sub(r'<section id="[^"]+">', '<section id="' + sid + '">', block, count=1)
    m = re.search(r'<h2>.*?</h2>', block, re.S)
    block = block[:m.start()] + '<h2>' + title + '<span class="sbb-label">' + label + '</span></h2>' + block[m.end():]
    return cap(block, caption)


def add_block(html, toc_title):
    BLOCK_FRAMES.append((html, toc_title))


CAP_CLEAR_MENU = ('Planned design; the service side is merged (#1497) and the web button is not built. The terminal drawer’s tab menu gets one more item, Clear all blocks…, after '
                  'Clear output and Copy all output: it acts on the whole terminal, not on one block, so it is not in a block’s own menu (block-menu). One press opens a '
                  'confirmation (block-clear-confirm) and never clears on the press itself. The item is drawn only where the page can send the person key — the desktop shell; '
                  'a browser tab with no shell and a dev preview get no item (canSendPersonKey, the rule Cancel run already follows), because the route is Person-class and '
                  'answers 403 desktop_required without the key. One call is DELETE /api/threads/{id}/terminals/{terminal}/blocks, once for each terminal of the tab (a split '
                  'tab holds more than one); it drops that terminal’s finished blocks and their kept output, and never the terminal, its scrollback, another terminal’s blocks '
                  'or a file. A running command’s block stays and its output goes on growing. The drop is audited as terminal.blocks.clear with the block and byte counts only '
                  '— never a command or output text. Tests: crates/orbynd/tests/command_blocks.rs::a_clear_needs_the_person_and_drops_only_that_terminals_finished_blocks, '
                  '::a_running_block_survives_a_clear_and_its_output_goes_on and ::a_clear_answers_not_found_desktop_required_or_zero; module tests in '
                  'crates/orbyn-core/src/host/blocks/store.rs (clearing_an_empty_terminal_drops_nothing, a_clear_keeps_the_running_block_and_its_counters, '
                  'a_clear_drops_finished_blocks_and_their_bytes, a_block_finished_after_a_clear_is_recorded_normally, cursors_from_before_a_clear_answer_as_after_eviction, '
                  'a_clear_audits_the_counts_before_it_drops). Source: docs/command-blocks.md (Clear); ' + APP +
                  ' web/src/features/panels/terminal/TerminalDrawerBody.tsx (menuFor), api/personKey.ts (the route is already listed in PERSON_ROUTES).')

CAP_CLEAR_CONFIRM = ('Planned design; the web button is not built. The confirmation asks before dropping history, because a clear cannot be undone: Cancel has focus and Esc '
                     'closes it, sending nothing, and Clear all blocks is the red button. The dialog names what goes and what stays — the recorded commands and their output are '
                     'dropped, a command that is still running stays and its output keeps growing, and the terminal and its scrollback are untouched. The route answers '
                     '{ cleared, kept_running }: the page then draws the toast “Cleared 5 blocks. 1 running command kept.” (block-clear-empty), reads the list again, and never '
                     'sends a second clear on its own. A thread or terminal that is gone is 404 not_found, and a terminal that recorded nothing answers zeroes. Nothing else '
                     'changes: no file, no scrollback, no other terminal’s blocks. Tests: the same route tests as block-clear-menu (the finished blocks of that terminal only; a '
                     'running block survives and its output goes on; the audit row carries counts only).')

CAP_CLEAR_EMPTY = ('Planned design; the web button is not built. After a clear: the finished blocks are gone, the running block is still there with its output going on, the '
                   'terminal and its scrollback are untouched, and the drawer says what happened in one toast (“Cleared 5 blocks. 1 running command kept.”). The production '
                   'client draws no empty card for an empty blocks list (block-empty is the dev preview’s card), so a terminal with nothing left falls back to the terminal '
                   'alone. A clear with nothing finished answers zeroes and says “There were no blocks to clear.”; the tab menu item stays for the next command. A block that '
                   'finishes after a clear is recorded normally, and a cursor from before the clear answers like a dropped block does today (store tests '
                   'a_block_finished_after_a_clear_is_recorded_normally, cursors_from_before_a_clear_answer_as_after_eviction). The dialog and the entry are block-clear-confirm '
                   'and block-clear-menu.')

_menu = clone_block(TAB_MENU, 'block-clear-menu', 'Terminal: Clear all blocks', 'Planned', CAP_CLEAR_MENU)
_menu = rep(_menu,
            '<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-copy"/></svg>Copy all output</div>',
            '<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-copy"/></svg>Copy all output</div>'
            '<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-trash"/></svg>Clear all blocks…</div>')
add_block(_menu, 'Terminal: Clear all blocks')

FINISHED_BLOCK = ('<div class="pd-blk" role="group" aria-label="Command git status"><div class="pd-bh">'
                  '<span class="pd-mk"><svg class="ic xs" aria-hidden="true"><use href="#i-check"/></svg></span>'
                  '<span class="pd-cmd">git status</span><span class="pd-meta">exit 0 · 0.1 s</span></div>'
                  '<div class="pd-out">On branch fix/login\n  modified:   auth/redirect.ts</div></div>')
_confirm = clone_block(END_CONFIRM, 'block-clear-confirm', 'Terminal: confirm Clear all blocks', 'Planned', CAP_CLEAR_CONFIRM)
_confirm = rep(_confirm, '<div class="drawer" style="height:270px;">', '<div class="drawer" style="height:352px;">')
_confirm = rep(_confirm, '<div class="pd-blk" role="group" aria-label="Command npm run dev">',
               FINISHED_BLOCK + '<div class="pd-blk" role="group" aria-label="Command npm run dev">')
_confirm = rep(_confirm,
               '<h4>End this terminal?</h4><p>npm run dev is still running. Ending the terminal stops it.</p>'
               '<div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span>'
               '<span class="danger">End</span></div>',
               '<h4>Clear all blocks?</h4>'
               '<p>The finished commands and their output are dropped from this terminal. A command that is still running stays, and its output keeps growing. '
               'The terminal and its scrollback stay.</p>'
               '<div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span>'
               '<span class="danger">Clear all blocks</span></div>')
add_block(_confirm, 'Terminal: confirm Clear all blocks')

_empty = clone_block(RUNNING, 'block-clear-empty', 'Terminal: after Clear all blocks', 'Planned', CAP_CLEAR_EMPTY)
_k = _empty.rindex('</main>')
_empty = _empty[:_k] + ('<div class="toast" role="status"><span>Cleared 5 blocks. 1 running command kept.</span></div>'
                         + _empty[_k:])
add_block(_empty, 'Terminal: after Clear all blocks')

# ---- block-menu: the caption said Clear all was dropped because the service had no delete route; #1497 merged it
OLD_CLEAR = ('Clear all blocks is dropped from the menu: it would need a delete route, the service has none (both block routes are Local reads and nothing writes), and it '
             'comes back only if a delete route is decided.')
NEW_CLEAR = ('Clear all blocks is not in this block’s menu: it acts on the whole terminal, so it lives in the tab menu (block-clear-menu), with its confirmation and after '
             'state in block-clear-confirm and block-clear-empty. The service route is merged (#1497, DELETE /api/threads/{id}/terminals/{terminal}/blocks, Person-class) '
             'and the web button is Planned (frames first).')


def edit_block_menu(block):
    return rep(block, OLD_CLEAR, NEW_CLEAR)


EDITED.append(('block-menu', edit_block_menu))

NEW.append(('block-menu', [s for s, _ in BLOCK_FRAMES]))
TOC.append(('block-menu', [(re.search(r'<section id="([^"]+)"', s).group(1), t) for s, t in BLOCK_FRAMES]))


# ---- the existing issue frames the new ones make wrong (writer states and captions)
PENCIL_PLANNED = ('<span class="icb" role="button" aria-label="Edit description"><svg class="ic sm" aria-hidden="true">'
                  '<use href="#i-edit"/></svg></span><span class="st planned"><i class="sd"></i>Planned</span>')
PENCIL_LIVE = ('<span class="icb" role="button" aria-label="Edit description"><svg class="ic sm" aria-hidden="true">'
               '<use href="#i-edit"/></svg></span>')
LABELS_PLANNED = ('<span class="icb" role="button" aria-label="Change labels" style="width:20px;height:20px">'
                  '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span><span class="st planned"><i class="sd"></i>Planned</span>')
LABELS_LIVE = ('<span class="icb" role="button" aria-label="Change labels" style="width:20px;height:20px">'
               '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>')
ASSIGNEES_PLANNED = ('<span class="icb" role="button" aria-label="Change assignees" style="width:20px;height:20px">'
                     '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span><span class="st planned"><i class="sd"></i>Planned</span>')
ASSIGNEES_LIVE = ('<span class="icb" role="button" aria-label="Change assignees" style="width:20px;height:20px">'
                  '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>')
COMMENT_PLANNED_CARD = ('<div class="card" style="gap:8px"><div class="field" style="height:auto;min-height:56px;align-items:flex-start;padding:10px 12px;color:var(--t3)">'
                        'Write a comment</div><div style="display:flex;justify-content:space-between;align-items:center">'
                        '<span class="st planned" style="margin-left:0" aria-label="Comment box, Planned"><i class="sd"></i>Planned</span>'
                        '<span class="btn sm" style="opacity:.55">Comment</span></div></div>')
COMMENT_BUILT_CARD = comment_box_ready('', '0 of 64 KiB', placeholder='Write a comment')
STATE_PLANNED_CLOSED = ('<span class="sel" aria-haspopup="menu" aria-label="Issue state, Closed">'
                        '<svg class="ic sm" aria-hidden="true" style="color:var(--t3)"><use href="#i-ok"/></svg>&nbsp;Closed'
                        '<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
                        '<span class="st planned"><i class="sd"></i>Planned</span>')
STATE_LIVE_CLOSED = ('<span class="sel" style="flex:none" aria-haspopup="menu" aria-label="State: Closed">'
                     '<svg class="ic sm" aria-hidden="true" style="color:var(--t3)"><use href="#i-ok"/></svg>&nbsp;Closed'
                     '<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>')
STATE_PLANNED_OPEN = ('<span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, Open">'
                      '<svg class="ic sm" aria-hidden="true"><use href="#i-rec"/></svg>Open'
                      '<span class="st planned"><i class="sd"></i>Planned</span></span>')


def live_writers(block):
    block = rep(block, PENCIL_PLANNED, PENCIL_LIVE)
    block = rep(block, LABELS_PLANNED, LABELS_LIVE)
    block = rep(block, ASSIGNEES_PLANNED, ASSIGNEES_LIVE)
    block = rep(block, COMMENT_PLANNED_CARD, COMMENT_BUILT_CARD)
    return block


CAP_T3_DETAIL = ('Beta. The T3 target for one issue: its repository, author, labels, assignees, description, the comments the tracker reports (the first 50, oldest first) and '
                 'the activity events — labeled, assigned, closed — which stay Planned and are drawn as the target. The state, the description pencil and the label and assignee '
                 'plus buttons are built (R15 PR3, #1593) and drawn live here; on a service that has not said it offers them they are the disabled Planned pills, the state '
                 'is text with its Planned note and nothing is sent (issue-write-not-offered). The State menu is t3gap-issue-detail-state-menu, the editors are '
                 'issue-write-description, issue-write-labels and issue-write-assignees, and the comment box under the comments is built too (#1633, issue-write-comment). '
                 'The thread count and the link button give the linked threads (see the other frames). Every name, number and label in the frame is a sample. Read against '
                 + APP + ': web features/issues, docs/issues.md, orbyn-contracts issues.rs, orbyn-core issues. Linked pull requests are Planned for the beta: the app hides the '
                 'Linked pull requests card unless the tracker reports a pull request (orbyn-engineering #1186), so this frame draws none.')

CAP_T3_STATE = ('Beta. The State row’s menu, built (#1593, IssueStateMenu.tsx). The states it lists are the issue detail’s own (its states list), in the tracker’s own words and '
                'order, with the current one marked; on GitHub they are Open, Closed and Closed as not planned, and a tracker with a workflow lists its own names. Choosing '
                'one is one POST /api/issues/item/state through the page-wide one-write guard with the state’s name, plus its close_reason when it is a closed name '
                '(Closed as not planned sends not_planned); the page shows the issue the service answered, so the state and Updated change only when the tracker stored it. '
                'The menu is drawn only when the detail carries a non-empty states list: an empty list draws the state as text with no menu, and no states at all draws the '
                'state as text with the Planned note (issue-write-not-offered; GitLab, Forgejo, Azure DevOps and Linear carry no states yet — '
                'issue-write-tracker-not-supported). A failed write says nothing changed in a toast and leaves the state as it was; a 404 or 405 that is not not_found puts '
                'the row back to Planned. Two choices in one frame are one write: the state is read at the click, not at the render. Tests: IssueEdit.test.tsx “a state change '
                'is one write with the state’s name, and the page shows the issue the service answered”, “a state that meets ‘no such route’ says nothing changed, and the row '
                'goes back to Planned”, “a tracker with no state to offer shows the state as text, with no button and no Planned pill” and “while one write is in flight no other '
                'control on the page can start one”. Source: ' + APP + ' (web/src/features/issues/IssueStateMenu.tsx, IssueDetail.tsx, api.ts).')


def edit_t3_detail(block):
    block = live_writers(block)
    block = rep(block, STATE_PLANNED_OPEN, state_button_open())
    old = ('The state is shown as text with a Planned pill: changing an issue’s state is not in the beta, so nothing is sent (the state menu frame shows what it will '
           'be). The pencil and plus buttons beside labels, assignees and the description follow T3 Code and are Planned: the beta page is read only (the app code has no '
           'edit for them).')
    block = rep(block, old, '')
    block = cap(block, CAP_T3_DETAIL)
    return block


def edit_t3_state(block):
    block = head(block, 'Issue: change the state', 'Beta')
    block = live_writers(block)
    block = rep(block, STATE_PLANNED_CLOSED, STATE_LIVE_CLOSED)
    block = cap(block, CAP_T3_STATE)
    return block


def edit_list_built(block):
    block = rep(block, 'Sort is Planned in the app (the pill after it); the list is newest update first.',
                'Sort is built and hidden until the service offers the issue writers: the Planned pill beside it is the not-offered state (issue-write-not-offered), and '
                'when offered it is a menu of Updated and Created, one sort value. The New issue button the write frames add is not built yet (issue-write-new). The list '
                'is newest update first.')
    return block


EDITED.append(('t3gap-issue-detail', edit_t3_detail))
EDITED.append(('t3gap-issue-detail-state-menu', edit_t3_state))
EDITED.append(('issues-list-built', edit_list_built))

# ---------------------------------------------------------------- assemble
MARK = '<!-- pass 186: the issue-write frames (F68) and the Clear all blocks frames (G17); ' + PIN + ' -->'


def apply_sections(text):
    for n, (anchor, sections) in enumerate(NEW):
        m = sec(text, anchor)
        end = m.end()
        text = text[:end] + '\n' + (MARK if n == 0 else '') + ''.join(sections) + text[end:]
    return text


def apply_toc(text):
    for anchor, entries in TOC:
        link = '<a href="#%s">' % anchor
        start = text.index(link)
        end = text.index('</a>', start) + 4
        add = ''.join('<a href="#%s">%s</a>' % (i, t) for i, t in entries)
        text = text[:end] + add + text[end:]
    return text


def apply_edits(text):
    for sid, fn in EDITED:
        m = sec(text, sid)
        block = fn(m.group(0))
        assert block != m.group(0), sid
        text = text[:m.start()] + block + text[m.end():]
    return text



class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []
        self.bad = []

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
            self.bad.append(('mismatch', tag, self.stack[-1], self.getpos()))
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()
        else:
            self.stack.pop()


def check_balance(text):
    p = Balance()
    p.feed(text)
    p.close()
    assert not p.bad, p.bad[:5]
    assert not p.stack, p.stack[-10:]


out = apply_sections(src)
out = apply_toc(out)
out = apply_edits(out)
check_balance(out)

# every unchanged existing section must be byte-identical, and so must the text outside sections and the TOC
def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text):
    t = re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S)
    t = re.sub(r'<nav class="toc"[^>]*>.*?</nav>', '', t, flags=re.S)
    t = t.replace(MARK, '')
    return re.sub(r'\s+', '', t)


before = sections(src)
after = sections(out)
added = [i for i in after if i not in before]
changed = [i for i in after if i in before and after[i] != before[i]]
edited = [sid for sid, _ in EDITED]
assert sorted(changed) == sorted(edited), (sorted(set(changed) - set(edited)), sorted(set(edited) - set(changed)))
assert outside(src) == outside(out), 'bytes outside the sections and the TOC changed'
ids_out = list(after)
assert len(ids_out) == len(set(ids_out)), 'duplicate section id'
assert PIN in out or not NEW

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, len(out), 'bytes,', len(ids_out), 'sections,', len(added), 'added,', len(changed), 'changed')
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('wrote', PATH, len(out), 'bytes,', len(ids_out), 'sections,', len(added), 'added,', len(changed), 'changed')
