#!/usr/bin/env python3
"""Frames that follow what shipped on 2026-11-22 in the app (Engineer page): Code Mode approval "Open the run" (app #1071, #1075), per-repo pull request
actions, Remove from thread and the live merge credits switch (#1095, #1096), and the library run confirm sheet (#1066). Read against app origin/main 6dab5a33.

Changed in place (ids stay): codemode-approval, -approval-script, -approval-several, -approval-expired, -approval-narrow, -approval-script-narrow, codemode-paused,
codemode-paused-narrow (Open the run link, Beta); t3gap-repos-thread-popover, -thread-git-menu (text), -git-menu-pr, -merge-dialog, -merge-busy, -merge-error, -merge-done (text),
-review-dialog, -review-busy, -review-error, -review-done (text), -git-phone, -phone (first phone); pr-detail-merge-dialog, -auto, -rebase, -busy, -error, pr-list-merge-dialog (credits line),
pr-detail-merge-dialog-credits-readonly and -readonly-on (the switch is live).
New (ids shipped-*): codemode-open-run-landed, -missing, -missing-narrow; shipped-repos-remove-confirm, -busy, -error-changes, -error-run, -phone;
shipped-merge-credits-chosen-on, -chosen-off, -unknown; shipped-workflow-run-confirm-source, -env, -env-many, -cancel, -unreadable, -phone.
Idempotent. `--out PATH` writes to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

import pr_merge_columns_frames as F  # noqa: E402

ic = F.ic
BETA = '<span class="sbb-label">Beta</span>'
CSS_MARK = '/* shipped coverage (2026-11-22)'
CSS = CSS_MARK + ': Open the run link, repository popover rows, run confirm lists. New classes only. */\n' + '''
.sc-openrun{color:var(--t1);font-size:12px;text-decoration:underline;text-underline-offset:2px}
.sc-opennote{color:var(--t2);font-size:11.5px}
.sc-focus{outline:2px solid var(--t1);outline-offset:2px;border-radius:8px}
.sc-pop{display:flex;flex-direction:column;gap:6px;padding:10px 12px}
.sc-pop .sc-head{font-size:12px;color:var(--t3)}
.sc-task{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:4px 8px;align-items:center;padding:6px 0 8px}
.sc-task .sc-hint{grid-column:1/-1}
.sc-task .sc-l{font-size:12px;color:var(--t3)}
.sc-path{font-family:var(--mono);font-size:11.5px;color:var(--t2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.sc-hint,.dlg p.sc-hint{font-size:12px;color:var(--t3);margin:0}
.sc-hint code{font-family:var(--mono);font-size:11.5px;color:var(--t2)}
.sc-rows{list-style:none;margin:0;padding:0}
.sc-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:center;padding:6px 0;border-top:1px solid var(--line)}
.sc-row .sc-name{font-weight:500;color:var(--t1);overflow-wrap:anywhere}
.sc-row .sc-counts{font-size:12px;color:var(--t3);font-variant-numeric:tabular-nums}
.sc-row .sc-br{font-family:var(--mono);font-size:11.5px;color:var(--t3);grid-row:2;justify-self:start}
.sc-row .pillx{grid-row:2;justify-self:start}
.sc-add{display:inline-flex;align-items:center;gap:6px;padding:6px 0;color:var(--t1);font-size:13px}
.sc-add.off{color:var(--t3)}
.sc-list{margin:4px 0 8px;padding-left:18px;display:grid;gap:4px;color:var(--t1);font-size:13px}
.sc-list code{font-family:var(--mono);font-size:12px}
.sc-sub,.dlg p.sc-sub{margin:0;color:var(--t2);font-size:13px}
.sc-err,.dlg p.sc-err{color:var(--red);font-size:12.5px;margin:0}
'''


# ---------------------------------------------------------------- helpers
def sec(out, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out, re.S)
    assert m, sid
    return m


def edit_sec(out, sid, fn):
    m = sec(out, sid)
    return out[:m.start()] + fn(m.group(0)) + out[m.end():]


def set_p(sec_, fn):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', sec_, re.S)
    return sec_[:m.start(2)] + fn(m.group(2)) + sec_[m.end(2):]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:70], text.count(old))
    return text.replace(old, new)


PLANNED_PILL = re.compile(r'<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>')
PLAN_WHY = ' Planned: Code Mode is not built yet; this frame follows docs/code-mode.md.'
LINK = '<div class="apr-kv sc-open"><span class="sc-openrun" role="button" tabindex="0">Open the run</span></div>'
FROM = '<div class="apr-kv"><span>From</span><b>A Code Mode script · call 5</b></div>'
NOTE = 'That run is not in this thread’s transcript.'
LINK_NOTE = '<div class="apr-kv sc-open"><span class="sc-openrun" role="button" tabindex="0">Open the run</span><span class="sc-opennote" role="status">%s</span></div>' % NOTE

# ---------------------------------------------------------------- 1. Code Mode: Open the run
BETA_WHY = (' Beta: built. The approval carries its run and call as via (app #1071) and the card has Open the run (app #1075). '
            'Open the run goes to this approval’s thread and scrolls to the run’s block, which takes focus (no smooth scroll when the person asks for reduced motion); one click, nothing is written, '
            'and the card’s buttons, decision and rules never read via. The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via. '
            'If the block is not in the transcript the card says “%s” beside the link and nothing else happens (see codemode-open-run-missing). The run id is not printed on the card: the link and the run’s own block (Run ID) carry it, and the script hash is in the script box.' % NOTE)
CM_IDS = ['codemode-approval', 'codemode-approval-script', 'codemode-approval-several', 'codemode-approval-expired', 'codemode-approval-narrow',
          'codemode-approval-script-narrow', 'codemode-paused', 'codemode-paused-narrow']


def codemode_link(s):
    if LINK in s:
        return s
    s = once(s, FROM, FROM + LINK)
    # the link row is 32 px: the frame is taller by as much, so the card does not run into the composer
    m = re.search(r'(<div class="app[^"]*" style="(?:width:\d+px;)?height:)(\d+)(px)', s)
    assert m
    s = s[:m.start(2)] + str(int(m.group(2)) + 32) + s[m.end(2):]
    s = PLANNED_PILL.sub(BETA, s, count=1)
    assert PLAN_WHY in s and 'st planned' not in s.split('<div class="stage">')[0]
    return set_p(s, lambda t: once(t, PLAN_WHY, BETA_WHY))


def landed(base):
    """The thread after Open the run was pressed: the run's block is in view and focused (codemode-paused, the block has the ring)."""
    t = base
    t = once(t, '<section id="codemode-paused">', '<section id="codemode-open-run-landed">')
    h = re.search(r'<h2>.*?</h2><p>.*?</p>', t, re.S)
    t = t[:h.start()] + ('<h2>Code Mode: Open the run, landed on the run%s</h2><p>After Open the run the thread is in view with the run’s block (Run ID, what it waits on, the footer) scrolled to the middle and focused, '
                         'so the ring is on the block and the approval card stays where it was, still waiting. Nothing was written: the approval is as open as before and the buttons below are the same. '
                         'The page address is the thread’s own (#/threads/…); there is no run page.%s</p>' % (BETA, ' Beta: built (app #1075).')) + t[h.end():]
    i = t.index('<div class="cb">')
    t = t[:i] + '<div class="cb sc-focus" tabindex="-1">' + t[i + len('<div class="cb">'):]
    return t


