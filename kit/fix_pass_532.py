#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 532: promote redact-off-indicator and redact-ledger in
artifacts/engineer-designs.html from Planned to Beta for shipped app PR #2970
(merge 44a4f0ed9, feat(redaction): add Redaction off indicator and Redaction ledger).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 532 (app #2970, merge 44a4f0ed9)."

OLD_CHIP = '<span class="sbb-label">Planned</span>'
NEW_CHIP = '<span class="sbb-label">Beta</span>'

REPLACEMENTS = {
    "redact-off-indicator": (
        "<p>Not for the beta: While redaction is off for a project its threads show "
        "“Redaction off” in the header, beside the branch, until it is turned back on. "
        "The chip is neutral, not red: nothing failed, but the person can see that agents "
        "in this thread read secrets as they are. Clicking it opens Settings › Secrets. "
        "The chip is Planned: the app draws no “Redaction off” label in a thread header "
        "(the words appear only in the Manage list of Settings › Secrets), although what "
        "agents read is hidden by default and a project can be switched off from there. "
        "Pass 372 (app origin/main 346b24852). Pass 374 (app origin/main 346b24852). "
        'Designer spec: when a project turns off "What agents read" redaction, show a '
        'neutral muted "Redaction off" chip beside the branch in its thread headers '
        "(never red), clicking through to Settings › Secrets › Manage. Pass 504.</p>",
        "<p>Beta (jsdom-tested; app #2970, merge 44a4f0ed9, "
        "web/src/features/thread/RedactionOffChip.test.tsx): While redaction is off "
        "for a project (or agents redaction is off globally), its thread headers show a "
        "neutral muted “Redaction off” chip beside the branch until it is turned back "
        "on (never red: nothing failed, but the person can see that agents in this "
        "thread read secrets as they are). The chip is omitted for projects whose "
        "redaction stays on, updates live, and navigates to Settings › Secrets › Manage "
        "when clicked. Verified in web/src/features/thread/RedactionOffChip.test.tsx, "
        "crates/orbyn-core/src/redaction/tests.rs, and "
        "crates/orbynd/src/routes/secrets_tests.rs. Pass 372 (app origin/main 346b24852). "
        f"Pass 374 (app origin/main 346b24852). {PIN}</p>",
    ),
    "redact-ledger": (
        "<p>Not for the beta: The Crew ledger records what the crew did. Crew blocks "
        "every recognised format, so a recognised secret cannot be stored in the ledger "
        "or in a Crew object: a value is masked before an entry is written, the entry "
        "says how many values were hidden, and a write that would store one is stopped "
        "by Crew’s rule “no secrets in any object”. The masked entries look the same "
        "wherever the ledger is shown. Shown here as ledger rows in the Activity tab "
        "(the Activity tab in the code lists the thread’s timeline, so the ledger rows "
        "are Planned); Crew Designs’ report and Flow pages use the same mask. "
        "Pass 372 (app origin/main 346b24852). Pass 374 (app origin/main 346b24852). "
        "Designer spec: Crew ledger entries always redact recognised formats on write, "
        'displaying a non-interactive "On, locked" badge and muted "N values hidden" '
        "count with no reveal control. Pass 504.</p>",
        "<p>Beta (jsdom-tested; app #2970, merge 44a4f0ed9, "
        "web/src/features/panels/activity/RedactionLedger.test.tsx &amp; "
        "web/src/features/crew/autopilot/approvals/ledger.test.tsx): The Crew ledger "
        "records what the crew did. Crew blocks every recognised format, so a recognised "
        "secret cannot be stored in the ledger or in a Crew object: entries redact "
        "recognised secret formats on write, display the non-interactive “On, locked” "
        "badge, masked summaries, categories, timestamps, and muted hidden-value counts "
        "with no raw secrets or reveal controls, and a write that would store one is "
        "stopped by Crew’s rule “no secrets in any object”. The masked entries look the "
        "same wherever the ledger is shown: inside the thread Activity tab and Crew "
        "approval log rows (with empty state and error/retry handling); Crew Designs’ "
        "report and Flow pages use the same mask. Verified in "
        "web/src/features/panels/activity/RedactionLedger.test.tsx, "
        "web/src/features/crew/autopilot/approvals/ledger.test.tsx, "
        "crates/orbyn-core/src/redaction/tests.rs, and "
        "crates/orbynd/src/routes/secrets_tests.rs. Pass 372 (app origin/main 346b24852). "
        f"Pass 374 (app origin/main 346b24852). {PIN}</p>",
    ),
}

TARGET_IDS = list(REPLACEMENTS.keys())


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


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
    return s.replace(a, b)


def sec(t, i):
    matches = re.findall(r'<section id="%s">.*?</section>' % re.escape(i), t, re.S)
    assert len(matches) == 1, (i, len(matches))
    return matches[0]


def edit_doc(t, i, old_p, new_p):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert OLD_CHIP in h2_before, (i, "missing Planned chip")
    stage_before = o.split('<div class="stage">', 1)[1]

    s = rep(o, h2_before, rep(h2_before, OLD_CHIP, NEW_CHIP))
    s = rep(s, old_p, new_p)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before.replace(OLD_CHIP, NEW_CHIP), (i, "unexpected h2 change")
    assert NEW_CHIP in h2_after and OLD_CHIP not in h2_after, (i, "chip promotion failed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert PIN in s, (i, "missing PIN")
    assert "Not for the beta:" not in s, (i, "stale Not for the beta")
    assert "Designer spec:" not in s, (i, "stale Designer spec")
    assert "Pass 504" not in s, (i, "stale Pass 504")
    assert "The chip is Planned:" not in s, (i, "stale chip Planned")
    assert "ledger rows are Planned" not in s, (i, "stale ledger Planned")
    assert bal(s) == 0, i
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 532: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        old_p, new_p = REPLACEMENTS[sec_id]
        t1 = edit_doc(t1, sec_id, old_p, new_p)

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))
    assert "&amp;lt;" not in t1 and "&amp;gt;" not in t1 and "&amp;amp;" not in t1, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t1)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 532 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
