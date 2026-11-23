"""Crew pass 145: the lead's KC9 rulings on kc9-skill-proposal-* (merged #509) and the KC10 click line on kc10-notify-merge and kc10-notify-review.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (docs/crew.md rows KC9 and KC10, crates/orbynd/src/main.rs, docs/architecture.md skills); HEAD never moved.

Executed by crew.py (exec in its namespace, LAST). It CHANGES existing sections and adds, removes and reorders none.

Task A, KC9 rulings:
  1. "Same pattern" = 3 or more ACTIVE lessons of ONE repository with the same source, check kind and path class, decided in code with no model. The three sample lessons are now three
     repeated failures (unit test, web/nav) instead of a failure, an escape and a correction, so the picture obeys the rule.
  2. The proposal text comes from a FIXED TEMPLATE (no model) and is editable before Approve; the card and review say so; "Drafted by Crew" is gone.
  3. A stale proposal stays with Approve off (as drawn; the caption now says it is ruled).
  4. A lesson that became a skill shows "Now a skill" (was "Became a skill") and stops entering briefs while the skill exists.
  5. No Needs you row (as drawn).
  6. Approve writes to a device-local PERSONAL skills area, never a Git library: no catalog line, no skills/<name>/SKILL.md path, no repository scope; "Applies to all your projects" and the
     skill joins the Default selection; the Skills page labels it Personal and "Added from lessons". Engineering 4 settled the write location: a device-local area named 'skills-local', never the Git library. Native engines do NOT find
     these skills by themselves in v1; they reach them through Orbyn\'s skills tools (search and load). No frame says an engine loads a skill automatically.
Task B, KC10: a click opens the Merge / Review queue AND scrolls to the item; the card never approves.

Every replacement asserts the number of occurrences per section; sections not named are asserted equal before and after; ids, order and count are asserted stable.
Idempotent: a second exec finds its marker and does nothing. Alone: python3 kit/fix_crew_pass_145.py
"""
import os as _os
import re as _re145
from html.parser import HTMLParser as _HP145

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

if any(_s[1] == 'kc9-skill-proposal-approved' and 'Now a skill' in _s[4] for _s in SECTIONS):
    print('crew pass 145: already applied, nothing to do')