def missing(base, narrow):
    """The note beside the link, with the run row out of the transcript (the record has expired or the thread has not drawn that far)."""
    t = base
    nid = 'codemode-open-run-missing' + ('-narrow' if narrow else '')
    t = once(t, '<section id="%s">' % ('codemode-approval-narrow' if narrow else 'codemode-approval'), '<section id="%s">' % nid)
    h = re.search(r'<h2>.*?</h2><p>.*?</p>', t, re.S)
    t = t[:h.start()] + ('<h2>Code Mode: Open the run, the run is not in the transcript%s%s</h2><p>When the run’s block is not in the transcript (its record has expired, or the thread has not drawn that far back) the link looks for it for about half a second, then says “%s” beside it, quietly, '
                         'and does nothing else: no error, no toast, nothing moves. The approval stays answerable. Here the run’s row is not in the thread at all.%s</p>'
                         % ('', BETA, NOTE, ' Beta: built (app #1075).' + (' At this width the note still fits on the link’s line.' if narrow else ''))) + t[h.end():]
    t = LINK_NOTE.join(t.split(LINK, 1)) if LINK in t else t
    m = re.search(r'<div class="steps tc"><div class="tg"><div class="tcr s-wait.*?</div></div></div>(?=<div class="ask apr)', t, re.S)
    assert (m is None) == narrow
    if m:
        t = t[:m.start()] + t[m.end():]
    return t


# ---------------------------------------------------------------- 2a. per-repository popover, menu and dialogs
def trust(on=True):
    return '<span class="pillx"%s>%s</span>' % ('' if on else ' style="background:var(--amber-bg);color:var(--amber-text)"', 'Trusted' if on else 'Not trusted')


X_BTN = '<span class="icb" role="button" tabindex="0" aria-label="Remove %s from this thread" title="Remove %s from this thread">' + ic('x') + '</span>'


def pop_rows(focus=None):
    rows = [('orbyn-engineering', '+4 <span class="r">−3</span>', 'fix/login', True, False), ('orbyn-planner', '+3 <span class="r">−0</span>', 'fix/login', True, True)]
    out = '<ul class="sc-rows">'
    for name, counts, br, ok, removable in rows:
        out += ('<li class="sc-row"><span class="sc-name">%s</span><span class="sc-counts"><span aria-label="added">%s</span></span><code class="sc-br">%s</code>%s%s</li>'
                % (name, counts, br, trust(ok), (X_BTN % (name, name)) if removable else ''))
    return out + '</ul>'


def popover_body():
    return ('<div class="sc-pop"><div class="sc-head">Working in 2 repositories</div>'
            '<div class="sc-task" aria-label="Task folder"><span class="sc-l">Task folder</span><code class="sc-path" title="~/Library/Application Support/Orbyn/threads/th_8f21">~/Library/Application Support/Orbyn/threads/th_8f21</code>'
            '<span class="icb" role="button" tabindex="0" aria-label="Copy task folder path" title="Copy task folder path">' + ic('copy') + '</span>'
            '<span class="sc-hint">One branch for every repository: <code>fix/login</code></span><span class="sc-hint">2 of 8 repositories</span></div>'
            + pop_rows() +
            '<div class="sc-add" role="button" tabindex="0" aria-haspopup="menu">' + ic('plus') + 'Add a repository to this thread…</div>'
            '<p class="sc-hint">Each repository has its own branch for this thread</p></div>')


POP_RE = re.compile(r'<div class="prpop" role="dialog" aria-label="Repositories" style="width:440px;right:470px;top:38px">.*?</div></main>', re.S)


def popover(sec_):
    new = '<div class="prpop" role="dialog" aria-label="Repositories" style="width:392px;right:470px;top:38px;padding:0">' + popover_body() + '</div></main>'
    out, n = POP_RE.subn(lambda m: new, sec_)
    assert n == 1
    return out


POP_DESC = ('Beta. The chip (Repos 2) opens one row per repository: its name and the lines it changed, the thread’s branch in it and whether it is trusted, and, on every repository but the project’s own, a Remove button (×) that asks first (see shipped-repos-remove-confirm). '
            'Above the rows the task folder: its path with a Copy button, “One branch for every repository” and how many of the 8 allowed are in. Below them, Add a repository to this thread… (off, with a tooltip, when every trusted repository of the project is already in or the thread has 8) and the line that each repository has its own branch for this thread. '
            'The popover has no pull request and no Git actions: they are on each repository’s group in the Changes list (the next frames). '
            'In the app today the × sits on its own third line at the left of the row, under the branch (the row is a two-column grid and the button is the fifth cell). '
            'Built in app #1095 and #1096. Names, paths and branches in the frame are samples.')


