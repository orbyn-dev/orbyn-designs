#!/usr/bin/env python3
"""Merge dialog as built, and the pull list at 800, 700, 640 and 580 px (Engineer, issue #1068, deferred items 2 and 4).

Edited (text and the part of the stage that contradicted the code): pr-detail-merge-dialog, pr-detail-merge-menu,
pr-list-narrow-900 (note and the column table), pr-tb-narrow (one sentence), pr-row-actions-hover (one sentence).
New: pr-detail-merge-dialog-auto, -rebase, -busy, -error, pr-list-merge-dialog, pr-list-narrow-800, -700, -640, -580.

Frames come from kit/pr_merge_columns_frames.py. Idempotent: a second run changes nothing. `--out PATH` writes the result to PATH
and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

import pr_merge_columns_frames as F  # noqa: E402

STALE = 'If the head commit changed after the person opened the page'
CREW_NOTE = 'The “Crew run” marker shows only on the device that ran the crew'

DIALOG_LEAD = (
    'The merge dialog as the app draws it (MergeDialog). Its first line says what will happen: “Squash and merge #142 into main.” '
    'On the detail page the merge menu has already chosen the method, so the dialog only names it; from a list row or the side panel the method is a select in the dialog (pr-list-merge-dialog). '
    'Commit message is a multiline field of four rows, filled with the pull request description, and it scrolls when the text is longer. The service takes a message body and no subject, so the forge writes the subject itself (for a squash, the title and the number); the field is the body under it, not a subject line. '
    'Merge when checks pass and Delete the branch are checkboxes. On this page they start from the merge menu’s choices (Delete the branch from the project’s remembered choice; off here); from a list row or the panel, Merge when checks pass starts off. '
    'Remove agent credits is the one switch. It starts off, and the account setting Remove agent credits on merge (Settings › Diffs & pull requests) is applied by the service on top of it, so a merge strips the credits when either is on although this switch reads off. '
    'Cancel has focus when it opens. Merge when checks pass and Delete the branch are also in the merge menu (pr-detail-merge-menu): the dialog starts from the menu’s values and does not write back to it. States: pr-detail-merge-dialog-auto, -rebase, -busy and -error. ')

NEW_DIALOG = [
    ('pr-detail-merge-dialog-auto', 'Detail: merge dialog, merge when checks pass',
     'Merge when checks pass ticked: the button reads Enable auto-merge, and the forge merges once the checks pass. Delete the branch is ticked here too. Nothing else changes.',
     lambda: F.page_with(src, F.dialog(auto=True, delete=True))),
    ('pr-detail-merge-dialog-rebase', 'Detail: merge dialog, rebase',
     'Rebase and merge writes no commit of its own, so the Commit message field is not shown and no body is sent. The first line names the method; the choices and the switch stay.',
     lambda: F.page_with(src, F.dialog('Rebase and merge', body=False), method='Rebase and merge')),
    ('pr-detail-merge-dialog-busy', 'Detail: merge dialog, merging',
     'While the merge is sent the Merge button shows it is busy, Cancel is off, and Escape does nothing, so the dialog cannot be closed or sent twice. The fields keep their values.',
     lambda: F.page_with(src, F.dialog(busy=True))),
    ('pr-detail-merge-dialog-error', 'Detail: merge dialog, it failed',
     'A failed merge keeps the dialog open and says why in red under the choices, in the service’s own words. Nothing is lost: the fields keep their values and Merge can be pressed again. A moved head is not shown here: it replaces the form (pr-detail-merge-stale).',
     lambda: F.page_with(src, F.dialog(error=F.ERROR_TEXT))),
]
LIST_DIALOG = ('pr-list-merge-dialog', 'List: merge dialog from a row',
               'The same dialog from a row’s Merge, or from Merge in the thread’s side panel: the method is a select in the dialog, because no merge menu chose it (it starts as Squash and merge). Merge when checks pass starts off and Delete the branch starts from the project’s remembered choice. '
               'The dialog opens after the app reads the pull request for its description: while that runs it shows “Loading …” with Cancel only, and if the read fails it shows “Couldn’t load details.” with Cancel and Try again. Everything else is as on the detail page. ' + CREW_NOTE + ': the ledger never syncs, so there is no marker and no link on another device (runpage-other-device).',
               lambda: F.list_with(src, F.dialog(select=True)))

COL_NOTE = ('Column widths for the build. The list reads its own width, not the window’s: that is the window minus 56 px of side padding, and minus the sidebar (224 px) from 900 px up, where it is docked; below 900 px the sidebar is a drawer. '
            'Columns go in this order, lowest value first: Updated, Comments, then Checks becomes an icon with Reviewers narrower, then Reviewers. Title and state, the number and author line, and the Checks icon stay longest; Your review stays after Reviewers because it is the one that asks something of the person. '
            'The steps change at list widths 820, 760, 710 and 590 px, which keeps the title at least about 245 px wide. In the app today the steps are at 759, 699, 639 and 579 px and the tracks are 190, 140, 170, 56 and 50 px wide, which leaves the title 64 to 96 px at 700 to 800 px of window: use the tracks in the table. ')
NARROW = [
    ('pr-list-narrow-800', 800, 'wide2', 'List: narrow window (800 px)',
     'At 800 px the sidebar is a drawer, so the list has 744 px. Updated and Comments are gone; Checks keeps its word (132 px), Reviewers 118 px and Your review 130 px, which leaves the title 284 px. ' + COL_NOTE),
    ('pr-list-narrow-700', 700, 'narrow3', 'List: narrow window (700 px)',
     'At 700 px the list has 644 px. Checks is an icon (36 px, its word and the failing job in the tooltip), Reviewers 96 px, Your review 130 px; the title keeps 302 px. This is the same set of columns as at 900 px, where the docked sidebar takes the room the drawer gives back here. ' + COL_NOTE),
    ('pr-list-narrow-640', 640, 'narrow4', 'List: narrow window (640 px)',
     'At 640 px the list has 584 px. Reviewers is gone as well; what stays is the title with its state label and number line, the Checks icon (36 px) and Your review (130 px), and the title has 350 px. The desktop app cannot go below 720 px; 640 and 580 are the web app. ' + COL_NOTE),
    ('pr-list-narrow-580', 580, 'phone', 'List: narrow window (580 px)',
     'Under 600 px the web app uses the phone layout: no column header, 16 px sides, and a row is the PR icon (18 px), the title with its state label, the number line and a 14 px Checks icon. Reviewers, Your review, Comments and Updated are not shown, so a review asked of you is not visible in the list at this width (open question). The toolbar is the phone toolbar (pr-tb-phone). '
     'The phone frames (pr-phone-list) draw a checks line under the title; the app draws only the icon, and the frames stay until that is decided (issue #1068, item 3). ' + COL_NOTE),
]

N900 = ('Columns drop as the list gets narrower, lowest value first: Updated, Comments, then Checks becomes an icon with Reviewers narrower, then Reviewers; the title and its state label always stay. '
        'Shown at 900 px, where the sidebar is docked and the list has 620 px: Updated and Comments are gone, Reviewers (96 px) stays, Checks is an icon. The steps and every width are in the table (pr-list-narrow-800, -700, -640 and -580 draw the others). Below 600 px the web app shows phone rows. ')

changes = []


def edit_sec(out, sid, fn):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out, re.S)
    assert m, sid
    new = fn(m.group(0))
    return out[:m.start()] + new + out[m.end():]


def set_p(sec, fn):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', sec, re.S)
    new = fn(m.group(2))
    return sec[:m.start(2)] + new + sec[m.end(2):]


out = src
n0 = src.count('<section id=')

# ---- the merge dialog (edit)
def dlg(sec):
    def p(t):
        if t.startswith('The merge dialog as the app draws it'):
            return t
        assert t.startswith('Merge asks only for the commit message') and STALE in t, t[:80]
        return DIALOG_LEAD + t[t.index(STALE):]
    sec = set_p(sec, p)
    k = sec.index('<div class="scrim">')
    tail = '</main></div></div></div></section>'
    assert sec.endswith(tail)
    return sec[:k] + F.dialog() + tail
out = edit_sec(out, 'pr-detail-merge-dialog', dlg)

# ---- the merge menu (edit)
MENU_P_NEW = ('The merge menu opens from the method button beside Merge. As the app draws it, the three methods and the two options are plain rows: the chosen method is in full ink, there is no check and no switch, and choosing a row closes the menu. '
              'Squash and merge is the default method. Merge when checks pass and Delete branch after merge are off at first (Delete branch after merge is remembered per project). '
              'Merge stays enabled while checks run only when Merge when checks pass is on; otherwise it is disabled with the tooltip “Checks are still running.” '
              'Both options are also in the merge dialog (pr-detail-merge-dialog), which starts from the menu’s values; open question: whether they belong in both places, and how the menu shows that one is on. ')
def menu(sec):
    def p(t):
        if t.startswith('The merge menu opens from the method button'):
            return t
        assert t.startswith('The project’s merge method is the default.') and CREW_NOTE in t, t[:80]
        return MENU_P_NEW + t[t.index(CREW_NOTE):]
    sec = set_p(sec, p)
    if 'role="menu" aria-label="Merge method"' in sec:
        return sec
    new, n = F.MENU_OLD.subn(lambda m: F.menu_html() + '</main>', sec)
    assert n == 1
    return new
out = edit_sec(out, 'pr-detail-merge-menu', menu)

# ---- the list-row sentence, the toolbar sentence
def rowact(sec):
    def p(t):
        if 'pr-list-merge-dialog' in t:
            return t
        a = 'it opens the same merge dialog as the detail page'
        assert a in t
        return t.replace(a, 'it opens the merge dialog, with the method as a select (pr-list-merge-dialog)')
    return set_p(sec, p)
out = edit_sec(out, 'pr-row-actions-hover', rowact)


def tbn(sec):
    def p(t):
        if '(800, 700, 640, 580 px)' in t:
            return t
        a = 'At this width the columns drop: Updated, then Comments, then Reviewers, and Checks becomes an icon (see List: narrow window).'
        assert a in t
        return t.replace(a, 'At this width Updated and Comments are gone and Checks is an icon; the steps are in List: narrow window (800, 700, 640, 580 px).')
    return set_p(sec, p)
out = edit_sec(out, 'pr-tb-narrow', tbn)


# ---- 900: note and table
def n900(sec):
    def p(t):
        if t.startswith('Columns drop as the list gets narrower'):
            return t
        assert t.startswith('Below about 1000 px the columns drop') and CREW_NOTE in t, t[:80]
        return N900 + t[t.index(CREW_NOTE):]
    sec = set_p(sec, p)
    if 'class="bptbl"' in sec:
        return sec
    tail = '</div></section>'
    assert sec.endswith(tail)
    return sec[:-len(tail)] + F.ladder_table('Checks icon, Reviewers 96') + tail
out = edit_sec(out, 'pr-list-narrow-900', n900)

# ---- new frames
NEW = []
PLACE = [('pr-detail-merge-dialog', [d[0] for d in NEW_DIALOG]),
         ('pr-row-actions-hover', [LIST_DIALOG[0]]),
         ('pr-list-narrow-900', [n[0] for n in NARROW])]
frames = {d[0]: d for d in NEW_DIALOG}
frames[LIST_DIALOG[0]] = LIST_DIALOG
for sid, width, step, title, desc in NARROW:
    frames[sid] = (sid, title, desc + (CREW_NOTE + ': the ledger never syncs, so there is no marker and no link on another device (runpage-other-device).'),
                   (lambda w=width, st=step: F.narrow_frame(src, w, st)))
NEW = [i for _, ids in PLACE for i in ids]
assert len(NEW) == 9 and len(set(NEW)) == 9
added = 0
for anchor, ids in PLACE:
    prev = anchor
    for sid in ids:
        _, title, desc, body = frames[sid]
        stage = body()
        s = '<section id="%s"><h2>%s</h2><p>%s</p>%s</section>' % (sid, title, desc, stage)
        assert s.count('<section') == 1 and s.count('<div') == s.count('</div>'), (sid, s.count('<div'), s.count('</div>'))
        pat = re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)
        if pat.search(out):
            assert len(pat.findall(out)) == 1
            out = pat.sub(lambda m: s, out, count=1)
            tp = re.compile(r'<a href="#%s">[^<]*</a>' % re.escape(sid))
            assert len(tp.findall(out)) == 1, sid
            out = tp.sub(lambda m: '<a href="#%s">%s</a>' % (sid, title), out, count=1)
        else:
            m = re.search(r'<section id="%s">.*?</section>' % re.escape(prev), out, re.S)
            assert m, prev
            out = out[:m.end()] + s + out[m.end():]
            tp = re.compile(r'(<a href="#%s">[^<]*</a>)' % re.escape(prev))
            assert len(tp.findall(out)) == 1, prev
            out = tp.sub(lambda m: m.group(1) + '<a href="#%s">%s</a>' % (sid, title), out, count=1)
            added += 1
        prev = sid
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert n0 == out.count('<section id=') - added
if added:
    assert n == n0, (n, n0)
    out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + added), 1)
for sid in NEW:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), out)) == 1, sid
    assert len(re.findall(r'<a href="#%s">' % re.escape(sid), out)) == 1, sid
if out == src:
    print('PR merge columns frames already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens, %d new' % (OUT, n0, n0 + added, added))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d new, %d -> %d screens' % (added, n0, n0 + added))
