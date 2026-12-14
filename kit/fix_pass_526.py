#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 526: reconcile runpage-verify, runpage-other-device, runpage-publish-menu,
runpage, and runpage-static in artifacts/engineer-designs.html with shipped
app PR #2964 (merge d800d4636, Fixes #2879).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 526 (app #2964, merge d800d4636, Fixes #2879)"

TARGET_IDS = [
    "runpage-verify",
    "runpage-other-device",
    "runpage-publish-menu",
    "runpage",
    "runpage-static",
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


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
    return s.replace(a, b)


def sec(t, i):
    matches = re.findall(r'<section id="%s">.*?</section>' % re.escape(i), t, re.S)
    assert len(matches) == 1, (i, len(matches))
    return matches[0]


def edit_doc(t, i, fn, promote_beta=False):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    if promote_beta:
        assert '<span class="sbb-label">Planned</span>' in h2_before, (i, "missing Planned chip")
    else:
        assert '<span class="sbb-label">Beta</span>' in h2_before, (i, "missing Beta chip")
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    if promote_beta:
        expected_h2 = h2_before.replace(
            '<span class="sbb-label">Planned</span>',
            '<span class="sbb-label">Beta</span>',
        )
        assert h2_after == expected_h2, (i, "unexpected h2 change", h2_after)
    else:
        assert h2_before == h2_after, (i, "h2 changed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def update_runpage_verify(s):
    s = rep(
        s,
        '<span class="sbb-label">Planned</span></h2>',
        '<span class="sbb-label">Beta</span></h2>',
    )
    s = rep(
        s,
        "Not for the beta: Planned: the signed proof and `orbyn verify` are not in the beta; "
        "the run page, its checks and its findings are real. When it ships, verify opens a dialog "
        "with the command anyone can run and the result of running it here: the signature, the "
        "commit it covers, the statement type, the checks and the reviewers by vendor. It will say "
        "what verifying means and what it doesn\u2019t: it does not run the checks again. "
        "\u201cVerify from file\u201d checks an offline copy. The command and the result shown are examples.",
        'Beta (jsdom-tested; app #2964, merge d800d4636, Fixes #2879, '
        'web/src/features/crew/runpage/RunPage.test.tsx: Verify signed proof \u2014 Ed25519 signing + '
        'POST /api/crew/flow/runs/{id}/verify against run manifest digest and local signing key '
        'shows green "Verified \u00b7 signed at {time}", red "Proof does not match", or muted '
        '"Not signed on this device" without blocking reading, clears stale status on retry failure, '
        'and aborts in-flight checks on task switch; orbyn verify CLI and offline "Verify from file" '
        'remain noted as unbuilt).',
    )
    s = rep(
        s,
        'Designer spec (#2879): Verify runs POST /api/crew/flow/runs/{id}/verify against the run '
        'manifest digest and local signing key, showing neutral green "Verified \u00b7 signed at {time}" '
        'on match, red "Proof does not match" on digest mismatch, or muted "Not signed on this device" '
        'when no local key exists; verification never blocks reading the run page. Pass 494 (#2879).',
        f"The earlier stage snapshot still shows the Planned dialog and example command. {PIN}.",
    )
    return s


def update_runpage_other_device(s):
    s = rep(
        s,
        '<span class="sbb-label">Planned</span></h2>',
        '<span class="sbb-label">Beta</span></h2>',
    )
    s = rep(
        s,
        "Not for the beta: The Run tab is Planned.",
        "Beta (jsdom-tested; app #2964, merge d800d4636, Fixes #2879, "
        "web/src/features/crew/runpage/RunPage.test.tsx: opening a saved run page from another "
        "device renders read-only snapshot from saved payload with muted banner and disabled live "
        "actions when task_id is absent or live task returns 404, with no error alert).",
    )
    s = rep(
        s,
        'Designer spec (#2879): when opening a saved run page whose task_id is absent on this device, '
        'render the read-only snapshot from the saved HTML/JSON payload with a neutral muted banner '
        '("Opened from a saved file \u00b7 live task not on this device") and disable live-task actions '
        '(Open thread, Re-run) cleanly without an error alert. Pass 494 (#2879).',
        f"The earlier stage snapshot still shows the Planned Run tab card. {PIN}.",
    )
    return s


def update_runpage_publish_menu(s):
    tail = (
        f' {PIN}: Share a link checkbox keeps Planned badge and disabled state with tooltip '
        '"Requires a hosted share link" (web/src/features/crew/runpage/RunPage.publish.test.tsx).'
    )
    return rep(s, '</p><div class="stage">', f'{tail}</p><div class="stage">')


def update_runpage(s):
    s = rep(
        s,
        "The signed proof is Planned and draws no example values.",
        'Signed proof and Verify shipped (app #2964, merge d800d4636, Fixes #2879, '
        'web/src/features/crew/runpage/RunPageFrames.test.tsx: "Signed proof" heading without '
        'Planned pill and Verify button enabled; the earlier stage snapshot still shows the '
        'Planned pill and disabled Verify button).',
    )
    s = rep(
        s,
        "RunPageFrames.test.tsx \u201crunpage: a crew's Run page draws the header, the actions, "
        "the brief, the checks, the findings, what was not verified and the Planned signed proof\u201d",
        'RunPageFrames.test.tsx (header, actions, brief, checks, findings, what was not verified, '
        'and "Signed proof" heading without Planned pill with Verify button enabled; '
        'app #2964, merge d800d4636, Fixes #2879)',
    )
    return rep(s, '</p><div class="stage">', f' {PIN}.</p><div class="stage">')


def update_runpage_static(s):
    s = rep(
        s,
        "; the signed proof stays Planned (and the earlier stage snapshot names Plan and pull "
        "request URL and head as Planned), so the page draws no key, statement or verify command.",
        '; signed proof and Verify shipped (app #2964, merge d800d4636, Fixes #2879, '
        'web/src/features/crew/runpage/RunPageFrames.test.tsx: "Signed proof and verify" removed '
        'from Still Planned on runpage-static; the earlier stage snapshot still lists Plan, Pull '
        'request URL and head, and Signed proof and verify under Still Planned).',
    )
    return rep(s, '</p><div class="stage">', f' {PIN}.</p><div class="stage">')


UPDATERS = {
    "runpage-verify": (update_runpage_verify, True),
    "runpage-other-device": (update_runpage_other_device, True),
    "runpage-publish-menu": (update_runpage_publish_menu, False),
    "runpage": (update_runpage, False),
    "runpage-static": (update_runpage_static, False),
}


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 526: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        fn, promote_beta = UPDATERS[sec_id]
        t1 = edit_doc(t1, sec_id, fn, promote_beta=promote_beta)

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
    print(f"Pass 526 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