def thread_popover(sec_):
    sec_ = popover(sec_)
    return set_p(sec_, lambda t: POP_DESC)


def menu_pr(sec_):
    old = ('<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-pr"/></svg>Open pull request</div><div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-git"/></svg>Merge pull request…</div>'
           '<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Review pull request…</div>')
    new = ('<div class="mi" role="menuitem" aria-disabled="true" style="opacity:.78">' + ic('pr') + 'Pull request #142<span style="margin-left:auto;color:var(--t3);font-size:12px">Open</span></div>'
           '<div class="mi" role="menuitem">' + ic('eye') + 'Review…</div><div class="mi" role="menuitem">' + ic('git') + 'Merge…</div>')
    sec_ = once(sec_, old, new)
    return set_p(sec_, lambda t: ('Beta. A repository with an open pull request names it in its Git menu: a row “Pull request #142” with its state (Open, Merged or Closed) that cannot be chosen, and Review… and Merge… on it in place of Create pull request…. '
                                  'The row’s tooltip is the pull request’s title. A merged or closed pull request is named the same way and Create pull request… returns. Each item acts on this repository’s pull request only and is off, with a tooltip, when the repository is not trusted. '
                                  'There is no Open pull request item. Built in app #1096; wording follows RepoGitMenu. Names, paths, numbers and messages in the frame are samples.'))


def thread_git_menu(sec_):
    return set_p(sec_, lambda t: once(t, 'There is no Pull item and no Remove from this thread in the beta.', 'There is no Pull item, and no Remove from this thread here: Remove is on the repository’s row in the Repos popover (t3gap-repos-thread-popover).'))


def field(label, value, select=False, textarea=False, empty=False):
    st = 'height:36px;display:flex;align-items:center;justify-content:space-between;padding:0 12px;color:var(--t1)'
    if textarea:
        st = 'height:auto;min-height:72px;display:flex;align-items:flex-start;padding:8px 12px;color:var(--t1)'
    return ('<div class="form" style="width:auto"><label>%s</label><div class="field" style="%s"><span>%s</span>%s</div></div>'
            % (label, st, value, ic('down') if select else ''))


def action_buttons(label, busy=False, off=False):
    if busy:
        return ('<div class="acts"><span class="ghost" role="button" aria-disabled="true" style="opacity:.45">Cancel</span><span class="btn" role="button" aria-busy="true" style="opacity:.8">'
                '<i class="spin" aria-label="Working" style="margin-right:6px;border-color:color-mix(in srgb,var(--btnt) 35%%,transparent);border-top-color:var(--btnt)"></i>%s</span></div>' % label)
    return '<div class="acts"><span class="ghost" role="button">Cancel</span><span class="btn" role="button"%s>%s</span></div>' % (' aria-disabled="true" style="opacity:.55"' if off else '', label)


def merge_dlg(busy=False, error=None, sheet=False, delete=False):
    name = 'orbyn-engineering'
    title = 'Merge pull request #142 in %s' % name
    body = (field('Merge method', 'Squash and merge', select=True) + F._check_row('Delete the branch', delete)
            + '<span class="t3" style="font-size:12.5px">Merges now, in %s only. Credit lines follow your account setting.</span>' % name
            + ('<p role="alert" class="sc-err">%s</p>' % error if error else ''))
    return title, body, action_buttons('Merge', busy)


def review_dlg(decision, note, busy=False, error=None):
    name = 'orbyn-engineering'
    title = 'Review pull request #142 in %s' % name
    body = (field('Review', decision, select=True) + field('Note', note, textarea=True)
            + '<span class="t3" style="font-size:12.5px">Reviews pull request #142 in %s only.</span>' % name
            + ('<p role="alert" class="sc-err">%s</p>' % error if error else ''))
    off = decision != 'Approve' and note.strip() == ''
    return title, body, action_buttons('Submit review', busy, off)


def scrim(title, body, buttons, width=480):
    return ('<div class="scrim"><div class="dlg" style="width:%dpx" role="dialog" aria-label="%s"><h4>%s</h4>%s%s</div></div>' % (width, title, title, body, buttons))


SCRIM_RE = re.compile(r'<div class="scrim"><div class="dlg" style="width:500px" role="dialog" aria-label="(?:Merge|Review) the pull request for orbyn-engineering">.*?</div></div></main>', re.S)


def swap_dialog(sec_, built):
    title, body, buttons = built
    out, n = SCRIM_RE.subn(lambda m: scrim(title, body, buttons) + '</main>', sec_)
    assert n == 1
    return out


MERGE_DESC = {
    't3gap-repos-merge-dialog': 'Beta. Merge… on a repository’s pull request opens one dialog: Merge method (Squash and merge, Create a merge commit or Rebase and merge; Squash is the default) and Delete the branch (off). The line under them names the pull request and the repository and says the credit lines follow the account setting: this dialog has no Remove agent credits switch (the project’s own merge dialog, pr-detail-merge-dialog, does). Nothing runs when the dialog opens; one press of Merge is one write, sent without auto-merge. Built in app #1096.',
    't3gap-repos-merge-busy': 'Beta. While the merge runs, Merge shows it is busy and Cancel and Escape are off, so the dialog cannot be closed or sent twice.',
    't3gap-repos-merge-error': 'Beta. A failure keeps the dialog open and says why in the service’s own words, in red under the line; nothing changed and Merge can be pressed again. A 404 closes the dialog and says the repository is not one of the thread’s repositories, and a 409 repo_untrusted closes it and opens the Trust this folder prompt.',
}
REVIEW_DESC = {
    't3gap-repos-review-dialog': 'Beta. Review… opens one dialog: Review (Approve, Comment or Request changes; Approve is the default) and a Note. The note is required unless the review is Approve, so Submit review is off while it is empty (drawn here with Comment chosen). Reviews the pull request in this repository only. Built in app #1096.',
    't3gap-repos-review-busy': 'Beta. While the review is sent, Submit review is busy and Cancel is off.',
    't3gap-repos-review-error': 'Beta. A failure keeps the dialog open with the service’s own words in red; the note is kept and Submit review can be pressed again.',
}


