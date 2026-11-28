#!/usr/bin/env python3
"""Engineer page, pass 188: a linked pull request's checks (#1650) and the create dialog's template picker (#1548).

Read against the app (origin/main e64426a59, 29 Nov 2026) and docs:
  docs/issues.md ("Create, comment, react, templates and project binding", "As built (R15 PR2)", "As built (#1548, GitHub repository templates)")
  web/src/features/issues/: IssueDetail.tsx (PullRow, LinkedPullRequests), model.ts (linkedChecksWord), issues.css (.iss-pr-*),
  IssueCreate.tsx (the Template field and menu), their tests IssueDetail.test.tsx, model.test.ts, IssueCreate.test.tsx;
  crates/orbyn-core/src/issues (gitlab, linear, github templates and their tests).
Frames: 1 new Beta frame (issue-linked-pr-checks) after t3gap-issue-linked-items; 3 new Planned frames and 1 new Beta frame for the
create dialog's Template field (issue-create-template-*) after issue-write-new-template, and their TOC entries. No existing section is
edited: every one is asserted byte-identical.

Idempotent: does nothing once the pin "Pass 188 (app origin/main e64426a59)" is in the page.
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
PIN = 'Pass 188 (app origin/main e64426a59)'
if PIN in src:
    print('already applied: nothing to do')
    sys.exit(0)

APP = 'app origin/main e64426a59'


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
# The page these frames draw: the built Issue page (app origin/main 2c4444aef) with two comments. Each frame swaps in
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
def add_issue(html, toc_title):
    ISSUE_FRAMES.append((html, toc_title))


def detail(left, right, actions=None):
    return cols((actions or actions_row()) + left, right)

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




# ================================================================ frame 1: a linked pull request's checks (Beta, #1650)
SR_ONLY = 'position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0'
TONE = {'fail': 'var(--red)', 'running': 'var(--blue)', 'neutral': 'var(--t2)', 'pass': 'var(--t3)', 'none': 'var(--t3)'}


def checks_word(tone, label):
    """The app's .iss-pr-checks: the words are the state; the tone only colours a known one; a screen reader hears "Checks " first."""
    return ('<span data-tone="%s" style="color:%s"><span style="%s">Checks </span>%s</span>' % (tone, TONE[tone], SR_ONLY, label))


def pr_row(title, number, repo, state_word='', closes=False, checks=None, first=False, merged=False):
    """One linked pull request as the app's PullRow: the title line (icon, title, state word), then #number, repository,
    Closes this issue and the checks, in that order."""
    quiet = merged or state_word in ('Merged', 'Closed')
    icon = ('<svg class="ic sm" aria-hidden="true"%s><use href="#i-pr"/></svg>'
            % (' style="color:var(--t3);flex:none"' if quiet else ' style="flex:none"'))
    word = '<span class="pillx" style="height:18px;font-size:11px;flex:none">%s</span>' % state_word if state_word else ''
    parts = ['#%s' % number, repo]
    if closes:
        parts.append('<span style="color:var(--t2)">Closes this issue</span>')
    if checks:
        parts.append(checks_word(*checks))
    border = '' if first else 'border-top:1px solid var(--line);'
    return ('<div role="link" tabindex="0" style="display:flex;flex-direction:column;gap:2px;padding:6px 0;%s">'
            '<span style="display:flex;align-items:center;gap:8px;min-width:0">%s'
            '<b style="font-weight:500;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:%s">%s</b>%s</span>'
            '<span class="t3" style="font-size:12px;padding-left:24px;position:relative;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span></div>'
            % (border, icon, 'var(--t3)' if quiet else 'var(--t1)', title, word, ' · '.join(parts)))


PR_ROWS = [
    pr_row('Return to the page people came from', 142, 'orbyn-engineering', closes=True, checks=('pass', 'Passing'), first=True),
    pr_row('Keep the next parameter when signing in', 131, 'orbyn-engineering', 'Merged', checks=('pass', 'Passing · 1 skipped')),
    pr_row('Send people back after a cookie sign-in', 151, 'orbyn-engineering', closes=True,
           checks=('fail', 'Failing · e2e (macOS) +2')),
    pr_row('Read next from the sign-in link', 149, 'orbyn-engineering', checks=('running', 'Running · 2 of 3')),
    pr_row('Add a regression test for next', 148, 'orbyn-engineering', checks=('none', 'No checks')),
    pr_row('Try cookies', 150, 'orbyn-planner', 'Draft', checks=('neutral', 'No checks ran')),
    pr_row('Old attempt', 90, 'orbyn-engineering', 'Closed'),
]
PR_CARD = ('<div class="card" style="gap:2px" role="group" aria-label="Linked pull requests">'
           '<div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">Linked pull requests · %d</b></div>'
           % len(PR_ROWS) + ''.join(PR_ROWS) + '</div>')

