#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 308: the tracker menu and the Filters popover redrawn to what the built web draws, flipped Planned -> Beta (app PR #910).

Edits ONLY the sections t3gap-issues-list-tracker-menu and t3gap-issues-list-filters in artifacts/engineer-designs.html.
Built (web/src/features/issues/IssuesToolbar.tsx, issues.css): TrackerGroup (popover 320 px, aria-label Tracker): All trackers + "N connected", one row per
tracker (badge, name, "scope · Connected" or "Not connected", check mark, a small Connect button when not connected), foot "Manage trackers in Settings".
FilterPanel (popover 280 px, aria-label Filters): State radios, Labels checkboxes with a quiet count (or "No labels in this list"), Assignee radios, foot Clear (quiet) + Apply;
nothing applies until Apply. --out-page1/--out-page2/--out-crew working copies; --dry-run; second run "already applied"; a missing exact string exits 1 and writes nothing.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 308 (app origin/main e5f0fb883).'
ID_T, ID_F = 't3gap-issues-list-tracker-menu', 't3gap-issues-list-filters'
BETA = '<span class="sbb-label">Beta</span>'
PLANNED = '<span class="sbb-label">Planned</span>'

CAP_T = ('Beta (jsdom-tested; app pull request #910, IssuesPage.test.tsx: ‘scopes the list to one tracker from the picker and says which are not connected’). '
         'Nothing was run in a browser. The test asserts “3 connected”, “orbyn-dev/orbyn-engineering · Connected”, two Connect buttons and that picking Linear narrows the list to its rows; '
         'it does not assert the badges, the check mark, the width or the foot link, so those follow the code (IssuesToolbar.tsx, issues.css). '
         'The menu is 320 px wide: All trackers with “N connected”, then one row per tracker (GitHub, GitLab, Forgejo, Azure DevOps, Linear) with its badge, its scope and Connected or Not connected, '
         'a check mark on the one chosen and a small Connect button on a tracker that is not connected, and last “Manage trackers in Settings”. '
         'Picking a row applies at once and closes the menu; Connect and the foot link open Settings › Source control. '
         'The frame draws the badges GH, GL, FJ, AZ and LN; the build draws the first two letters of the name today (GI for both GitHub and GitLab) until the change asked of Engineering 1 merges. '
         'A tracker that cannot be read is not a menu state: it shows as a strip above the list. '
         'Fields and behaviour follow T3 Code at 9168ca73d (function only); every name, number and label in the frame is a sample. '
         'Sections per tracker and the comment count are not for the beta (Lead ruling, pass 305). See issues-list-built. '
         'Real run by Eng 4 (issues-paging.spec.ts: Chromium against the real service, a GitLab stand-in with 130 issues and a stand-in gh; screenshots output/frame-evidence/, named by frame id, in the app workspace). '
         'Pass 302 (app origin/main d237f2b0a). Pass 305 (app origin/main e5f0fb883). ' + PIN)
CAP_F = ('Beta (jsdom-tested; app pull request #910, IssuesPage.test.tsx: ‘filters by label and assignee from the panel, and offers only state, labels and assignee’). '
         'Nothing was run in a browser. The test asserts that the dialog Filters holds three groups in the order State, Labels, Assignee, ticks the checkbox “bug” and the radio “Unassigned”, presses Apply, '
         'and then sees one row, the button “Filters · 2” and the chip “Remove Unassigned”; it does not assert the Clear button, the quiet counts, “No labels in this list”, the width or that nothing applies before Apply, so those follow the code (IssuesToolbar.tsx, issues.css). '
         'The popover is 280 px wide: State (radios Open, Closed, All), Labels (a checkbox for each label in the list with its count in quiet text, or “No labels in this list”), Assignee (radios Anyone, Assigned to me, Unassigned), '
         'then Clear (quiet) and Apply (primary). Nothing applies until Apply: the choices are a draft held in the popover. Clear empties the draft’s state, labels and assignee and keeps the tracker, the search text and the sort; it too waits for Apply. '
         'The tracker group appears in this panel only in the phone sheet. Filters are the ones every tracker has: state, label and assignee, with the search box beside them. There is no filter that only one tracker can honour. '
         'Fields and behaviour follow T3 Code at 9168ca73d (function only); every name, number and label in the frame is a sample. '
         'Sections per tracker and the comment count are not for the beta (Lead ruling, pass 305). See issues-list-built. Pass 305 (app origin/main e5f0fb883). ' + PIN)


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
    print('Pass 308: ' + msg); sys.exit(1)


CHECK = '<svg class="ic sm" aria-hidden="true" style="margin-left:auto;flex:none"><use href="#i-check2"/></svg>'
PL = 'background:var(--sel);color:var(--t1);min-width:22px;justify-content:center;flex:none'
QUIET = 'margin-left:auto;font-size:12px;color:var(--t2)'