def merge_frame(sid):
    def fn(s):
        err = None
        if sid == 't3gap-repos-merge-error':
            err = 'Pull request #142 can’t be merged: it has conflicts with main.'
        s = swap_dialog(s, merge_dlg(busy=sid.endswith('busy'), error=err))
        return set_p(s, lambda t: MERGE_DESC[sid])
    return fn


def review_frame(sid):
    def fn(s):
        decision, note = {'t3gap-repos-review-dialog': ('Comment', ''), 't3gap-repos-review-busy': ('Request changes', 'The redirect should keep the query string.'),
                          't3gap-repos-review-error': ('Request changes', 'The redirect should keep the query string.')}[sid]
        err = 'GitHub did not accept the review: the pull request was closed.' if sid.endswith('error') else None
        s = swap_dialog(s, review_dlg(decision, note, busy=sid.endswith('busy'), error=err))
        return set_p(s, lambda t: REVIEW_DESC[sid])
    return fn


def done_text(sid):
    def fn(s):
        return set_p(s, lambda t: t.replace('Engineering 4 builds the backend and Engineering 1 the interface. Wording follows the app (RepoGitMenu)', 'Built in app #1096; wording follows RepoGitMenu')
                     .replace('Beta: Built in app', 'Built in app'))
    return fn


def sheet_dialog(title, body, buttons, height, name):
    return ('<div class="bsheet" style="height:%dpx" role="dialog" aria-label="%s"><div class="grab"></div><div class="sh"><b style="font-weight:500">%s</b></div>'
            '<div class="sbody" style="padding:4px 16px 0;overflow:hidden;display:flex;flex-direction:column;gap:12px">%s</div>'
            '<div style="padding:12px 16px 22px;border-top:1px solid var(--line);display:flex;justify-content:flex-end;gap:8px">%s</div></div>'
            % (height, name or title, title, body, buttons.replace('<div class="acts">', '').rsplit('</div>', 1)[0] if buttons.startswith('<div class="acts">') else buttons))


def replace_sheet(s, start_marker, end_marker, new):
    a = s.index(start_marker)
    b = s.index(end_marker, a)
    return s[:a] + new + s[b:]


def git_phone(s):
    t1, b1, k1 = merge_dlg()
    t2, b2, k2 = review_dlg('Request changes', 'The redirect should keep the query string.', error='GitHub did not accept the review: the pull request was closed.')
    s = replace_sheet(s, '<div class="bsheet" style="height:380px" role="dialog" aria-label="Merge the pull request for orbyn-engineering">', '</div><div class="phone app">', sheet_dialog(t1, b1, k1, 350, None))
    s = replace_sheet(s, '<div class="bsheet" style="height:380px" role="dialog" aria-label="Review the pull request for orbyn-engineering">', '</div></div></div></section>', sheet_dialog(t2, b2, k2, 440, None))
    return set_p(s, lambda t: 'Beta. On a phone the two dialogs are bottom sheets with the same fields, line and buttons. The first phone is Merge pull request #142 in orbyn-engineering; the second is Review pull request after a failed send (Submit review). Built in app #1096.')


def phone_popover(s):
    body = ('<div style="display:flex;flex-direction:column;gap:6px;padding:4px 16px 0;overflow:hidden"><div class="sc-task" aria-label="Task folder"><span class="sc-l">Task folder</span><code class="sc-path">~/…/Orbyn/threads/th_8f21</code>'
            '<span class="icb" role="button" aria-label="Copy task folder path">' + ic('copy') + '</span><span class="sc-hint">One branch for every repository: <code>fix/login</code></span><span class="sc-hint">2 of 8 repositories</span></div>'
            + pop_rows() + '<div class="sc-add" role="button">' + ic('plus') + 'Add a repository to this thread…</div><p class="sc-hint">Each repository has its own branch for this thread</p></div>')
    new = ('<div class="bsheet" style="height:500px" role="dialog" aria-label="Repositories"><div class="grab"></div><div class="sh"><b style="font-weight:500">Repositories</b><span style="margin-left:auto"><span class="icb" role="button" aria-label="Close">'
           + ic('x') + '</span></span></div><div class="sc-head" style="padding:0 16px;font-size:12px;color:var(--t3)">Working in 2 repositories</div>' + body + '</div>')
    s = replace_sheet(s, '<div class="bsheet" style="height:340px" role="dialog" aria-label="Repositories">', '</div><div class="phone app">', new)
    return set_p(s, lambda t: 'Beta. On a phone the Repos chip opens a bottom sheet titled Repositories with the same rows as the popover: the task folder, one row per repository (lines changed, branch, trust state and, on all but the project’s own, Remove), Add a repository to this thread… and the branch line. The second phone is New thread: a list with ticks, Select all and Select none, and one button that counts the ticked repositories. Built in app #1095 and #1096.')


# ---------------------------------------------------------------- 2b. Remove from thread
def remove_dialog(error=None, busy=False, sheet=False):
    name = 'orbyn-planner'
    title = 'Remove %s from this thread?' % name
    body = ('<p>The thread stops working in %s. The repository stays in the project.</p><span class="t3" style="font-size:12.5px">If it holds changes, commit or discard them first.</span>' % name
            + ('<p role="alert" class="sc-err">%s</p>' % error if error else ''))
    if busy:
        btn = ('<div class="acts"><span class="ghost" role="button" aria-disabled="true" style="opacity:.45">Cancel</span><span class="danger" role="button" aria-busy="true" style="opacity:.8">'
               '<i class="spin" aria-label="Working" style="margin-right:6px;border-color:rgba(255,255,255,.4);border-top-color:#fff"></i>Remove</span></div>')
    else:
        btn = '<div class="acts"><span class="ghost" role="button" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger" role="button">Remove</span></div>'
    return title, body, btn