else:
    _P5_BEFORE = list(SECTIONS)
    _P5_TOUCHED = set()

    def _p5_k(i):
        for _k, _s in enumerate(SECTIONS):
            if _s[1] == i:
                return _k
        raise AssertionError(('pass145: no section', i))

    def _p5_sub(ids, field, old, new, per=1):
        """Replace `old` by `new` in field 3 (caption) or 4 (picture) of each id; each id must hold exactly `per` occurrences
        per listing (an id listed twice, for example in a list group and a mini-row group, must hold it twice)."""
        for i in dict.fromkeys(ids):
            k = _p5_k(i)
            s = list(SECTIONS[k])
            per_i = per * ids.count(i)
            assert s[field].count(old) == per_i, ('pass145', i, field, s[field].count(old), per_i, old[:100])
            s[field] = s[field].replace(old, new)
            SECTIONS[k] = tuple(s)
            _P5_TOUCHED.add(i)

    P = 'kc9-skill-proposal-'
    SENT145 = "Available to engines through Orbyn\'s skills tools. Applies to all your projects. Added to the Default selection."
    _ALL = [P + x for x in ('card', 'card-narrow', 'review', 'review-narrow', 'review-refused', 'confirm', 'approving', 'approved', 'approve-failed',
                            'dismiss-confirm', 'dismissed', 'stale', 'none', 'skills-item', 'skill-added')]
    assert _ALL == [_s[1] for _s in SECTIONS if _s[1].startswith(P)] and len(_ALL) == 15
    _WIDE_LIST = [P + x for x in ('card', 'confirm', 'dismiss-confirm', 'dismissed', 'stale', 'none', 'approved')]   # the Lessons list (wide)
    _NARROW_LIST = [P + 'card-narrow']
    _MINI = [P + x for x in ('card', 'confirm', 'dismiss-confirm', 'stale')]      # the lesson rows inside the proposal card (stale shows 2)
    _MINI3 = [P + x for x in ('card', 'confirm', 'dismiss-confirm')]
    _CARD = [P + x for x in ('card', 'card-narrow', 'confirm', 'dismiss-confirm', 'stale')]
    _REVIEW = [P + x for x in ('review', 'review-narrow', 'review-refused', 'approving', 'approve-failed')]
    _U = '<u style="text-underline-offset:2px;color:var(--t1)">%s</u>'

    # ================================================================ captions common to all 15
    _p5_sub(_ALL, 3, 'nothing is added to the skills workspace, listed or used on its own. ',
            'nothing is added to skills-local, listed or used on its own. The proposal text comes from a fixed template, not a model, and you can edit it before Approve. ')
    _p5_sub(_ALL, 3, 'Sample data: the repository, lessons, skill, counts and dates are examples. ',
            'Lead rulings applied in pass 145. Sample data: the repository, lessons, skill, counts and dates are examples. ')
    _p5_sub(_ALL, 3, 'web/src/features/skills/SkillsPage.tsx (the Skills page lists the skills workspace as read-only cards, every one “Built in”, and a skill’s own page), ',
            'web/src/features/skills/SkillsPage.tsx (the Skills page lists skills as read-only cards, every one “Built in”, and a skill’s own page), ')
    _p5_sub(_ALL, 3, 'crates/orbyn-core/src/tools/skills.rs (a skill is a folder skills/&lt;name&gt;/SKILL.md whose name line must match its entry in skills/catalog.json, or it is not listed; nothing writes a skill today), '
            'crates/orbyn-core/src/project/workspace.rs (the skills workspace is a Git folder; a move or swap refuses local edits).',
            'crates/orbyn-core/src/tools/skills.rs (how built-in skills are read; nothing writes a skill today). '
            'The app has no such area yet. Engineering 4 settled it: a device-local area named skills-local, never the Git library. Native engines do not find these skills by themselves in v1; they reach them through Orbyn’s skills tools (search and load).')

    # ================================================================ the three sample lessons: one source, one check kind, one path class
    _p5_sub(_WIDE_LIST + _NARROW_LIST + _MINI, 4, 'failed on auth-paths before', 'failed on web/nav before')
    _p5_sub(_WIDE_LIST + _NARROW_LIST + _MINI, 4, 'A change like web/nav escaped: old returnTo links', 'Checks like a unit test failed on web/nav before: old returnTo links')
    _p5_sub(_WIDE_LIST + _NARROW_LIST + _MINI3, 4, 'Keep the redirect check in web/nav/redirect.ts, not in the login page.',
            'Checks like a unit test failed on web/nav before: a login link kept a returnTo from another host.')
    _p5_sub(_WIDE_LIST + _NARROW_LIST, 4, '<span class="apchip no">Confirmed escape</span>', '<span class="apchip ">Repeated failure</span>')
    _p5_sub(_MINI, 4, '<span class="apchip no" style="flex:none">Confirmed escape</span>', '<span class="apchip " style="flex:none">Repeated failure</span>')
    _p5_sub(_WIDE_LIST, 4, (_U % 'Rename the legacy returnTo helper') + '<br>Escape log · confirmed by you</small>', (_U % 'Task 8c1d4f6') + '<br>Use next in the nav cleanup</small>')
    _p5_sub(_NARROW_LIST, 4, (_U % 'Rename the legacy returnTo helper') + ' · Escape log · confirmed by you</small>', (_U % 'Task 8c1d4f6') + ' · Use next in the nav cleanup</small>')
    _p5_sub(_MINI + _REVIEW + [P + 'skill-added'], 4, _U % 'Rename the legacy returnTo helper', _U % 'Task 8c1d4f6')
    _p5_sub(_WIDE_LIST, 4, '<span class="apchip dim">Your correction</span><small>' + (_U % 'Task 91c4e07') + '<br>Your override · Fix login redirect</small>',
            '<span class="apchip ">Repeated failure</span><small>' + (_U % 'Task 3e6a9b0 and 1 more') + '<br>Use next in Fix login redirect</small>')
    _p5_sub(_NARROW_LIST, 4, '<span class="apchip dim">Your correction</span><span class="apchip ">This repository</span></div><small>Learned Sat 7 Nov, 16:30 · Not used yet</small><small>'
            + (_U % 'Task 91c4e07') + ' · Your override · Fix login redirect</small>',
            '<span class="apchip ">Repeated failure</span><span class="apchip ">This repository</span></div><small>Learned Sat 7 Nov, 16:30 · Not used yet</small><small>'
            + (_U % 'Task 3e6a9b0 and 1 more') + ' · Use next in Fix login redirect</small>')
    _p5_sub(_MINI3, 4, '<span class="apchip dim" style="flex:none">Your correction</span>', '<span class="apchip " style="flex:none">Repeated failure</span>')
    _p5_sub(_MINI3, 4, (_U % 'Task 91c4e07') + ' · Sat 7 Nov, 16:30</small>', (_U % 'Task 3e6a9b0 and 1 more') + ' · Sat 7 Nov, 16:30</small>')
    _p5_sub(_REVIEW, 4, (_U % 'Task 91c4e07') + ' (3 lessons)', (_U % 'Task 3e6a9b0 and 1 more') + ' (3 lessons)')
    _p5_sub([P + 'skill-added'], 4, (_U % 'Task 91c4e07') + '</b></div><p class="t2"', (_U % 'Task 3e6a9b0 and 1 more') + '</b></div><p class="t2"')
    for _lab in ('Confirmed escape', 'Your correction'):
        _p5_sub([P + 'skill-added'], 4, '<span style="flex:none;width:130px">%s</span>' % _lab, '<span style="flex:none;width:130px">Repeated failure</span>')
    # ================================================================ the skill text (fixed template) and its counts
    _OLD_L = ['A redirect that followed an outside target failed the auth-paths checks before.', '2. Keep the check in web/nav/redirect.ts, not in the login page.',
              'Drafted by Crew from 3 lessons learned in orbyn-engineering.']
    _NEW_L = ['A redirect that followed an outside target failed the web/nav checks before.',
              '2. Drop a returnTo that points to another host. A login link that kept one failed the web/nav checks before.',
              'Filled in from a fixed template, using 3 lessons from orbyn-engineering.']
    _delta = sum(len(n) - len(o) for o, n in zip(_OLD_L, _NEW_L))
    for _o, _n in zip(_OLD_L, _NEW_L):
        _p5_sub(_REVIEW, 4, _o, _n)
    for _i in _REVIEW:
        _k = _p5_k(_i)
        _s = list(SECTIONS[_k])
        _m = _re145.findall(r'(\d+) lines · (\d+) characters', _s[4])
        assert len(_m) == 1, ('pass145 counts', _i, _m)
        _s[4] = _s[4].replace('%s lines · %s characters' % _m[0], '%s lines · %d characters' % (_m[0][0], int(_m[0][1]) + _delta))
        SECTIONS[_k] = tuple(_s)

    for _i in _ALL:
        for _bad in ('Confirmed escape', 'auth-paths', 'Escape log', 'Rename the legacy returnTo helper'):
            assert _bad not in SECTIONS[_p5_k(_i)][4], ('pass145: sample lesson left over', _i, _bad)

    # ================================================================ the proposal card (card, narrow, confirm, dismiss, stale): pattern, scope, place, template
    _p5_sub([P + x for x in ('card', 'card-narrow', 'confirm', 'dismiss-confirm')], 4, '<b>3 lessons with the same pattern: redirects and returnTo links</b>',
            '<b>3 active lessons with the same source, check kind and path class <span style="color:var(--t3);font-weight:400">(repeated failure · unit test · web/nav)</span></b>')
    _REPOCHIP = '<span class="apchip ">This repository</span> <span style="color:var(--t3)">orbyn-engineering</span>'
    _MONO = '<span style="font-family:var(--mono);font-size:11.5px">skills/redirect-checks/SKILL.md</span>'
    _APPLIES = ('<span>Applies to</span><b>All your projects <span style="color:var(--t3);font-weight:400">· joins the Default selection</span></b>')
    _p5_sub(_CARD, 4, '<span>Applies to</span><b>' + _REPOCHIP + '</b><span>Would be saved as</span><b>' + _MONO + ' in the skills workspace</b>',
            _APPLIES + '<span>Would be saved in</span><b>skills-local <span style="color:var(--t3);font-weight:400">(device-local)</span></b>')
    _p5_sub(_CARD, 4, 'Until then the skills workspace is unchanged.</span><span>Crew is meant to scan',
            'Until then <span style="white-space:nowrap">skills-local</span> is unchanged.</span><span>The text is filled in from a fixed template, not written by a model, and you can edit it before you approve.</span><span>Crew is meant to scan')
    _p5_sub([P + 'stale'], 4, '<b style="font-weight:500">Based on 2 lessons now: needs 3.</b> A lesson it was based on was deleted, so the pattern no longer has three.',
            '<b style="font-weight:500">Based on 2 active lessons now: needs 3.</b> A lesson it was based on was deleted or turned off, so the pattern no longer has three active ones.')

    _p5_sub([P + 'stale'], 4, '<b>2 lessons now <span style="color:var(--t3)">(3 when it was proposed)</span></b>', '<b>2 active lessons now <span style="color:var(--t3)">(3 when it was proposed)</span></b>')
    # in the stale frame the third lesson is the one that dropped out: it is drawn turned off in the list, as the Off lesson below it is
    _p5_sub([P + 'stale'], 4, '<div style="color:var(--t1)">Checks like a unit test failed on web/nav before: a login link kept a returnTo from another host.</div>',
            '<div style="color:var(--t2)"><span class="apchip dim" style="margin-bottom:4px">Off</span><br>Checks like a unit test failed on web/nav before: a login link kept a returnTo from another host.</div>')

    # ================================================================ the review pages
    _p5_sub(_REVIEW, 4, '<span>Applies to</span><b>' + _REPOCHIP + '</b><span>Will be saved as</span><b>' + _MONO + ' in the skills workspace, with one line for it in '
            '<span style="font-family:var(--mono);font-size:11.5px">skills/catalog.json</span></b>',
            _APPLIES + '<span>Will be saved in</span><b>skills-local <span style="color:var(--t3);font-weight:400">(device-local)</span></b>')
    _p5_sub(_REVIEW[:2], 4, 'Until then the skills workspace is unchanged: the skill is not listed and not used.', 'Until then <span style="white-space:nowrap">skills-local</span> is unchanged: the skill is not listed and not used.')
    _p5_sub(_REVIEW, 4, 'Keep the name line as it is: the skills workspace lists a skill only when the name in the file is the name of its folder. ',
            'The text is filled in from a fixed template, not written by a model. You can edit it before you approve. ')
    _p5_sub(_REVIEW[:3], 4, 'Approve adds the skill to the skills workspace and lists it on the Skills page. Cancel leaves the proposal where it is.',
            'Approve saves the skill in skills-local on this device and lists it on the Skills page as Personal. Available to engines through Orbyn\'s skills tools. Applies to all your projects. Added to the Default selection. Cancel leaves the proposal where it is.')
    _p5_sub([P + 'approving'], 4, 'Adding redirect-checks to the skills workspace.', 'Adding redirect-checks to skills-local.')
    # the text is read-only while it is written: it can no longer be edited
    _p5_sub([P + 'approving'], 4, 'The text is filled in from a fixed template, not written by a model. You can edit it before you approve. ', 'The text was filled in from a fixed template, not written by a model. ')
    _p5_sub([P + 'approve-failed'], 4, 'The skills workspace refused the write: skills/redirect-checks/SKILL.md could not be created (permission denied).',
            'skills-local refused the write: redirect-checks could not be created (permission denied).')

    # ================================================================ confirm, dismiss, approved, none, Skills pages
    _p5_sub([P + 'confirm'], 4, 'Add redirect-checks to the skills workspace?', 'Add redirect-checks to skills-local?')
    _p5_sub([P + 'confirm'], 4, 'Crew writes the skill to the skills workspace and lists it on the Skills page. It writes nothing to your repository. You have not opened the full text yet.',
            'Available to engines through Orbyn\'s skills tools. Applies to all your projects. Added to the Default selection. Crew saves the skill in skills-local on this device and lists it on the Skills page. It writes nothing to any repository. You have not opened the full text yet.')
    _p5_sub([P + 'confirm'], 4, '<span>Will be saved as</span><b>' + _MONO.replace('font-size:11.5px', 'font-size:11.5px') + '</b><span>Applies to</span><b>This repository (orbyn-engineering)</b>',
            '<span>Will be saved in</span><b>skills-local (device-local)</b><span>Applies to</span><b>All your projects</b><span>Default selection</span><b>The skill joins it</b>')
    _p5_sub([P + 'confirm'], 4, 'Add to skills workspace', 'Add to skills-local')
    # the card grew by one line (the template sentence), so both dialogs sit 40 px lower to keep the card's Review, Approve and Dismiss buttons visible
    _p5_sub([P + 'confirm', P + 'dismiss-confirm'], 4, 'align-items:flex-start;padding-top:1260px', 'align-items:flex-start;padding-top:1300px')
    _p5_sub([P + 'dismiss-confirm'], 4, 'Nothing was added to the skills workspace.', 'Nothing was added to skills-local.')
    _p5_sub([P + x for x in ('approved', 'dismissed', 'none')], 4, 'Crew proposes a skill when 3 or more lessons share a pattern. You read it and approve it; nothing is added to the skills workspace on its own.',
            'Crew proposes a skill when 3 or more active lessons of one repository share a source, a check kind and a path class. You read it and approve it; nothing is added to skills-local on its own.')
    _p5_sub([P + 'approved'], 4, '<b>Added to skills workspace.</b>', '<b>Added to skills-local.</b>')
    _p5_sub([P + 'approved'], 4, 'is listed on the Skills page. The three lessons it came from stay here.',
            'is listed on the Skills page as Personal. Available to engines through Orbyn\'s skills tools. Applies to all your projects. Added to the Default selection. The three lessons it came from stay here and stop going into briefs while the skill exists.')
    _p5_sub([P + 'approved'], 4, 'Became a skill', 'Now a skill', 3)
    for _t, _a, _b in (('14:20', 'Used in 2 briefs · last Sat 7 Nov, 16:40', 'Used in 2 briefs · not used now, it is a skill'),
                       ('15:40', 'Used in 1 brief · last Sat 7 Nov, 16:40', 'Used in 1 brief · not used now, it is a skill'),
                       ('16:30', 'Not used yet', 'Not used now, it is a skill')):
        _p5_sub([P + 'approved'], 4, '<small>%s</small><small>%s</small>' % (_t, _a), '<small>%s</small><small>%s</small>' % (_t, _b))
    _p5_sub([P + 'skills-item'], 4, 'From 3 lessons · This repository', 'From 3 lessons · Personal')
    _p5_sub([P + 'skill-added'], 4, 'Added from 3 lessons · This repository', 'Personal · Added from 3 lessons · All your projects')
    _p5_sub([P + 'skill-added'], 4, 'The lessons stay on the Lessons page, marked Became a skill.',
            'The lessons stay on the Lessons page, marked Now a skill. While the skill exists they do not go into briefs. %s' % SENT145)

    _p5_sub([P + 'skills-item'], 4, 'Review opens the same page as on Lessons.</span>',
            'Review opens the same page as on Lessons. Once added it is listed under “Added from lessons” as Personal. %s</span>' % SENT145)
    # the card grew by one line, so the narrow frame is 40 px taller
    _p5_sub([P + 'card-narrow'], 4, 'height:2400px', 'height:2440px')

    # ================================================================ captions per frame
    _p5_sub([P + 'card'], 3, 'Three lessons with the same pattern (here redirects and returnTo links: a repeated failure, a confirmed escape and your correction) made one proposal.',
            'Three active lessons of one repository with the same source (repeated failure), check kind (unit test) and path class (web/nav) made one proposal. That is the whole rule for “same pattern”, decided in code, with no model.')
    _p5_sub([P + 'card'], 3, '(all three lessons are for this repository, so the skill is too)', '(all your projects: a personal skill is not tied to one repository, so there is no scope switch)')
    _p5_sub([P + 'card'], 3, 'where it would be saved in the skills workspace (skills/redirect-checks/SKILL.md), ',
            'where it would be saved (skills-local, device-local, never the Git library), ')
    _p5_sub([P + 'card'], 3, 'Whether KC3’s field should ever carry a proposal is an open question for Engineering 2. How Crew decides that three lessons share a pattern, and who writes the text '
            '(a template filled from the lessons, or a model call with a budget), are not decided. ',
            'As ruled, no row goes to Needs you. The text is filled in from a fixed template (no model call) and the card says so; it stays editable until Approve. ')
    _p5_sub([P + 'review'], 3, 'the name, what it does, the three lessons it is based on, where it applies, and where it would be saved: skills/redirect-checks/SKILL.md in the skills workspace, '
            'with one line for it in skills/catalog.json (the app lists a skill only through that file, and only when the name line in the text is the name of its folder, so the page says to keep the name line as it is). ',
            'the name, what it does, the three lessons it is based on, where it applies (all your projects; it joins the Default selection) and where it would be saved (skills-local, device-local, never the Git library). '
            'The page says the text is filled in from a fixed template and can be edited. ')
    _p5_sub([P + 'review'], 3, 'and until then the skills workspace is unchanged.', 'and until then skills-local is unchanged.')
    _p5_sub([P + 'review'], 3, 'Whether the person may widen the scope to all repositories, and what category the catalog line gets (the app’s page accepts none), are open questions for Engineering 4. ',
            'There is no scope switch: a personal skill applies to all your projects. ')
    _p5_sub([P + 'review-refused'], 3, 'nothing was added to the skills workspace.', 'nothing was added to skills-local.')
    _p5_sub([P + 'confirm'], 3, 'the question names the skill and the skills workspace, the rows show where it would be saved, who it applies to and that the full text has not been opened '
            '(a link opens it first), and the button reads “Add to skills workspace”. It is the plain button, not red: the skill is a new folder, and nothing is lost. '
            'Writing is a change to the skills workspace, which is a Git folder: a later library update or move refuses local edits today (workspace.rs), '
            'so what happens to an added skill when the library updates is an open question for Engineering 4. ',
            'the question names the skill and the area; the rows show where it would be saved (skills-local, a device-local area, never the Git library), and the confirm says exactly: “Available to engines through Orbyn\'s skills tools. Applies to all your projects. Added to the Default selection.” (native engines do not find the skill by themselves in v1; they reach it through Orbyn’s skills tools). '
            'It also says that the full text has not been opened (a link opens it first), and the button reads “Add to skills-local”. It is the plain button, not red: nothing is lost. ')
    _p5_sub([P + 'approving'], 3, 'and a line with the working mark says which file is being written.', 'and a line with the working mark says which skill is being saved.')
    _p5_sub([P + 'approved'], 3, '“Added to skills workspace”', '“Added to skills-local”')
    _p5_sub([P + 'approved'], 3, 'carry a green “Became a skill” chip and a link to the skill. Only the chip and the link are drawn: whether a lesson that became a skill stops going into briefs '
            '(it would repeat the skill), stays on, or is the person’s choice is an open question for Engineering 2, so no switch is drawn. ',
            'carry a green “Now a skill” chip and a link to the skill, and their briefs column says they are not used now: as ruled, a lesson that became a skill stops entering briefs while the skill exists '
            '(it would repeat the skill). No switch is drawn. ')
    _p5_sub([P + 'approve-failed'], 3, '(the skills workspace is missing, read-only or refuses the file). One red banner says so in plain words, names the file, and says nothing was added;',
            '(skills-local is missing, read-only or refuses the folder). One red banner says so in plain words, names the skill, and says nothing was added;')
    _p5_sub([P + 'approve-failed'], 3, 'Other refusals that are not drawn: a skill with this name already exists, and the name line no longer matches the folder: both are open questions for Engineering 4. ',
            'Another refusal that is not drawn: a skill with this name already exists, an open question for Engineering 4. ')
    _p5_sub([P + 'stale'], 3, 'the card says “Based on 2 lessons now: needs 3” in an amber note', 'the card says “Based on 2 active lessons now: needs 3” in an amber note')
    _p5_sub([P + 'stale'], 3, 'The frame draws a proposal that stays until you dismiss it; whether Crew withdraws it by itself, or adds a third lesson and proposes again, is an open question for Engineering 2. ',
            'As ruled, a stale proposal stays until you dismiss it, with Approve off. ')
    _p5_sub([P + 'none'], 3, '(3 or more lessons that share a pattern)', '(3 or more active lessons of one repository with the same source, check kind and path class)')
    _p5_sub([P + 'skills-item'], 3, 'where it came from and its scope, and one button, Review,', 'where it came from and a Personal label, and one button, Review,')
    _p5_sub([P + 'skills-item'], 3, 'The count in the header says', 'Once added, it is listed in a group “Added from lessons” with the label “Personal”, and the page says: “%s” (native engines do not find the skill by themselves in v1; they reach it through Orbyn’s skills tools). The count in the header says' % SENT145)
    _p5_sub([P + 'skill-added'], 3, 'The header says “Added from 3 lessons · This repository” where a built-in skill says “Built in”,',
            'The header says “Personal · Added from 3 lessons · All your projects” where a built-in skill says “Built in” (on the Skills page it sits in a group “Added from lessons” with the label “Personal”),')
    _p5_sub([P + 'skill-added'], 3, 'so an added skill is in the default selection as soon as it is listed. The plan says nothing is enabled until Approve, and that holds, because Approve is what lists it; '
            'whether a person can add it but leave it off is an open question for Engineering 4. ',
            'and, as ruled, an added skill joins the Default selection. The page says: “%s” Nothing is enabled until Approve, and that holds, because Approve is what lists it. ' % SENT145)

    # ================================================================ Task B, KC10
    _p5_sub(['kc10-notify-merge'], 3, 'The click opens that merge in the Merge queue (needs-one-source-inbox: Open the merge); the card has no merge button.',
            'The click opens the Merge queue and scrolls to that merge, so you land where you can act (needs-one-source-inbox: Open the merge); the card never approves or merges: it has no merge button.')
    _p5_sub(['kc10-notify-merge'], 4, '<b style="font-weight:500;color:var(--t1)">A click opens</b> that merge in the Merge queue.</span>',
            '<b style="font-weight:500;color:var(--t1)">A click opens</b> the Merge queue and scrolls to that merge, so you can act there. The card itself never approves or merges.</span>')
    _p5_sub(['kc10-notify-review'], 3, 'The click opens the Review queue at that change.',
            'The click opens the Review queue and scrolls to that change, so you land where you can act; the card never approves.')
    _p5_sub(['kc10-notify-review'], 4, '<b style="font-weight:500;color:var(--t1)">A click opens</b> that change in the Review queue.</span>',
            '<b style="font-weight:500;color:var(--t1)">A click opens</b> the Review queue and scrolls to that change, so you can act there. The card itself never approves.</span>')

    # ================================================================ checks
    assert [_s[1] for _s in SECTIONS] == [_s[1] for _s in _P5_BEFORE], 'pass145: ids, order or count changed'
    _bm = {_s[1]: _s for _s in _P5_BEFORE}
    _changed = {_s[1] for _s in SECTIONS if _s != _bm[_s[1]]}
    assert _changed == _P5_TOUCHED, ('pass145: unexpected change', _changed ^ _P5_TOUCHED)
    assert _changed == set(_ALL) | {'kc10-notify-merge', 'kc10-notify-review'}, _changed
    for _i in _ALL:
        _s = SECTIONS[_p5_k(_i)]
        _both = _s[3] + _s[4]
        for _bad in ('catalog', 'skills workspace', 'Became a skill', 'Drafted by', 'semantic', 'global', 'skills/redirect-checks', 'Skills workspace', 'workspace.rs',
                     'ersonal skills', 'automatically', 'every engine', 'all engines', 'confirm.'):
            assert _bad not in _both, ('pass145: banned text left', _i, _bad)
        assert '—' not in _both, ('pass145 em dash', _i)
        assert 'library' not in _s[4].lower(), ('pass145: library in a picture', _i)   # captions may say "never the Git library"; no picture implies a library change

    class _Bal145(_HP145):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.st, self.bad = [], 0

        def handle_starttag(self, t, a):
            if t in ('div', 'span'):
                self.st.append(t)

        def handle_endtag(self, t):
            if t in ('div', 'span'):
                if self.st and self.st[-1] == t:
                    self.st.pop()
                else:
                    self.bad += 1

    for _i in _changed:
        _bb = _Bal145()
        _bb.feed(SECTIONS[_p5_k(_i)][4])
        assert not _bb.st and not _bb.bad, ('pass145 html.parser', _i)
    print('crew pass 145: changed %d sections (%d kc9, 2 kc10); screens %d' % (len(_changed), len(_ALL), len(SECTIONS)))
