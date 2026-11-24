"""Crew pass 151: the 2026-11-24 rulings on KC9 (skill proposals), KC6 (watches) and KC10 (device notifications). KC2 needs no frame change; KC5 is another pass.
Rulings: output/harness-crew/parked-designer.md "RULINGS 2026-11-24". App read only through `git show origin/main:<path>` on repo/orbyn-engineering
(web/src/features/crew/lessons/proposals/*, web/src/features/crew/autopilot/approvals/{WatchPanel,watchModel,BackgroundCreate}.tsx); HEAD never moved.

Executed by crew.py (exec in its namespace, LAST). It CHANGES existing sections, ADDS five (kc9-skill-proposal-review-stale, watch-paused-passing, watch-paused-failing,
watch-paused-could-not-run, watch-failing-baseline) and removes and reorders none of the existing ones.

KC9: (1) approve-failed draws "Nothing was written. Approve or Try again sends the same text once more." (it has a Try again) and review-refused keeps the normal footer:
     both were already drawn so; the captions now say it. (2) rule text says "3 or more active lessons" / "The lessons ..." (sample counts stay). (3) stale: lead sentence bold
     as built; NEW review-stale (Approve off, no Dismiss). (4) the skill card name is plain text in the Proposed and Added groups: no link drawn, said in the captions.
KC6: (5) NEW paused-with-last-result frames. (6) Needs you: watch rows count under the Background chip (3, not 2). (7) watch-setup-template: order and hint confirmed as built.
     (8) NEW watch-failing-baseline. (9) "Open the run": button kept, caption says where it goes and that the run route is needed.
KC10: (10) 3 or more items within 10 seconds become ONE grouped card; one or two show separately (kc10-notify-grouped, kc10-notify-what-notifies).

Every replacement asserts its number of occurrences; sections not named are asserted equal before and after; existing ids and their order are asserted stable.
Idempotent: a second exec finds its marker and does nothing. Alone: python3 kit/fix_crew_pass_151.py
"""
import os as _os
from html.parser import HTMLParser as _HP151

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

if any(_s[1] == 'kc9-skill-proposal-review-stale' for _s in SECTIONS):
    print('crew pass 151: already applied, nothing to do')