def remove_frame(base, sid, title, desc, built):
    t = once(base, '<section id="t3gap-repos-thread-popover">', '<section id="%s">' % sid)
    h = re.search(r'<h2>.*?</h2><p>.*?</p>', t, re.S)
    t = t[:h.start()] + '<h2>%s%s</h2><p>%s</p>' % (title, BETA, desc) + t[h.end():]
    tt, body, btn = built
    new = '<div class="scrim" style="z-index:60">' + scrim(tt, body, btn, 460)[len('<div class="scrim">'):]
    assert t.endswith('</main></div></div></div></section>')
    return t[:-len('</main></div></div></div></section>')] + new + '</main></div></div></div></section>'


REMOVE_NOTE = ' Built in app #1095 (service) and #1096 (web). Names and paths in the frame are samples.'


def remove_phone(base):
    """Two phones over the thread: the confirm, and the same sheet after the service refused."""
    t = once(base, '<section id="t3gap-repos-phone">', '<section id="shipped-repos-remove-phone">')
    h = re.search(r'<h2>.*?</h2><p>.*?</p>', t, re.S)
    t = t[:h.start()] + ('<h2>Phone: remove a repository from the thread%s</h2><p>Beta. On a phone the confirm is a bottom sheet with the same words and buttons; Cancel has focus and Remove is the red button. The second phone is the refusal: the service says why, in its own words, '
                         'the sheet stays open and nothing changed. Built in app #1095 and #1096. Names in the frame are samples.</p>' % BETA) + t[h.end():]
    a = t.index('<div class="bsheet"')
    b = t.index('</div><div class="phone app">', a)
    t1, b1, k1 = remove_dialog()
    first = sheet_dialog(t1, b1, k1, 290, None)
    t = t[:a] + first + t[b:]
    # second phone: the New thread phone is replaced by the same thread with the refusal
    p2 = t.index('<div class="phone app">', t.index(first) + len(first))
    phone1_start = t.index('<div class="phone app">')
    phone1 = t[phone1_start:p2 - len('</div>')] + '</div>'
    t2, b2, k2 = remove_dialog(error='orbyn-planner stays in the thread: it holds changes or ignored files. Commit or discard its changes first.')
    a1 = phone1.index('<div class="bsheet"')
    ph2 = phone1[:a1] + sheet_dialog(t2, b2, k2, 360, None) + '</div>'
    end = t.index('</div></div></div></section>', p2)
    t = t[:p2] + ph2[:-len('</div>')] + t[end:]
    return t


# ---------------------------------------------------------------- 2c. credits switch is live
SW_OFF = '<span class="tgl" role="switch" aria-checked="false" aria-label="Remove agent credits" aria-describedby="merge-strip-hint"></span>'
HINT_OLD = '<p id="merge-strip-hint" style="font-size:12px;margin-top:-6px">Strips agent credit lines from the commit message.</p>'
KEEP, STRIP = 'Credit lines stay in this merge.', 'Credit lines are stripped from this merge.'


def credits_dialog(on, hint, focus_switch=False):
    d = F.dialog()
    assert d.count(SW_OFF) == 1 and d.count(HINT_OLD) == 1
    sw = '<span class="tgl%s" role="switch" aria-checked="%s" aria-label="Remove agent credits" aria-describedby="merge-strip-hint"%s></span>' % (
        ' on' if on else '', 'true' if on else 'false', ' style="outline:2px solid var(--t1);outline-offset:2px"' if focus_switch else '')
    d = d.replace(SW_OFF, sw).replace(HINT_OLD, '<p id="merge-strip-hint" style="font-size:12px;margin-top:-6px">%s</p>' % hint)
    return d.replace('<span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span>', '<span class="ghost">Cancel</span>') if focus_switch else d


CREDITS = {
    'pr-detail-merge-dialog-credits-readonly': ('Detail: merge dialog, credits follow the setting (off)',
        'Beta. The Remove agent credits switch is live. It starts from the account setting Remove agent credits on merge (Settings › Diffs & pull requests): here the setting is off, so the switch is off and the line under it says Follows your account setting. Credit lines stay in this merge. '
        'The value the dialog sends with Merge wins over the account setting at the service, so moving the switch changes this merge only (see shipped-merge-credits-chosen-on). Everything else is as in pr-detail-merge-dialog. Built in app #1096 (the service obeys the value since #1095).',
        lambda: credits_dialog(False, 'Follows your account setting. ' + KEEP)),
    'pr-detail-merge-dialog-credits-readonly-on': ('Detail: merge dialog, credits follow the setting (on)',
        'Beta. The same live switch when the account setting is on: it starts on and the line says Follows your account setting. Credit lines are stripped from this merge. Turning it off keeps the credit lines for this merge only (shipped-merge-credits-chosen-off).',
        lambda: credits_dialog(True, 'Follows your account setting. ' + STRIP)),
}
CREDITS_NEW = [
    ('shipped-merge-credits-chosen-on', 'Detail: merge dialog, credits switched on for this merge',
     'Beta. The person moved the switch on while the account setting is off. From then on the line no longer says Follows your account setting: it says what this merge will do, Credit lines are stripped from this merge. Merge sends that value, and it wins over the account setting; the setting itself is not changed. Built in app #1096.',
     lambda: credits_dialog(True, STRIP, True)),
    ('shipped-merge-credits-chosen-off', 'Detail: merge dialog, credits switched off for this merge',
     'Beta. The account setting is on and the person moved the switch off: the credit lines stay in this merge and the line says so. The account setting is not changed and the next merge starts from it again.',
     lambda: credits_dialog(False, KEEP, True)),
    ('shipped-merge-credits-unknown', 'Detail: merge dialog, account setting not read',
     'Beta. When the account setting cannot be read (the read failed or has not answered) the switch starts off and the line says only Follows your account setting., with no promise about the credit lines. If the person never touches the switch, Merge sends no credits value, so the service applies the account setting; the app does not guess one. Moving the switch sends the person’s choice.',
     lambda: credits_dialog(False, 'Follows your account setting.')),
]
HINT_FRAMES = ['pr-detail-merge-dialog', 'pr-detail-merge-dialog-auto', 'pr-detail-merge-dialog-rebase', 'pr-detail-merge-dialog-busy', 'pr-detail-merge-dialog-error', 'pr-list-merge-dialog']
HINT_NEW = '<p id="merge-strip-hint" style="font-size:12px;margin-top:-6px">Follows your account setting. ' + KEEP + '</p>'


