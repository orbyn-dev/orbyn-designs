#!/usr/bin/env python3
"""Engineer + Components, pass 189: stale issue captions re-judged against the app, and the type-scale frame for #1115.

Task A (artifacts/engineer-designs.html). Read against the app (origin/main ac3bb2eaf, 29 Nov 2026):
  web/src/features/issues/IssueCreate.tsx and IssueCreate.test.tsx (the web create dialog, its Template row, the unknown-outcome state),
  IssueDetail.tsx (PullRow, LinkedThreads, LinkedPullRequests) and IssueDetail.test.tsx.
  - issue-write-new, issue-write-new-template: Planned -> Beta, captions rewritten (the web create dialog is built; GitHub templates are read).
  - issue-write-new-refused: Planned -> Beta; the fields are drawn off, as the app turns them off once an outcome is unknown; caption rewritten.
  - t3gap-issue-linked-items / -many / -phone: stay Planned (their pictures differ from the built page); the false "contract carries no checks" and
    "Beta detail frames draw none" sentences are replaced by what is built, with the named tests and the differences.
  - t3gap-issue-linked-error and issues-detail-built: one stale parenthetical / sentence each.
  TOC entries are unchanged: a Beta frame has no suffix and the three TOC links already had none; the Planned linked frames keep their suffix.

Task B (artifacts/components.html, orbyn-engineering#1115). One new Planned design-system frame, type-scale-pages, after time-duration, with a TOC entry:
page title, section heading and a short body scale with fixed line-heights, a Settings before / after against Usage, and the role-to-token map read from
web/src/styles/tokens.css, base.css, pages.css, settingsDesign.css and pageTypeScale.test.ts. No existing section of Components is edited.

Idempotent: does nothing once the pin "Pass 189 (app origin/main ac3bb2eaf)" is in engineer-designs.html.
--out-engineer PATH / --out-components PATH write there and leave the artifacts alone.
All counts asserted; bytes outside the changed sections are asserted identical."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')
P_CMP = os.path.join(ART, 'components.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT_ENG, OUT_CMP = arg('--out-engineer'), arg('--out-components')
eng = open(P_ENG, encoding='utf-8').read()
cmp_ = open(P_CMP, encoding='utf-8').read()
PIN = 'Pass 189 (app origin/main ac3bb2eaf)'
if PIN in eng:
    print('already applied: nothing to do')
    sys.exit(0)
APP = 'app origin/main ac3bb2eaf'


# ---------------------------------------------------------------- helpers
def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new):
    assert text.count(old) == 1, (old[:150], text.count(old))
    return text.replace(old, new)


def caption(block):
    """The <p> caption of a section (the one before the stage)."""
    m = re.search(r'<p>.*?</p>', block, re.S)
    assert m
    return m


def set_caption(block, text):
    m = caption(block)
    return block[:m.start()] + '<p>' + text + '</p>' + block[m.end():]


def set_chip(block, old, new):
    return once(block, '<span class="sbb-label">%s</span>' % old, '<span class="sbb-label">%s</span>' % new)


# ================================================================ Task A: captions
EDITED = []


def edit(sid):
    def deco(fn):
        EDITED.append((sid, fn))
        return fn
    return deco


TESTS_CREATE = ('IssueCreate.test.tsx')

CAP_NEW = (
    'Beta. The web create dialog is built (IssueCreate.tsx). One button in the Issues page bar, no new navigation, opens one dialog: Tracker and scope, a Template row '
    'only where the tracker offers templates, Title, Description, Labels and Assignees, then Create issue. This frame is a GitHub repository whose service answers no '
    'template, so there is no Template row; any tracker with at least one template gets the row (issue-write-new-template, issue-create-template-picker), and since '
    '#1548 that includes GitHub repositories that keep markdown issue templates. The service: POST /api/issues/item/create exists behind the Issues flag for all five '
    'trackers (#1521, #1535), Person-class, so the key is the desktop shell’s and a browser tab with no shell is not offered the button at all. Title is one line of 1 '
    'to 256 characters; Description is 0 to 64 KiB; labels are names (at most 50) and assignees are the candidate ids from GET /api/issues/candidates (at most 25), '
    'chosen with the two pickers the issue page builds (issue-write-labels, issue-write-assignees). Create issue is off until the title has a character, and while the '
    'one write is in flight every field and Cancel are off. One click is one create; it answers the stored issue and the dialog closes onto its page. A timeout is '
    'drawn in issue-write-new-refused. A tracker with no label and people list (GitLab, Forgejo, Azure DevOps and Linear answer 422 “… issue edits arrive in a later '
    'update.”) gets the dialog without the two rows, as issue-write-new-template draws on GitLab. A first “no such route” puts New issue back to its Planned pill for '
    'the life of the client; that state is not drawn. Tests: IssueCreate.test.tsx, “opens one dialog from the page bar with Tracker, Title, Description, Labels and '
    'Assignees, and no Template row on GitHub”, “files one issue with one create, the label names and the assignees’ candidate ids, then opens the issue” and “one '
    'click is one create: a second click while the write is in flight sends nothing, and every field is off”. Not observed against a real tracker. Every name, '
    'number and label in the frame is a sample. Source: ' + APP + ' (web/src/features/issues/IssueCreate.tsx, IssueCreate.test.tsx; docs/issues.md; '
    'crates/orbyn-core/src/issues/mod.rs).')

CAP_TEMPLATE = (
    'Beta. The Template row of the create dialog is built (IssueCreate.tsx). It is drawn when the service answers at least one template for the tracker, as a field '
    'between Tracker and Title whose button reads “Template: Blank” until one is chosen; its menu lists Blank first and then each template by name (the one-line '
    'description under each name is Planned: issue-create-template-picker). Choosing one fills the Description when it is empty or still the previous template’s own text; '
    'it never replaces text the person typed, and the template’s labels are not added to the issue. The hint under the field is “Fills the description if it is empty.” '
    'The app’s word for no template is Blank, not “No template”. This frame is a GitLab create: GitLab offers templates but not its label and people list, so the Labels '
    'and Assignees rows are not drawn on this tracker and the create carries the title, description and template only. The service: GET /api/issues/templates is a '
    'Local read (no person key) that answers the tracker’s own templates, at most 50 with 16 KiB bodies (#1545): GitLab’s and Linear’s, and since #1548’s first slice '
    'GitHub’s markdown template files; Forgejo’s files are not read yet and Azure DevOps has no source, so both answer []. A template id the tracker does not report '
    'answers 400 invalid_input “Unknown issue template.”, so the dialog keeps its draft. Tests: IssueCreate.test.tsx, “draws the Template row only where the service offers '
    'templates, fills a missing description, and never merges the template’s labels” and “a template fills only a missing description: text the person typed is never '
    'replaced”. Not observed against a real tracker. Every name, number and label in the frame is a sample. Source: ' + APP + ' (web/src/features/issues/IssueCreate.tsx, '
    'IssueCreate.test.tsx; docs/issues.md, “Create, comment, react, templates and project binding”; crates/orbyn-core/src/issues/mod.rs, gitlab.rs, linear.rs, github.rs).')

CAP_REFUSED = (
    'Beta. The state that matters most: a create whose outcome is unknown. A timeout answers 502 tracker_unavailable with the service’s own sentence, “GitHub did not '
    'answer, so the issue was possibly created. Re-read the list before writing it again.”, and the dialog changes its one button from Create issue to Check the list: '
    'it closes and re-reads the Issues list, and it never sends the create again, because one call creates one issue and a blind retry would file it twice. Nothing but '
    'Check the list and Cancel is left, so the Tracker, Title and Description fields and both pickers are off (drawn dimmed) and keep what they hold. Other refusals (a '
    '403, a 429, a 502 the tracker answered) change nothing and created nothing: the dialog stays open with the service sentence and “Nothing changed.”, keeps the '
    'title, description and picks exactly as they were, and Create issue sends the same draft once more; that state is not drawn here. Tests: IssueCreate.test.tsx, “a '
    'create whose outcome is unknown offers Check the list, which re-reads the list and never re-sends the draft” and “a refused create keeps the draft, says nothing '
    'changed, and sends the same draft once more on the next click”; the service sentence: crates/orbyn-core/src/issues/github_write_tests.rs::'
    'a_create_that_gets_no_answer_says_the_issue_was_possibly_created and ::a_create_that_is_refused_keeps_the_refusals_meaning. Not observed against a real tracker. '
    'Source: ' + APP + ' (web/src/features/issues/IssueCreate.tsx, IssueCreate.test.tsx; docs/issues.md; crates/orbyn-core/src/issues/github.rs, mod.rs).')


@edit('issue-write-new')
def _(b):
    b = set_chip(b, 'Planned', 'Beta')
    return set_caption(b, CAP_NEW)


@edit('issue-write-new-template')
def _(b):
    b = set_chip(b, 'Planned', 'Beta')
    return set_caption(b, CAP_TEMPLATE)


@edit('issue-write-new-refused')
def _(b):
    b = set_chip(b, 'Planned', 'Beta')
    b = set_caption(b, CAP_REFUSED)
    # The unknown-outcome state turns every field and picker off (IssueCreate.tsx: disabled={busy || unknown !== null}); draw them off.
    DIM = 'opacity:.55'
    b = once(b, '<label>Tracker</label><div class="inp">', '<label>Tracker</label><div class="inp" style="%s">' % DIM)
    b = once(b, '<label>Title</label><div class="inp">', '<label>Title</label><div class="inp" style="%s">' % DIM)
    b = once(b, '<div class="field" style="height:auto;min-height:132px;', '<div class="field" style="%s;height:auto;min-height:132px;' % DIM)
    b = once(b, '<span class="ghost sm" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Choose labels</span>',
             '<span class="ghost sm" role="button" aria-disabled="true" style="%s"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Choose labels</span>' % DIM)
    b = once(b, '<span class="ghost sm" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Choose assignees</span>',
             '<span class="ghost sm" role="button" aria-disabled="true" style="%s"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Choose assignees</span>' % DIM)
    return b


LINKED_TESTS = ('IssueDetail.test.tsx, “lists the linked pull requests the tracker reports: state, title, number, repository and whether it closes the issue”, '
                '“keeps the tracker\'s order for linked pull requests”, “draws no Linked pull requests card when the tracker reports none” and “lists the linked threads, '
                'counts them in the header and offers to start or link another”')
OLD_TAIL = ('Linked pull requests are Planned for the beta: the card is drawn only when the tracker reports a pull request (orbyn-engineering #1186; the app hides it '
            'otherwise), and the Beta detail frames draw none.')
NEW_TAIL_ITEMS = (
    'The Linked pull requests and Linked threads cards are built (IssueDetail.tsx; ' + LINKED_TESTS + '); the pull request card is drawn only when the tracker reports a '
    'pull request (orbyn-engineering #1186). This frame stays Planned because its picture differs from the built page in three places: the app puts the pull request '
    'number first in the second line (issue-linked-pr-checks draws it so), titles the card “Linked threads” (the header chip says “Linked from N threads”), and has a '
    'Start a thread from this issue button in that card beside Link to a thread…. The Beta pictures are issue-linked-pr-checks and issues-detail-built.')
NEW_TAIL_SHORT = (
    'The Linked pull requests card is built (IssueDetail.tsx; IssueDetail.test.tsx, “keeps the tracker\'s order for linked pull requests” and “draws no Linked pull '
    'requests card when the tracker reports none”) and is drawn only when the tracker reports a pull request (orbyn-engineering #1186). This frame stays Planned: its '
    'picture puts the number at the right of the title where the app draws it first in the second line, and a row draws no checks word where the app draws one whenever '
    'the tracker reports checks (issue-linked-pr-checks, Beta).')


@edit('t3gap-issue-linked-items')
def _(b):
    b = once(b, 'There is no CI or checks status, because the contract carries none.',
             'Checks: the contract carries them since #1628 and the web draws them at the end of a row’s second line (issue-linked-pr-checks, Beta); this sample is a '
             'tracker that reported none, so no row draws a check word (absent is unknown, never “No checks”).')
    return once(b, OLD_TAIL, NEW_TAIL_ITEMS)


@edit('t3gap-issue-linked-many')
def _(b):
    return once(b, OLD_TAIL, NEW_TAIL_SHORT)


@edit('t3gap-issue-linked-phone')
def _(b):
    return once(b, OLD_TAIL, NEW_TAIL_SHORT)


@edit('t3gap-issue-linked-error')
def _(b):
    return once(b, '(linked pull requests are Planned, and the card is hidden unless a pull request is reported)',
                '(the Linked pull requests card is built and stays; it is hidden unless a pull request is reported)')


@edit('issues-detail-built')
def _(b):
    return once(b, 'linked pull requests are Planned for the beta (t3gap-issue-linked-items).',
                'when it does, the card is drawn as issue-linked-pr-checks shows it (Beta, with checks).')


# ================================================================ Task B: the type-scale frame
def specimen_card(tag, title_css, title, grp_css, grp, badge_css, badge_note, usage=False):
    row_p = 'font-size:13px;font-weight:400;line-height:19px;color:var(--t1)'
    row_s = 'font-size:12px;font-weight:400;line-height:18px;color:var(--t3)'
    row = ('<div style="display:flex;flex-direction:column;gap:1px;padding:8px 0;border-top:1px solid var(--line)">'
           '<span style="%s">%s</span><span style="%s">%s</span></div>')
    meta = 'font-size:11.5px;font-weight:400;line-height:16px;color:var(--t3)'
    rows = ''.join(row % (row_p, a, row_s, b) for a, b in (
        ('Opus 4.7', '1.2M tokens this week') if usage else ('Clear the cache', 'Frees the downloaded model files.'),
        ('Sonnet 5.5', '3.8M tokens this week') if usage else ('Remove old worktrees', 'Last cleaned 3 days ago.')))
    return (
        '<div style="width:318px;display:flex;flex-direction:column;gap:10px">'
        '<span style="%s">%s</span>'
        '<div style="background:var(--main);border-radius:12px;box-shadow:0 0 0 1px var(--line2);padding:20px 22px 18px;color:var(--t1);font-family:inherit">'
        '<div style="%s">%s</div>'
        '<div style="%s">%s</div>%s'
        '<div style="display:flex;align-items:center;gap:8px;padding-top:12px;border-top:1px solid var(--line)">'
        '<span style="%s">CC</span><span style="%s">%s</span></div>'
        '</div></div>') % (meta, tag, title_css, title, grp_css, grp, rows, badge_css, meta, badge_note)


T_BEFORE = 'font-size:20px;font-weight:500;line-height:1.25;letter-spacing:0;color:var(--t1)'
T_AFTER = 'font-size:22px;font-weight:500;line-height:28px;letter-spacing:-0.33px;color:var(--t1)'
G_BEFORE = 'font-size:11.5px;font-weight:400;line-height:16px;color:var(--t3);padding:18px 0 4px'
G_AFTER = 'font-size:13px;font-weight:500;line-height:19px;color:var(--t1);padding:18px 0 4px'
B_BEFORE = ('display:inline-grid;place-items:center;width:16px;height:16px;border-radius:4px;background:var(--sel);color:var(--t1);'
            'font-family:var(--mono);font-size:8px;font-weight:700;line-height:1')
B_AFTER = ('display:inline-grid;place-items:center;width:16px;height:16px;border-radius:4px;background:var(--sel);color:var(--t1);'
           'font-family:var(--mono);font-size:10px;font-weight:600;line-height:1')

CARDS = (
    specimen_card('Before: Settings, Maintenance', T_BEFORE, 'Maintenance', G_BEFORE, 'Storage', B_BEFORE, 'Engine badge, 8 px / 700')
    + specimen_card('After: Settings, Maintenance', T_AFTER, 'Maintenance', G_AFTER, 'Storage', B_AFTER, 'Engine badge, 10 px / 600')
    + specimen_card('Reference: Usage today (unchanged)', T_AFTER, 'Usage', G_AFTER, 'Spend by model', B_AFTER, 'Engine badge, 10 px / 600', usage=True))


def trow(role, size, colour, token, sample_css, sample):
    cell = 'style="font-size:12px;line-height:18px"'
    return ('<div class="tr" style="grid-template-columns:118px 178px 128px 1fr 172px;align-items:start;padding:10px 4px">'
            '<b style="font-weight:500;font-size:13px;line-height:19px;color:var(--t1)">%s</b><span %s>%s</span><span %s>%s</span><span %s>%s</span>'
            '<span style="%s">%s</span></div>') % (role, cell, size, cell, colour, cell, token, sample_css, sample)


TABLE = (
    '<div class="tbl" style="width:900px;color:var(--t2)">'
    '<div class="tr h" style="grid-template-columns:118px 178px 128px 1fr 172px"><span>Role</span><span>Size / weight / line-height</span><span>Colour</span><span>App token and what maps to it</span><span>Sample</span></div>'
    + trow('Page title', '22 px / 500 / 28 px, tracking −0.33 px', 'Ink (--color-text)',
           '--text-page, one rule (the app has it for .crumbs h1, .crumb-title, .skills-heading h1 and Settings’ .settings-title). Base h1 (20 px, <span style="white-space:nowrap">--text-heading</span>) takes it too.',
           T_AFTER, 'Usage')
    + trow('Section heading', '13 px / 500 / 19 px', 'Ink (--color-text)',
           '--text-small at 500. Usage and Skills h2, .setting-group > h2 in pages.css. The Settings group label (11.5 px / 400 muted, settingsDesign.css) takes it.',
           G_AFTER.replace('padding:18px 0 4px', 'padding:0'), 'Spend by model')
    + trow('Body', '13 px / 400 / 19 px', 'Ink (--color-text)',
           '--text-small. Absorbs --text-body 14 px (body default, 1.43 today), --text-nav 12.5 px and --text-read 13.5 px.',
           'font-size:13px;font-weight:400;line-height:19px;color:var(--t1)', 'Clear the cache')
    + trow('Secondary', '12 px / 400 / 18 px', 'Muted (--color-muted)',
           '--text-meta. Descriptions under a row title and table cells.',
           'font-size:12px;font-weight:400;line-height:18px;color:var(--t3)', 'Frees the downloaded files.')
    + trow('Meta', '11.5 px / 400 / 16 px', 'Muted (--color-muted)',
           '--text-label. Absorbs --text-caption 11 px. Times, counts, column heads.',
           'font-size:11.5px;font-weight:400;line-height:16px;color:var(--t3)', 'Updated 2 min ago')
    + trow('Badge', '10 px / 600 / 1, never smaller or 700', 'Ink on the tint',
           'Replaces --text-micro 8 px / 700 in .badge and .project-monogram (base.css). Keycaps keep --text-kbd 10.5 px.',
           B_AFTER, 'CC')
    + '</div>')

CAP_TYPE = (
    'Planned design decision for orbyn-engineering #1115; not built. The issue measured three page types of text: a page title that was 20 px on Settings and 22 px elsewhere, '
    'a section heading that was 13 px / 500 in ink on Usage and 11.5 px / 400 muted on Settings, and body text in five sizes with uneven line-heights plus an 8 px / 700 badge. '
    'Read against app origin/main ac3bb2eaf: the page title is already one rule in the app (--text-page, 22 px / 500 / −0.015em, which is −0.33 px at 22 px; pages.css '
    '.settings-title and .settings-main > h1 and the other titles listed in web/src/styles/pageTypeScale.test.ts), and the 13 px / 500 ink section heading is already on Usage, '
    'Skills and the shared settings group heading. What is still open is the ruling the app’s own test comment says it lacks: Settings’ group label '
    '(features/settings/settingsDesign.css) stays 11.5 px / 400 muted because Engineer Designs draws it that way. This frame decides it. One page-title token: 22 px / 500 / 28 px, '
    'tracking −0.33 px, ink; Settings pages adopt it. One section-heading token: 13 px / 500 / 19 px, ink; Settings group labels adopt it and stop being the quiet label. A short body '
    'scale with fixed line-heights in pixels: body 13 / 19, secondary 12 / 18, meta 11.5 / 16; every other UI text size maps to one of them (the table). Badges are 10 px / 600 '
    'at the smallest. Left to right, the specimens draw Settings › Maintenance before and after, then Usage, which does not change. The same ink and muted colours are used in all '
    'three themes. Out of this ruling, unchanged: dialog and empty-state titles (--text-title 16, --text-section 18, --text-heading 20 once base h1 moves), thread reading text '
    '(--text-thread 14.5, --text-lead 15), display and figure sizes (26, 30, 36) and the control sizes (--control-fs). Proposed token names for the fixed line-heights: '
    '--leading-page, --leading-body, --leading-secondary, --leading-meta; Engineering 1 may name them. The existing Settings frames in Engineer Designs still draw the 18 px '
    'title and the quiet group label until this is accepted. Source: ' + APP + ' (web/src/styles/tokens.css, base.css, pages.css, pageTypeScale.test.ts; '
    'web/src/features/settings/settingsDesign.css). ' + PIN + '.')

SPEC = (
    '<div class="cmp-spec"><b>Contrast</b><span>every text style here is at least 4.5:1: ink 18.4, 17.4, 15.3 and muted 5.7, 6.9, 7.9 in Light, Dark and Dim; the faint step is not used for text</span>'
    '<b>Weights</b><span>400 and 500 for text, 600 only for badges; never 700</span>'
    '<b>Line-heights</b><span>fixed pixels (28, 19, 18, 16), not ratios, so 13 px never measures 18.59 on one page and 18.85 on another</span>'
    '<b>Size, in the app</b><span>--text-small 160 uses, --text-meta 370, --text-label 117, --text-nav 79, --text-caption 53, --text-body 44; the rest are single digits</span></div>')

CMP_SECTION = ('<section id="type-scale-pages"><h2>Type scale: page title, section heading and body<span class="sbb-label">Planned</span></h2><p>' + CAP_TYPE + '</p>'
               '<div class="stage"><div class="cmp-demo"><div class="app" data-th="light" style="display:flex;flex-direction:column;gap:22px">'
               '<div style="display:flex;gap:24px;flex-wrap:wrap;align-items:flex-start">' + CARDS + '</div>' + TABLE + '</div></div></div>' + SPEC + '</section>')
CMP_TOC_LINK = '<a href="#type-scale-pages">Type scale: page title, section heading and body</a>'
CMP_MARK = '<!-- pass 189: the type-scale frame for orbyn-engineering #1115; ' + PIN + ' -->'


# ---------------------------------------------------------------- assemble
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


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text, marks=()):
    t = re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S)
    t = re.sub(r'<nav class="toc"[^>]*>.*?</nav>', '', t, flags=re.S)
    for m in marks:
        t = t.replace(m, '')
    return re.sub(r'\s+', '', t)


# engineer
ENG_MARK = '<!-- pass 189: issue captions re-judged against the app; ' + PIN + ' -->'
out_eng = eng
for sid, fn in EDITED:
    m = sec(out_eng, sid)
    block = fn(m.group(0))
    assert block != m.group(0), sid
    out_eng = out_eng[:m.start()] + block + out_eng[m.end():]
first = sec(out_eng, 'issue-write-new')
out_eng = out_eng[:first.start()] + ENG_MARK + '\n' + out_eng[first.start():]
check_balance(out_eng)
b0, b1 = sections(eng), sections(out_eng)
assert list(b0) == list(b1), 'section ids or order changed'
changed = sorted(i for i in b1 if b1[i] != b0[i])
assert changed == sorted(sid for sid, _ in EDITED), (changed,)
assert outside(eng) == outside(out_eng, (ENG_MARK,)), 'bytes outside the sections and the TOC changed (engineer)'
assert re.search(r'<nav class="toc"[^>]*>.*?</nav>', eng, re.S).group(0) == re.search(r'<nav class="toc"[^>]*>.*?</nav>', out_eng, re.S).group(0), 'TOC changed'

# components
assert 'id="type-scale-pages"' not in cmp_
t = sec(cmp_, 'time-duration')
out_cmp = cmp_[:t.end()] + CMP_MARK + CMP_SECTION + cmp_[t.end():]
link = '<a href="#time-duration">Time and duration</a>'
out_cmp = once(out_cmp, link, link + CMP_TOC_LINK)
check_balance(out_cmp)
c0, c1 = sections(cmp_), sections(out_cmp)
assert [i for i in c1 if i not in c0] == ['type-scale-pages']
assert all(c1[i] == c0[i] for i in c0), 'an existing Components section changed'
assert len(c1) == len(c0) + 1 and len(set(re.findall(r'<section id="([^"]+)">', out_cmp))) == len(c1)
assert outside(cmp_) == outside(out_cmp, (CMP_MARK,)), 'bytes outside the sections and the TOC changed (components)'
toc_c1 = re.search(r'<nav class="toc"[^>]*>.*?</nav>', out_cmp, re.S).group(0)
assert set(re.findall(r'href="#([^"]+)"', toc_c1)) == set(c1), 'a Components TOC link does not resolve'

wrote = []
for path, out, text in ((OUT_ENG or P_ENG, out_eng, 'engineer-designs'), (OUT_CMP or P_CMP, out_cmp, 'components')):
    open(path, 'w', encoding='utf-8').write(out)
    wrote.append('%s -> %s (%d bytes)' % (text, path, len(out)))
print('; '.join(wrote), '| engineer changed:', len(changed), '| components added: 1')