CAP_CHECKS = (
    'Beta. A linked pull request’s CI checks, as built (#1650: IssueDetail.tsx PullRow, model.ts linkedChecksWord, issues.css .iss-pr-checks). Each row of the Linked '
    'pull requests card keeps its second line (number, repository, “Closes this issue”) and ends it with the checks, in the Pull requests list’s own words, one row per '
    'state, top to bottom: Passing; Passing · 1 skipped (some checks neither passed nor failed); Failing · the first failing check’s name, then +N for the other '
    'failures (no +N when the tracker named none); Running · 2 of 3 (finished of total); No checks (the pull request has none); No checks ran (it has some and none '
    'passed or failed); and, last, a pull request for which the tracker reported no checks at all, which draws nothing — unknown, never “No checks”. The first '
    'failing name is the tracker’s text, capped to 60 characters and drawn as text, never markup. Colour only helps: failing is red, running blue and the rest quiet, '
    'and the state is always in the words; a screen reader hears “Checks” before them. The card is read-only: there is no re-run and no link to a single check, and '
    'a row still opens the pull request on the host. This frame draws the number in the second line, as the app does; the earlier linked-items frames draw it at the '
    'right of the title, and their sentence “There is no CI or checks status, because the contract carries none” predates the contract’s checks field (#1628) and this '
    'change. Tests: IssueDetail.test.tsx, “draws each linked pull request’s checks in the Pull requests list’s words, coloured by state”, “says nothing about checks '
    'when the tracker reported none: absent is unknown, never no checks” and “draws a failing check’s name as capped text, never markup”; model.test.ts, “a linked pull '
    'request’s checks” (“reads the counts in the Pull requests list’s words”, “counts every failure, names only the first and caps its untrusted text”, “says nothing '
    'when the tracker reported none”). Not observed against a real tracker. Every name, number and label in the frame is a sample. Source: ' + APP +
    ' (web/src/features/issues/IssueDetail.tsx, model.ts, issues.css).')

CHECKS_FRAME = frame('issue-linked-pr-checks', 'Issue: linked pull requests and their checks', 'Beta', CAP_CHECKS,
                     ecol(DETAIL_TITLE, DETAIL_SUB, '',
                          detail(desc_card(DESC_TEXT) + PR_CARD + COMMENTS,
                                 facts(state_button_open()) + linked_threads())),
                     height='1000px')
NEW.append(('t3gap-issue-linked-items', [CHECKS_FRAME]))
TOC.append(('t3gap-issue-linked-items', [('issue-linked-pr-checks', 'Issue: linked pull requests and their checks')]))


# ================================================================ frames 2-5: the create dialog's Template field (#1548)
TEMPLATES = [('Bug report', 'Something is broken'), ('Feature request', 'A change you would like'), ('Question', 'Ask how something works')]
DESC_BUG = ('Steps to reproduce:\n\nWhat I expected:\n\nWhat happened:')
TITLE_V = 'The picker closes when I press Escape too soon'
TEMPLATE_HINT_PLANNED = 'Fills the description. Asks before it replaces text you wrote.'


def template_field(value, hint=TEMPLATE_HINT_PLANNED, focus=False):
    box = ('<span class="v">%s</span>%s' % (value, ic('down')))
    return fld('Template', box, hint)


def body_field(text, ph='Add a description.', min_h=132):
    if text:
        return ('<div class="fld"><label>Description</label><div class="field" style="height:auto;min-height:%dpx;align-items:flex-start;padding:10px 12px;'
                'color:var(--t1);line-height:1.5;white-space:pre-wrap">%s</div></div>' % (min_h, text))
    return ('<div class="fld"><label>Description</label><div class="field" style="height:auto;min-height:%dpx;align-items:flex-start;padding:10px 12px;'
            'color:var(--t3)">%s</div></div>' % (min_h, ph))


def title_field(value):
    return fld('Title', '<span class="v">%s</span>' % value) if value else fld('Title', '<span class="ph">A one-line title</span>')