def hint_live(s):
    return s.replace(HINT_OLD, HINT_NEW) if HINT_OLD in s else s


# ---------------------------------------------------------------- 3. library run confirm sheet
RUN_HINT = 'It starts in a terminal for this thread’s checkout, like typing it there. Any environment sets it lists are applied by the run, and their values stay hidden.'
GRANT_SOURCE = 'This command came from a file, a repository or a shared link, not from this device. Read it before it runs.'
GRANT_ENV = 'The saved values of these env sets go into the command’s environment. Only their names are shown here; no value is.'
SETS8 = ['staging', 'aws-dev', 'db-readonly', 'stripe-test', 'sentry', 'ci-cache', 'feature-flags', 'release-notes']


def run_form(failure=None, width=420):
    return ('<div class="dlg" role="dialog" aria-label="Run “Test one package”" style="width:%dpx"><h4>Run “Test one package”</h4><p>Fill in the parameters.</p>'
            '<div class="pe-fld"><span>Package</span><span class="pe-tin" style="justify-content:space-between;width:100%%">auth%s</span><small>One of auth, web, docs.</small></div>'
            '<div class="pe-fld"><span>Command that will run</span><div class="pe-box"><span class="pe-c">npm</span> test -- auth</div></div>'
            '<p class="sc-hint">%s</p>%s<div class="acts"><span class="ghost">Cancel</span><span class="btn">%sRun</span></div></div>'
            % (width, ic('down', 'ic xs'), RUN_HINT, ('<p role="alert" class="sc-err">%s</p>' % failure) if failure else '', ic('play', 'ic xs')))


def confirm_dlg(grants, sets=(), width=440):
    items = ''.join('<li>%s</li>' % g for g in grants)
    envs = ''
    if sets:
        envs = '<p class="sc-sub">Env sets applied:</p><ul class="sc-list" aria-label="Env sets applied">%s</ul>' % ''.join('<li><code>%s</code></li>' % s for s in sets)
    return ('<div class="scrim" style="z-index:60"><div class="dlg" role="dialog" aria-label="Run “Test one package”?" style="width:%dpx"><h4>Run “Test one package”?</h4>'
            '<p class="sc-sub">This run needs your confirmation:</p><ul class="sc-list">%s</ul>%s<p class="sc-hint">You are asked again whenever the service needs it.</p>'
            '<div class="acts"><span class="ghost" role="button" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger" role="button">Run anyway</span></div></div></div>'
            % (width, items, envs))


def run_page(base, scrims):
    a = base.index('<div class="scrim">')
    tail = '</main></div></div></div></section>'
    assert base.endswith(tail)
    return base[:a] + scrims + tail[:-len('</section>')]


def wf_frame(base, sid, title, desc, scrims):
    t = run_page(base, scrims)
    t = once(t, '<section id="workflow-run">', '<section id="%s">' % sid)
    h = re.search(r'<h2>.*?</h2><p>.*?</p>', t, re.S)
    t = t[:h.start()] + '<h2>%s%s</h2><p>%s</p>' % (title, BETA, desc) + t[h.end():] + '</section>'
    return t


def wf_phone(base):
    t = once(base, '<section id="t3gap-repos-phone">', '<section id="shipped-workflow-run-confirm-phone">')
    h = re.search(r'<h2>.*?</h2><p>.*?</p>', t, re.S)
    t = t[:h.start()] + ('<h2>Library: run confirm sheet on a phone%s</h2><p>Beta. On a phone the confirm sheet is a bottom sheet with the same words. The first phone is one env set, a command from a repository file; the second is a shared command with eight env sets. '
                         'Run anyway is red and Cancel has focus, so a stray press cancels. Only set names are shown, never a value. Built in app #1066.</p>' % BETA) + t[h.end():]
    ph = t[t.index('<div class="phone app">'):]
    # keep the phone chrome of the first phone up to its sheet
    p1 = t.index('<div class="phone app">')
    a = t.index('<div class="bsheet"', p1)
    chrome = t[p1:a].replace('Fix login redirect', 'Library').replace('<div class="sub">fix/login</div>', '<div class="sub">Test one package</div>')
    chrome = re.sub(r'<div style="padding:0 20px 8px;display:flex;gap:8px">.*?</div><div class="list"', '<div class="list"', chrome, count=1, flags=re.S)
    chrome = re.sub(r'<div class="list" style="gap:12px;padding:0 16px">.*?</div><div style="position:absolute', '<div class="list" style="gap:12px;padding:0 16px"></div><div style="position:absolute', chrome, count=1, flags=re.S)

    def sheet(grants, sets, height):
        items = ''.join('<li>%s</li>' % g for g in grants)
        envs = '<p class="sc-sub">Env sets applied:</p><ul class="sc-list">%s</ul>' % ''.join('<li><code>%s</code></li>' % s for s in sets) if sets else ''
        return ('<div class="bsheet" style="height:%dpx" role="dialog" aria-label="Run “Test one package”?"><div class="grab"></div><div class="sh"><b style="font-weight:500">Run “Test one package”?</b></div>'
                '<div class="sbody" style="padding:4px 16px 0;overflow:hidden;display:flex;flex-direction:column;gap:8px"><p class="sc-sub">This run needs your confirmation:</p><ul class="sc-list">%s</ul>%s'
                '<p class="sc-hint">You are asked again whenever the service needs it.</p></div>'
                '<div style="padding:12px 16px 22px;border-top:1px solid var(--line);display:flex;justify-content:flex-end;gap:8px"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger">Run anyway</span></div></div></div>'
                % (height, items, envs))
    pair = '<div class="phonepair">' + chrome + sheet([GRANT_ENV], ['staging'], 350) + chrome + sheet([GRANT_SOURCE, GRANT_ENV], SETS8, 590) + '</div>'
    a_stage = t.index('<div class="stage">')
    return t[:a_stage] + '<div class="stage">' + pair + '</div></section>'


