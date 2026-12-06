#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 521: reconcile provider-opencode in artifacts/engineer-designs.html
with shipped app PR #2958 (merge 775015928, Part of #511).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 521 (app #2958, merge 775015928, Part of #511)"

TARGET_IDS = [
    "provider-opencode",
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


def edit_doc(t, i, fn):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert '<span class="sbb-label">Beta</span>' in h2_before, (i, "missing Beta chip")
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def update_opencode(s):
    return rep(
        s,
        'Designer spec (#511): include a "Crew tiers" row linking to Settings › '
        "Crew tier mapping (matching Claude Code and Codex detail pages), and probe "
        "the installed OpenCode version against the 2.0.0 minimum (1.x renders a "
        'neutral amber "Limited support" pill with note "OpenCode 1.x has limited '
        'support; upgrade to 2.0+ for full tool support", while an unreadable '
        'version renders muted "Version not reported" without an error alert). '
        "Pass 499 (#511).",
        "Built &amp; tested (app #2958, merge 775015928, Part of #511): "
        "ProviderDetail shows the Crew tiers link across beta providers (OpenCode, "
        "Claude Code, Codex) when Crew Preview is on, probes OpenCode 1.x against "
        'the 2.0.0 minimum with the neutral amber "Limited support" pill and 1.x '
        'note even without a manifest warning, and renders muted "Version not '
        'reported" without an error alert when unreadable (verified in '
        "web/src/features/settings/providers/ProviderModels.test.tsx). "
        f"{PIN}.",
    )


UPDATERS = {
    "provider-opencode": update_opencode,
}


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 521: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        t1 = edit_doc(t1, sec_id, UPDATERS[sec_id])

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))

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
    print(f"Pass 521 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
