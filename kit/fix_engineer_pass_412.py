#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 412: ten frames are Beta after app #2550 (tc-phone-list, tc-phone-needs-you, pr-detail-checks, pr-phone-detail, pr-tb-narrow, s-x-projects-general, t-skills, t-skills-empty, t-skills-no-match, t-skill). Page 1 only. pull-detail stays as it is. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 412 (app origin/main 14a0a0b7e).'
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
def fail(m): print('Pass 412: '+m); sys.exit(1)
def find(text, i):
    for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, text, re.S):
        if 'Moved to <a' not in m.group(0): return m
    fail('missing section '+i)
def rep(sec, old, new, fid):
    if sec.count(old) != 1: fail('%s: expected 1 of %r, found %d' % (fid, old[:80], sec.count(old)))
    return sec.replace(old, new)

BETA = '<span class="sbb-label">Beta</span>'
F = 'web/src/features/'
# id: (test file, exact test title, h2 edit, caption edits, frame-specific gaps)
FRAMES = {
 'tc-phone-list': (F+'thread/trail/ToolTrail.frames.test.tsx',
  'tc-phone-list: groups read as full-width rows (Ran 3 commands, Read 4 files, Edited 2 files, Searched), and an opened group lists its commands in place',
  ('<h2>Phone: groups and rows</h2>', '<h2>Phone: groups and rows'+BETA+'</h2>'), [],
  'no test clicks a command row (the inline expansion of one command rests on the component), no phone width or row height, and the phone frame, the thread title and its line, the user message, the closing reply and the composer hint are not read.'),
 'tc-phone-needs-you': (F+'thread/ApprovalCard.frames.test.tsx',
  'tc-phone-needs-you: on a phone the same inline card is drawn, with More, Always allow this command, Deny and Allow in one row and no sheet',
  ('<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>', BETA),
  [('Planned until the app’s card tests merge. ', '')],
  '44 px targets (CSS), phone width, large buttons, how the row wraps (CSS), the header line under the title, and the reply field’s hint “Type a reply to decline with feedback”. The phone test reads only the four buttons, Allow as the primary one, “Needs you · command” and that no dialog opens; “Waiting for approval”, the command, Why, Reaches and Runs in are read for the same card by tc-denied in the same file.'),
 'pr-detail-checks': (F+'pulls/detail/PullDetail.frames.test.tsx',
  'pr-detail-checks: a failed check shows the count above the Checks tab, lists every job with its state and a link to its log, and blocks Merge',
  ('<h2>Detail: Checks with a log<span class="sbb-label">Planned</span></h2>', '<h2>Detail: Checks with a log'+BETA+'</h2>'),
  [(' The label stays Planned.', '')],
  'the Crew run marker, More actions, any log pane (not built), layout; the example description “1 test failed” (the test uses “login ignores unsafe next values”); the Open links on lint, unit and e2e (Linux), which the build draws only when the forge sends a link (the test gives one, on e2e (macOS)); the other four tabs and the “Squash and merge” label.'),
 'pr-phone-detail': (F+'pulls/detail/PullDetail.frames.test.tsx',
  'pr-phone-detail: a failed check leads and names only the check, then Review, Conflicts, Branch and the checks; a ready pull request ends in the merge row',
  ('<h2>Phone: pull request detail</h2>', '<h2>Phone: pull request detail'+BETA+'</h2>'), [],
  'it renders at desktop width (no chip row or phone layout), the tab chip order, the invented failure description “1 test failed” (the test uses “login ignores unsafe next values”), the per-check Passed and Failed rows under the failed lead (only the count “1 failed” is read there), the title and “#142 · orbyn-engineering”, the card headings and the Checks line of the ready pull request, and the Summary text after “came from”.'),
 'pr-tb-narrow': (F+'pulls/list/PullsToolbar.frames.test.tsx',
  'pr-tb-narrow: the search sits in its own row that takes the full width at 900 px, and the pills, selectors and chips keep their words',
  ('<h2>Toolbar: narrow window</h2>', '<h2>Toolbar: narrow window'+BETA+'</h2>'), [],
  'the list part of the stage (the page title, the rows, avatars, “Review requested”, the failing check mark), “Updated 2 min ago”, Updated and Comments hidden and Checks as an icon, the Refresh and Clear search buttons, and pixel widths (the width rule is read from the css text, not measured).'),
 's-x-projects-general': (F+'settings/sections/SettingsScopedFrames.test.tsx',
  "s-x-projects-general: a project's Default model, Effort and options and Fallback model say they override General, and the Danger group ends the page with Remove project",
  ('<h2>Settings · Projects: name, checkouts and defaults</h2>', '<h2>Settings · Projects: name, checkouts and defaults'+BETA+'</h2>'), [],
  'the scope bar, “Set for this project”, the sample model names “Opus 5.5” and “Sonnet 5.5”, “Effort: High”, Inherit and Automatic, “Saved with the default model.”, the Fallback list ending in “Other…” (the test never opens it), and the settings left bar. “Overrides General” is read once, on the Default model row: the Effort and options and Fallback rows are not asserted to say it.'),
 't-skills': (F+'skills/SkillsPage.frames.test.tsx',
  't-skills: the library lists every skill as a card with its description, Built in and its category, under a count and the category filters',
  ('<h2>Skills library</h2>', '<h2>Skills library'+BETA+'</h2>'), [],
  'the two-line clamp, the category list drawn, layout; the stage’s sample data beyond the test’s four skills: “37 built in” (the test counts 4), the categories Fullstack contracts and delivery, Product design and Artifact investigation and REA maintenance, the cards orbyn-security-audit, stack-diagram, reflect, orbyn-ui-design and orbyn-upstream-review, and the longer descriptions of orbyn-workflow and architect.'),
 't-skills-empty': (F+'skills/SkillsPage.frames.test.tsx',
  't-skills-empty: with no skills the header stays and one quiet line says so, with no count, filters or grid',
  ('<h2>Skills library · Empty</h2>', '<h2>Skills library · Empty'+BETA+'</h2>'), [],
  'the quiet styling, layout, and the no-workspace case (the test returns an empty library).'),
 't-skills-no-match': (F+'skills/SkillsPage.frames.test.tsx',
  't-skills-no-match: a search that matches nothing keeps the filters, says what was searched with a hint and Clear search, and 0 of N',
  ('<h2>Skills library · No match</h2>', '<h2>Skills library · No match'+BETA+'</h2>'), [],
  'the “No skills in {Category}” line with no query, layout; the stage’s “0 of 37” (the test reads 0 of 4), the three categories Fullstack contracts and delivery, Product design and Artifact investigation and REA maintenance, and the remark that it follows the No files match pattern.'),
 't-skill': (F+'skills/SkillsPage.frames.test.tsx',
  "t-skill: a skill's own page shows its name, Built in and its category, Use in a new thread, and What it does with the whole description",
  ('<h2>A skill in detail</h2>', '<h2>A skill in detail'+BETA+'</h2>'), [],
  'the whole-description-not-clamped look (the test reads the text, not its height), “Use in a new thread” being hidden when the skill is not enabled, layout.'),
}
ORDER = list(FRAMES)

def apply(sec, fid):
    path, title, h2, edits, gaps = FRAMES[fid]
    sec = rep(sec, h2[0], h2[1], fid)
    for o, n_ in edits: sec = rep(sec, o, n_, fid)
    if sec.count('</h2><p>') != 1: fail('%s: caption does not follow the h2' % fid)
    if 'Beta (jsdom-tested' in sec: fail('%s: already has a Beta caption' % fid)
    head = 'Beta (jsdom-tested; %s, ‘%s’). Not asserted: pixels, colours, motion; %s ' % (path, title, gaps)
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
    if done == len(ORDER): print('Pass 412: already applied'); return
    if done: fail('partly applied')
    if bad(page) != bad(orig): fail('HTML balance changed')
    if dups(page) - dups(orig): fail('new duplicate ids')
    if len(page.encode()) > 16600000: fail('page 1 too large')
    print(os.path.basename(P1), len(orig.encode()), '->', len(page.encode()))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as fh: fh.write(page)
main()
