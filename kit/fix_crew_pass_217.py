"""Crew pass 217: the Review tab (orbyn-engineering #1930), its "N more wait for you in the Inbox" line (#1931) and Watch on main (#1935), judged frame by frame.

App read at origin/main c19f895d9 (git fetch, git show and git grep only, the app checkout never moved; tests read, not run). Evidence per frame: audit/pass-217-review-queue.md.

What this pass changes (existing ids and order stay; no frame is added):
  every frame that draws the Crew tab strip   Review is drawn between Inbox and Flow (the app's CREW_TABS order); the Planned pill on a Review tab that hosts a view the app does not draw keeps its mark but says what is true now.
  every Review queue card                     the title is the candidate BRANCH (the read carries no task name); meta, proof words and footer are the app's.
  review-queue, review-empty, needs-one-source-review-queue, watch-broke, watch-bisecting, watch-reverted, watch-asks
                                              redrawn as the live Review tab (Beta): Watch on main strip first, then the line, the chips and the cards.
Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 217 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_217.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP217

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK217 = 'Pass 217 note.'
_PRE217 = list(SECTIONS)
_IDS217 = [s[1] for s in _PRE217]
_APP217 = 'origin/main c19f895d9'
_READ217 = 'Re-read at ' + _APP217 + ' (git show only, the app checkout never moved; tests read, not run).'


class _Bal217(_HP217):
    VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'rect', 'line', 'use', 'polyline', 'polygon', 'ellipse'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.bad = 0

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.bad += 1


def _balance217(html):
    p = _Bal217()
    p.feed(html)
    return p.bad, len(p.stack)


# ------------------------------------------------------------------ texts
_GEN_OLD = 'Planned: the beta has no Review tab; this view is drawn here and is reached another way'
_GEN_NEW = 'Planned: the app’s Review tab (after Inbox, #1930) lists the Review queue only; this view is drawn here and is reached another way'
_ESC_OLD = 'Planned: the beta has no Review tab. The beta enters the escape log from Settings › Crew › Escapes only'
_ESC_NEW = 'Planned: the app’s Review tab (after Inbox, #1930) lists the Review queue only and has no Escapes section; the beta enters the escape log from Settings › Crew › Escapes only'
_INB_OLD = 'Planned: the Inbox draws no merge row; the Review tab is Planned'
_INB_NEW = 'Planned: the Inbox draws no merge row; the app’s Review tab lists the Review queue only'
_PIC_TEXT = [
    ('Review is not a tab in the beta. The escape log opens from Settings › Crew › Escapes.',
     'In the app Review lists the queue only. The escape log opens from Settings › Crew › Escapes.'),
    ('Review is not a tab in the beta.',
     'In the app Review lists the queue only.'),
]
_BOX_H6 = _re.compile(r'<h6>Review queue<span class="cwpv"[^>]*title="Planned: the Review queue is not in the beta, so no merge is listed here">Planned</span></h6>')
_BOX_SENT = ('The Review queue is not in the beta, so nothing is listed here.',
             'The app’s Review tab lists it here (#1930): Watch on main, then the merges, or Nothing to review. The Escapes section after it is Planned.')

_SAMPLES = {
    # old task name: (branch, merged, files, lines, sha, due or None)
    'Rotate the signing key': ('crew/keys-rotate', 'Sat, Nov 7, 15:02', 2, 76, 'b3a9f41', 'Sat, Nov 7, 19:02'),
    'Use next in the auth redirect': ('crew/redirect-impl', 'Sat, Nov 7, 14:32', 1, 3, 'c7f20b9', 'Sun, Nov 8, 14:32'),
    'Add a rate limit to the login route': ('crew/login-limit', 'Sat, Nov 7, 14:50', 2, 31, '5d12e8c', 'Sun, Nov 8, 14:50'),
    'Move link helpers to web/nav/links.ts': ('crew/links-move', 'Fri, Nov 6, 10:40', 3, 58, '2e7a6d0', None),
    'Restore the rate limit on the legacy login route': ('crew/login-limit-restore', 'Sat, Nov 7, 16:10', 1, 12, '8c40b1d', 'Sun, Nov 8, 16:10'),
    'Update the login docs': ('crew/login-docs', 'Sat, Nov 7, 14:12', 1, 9, '61fd3a8', None),
    'Replace the web client’s session storage': ('crew/web-session', 'Sat, Oct 31, 10:42', 4, 188, '7ab5c29', 'Sat, Oct 31, 14:42'),
    'Add a keyboard shortcut to the web client': ('crew/web-shortcut', 'Sat, Oct 31, 10:20', 2, 47, 'd4e8b72', 'Sun, Nov 1, 10:20'),
    'Revoke the old API tokens': ('crew/tokens-revoke', 'Sat, Nov 7, 15:20', 1, 22, '0f9c3e5', 'Sat, Nov 7, 19:20'),
    'Retry the feed sync on a timeout': ('crew/feed-retry', 'Sat, Nov 7, 16:05', 1, 18, 'a27b46c', 'Sun, Nov 8, 16:05'),
}
_REVERTED_TITLE = {'Rename the legacy returnTo helper': 'crew/returnto-rename'}
_PILL_ACT = ('<span class="cwpv" title="Planned: a merge has no page of its own in the app yet, so the live Review tab draws neither Comment nor Revert, '
             'and its Looks good is disabled (not connected)">Planned</span>')


def _plural(n, one, many):
    return '%d %s' % (n, one if n == 1 else many)


def _phrase217(text):
    t = text.strip()
    if _re.search(r'tokens|^\d+ min$', t):
        return None
    t = t.replace(' vendors', ' engines').replace(' vendor', ' engine')
    t = t.replace('1 finding fixed · 0 open', '0 findings · 1 fixed').replace('0 open findings', '0 findings')
    return t


_CARD = _re.compile(
    r'<div class="apq([^"]*)"><div class="rt">(.*?)</div><div class="tt"><b>(.*?)</b><div class="m">(.*?)</div><div class="pf">(.*?)</div></div>'
    r'<div class="ac">(.*?)</div><div class="rb">(.*?)</div></div>', _re.S)


def _convert_cards217(s, counter):
    def one(m):
        cls, rt, title, meta, pf, ac, rb = m.groups()
        flags = cls.split()
        if 'rv' in flags and title in _REVERTED_TITLE:
            counter['cards'] += 1
            return m.group(0).replace('<b>' + title + '</b>', '<b>' + _REVERTED_TITLE[title] + '</b>', 1)
        info = _SAMPLES.get(title)
        if info is None:
            return m.group(0)
        branch, merged, files, lines, sha, due = info
        mk = _re.search(r'<span class="t13mk">.*?</span>', meta, _re.S)
        meta2 = 'Merged %s · %s, %s · %s' % (merged, _plural(files, 'file', 'files'), _plural(lines, 'line', 'lines'), sha) + (' ' + mk.group(0) if mk else '')
        spans = _re.findall(r'<span>(?:<svg[^>]*>.*?</svg>)?([^<]*)</span>', pf, _re.S)
        phrases = [p for p in (_phrase217(x) for x in spans) if p]
        pf2 = ''.join('<span>%s</span>' % p for p in phrases)
        if 'od' in flags:
            rb2 = '<span class="rtag hi">Overdue</span>The review window has passed'
        elif due:
            rb2 = 'Review by ' + due
        else:
            rb2 = 'No review deadline'
        if 'cwpv' not in ac:
            ac = ac + _PILL_ACT
        counter['cards'] += 1
        return '<div class="apq%s"><div class="rt">%s</div><div class="tt"><b>%s</b><div class="m">%s</div><div class="pf">%s</div></div><div class="ac">%s</div><div class="rb">%s</div></div>' % (
            cls, rt, branch, meta2, pf2, ac, rb2)
    return _CARD.sub(one, s)


_STRIP_A = _re.compile(r'(<span class="">Inbox</span>)((?:<span class="">(?:Flow|Board|Map|Lanes)</span>)+)(<span class="on">Review<span class="cwpv"[^>]*>Planned</span></span>)')
_STRIP_B = _re.compile(r'(<span class="(?:on)?">Inbox</span>)(<span class="(?:on)?">Flow</span><span class="(?:on)?">Board</span>)')


def _strip217(s, counter, pill=True):
    n = len(_STRIP_A.findall(s))
    if n:
        s = _STRIP_A.sub(lambda m: m.group(1) + m.group(3) + m.group(2), s)
        counter['moved'] += n
    else:
        def ins(m):
            counter['inserted'] += 1
            return m.group(1) + '<span class="">Review</span>' + m.group(2)
        s = _STRIP_B.sub(ins, s)
    if not pill:
        s = _re.sub(r'<span class="on">Review<span class="cwpv"[^>]*>Planned</span></span>', '<span class="on">Review</span>', s)
    return s


# ------------------------------------------------------------------ live pieces (what ReviewTab draws)
_CHIP_NOTE = 'Ranked by risk, then by the time you have left'


def _card217(tier, branch, meta, proof, foot, top=False, od=False):
    r = {'High': 'rhi', 'Medium': 'rmd', 'Low': 'rlo'}[tier]
    cls = ('top ' if top else '') + ('od' if od else '')
    return ('<div class="apq %s"><div class="rt"><span class="aprk %s">%s</span></div><div class="tt"><b>%s</b><div class="m">%s</div><div class="pf">%s</div></div>'
            '<div class="ac"><span class="btn dis" title="Crew is not connected to this app yet">Looks good</span></div><div class="rb">%s</div></div>') % (
        cls, r, tier, branch, meta, ''.join('<span>%s</span>' % p for p in proof), foot)


def _chips217(to_review, high, overdue):
    def fil(label, n, on=False):
        return '<span class="fil%s"%s>%s %d</span>' % (' on' if on else '', '' if (n or on) else ' aria-disabled="true"', label, n)
    return ('<div class="cwtool" style="border-top:0">' + fil('To review', to_review, True) + fil('High', high) + fil('Overdue', overdue) + fil('Reverted', 0)
            + '<span class="fil" aria-disabled="true"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>Engine: any</span>'
            + '<span style="margin-left:auto">%s</span></div>' % _CHIP_NOTE)


def _list217(cards):
    return '<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">' + ''.join(cards) + '</div>'


_HEALTHY = '<div class="apmain"><span><b style="font-weight:500">Main is healthy.</b> 2 merges are not watched yet.</span></div>'
_LINE = ('<div style="padding:10px 20px 0;color:var(--t3);font-size:12px" data-testid="waiting-elsewhere">5 more wait for you in '
         '<span style="color:var(--t2);text-decoration:underline">the Inbox</span></div>')
_EMPTY = ('<div class="cwstate" style="margin:36px auto 0"><b>Nothing to review</b><p>Every change that reached main has been looked at. When Crew merges the next one it appears here, '
          'ranked by risk, with its proof and what wasn’t verified.</p></div>')
_NOTV = 'Not verified: 0'
_DEFAULT_CARD = _card217('High', 'crew/redirect-impl', 'Merged Sat, Nov 7, 14:00 · 3 files, 41 lines · 9be4410', [_NOTV], 'No review deadline', top=True)


def _crow217(sha, title, at, state):
    kind = {'untested': ('neutral', 'Not tested', ''), 'passes': ('ok', 'Passes here', ''), 'testing': ('info', 'Testing now', ' run'), 'fails': ('err', 'Fails here', ' out')}[state]
    dot = '<i class="spin" aria-label="Working"></i>' if state == 'testing' else '<i class="sd"></i>'
    return ('<div class="apmq%s" style="grid-template-columns:70px minmax(0,1fr) 170px auto"><span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t3)">%s</span>'
            '<div style="min-width:0"><b>%s</b><small>Merged %s</small></div><span><span class="st %s">%s%s</span></span><span></span></div>') % (kind[2], sha, title, at, kind[0], dot, kind[1])


def _clist217(rows):
    return ('<div class="cllist"><div class="lh"><b>Merges since the last green main</b><span>%s · oldest at the top</span></div>%s</div>'
            % (_plural(len(rows), 'candidate', 'candidates'), ''.join(rows)))


def _watch_strip217(bad, heading, text):
    return '<div class="apmain%s"><span>%s%s</span></div>' % (' bad' if bad else '', ('<b style="font-weight:500">%s</b> ' % heading) if heading else '', text)


def _rows217(states):
    names = [('a7e19d2', 'redirect-fix', '12:00'), ('9be4410', 'rename-helper', '13:00'), ('f1a0c63', 'rate-limit', '14:00')]
    return [_crow217(n[0], n[1], n[2], st) for n, st in zip(names, states)]


_ASK = '<div class="cwbn amber" style="margin:0"><span><b>Crew needs you to decide</b> Main broke after this merge and the cause is not certain.</span></div>'
_PAD = '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">'
_TAIL = '</div></main></div></div></div>'


def _live217(s, blocks):
    counter = {'moved': 0, 'inserted': 0, 'cards': 0}
    k = s.index('<div class="cwtool"')
    head = _strip217(s[:k], counter, pill=False)
    return head + ''.join(blocks) + _TAIL


# ------------------------------------------------------------------ the seven live frames
def _pic_review_queue(s):
    c1 = _card217('High', 'crew/keys-rotate', 'Merged Sat, Nov 7, 14:00 · 3 files, 41 lines · 9be4410',
                  ['Checks 2 of 3', 'Reviewed by 3 lanes · 2 engines', '1 finding · 2 fixed', 'Not verified: 2'], 'Review by Sat, Nov 7, 18:00', top=True)
    c2 = _card217('Medium', 'crew/docs-login', 'Merged Sat, Nov 7, 14:00 · 3 files, 41 lines · 9be4410', [_NOTV],
                  '<span class="rtag hi">Overdue</span>The review window has passed', od=True)
    return _live217(s, [_HEALTHY, _chips217(2, 1, 1), _list217([c1, c2])])


def _pic_review_empty(s):
    return _live217(s, [_HEALTHY, _EMPTY])


def _pic_one_source(s):
    c = _card217('Medium', 'crew/redirect-impl', 'Merged Sat, Nov 7, 14:32 · 1 file, 3 lines · c7f20b9',
                 ['Checks 3 of 3', 'Reviewed by 2 lanes · 2 engines', '0 findings', 'Not verified: 4'], 'Review by Sun, Nov 8, 14:32')
    return _live217(s, [_HEALTHY, _LINE, _chips217(1, 0, 0), _list217([c])])


def _watch_tail():
    return [_chips217(1, 1, 0), _list217([_DEFAULT_CARD])]


def _pic_watch_broke(s):
    return _live217(s, [_watch_strip217(True, 'Main broke at 14:55.', 'Crew is finding the merge that caused it.'),
                        _PAD + _clist217(_rows217(['untested'] * 3)) + '</div>'] + _watch_tail())


def _pic_watch_bisecting(s):
    return _live217(s, [_watch_strip217(True, '', 'Bisecting: tested 2 of at most 3 steps. The cause is between a7e19d2 and 9be4410.'),
                        _PAD + _clist217(_rows217(['passes', 'testing', 'fails'])) + '</div>'] + _watch_tail())


def _pic_watch_reverted(s):
    return _live217(s, [_watch_strip217(False, 'Main is healthy again at 14:56.', 'Crew reverted “Rename the legacy returnTo helper” because the failing check fails with it and passes without it.')]
                    + _watch_tail())


def _pic_watch_asks(s):
    card = _card217('High', 'crew/redirect-impl', 'Merged Sat, Nov 7, 14:00 · 3 files, 41 lines · 9be4410', [_NOTV],
                    'Main broke after this merge and the cause is not certain.', top=True)
    return _live217(s, [_watch_strip217(True, 'Main broke at 14:55.', 'Crew is not certain which merge caused it.'),
                        _PAD + _ASK + _clist217(_rows217(['untested'] * 3)) + '</div>', _chips217(1, 1, 0), _list217([card])])


_TESTS_TAB = ('the tab order is asserted by web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”')
_T_RQ = 'web/src/features/crew/autopilot/review/ReviewTab.test.tsx'
_T_WS = 'web/src/features/crew/autopilot/review/WatchSection.test.tsx'
_NOT_DRAWN = ('Not in the read, so not drawn (they stay Planned in the frames that draw them): who built it, the engine, model and paths, tokens and minutes (the read’s cost is not read by the tab), '
              'the batch card for Low merges, the 4 h and 24 h window sentences and “h left” (the tab prints the due time), Comment, Revert and the title as a link (a merge has no page of its own yet), '
              'an enabled Looks good (the app is not connected), the Merge queue, Digest, Trust, Dashboard and Background sub-views, the “watched since” health line, the capacity banner, the area marker and the Reverted state (the tab never builds them).')
_WATCH_LIVE = ('Watch on main is drawn above the queue and is read-only (web/src/features/crew/autopilot/review/WatchSection.tsx, liveWatch.ts watchOf). A failed watch read draws nothing and keeps the queue (WatchSection.test.tsx “draws nothing for the watch when its read fails, and keeps the queue”).')

_LIVE_FRAMES = {
    'review-queue': dict(
        pic=_pic_review_queue,
        title=None,
        d=('Beta: the live Review tab, read from the service (GET /api/crew/autopilot/review). It is the fifth Crew tab, between Inbox and Flow. Watch on main is the strip at the top (here “Main is healthy.” with the count of merges not watched yet). '
           'Under it, one card per merge in the order the service sends it (it ranks by risk, then time left; the first card gets the stronger outline). The card title is the candidate BRANCH: the read carries no task name, so none is drawn '
           '(liveQueue.ts entryOf: title = candidate or the task id). Then when it merged, files and lines and the first 7 characters of the merge commit; then the proof the record holds (Checks N of M, Reviewed by N lanes · N engines, N findings · N fixed, Not verified: N). '
           'A merge whose record holds no proof draws only Not verified, never a guess. The footer is the service’s own sentence when it sends one, else Overdue with “The review window has passed”, else Review by the due time, else No review deadline. '
           'Looks good is drawn disabled (the app is not connected); Comment, Revert and the title link are not drawn. The chips count the list; a chip at zero is disabled, and so is Engine: any. '
           'Tests: ' + _T_RQ + ' “lists the service’s merges ranked as sent, with the proof its record holds and no guess where it holds none” and “has no page to open and no write: titles are text and Looks good says it is not connected”; ' + _TESTS_TAB + '; ' + _T_WS + ' “says main is healthy and how many merges are not watched yet”. '
           'The sample is the app’s own mock (web/mock/needsyou.ts, scenario crew-review-queue), minus its “5 more” line, which needs-one-source-review-queue draws. ' + _NOT_DRAWN + ' The width at 640 and 320 px has no test: review-narrow-window and review-narrow-panel stay Planned for layout.'),
        note=('The old frame drew builder, engine, model, paths, cost, a Low batch card and the sub-views; the app draws none of them. The earlier Medium sample’s risk-rule note (web/nav/redirect.ts scores Medium in crates/orbyn-core/src/crew/autopilot/merge/risk.rs score(), lines 334-338) no longer applies: the tab draws no path.')),
    'review-empty': dict(
        pic=_pic_review_empty,
        title=None,
        d=('Beta: when the service sends no merge, the Review tab says “Nothing to review” and what it will show, under Watch on main. It never invents work. The app’s empty state has no “Open the daily digest” button and no Merge queue, Digest or sub-view row, so none is drawn. '
           'Tests: ' + _T_RQ + ' “says Nothing to review for an empty queue”; ' + _T_WS + ' “says main is healthy and how many merges are not watched yet”; ' + _TESTS_TAB + '. '
           'Not drawn by the app (Planned where other frames draw them): the daily digest button, the Merge queue and Digest views, the “watched since” line.'),
        note='The old frame drew the digest button and the six-view row; the app draws neither.'),
    'needs-one-source-review-queue': dict(
        pic=_pic_one_source,
        title='Review queue: a review that waits, from the same field',
        d=('Beta: under Watch on main, the Review tab says how many more wait for the person in the Inbox, with a link there (“the Inbox”, to #/crew/inbox), beside a queue or an empty one, and says nothing at zero. '
           'The service sends waiting_elsewhere, a count per kind from the one needs-you field (crates/orbyn-core/src/crew/autopilot/merge/review_queue.rs; crates/orbyn-core/src/crew/tests/background_review.rs what_waits_elsewhere_is_the_one_needs_you_field); the app SUMS the counts and draws one number, '
           'so the per-kind words the earlier sample drew (refused starts, questions, watches, commands, merges) are not drawn. waiting_elsewhere leaves out the waits this queue lists itself (merge_waiting, background_review) and counts a held command (command_approval) and a merge held at the gate (merge_gate_waiting), '
           'so its number differs on purpose from the Inbox’s own count. A single wait reads “1 more waits for you in the Inbox”. Test: ' + _T_RQ + ' “says how many more wait in the Inbox, with a link there, beside a queue or an empty one, and says nothing at zero” '
           '(5 more, link to #/crew/inbox, the empty queue with the line, and none at zero). The card under it is the app’s card (branch title, no task name). The line is drawn above the chips, below Watch on main. ' + _NOT_DRAWN),
        note='Label flipped Planned to Beta: the web reads waiting_elsewhere since #1931 (f8b4c3ee8) and a named test covers it. The “Tell Eng 1” request of passes 194 and 209 is closed.'),
    'watch-broke': dict(
        pic=_pic_watch_broke, title='Main broke: Crew starts looking for the cause',
        d=('Beta in the Review tab: Watch on main is a red strip above the Review queue. It says “Main broke at” the time of the latest main_broken row and “Crew is finding the merge that caused it.”, then lists the merges since main was last green, oldest first, '
           'each as the short commit, its task id (the read carries no task name for a candidate, so the id is the title) and “Merged” with the time, all Not tested until a bisect runs. The count line reads “N candidates · oldest at the top”. '
           'Test: ' + _T_WS + ' “says main broke, finds the merge, and lists the candidates oldest first”. ' + _WATCH_LIVE + ' '
           'Drawn before and not drawn now, because the read carries none: the failing-check sentence (“CI failed on 4d9e0b2: auth/redirect.test.ts expects ...”), which needs the failing check’s name and output on the watch read (the main_broken ledger row holds an untyped why in its body that the app does not read), '
           'and the Open the failing run button, which needs a run id. The old list of 10 merges was a sample; the app lists the rows the service sends. Nothing is reverted yet and nothing is asked of you.'),
        note='The strip now sits above the queue, as the app draws it; the sub-view row, the health line and Open the failing run are gone.'),
    'watch-bisecting': dict(
        pic=_pic_watch_bisecting, title='Bisecting the merges',
        d=('Beta in the Review tab: while the service runs a bisect, the strip says “Bisecting: tested N of at most M steps. The cause is between A and B.”, with no “Main broke at” heading (the app draws the bisect sentence alone), and each candidate shows the state the bisect has found: Passes here, Testing now (the spinner) or Fails here. '
           'Candidates not yet tested read Not tested. Test: ' + _T_WS + ' “shows the bisect’s progress, its bounds and each commit’s state”. The progress is the service’s: AutopilotBisect (tested, steps, after, before, testing, checked) is kept in memory only, so it lasts while the watch runs and a restart keeps the outcome but not the progress. '
           + _WATCH_LIVE + ' Not drawn by the app: the state Not needed (the web has no such state: liveWatch.ts stateOf yields untested, testing, passes or fails) and Open the failing run (no run id in the read). The old frame’s step count was 4; the app prints the service’s.'),
        note='Planned to Beta: since #1935 the web draws the progress, the bounds and each commit’s state, and a named test covers it. The earlier claim that the service stores the outcome of a bisect, not its progress, is out of date: AutopilotBisect carries the progress while the watch runs.'),
    'watch-reverted': dict(
        pic=_pic_watch_reverted, title='Main broke: reverted automatically (the cause is certain)',
        d=('Beta in the Review tab: once Crew has reverted the cause, the strip is green and says “Main is healthy again at” the time of the reverted row and which task it reverted (“Crew reverted ‘title’ because the failing check fails with it and passes without it.”); '
           'the candidate list is gone. The title comes from the ledger row (AutopilotLogRow.title, the lead thread’s title as it stood then), the one place the read carries a task name; without it the strip says “Crew reverted the merge that broke it.” '
           'Test: ' + _T_WS + ' “says Crew reverted the cause and main is healthy again, with no candidate list”; it asserts the time, the reverted title and the missing list, not the “because” clause (that clause is the code’s fixed text). ' + _WATCH_LIVE + ' '
           'Drawn before and not drawn now, because the read carries none (still Planned in the design): the “Why the cause was certain” evidence (the failing and passing runs with their commands and exits, reproduced twice), which needs those runs on the watch read; '
           '“The revert passes every required check” (5 of 5 on the combined state); the “What happens to the original work” box and its fix brief; Open the revert and Open in Review (no revert id or page). The reverted merge does not show in the queue as Reverted: the tab never builds that state.'),
        note='The picture is the app’s strip only; the evidence panel, the work box and both buttons are not drawn.'),
    'watch-asks': dict(
        pic=_pic_watch_asks, title='Main broke: the cause isn’t certain, so it asks you',
        d=('Beta in the Review tab: when a merge row carries needs_person, the strip says “Main broke at” the time and “Crew is not certain which merge caused it.”, an amber banner “Crew needs you to decide” carries the service’s sentence (here “Main broke after this merge and the cause is not certain.”), '
           'and the candidates are listed, Not tested. The banner has no buttons. The same merge’s card in the queue shows that sentence as its footer. Test: ' + _T_WS + ' “asks the person when Crew is not certain which merge broke main”. ' + _WATCH_LIVE + ' '
           'The Inbox row “Main broke and the cause isn’t certain” (assemble.ts mainItems) is unchanged: its Open is still disabled, tests inbox.test.tsx “lists held commands, the break on main and a background run, ranked, with the one count over all of them” and frames.test.ts “a main row has only a disabled Open”. '
           'Drawn before and not drawn now, because the read carries none: the options Revert the later one, Revert both, Re-run the check and Leave main (no write route is wired and Re-run the check on a break has no screen); and the “What Crew knows” evidence (three runs with their commands and exits), which needs those runs on the watch read.'),
        note='Planned to Beta for the strip, the banner and the candidates; the options and the evidence stay Planned and are not drawn.'),
}

_EXTRA_NOTES = {
    'watch-flaky': ('The app cannot tell this case apart: when Crew is not certain, the Review tab draws watch-asks (the strip, the banner with the service’s sentence, the candidates; ' + _T_WS + ' “asks the person when Crew is not certain which merge broke main”). '
                    'The reasoning drawn here (the check failed once, passed on the re-run, passes without the merge; the three runs) and the options Re-run the check, Revert and Leave main are not in the read: they need the runs and a write route on the watch read. '
                    'This frame also draws the sub-view row and the evidence that the app does not, so it stays Planned.'),
    'watch-flow': 'The after-merge Flow loops are not drawn by the Review tab or by Flow; unchanged and Planned. The Review step here opens the Review tab, which lists the queue only.',
    'review-narrow-window': 'At 640 px the app’s card collapses to the 54 px tier column (review.css container query), but no test covers the width, so this frame stays Planned for layout. The card reads as the app’s card.',
    'review-narrow-panel': 'The panel cards are Planned for layout (no width test) and show the branch as the title; the Merge queue and Digest views drawn beside Review are not in the app. “22 h left” is replaced by the due time the app prints.',
    'review-batch': 'A batch for Low merges is not in the app: the Review tab draws each Low merge as its own card with No review deadline, and “Looks good for all N” and Open are not drawn. The rows’ titles are branches now (the read has no task name). The frame stays Planned.',
    'review-item': 'A merge has no page of its own in the app yet (ReviewTab draws the title as text). The page title is the branch, because the read carries no task name; the builder, the diff, the claims and the cost need fields the read does not carry (diff text, claims with their checks, the builder’s engine and model). Planned.',
    'review-comment': 'Comment is not drawn by the Review tab (no page for a merge). The page title is the branch (the read carries no task name). Planned.',
    'review-revert': 'Revert is not drawn by the Review tab (no page for a merge). The page title is the branch (the read carries no task name). Planned.',
    'review-revert-dependents': 'Revert is not drawn by the Review tab (no page for a merge). The page title is the branch (the read carries no task name); the dependents need a field on the read. Planned.',
    'review-reverted': 'The Review tab never builds a reverted card (liveQueue.ts state is waiting or overdue); the reverted merge is in the watch rows (review_state reverted) and in the watch strip. The title is the branch.',
    'review-overdue': 'The app draws an overdue card with the Overdue tag and “The review window has passed”; the “5 h ago” and “stays here until you look” sentences are not in the read.',
    'review-overdue-high': 'The app draws an overdue card with the Overdue tag and “The review window has passed”; “1 h ago” and the 4-hour window sentence are not drawn.',
    'review-demoted': 'The tab never draws the area marker or the banner (liveQueue.ts sets neither, though the read carries area_modes). The cards read as the app’s cards; the marker and the banner stay Planned.',
    'review-promoted': 'The tab never draws a promoted-area marker. The cards read as the app’s cards; the marker stays Planned.',
    'capacity-sampling': 'A batch with sampling is not in the app; the rows’ titles are branches now (the read carries no task name). Planned.',
    'capacity-over': 'The capacity banner and the “Show all 9” grouping are not drawn by the Review tab (liveQueue.ts sets no banner). The cards read as the app’s cards.',
    'capacity-resumed': 'The capacity banner and the “Show all 6” grouping are not drawn by the Review tab. The cards read as the app’s cards.',
    'escape-create-check': 'The queue cards read as the app’s cards (branch title); the dialog is Planned as before.',
    'escape-create-check-tooling': 'The queue cards read as the app’s cards (branch title); the dialog is Planned as before.',
    'escape-report': 'The queue cards read as the app’s cards (branch title); the dialog is Planned as before.',
}

_CAP_SENTENCES = [
    ('Reviews of what merged are in the Review view, not here (the beta has no Review tab: that view is Planned).',
     'Reviews of what merged are in the Review tab, not here (the app’s Review tab, after Inbox, lists the Review queue; #1930).'),
    ('(the beta has no Review tab, and the app’s Review button is inert)',
     '(the app’s Review tab lists the Review queue only and draws no such banner, and the app’s Review button is inert)'),
    ('Review is Planned in the beta, which opens the log from Settings › Crew › Escapes, so until the Review tab exists Back returns to the page the person came from.',
     'The app’s Review tab (#1930) lists the Review queue only and has no way into the escape log, which the beta opens from Settings › Crew › Escapes, so Back returns to the page the person came from.'),
    ('Once the Review tab exists (Planned: the beta has none) it is the way into the escape log; today the beta enters the log from Settings › Crew › Escapes only.',
     'The app has a Review tab (#1930) that lists the Review queue only; the Escapes section drawn here is Planned, and it is to be the way into the escape log; today the beta enters the log from Settings › Crew › Escapes only.'),
    ('the Review tab (the app’s Crew tabs are Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes) and this Escapes section, which is the way into the log, the possible list and the escape page once the tab exists;',
     'the Escapes section of the Review tab (the app’s Crew tabs are Approvals, Trust, Background, Inbox, Review, Flow, Board, Map and Lanes; the Review tab lists the Review queue only, #1930), which is the way into the log, the possible list and the escape page once the section exists;'),
    ('Planned: the Review queue (the Planned pill on its box): it is not in the beta, so the Review tab has the Escapes section alone and opens on it.',
     'The Review queue box is the app’s queue (Beta, no pill): the Review tab lists Watch on main and the merges above the Escapes section drawn here, which is Planned.'),
    ('The other frames that draw a Review tab (review-queue and the escape frames) keep the Planned pill on the tab because they draw the queue or were drawn before this entry.',
     'The other frames that draw a Review tab keep the Planned pill on the tab when they draw a view the app’s Review tab does not (a sub-view of Autopilot, or the Escapes section); review-queue, review-empty, needs-one-source-review-queue and the watch frames draw the live tab and carry none.'),
    ('The Review tab carries a Planned pill: the beta has no Review tab, and this Escapes section is reached through it once Engineering builds it.',
     'The Review tab carries a Planned pill: the app’s Review tab (#1930) lists the Review queue only, and this Escapes section is reached through it once Engineering builds it.'),
    ('the beta has no Review tab, and this Escapes section is reached through it once Engineering builds it.',
     'the app’s Review tab (#1930) lists the Review queue only, and this Escapes section is reached through it once Engineering builds it.'),
    ('Planned: the Review queue is not in the beta, so the app does not draw this banner there.',
     'Planned: the app’s Review tab (#1930) draws no capacity banner (liveQueue.ts sets none).'),
    ('is Planned because the Review queue is not in the beta, and it is not redrawn here.',
     'is Planned because the app’s Review tab (#1930) draws no capacity banner, and it is not redrawn here.'),
    ('The Review tab in the strip is Planned (the beta has none).',
     'The Review tab in the strip is in the app (#1930) and lists the Review queue only; the Planned pill marks the view drawn inside it.'),
]

_BATCH_ROWS = [('Update the login docs', 'crew/login-docs'), ('Fix a typo in the redirect error', 'crew/error-typo'), ('Add a test for returnTo removal', 'crew/returnto-test'),
               ('Update the Planner API example', 'crew/planner-example')]
_SAMPLING_ROWS = _BATCH_ROWS + [('Rename a test helper', 'crew/test-helper-rename'), ('Fix a broken link in the README', 'crew/readme-link'), ('Update the docs index', 'crew/docs-index'),
                                ('Fix a typo in the feed docs', 'crew/feed-docs-typo'), ('Add a snapshot test for the feed', 'crew/feed-snapshot')]
_PAGE_TITLE = ('Use next in the auth redirect', 'crew/redirect-impl')
_PANEL = [('<b style="font-weight:500;color:var(--t1)">Rotate the signing key</b>', '<b style="font-weight:500;color:var(--t1)">crew/keys-rotate</b>'),
          ('<b style="font-weight:500;color:var(--t1)">Use next in the auth redirect</b>', '<b style="font-weight:500;color:var(--t1)">crew/redirect-impl</b>'),
          ('>22 h left<', '>Review by Sun, Nov 8, 14:32<')]
_STRIP_NOTE = 'The Crew tab strip draws Review between Inbox and Flow, as the app does since #1930 (web/src/product/state/route.ts CREW_TABS; ' + _TESTS_TAB + ').'
_PILL_NOTE = 'The Planned pill on the Review tab stays: this frame draws a view inside the tab that the app’s Review tab (it lists the Review queue only) does not draw.'
_CAP_NOTE = 'A caption sentence that said the beta has no Review tab is corrected: the app has one (#1930), and it lists the Review queue only.'


def _apply217():
    assert len(_IDS217) == len(set(_IDS217)), 'pass217: duplicate ids before'
    for fid in list(_LIVE_FRAMES) + list(_EXTRA_NOTES):
        assert _IDS217.count(fid) == 1, ('pass217: frame not found once', fid)
    stats = {'moved': 0, 'inserted': 0, 'cards': 0, 'titles': 0, 'text': 0, 'box': 0, 'sent': 0}
    changed = pics = 0
    titles_changed = []
    for k, (g, kid, t, d, s) in enumerate(list(SECTIONS)):
        d0, s0, t0 = d, s, t
        live = _LIVE_FRAMES.get(kid)
        flags = []
        if live:
            s = live['pic'](s)
            if live['title']:
                t = live['title']
            d = live['d']
            flags.append(live['note'])
            if kid in _EXTRA_NOTES:
                flags.append(_EXTRA_NOTES[kid])
        else:
            c = {'moved': 0, 'inserted': 0, 'cards': 0}
            s = _strip217(s, c)
            s = _convert_cards217(s, c)
            for key in ('moved', 'inserted', 'cards'):
                stats[key] += c[key]
            for old, new in ((_GEN_OLD, _GEN_NEW), (_ESC_OLD, _ESC_NEW), (_INB_OLD, _INB_NEW)):
                n = s.count(old)
                if n:
                    s = s.replace(old, new)
                    stats['titles'] += n
            for old, new in _PIC_TEXT:
                n = s.count(old)
                if n:
                    s = s.replace(old, new)
                    stats['text'] += n
                    break
            if _BOX_H6.search(s):
                assert s.count(_BOX_SENT[0]) == 1, ('pass217: box sentence', kid)
                s = _BOX_H6.sub('<h6>Review queue</h6>', s).replace(_BOX_SENT[0], _BOX_SENT[1])
                stats['box'] += 1
            old_t = 'Planned: the Review queue is not in the beta; the app draws this banner on the settings sheet instead'
            if old_t in s:
                s = s.replace(old_t, 'Planned: the app’s Review tab draws no capacity banner; the app draws it on the settings sheet instead')
                stats['titles'] += 1
            if kid == 'capacity-sampling':
                for old, new in _SAMPLING_ROWS:
                    assert s.count('<div class="m"><b>' + old + '</b>') == 1, ('pass217: sampling row', old)
                    s = s.replace('<div class="m"><b>' + old + '</b>', '<div class="m"><b>' + new + '</b>')
            if kid == 'review-batch':
                for old, new in _BATCH_ROWS:
                    assert s.count('<b>' + old + '</b>') == 1, ('pass217: batch row', old, s.count('<b>' + old + '</b>'))
                    s = s.replace('<b>' + old + '</b>', '<b>' + new + '</b>')
            if kid in ('review-item', 'review-comment', 'review-revert', 'review-revert-dependents'):
                assert s.count(_PAGE_TITLE[0]) >= 1, ('pass217: page title', kid)
                s = s.replace(_PAGE_TITLE[0], _PAGE_TITLE[1])
            if kid == 'review-narrow-panel':
                for old, new in _PANEL:
                    assert s.count(old) == 1, ('pass217: panel piece', old, s.count(old))
                    s = s.replace(old, new)
            for old, new in _CAP_SENTENCES:
                if old in d:
                    d = d.replace(old, new)
                    stats['sent'] += 1
            strip_changed = (c['moved'] + c['inserted']) > 0
            if strip_changed:
                flags.append(_STRIP_NOTE)
                if 'class="on">Review<span class="cwpv"' in s:
                    flags.append(_PILL_NOTE)
            if d != d0:
                flags.append(_CAP_NOTE)
            if kid in _EXTRA_NOTES:
                flags.append(_EXTRA_NOTES[kid])
        if s == s0 and d == d0 and not flags:
            continue
        if s != s0:
            pics += 1
            assert _balance217(s) == (0, 0), ('pass217: html.parser balance', kid, _balance217(s))
        if live:
            stats['moved'] += 1
            d = d + ' Sample data.'
        added = ' ' + _MARK217 + ' ' + ' '.join(f for f in flags if f) + ' ' + _READ217
        assert '<' not in added and '>' not in added and '—' not in added and ('<' not in d or live is None), ('pass217: caption text', kid)
        d = d + added
        assert d.count(_MARK217) == 1, ('pass217: mark', kid)
        if t != t0:
            titles_changed.append(kid)
        SECTIONS[k] = (g, kid, t, d, s)
        changed += 1
    assert [s[1] for s in SECTIONS] == _IDS217 and len(SECTIONS) == len(_PRE217), 'pass217: ids or order'
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE217:
        if by[old[1]] != old:
            assert _MARK217 in by[old[1]][3], ('pass217: changed section without the mark', old[1])
    for fid in _LIVE_FRAMES:
        assert 'class="on">Review<span class="cwpv"' not in by[fid][4], ('pass217: live frame keeps a tab pill', fid)
    left = [sec[1] for sec in SECTIONS if _GEN_OLD in sec[4] or _ESC_OLD in sec[4] or 'Review is not a tab' in sec[4]]
    assert not left, ('pass217: old pill text left', left)
    print('crew pass 217: %d frames edited (%d pictures; %d strips moved, %d strips given a Review tab, %d cards converted, %d pill titles, %d panel notices, %d boxes, %d caption sentences; titles changed: %s), %d screens, existing ids stable' % (
        changed, pics, stats['moved'], stats['inserted'], stats['cards'], stats['titles'], stats['text'], stats['box'], stats['sent'], ','.join(titles_changed), len(SECTIONS)))


if any(_MARK217 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 217: already applied, nothing to do')
else:
    _apply217()