def tdialog(tracker, extra, title_value, body, width, create_off=False):
    """The New issue dialog on a tracker with no label or people rows (Linear, Forgejo): Tracker, [template area], Title, Description."""
    body_html = fld('Tracker', tracker) + extra + title_field(title_value) + body
    acts = ghost('Cancel') + ('<span class="btn dis">Create issue</span>' if create_off else button('Create issue'))
    return dlg('New issue', body_html, acts, width=width)


def mini_app(inner, menu='', height=620):
    return ('<div class="app" style="width:auto;height:%dpx;grid-template-rows:minmax(0,1fr)"><main class="emain flat">%s%s</main></div>'
            % (height, inner, menu))


def mini_page(dialog):
    return list_page(new_issue_act() + '<span class="upd">Updated 2 min ago</span>' + icon_button('refresh', 'Refresh') + dialog)


def mi_template(name, desc, on=False, gap=''):
    check = ic('check2') if on else ''
    return ('<div class="mi%s" role="menuitem" style="height:auto;flex-direction:column;align-items:stretch;gap:1px;padding:6px 9px;overflow:hidden">'
            '<span style="display:flex;align-items:center;gap:9px;color:var(--t1)">%s%s</span>'
            '<span class="t3" style="font-size:12px;overflow:hidden;text-overflow:ellipsis">%s</span></div>'
            % (' on' if on else '', name, '<span style="margin-left:auto">' + check + '</span>' if on else '', desc))


def mi_blank(on=False):
    return ('<div class="mi%s" role="menuitem" style="gap:9px"><span style="flex:1;color:var(--t1)">Blank</span>%s</div>'
            % (' on' if on else '', ic('check2') if on else ''))


def template_menu(left, top, width, selected=''):
    rows = mi_blank(on=(selected == ''))
    rows += ''.join(mi_template(n, d, on=(n == selected)) for n, d in TEMPLATES)
    return ('<div class="menu" role="menu" aria-label="Template" style="left:%dpx;top:%dpx;width:%s">%s</div>' % (left, top, width, rows))


def keep_replace(name):
    return ('<div class="fld" role="alert"><div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">'
            '<span class="t2" style="font-size:12.5px;flex:1;min-width:180px">Replace what you wrote with “%s”?</span>'
            + ghost('Keep my text', sm=True) + button('Replace', sm=True) + '</div></div>') % name


LINEAR = tracker_row('Linear', 'LI', 'ORB')
DW = 'calc(100% - 40px)'
BODY_TYPED = 'The popup closes when I press Escape before the list has loaded. Seen on 0.9.3.'

state1 = mini_app(mini_page(tdialog(LINEAR, template_field('Blank'), TITLE_V, body_field(''), DW)))
state2 = mini_app(mini_page(tdialog(LINEAR, template_field('Blank'), TITLE_V, body_field(''), DW)),
                  menu=template_menu(36, 246, 'calc(100% - 72px)'))
state3 = mini_app(mini_page(tdialog(LINEAR, template_field('Bug report'), TITLE_V, body_field(DESC_BUG), DW)))
state4 = mini_app(mini_page(tdialog(LINEAR, template_field('Feature request') + keep_replace('Feature request'), TITLE_V,
                                    body_field(BODY_TYPED, min_h=100), DW)))


def pair(*apps):
    return ('<div class="stage"><div style="display:grid;grid-template-columns:repeat(2,minmax(300px,1fr));gap:14px;width:100%%">%s</div></div>' % ''.join(apps))


def grid_frame(sid, title, label, caption, stage_html):
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s</section>' % (sid, title, label, caption, stage_html)


def labelled(text, app):
    return ('<div style="display:flex;flex-direction:column;gap:6px;min-width:0"><span class="t3" style="font-size:12px;padding:0 4px">%s</span>%s</div>' % (text, app))