# ---------------------------------------------------------------- assemble
out = src
n0 = src.count('<section id=')
if CSS_MARK not in out:
    i = out.index('</style>')
    out = out[:i] + CSS + out[i:]

for sid in CM_IDS:
    out = edit_sec(out, sid, codemode_link)
out = edit_sec(out, 't3gap-repos-thread-popover', lambda s: s if 'Task folder' in s else thread_popover(s))
out = edit_sec(out, 't3gap-repos-thread-git-menu', lambda s: s if 'there is no Remove from this thread here' in s or 'no Remove from this thread here' in s else thread_git_menu(s))
out = edit_sec(out, 't3gap-repos-git-menu-pr', lambda s: s if 'Pull request #142<span' in s else menu_pr(s))
for sid in MERGE_DESC:
    out = edit_sec(out, sid, lambda s, sid=sid: s if 'Merge pull request #142 in orbyn-engineering' in s else merge_frame(sid)(s))
for sid in REVIEW_DESC:
    out = edit_sec(out, sid, lambda s, sid=sid: s if 'Review pull request #142 in orbyn-engineering' in s else review_frame(sid)(s))
for sid in ['t3gap-repos-merge-done', 't3gap-repos-review-done']:
    out = edit_sec(out, sid, done_text(sid))
out = edit_sec(out, 't3gap-repos-git-phone', lambda s: s if 'Request changes' in s and 'Submit review' in s else git_phone(s))
out = edit_sec(out, 't3gap-repos-phone', lambda s: s if 'Task folder' in s else phone_popover(s))

for sid, (title, desc, build) in CREDITS.items():
    def cr(s, title=title, desc=desc, build=build):
        a = s.index('<div class="scrim">')
        tail = '</main></div></div></div></section>'
        assert s.endswith(tail)
        s = s[:a] + build() + tail
        h = re.search(r'<h2>.*?</h2><p>.*?</p>', s, re.S)
        return s[:h.start()] + '<h2>%s</h2><p>%s</p>' % (title, desc) + s[h.end():]
    out = edit_sec(out, sid, cr)
for sid in HINT_FRAMES:
    out = edit_sec(out, sid, hint_live)
out = edit_sec(out, 'pr-detail-merge-dialog', lambda s: set_p(s, lambda t: t.replace(
    ' Until the service obeys the value sent with each merge the switch is read-only and says Follows your account setting (pr-detail-merge-dialog-credits-readonly and -readonly-on). ',
    ' The switch is live: the value it holds goes with Merge and wins over the account setting, and the line under it says Follows your account setting until the person moves it (pr-detail-merge-dialog-credits-readonly, -readonly-on and shipped-merge-credits-*). ')))

# new frames
base_pop = sec(out, 't3gap-repos-thread-popover').group(0)
base_paused = sec(out, 'codemode-paused').group(0)
base_appr = sec(out, 'codemode-approval').group(0)
base_appr_n = sec(out, 'codemode-approval-narrow').group(0)
base_phone = sec(out, 't3gap-repos-phone').group(0)
base_wf = sec(src, 'workflow-run').group(0)
base_credits = sec(out, 'pr-detail-merge-dialog-credits-readonly').group(0)

NEWF = []
NEWF.append(('codemode-open-run-landed', 'codemode-paused-narrow', landed(base_paused)))
NEWF.append(('codemode-open-run-missing', 'codemode-open-run-landed', missing(base_appr, False)))
NEWF.append(('codemode-open-run-missing-narrow', 'codemode-open-run-missing', missing(base_appr_n, True)))
conf = {'confirm': None}
NEWF.append(('shipped-repos-remove-confirm', 't3gap-repos-thread-popover', remove_frame(base_pop, 'shipped-repos-remove-confirm', 'Thread across repositories: remove a repository from the thread',
    'Beta. The × on a repository’s row asks first: Remove orbyn-planner from this thread? The thread stops working in it, the repository stays in the project, and if it holds changes the person is told to commit or discard them first. Cancel has focus and Remove is the red button. '
    'The project’s own repository has no ×: the primary repository always stays.' + REMOVE_NOTE, remove_dialog())))
NEWF.append(('shipped-repos-remove-busy', 'shipped-repos-remove-confirm', remove_frame(base_pop, 'shipped-repos-remove-busy', 'Thread across repositories: removing',
    'Beta. While the service removes the repository’s worktree, Remove is busy and Cancel and Escape are off, so the dialog cannot be closed or sent twice. On success the dialog closes and the list is read again; with one repository left the Repos chip goes.' + REMOVE_NOTE, remove_dialog(busy=True))))
NEWF.append(('shipped-repos-remove-error-changes', 'shipped-repos-remove-busy', remove_frame(base_pop, 'shipped-repos-remove-error-changes', 'Thread across repositories: remove refused, it holds changes',
    'Beta. The service refuses to remove a worktree that holds changes or ignored files, so nothing is lost; its message is shown as written under the text, the dialog stays open and Remove can be pressed again after the changes are committed or discarded. The branch is kept either way.' + REMOVE_NOTE,
    remove_dialog(error='orbyn-planner stays in the thread: it holds changes or ignored files. Commit or discard its changes first.'))))
NEWF.append(('shipped-repos-remove-error-run', 'shipped-repos-remove-error-changes', remove_frame(base_pop, 'shipped-repos-remove-error-run', 'Thread across repositories: remove refused, a run is active',
    'Beta. While the thread’s agent is running the service refuses with Stop the run before removing a repository. The dialog stays open with the message in red.' + REMOVE_NOTE, remove_dialog(error='Stop the run before removing a repository.'))))
