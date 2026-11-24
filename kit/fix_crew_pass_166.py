"""Crew pass 166: the KC9 skill-proposal frames judged against the built web (Beta only where the web draws it and a named test covers it).
Executed by crew.py (exec in its namespace, LAST, after pass 164). Ids, order and count are stable (no frame is removed).

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main f02bde99d; HEAD never moved). The web code is on origin/main:
web/src/features/crew/lessons/proposals/ (ProposalsSection.tsx, SkillProposalPage.tsx, model.ts, proposals.css, section.test.tsx, review.test.tsx) and
web/src/features/skills/SkillsPage.tsx with SkillsPage.crew.test.tsx. The stale review sentence, the "N lessons now, M when proposed" row and the narrow layouts landed in
26c19b528 ("KC9 stale review, approved line and narrow layouts to Crew Designs v129"), so they are judged built here.

Flipped to Beta (17): kc9-skill-proposal-card, -card-narrow, -review, -review-narrow, -review-refused, -confirm, -approving, -approved, -approve-failed, -dismiss-confirm,
-dismissed, -stale, -review-stale, -none, -skills-item, kc9-skills-added-group, kc9-skills-added-group-empty. Each caption names file and test.
Kept Planned (2): kc9-skill-proposal-skill-added (the built page is a single column with no Open folder, Files, evidence rows or time) and kc9-skills-added-group-narrow
(CSS only, no test asserts it). Both get a limit-of-evidence caption (caption only: their pictures are unchanged).

Pictures: the Lessons-page title pill (it claimed no lesson code is built) is gone from the 14 Lessons and review frames; the lessons list embedded in 8 frames is the
lessons-list design, so a small Planned pill sits on its two group headings. Elements the app does not draw keep a small Planned pill on that element: the task ids in
the card rows and the review's Based on row, the "Don't propose this pattern again" box, the toast's Undo, the Skills page's Check for updates button. Words redrawn to
the app's: the card's Based on line (no suffix), the card rows ("Learned ..."), the Skills page's Proposed note ("3 or more active lessons"), the secret refusal (the
contract's "Not saved: ... save again."), the approving banner (not bold), the dismiss toast ("Proposal dismissed."), the stacked facts of the narrow review.

Idempotent: a second exec finds the new caption and does nothing. Alone: python3 kit/fix_crew_pass_166.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP166

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA166 = 'f02bde99d'
_P166 = 'web/src/features/crew/lessons/proposals/'
_SEC166 = _P166 + 'section.test.tsx'
_REV166 = _P166 + 'review.test.tsx'
_SKP166 = 'web/src/features/skills/SkillsPage.crew.test.tsx'
_MARK166 = 'Beta: built in the web and tested (read at origin/main ' + _SHA166 + ').'
_PMARK166 = 'Planned: not claimed from the built web (read at origin/main ' + _SHA166 + ').'

# test names, as the files spell them
_T = {
    'card': "draws one proposal: its name and line, what it is based on, its text and the person's three acts",
    'hide': 'hides and shows the lessons it is based on',
    'none': "says there are no proposals yet, in the design's words",
    'stale': 'draws a proposal whose pattern lost a lesson, with Approve off',
    'stale0': 'draws no lesson toggle for a stale proposal with no source lesson left',
    'stale3': 'says what is true when Approve is off although three active lessons remain',
    'narrow': 'folds the lessons and previews 6 lines at a narrow width, while the wide card stays unfolded at 8',
    'approve': 'approves through its confirm, sending the text as proposed once, and says the skill was added',
    'dismiss': 'dismisses through its confirm and says so, without claiming the pattern is muted',
    'added': 'draws the added line the review page hands over, once',
    'readonly': "writes nothing from a read, and the person's own click is the only write",
    'noroutes': 'draws nothing at all when the service has no skill-proposal routes',
    'refusedc': "keeps the confirm open with the service's own words when the write was refused",
    'retry': "sends the proposal's new revision when the person retries after a refused write",
    'rpage': "draws the whole text to edit, the proposal's facts and the two acts",
    'rnarrow': 'stacks the facts and keeps Approve and Cancel on one row at a narrow width, and leaves the wide page unchanged',
    'rsecret': "keeps the edited text and relays the service's own secret refusal, never a placeholder",
    'rstale': 'offers no Approve for a proposal whose pattern lost a lesson, and says why with the lessons it still rests on',
    'rwait': 'says a lesson was deleted or turned off while the lessons read has not answered',
    'rfailed': 'keeps the text when the write was refused, and Try again sends it again',
    'radding': 'says it is adding the skill and takes no second edit until the write answers',
    'rmoved': 'goes back to the Lessons page, telling why, when the proposal moved on',
    'rcancel': 'cancels back to the Lessons page and sends nothing',
    'runknown': 'says the outcome is unknown, not that nothing was added, when the connection failed mid-write',
    'kitem': 'draws a proposal waiting for the person as a Proposed card, and Review opens its page',
    'kgroup': 'lists a skill approved from lessons under Added from lessons, as Personal',
    'kname': "names an added skill by the service's own skill name, not the text's front matter",
    'kempty': 'says where an approved skill will be listed while none is, and draws no Added heading',
    'knone': 'lists no added skill when the proposal carries none',
    'kpage': 'draws one skill added from lessons on its own page',
    'kpre': 'draws no Crew group while Crew Preview is off',
    'k404': 'draws no Crew group when the service has no skill-proposal routes',
    'kfilter': 'keeps the Crew groups off a filtered page',
    'live': 'groups the list by scope with its counts, and carries its intro and banner words',
}


def _t(file, *keys):
    return ' '.join('“' + _T[k] + '”' + (',' if i < len(keys) - 1 else '') for i, k in enumerate(keys)).join(['(' + file + ' ', ')'])


_LIMITS = (
    ' Limits of the evidence: the web tests run against a stubbed fetch (support.ts) and the dev-only mock web/mock/skillProposals.ts, which ships nowhere; the routes under '
    '/api/crew/skill-proposals are listed in docs/crew-lessons.md but are not in crates at origin/main, so a real service answers 404 and the web draws nothing (' + _SEC166 + ' “' + _T['noroutes'] + '”). '
    'What the picture says about skills-local is the app’s copy: the writer is crates/orbyn-core/src/tools/local_skills.rs (its tests “writing_never_touches_a_target_repository_or_the_shared_library” and '
    '“a_secret_is_refused_with_the_contracts_words_and_nothing_is_written” are the only code evidence for “not the Git library” and the secret scan), the proposals service that is meant to call it is not built, '
    'and that native engines reach a local skill only through skill_search and skill_load is a code comment with no test. The web sends a write only from the person’s own click (' + _SEC166 + ' “' + _T['readonly'] + '”). '
    'The picture was compared with the code and the tests, not with the running app. The sidebar and title bar around a page are the shared shell and are not part of this claim.'
)
_TAIL = (
    ' Sample data: the repository, lessons, skill, counts and dates are examples. Source: Crew gap KC9 (docs/crew.md, Kiro Crew features; parity row M29); Kiro Crew docs, reviewed for ideas, nothing copied. '
    'Rulings kept: pass 145 (lead), pass 151 (rule wording “3 or more active lessons”), pass 156 (a lesson’s source is its ids). '
    'App read at origin/main ' + _SHA166 + ' (git show only, HEAD never moved): '
)
_LIST = (
    ' The lessons list under the section is the lessons-list design and is not claimed here: a small Planned pill sits on each of its two group headings, and the page’s own Planned pill is gone because the page is built (' + 'web/src/features/crew/lessons/live.test.tsx “' + _T['live'] + '”). '
    'The built list draws each lesson as its text, a line of source, learned date and use, and a scope chip, with no Learned from column of task ids, and its second group says “A lesson here names path classes, never a path.”'
)
_IDS = ' The task ids (links to each task’s thread) are Planned (ruled in pass 156): the app draws none, so a small Planned pill sits on them.'
_FILES_LISTS = 'ProposalsSection.tsx, model.ts, proposals.css, LessonsList.tsx (all under web/src/features/crew/lessons/), section.test.tsx.'

# ---- pills ---------------------------------------------------------------------------------------------------------------------
def _pill(title, left=6):
    return ('<span class="cwpv" style="height:16px;margin-left:%dpx;vertical-align:middle;white-space:nowrap" title="%s">Planned</span>' % (left, title))


_TITLE_PILL = _re.compile(r'<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="Planned: [^"]*">Planned</span>')
_PILL_LIST = _pill('Planned: this list is the Lessons list design (lessons-list): a table with a Learned from column of task ids. The built list (LessonsList.tsx) draws each lesson as text, a line of source, learned date and use, and a scope chip. Not part of this frame’s claim.', 0)
_PILL_IDS = _pill('Planned: the task ids under a lesson, as links to each task’s thread, are not drawn by the app yet (ProposalsSection.tsx, SkillProposalPage.tsx).')
_PILL_BOX = _pill('Planned: the app’s Dismiss dialog has no “Don’t propose this pattern again” box and the contract has no mute route (section.test.tsx asserts no checkbox).', 8)
_PILL_UNDO = _pill('Planned: the app’s dismiss toast has no Undo and no countdown (the contract has no undo route); it says only “Proposal dismissed.”.', 8)
_PILL_UPD = _pill('Planned: the app’s Skills page header has no Check for updates button (SkillsPage.tsx); Settings › Maintenance has it.', 8)

_H5_REPO = '<h5 class="t10h5">This repository · orbyn-engineering<span class="t10r"'
_H5_ALL = '<h5 class="t10h5">All repositories<span class="t10r"'


def _once(s, old, new, n=1):
    assert s.count(old) == n, ('pass166: replacement matched', s.count(old), n, old[:90])
    return s.replace(old, new)


def _drop_title_pill(p):
    assert len(_TITLE_PILL.findall(p)) == 1, 'pass166: title pill not found once'
    return _TITLE_PILL.sub('', p)


def _list_pills(p):
    p = _once(p, _H5_REPO, _H5_REPO[:-len('<span class="t10r"')] + _PILL_LIST + '<span class="t10r"')
    p = _once(p, _H5_ALL, _H5_ALL[:-len('<span class="t10r"')] + _PILL_LIST + '<span class="t10r"')
    return p


_ROW = _re.compile(r'(<small style="color:var\(--t3\);font-size:11\.5px">)((?:<u style="[^"]*">Task [0-9a-f]+</u>(?:, )?)+) · (Sat 7 Nov, \d\d:\d\d)</small>')


def _card_rows(p, n):
    got = _ROW.findall(p)
    assert len(got) == n, ('pass166: card rows', len(got), n)
    return _ROW.sub(lambda m: m.group(1) + 'Learned ' + m.group(3) + ' · ' + m.group(2) + _PILL_IDS + '</small>', p)


_BASED_SUFFIX = ' <span style="color:var(--t3);font-weight:400">(repeated failure · unit test · web/nav)</span>'

# the review's Based on cell (ids, then the count): the app draws the count alone
_REV_BASED = ('<b><u style="text-underline-offset:2px;color:var(--t1)">Task 5b2d8a3 and 1 more</u> · <u style="text-underline-offset:2px;color:var(--t1)">Task 8c1d4f6</u> · '
              '<u style="text-underline-offset:2px;color:var(--t1)">Task 3e6a9b0 and 1 more</u> (3 lessons)</b>')
_REV_BASED_NEW = ('<b>3 lessons <span style="color:var(--t3);font-weight:400">· <u style="text-underline-offset:2px;color:var(--t1)">Task 5b2d8a3 and 1 more</u> · '
                  '<u style="text-underline-offset:2px;color:var(--t1)">Task 8c1d4f6</u> · <u style="text-underline-offset:2px;color:var(--t1)">Task 3e6a9b0 and 1 more</u></span>' + _PILL_IDS + '</b>')
_REV_STALE_BASED = ('<b><u style="text-underline-offset:2px;color:var(--t1)">Task 5b2d8a3 and 1 more</u> · <u style="text-underline-offset:2px;color:var(--t1)">Task 8c1d4f6</u> '
                    '<span style="color:var(--t3);font-weight:400">(2 lessons now, 3 when it was proposed)</span></b>')
_REV_STALE_BASED_NEW = ('<b>(2 lessons now, 3 when it was proposed) <span style="color:var(--t3);font-weight:400">· <u style="text-underline-offset:2px;color:var(--t1)">Task 5b2d8a3 and 1 more</u> · '
                        '<u style="text-underline-offset:2px;color:var(--t1)">Task 8c1d4f6</u></span>' + _PILL_IDS + '</b>')


# ---- picture edits per frame --------------------------------------------------------------------------------------------------
def _p_card(p):
    p = _drop_title_pill(p)
    p = _once(p, _BASED_SUFFIX, '')
    p = _card_rows(p, 3)
    return _list_pills(p)


def _p_card_narrow(p):
    p = _drop_title_pill(p)
    p = _once(p, _BASED_SUFFIX, '')
    p = _once(p, '<div class="fkv" style="grid-template-columns:84px minmax(0,1fr)"><span>Based on</span>', '<div class="fkv" style="grid-template-columns:96px minmax(0,1fr)"><span>Based on</span>')
    return _list_pills(p)


def _p_review(p):
    p = _drop_title_pill(p)
    return _once(p, _REV_BASED, _REV_BASED_NEW)


def _p_review_narrow(p):
    p = _p_review(p)
    # the stacked facts are 107 px taller, so the window is as much taller (the footer stays inside it)
    p = _once(p, 'style="width:640px;height:1000px"', 'style="width:640px;height:1110px"')
    return _once(p, '<div class="fkv" style="grid-template-columns:120px minmax(0,1fr)">', '<div class="fkv" style="grid-template-columns:minmax(0,1fr)">')


def _p_refused(p):
    p = _p_review(p)
    return _once(p, '<b style="font-weight:500">Not added:</b> this looks like it holds a secret. Edit it and approve again.',
                 '<b style="font-weight:500">Not saved:</b> this looks like it holds a secret. Edit it and save again.')


def _p_approving(p):
    p = _p_review(p)
    return _once(p, '<span><b>Adding the skill.</b> It is not listed or used until the write has finished.</span>',
                 '<span>Adding the skill. It is not listed or used until the write has finished.</span>')


def _p_failed(p):
    return _p_review(p)


def _p_review_stale(p):
    p = _drop_title_pill(p)
    return _once(p, _REV_STALE_BASED, _REV_STALE_BASED_NEW)


def _p_confirm(p):
    p = _drop_title_pill(p)
    p = _once(p, _BASED_SUFFIX, '')
    p = _card_rows(p, 3)
    return _list_pills(p)


def _p_dismiss_confirm(p):
    p = _drop_title_pill(p)
    p = _once(p, _BASED_SUFFIX, '')
    p = _card_rows(p, 3)
    p = _list_pills(p)
    return _once(p, '<span>Don’t propose this pattern again</span>', '<span>Don’t propose this pattern again' + _PILL_BOX + '</span>')


def _p_dismissed(p):
    p = _drop_title_pill(p)
    p = _list_pills(p)
    p = _once(p, 'aria-label="Proposal dismissed. Undo for 10 seconds"', 'aria-label="Proposal dismissed."')
    p = _once(p, '<span>Proposal dismissed. Crew won’t propose this pattern again.</span>', '<span>Proposal dismissed.</span>')
    return _once(p, '<span class="ghost sm" role="button">Undo</span>', '<span class="ghost sm" role="button">Undo</span>' + _PILL_UNDO)


def _p_approved(p):
    p = _drop_title_pill(p)
    return _list_pills(p)


def _p_stale(p):
    p = _drop_title_pill(p)
    p = _card_rows(p, 2)
    return _list_pills(p)


def _p_none(p):
    p = _drop_title_pill(p)
    return _list_pills(p)


_UPD = '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Check for updates</span>'


def _p_skills_item(p):
    p = _once(p, 'Crew proposed this from 3 lessons on this device.', 'Crew proposed this from 3 or more active lessons on this device.')
    return _once(p, _UPD, _UPD + _PILL_UPD)


def _p_skills_group(p):
    return _once(p, _UPD, _UPD + _PILL_UPD)


def _same(p):
    return p


# ---- captions ------------------------------------------------------------------------------------------------------------------
_APP_SEC = _FILES_LISTS

_CAP = {}

_CAP['kc9-skill-proposal-card'] = (
    _MARK166 + ' The Lessons page with a Skill proposals section above the groups: the heading with its count, then one card per open proposal (ProposalsSection.tsx). '
    'The card shows “Proposed skill” with a blue Proposed chip and “Proposed Sat 7 Nov, 16:31”, the skill’s name and one line from its text’s front matter, “Based on 3 active lessons with the same source, check kind and path class” '
    'with a Hide or Show toggle for its lessons (each row: source chip, text, “Learned …”, Open; open here), Applies to “All your projects · joins the Default selection”, Would be saved in “skills-local (device-local)”, '
    'the first 8 of its 14 lines, three notes (nothing is added until you approve; filled in from a fixed template and editable; the secret scan sentence, written “is meant to”), and three buttons: '
    'Review opens the whole text (kc9-skill-proposal-review), Approve asks first (kc9-skill-proposal-confirm), Dismiss asks (kc9-skill-proposal-dismiss-confirm). '
    'Tests ' + _t(_SEC166, 'card', 'hide') + '. The rule that makes a proposal (3 or more active lessons of one repository with the same source, check kind and path class) is the contract’s; the web draws what the read carries and no code makes a proposal yet. '
    'Placement: the Lessons page and the Skills page (kc9-skill-proposal-skills-item) only; no row in Needs you, as ruled, because a proposal blocks nothing. '
    'Redrawn to the app’s words: the “(repeated failure · unit test · web/nav)” suffix after the Based on line is gone (the app draws none and the test matches the line whole), and each row says “Learned …”.'
    + _IDS + _LIST + _LIMITS + _TAIL + _APP_SEC)

_CAP['kc9-skill-proposal-card-narrow'] = (
    _MARK166 + ' The same card in a window under 900 px (the app’s phone and small layouts; the design draws 640 px): the lessons start folded behind “Show the 3 lessons” and the text preview is the first 6 of its 14 lines. '
    'Tests ' + _t(_SEC166, 'narrow') + ' assert the fold and the 6 lines at 640 px and the unfolded wide card at 8. The facts keep their two columns (proposals.css gives the card’s facts a 96 px label column at every width: an earlier caption that said they stack was wrong), '
    'and the three actions wrap by flex-wrap with Dismiss pushed to the right; no test asserts that layout. The lessons list below it is the lessons-list design, drawn here as cards, and is not claimed.'
    + _LIST + _LIMITS + _TAIL + _APP_SEC)

_CAP['kc9-skill-proposal-review'] = (
    _MARK166 + ' The full review, a page of its own like a lesson’s card (SkillProposalPage.tsx; Back to Lessons returns). It opens from Review on the card, or from Review on the Skills page, and shows the whole proposed SKILL.md in a box you can edit before you approve: '
    'the name, what it does, “Based on 3 lessons”, where it applies (all your projects; it joins the Default selection) and where it would be saved (skills-local, device-local), with the line count and character count under the box. '
    'The blue line at the top says nothing is installed or enabled until Approve; Approve and Cancel sit at the foot beside the sentence about what Approve does. '
    'Tests ' + _t(_REV166, 'rpage', 'rcancel', 'rmoved') + ': they assert the words above, that nothing is written from opening the page, that Cancel returns and sends nothing, and that a proposal that moved on sends the person back with the service’s sentence. '
    'The scan sentence and the fixed-template sentence are the app’s copy; no code builds the template yet. '
    'Redrawn to the app’s words: the Based on row says “3 lessons” (the earlier picture put the ids first and “(3 lessons)” after).'
    + _IDS + _LIMITS + _TAIL + 'SkillProposalPage.tsx, model.ts, proposals.css, review.test.tsx.')

_CAP['kc9-skill-proposal-review-narrow'] = (
    _MARK166 + ' The review in a window under 900 px (the app’s phone and small layouts; the design draws 640 px): one column, the facts stack under their labels, the text box keeps its mono lines and wraps, and Approve and Cancel stay on one row. '
    'Test ' + _t(_REV166, 'rnarrow') + ' asserts the single-column facts, that Approve and Cancel share one non-wrapping row at 640 px, and that the wide page keeps its 120 px label column. '
    'The earlier picture did not stack the facts; it does now. The text box’s wrapping is CSS (proposals.css) and is not asserted.'
    + _IDS + _LIMITS + _TAIL + 'SkillProposalPage.tsx, proposals.css, review.test.tsx.')

_CAP['kc9-skill-proposal-review-refused'] = (
    _MARK166 + ' The review after you edit the text and press Approve, when the secret scan finds what looks like a key in it (here in an added line). '
    'The banner shows the service’s own sentence and the web never writes its own: the contract’s sentence for a refused write is “Not saved: this looks like it holds a secret. Edit it and save again.” (docs/crew-lessons.md, secret_refused; core local_skills.rs says the same), so the earlier picture’s “Not added: … approve again.” is gone. '
    'The box keeps what you typed and is outlined red, nothing is written, and the footer stays the normal one (“Approve saves the skill in skills-local …”) because a scan refusal has no Try again (ruled in pass 151). '
    'Test ' + _t(_REV166, 'rsecret') + ' uses a different sentence on purpose to prove the page relays the service’s words, asserts the red box and the review footer, and that the page does not move. '
    'A proposal Crew itself drafts is meant to be scanned before it is shown; this refusal is for what you add by hand, and no scanner for a proposal is built.'
    + _IDS + _LIMITS + _TAIL + 'SkillProposalPage.tsx, model.ts, review.test.tsx; crates/orbyn-core/src/crew/lessons.rs and tools/local_skills.rs for the sentence.')

_CAP['kc9-skill-proposal-confirm'] = (
    _MARK166 + ' The dialog over the Lessons page when you press Approve on the card without opening Review (ApproveConfirm in ProposalsSection.tsx). '
    'The question names the skill and the area; the paragraph says exactly: “Available to engines through Orbyn\'s skills tools. Applies to all your projects. Added to the Default selection.” then that Crew saves the skill in skills-local on this device and lists it on the Skills page, that it writes nothing to any repository, and that you have not opened the full text yet; '
    'the rows show the skill, where it would be saved, where it applies, that it joins the Default selection and “As proposed, 14 lines.” with a link that opens the full text first. The button reads “Add to skills-local” and is the plain button, not red. '
    'Tests ' + _t(_SEC166, 'approve', 'refusedc', 'retry') + ': the title, the “not opened the full text” sentence, the 14 lines, one write of the text as proposed with its rev, the line “Added to skills-local.” afterwards, a refused write keeping the dialog open with the service’s words, and a retry sending the new rev. '
    '“It writes nothing to any repository” is the app’s sentence; the only code behind it is the writer’s test named above, and the service that would call it is not built.'
    + _IDS + _LIST + _LIMITS + _TAIL + _APP_SEC)

_CAP['kc9-skill-proposal-approving'] = (
    _MARK166 + ' The review while the skill is written: the box keeps what was approved and is read-only, both buttons are inert, Approve reads “Adding…”, and a line with the working mark says which skill is being saved. The pending text stays full strength because it is what says what is happening. '
    'The blue banner is plain text (the earlier picture bolded its first sentence; the app does not): “Adding the skill. It is not listed or used until the write has finished.” '
    'Test ' + _t(_REV166, 'radding') + ' asserts the banner, the read-only box, “Adding redirect-checks to skills-local.”, the disabled “Adding…” and Cancel buttons, and the past-tense template sentence. '
    'Leaving the page while a write is out does not move the page (test “does not move the page when the person left while the write was still out”).'
    + _IDS + _LIMITS + _TAIL + 'SkillProposalPage.tsx, model.ts, review.test.tsx.')

_CAP['kc9-skill-proposal-approved'] = (
    _MARK166 + ' The Lessons page after Approve worked: a green line says “Added to skills-local.” and links the skill’s name to its page (kc9-skill-proposal-skill-added), then that the skill is listed on the Skills page as Personal, the Default-selection sentence, and that the lessons it came from stay here and stop going into briefs while the skill exists; '
    'the Skill proposals section is empty again (“No proposals”). The line says “The lessons” with no count, as the app does now. '
    'Tests ' + _t(_SEC166, 'approve', 'added') + ': the line, the link to #/skills/redirect-checks, the sentence about the lessons, the section reading “No proposals” after the read is made again, and that the line is drawn once. '
    'Not asserted by any test: the lessons carry a green “Now a skill” chip with the skill’s name as a link and a line “… not used now, it is a skill”. LessonsList.tsx (LessonRow) draws both, but a search of the web tests for “Now a skill” finds only the Skills page sentence in SkillsPage.crew.test.tsx, so these two are drawn from the code and not claimed by a test. '
    'No switch is drawn.'
    + _LIST + _LIMITS + _TAIL + _APP_SEC)

_CAP['kc9-skill-proposal-approve-failed'] = (
    _MARK166 + ' The review when the write fails (skills-local is missing, read-only or refuses the folder). One red banner says so in plain words, names the skill, and says nothing was added; the text you edited stays in the box and the proposal stays open, and Try again sends the same text once more. '
    'The service’s own message is shown as it is (“permission denied” is an example). The footer, ruled in pass 151, reads “Nothing was written. Approve or Try again sends the same text once more.”, drawn only where a Try again exists. '
    'Test ' + _t(_REV166, 'rfailed') + ' asserts the banner title, the service’s sentence, “Nothing was added. Your text is still here and the proposal is still open.”, the footer, the kept text, and a second write after Try again. '
    'Built and tested but not drawn here: when the connection fails mid-write the banner says “Whether the skill was added is not known” and the footer says it is not known whether the skill was written (' + _t(_REV166, 'runknown') + '). A skill with this name already existing is not drawn; the core writer refuses a taken name (name_taken) and the web relays the service’s words.'
    + _IDS + _LIMITS + _TAIL + 'SkillProposalPage.tsx, model.ts, review.test.tsx.')

_CAP['kc9-skill-proposal-dismiss-confirm'] = (
    _MARK166 + ' The dialog over the Lessons page when you press Dismiss (DismissConfirm in ProposalsSection.tsx). It says nothing was added to skills-local and the lessons stay, shows the skill and “3 lessons · This repository (orbyn-engineering)”, and offers Cancel and the plain Dismiss button. '
    'Test ' + _t(_SEC166, 'dismiss') + ' asserts the title, the sentence, that no checkbox exists, that the write sends only {rev: 1}, and the toast “Proposal dismissed.”. '
    'The “Don’t propose this pattern again” box in the picture is Planned and carries a small Planned pill: the app has none and the contract carries no mute route, so nothing says the pattern is muted. '
    'Whether a dismissed proposal comes back when the pattern grows to 4 lessons, where a muted pattern is listed and how it is cleared are open questions for Engineering 2; no list of muted patterns is drawn.'
    + _IDS + _LIST + _LIMITS + _TAIL + _APP_SEC)

_CAP['kc9-skill-proposal-dismissed'] = (
    _MARK166 + ' The Lessons page right after Dismiss: the card is gone, the section reads “No proposals”, and the app’s toast says “Proposal dismissed.” (DISMISSED_TOAST in model.ts). '
    'Test ' + _t(_SEC166, 'dismiss') + ' asserts that toast text and the section reading “No proposals” after the read is made again. '
    'Redrawn to the app’s words: the earlier toast said “… Crew won’t propose this pattern again.”, which the app does not claim (no mute route). '
    'Planned, with a small Planned pill: Undo and the thin bar that empties over 10 seconds (7 s left here), the same toast as a deleted lesson (lessons-deleted-undo; components.html, Toasts and banners). The app’s toast has no action; the contract has no undo route.'
    + _LIST + _LIMITS + _TAIL + _APP_SEC)

_CAP['kc9-skill-proposal-stale'] = (
    _MARK166 + ' A proposal after one of its lessons was deleted or turned off: the card says “Based on 2 active lessons now: needs 3.” in an amber note whose first sentence is bold, then “A lesson it was based on was deleted or turned off, so the pattern no longer has three active ones. You can still read the text or dismiss it; Approve is off.”, '
    'the Based on row reads “2 active lessons now (3 when it was proposed)”, the toggle lists the 2 that remain, and Approve is off (drawn dimmed on purpose). Review and Dismiss still work. As ruled, a stale proposal stays until you dismiss it. '
    'Tests ' + _t(_SEC166, 'stale', 'stale0', 'stale3') + ': the note and its bold lead, the two rows and “Hide the 2 lessons”, Approve disabled with Review and Dismiss enabled, no toggle when no source lesson is left, and, when 3 or more remain, a sentence that does not say “needs 3”. '
    'Review opens kc9-skill-proposal-review-stale, which has no Dismiss: you go back to the list to dismiss it.'
    + _IDS + _LIST + _LIMITS + _TAIL + _APP_SEC)

_CAP['kc9-skill-proposal-review-stale'] = (
    _MARK166 + ' The full review of a stale proposal, opened from Review on the stale card (kc9-skill-proposal-stale). The blue “Nothing is installed …” line is replaced by one amber note whose first sentence is bold: “This proposal is stale: it now rests on 2 lessons and needs 3. Go back to dismiss it.” '
    'Approve is off (drawn dimmed on purpose) and there is no Dismiss on this page, so the note says where to dismiss it. You can still read the text and edit it; the sentence beside Approve is not drawn while Approve is off. The Based on row reads “(2 lessons now, 3 when it was proposed)”. '
    'Tests ' + _t(_REV166, 'rstale', 'rwait') + ': the sentence, the row, Approve disabled, the box editable and no footer sentence; and, while the lessons read has not answered, “This proposal is stale: a lesson it was based on was deleted or turned off. Go back to dismiss it.” with “3 lessons” (not drawn here). '
    'These words, the count row and the narrow layouts landed in app commit 26c19b528 and replace the earlier “Approve is off: …” sentence.'
    + _IDS + _LIMITS + _TAIL + 'SkillProposalPage.tsx, model.ts, review.test.tsx.')

_CAP['kc9-skill-proposal-none'] = (
    _MARK166 + ' The Lessons page with nothing proposed: the Skill proposals section stays, with a “No proposals” box and one line saying when Crew proposes (3 or more active lessons of one repository that share a source, a check kind and a path class), that you read and approve it, and that nothing is added to skills-local on its own. '
    'The section is always there once the service answers, so a person can learn that proposals exist before the first one; it carries no button. '
    'Test ' + _t(_SEC166, 'none') + ' asserts the box, the sentence and that no card and no write exists. The sentence about the rule is the app’s copy; no code makes a proposal yet.'
    + _LIST + _LIMITS + _TAIL + _APP_SEC)

_CAP['kc9-skill-proposal-skills-item'] = (
    _MARK166 + ' The Skills page (SkillsPage.tsx) with one proposed skill above the built-in ones, in its own “Proposed” group with its count: a card with the name, the one line, a blue Proposed chip, “From 3 lessons · Personal” and one button, Review, which opens the same review page as on Lessons. There is no Approve here: approval happens where the text is read. '
    'The note under the card is the app’s: “Crew proposed this from 3 or more active lessons on this device. Nothing is added until you review and approve it; Review opens the same page as on Lessons. Once added it is listed under “Added from lessons” as Personal. Available to engines through Orbyn\'s skills tools. Applies to all your projects. Added to the Default selection.” (the earlier picture said “from 3 lessons”). '
    'The header says “37 built in · 1 proposed”; the sidebar’s Skills number does not count a proposal. '
    'Tests ' + _t(_SKP166, 'kitem', 'kpre', 'k404', 'kfilter') + ': the card, the “N built in · 1 proposed” header, the note, Review opening #/settings/crew/lessons/proposal?repo=p-app&amp;id=prop-redirect-checks, and no Crew group while Preview is off, without routes or on a filtered page. '
    'Planned, with a small Planned pill: the Check for updates button in the page header (the Skills library design draws it; SkillsPage.tsx has none). Card name is plain text, ruled in pass 151.'
    + _LIMITS + _TAIL + 'SkillsPage.tsx, model.ts, SkillsPage.crew.test.tsx, skills.css.')

_CAP['kc9-skill-proposal-skill-added'] = (
    _PMARK166 + ' The page of the added skill, reached from the green line on Lessons or the Skills list. The built page (PersonalSkill in SkillsPage.tsx) is one column: the name, the subtitle “Personal · Added from 3 lessons · All your projects”, one button, Use in a new thread, then “What it does” and “Where it came from” with “Added by you.” and the sentence “The lessons stay on the Lessons page, marked Now a skill. While the skill exists they do not go into briefs.” followed by the Default-selection sentence. '
    'Test ' + _t(_SKP166, 'kpage') + ' asserts exactly that. This picture draws more than the app does, so it stays Planned: Open folder; the time in “Added by you, Sat 7 Nov, 16:48”; one row per source lesson with its task ids; and a Files panel with SKILL.md in a second column. '
    'SkillsPage.tsx says the approval time, the lessons’ own evidence and the files of skills-local are not in the contract, so those rows are left out. “Use in a new thread” follows the app’s rule: it is offered when the skill is enabled, and the app’s default selection enables every skill except the rea and social ones; the built page always offers it for an added skill. '
    'Picture and title unchanged in this pass; the limit is the page layout and the four extras above, not the words.'
    + _LIMITS + _TAIL + 'SkillsPage.tsx, SkillsPage.crew.test.tsx.')

_CAP['kc9-skills-added-group'] = (
    _MARK166 + ' The Skills page after two proposals were approved: a group “Added from lessons” with its count (2) and the note “Available to engines through Orbyn\'s skills tools. Applies to all your projects. Saved in skills-local on this device, not in your repository.” above its cards, then Built in. '
    'Each added skill is a card in the page’s own layout: its name, one line, a neutral Personal chip (where a built-in card says Built in) and a source line, “From 3 lessons in …”, whose repository name is a button that opens that repository’s Lessons page. Order, top to bottom: Proposed (only while a proposal waits), Added from lessons, Built in. '
    'The header says “37 built in · 2 added from lessons”. The page draws its Built in heading with a count only while a Crew group or the empty line shows (no filter and no search). '
    'Tests ' + _t(_SKP166, 'kgroup', 'kname', 'knone') + ': the heading and its count, the note, the card, Personal, “From 3 lessons in”, the repository button’s address, the service’s own skill name, and no group when the proposal carries no skill. '
    '“Not in your repository” is the app’s copy; see the writer’s test in the limits. Planned, with a small Planned pill: the Check for updates button in the page header (SkillsPage.tsx has none).'
    + _LIMITS + _TAIL + 'SkillsPage.tsx, model.ts, SkillsPage.crew.test.tsx, skills.css.')

_CAP['kc9-skills-added-group-narrow'] = (
    _PMARK166 + ' The same page in a 640 px window with the sidebar hidden: the grid goes to 2 columns as skills.css does below 800 px, and the group note wraps to two lines. skills.css has those rules (@media (max-width: 800px) two columns, 500 px one) and the added-group markup has no narrow rule of its own. '
    'No named test covers this layout: SkillsPage.crew.test.tsx asserts the group’s words, not its width, and jsdom has no layout. So the picture stays Planned; it is drawn from the CSS, not from a test. '
    'Order, top to bottom: Proposed (only while a proposal waits), Added from lessons, Built in.'
    + _LIMITS + _TAIL + 'SkillsPage.tsx, skills.css, SkillsPage.crew.test.tsx.')

_CAP['kc9-skills-added-group-empty'] = (
    _MARK166 + ' The Skills page when no skill was added from lessons and nothing waits: the group is absent, not drawn empty, and one quiet line above Built in says where such a skill will be listed: “Nothing added from lessons yet. A skill you approve from a Crew proposal is listed here, above Built in, as Personal.” '
    'The page’s code never draws an empty group: a category with no skill has no filter and no heading. The line is drawn only while Crew Preview is on and the service has the routes, and not while a proposal waits. '
    'Tests ' + _t(_SKP166, 'kempty', 'knone') + ' and “draws no added-skill line while a proposal waits”. Planned, with a small Planned pill: the Check for updates button in the page header (SkillsPage.tsx has none).'
    + _LIMITS + _TAIL + 'SkillsPage.tsx, model.ts, SkillsPage.crew.test.tsx.')

_PICTURE = {
    'kc9-skill-proposal-card': _p_card,
    'kc9-skill-proposal-card-narrow': _p_card_narrow,
    'kc9-skill-proposal-review': _p_review,
    'kc9-skill-proposal-review-narrow': _p_review_narrow,
    'kc9-skill-proposal-review-refused': _p_refused,
    'kc9-skill-proposal-confirm': _p_confirm,
    'kc9-skill-proposal-approving': _p_approving,
    'kc9-skill-proposal-approved': _p_approved,
    'kc9-skill-proposal-approve-failed': _p_failed,
    'kc9-skill-proposal-dismiss-confirm': _p_dismiss_confirm,
    'kc9-skill-proposal-dismissed': _p_dismissed,
    'kc9-skill-proposal-stale': _p_stale,
    'kc9-skill-proposal-review-stale': _p_review_stale,
    'kc9-skill-proposal-none': _p_none,
    'kc9-skill-proposal-skills-item': _p_skills_item,
    'kc9-skill-proposal-skill-added': _same,
    'kc9-skills-added-group': _p_skills_group,
    'kc9-skills-added-group-narrow': _same,
    'kc9-skills-added-group-empty': _p_skills_group,
}
_PLANNED166 = ['kc9-skill-proposal-skill-added', 'kc9-skills-added-group-narrow']
_BETA166 = [i for i in _PICTURE if i not in _PLANNED166]
_PICTURE_SAME166 = ['kc9-skill-proposal-skill-added', 'kc9-skills-added-group-narrow']
assert len(_PICTURE) == 19 and len(_BETA166) == 17 and set(_CAP) == set(_PICTURE)

_PRE166 = list(SECTIONS)
_ids166 = [s[1] for s in SECTIONS]
_first166 = SECTIONS[_ids166.index('kc9-skill-proposal-card')][3]
if _first166.startswith(_MARK166):
    print('crew pass 166: already applied, nothing to do')
else:
    class _Bal166(_HP166):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'source'}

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

    def _find166(i):
        hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
        assert len(hits) == 1, ('pass166: frame not found once', i, len(hits))
        return hits[0]

    for _id, _fn in _PICTURE.items():
        k = _find166(_id)
        g, i, t, c, p = SECTIONS[k]
        assert c.startswith('Planned, not built:'), ('pass166: caption is not the Planned one', _id)
        p2 = _fn(p)
        t2 = t
        if _id in _BETA166:
            assert t.endswith(' (Planned)'), ('pass166: title without the suffix', _id)
            t2 = t[:-len(' (Planned)')]
        c2 = _CAP[_id]
        assert '<' not in c2 and '>' not in c2.replace('&gt;', ''), ('pass166: raw angle bracket in caption', _id)
        assert c2.count('&') == c2.count('&amp;') + c2.count('&gt;') + c2.count('&lt;'), ('pass166: bare ampersand in caption', _id)
        for w in ['Planned, not built', 'nothing is built', 'no test has run', 'The app has no such area yet', 'nothing writes a skill today']:
            assert w not in c2, ('pass166: stale phrase', _id, w)
        bal = _Bal166()
        bal.feed(p2)
        assert bal.bad == 0 and not bal.stack, ('pass166: unbalanced', _id)
        SECTIONS[k] = (g, i, t2, c2, p2)

    # whole-page checks
    assert len(SECTIONS) == len(_PRE166), 'pass166: count changed'
    assert [s[1] for s in SECTIONS] == [s[1] for s in _PRE166], 'pass166: ids or order changed'
    _pills166 = {}
    for new, old in zip(SECTIONS, _PRE166):
        if new[1] in _PICTURE:
            assert new[0] == old[0], ('pass166: group changed', new[1])
            if new[1] in _PICTURE_SAME166:
                assert new[4] == old[4], ('pass166: picture changed', new[1])
            else:
                assert new[4] != old[4], ('pass166: picture unchanged', new[1])
            n = len(_re.findall(r'title="Planned: ', new[4]))
            _pills166[new[1]] = n
            if new[1] in _BETA166:
                assert new[2] == old[2][:-len(' (Planned)')], ('pass166: title', new[1])
                assert n >= 1 or new[1] in ('kc9-skill-proposal-review-stale',), ('pass166: a Beta frame draws a Planned element without a pill', new[1])
            else:
                assert new[2] == old[2], ('pass166: Planned title changed', new[1])
        else:
            assert new == old, ('pass166: another section changed', new[1])
    print('crew pass 166: changed 19 sections (17 Beta: %s; 2 kept Planned: %s), added 0; screens %d; Planned pills per frame %s'
          % (', '.join(_BETA166), ', '.join(_PLANNED166), len(SECTIONS), _pills166))