CAP_PICKER = (
    'Planned design on top of a built field. Built today (IssueCreate.tsx, ' + APP + '): the New issue dialog draws a Template field when the service answers at least one '
    'template for the tracker, with Blank first and then the templates by name in a menu; choosing one fills the Description when it is empty (or still the previous '
    'template’s own text), and a template never replaces text the person typed and never adds its labels; the Description stays an ordinary box the person edits. The '
    'service read behind it is built for GitLab and Linear and, since #1548’s first slice, for GitHub’s markdown template files; Forgejo’s files are not read yet and '
    'Azure DevOps has no source. This frame draws four states of one dialog (Linear, a tracker with templates and no label or people rows), left to right and top to '
    'bottom: the field closed on Blank; the menu open, with one quiet line under each name from the tracker’s own description (Linear’s description, GitHub’s about; a '
    'GitLab project template carries none, so its rows are the name alone); a template chosen, the Description filled and still editable; and, when the person has '
    'already written something, a one-line question before anything is replaced — Replace or Keep my text — where the web today silently keeps the text and says '
    'nothing. What the web does not draw yet is therefore the description lines and the question; the word for no template is Blank, the app’s, not “No template”. The '
    'hint under the field changes to say it asks. Tests (web): IssueCreate.test.tsx, “draws the Template row only where the service offers templates, fills a missing '
    'description, and never merges the template’s labels” and “a template fills only a missing description: text the person typed is never replaced” (both run on '
    'GitLab). Service: gitlab_tests.rs templates_list_entries_and_read_their_bodies; linear_tests.rs templates_are_the_teams_body_shaped_ones_with_label_names; '
    'github_write_tests.rs a_markdown_template_carries_its_front_matter_and_its_body; crew/tests/issues.rs an_unknown_template_id_is_invalid_and_creates_nothing '
    '(the create refuses an unknown template id and creates nothing). Not observed against a real tracker. Every name, number and label in the frame is a sample. '
    'Source: ' + APP + ' (web/src/features/issues/IssueCreate.tsx; docs/issues.md, “Create, comment, react, templates and project binding”).')

PICKER_FRAME = grid_frame('issue-create-template-picker', 'Issue: new issue, the template picker', 'Planned', CAP_PICKER,
                          pair(labelled('1. Closed, on Blank', state1), labelled('2. Open: name and one line each', state2),
                               labelled('3. A template chosen: the Description is filled and editable', state3),
                               labelled('4. Text already written: asked before it is replaced', state4)))

# ---- no templates for this tracker (Beta: built, the row is simply not drawn)
FORGEJO = tracker_row('Forgejo', 'FO', 'orbyn/app')
CAP_NONE = (
    'Beta. A tracker that answers no templates: the Template field is not drawn and nothing says so. This is the app’s built behaviour (IssueCreate.tsx: the row shows only '
    'when the templates read is ready and not empty), so a person on Forgejo, Azure DevOps or a GitHub repository without a templates folder sees the plain form — '
    'Tracker, Title, Description, and the label and people rows only where the tracker offers them (Forgejo does not yet, so none here). The service answers an empty list, '
    'never an error, for a tracker with none (forgejo_tests.rs the_templates_read_answers_none_without_a_request; github_write_tests.rs a_repository_without_a_templates_folder_answers_none). '
    'Test (web): IssueCreate.test.tsx, “draws the Template row only where the service offers templates, fills a missing description, and never merges the template’s labels” '
    '(no Template row on GitHub while the mock answers none) and “opens one dialog from the page bar with Tracker, Title, Description, Labels and Assignees, and no Template '
    'row on GitHub”. Not observed against a real tracker. Every name, number and label in the frame is a sample. Source: ' + APP +
    ' (web/src/features/issues/IssueCreate.tsx; docs/issues.md, “As built (R15 PR2)”).')

none_dialog = tdialog(FORGEJO, '', TITLE_V, body_field('', 'Add a description.', 132), '560px')
NONE_FRAME = frame('issue-create-template-none', 'Issue: new issue, no templates for this tracker', 'Beta', CAP_NONE,
                   list_page(new_issue_act() + '<span class="upd">Updated 2 min ago</span>' + icon_button('refresh', 'Refresh') + none_dialog),
                   height='760px')

# ---- the templates could not be read (Planned)
CAP_ERROR = (
    'Planned design. Today the dialog reads the templates while it is open and, when that read fails, draws no Template field and says nothing — the same picture as a '
    'tracker with none (issue-create-template-none), so the person cannot tell “no templates” from “could not read them” (IssueCreate.tsx: the field needs a ready, non-empty '
    'read). This frame adds one quiet line in the field’s place: “Templates could not be read. Write the issue yourself.” It is a line, not an alert and not a dialog '
    'of its own: no Retry, nothing blocks, and the form works as it always does — Tracker, Title, Description and the label and people rows (GitHub here), Create issue as soon '
    'as there is a title. The same line covers a read that fails because one template’s body could not be read: the service answers nothing rather than a partial list '
    '(GitLab reads one body per template and one failed body read fails the whole read, docs/issues.md and #1548; on GitHub a refusal other than “no templates folder” is '
    'the usual refusal, and one template whose body answers 404 answers nothing). Tests (service): github_write_tests.rs a_template_read_failure_is_named_and_never_a_template '
    '(a broken connection is an error, never an empty list). The web has no test for a failed templates read. Not observed against a real tracker. Every name, number and '
    'label in the frame is a sample. Source: ' + APP + ' (web/src/features/issues/IssueCreate.tsx; docs/issues.md, “As built (#1548, GitHub repository templates)”).')