else:
    _P1_BEFORE = list(SECTIONS)
    _P1_TOUCHED = set()

    def _p1_k(i):
        for _k, _s in enumerate(SECTIONS):
            if _s[1] == i:
                return _k
        raise AssertionError(('pass151: no section', i))

    def _p1_sub(i, field, old, new, per=1):
        k = _p1_k(i)
        s = list(SECTIONS[k])
        assert s[field].count(old) == per, ('pass151', i, field, s[field].count(old), per, old[:100])
        s[field] = s[field].replace(old, new)
        SECTIONS[k] = tuple(s)
        _P1_TOUCHED.add(i)

    def _p1_note(i, text):
        """Insert a sentence into a caption just before its 'Sample data:' sentence."""
        _p1_sub(i, 3, 'Sample data:', text.strip() + ' Sample data:')

    def _p1_rep(s, old, new):
        assert s.count(old) == 1, ('pass151 rep', s.count(old), old[:90])
        return s.replace(old, new)

    def _p1_pic(i):
        return SECTIONS[_p1_k(i)][4]

    # ================================================================ KC9
    P = 'kc9-skill-proposal-'
    _FAILED_FOOT = 'Nothing was written. Approve or Try again sends the same text once more.'
    _t = _p1_pic(P + 'approve-failed')
    assert _t.count(_FAILED_FOOT) == 1 and _t.count('Try again') == 2     # the banner button and the footer sentence
    _t = _p1_pic(P + 'review-refused')
    assert _FAILED_FOOT not in _t and 'Approve saves the skill in skills-local on this device' in _t and 'Try again' not in _t
    _p1_note(P + 'approve-failed', 'Footer, ruled in pass 151: “' + _FAILED_FOOT + '” It is drawn only where a Try again exists, which is this frame. If the service did not answer, the write may or may not have happened, and the built footer says that instead (not drawn).')
    _p1_note(P + 'review-refused', 'Footer, ruled in pass 151: the scan refusal has no Try again, so it keeps the normal footer (“Approve saves the skill in skills-local …”); you edit the text and press Approve again. “Nothing was written …” belongs to kc9-skill-proposal-approve-failed.')

    # (2) the rule is 3 or more; the counts drawn are the sample's
    _p1_sub(P + 'card', 3, 'Three active lessons of one repository with the same source (repeated failure), check kind (unit test) and path class (web/nav) made one proposal.',
            '3 or more active lessons of one repository with the same source (repeated failure), check kind (unit test) and path class (web/nav) make one proposal (the sample has 3).')
    _p1_sub(P + 'card', 3, '“Based on 3 lessons” with the three lessons listed',
            '“Based on 3 active lessons with the same source, check kind and path class” (the number is how many lessons it has) with its lessons listed')
    _p1_sub(P + 'card-narrow', 3, 'The three lessons fold behind “Show the 3 lessons”', 'The lessons fold behind “Show the 3 lessons” (3 in the sample)')
    _p1_sub(P + 'review', 3, 'the three lessons it is based on', 'the lessons it is based on')
    _p1_sub(P + 'approved', 3, 'and the three lessons it came from carry', 'and the lessons it came from carry')
    _p1_sub(P + 'approved', 4, 'The three lessons it came from stay here', 'The lessons it came from stay here')
    _p1_sub(P + 'dismiss-confirm', 4, 'The three lessons it was based on stay as they are.', 'The lessons it was based on stay as they are.')
    _p1_sub(P + 'skill-added', 3, 'the three lessons it came from', 'the lessons it came from')
    _p1_note(P + 'none', 'Rule wording, ruled in pass 151: “3 or more active lessons”.')

    # (3) stale: the lead sentence is bold as built; the review page is its own frame
    _p1_sub(P + 'stale', 3, 'in an amber note, lists the 2 that remain', 'in an amber note whose first sentence is bold (as built), lists the 2 that remain')
    _p1_sub(P + 'stale', 3, 'Review and Dismiss still work, so the text can be read and the proposal cleared.',
            'Review and Dismiss still work, so the text can be read and the proposal cleared. Review opens kc9-skill-proposal-review-stale, which has no Dismiss: you go back to the list to dismiss it.')

    _rev = SECTIONS[_p1_k(P + 'review')]
    _pic = _rev[4]
    _BANNER = ('<div class="cwbn " style="margin:0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><span><b>Nothing is installed or enabled until you press Approve.</b> '
               'Until then <span style="white-space:nowrap">skills-local</span> is unchanged: the skill is not listed and not used.</span></div>')
    _STALE_NOTE = ('<div class="fbx amber" role="status" style="flex-direction:row;gap:8px;align-items:flex-start;font-size:12.5px;color:var(--t1)">'
                   '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
                   '<span><b style="font-weight:500">This proposal is stale:</b> it now rests on 2 lessons and needs 3. Go back to dismiss it.</span></div>')
    _pic = _p1_rep(_pic, _BANNER, _STALE_NOTE)
    _U1 = '<u style="text-underline-offset:2px;color:var(--t1)">%s</u>'
    _BASED = '<b>' + _U1 % 'Task 5b2d8a3 and 1 more' + ' · ' + _U1 % 'Task 8c1d4f6' + ' · ' + _U1 % 'Task 3e6a9b0 and 1 more' + ' (3 lessons)</b>'
    _pic = _p1_rep(_pic, _BASED, '<b>' + _U1 % 'Task 5b2d8a3 and 1 more' + ' · ' + _U1 % 'Task 8c1d4f6' + ' <span style="color:var(--t3);font-weight:400">(2 lessons now, 3 when it was proposed)</span></b>')
    _FOOT = ('<span style="color:var(--t3);font-size:12px;flex:1;min-width:200px">Approve saves the skill in skills-local on this device and lists it on the Skills page as Personal. '
             "Available to engines through Orbyn's skills tools. Applies to all your projects. Added to the Default selection. Cancel leaves the proposal where it is.</span>")
    _pic = _p1_rep(_pic, _FOOT, '')                         # as built: no footer sentence while Approve is off
    _pic = _p1_rep(_pic, '<span class="btn" role="button">Approve</span>', '<span class="btn" role="button" aria-disabled="true" style="opacity:.5">Approve</span>')
    assert 'Nothing is installed' not in _pic and 'Dismiss' not in _pic
    _cap = _rev[3]
    _b = _cap.index('It is meant to be the person’s decision alone')
    _STALE_CAP = ('Planned, not built: the full review of a stale proposal, opened from Review on the stale card (kc9-skill-proposal-stale). Ruled in pass 151. The blue “Nothing is installed …” line is replaced by one amber note whose first sentence is bold: '
                  '“This proposal is stale: it now rests on 2 lessons and needs 3. Go back to dismiss it.” Approve is off (drawn dimmed on purpose) and there is no Dismiss on this page, so the note says where to dismiss it. '
                  'You can still read the text and edit it; the sentence beside Approve is not drawn while Approve is off. “Based on” lists the 2 lessons that remain and says there were 3. '
                  'The built page (SkillProposalPage.tsx) draws a different sentence in this note today (“Approve is off: a lesson it was based on was deleted or turned off. You can still read the text; go back to dismiss it.”); the ruled words are the design. ')
    _NEWF = [('32. Lessons', P + 'review-stale', 'Settings › Crew › Proposed skill: stale, Approve is off (Planned)', _STALE_CAP + _cap[_b:], _pic)]
    _pos = _p1_k(P + 'stale') + 1
    SECTIONS[_pos:_pos] = _NEWF

    # (4) the skill card's name is plain text in the Proposed and Added groups
    for _i in (P + 'skills-item', 'kc9-skills-added-group', 'kc9-skills-added-group-narrow'):
        _t = _p1_pic(_i)
        for _nm in ('redirect-checks', 'date-format-checks'):
            if '<b>%s</b>' % _nm in _t:
                assert '<a ' not in _t.split('<b>%s</b>' % _nm)[0][-200:] and '<u' not in _t.split('<b>%s</b>' % _nm)[0][-60:]
        _p1_note(_i, 'Card name, ruled in pass 151: plain text, not a link (the card as a whole is what opens the skill).')

    # ================================================================ KC6
    # (6) the Background chip counts the watch rows: 3, as the inbox does
    _p1_sub('watch-needsyou', 4, '<span class="fil">Background 2</span>', '<span class="fil">Background 3</span>')
    _p1_sub('watch-needsyou', 3, 'so the inbox now counts 3.',
            'so the inbox now counts 3. There is no filter chip of its own for a watch (ruled in pass 151): the two watch rows count under the Background chip, so Needs you 3 and Background 3 agree with the sidebar and the tab (needsyou-background, with no watch row, still draws 2).')
    # (7) the template picker and the budget hint, as built
    _p1_note('watch-setup-template', 'Confirmed in pass 151 against the built form (BackgroundCreate.tsx): the Template picker and the budget sit after “When it turns failing”, and the hint reads “Budget for each run the watch starts.” as drawn.')
    # (9) Open the run
    _p1_sub('watch-failing-template', 3, 'and has one action, Open the run.',
            'and has one action, Open the run. Ruled in pass 151: the button stays; it opens the run’s own page in Background › Recent runs, and that needs the run route (#1354, Planned). Until then the app returns to the list (the built “Background crews” back link).')
    # pointers to the new frames
    _p1_sub('watch-paused', 3, 'The change list has the row for the person’s turn-off.',
            'The change list has the row for the person’s turn-off. This frame draws the rules of a pause at length. The banner a paused watch with a last result draws, ruled in pass 151, is the short one in watch-paused-passing, watch-paused-failing and watch-paused-could-not-run.')
    _p1_sub('watch-failing', 3, 'The row resolves itself when a check passes (watch-recovered).',
            'The row resolves itself when a check passes (watch-recovered). This is a change from Passing. A first check that fails is not this: it is recorded as the baseline and raises nothing (watch-failing-baseline).')

    def _p1_cap(base, middle):
        c = SECTIONS[_p1_k(base)][3]
        a = c.index('none of it is built. ') + len('none of it is built. ')
        b = c.index('Sample data: names')
        return c[:a] + middle + ' ' + c[b:]

    _ROWS = 'grid-template-columns:minmax(0,1fr) minmax(0,1.25fr) 60px minmax(0,1.7fr)'
    _LIST_ROW0 = '<div class="apmq" style="%s">' % _ROWS
    _OFFROW = (_LIST_ROW0 + '<span>%s</span><span>Turned off by you</span><span style="font-family:var(--mono)">—</span><span>No more checks.</span></div>')
    _ONCHIP = '<span class="st ok"><i class="sd"></i>On</span><span class="ghost" style="height:26px;font-size:12px">Turn off</span>'
    _OFFCHIP = '<span class="st neutral"><i class="sd"></i>Off</span><span class="ghost" style="height:26px;font-size:12px">Turn on</span>'
    _NEXT_OFF = '<span>Next check</span><b>None while it is off</b>'
    _PAUSED_CHIP = '<span class="st planned" style="margin-left:0">Paused</span>'

    def _paused_banner(when, state):
        return '<div class="fbx"><h6>Paused</h6><p>Last check %s: %s. Resume to check again.</p></div>' % (when, state)

    def _first_row(pic, row):
        i = pic.index(_LIST_ROW0)
        return pic[:i] + row + pic[i:]

    # ---- paused, last result passing (cut from watch-passing)
    _pc = _p1_pic('watch-passing')
    _pc = _p1_rep(_pc, '<span class="st ok"><i class="sd"></i>Passing</span>', _PAUSED_CHIP)
    _pc = _p1_rep(_pc, _ONCHIP, _OFFCHIP)
    _pc = _p1_rep(_pc, '<div class="fbx"><h6>Passing</h6><p>The last check exited 0. A watch is quiet while the result stays the same: nothing is raised and no run starts. Its first check, on Thu 5 Nov, was a baseline: recorded, never raised.</p></div>',
                  _paused_banner('Fri 6 Nov, 10:02', 'passing'))
    _pc = _p1_rep(_pc, '<span>Next check</span><b>Fri 6 Nov, 11:02</b>', _NEXT_OFF)
    _pc = _first_row(_pc, _OFFROW % 'Fri 6 Nov, 10:40')
    _paused_passing = _p1_rep(_pc, 'height:780px', 'height:820px')
    # ---- paused, last result failing (cut from watch-failing)
    _pc = _p1_pic('watch-failing')
    _pc = _p1_rep(_pc, '<span class="st err"><i class="sd"></i>Failing</span>', _PAUSED_CHIP)
    _pc = _p1_rep(_pc, _ONCHIP, _OFFCHIP)
    _FAIL_BANNER = ('<div class="fbx amber"><h6>Failing: raised in Needs you</h6><p>It turned failing on Sat 7 Nov at 14:02: the check exited 1 and the one before it exited 0. That change was raised once, in Needs you, at 14:02. '
                    'The row resolves itself when a check passes.</p><div style="margin-top:6px"><span class="btn" style="height:26px;font-size:12px">Open in Needs you</span></div></div>')
    _pc = _p1_rep(_pc, _FAIL_BANNER, _paused_banner('Sat 7 Nov, 14:02', 'failing'))
    _pc = _p1_rep(_pc, '<span>Next check</span><b>Sat 7 Nov, 15:02</b>', _NEXT_OFF)
    _pc = _first_row(_pc, _OFFROW % 'Sat 7 Nov, 14:40')
    _paused_failing = _p1_rep(_pc, 'height:970px', 'height:1010px')
    # ---- paused, last result could not run (cut from watch-command-error)
    _pc = _p1_pic('watch-command-error')
    _pc = _p1_rep(_pc, '<span class="st warn">Could not run</span>', _PAUSED_CHIP)
    _pc = _p1_rep(_pc, _ONCHIP, _OFFCHIP)
    _pc = _p1_rep(_pc, '<div class="fbx"><h6>Could not run: timed out</h6><p>The checks at 00:02, 06:02 and 12:02 were each cut off after 5 minutes. This is not a failing result: the last result stays Passing. After the third in a row it raised one row in Needs you, at 12:02; later errors update that row and do not add another. The next check is at 18:02.</p></div>',
                  _paused_banner('Sat 7 Nov, 12:02', 'could not run'))
    _pc = _p1_rep(_pc, '<span>Next check</span><b>Sat 7 Nov, 18:02</b>', _NEXT_OFF)
    _pc = _p1_rep(_pc, '<span>Needs you</span><b>One row, raised at 12:02, updated at each later check</b>', '<span>Needs you</span><b>One row, raised at 12:02</b>')
    _pc = _first_row(_pc, _OFFROW % 'Sat 7 Nov, 12:40')
    _paused_cnr = _p1_rep(_pc, 'height:850px', 'height:890px')

    _PAUSED_MID = ('Planned, not built: a watch that is off after a check has already read a result. Ruled in pass 151. The banner has the title “Paused” and one line; read together they are '
                   '“Paused. Last check <time>: <state>. Resume to check again.” The chip is Paused and the switch reads Off, with Turn on. The banner is plain, not amber, and has no action: nothing is raised or resolved while it is off. '
                   'The facts box keeps the last check and says there is no next check; the change list gains the person’s turn-off at the top.')
    _G22 = '22. Digest, trust and background crews'
    _NEWW = [
        (_G22, 'watch-paused-passing', 'A watch that is paused: its last check passed',
         _p1_cap('watch-paused', _PAUSED_MID + ' This one last passed (exit 0). Cut from watch-passing.'), _paused_passing),
        (_G22, 'watch-paused-failing', 'A watch that is paused: its last check failed',
         _p1_cap('watch-paused', _PAUSED_MID + ' This one last failed (exit 1) and had raised its row in Needs you; the banner says no more than the state. Cut from watch-failing. The built page says “Paused: it is off” and a longer sentence today (watchModel.ts); the ruled words are the design.'), _paused_failing),
        (_G22, 'watch-paused-could-not-run', 'A watch that is paused: its last check could not run',
         _p1_cap('watch-paused', _PAUSED_MID + ' This one last could not run (timed out, no exit code); that is not a change of result, so the state word is “could not run”. Cut from watch-command-error.'), _paused_cnr),
    ]
    _gi = _p1_k('watch-paused') + 1
    SECTIONS[_gi:_gi] = _NEWW
    # ---- the first check failed: the baseline (cut from watch-failing)
    _pc = _p1_pic('watch-failing')
    _pc = _p1_rep(_pc, _FAIL_BANNER, '<div class="fbx amber"><h6>Failing: baseline</h6><p>First check failed. It is recorded as the baseline and does not raise. It raises if the check passes and then fails again.</p></div>')
    _i0 = _pc.index(_LIST_ROW0)
    _i1 = _pc.index('</div></div></div></main>')       # the end of the change list
    _BASE_ROW = (_LIST_ROW0 + '<span>Sat 7 Nov, 14:02</span><span>Baseline: Failing</span><span style="font-family:var(--mono)">1</span><span>Recorded. A first check never raises.</span></div>')
    assert _pc[_i0:_i1].count('apmq') == 4 and _pc[_i1:].startswith('</div></div></div></main>')
    _pc = _pc[:_i0] + _BASE_ROW + _pc[_i1:]
    _pc = _p1_rep(_pc, 'height:970px', 'height:880px')
    _NEWB = (_G22, 'watch-failing-baseline', 'A watch whose first check failed: recorded, not raised',
             _p1_cap('watch-failing', 'Planned, not built: the first check after a watch is turned on failed. Ruled in pass 151. It is the baseline: recorded as Failing, and it raises nothing, so the banner has no Needs you action and the change list has only the baseline row '
                     '(“Baseline: Failing”, exit 1, “Recorded. A first check never raises.”). The banner reads: “First check failed. It is recorded as the baseline and does not raise. It raises if the check passes and then fails again.” '
                     'The title “Failing: baseline” is the built page’s own; the ruled sentence is the design (the built text is longer). The page keeps the exit code and the redacted tail of the latest output. Cut from watch-failing.'), _pc)
    _gi = _p1_k('watch-failing') + 1
    SECTIONS[_gi:_gi] = [_NEWB]

    # ================================================================ KC10
    _G = 'kc10-notify-grouped'
    _p1_sub(_G, 3, 'When several items first need the person within one short wait window, they are one card, not several:',
            'When 3 or more items first need the person within 10 seconds, they are one card, not several (ruled in pass 151):')
    _p1_sub(_G, 3, 'it waits for the window (10 seconds is the proposal), so a burst is counted whole', 'it waits for the window (10 seconds, as ruled), so a burst is counted whole')
    _p1_sub(_G, 3, 'A window with one item sends that item’s own card as drawn in the other frames; two or more become one grouped card (the number at which to group is an open question for Engineering 3; two is drawn).',
            'A window with one or two items sends each item’s own card as drawn in the other frames (one card each, never a group of two); 3 or more become one grouped card. This frame draws 5.')
    _W = 'kc10-notify-what-notifies'
    _p1_sub(_W, 3, 'The sample hours are examples.',
            'One more rule, ruled in pass 151, is a line under “The rule”: items that first need you within 10 seconds of each other become ONE grouped card when there are 3 or more (kc10-notify-grouped), and show their own cards when there are one or two. The sample hours are examples.')
    _p1_sub(_W, 4, '<li>An item already waiting when Orbyn starts is not news.',
            '<li>Items that first need you within 10 seconds of each other: 3 or more are one grouped card (kc10-notify-grouped); one or two each raise their own card.</li><li>An item already waiting when Orbyn starts is not news.')
    _p1_sub(_G, 4, '<div class="cwcap">They are marked told. None of them raises its own card later, and a sixth that first needs you after the wait window raises its own.</div>',
            '<div class="cwcap">They are marked told. None of them raises its own card later, and a sixth that first needs you after the wait window raises its own. With one or two items in the window there is no group: each raises its own card.</div>')

    # ================================================================ checks
    _ADDED = {f[1] for f in _NEWF + _NEWW + [_NEWB]}
    assert len(_ADDED) == 5
    _before_ids = [s[1] for s in _P1_BEFORE]
    _after_ids = [s[1] for s in SECTIONS if s[1] not in _ADDED]
    assert _before_ids == _after_ids, 'pass151: ids or order of existing sections changed'
    assert len(SECTIONS) == len(_P1_BEFORE) + 5 and len({s[1] for s in SECTIONS}) == len(SECTIONS)
    _byid = {s[1]: s for s in _P1_BEFORE}
    for _s in SECTIONS:
        if _s[1] in _ADDED:
            continue
        if _s[1] in _P1_TOUCHED:
            assert _s != _byid[_s[1]], ('pass151: listed but unchanged', _s[1])
            assert _s[:3] == _byid[_s[1]][:3], ('pass151: group, id or title of an existing section changed', _s[1])
        else:
            assert _s == _byid[_s[1]], ('pass151: an unlisted section changed', _s[1])
    _PICTURE_CHANGED = {'watch-needsyou', 'kc9-skill-proposal-approved', 'kc9-skill-proposal-dismiss-confirm', 'kc10-notify-grouped', 'kc10-notify-what-notifies'}
    assert {i for i in _P1_TOUCHED if SECTIONS[_p1_k(i)][4] != _byid[i][4]} == _PICTURE_CHANGED, 'pass151: the set of changed pictures is not the intended one'
    for _s in SECTIONS:
        if _s[1].startswith('kc9-skill'):
            for _bad in ('Three active lessons', 'the three lessons', 'The three lessons'):
                assert _bad not in _s[3] and _bad not in _s[4], ('pass151: left over', _s[1], _bad)
    for _f in _NEWF + _NEWW + [_NEWB]:
        assert '—' not in _f[3] and '—' not in _f[2], ('pass151: em dash in a caption or title', _f[1])
    _fb = _p1_pic('watch-failing-baseline')
    assert 'Open in Needs you' not in _fb and 'Open the run' not in _fb
    assert 'First check failed. It is recorded as the baseline and does not raise. It raises if the check passes and then fails again.' in _fb
    for _i in ('watch-paused-passing', 'watch-paused-failing', 'watch-paused-could-not-run'):
        _t = _p1_pic(_i)
        assert 'Open in Needs you' not in _t and 'Turn on</span>' in _t and 'Resume to check again.</p>' in _t and 'None while it is off' in _t
    assert 'This proposal is stale:</b> it now rests on 2 lessons and needs 3. Go back to dismiss it.' in _p1_pic('kc9-skill-proposal-review-stale')

    class _Bal1(_HP151):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'source'}

        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.st = []
            self.bad = 0

        def handle_starttag(self, tag, attrs):
            if tag not in self.VOID:
                self.st.append(tag)

        def handle_startendtag(self, tag, attrs):
            pass

        def handle_endtag(self, tag):
            if tag in self.VOID:
                return
            if self.st and self.st[-1] == tag:
                self.st.pop()
            else:
                self.bad += 1

    for _i in sorted(_ADDED | _P1_TOUCHED):
        _b = _Bal1()
        _b.feed(_p1_pic(_i))
        if _i in _byid:
            _b0 = _Bal1()
            _b0.feed(_byid[_i][4])
            assert (len(_b.st), _b.bad) <= (len(_b0.st), _b0.bad), ('pass151: balance got worse', _i)
        else:
            assert not _b.st and not _b.bad, ('pass151: unbalanced', _i, _b.st[-3:], _b.bad)
    print('crew pass 151: changed %d sections (%d pictures), added %d (%s); screens %d' % (len(_P1_TOUCHED), len(_PICTURE_CHANGED), len(_ADDED), ', '.join(sorted(_ADDED)), len(SECTIONS)))
