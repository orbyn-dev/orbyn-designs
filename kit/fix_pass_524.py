#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 524: reconcile profile-picker-composer in artifacts/engineer-designs.html
with shipped app #2960 (merge b9a2171ad, Part of #1024) narrow composer submenu.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 524 (app #2960, merge b9a2171ad)"

TARGET_IDS = [
    "profile-picker-composer",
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


def update_profile_picker_composer(s):
    return rep(
        s,
        'Designer spec (#1024): persist the applied profile chip across page reload from '
        'the thread record (showing "Name, edited" if the model/mode diverged), and inside '
        'the folded narrow composer overflow menu (&lt; NARROW_BAR) expose Profile as a '
        'submenu with the same grant-confirmation flow. Pass 498 (#1024).',
        'Built &amp; tested (app #2960, merge b9a2171ad, Part of #1024): inside the folded '
        'narrow composer overflow menu (&lt; NARROW_BAR), Profile is exposed as a submenu '
        'with No profile, current selection mark, disabled non-startable reason, '
        'apply/clear callbacks, grant ConfirmDialog (and 409 confirm_required with '
        'ack_grants), disabled state while busy, and omission on unmanaged engines '
        '(verified in web/src/features/thread/composer/ComposerNarrowProfile.test.tsx and '
        'controlsMenu.test.ts); persisting the applied profile chip across page reload from '
        'the thread record (showing "Name, edited" if the model/mode diverged) remains the '
        f'open Designer spec (#1024). {PIN}.',
    )


UPDATERS = {
    "profile-picker-composer": update_profile_picker_composer,
}


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 524: already applied (0 changes)")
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
    print(f"Pass 524 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
