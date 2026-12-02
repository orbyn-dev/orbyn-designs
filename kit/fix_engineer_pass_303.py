#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 303: tracker rows on the Issues list (app pull request #2298, TrackerRows.test.tsx; app origin/main e5f0fb883).

Edits ONLY artifacts/engineer-designs.html, four sections:
  issues-gitlab-list, issues-forgejo-list, issues-azure-list  Planned -> Beta (label, the header chip, the TOC link, caption start, pin);
  issues-linear-list-narrow                                   stays Planned: the caption now says exactly what differs from the build
                                                              (the build hides the labels column under 760 px and draws the key in the line
                                                              under the title) and the state words the test does assert; pin.
The stage text is not changed: every state and row string it draws is the one the build draws (stateWord, ownStateName, IssueRows.tsx).
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; a second run prints "already applied";
a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 303 (app origin/main e5f0fb883).'
TR = 'TrackerRows.test.tsx'
J = 'nothing in a browser. '
SORT = 'The Sort control stays Planned (this test does not touch it). '
OLD_STATE = 'the tracker’s own state name after it is Planned: the app shows Open or Closed only'
NEW_STATE = 'the tracker’s own state name follows the word only when it says more'
OLD_WEB = ('The web draws every tracker’s rows and page with the same code, but no web test draws a %s row or page '
           '(the only web tests that draw another tracker’s list or detail use Linear), so this frame stays Planned. ')

# id -> (flip, old caption start, new caption start, [(old, new)] replacements inside the section)
F = {
    'issues-gitlab-list': (True, [
        ('Planned. ', 'Beta (jsdom-tested; app pull request #2298, ' + TR + ': ‘draws GitLab rows: the key and tracker, who opened it, up to three labels, the word Open and the assignee’). '
                      'Nothing was run against a real GitLab and ' + J),
        (OLD_WEB % 'GitLab',
         'The web draws every tracker’s rows with the same code (IssueRows.tsx). The test asserts “#31 · GitLab · opened by riley”, three labels on a row given four, '
         'the word “Open” with no tracker state name after it, and the assignee by its title (mika). Not asserted: the Closed word and “closed N days ago” '
         '(the test’s closed issue is filtered out by the default Open view, and the All view is not opened), the avatar initials, the age and the column header. '
         'A second test, ‘opens a GitLab issue’s page: the key, tracker and scope’, covers the issue page, not this list. ' + SORT),
        (OLD_STATE, NEW_STATE)]),
    'issues-forgejo-list': (True, [
        ('Planned. ', 'Beta (jsdom-tested; app pull request #2298, ' + TR + ': ‘draws Forgejo rows with the Open word only’). '
                      'Nothing was run against a real Forgejo and ' + J),
        (OLD_WEB % 'Forgejo',
         'The web draws every tracker’s rows with the same code (IssueRows.tsx). The test asserts “#7 · Forgejo · opened by riley” and that no tracker state name is drawn '
         '(no .iss-state-name element); it does not assert the word “Open” itself (the GitLab test does, on the same row code). Not asserted: labels, the assignee, the Closed word '
         'and “closed N days ago”, the age. ' + SORT),
        (OLD_STATE, NEW_STATE)]),
    'issues-azure-list': (True, [
        ('Planned. ', 'Beta (jsdom-tested; app pull request #2298, ' + TR + ': ‘draws Azure DevOps rows with the tracker\'s own state name after the word’). '
                      'Nothing was run against a real Azure DevOps and ' + J),
        (OLD_WEB % 'Azure DevOps',
         'The web draws every tracker’s rows with the same code (IssueRows.tsx). The test asserts “1042 · Azure DevOps · opened by riley” (the key as its mock gives it; the service '
         'gives “#id”, azure.rs, as the stage draws) and the state cell “Open · Active”. A second test, ‘a closed issue says Closed and the tracker\'s own name for how it closed’, '
         'asserts “Closed · Resolved” on an Azure DevOps row. Not asserted: “Open · New”, the label, the assignee, “closed N days ago”, the age. ' + SORT),
        (OLD_STATE, 'the tracker’s own state name follows the word when it says more, as “Open · Active” and “Closed · Resolved” do')]),
    'issues-linear-list-narrow': (False, [
        ('but no test draws Linear’s rows on a phone and the state name after the word is Planned, so this frame stays Planned.',
         'and app pull request #2298 (' + TR + ': ‘draws Linear rows on a phone: the state word, Linear\'s own state name and the label’) asserts “ORB-87 · Linear · opened by riley”, '
         'the state cell “Open · In Progress” and the label “design” in jsdom, which loads no CSS; but the stage differs from the build, which draws the key in the line under the title '
         '(“ORB-87 · Linear · opened by riley”) and hides the labels column under 760 px (issues.css), whereas the stage draws the key before the title, “Linear · opened by riley” under it '
         'and a label pill beside the state, so this frame stays Planned.'),
        ('the state (the word and, after it, Linear’s own state name: Planned) and the first label and the age.',
         'the state (the word and, after it, Linear’s own state name) and the age; the build shows no label on a phone, the stage draws the first label.')]),
}


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
PC = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


