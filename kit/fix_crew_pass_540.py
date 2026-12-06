#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 540: reconcile kc9-skill-proposal-skill-added (Planned -> Beta),
kc9-skills-added-group-narrow, kc9-skills-added-group,
lessons-card-not-in-brief-skill, kc9-skill-proposal-approved, and 17 sibling
kc9-* frames in artifacts/crew-designs.html with shipped orbyn-engineering#2976
(merge 1e561d730).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2976 = "Pass 540 (app #2976, merge 1e561d730)"

EXPECTED_BAD_BAL = [
    "needsyou-could-not-start",
    "needsyou-could-not-start-narrow",
    "autonomy-override-warning",
    "autonomy-override-off-warning",
]

ADDED_GROUP_NOTE_2976 = (
    " Reconciled with #2976 (merge 1e561d730): web/src/features/skills/AddedSkillsSection.tsx "
    "(AddedGroup) groups Added from lessons into an accessible collapsible toggle "
    "(aria-expanded, aria-controls, collapsed by default) at &lt;= 640 px while keeping it "
    "expanded without a collapse toggle on wide desktop; verified in "
    "web/src/features/skills/narrowFrames.test.tsx (“groups added skills in a collapsible list "
    "at 320/520/640 px and keeps source/count reachable”, “keeps Added from lessons expanded on "
    "wide desktop without a collapse toggle”, “declares the 800, 640 and 500 px grid steps and "
    f"the phone padding”) and web/e2e/real/crew-proposals.spec.ts. {PIN_2976}."
)

LESSON_PILL_NOTE_2976 = (
    " Reconciled with #2976 (merge 1e561d730): LessonParts.tsx LessonSkillPill renders the "
    "neutral .cx-apchip “Added as skill” pill paired with a read-only link "
    '(title="Open read-only skill file for &lt;skill&gt;") on both LessonsList.tsx and '
    "LessonCard.tsx, and ProposalsSection.tsx re-reads lessons after approval; verified in "
    "web/src/features/crew/lessons/card.test.tsx, "
    "web/src/features/crew/lessons/list.skill.test.tsx (“draws the neutral Added as skill pill, "
    "the read-only skill link and that it is not used now”), and "
    f"web/e2e/real/crew-proposals.spec.ts (“Added as skill”, count 3). {PIN_2976}."
)


class Bal(HTMLParser):
    V = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def rep(s, a, b, count=1):
    assert s.count(a) == count, ("mismatch", a[:90], s.count(a), count)
    return s.replace(a, b)


