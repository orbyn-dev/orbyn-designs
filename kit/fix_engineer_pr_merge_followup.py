#!/usr/bin/env python3
"""Merge menu and dialog share one state, the credits switch follows the account setting, Review asked on phone-width rows (Engineer, follow-up to #393).

Edited: pr-detail-merge-dialog (note), pr-detail-merge-menu (checked marks), pr-phone-list (Review asked), pr-list-narrow-900/-800/-700/-640/-580 (width table notes; 580 draws cards with a checks line).
New: pr-detail-merge-dialog-credits-readonly, pr-detail-merge-dialog-credits-readonly-on.
Builds on kit/pr_merge_columns_frames.py. Idempotent. `--out PATH` writes to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

import pr_merge_columns_frames as F  # noqa: E402

CREW_NOTE = 'The “Crew run” marker shows only on the device that ran the crew'
ic = F.ic
ASKED = '<span class="pillx amber" style="margin-left:6px;height:18px;font-size:11px">Review asked</span>'

# ---------------------------------------------------------------- credits switch
SW = '<span class="tgl" role="switch" aria-checked="false" aria-label="Remove agent credits" aria-describedby="merge-strip-hint"></span>'
HINT = '<p id="merge-strip-hint" style="font-size:12px;margin-top:-6px">Strips agent credit lines from the commit message.</p>'


def dialog_readonly(on):
    d = F.dialog()
    assert d.count(SW) == 1 and d.count(HINT) == 1
    sw = ('<span class="tgl%s" role="switch" aria-checked="%s" aria-disabled="true" aria-readonly="true" aria-label="Remove agent credits" aria-describedby="merge-strip-hint" style="opacity:.55"></span>'
          % (' on' if on else '', 'true' if on else 'false'))
    d = d.replace(SW, sw)
    return d.replace(HINT, '<p id="merge-strip-hint" style="font-size:12px;margin-top:-6px">Follows your account setting. %s</p>'
                     % ('Credit lines are stripped from this merge.' if on else 'Credit lines stay in this merge.'))


# ---------------------------------------------------------------- menu with checked marks
def menu_html(auto=True, delete=True):
    chk = lambda on: ('<span style="margin-left:auto;display:inline-flex">%s</span>' % ic('check2')) if on else ''
    return ('<div class="menu" role="menu" aria-label="Merge method" style="right:96px;top:412px;width:250px"><div class="mh2">Merge method</div>'
            '<div class="mi" role="menuitem" aria-current="true" style="color:var(--t1)">Squash and merge</div>'
            '<div class="mi" role="menuitem">Create a merge commit</div><div class="mi" role="menuitem">Rebase and merge</div><div class="msep"></div>'
            '<div class="mi" role="menuitemcheckbox" aria-checked="%s" style="%s">%s Merge when checks pass%s</div>'
            '<div class="mi" role="menuitemcheckbox" aria-checked="%s" style="%s">%s Delete branch after merge%s</div></div>'
            % (str(auto).lower(), 'color:var(--t1)' if auto else '', ic('clock'), chk(auto),
               str(delete).lower(), 'color:var(--t1)' if delete else '', ic('trash'), chk(delete)))


MENU_RE = re.compile(r'<div class="menu"[^>]*style="right:96px;top:412px;width:250px">.*?</div></div></main>', re.S)

# ---------------------------------------------------------------- phone-width rows (cards, checks line, Review asked)
def phone_rows():
    out = '<div class="tbl" role="list">'
    for title, meta, state, _a, ck, _rv, your, muted in F.ROWS:
        line = {'pass': '<span class="res">%s Passing</span>' % ic('check'),
                'fail': '<span class="res red">%s Failing · e2e (macOS)</span>' % ic('x'),
                'run': '<span class="res blue"><i class="spin" aria-label="Working"></i>Running · 2 of 4</span>',
                'none': '<span class="t3">No checks</span>'}[ck]
        if _rv == 'changes':
            line += ' <span class="pillx" style="margin-left:6px;height:18px;font-size:11px">Changes requested</span>'
        if your:
            line += ASKED
        out += ('<div role="listitem" style="display:flex;flex-direction:column;gap:3px;padding:12px 0;border-top:%s">%s<div style="display:flex;align-items:center;flex-wrap:wrap">%s</div></div>'
                % ('0' if not out.endswith('role="list">') else '0', F._title(title, meta, state, muted), line)) if out.endswith('role="list">') else ('<div role="listitem" style="display:flex;flex-direction:column;gap:3px;padding:12px 0;border-top:1px solid var(--line)">%s<div style="display:flex;align-items:center;flex-wrap:wrap">%s</div></div>' % (F._title(title, meta, state, muted), line))
    return out + '</div>'


FOOT = ('<p style="margin:10px 0 0;padding:0 12px;font-size:12px;color:var(--t3)">Your review is the last column to go. Where it is hidden (a window under 600 px) a Review asked marker on the last line of the row stands in for it; at 640 px it is still a column, so the row carries no marker there.</p>')
_old_ladder = F.ladder_table
F.LADDER[-1] = ('Phone list', 'under 600 window', 'none', 'under 600', 'Cards, no columns: title · number line · checks line · Review asked', 'whole row')


def ladder(current):
    t = _old_ladder(current)
    assert t.endswith('</div></div>')
    return t[:-len('</div>')] + FOOT + '</div>'


F.ladder_table = ladder
F.phone_rows = phone_rows

COL_NOTE = ('Column widths for the build. The list reads its own width, not the window’s: that is the window minus 56 px of side padding, and minus the sidebar (224 px) from 900 px up, where it is docked; below 900 px the sidebar is a drawer. '
            'Columns go in this order, lowest value first: Updated, Comments, then Checks becomes an icon with Reviewers narrower, then Reviewers. Title and state, the number and author line, and the Checks icon stay longest; Your review stays after Reviewers because it is the one that asks something of the person, and under 600 px a Review asked marker on the row takes its place. '
            'The steps change at list widths 820, 760, 710 and 590 px, which keeps the title at least about 245 px wide. In the app today the steps are at 759, 699, 639 and 579 px and the tracks are 190, 140, 170, 56 and 50 px wide, which leaves the title 64 to 96 px at 700 to 800 px of window: use the tracks in the table. ')
CREW = CREW_NOTE + ': the ledger never syncs, so there is no marker and no link on another device (runpage-other-device).'
NARROW = [
    ('pr-list-narrow-800', 800, 'wide2', 'List: narrow window (800 px)',
     'At 800 px the sidebar is a drawer, so the list has 744 px. Updated and Comments are gone; Checks keeps its word (132 px), Reviewers 118 px and Your review 130 px, which leaves the title 284 px. '),
    ('pr-list-narrow-700', 700, 'narrow3', 'List: narrow window (700 px)',
     'At 700 px the list has 644 px. Checks is an icon (36 px, its word and the failing job in the tooltip), Reviewers 96 px, Your review 130 px; the title keeps 302 px. This is the same set of columns as at 900 px, where the docked sidebar takes the room the drawer gives back here. '),
    ('pr-list-narrow-640', 640, 'narrow4', 'List: narrow window (640 px)',
     'At 640 px the list has 584 px. Reviewers is gone as well; what stays is the title with its state label and number line, the Checks icon (36 px) and Your review (130 px), and the title has 350 px. Your review is still a column here, so a review asked of you reads as “Review requested” in it and the row carries no Review asked marker; the marker starts where the column goes (580 px). The desktop app cannot go below 720 px; 640 and 580 are the web app. '),
    ('pr-list-narrow-580', 580, 'phone', 'List: narrow window (580 px)',
     'Under 600 px the web app uses the phone list: no column header, 16 px sides, and a row is a card like the phone frames (pr-phone-list): the title with its state label, the number line, then the checks line (a word with its colour, not an icon). Reviewers, Your review, Comments and Updated are not columns. A review asked of you stays visible as a small amber Review asked marker at the end of the checks line, after Changes requested when that shows too; it appears only when the review is asked of the person, as Your review does. The toolbar is the phone toolbar (pr-tb-phone). '),
]

DIALOG_OLD1 = ('Remove agent credits is the one switch. It starts off, and the account setting Remove agent credits on merge (Settings › Diffs & pull requests) is applied by the service on top of it, so a merge strips the credits when either is on although this switch reads off. ')
DIALOG_NEW1 = ('Remove agent credits is the one switch. It starts from the account setting Remove agent credits on merge (Settings › Diffs & pull requests) and decides for that merge: off keeps the credits, on strips them. Until the service obeys the value sent with each merge the switch is read-only and says Follows your account setting (pr-detail-merge-dialog-credits-readonly and -readonly-on). ')
DIALOG_OLD2 = 'the dialog starts from the menu’s values and does not write back to it.'
DIALOG_NEW2 = 'the two share one state: ticking one shows it ticked in the other, and the menu draws it as a check.'
MENU_LEAD = ('The merge menu opens from the method button beside Merge. The three methods and the two options are rows: the chosen method is in full ink, and Merge when checks pass and Delete branch after merge show a check when on, as drawn here (both on). Choosing a row closes the menu. '
             'Squash and merge is the default method. Both options are off at first (Delete branch after merge is remembered per project). '
             'Merge stays enabled while checks run only when Merge when checks pass is on; otherwise it is disabled with the tooltip “Checks are still running.” '
             'The same two options are in the merge dialog (pr-detail-merge-dialog) and share one state with the menu: ticking one shows it ticked in the other. ')


def edit_sec(out, sid, fn):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out, re.S)
    assert m, sid
    return out[:m.start()] + fn(m.group(0)) + out[m.end():]


def set_p(sec, fn):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', sec, re.S)
    return sec[:m.start(2)] + fn(m.group(2)) + sec[m.end(2):]


out = src
n0 = src.count('<section id=')

def dlg(sec):
    def p(t):
        if DIALOG_NEW1 in t:
            return t
        assert DIALOG_OLD1 in t and DIALOG_OLD2 in t
        return t.replace(DIALOG_OLD1, DIALOG_NEW1).replace(DIALOG_OLD2, DIALOG_NEW2)
    return set_p(sec, p)
out = edit_sec(out, 'pr-detail-merge-dialog', dlg)


def menu(sec):
    def p(t):
        if t.startswith('The merge menu opens from the method button') and 'share one state' in t:
            return t
        assert CREW_NOTE in t
        return MENU_LEAD + t[t.index(CREW_NOTE):]
    sec = set_p(sec, p)
    new, n = MENU_RE.subn(lambda m: menu_html() + '</main>', sec)
    assert n == 1
    return new
out = edit_sec(out, 'pr-detail-merge-menu', menu)


def phone(sec):
    if 'Review asked' in sec:
        return sec
    rx = re.compile(r'(<span class="res red">(?:(?!</span>).)*?Failing · e2e</span>) (<span class="pillx" style="margin-left:6px">Changes requested</span>)', re.S)
    assert len(rx.findall(sec)) == 1
    sec = rx.sub(lambda m: '<div style="display:flex;align-items:center;flex-wrap:wrap">' + m.group(1) + m.group(2) + ASKED + '</div>', sec)
    return set_p(sec, lambda t: t + ' A review asked of you shows as a small amber Review asked marker at the end of the checks line, in place of the Your review column that this width hides.')
out = edit_sec(out, 'pr-phone-list', phone)


def n900(sec):
    a = sec.index('<div style="max-width:1100px;margin-top:18px;')
    tail = '</div></section>'
    assert sec.endswith(tail)
    return sec[:a] + ladder('Checks icon, Reviewers 96') + tail
out = edit_sec(out, 'pr-list-narrow-900', n900)

NEWD = [('pr-detail-merge-dialog-credits-readonly', 'Detail: merge dialog, credits follow the setting (off)',
         'Until the service obeys the credits value sent with each merge, the Remove agent credits switch is read-only: drawn dimmed, it cannot be moved, and the line under it says Follows your account setting. Here the account setting is off, so the switch is off and the credit lines stay in the commit message. Everything else is as in pr-detail-merge-dialog.',
         lambda: F.page_with(src, dialog_readonly(False))),
        ('pr-detail-merge-dialog-credits-readonly-on', 'Detail: merge dialog, credits follow the setting (on)',
         'The same read-only switch when the account setting Remove agent credits on merge is on: the switch reads on, cannot be moved, and the line says the credit lines are stripped from this merge.',
         lambda: F.page_with(src, dialog_readonly(True)))]
frames = {d[0]: d for d in NEWD}
for sid, width, step, title, desc in NARROW:
    frames[sid] = (sid, title, desc + COL_NOTE + CREW, (lambda w=width, st=step: F.narrow_frame(src, w, st)))
PLACE = [('pr-detail-merge-dialog-error', [d[0] for d in NEWD]), ('pr-list-narrow-900', [n[0] for n in NARROW])]
NEW = [i for _, ids in PLACE for i in ids]
added = 0
for anchor, ids in PLACE:
    prev = anchor
    for sid in ids:
        _, title, desc, body = frames[sid]
        s = '<section id="%s"><h2>%s</h2><p>%s</p>%s</section>' % (sid, title, desc, body())
        assert s.count('<div') == s.count('</div>'), sid
        pat = re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)
        if pat.search(out):
            out = pat.sub(lambda m: s, out, count=1)
        else:
            m = re.search(r'<section id="%s">.*?</section>' % re.escape(prev), out, re.S)
            out = out[:m.end()] + s + out[m.end():]
            tp = re.compile(r'(<a href="#%s">[^<]*</a>)' % re.escape(prev))
            assert len(tp.findall(out)) == 1, prev
            out = tp.sub(lambda m: m.group(1) + '<a href="#%s">%s</a>' % (sid, title), out, count=1)
            added += 1
        prev = sid
if added:
    n = int(re.search(r'(\d+) screens, each drawn', out).group(1))
    out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + added), 1)
for sid in NEW:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), out)) == 1, sid
    assert len(re.findall(r'<a href="#%s">' % re.escape(sid), out)) == 1, sid
if out == src:
    print('already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d new' % (OUT, added))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d new, %d -> %d screens' % (added, n0, n0 + added))