class Bal(HTMLParser):
    V = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st, self.bad = [], []

    def handle_starttag(self, t, a):
        if t not in self.V: self.st.append(t)

    def handle_endtag(self, t):
        if t in self.V: return
        if self.st and self.st[-1] == t: self.st.pop()
        else: self.bad.append(t)


def bad(text):
    b = Bal(); b.feed(text)
    return len(b.bad) + len(b.st)


def dups(text):
    ids = re.findall(r'\sid="([^"]+)"', text)
    return {i for i in ids if ids.count(i) > 1}


def fail(msg):
    print('Pass 303: ' + msg); sys.exit(1)


def once(sec, a, b, i):
    if sec.count(a) != 1: fail('%s: %r expected once, found %d' % (i, a[:70], sec.count(a)))
    return sec.replace(a, b)


def main():
    page = rd(P1)
    spans = {}
    for i in F:
        m = re.search(r'<section id="%s">.*?</section>' % i, page, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    if all(PIN in spans[i].group(0) for i in F):
        print('Pass 303: already applied (engineer-designs.html %d bytes)' % len(page.encode('utf-8'))); return
    out = page
    for i in sorted(F, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        flip, edits = F[i]
        cm = re.search(r'</h2>\s*<p>', sec)
        if not cm: fail(i + ': caption paragraph')
        pe = sec.find('</p>', cm.end())
        cap = sec[cm.end():pe]
        for a, b in edits:
            if a == 'Planned. ':
                if not cap.startswith(a): fail(i + ': caption does not start with Planned.')
                cap = b + cap[len(a):]
                continue
            if cap.count(a) != 1: fail('%s: %r expected once in the caption, found %d' % (i, a[:70], cap.count(a)))
            cap = cap.replace(a, b)
        sec = sec[:cm.end()] + cap + ' ' + PIN + sec[pe:]
        if flip:
            sec = once(sec, '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>', i)
            sec = once(sec, '<span class="sub"><span class="st planned"><i class="sd"></i>Planned</span></span>',
                       '<span class="sub"><span class="st beta"><i class="sd"></i>Beta</span></span>', i)
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    for i, (flip, _) in F.items():
        if flip:
            out, n = re.subn(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', out)
            if n != 1: fail('%s: TOC link with (Planned) expected once, found %d' % (i, n))
    if bad(out) != bad(page): fail('HTML balance changed')
    if dups(out) - dups(page): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('engineer-designs-2.html %d, crew-designs.html %d (unchanged)' % (len(rd(P2).encode()), len(rd(PC).encode())))
    print('engineer-designs.html %d -> %d' % (len(page.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
