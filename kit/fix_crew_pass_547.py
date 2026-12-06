#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 547: promote worker-question-inbox-row to Beta and reconcile
worker-question-inbox-row, needsyou-inbox-question, needs-one-source-inbox,
and crew-card-answer in artifacts/crew-designs.html with shipped
orbyn-engineering#2983 (merge 92ecf0b07, Pass 505). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2983 = "Pass 547 (app #2983, merge 92ecf0b07)"

EXPECTED_BAD_BAL = [
    "needsyou-could-not-start",
    "needsyou-could-not-start-narrow",
    "autonomy-override-warning",
    "autonomy-override-off-warning",
]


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


def tag_seq(x):
    return re.findall(r"</?[a-zA-Z0-9]+\b[^>]*>", x)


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


def edit_doc(t, i, fn, allow_h2_change=False):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    tags_before = tag_seq(o)
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    if not allow_h2_change:
        assert h2_after == h2_before, (i, "heading changed", h2_after)
    assert tag_seq(s) == tags_before, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    for p_match in re.finditer(r"<p\b[^>]*>(.*?)</p>", s, re.S):
        text_only = re.sub(r"<[^>]+>", "", p_match.group(1))
        assert "<" not in text_only and ">" not in text_only, (
            i,
            "unescaped angle bracket in prose",
            text_only,
        )
    return rep(t, o, s)


def edit_worker_question_inbox_row(s):
    s = rep(
        s,
        '<span class="sbb-label">Planned</span>',
        '<span class="sbb-label">Beta</span>',
    )
    old_p = (
        "<p>Planned: the existing \u201cAsked you a question\u201d row for a worker\u2019s "
        "question, now answered in the worker\u2019s thread; not built (app PR #2826 raises the "
        "item; the answer surface is worker-question-pending). The row is the one the app draws "
        "today (kind task_needs_person; \u201cTask\u201d and the task id, the question line as "
        "plain text, or \u201cThe worker is waiting for your answer.\u201d when the service hides "
        "it), with its one action, Open thread, which opens the worker\u2019s thread "
        "(item.thread_id) where the question card waits. There is still no Answer here, no Yes "
        "or No and no inline reply on the Inbox row, as in the attention-inbox frames: answering "
        "stays in the thread. No Dismiss: the service clears the row when the question is "
        "answered. A task with no thread has no button. The count under Needs you and Questions "
        "is one, and the Crew number in the sidebar agrees. Not asserted: pixels, colours, "
        "motion; the second row of needsyou-inbox-question, which is left out here. Sample data: "
        "ids, question and times are examples. Pass 454 (a crew worker\u2019s question is "
        "answered in the worker\u2019s thread; app PR #2826 raises the item). Designer spec: a "
        "worker's crew_ask question renders in Needs you with worker role, question text, inline "
        "reply input, and Submit button, delivering the answer directly to the paused crew_ask "
        "call. Pass 505.</p>"
    )
    new_p = (
        "<p>Beta (app #2983, merge 92ecf0b07, Pass 505): open crew_ask worker questions surface "
        "directly from crew_messages and support inline replies in Needs you. "
        "Rust/service (crates/orbyn-core/src/crew/needs_you.rs, bus/post.rs, "
        "store/crew_needs_you.rs, POST /api/crew/needs-you/answer, "
        "Core::crew_answer_bus_question, NeedsYouItem { question_id, worker_role }, "
        "NeedsYouAnswerBody, NeedsYouAnswered): open crew_ask worker questions surface directly "
        "from crew_messages with question_id and scrubbed worker_role and wake paused crew_ask "
        "calls live (or deliver to the worker if timed out), verified in "
        "crates/orbyn-core/src/crew/tests/needs_you_crew_ask.rs "
        "(paused_crew_ask_renders_in_needs_you_and_wakes_live_when_answered, "
        "timed_out_crew_ask_stays_listed_and_delivers_to_worker_when_answered, "
        "multiple_open_crew_ask_questions_are_all_surfaced_until_answered) and "
        "crates/orbynd/src/routes/crew_needs_you_tests.rs "
        "(needs_you_answer_requires_person_key_local_only_preview_and_delivers_answer). "
        "Web (web/src/features/crew/needsyou/NeedsYou.tsx InlineQuestionReply inside NeedsRow "
        "and narrow NeedsCard, NeedsYouInbox.tsx): renders worker role, question text, inline "
        'reply input (placeholder="Write a reply\u2026", aria-label="Reply to &lt;who&gt;"), '
        "and Submit button (disabled when blank, busy, or viewing remotely), clears the row on "
        'success, and shows role="alert" preserving typed reply on failure '
        "(web/src/features/crew/needsyou/crewAskQuestions.test.tsx); legacy task_needs_person "
        f"items without question_id keep Open thread alone. {PIN_2983}.</p>"
    )
    return rep(s, old_p, new_p)


def edit_needsyou_inbox_question(s):
    return rep(
        s,
        "Sample data: ids, questions and times are examples. Pass 226 note.</p>",
        "Sample data: ids, questions and times are examples. Pass 226 note. "
        f"{PIN_2983}: qualifies \u201cThere is no Answer button, because nothing in the app "
        "answers from the Inbox\u201d \u2014 open crew_ask questions (question_id set) now "
        "render the inline reply input + Submit button (POST /api/crew/needs-you/answer) in "
        "NeedsRow and NeedsCard (InlineQuestionReply in NeedsYou.tsx, "
        "crewAskQuestions.test.tsx), while non-crew_ask questions without question_id still use "
        "Open thread alone.</p>",
    )


def edit_needs_one_source_inbox(s):
    return rep(
        s,
        "Pass 502 (app #2948, merge 025032801, M23 stop sentences real E2E).</p>",
        "Pass 502 (app #2948, merge 025032801, M23 stop sentences real E2E). "
        f"{PIN_2983}: open crew_ask questions (question_id) now offer inline reply + Submit "
        "via POST /api/crew/needs-you/answer (NeedsYou.tsx, crewAskQuestions.test.tsx, "
        "needs_you_crew_ask.rs); merge_waiting (row 3) stays Planned.</p>",
    )


def edit_crew_card_answer(s):
    return rep(
        s,
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run).</p>",
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run). "
        f"{PIN_2983}: while answering from the Taskboard card stays Planned, the Needs you inbox "
        "(worker-question-inbox-row) now delivers live answers to paused crew_ask calls via "
        "POST /api/crew/needs-you/answer (Core::crew_answer_bus_question, "
        "crew_needs_you_tests.rs, crewAskQuestions.test.tsx).</p>",
    )


EDITS = [
    ("worker-question-inbox-row", edit_worker_question_inbox_row, True),
    ("needsyou-inbox-question", edit_needsyou_inbox_question, False),
    ("needs-one-source-inbox", edit_needs_one_source_inbox, False),
    ("crew-card-answer", edit_crew_card_answer, False),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2983) == len(EDITS):
        print("Pass 547: already applied (0 changes)")
        sys.exit(0)

    for fid, fn, allow_h2 in EDITS:
        t = edit_doc(t, fid, fn, allow_h2_change=allow_h2)

    assert t.count(PIN_2983) == len(EDITS), t.count(PIN_2983)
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
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 547 applied: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")


if __name__ == "__main__":
    main()