NEWF.append(('shipped-repos-remove-phone', 't3gap-repos-phone', remove_phone(base_phone)))
prev = 'pr-detail-merge-dialog-credits-readonly-on'
for sid, title, desc, build in CREDITS_NEW:
    def mk(sid=sid, title=title, desc=desc, build=build):
        s = base_credits
        a = s.index('<div class="scrim">')
        tail = '</main></div></div></div></section>'
        s = s[:a] + build() + tail
        s = once(s, '<section id="pr-detail-merge-dialog-credits-readonly">', '<section id="%s">' % sid)
        h = re.search(r'<h2>.*?</h2><p>.*?</p>', s, re.S)
        return s[:h.start()] + '<h2>%s</h2><p>%s</p>' % (title, desc) + s[h.end():]
    NEWF.append((sid, prev, mk()))
    prev = sid

RUNNOTE = ' Only names are shown, never a value: the service also lists each set’s key names in its answer, the app shows the set names alone. Built in app #1066.'
NEWF.append(('shipped-workflow-run-confirm-source', 'workflow-run-result', wf_frame(base_wf, 'shipped-workflow-run-confirm-source', 'Library: run confirm sheet, a command from a repository',
    'Beta. Run… on a command that did not come from this device (From repo, Imported or Shared) is answered 409 confirm_required the first time, and the app opens this sheet over the run form, listing in words what the run grants. '
    'Here the command has no env set, so there is one line and no list of sets. Cancel has focus; Run anyway is red and sends the grants it listed, once. Nothing is kept: the service remembers an acknowledged command until its text or parameters change, so the sheet is not asked again for the same command, and the app stores nothing itself.' + RUNNOTE,
    run_form().replace('<div class="dlg"', '<div class="dlg"', 1).join(['<div class="scrim">', '</div>']) + confirm_dlg([GRANT_SOURCE]))))
NEWF.append(('shipped-workflow-run-confirm-env', 'shipped-workflow-run-confirm-source', wf_frame(base_wf, 'shipped-workflow-run-confirm-env', 'Library: run confirm sheet, a command with an env set',
    'Beta. A command that lists an env set needs the env_values grant: the sheet says the saved values go into the command’s environment, then lists the env sets applied by name. No value is in the answer and none is here. '
    'A command from this device with one env set shows this sheet only.' + RUNNOTE,
    run_form().join(['<div class="scrim">', '</div>']) + confirm_dlg([GRANT_ENV], ['staging']))))
NEWF.append(('shipped-workflow-run-confirm-env-many', 'shipped-workflow-run-confirm-env', wf_frame(base_wf, 'shipped-workflow-run-confirm-env-many', 'Library: run confirm sheet, a repository command with many env sets',
    'Beta. A command from a repository with eight env sets (a workflow lists at most four, an older record may list more) shows both grants and every set by name, one per line, up to eight; the app lists no more than eight sets and eight grants whatever the service sends, so a longer list is cut without a note. '
    'The sheet grows with the list and keeps its buttons in view.' + RUNNOTE,
    run_form().join(['<div class="scrim">', '</div>']) + confirm_dlg([GRANT_SOURCE, GRANT_ENV], SETS8))))
NEWF.append(('shipped-workflow-run-confirm-cancel', 'shipped-workflow-run-confirm-env-many', wf_frame(base_wf, 'shipped-workflow-run-confirm-cancel', 'Library: run confirm sheet, cancelled',
    'Beta. Cancel (or Escape) closes the sheet and sends nothing: no terminal starts and no audit row is written. The run form is as it was, with the values the person typed and Run on, and pressing Run asks the service again. There is no message.' + RUNNOTE,
    run_form().join(['<div class="scrim">', '</div>']))))
NEWF.append(('shipped-workflow-run-confirm-unreadable', 'shipped-workflow-run-confirm-cancel', wf_frame(base_wf, 'shipped-workflow-run-confirm-unreadable', 'Library: run confirm the app cannot show',
    'Beta. If the service answers confirm_required with no grant the app can read (an empty or malformed list), no sheet opens and no empty confirmation is sent: the run form stays open with a message and nothing is started. Grant codes the app does not know are shown as “Another permission this service asks for. Cancel unless you expect it.”' + RUNNOTE,
    run_form(failure='This run needs a confirmation this app can’t show, so nothing was started.').join(['<div class="scrim">', '</div>']))))
NEWF.append(('shipped-workflow-run-confirm-phone', 'shipped-workflow-run-confirm-unreadable', wf_phone(base_phone)))

added = 0
for sid, after, html in NEWF:
    assert html.count('<div') == html.count('</div>'), sid
    assert html.count('<section') == 1 and html.endswith('</section>'), sid
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out, re.S)
    if m:
        out = out[:m.start()] + html + out[m.end():]
        continue
    pm = sec(out, after)
    out = out[:pm.end()] + html + out[pm.end():]
    title = re.sub('<[^>]+>', '', re.search(r'<h2>(.*?)</h2>', html).group(1))
    title = title[:-4] if title.endswith('Beta') else title
    tp = re.compile(r'(<a href="#%s">[^<]*</a>)' % re.escape(after))
    assert len(tp.findall(out)) == 1, after
    out = tp.sub(lambda mm: mm.group(1) + '<a href="#%s">%s</a>' % (sid, title), out, count=1)
    added += 1
if added:
    n = int(re.search(r'(\d+) screens, each drawn', out).group(1))
    out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + added), 1)
for sid, _, _ in NEWF:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), out)) == 1, sid
    assert len(re.findall(r'<a href="#%s">' % re.escape(sid), out)) == 1, sid
if out == src:
    print('already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d new, %d -> %d screens' % (OUT, added, n0, n0 + added))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d new, %d -> %d screens' % (added, n0, n0 + added))