def sec(t, i):
    marker = '<section id="%s">' % i
    assert t.count(marker) == 1, (i, t.count(marker))
    start = t.index(marker)
    depth = 0
    for m in re.finditer(r"<section\b[^>]*>|</section>", t[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return t[start : start + m.end()]
    raise AssertionError((i, "unclosed section"))


def check_p_entities(s, sid):
    m = re.search(r"<p>(.*?)</p>", s, re.S)
    assert m, (sid, "missing <p>")
    inner = m.group(1)
    assert "<" not in inner and ">" not in inner, (sid, "unescaped angle bracket in <p>")
    assert not re.search(r"&(?!(?:lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);)", inner), (
        sid,
        "bare ampersand in <p>",
    )


def edit_doc(t, i, fn, promote_h2=False, stage_unchanged=True):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    if promote_h2:
        assert " (Planned)</h2>" in h2_before, (i, "missing (Planned)", h2_before)
        assert h2_after == h2_before.replace(" (Planned)</h2>", "</h2>"), (i, h2_after)
    else:
        assert h2_after == h2_before, (i, "heading changed", h2_after)
    if stage_unchanged:
        stage_after = s.split('<div class="stage">', 1)[1]
        assert stage_after == stage_before, (i, "stage changed unexpectedly")
    check_p_entities(s, i)
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    assert "Now a skill" not in s, (i, "stale Now a skill remaining")
    return rep(t, o, s)


def edit_kc9_skill_proposal_skill_added(s):
    s = rep(
        s,
        "<h2>Skills: the skill page after it was added (Planned)</h2>",
        "<h2>Skills: the skill page after it was added</h2>",
    )
    s = rep(
        s,
        "Planned: not claimed from the built web (read at origin/main 71324de4d).",
        "Beta: built in the web and tested (app #2976, merge 1e561d730).",
    )
    s = rep(
        s,
        "The built page (PersonalSkill in SkillsPage.tsx) is one column: the name, the subtitle "
        "“Personal · Added from 3 lessons · All your projects”, one button, Use in a new thread, "
        "then “What it does” and “Where it came from” with “Added by you.” and the sentence "
        "“The lessons stay on the Lessons page, marked Now a skill. While the skill exists they "
        "do not go into briefs.” followed by the Default-selection sentence. Test "
        "(web/src/features/skills/SkillsPage.crew.test.tsx “draws one skill added from lessons on "
        "its own page”) asserts exactly that. This picture draws more than the app does, so it "
        "stays Planned: Open folder; the time in “Added by you, Sat 7 Nov, 16:48”; one row per "
        "source lesson with its task ids; and a Files panel with SKILL.md in a second column. "
        "SkillsPage.tsx (PersonalSkill) still says the approval time, the lessons’ own evidence "
        "and the files of skills-local are not in the contract, so those rows are left out. The "
        "contract now carries the first two (approved_at, asserted by "
        "crates/orbynd/src/routes/crew_skill_proposals_tests.rs "
        "“approving_writes_the_skill_and_the_second_approve_is_not_open”; each source lesson’s "
        "evidence, by “three_learned_lessons_make_one_open_proposal_with_their_evidence”), but "
        "the web does not read them yet, so they stay Planned. The files of skills-local are in "
        "no contract. “Use in a new thread” follows the app’s rule: it is offered when the skill "
        "is enabled, and the app’s default selection enables every skill except the rea and social "
        "ones; the built page always offers it for an added skill. Picture and title unchanged in "
        "this pass; the limit is the page layout and the four extras above, not the words.",
        "Reconciled with #2976 (merge 1e561d730): web/src/features/skills/PersonalSkillView.tsx "
        "now renders Added by you · &lt;moment&gt; (falling back to Added by you. when "
        "approved_at is absent), “The lessons stay on the Lessons page, marked Added as skill. "
        "While the skill exists they do not go into briefs.” followed by the Default-profile "
        "sentence, source lesson links with EvidenceIds, and the read-only Files (SKILL.md + "
        "Read-only pill) viewer; note that Open folder in the stage mockup remains a non-shipped "
        "visual sketch (PersonalSkillView renders only Use in a new thread). Verified in "
        "web/src/features/skills/SkillsPage.crew.test.tsx (“draws one skill added from lessons on "
        "its own page with approval time, source lessons and read-only SKILL.md”, “falls back to "
        "Added by you. when approved_at is absent and renders skill text safely as plain text”) "
        "and web/e2e/real/crew-proposals.spec.ts. “Use in a new thread” follows the app’s rule: "
        "it is offered when the skill is enabled, and the app’s default selection enables every "
        "skill except the rea and social ones; the built page always offers it for an added skill.",
    )
    s = rep(
        s,
        "The service has the fields the skill page’s time and evidence rows wait for; the web does "
        "not read them there yet (PersonalSkill in web/src/features/skills/SkillsPage.tsx draws "
        "“Added by you.” and no time or evidence), so those stay Planned. Pass 190: the task-id "
        "links and the Now a skill chip are built and tested elsewhere "
        "(web/src/features/crew/lessons/proposals/section.test.tsx “shows each unfolded row's "
        "evidence ids: task links, an escape link and a revert as plain text”; "
        "web/src/features/crew/lessons/list.skill.test.tsx “draws the Now a skill chip, the "
        "skill's link and that it is not used now”).",
        "The service carries approved_at and each source lesson’s evidence, and "
        "PersonalSkillView.tsx now renders both along with read-only SKILL.md (app #2976). "
        "Pass 190: the task-id links and the Added as skill pill are built and tested elsewhere "
        "(web/src/features/crew/lessons/proposals/section.test.tsx “shows each unfolded row's "
        "evidence ids: task links, an escape link and a revert as plain text”; "
        "web/src/features/crew/lessons/list.skill.test.tsx “draws the neutral Added as skill pill, "
        "the read-only skill link and that it is not used now”).",
    )
    s = rep(
        s,
        'Designer spec: when a lesson graduates into a skill, display a neutral "Added as skill" '
        "pill with a read-only link to the skill file and group added skills in a collapsible list "
        "on narrow widths (kc9-skills-added-group-narrow). Pass 505.",
        f"{PIN_2976}.",
    )
    s = rep(s, "marked Now a skill.", "marked Added as skill.")
    return s


def edit_kc9_skills_added_group_narrow(s):
    s = rep(s, "Now a skill", "Added as skill", count=3)
    s = rep(s, "Pass 259 (app origin/main f1cf0e1f1).</p>", f"Pass 259 (app origin/main f1cf0e1f1).{ADDED_GROUP_NOTE_2976}</p>")
    return s


def edit_kc9_skills_added_group(s):
    s = rep(s, "Now a skill", "Added as skill", count=3)
    s = rep(
        s,
        "Re-read at origin/main 9938b23bb (git show only; tests read, not run).</p>",
        f"Re-read at origin/main 9938b23bb (git show only; tests read, not run).{ADDED_GROUP_NOTE_2976}</p>",
    )
    return s


def edit_lessons_card_not_in_brief_skill(s):
    s = rep(
        s,
        "the list says “Now a skill” on its row.",
        "the list says “Added as skill” on its row.",
    )
    s = rep(
        s,
        "The list’s “Now a skill” chip is drawn by LessonsList.tsx and no test asserts it.",
        "The neutral “Added as skill” pill and read-only skill link are rendered by "
        "LessonParts.tsx (LessonSkillPill) on both LessonsList.tsx and LessonCard.tsx, and "
        "verified in card.test.tsx and list.skill.test.tsx.",
    )
    s = rep(
        s,
        "Pass 168: the State sentence and the card are built and tested at origin/main 5a36021f5; the frame is Beta.</p>",
        f"Pass 168: the State sentence and the card are built and tested at origin/main 5a36021f5; the frame is Beta.{LESSON_PILL_NOTE_2976}</p>",
    )
    return s


def edit_kc9_skill_proposal_approved(s):
    s = rep(
        s,
        "Asserted by web/src/features/crew/lessons/list.skill.test.tsx “draws the Now a skill chip, "
        "the skill's link and that it is not used now”: the lessons carry a green “Now a skill” "
        "chip with the skill’s name as a link and a line “… not used now, it is a skill”.",
        "Asserted by web/src/features/crew/lessons/list.skill.test.tsx “draws the neutral Added as "
        "skill pill, the read-only skill link and that it is not used now”: the lessons carry a "
        "neutral “Added as skill” pill with the skill’s name as a read-only link and a line "
        "“… not used now, it is a skill”.",
    )
    s = rep(
        s,
        "The lessons behind the new skill carry the green “Now a skill” chip and the skill’s name "
        "above their text",
        "The lessons behind the new skill carry the neutral “Added as skill” pill and the skill’s "
        "name above their text",
    )
    s = rep(
        s,
        '<span class="apchip ok">Now a skill</span>',
        '<span class="apchip">Added as skill</span>',
        count=3,
    )
    s = rep(s, "Now a skill", "Added as skill", count=4)
    s = rep(
        s,
        "Re-read at origin/main 9938b23bb (git show only; tests read, not run).</p>",
        f"Re-read at origin/main 9938b23bb (git show only; tests read, not run).{LESSON_PILL_NOTE_2976}</p>",
    )
    return s


def make_simple_now_a_skill_edit(expected_count):
    def _edit(s):
        return rep(s, "Now a skill", "Added as skill", count=expected_count)

    return _edit


SIBLING_COUNTS = [
    ("kc9-skill-proposal-card", 4),
    ("kc9-skill-proposal-card-narrow", 4),
    ("kc9-skill-proposal-review", 4),
    ("kc9-skill-proposal-review-narrow", 4),
    ("kc9-skill-proposal-review-refused", 4),
    ("kc9-skill-proposal-confirm", 4),
    ("kc9-skill-proposal-confirm-refused", 1),
    ("kc9-skill-proposal-approving", 4),
    ("kc9-skill-proposal-approve-failed", 4),
    ("kc9-skill-proposal-approve-moved-on", 1),
    ("kc9-skill-proposal-dismiss-confirm", 4),
    ("kc9-skill-proposal-dismissed", 3),
    ("kc9-skill-proposal-stale", 4),
    ("kc9-skill-proposal-review-stale", 4),
    ("kc9-skill-proposal-none", 3),
    ("kc9-skill-proposal-skills-item", 3),
    ("kc9-skills-added-group-empty", 3),
]

PRIMARY_EDITS = [
    ("kc9-skill-proposal-skill-added", edit_kc9_skill_proposal_skill_added, True, False),
    ("kc9-skills-added-group-narrow", edit_kc9_skills_added_group_narrow, False, True),
    ("kc9-skills-added-group", edit_kc9_skills_added_group, False, True),
    ("lessons-card-not-in-brief-skill", edit_lessons_card_not_in_brief_skill, False, True),
    ("kc9-skill-proposal-approved", edit_kc9_skill_proposal_approved, False, False),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2976) == len(PRIMARY_EDITS) and t.count("Now a skill") == 0:
        print("Pass 540: already applied (0 changes)")
        sys.exit(0)

    t = rep(
        t,
        '/* Pass 170: the green "Now a skill" chip above a lesson\'s text (lessons.css .cx-lsskill, .cx-lsskillname) */',
        '/* Pass 170 (reconciled Pass 540): the neutral "Added as skill" pill above a lesson\'s text (lessons.css .cx-lsskill, .cx-lsskillname) */',
    )

    for fid, fn, promote_h2, stage_unchanged in PRIMARY_EDITS:
        t = edit_doc(t, fid, fn, promote_h2=promote_h2, stage_unchanged=stage_unchanged)

    for fid, count in SIBLING_COUNTS:
        t = edit_doc(t, fid, make_simple_now_a_skill_edit(count), promote_h2=False, stage_unchanged=True)

    assert t.count(PIN_2976) == len(PRIMARY_EDITS), t.count(PIN_2976)
    assert t.count("Now a skill") == 0, ("remaining Now a skill", t.count("Now a skill"))
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)) == 677, (len(ids), len(set(ids)))
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"

    bad_bal = [i for i in ids if bal(sec(t, i)) != 0]
    assert bad_bal == EXPECTED_BAD_BAL, ("unexpected bad_bal", bad_bal)

    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(
            f"dry run ok: {size_bytes} bytes, {len(ids)} sections, "
            f"Now a skill={t.count('Now a skill')}, bad_bal={bad_bal}"
        )
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(
        f"Pass 540 applied: {size_bytes} bytes, {len(ids)} sections, "
        f"Now a skill={t.count('Now a skill')}, bad_bal={bad_bal}"
    )


if __name__ == "__main__":
    main()