GH = tracker_row('GitHub', 'GH', 'orbyn-dev/orbyn-engineering')
ERR_LINE = '<div class="fld"><span class="t3" style="font-size:12px" role="status">Templates could not be read. Write the issue yourself.</span></div>'
err_dialog = create_dialog(GH, ERR_LINE, TITLE_V, '', '', 'Add a description.',
                           '<span class="t3" style="font-size:12px">None</span>' + ghost('Choose labels', icon='plus', sm=True),
                           '<span class="t3" style="font-size:12px">None</span>' + ghost('Choose assignees', icon='plus', sm=True))
ERROR_FRAME = frame('issue-create-template-error', 'Issue: new issue, the templates could not be read', 'Planned', CAP_ERROR,
                    list_page(new_issue_act() + '<span class="upd">Updated 2 min ago</span>' + icon_button('refresh', 'Refresh') + err_dialog),
                    height='780px')

# ---- a small window (Planned): two phones, closed with a template chosen, and the menu open
P_LIST = div_from(sec(src, 't3gap-issues-phone').group(0), 'class="phone app"')
assert P_LIST.startswith('<div class="phone app">'), P_LIST[:60]
PW = 'calc(100% - 32px)'


def phone(dialog, menu=''):
    inner = P_LIST[len('<div class="phone app">'):-len('</div>')]
    return '<div class="phone app" style="position:relative">' + inner + dialog + menu + '</div>'


nar_dialog = tdialog(LINEAR, template_field('Bug report'), TITLE_V, body_field(DESC_BUG, min_h=100), PW)
nar_dialog_menu = tdialog(LINEAR, template_field('Blank'), TITLE_V, body_field('', min_h=100), PW)
NARROW_MENU = template_menu(32, 344, 'calc(100% - 64px)')
CAP_NARROW = (
    'Planned design; the Template field is built, the description lines under each name are not. On a 390 px screen the dialog takes the width less 32 px and its fields '
    'stack; the Template field is full width, and a template name or its one line that does not fit is cut with an ellipsis, never wrapped over the next row. Left: a '
    'template chosen and the Description filled and still editable. Right: the menu open over the dialog, Blank first, then each template with its one line; the menu is as wide '
    'as the field. Choosing when the person has already written something asks first (issue-create-template-picker, state 4); that line wraps under the question here. The '
    'same fields and states as the wide dialog, on Linear. Built field and fill rule: IssueCreate.tsx and IssueCreate.test.tsx, “draws the Template row only where the '
    'service offers templates, fills a missing description, and never merges the template’s labels” and “a template fills only a missing description: text the person typed '
    'is never replaced”. Every name, number and label in the frame is a sample. Source: ' + APP + ' (web/src/features/issues/IssueCreate.tsx, issues.css).')


def phone_stage(a, b):
    return '<div class="stage"><div class="phonepair">%s%s</div></div>' % (a, b)


NARROW_FRAME = grid_frame('issue-create-template-narrow', 'Issue: new issue, the template picker on a small screen', 'Planned', CAP_NARROW,
                          phone_stage(phone(nar_dialog),
                                      phone(nar_dialog_menu, NARROW_MENU)))

NEW.append(('issue-write-new-template', [PICKER_FRAME, NONE_FRAME, ERROR_FRAME, NARROW_FRAME]))
TOC.append(('issue-write-new-template', [
    ('issue-create-template-picker', 'Issue: new issue, the template picker (Planned)'),
    ('issue-create-template-none', 'Issue: new issue, no templates for this tracker'),
    ('issue-create-template-error', 'Issue: new issue, the templates could not be read (Planned)'),
    ('issue-create-template-narrow', 'Issue: new issue, the template picker on a small screen (Planned)'),
]))


# ---------------------------------------------------------------- assemble
MARK = '<!-- pass 188: a linked pull request\'s checks (#1650) and the create dialog\'s template picker (#1548); ' + PIN + ' -->'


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
