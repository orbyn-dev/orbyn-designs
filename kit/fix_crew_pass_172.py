"""Crew pass 172: the KC9 skill-proposal frames re-judged now that the service routes and the lesson evidence are merged (app PR #1446, app origin/main 71324de4d).
Executed by crew.py (exec in its namespace, LAST, after pass 171). Ids, order, groups are stable; nothing is removed; two frames are added (counts asserted).

What the app has at origin/main 71324de4d (read with git show only; HEAD of repo/orbyn-engineering never moved; tests read, not run):
  routes   crates/orbynd/src/routes/crew_skill_proposals.rs: GET /api/crew/skill-proposals (class Local), POST .../{id}/approve and .../{id}/dismiss (class Person, behind local_only),
           listed in crates/orbynd/tests/routes.json; tests in crates/orbynd/src/routes/crew_skill_proposals_tests.rs (8 tests, named in the captions).
  fields   Lesson.evidence [{kind,id}] max 5 and Lesson.skill (a bare name or null) in the generated contract; SkillProposal.lessons [{id, evidence}], approved_at, skill {name}.
  errors   409 stale ("This proposal changed. Reload it and try again."), 409 not_open ("This proposal is not open. Reload it and try again."), 409 name_taken (two sentences), 400 secret_refused.
  web      NOT yet on the service's shapes: proposals/types.ts still types lessons as string[] and has no approved_at; lessons/types.ts types skill as {name}; LessonsList draws lesson.skill.name;
           SkillsPage.tsx PersonalSkill leaves out time and evidence. No web test names name_taken or not_open; the web tests name stale (review.test.tsx, section.test.tsx).

What this pass does (the pictures do not change except in the two new frames; the Planned pills stay, with their tooltips saying why):
 1. In all 19 KC9 frames: the caveat "Web-built and web-tested; the proposal routes are not built yet ..." becomes a sentence naming the route file and the service tests; the
    "Limits of the evidence" paragraph is replaced (routes exist; the web does not read the service's shapes yet; what is and is not enforced about an approved skill, with the tests);
    the cited commit moves to 71324de4d; the sentences that said no code makes a proposal, builds the template or calls the writer are corrected; a Pass 172 note closes each caption.
 2. Planned elements re-judged: task ids on card rows and the review's Based on row, the "Now a skill" chip, the skill page's time and evidence rows. None flips to built: the service has the fields,
    the web does not read them yet (pill tooltips and captions say so).
 3. Approve errors: the web draws and tests stale in two places no frame showed, so two frames are added: kc9-skill-proposal-confirm-refused (after -confirm) and kc9-skill-proposal-approve-moved-on
    (after -approve-failed). name_taken and not_open get no frame: no web test names them (name_taken goes through the banner of -approve-failed, said in its caption).
 4. kc9-skill-proposal-approved: "No switch is drawn." is replaced (the switch row is drawn above the list since pass 171). lessons-list: the sentence that said the service has no such route is corrected.
 5. The "Available to engines ... Added to the Default selection" sentence stays as the app's words in the pictures; the captions say which part the code and a named test enforce and which part is meant to.

Idempotent: a second exec finds the Pass 172 note and does nothing. Alone: python3 kit/fix_crew_pass_172.py
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA172 = '71324de4d'
_OLD_SHA172 = 'f02bde99d'
_MARK172 = 'Pass 172:'
_KC9_172 = ['kc9-skill-proposal-' + s for s in ('card', 'card-narrow', 'review', 'review-narrow', 'review-refused', 'confirm', 'approving', 'approved', 'approve-failed',
                                               'dismiss-confirm', 'dismissed', 'stale', 'review-stale', 'none', 'skills-item', 'skill-added')] + \
           ['kc9-skills-added-group', 'kc9-skills-added-group-narrow', 'kc9-skills-added-group-empty']
_NEW_A172 = 'kc9-skill-proposal-confirm-refused'
_NEW_B172 = 'kc9-skill-proposal-approve-moved-on'

_ROUTE172 = 'crates/orbynd/src/routes/crew_skill_proposals.rs'
_TESTS172 = 'crates/orbynd/src/routes/crew_skill_proposals_tests.rs'
_CORE172 = 'crates/orbyn-core/src/crew/tests/proposals.rs'
_T_LIST172 = '“three_learned_lessons_make_one_open_proposal_with_their_evidence”'
_T_EMPTY172 = '“the_list_is_empty_until_a_proposal_exists_and_needs_a_repo”'
_T_APPROVE172 = '“approving_writes_the_skill_and_the_second_approve_is_not_open”'
_T_REFUSE172 = '“approve_refuses_a_stale_rev_bad_text_a_secret_and_unready_sources”'
_T_NAME172 = '“approve_refuses_a_name_the_library_or_a_local_skill_holds”'
_T_DISMISS172 = '“dismissing_keeps_the_row_and_refuses_a_second_or_stale_attempt”'
_T_KEY172 = '“a_write_without_the_person_key_answers_desktop_required”'

_TESTS_OF172 = {
    'kc9-skill-proposal-card': [_T_LIST172], 'kc9-skill-proposal-card-narrow': [_T_LIST172],
    'kc9-skill-proposal-review': [_T_LIST172, _T_APPROVE172], 'kc9-skill-proposal-review-narrow': [_T_LIST172, _T_APPROVE172],
    'kc9-skill-proposal-review-refused': [_T_REFUSE172], 'kc9-skill-proposal-confirm': [_T_APPROVE172, _T_KEY172],
    'kc9-skill-proposal-approving': [_T_APPROVE172], 'kc9-skill-proposal-approved': [_T_APPROVE172],
    'kc9-skill-proposal-approve-failed': [_T_NAME172], 'kc9-skill-proposal-dismiss-confirm': [_T_DISMISS172, _T_KEY172],
    'kc9-skill-proposal-dismissed': [_T_DISMISS172], 'kc9-skill-proposal-stale': [_T_REFUSE172],
    'kc9-skill-proposal-review-stale': [_T_REFUSE172], 'kc9-skill-proposal-none': [_T_EMPTY172],
    'kc9-skill-proposal-skills-item': [_T_LIST172], 'kc9-skill-proposal-skill-added': [_T_APPROVE172],
    'kc9-skills-added-group': [_T_LIST172, _T_APPROVE172], 'kc9-skills-added-group-narrow': [_T_LIST172], 'kc9-skills-added-group-empty': [_T_EMPTY172],
}


def _service_sentence172(fid, names=None):
    names = names or _TESTS_OF172[fid]
    return ('Service routes built and tested: ' + _ROUTE172 + ' (the list is class Local; approve and dismiss are Person routes, as crates/orbynd/tests/routes.json lists them), tested in '
            + _TESTS172 + ' ' + ' and '.join(names) + '.')


_CAVEAT172 = 'Web-built and web-tested; the proposal routes are not built yet, so it draws nothing on a real service.'

# the shared tail: replaces "Limits of the evidence: ..." up to "The picture was compared"
_TAIL_OLD172_START = 'Limits of the evidence:'
_TAIL_OLD172_END = 'The picture was compared'
_TAIL_NEW172 = (
    'Limits of the evidence: the web tests run against a stubbed fetch (support.ts) and the dev-only mock web/mock/skillProposals.ts, which ships nowhere; no test runs the web against the service. '
    'The web’s own types still read a proposal’s lessons as an array of ids and a lesson’s skill as {name} (web/src/features/crew/lessons/proposals/types.ts, web/src/features/crew/lessons/types.ts), '
    'while the service answers each source lesson as {id, evidence} and a lesson’s skill as the bare name (crates/orbyn-contracts/src/crew_skill_proposals.rs, the generated web/src/generated/SkillProposal.ts and Lesson.ts; '
    'crates/orbynd/src/routes/crew_lessons_tests.rs “the_list_and_the_detail_agree_on_a_lessons_own_evidence_and_skill”), so the picture shows what the web draws from the shape it is tested with, not what it draws from the service’s answer. '
    'What the picture says about skills-local: the writer is crates/orbyn-core/src/tools/local_skills.rs (tests “writing_never_touches_a_target_repository_or_the_shared_library” and “a_secret_is_refused_with_the_contracts_words_and_nothing_is_written”), '
    'and the service calls it on Approve (' + _CORE172 + ' “approve_writes_the_skill_sets_the_state_and_audits_file_then_approval”). '
    'What the code and a named test enforce about an approved skill (crates/orbyn-core/src/tools/skills.rs): engines reach it through the MCP skill_search and skill_load tools, on a thread that uses the Default profile '
    '(“a_local_skill_reaches_the_mcp_reads_and_never_the_library”), and a thread on a chosen profile does not get it (“a_limited_profile_does_not_get_a_local_skill”); native discovery of a local skill is not built. '
    'So “Available to engines through Orbyn’s skills tools” is enforced for the MCP tools. “Added to the Default selection” is meant to read as “served to Default-profile threads”: the Default profile’s own list is the library’s alone (SkillService::profiles) '
    'and a limited profile never gets the skill. “Applies to all your projects” rests on the writer’s module comment and on tool_selection taking no project; no test found uses two projects. '
    'The pictures keep the app’s words for all three. The web sends a write only from the person’s own click (web/src/features/crew/lessons/proposals/section.test.tsx “writes nothing from a read, and the person\'s own click is the only write”). ')

# sentence corrections (old, new, frames or None for every kc9 frame that has it)
_FIXES172 = [
    ('the web draws what the read carries and no code makes a proposal yet.',
     'the web draws what the read carries, and the service makes a proposal when a lesson write completes such a group (crates/orbyn-core/src/crew/proposals.rs; core test “two_lessons_make_no_proposal_and_the_third_makes_one_from_the_fixed_template”).',
     ['kc9-skill-proposal-card']),
    ('no code builds the template yet.',
     'the service builds the template (core test “two_lessons_make_no_proposal_and_the_third_makes_one_from_the_fixed_template”) and scans the text again on Approve (core test “approve_refuses_empty_long_or_secret_text_and_writes_no_file”); '
     'the scan before a proposal is made is in the code (proposals.rs) and no test names it.',
     ['kc9-skill-proposal-review']),
    ('The sentence about the rule is the app’s copy; no code makes a proposal yet.',
     'The sentence about the rule is the app’s copy; the service applies it (core test “two_lessons_make_no_proposal_and_the_third_makes_one_from_the_fixed_template”, “groups_need_the_same_source_check_kind_and_path_class”).',
     ['kc9-skill-proposal-none']),
    ('the only code behind it is the writer’s test named above, and the service that would call it is not built.',
     'the code behind it is the writer’s test named above and the service, which calls only that writer (crates/orbyn-core/src/tools/skills.rs “a_local_write_leaves_the_library_and_a_target_repository_untouched”).',
     ['kc9-skill-proposal-confirm']),
    ('The task ids (links to each task’s thread) are Planned (ruled in pass 156): the app draws none, so a small Planned pill sits on them.',
     'The task ids (links to each task’s thread) are Planned (ruled in pass 156): the app draws none, so a small Planned pill sits on them. The service now carries each source lesson’s evidence ids '
     '(SkillProposal.lessons[].evidence; ' + _TESTS172 + ' ' + _T_LIST172 + '), but the web types a proposal’s lessons as ids only and reads no evidence, so the pill stays.',
     None),
    ('SkillsPage.tsx says the approval time, the lessons’ own evidence and the files of skills-local are not in the contract, so those rows are left out.',
     'SkillsPage.tsx (PersonalSkill) still says the approval time, the lessons’ own evidence and the files of skills-local are not in the contract, so those rows are left out. '
     'The contract now carries the first two (approved_at, asserted by ' + _TESTS172 + ' ' + _T_APPROVE172 + '; each source lesson’s evidence, by ' + _T_LIST172 + '), but the web does not read them yet, so they stay Planned. The files of skills-local are in no contract.',
     ['kc9-skill-proposal-skill-added']),
    ('No switch is drawn.',
     'The switch row above the list is drawn as in lessons-list (pass 171).',
     ['kc9-skill-proposal-approved']),
    ('so these two are drawn from the code and not claimed by a test.',
     'so these two are drawn from the code and not claimed by a test. The service now answers a lesson’s skill (crates/orbynd/src/routes/crew_lessons_tests.rs “the_list_and_the_detail_agree_on_a_lessons_own_evidence_and_skill”: '
     'a source lesson of an approved proposal answers the skill’s name) and takes the lesson out of the brief while the skill exists (' + _CORE172 + ' “approved_lessons_leave_the_brief_and_return_when_the_skill_folder_is_removed”); '
     'the chip stays Planned because no web test asserts it on a list row and the web reads skill.name where the service answers the name itself.',
     ['kc9-skill-proposal-approved']),
    ('A skill with this name already existing is not drawn; the core writer refuses a taken name (name_taken) and the web relays the service’s words.',
     'A skill with this name already existing is drawn by this same banner: the service refuses it with 409 name_taken and its own sentence, “A skill named crew-escape-src already exists on this device. Edit it instead.” '
     'or “A skill named how already exists in the shared library. Choose another name.” (' + _CORE172 + ' ' + _T_NAME172 + ' asserts both sentences; ' + _TESTS172 + ' the same name asserts the code and a message naming the library or this device). '
     'The web relays any refusal that is not stale, not_open or secret_refused in this banner (SkillProposalPage.tsx refusal()); no web test names name_taken (the refusals it tests are 500 unwritable), so it has no frame of its own. '
     'stale and not_open send the person back to Lessons with a toast instead (kc9-skill-proposal-approve-moved-on).',
     ['kc9-skill-proposal-approve-failed']),
    ('and that a proposal that moved on sends the person back with the service’s sentence.',
     'and that a proposal that moved on sends the person back with the service’s sentence (kc9-skill-proposal-approve-moved-on draws it).',
     ['kc9-skill-proposal-review']),
]

_PILL_IDS_OLD172 = 'Planned: the task ids under a lesson, as links to each task’s thread, are not drawn by the app yet (ProposalsSection.tsx, SkillProposalPage.tsx).'
_PILL_IDS_NEW172 = _PILL_IDS_OLD172 + ' The service now carries each source lesson’s evidence ids (SkillProposalLesson.evidence); the web does not read them yet.'
_PILL_SKILL_OLD172 = ('Planned: the app draws the green “Now a skill” chip and the skill’s name above a lesson that became a skill (LessonsList.tsx, LessonRow), but no test asserts it on a list row '
                      '(a search of the web tests for “Now a skill” finds only the Skills page sentence)')
_PILL_SKILL_NEW172 = _PILL_SKILL_OLD172 + '; the service now answers Lesson.skill as the skill’s name, and the web reads skill.name'

_LESSONS_LIST_OLD172 = 'the service has no such route yet, so a real service answers 404 and the section is not drawn (kc9-skill-proposal-card draws it).'
_LESSONS_LIST_NEW172 = ('the service now serves that read (' + _ROUTE172 + ', tested in ' + _TESTS172 + '), so on a real service the page draws the section, as “No proposals” while none is open '
                        '(kc9-skill-proposal-none) and as cards when one is (kc9-skill-proposal-card); this picture does not draw it and is not changed in this pass.')

_NOTE172 = (' Pass 172: app and service read at origin/main ' + _SHA172 + ' (before: ' + _OLD_SHA172 + '); the web files this caption cites draw the same words at both commits. '
            'The proposal routes and the lesson evidence are merged and tested, so the old caveat that the web draws nothing on a real service is gone. '
            'The service has the fields that the task-id links, the “Now a skill” chip and the skill page’s time and evidence rows wait for; the web does not read them yet, so those stay Planned. The picture is unchanged.')

_NOTE_NEW172 = (' Pass 172: this frame is new, drawn from the web code and tests and from the service, read at origin/main ' + _SHA172 + '.')

_NOTE_LL172 = (' Pass 172: the sentence saying the service has no skill-proposal route is corrected (app and service read at origin/main ' + _SHA172 + '); the picture is unchanged.')


def _clean_tail172(c):
    """The closing part of a processed caption (the sample-data, source, rulings and app-read sentences), without its pass notes."""
    t = c[c.index('The picture was compared'):]
    cut = t.index(' Pass 170:') if ' Pass 170:' in t else t.index(' ' + _MARK172)
    return t[:cut]


def _find172(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass172: frame not found once', i, len(hits))
    return hits[0]


def _check_text172(fid, c):
    assert '<' not in c and '>' not in c, ('pass172: raw angle bracket', fid)
    assert c.count('&') == c.count('&amp;') + c.count('&gt;') + c.count('&lt;'), ('pass172: bare ampersand', fid)
    assert '"' not in c, ('pass172: straight double quote in a caption', fid)


def _caption172(fid, c):
    assert _MARK172 not in c, ('pass172: already noted', fid)
    assert c.count(_OLD_SHA172) == 2 and c.count('(read at origin/main ' + _OLD_SHA172 + ')') == 1 and c.count('App read at origin/main ' + _OLD_SHA172 + ' (git show only') == 1, ('pass172: sha', fid)
    c2 = c.replace(_OLD_SHA172, _SHA172)
    if _CAVEAT172 in c2:
        assert c2.count(_CAVEAT172) == 1, ('pass172: caveat once', fid)
        c2 = c2.replace(_CAVEAT172, _service_sentence172(fid))
    else:
        assert fid in ('kc9-skill-proposal-skill-added', 'kc9-skills-added-group-narrow'), ('pass172: no caveat in', fid)
        first = '(read at origin/main ' + _SHA172 + ').'
        assert c2.count(first) == 1, ('pass172: first sentence', fid)
        c2 = c2.replace(first, first + ' ' + _service_sentence172(fid))
    a, b = c2.find(_TAIL_OLD172_START), c2.find(_TAIL_OLD172_END)
    assert 0 < a < b and c2.count(_TAIL_OLD172_START) == 1, ('pass172: tail', fid)
    c2 = c2[:a] + _TAIL_NEW172 + c2[b:]
    for old, new, only in _FIXES172:
        if only is not None and fid not in only:
            continue
        n = c2.count(old)
        if only is None:
            if n == 0:
                continue
            assert n == 1, ('pass172: fix once', fid, old[:40])
        else:
            assert n == 1, ('pass172: fix present once', fid, old[:40])
        c2 = c2.replace(old, new)
    for gone in ('are not built yet', 'not in crates at origin/main', 'a real service answers 404', 'is not built, and that native', 'no code makes a proposal', 'no code builds the template', 'No switch is drawn'):
        assert gone not in c2, ('pass172: stale phrase left', fid, gone)
    c2 += _NOTE172
    _check_text172(fid, c2)
    return c2


def _retitle172(fid, p):
    out = p
    for old, new in ((_PILL_IDS_OLD172, _PILL_IDS_NEW172), (_PILL_SKILL_OLD172, _PILL_SKILL_NEW172)):
        n = out.count('title="' + old + '"')
        assert n == out.count(old), ('pass172: pill title only in a title attribute', fid)
        out = out.replace('title="' + old + '"', 'title="' + new + '"')
    return out


_AFTER172 = {_NEW_A172: 'kc9-skill-proposal-confirm', _NEW_B172: 'kc9-skill-proposal-approve-failed'}

_PRE172 = list(SECTIONS)
_ids172 = [s[1] for s in SECTIONS]

if _MARK172 in SECTIONS[_find172(_KC9_172[0])][3]:
    print('crew pass 172: already applied, nothing to do')
else:
    assert _NEW_A172 not in _ids172 and _NEW_B172 not in _ids172, 'pass172: new frame ids already exist'
    _changed172 = {}
    for _i in _KC9_172:
        k = _find172(_i)
        g, i, t, c, p = SECTIONS[k]
        c2 = _caption172(_i, c)
        p2 = _retitle172(_i, p)
        # the stage is the same apart from the two tooltips (checked below by text and structure)
        assert _re.sub(r'title="[^"]*"', 'title=""', p2) == _re.sub(r'title="[^"]*"', 'title=""', p), ('pass172: picture changed beyond tooltips', _i)
        bal = _Bal169()
        bal.feed(p2)
        assert bal.bad == 0 and not bal.stack, ('pass172: unbalanced', _i)
        SECTIONS[k] = (g, i, t, c2, p2)
        _changed172[_i] = (c2, p2)

    # the one non-KC9 caption that said the proposals service does not exist
    k = _find172('lessons-list')
    g, i, t, c, p = SECTIONS[k]
    assert c.count(_LESSONS_LIST_OLD172) == 1 and _MARK172 not in c, 'pass172: lessons-list sentence'
    c2 = c.replace(_LESSONS_LIST_OLD172, _LESSONS_LIST_NEW172) + _NOTE_LL172
    _check_text172('lessons-list', c2)
    SECTIONS[k] = (g, i, t, c2, p)

    # ---- new frame A: Approve refused with stale, in the confirm dialog (section.test.tsx)
    gA, _, _, cC, pC = SECTIONS[_find172('kc9-skill-proposal-confirm')]
    _tail = _clean_tail172(cC)
    _ALERT_A = '<span role="alert" style="color:var(--red);font-size:12px">This proposal changed. Reload it and try again.</span>'
    _RA = '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Add to skills-local</span></div>'
    assert pC.count(_RA) == 1, 'pass172: dialog buttons once'
    pA = pC.replace(_RA, _ALERT_A + _RA)
    cA = ('Beta: built in the web and tested (read at origin/main ' + _SHA172 + '). ' + _service_sentence172('kc9-skill-proposal-confirm', [_T_APPROVE172, _T_REFUSE172]) + ' '
          'The Approve confirm of kc9-skill-proposal-confirm after the service refused the write because the proposal changed since the page read it (409 stale): the dialog stays open, one red line under its rows says what the service said, '
          'and the buttons are as before, so the person can press Add to skills-local again. The card behind the dialog is read again, and the confirm holds the proposal as that read has it, so the next press sends the new rev (ProposalsSection.tsx, ConfirmDialog in web/src/ui/Dialog.tsx: a red line with role alert under the dialog body). '
          'Tests (web/src/features/crew/lessons/proposals/section.test.tsx “sends the proposal\'s new revision when the person retries after a refused write”: a 409 stale, the alert in the dialog, the card showing the new text, the writes carrying rev 1 then 2; '
          '“keeps the confirm open with the service\'s own words when the write was refused”, for a 500). The sentence in the picture is the service’s own for stale (crates/orbyn-core/src/crew/tests/proposals.rs “a_stale_rev_writes_no_file” asserts “This proposal changed. Reload it and try again.” with 409 stale; '
          + _TESTS172 + ' ' + _T_REFUSE172 + ' asserts the 409 over HTTP); the web test uses a stand-in sentence, “This proposal changed since you opened it.”, because the web relays the words and does not hold its own, so no test joins the two sentences. '
          'Not drawn: the changed text itself behind the dialog (the sample text is the same as in kc9-skill-proposal-confirm). not_open takes the same path in the web code and no web test names it; name_taken likewise (see kc9-skill-proposal-approve-failed). '
          + _TAIL_NEW172 + _tail + _NOTE_NEW172)
    _check_text172(_NEW_A172, cA)
    assert _MARK172 in cA

    # ---- new frame B: the review sends the person back to Lessons with the service's sentence in a toast (review.test.tsx)
    gB, _, _, cK, pK = SECTIONS[_find172('kc9-skill-proposal-card')]
    gF = SECTIONS[_find172('kc9-skill-proposal-approve-failed')][0]
    _TOAST_B = ('<div class="toast" role="status" aria-label="This proposal changed. Reload it and try again." style="overflow:hidden"><span>This proposal changed. Reload it and try again.</span></div>')
    assert pK.count('</main>') == 1, 'pass172: main once in the card frame'
    pB = pK.replace('</main>', _TOAST_B + '</main>')
    _tailB = _clean_tail172(cK) + ' Also read for this frame: SkillProposalPage.tsx, review.test.tsx, web/src/product/ui/Toasts.tsx, web/src/product/state/ui/store.ts, web/src/ui/Dialog.tsx.'
    cB = ('Beta: built in the web and tested (read at origin/main ' + _SHA172 + '). ' + _service_sentence172('kc9-skill-proposal-review-refused', [_T_REFUSE172]) + ' '
          'What the person sees after Approve on the review page when the proposal changed since it was read (409 stale): the review closes and the Lessons page is shown, with the proposal still open in its section, read again, and a toast with the service’s sentence. '
          'The toast is plain text: the app pushes it with no kind, so it has no icon, no action and no bar (web/src/product/ui/Toasts.tsx). Nothing was written. '
          'Test (web/src/features/crew/lessons/proposals/review.test.tsx “goes back to the Lessons page, telling why, when the proposal moved on”): a 409 stale answer, the hash #/settings/crew/lessons?repo=p-app, the service’s message among the toasts, and one POST only. '
          'SkillProposalPage.tsx takes the same branch for not_open, where the list read again no longer holds an open card; no web test names not_open, so it has no frame. '
          'The sentence in the picture is the service’s own for stale (' + _CORE172 + ' “a_stale_rev_writes_no_file”); the web test uses the stand-in “This proposal changed since you opened it.”, so no test joins the web and the service sentence. '
          'The page behind the toast is kc9-skill-proposal-card (the same open proposal and the same list). '
          + _TAIL_NEW172 + _tailB + _NOTE_NEW172)
    _check_text172(_NEW_B172, cB)
    # the toast sits where the dismissed frame puts its toast: inside main, last
    assert SECTIONS[_find172('kc9-skill-proposal-dismissed')][4].count('class="toast"') == 1

    for new_id, (grp, title, cap, pic) in {
        _NEW_A172: (gA, 'Settings › Crew › Lessons: Approve refused, the proposal changed', cA, pA),
        _NEW_B172: (gF, 'Settings › Crew › Proposed skill: sent back to Lessons, the proposal changed', cB, pB),
    }.items():
        bal = _Bal169()
        bal.feed(pic)
        assert bal.bad == 0 and not bal.stack, ('pass172: unbalanced', new_id)
        at = _find172(_AFTER172[new_id])
        SECTIONS.insert(at + 1, (grp, new_id, title, cap, pic))

    # ---- asserts
    assert len(SECTIONS) == len(_PRE172) + 2, 'pass172: count'
    assert [s[1] for s in SECTIONS if s[1] not in (_NEW_A172, _NEW_B172)] == _ids172, 'pass172: ids or order changed'
    assert SECTIONS[_find172(_NEW_A172)][1:2] == (_NEW_A172,) and _find172(_NEW_A172) == _find172('kc9-skill-proposal-confirm') + 1
    assert _find172(_NEW_B172) == _find172('kc9-skill-proposal-approve-failed') + 1
    _touched172 = set(_KC9_172) | {'lessons-list', _NEW_A172, _NEW_B172}
    _old172 = {s[1]: s for s in _PRE172}
    for new in SECTIONS:
        if new[1] in (_NEW_A172, _NEW_B172):
            continue
        old = _old172[new[1]]
        assert new[0] == old[0] and new[2] == old[2], ('pass172: group or title changed', new[1])
        if new[1] not in _touched172:
            assert new == old, ('pass172: another section changed', new[1])
    for _i in _KC9_172:
        c = SECTIONS[_find172(_i)][3]
        assert c.count('(read at origin/main ' + _SHA172 + ')') == 1 and _OLD_SHA172 not in c.replace('(before: ' + _OLD_SHA172 + ')', ''), ('pass172: commit', _i)
        assert 'Service routes built and tested:' in c and c.count(_MARK172) == 1, ('pass172: service sentence', _i)
    print('crew pass 172: %d KC9 frames re-judged against the merged routes (service sentence, tail, sha %s), lessons-list sentence corrected, 2 frames added (%s, %s); %d screens, ids stable, nothing removed'
          % (len(_KC9_172), _SHA172, _NEW_A172, _NEW_B172, len(SECTIONS)))