def pick(badge, name, sub, on, connect):
    return ('<div class="mi" style="height:38px;gap:8px"><span class="pl" aria-hidden="true" style="' + PL + '">' + badge + '</span>'
            '<span style="display:flex;flex-direction:column;line-height:1.25;min-width:0;flex:1"><span style="color:var(--t1)">' + name + '</span>'
            '<small class="t3" style="font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + sub + '</small></span>'
            + (CHECK if on else '') + ('<span class="ghost sm" role="button">Connect</span>' if connect else '') + '</div>')


def tracker_menu():
    rows = [('GH', 'GitHub', 'orbyn-dev/orbyn-engineering · Connected', True, False),
            ('GL', 'GitLab', 'Not connected', False, True),
            ('FJ', 'Forgejo', 'orbyn/orbyn · Connected', False, False),
            ('AZ', 'Azure DevOps', 'Not connected', False, True),
            ('LN', 'Linear', 'Orbyn team · Connected', False, False)]
    return ('<div class="menu" role="dialog" aria-label="Tracker" style="right:40px;top:132px;width:320px">'
            + pick('All', 'All trackers', '3 connected', False, False) + ''.join(pick(*r) for r in rows)
            + '<div style="height:1px;background:var(--line);margin:3px 0"></div>'
            '<div class="mi" style="height:30px;color:var(--t2);font-size:12px">Manage trackers in Settings</div></div>')


def box(on):
    if on:
        return ('<span style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;background:var(--t1);color:var(--main)">'
                '<svg class="ic sm" aria-hidden="true" style="width:12px;height:12px"><use href="#i-check2"/></svg></span>')
    return '<span style="width:16px;height:16px;border-radius:5px;flex:none;box-shadow:inset 0 0 0 1px var(--line2)"></span>'


def radio(on):
    if on:
        return ('<span style="width:16px;height:16px;border-radius:50%;flex:none;display:grid;place-items:center;box-shadow:inset 0 0 0 1px var(--t1)">'
                '<span style="width:8px;height:8px;border-radius:50%;background:var(--t1)"></span></span>')
    return '<span style="width:16px;height:16px;border-radius:50%;flex:none;box-shadow:inset 0 0 0 1px var(--line2)"></span>'


def opt(ctl, word, count=None):
    return ('<div class="mi" style="gap:9px;height:28px">' + ctl + word
            + ('<span style="' + QUIET + '">' + count + '</span>' if count is not None else '') + '</div>')


def filters_menu():
    state = [('Open', True), ('Closed', False), ('All', False)]
    labels = [('bug', True, '2'), ('auth', False, '1'), ('design', False, '1')]
    assignee = [('Anyone', False), ('Assigned to me', False), ('Unassigned', True)]
    return ('<div class="menu" role="dialog" aria-label="Filters" style="right:128px;top:132px;width:280px">'
            '<div class="grp" style="padding:6px 9px 3px">State</div>' + ''.join(opt(radio(on), w) for w, on in state)
            + '<div class="grp" style="padding:8px 9px 3px">Labels</div>' + ''.join(opt(box(on), w, c) for w, on, c in labels)
            + '<div class="grp" style="padding:8px 9px 3px">Assignee</div>' + ''.join(opt(radio(on), w) for w, on in assignee)
            + '<div style="height:1px;background:var(--line);margin:3px 0"></div>'
            '<div style="display:flex;justify-content:flex-end;gap:6px;padding:4px 4px 2px"><span class="ghost sm" role="button">Clear</span>'
            '<span class="btn sm" role="button">Apply</span></div></div>')


def edit(page, sid, cap, menu):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), page, re.S)
    if not m: fail('missing section ' + sid)
    sec = m.group(0)
    if PIN in sec: return None
    if sec.count(PLANNED) != 1: fail('Planned label expected once in ' + sid)
    sec = sec.replace(PLANNED, BETA)
    sec = re.sub(r'(</h2>)', r'\1', sec, count=1)
    sec = re.sub(r'(<h2>[^<]*?) \(Planned\)(<span)', r'\1\2', sec, count=1)
    cm = re.search(r'(</h2>\s*<p[^>]*>)(.*?)(</p>)', sec, re.S)
    if not cm: fail('caption paragraph in ' + sid)
    sec = sec[:cm.start(2)] + cap + sec[cm.end(2):]
    if sec.count('<div class="menu"') != 1: fail('expected one menu in ' + sid)
    a = sec.index('<div class="menu"')
    e = sec.index('</main>', a)
    sec = sec[:a] + menu + sec[e:]
    return page[:m.start()] + sec + page[m.end():]


def main():
    page = rd(P1)
    out = page
    done = 0
    for sid, cap, menu in ((ID_T, CAP_T, tracker_menu()), (ID_F, CAP_F, filters_menu())):
        r = edit(out, sid, cap, menu)
        if r is not None:
            out = r; done += 1
        out = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(sid), r'\1\2', out)
    if done == 0:
        print('Pass 308: already applied (engineer-designs.html %d bytes)' % len(page.encode('utf-8'))); return
    if bad(out) != bad(page): fail('HTML balance changed')
    if dups(out) - dups(page): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('engineer-designs-2.html %d, crew-designs.html %d (unchanged)' % (len(rd(P2).encode()), len(rd(PC).encode())))
    print('engineer-designs.html %d -> %d' % (len(page.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
