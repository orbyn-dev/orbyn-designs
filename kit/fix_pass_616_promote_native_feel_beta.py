#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 616: promote the 7 Pass-615 native-feel redesign frames in
artifacts/engineer-designs.html from Planned to Beta for shipped
orbyn-engineering main commit b5871d7fb (Phases 0-6 + Track 7A;
PRs #3455, #3457, #3458, #3456, #3468, #3441).

Target frames:
1. #nf-tokens-primitives
2. #nf-main-workspace
3. #nf-living-crew-hub
4. #nf-workbench-terminal
5. #nf-prs-issues
6. #nf-settings-appearance
7. #nf-context-menu-tray

Idempotent; supports --dry-run.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000

PIN = "Pass 616 (app main b5871d7fb)."
BETA_LEAD = (
    "Beta (shipped on <code>orbyn-engineering</code> <code>main</code> "
    "<code>b5871d7fb</code>; Phases 0&ndash;6 + Track 7A; "
    "PRs #3455, #3457, #3458, #3456, #3468, #3441):"
)
PASS_TAIL = f"Pass 615. {PIN}"

OLD_CHIP = '<span class="sbb-label">Planned</span>'
NEW_CHIP = '<span class="sbb-label">Beta</span>'

SPECS = {
    "nf-tokens-primitives": (
        "<h2>Phase 0 &middot; Native-Feel Tokens, Borderless Pills &amp; 120fps Primitives "
        f"{OLD_CHIP}</h2>",
        "<p>Canonical token sheet (<code>tokens/orbyn-native-feel-tokens.json</code>) "
        "locking Light (<code>#f9f9fa</code>/<code>#ffffff</code>), Dark "
        "(<code>#000000</code>/<code>#0a0a0a</code>), and Dim "
        "(<code>#101010</code>/<code>#161616</code>), borderless whisper-soft status pills, "
        "hairline action pills, <code>1px</code> icons, <code>JetBrains Mono</code> with "
        "ligatures off, and 7 GPU-only <code>BotFace</code> states.</p>",
    ),
    "nf-main-workspace": (
        "<h2>Phase 0 &middot; Main Workspace, Living Strip, Composer &amp; Inspector "
        f"{OLD_CHIP}</h2>",
        "<p>Airy <code>244px</code> translucent sidebar (<code>Quick jump</code> + "
        "<code>+</code>), <code>20px</code> <code>BotFace</code> collaboration strip, "
        "right-aligned <code>18px</code> user bubble, unboxed prose with borderless "
        "<code>path:line</code> pills, understated <code>Needs you</code> card, floating "
        "<code>20px</code> Composer pill, and <code>14px</code> floating Right Inspector "
        "with single <code>ADE | IDE</code> toggle.</p>",
    ),
    "nf-living-crew-hub": (
        "<h2>Phase 0 &middot; Living Crew Hub, Collaboration Strip &amp; Auto Session Plan "
        f"{OLD_CHIP}</h2>",
        "<p>Four equal-height Crew cards (<code>Chief of Staff</code>, "
        "<code>Builder</code>, <code>Reviewer</code>, <code>Researcher</code>) with "
        "animated <code>BotFace</code> avatars, canonical provider SVG marks, borderless "
        "pills, and hairline <code>Edit</code> / <code>New thread</code> / solid "
        "<code>Peek</code> actions, paired with the signature collaboration strip, "
        "above-the-fold Auto Session Plan, and Live Bot Peek.</p>",
    ),
    "nf-workbench-terminal": (
        "<h2>Phase 0 &middot; IDE Workbench: Explorer, Diff/Code &amp; Minimal 36px Terminal "
        f"{OLD_CHIP}</h2>",
        "<p>Tucked search filter inside Explorer with <code>1px</code> icons and clean "
        "nested/empty-folder indentation, minimal <code>Diff | Code</code> viewer, "
        "draggable splitter, and whisper-clean single <code>36px</code> Terminal bar.</p>",
    ),
    "nf-prs-issues": (
        "<h2>Phase 0 &middot; Calm 3-Column Pull Requests &amp; Issues "
        f"{OLD_CHIP}</h2>",
        "<p>Searchable PR/Issue list with tucked filter input, calm center canvas with "
        "<code>Summary | Changes</code>, borderless <code>Open</code> pill, hairline "
        "<code>Review</code> + solid <code>Approve</code> actions, and right rail with "
        "borderless <code>Passing</code> check pills.</p>",
    ),
    "nf-settings-appearance": (
        "<h2>Phase 0 &middot; Settings: Theme Thumbnails &amp; Provider Engines "
        f"{OLD_CHIP}</h2>",
        "<p>Calm 2-column Settings with a <code>680px</code> centered unboxed hairline "
        "column, visual Light / Dark / Dim thumbnail cards, native pill "
        "<code>ToggleSwitch</code> controls, and canonical provider SVG logos including "
        "DeepSeek as <code>dsh &middot; ACP</code> (<code>Preview</code>).</p>",
    ),
    "nf-context-menu-tray": (
        "<h2>Phase 0 &middot; 14px Native Context Menu &amp; 336px Menu-Bar Tray "
        f"{OLD_CHIP}</h2>",
        "<p>Elevated <code>14px</code> native context menu (<code>1px</code> icons, "
        "right-aligned shortcut keys, subtle red <code>Delete thread</code>) paired with "
        "the <code>336px</code> macOS/Windows Menu-Bar Tray Popover sharing identical "
        "interior surfaces, borderless <code>2 running</code> pill, and <code>6px</code> "
        "Plan Usage meter.</p>",
    ),
}

TARGET_IDS = list(SPECS.keys())


class Bal(HTMLParser):
    V = {
        "area", "base", "br", "col", "embed", "hr", "img",
        "input", "link", "meta", "param", "source", "track", "wbr",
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
    open_re = re.compile(r'<section\b[^>]*\bid="%s"[^>]*>' % re.escape(i))
    matches = list(open_re.finditer(t))
    assert len(matches) == 1, (i, len(matches))
    start = matches[0].start()
    depth = 0
    end = -1
    for tag in re.finditer(r"<(/?)section\b[^>]*>", t[start:]):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            end = start + tag.end()
            break
    assert end > start, (i, "unclosed section")
    return t[start:end]


def build_new_p(old_p):
    assert old_p.startswith("<p>") and old_p.endswith("</p>")
    inner = old_p[3:-4]
    return f"<p>{BETA_LEAD} {inner} {PASS_TAIL}</p>"


def promote_section(src, sid, old_h2, old_p):
    new_h2 = rep(old_h2, OLD_CHIP, NEW_CHIP)
    new_p = build_new_p(old_p)

    o = sec(src, sid)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert h2_before == old_h2, (sid, "unexpected h2_before", h2_before)
    assert OLD_CHIP in h2_before, (sid, "missing Planned chip")
    stage_before = o.split('<div class="stage">', 1)[1]

    s = rep(o, old_h2, new_h2)
    s = rep(s, old_p, new_p)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == new_h2, (sid, "unexpected h2_after", h2_after)
    assert NEW_CHIP in h2_after and OLD_CHIP not in h2_after, (sid, "chip promotion failed")
    assert "Planned" not in s, (sid, "stale Planned text remaining")
    assert PIN in s, (sid, "missing PIN")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (sid, "stage changed unexpectedly")
    assert bal(s) == 0, (sid, "unbalanced HTML in section")
    assert all(ord(ch) < 128 for ch in s), (sid, "non-ASCII char in section")
    return rep(src, o, s)


def verify_already_applied(src):
    for sid, (old_h2, old_p) in SPECS.items():
        expected_h2 = rep(old_h2, OLD_CHIP, NEW_CHIP)
        expected_p = build_new_p(old_p)
        s = sec(src, sid)
        h2_cur = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
        assert h2_cur == expected_h2, (sid, "unexpected h2 in applied state")
        assert expected_p in s, (sid, "missing promoted <p> in applied state")
        assert "Planned" not in s, (sid, "stale Planned text in applied state")
        assert bal(s) == 0, (sid, "unbalanced HTML")


def main():
    with open(ENG_PATH, "r", encoding="utf-8", newline="") as f:
        src = f.read()

    if src.count(PIN) == len(TARGET_IDS):
        verify_already_applied(src)
        print("Pass 616: already applied (0 changes)")
        return

    out = src
    for sid in TARGET_IDS:
        old_h2, old_p = SPECS[sid]
        out = promote_section(out, sid, old_h2, old_p)

    assert out.count(PIN) == len(TARGET_IDS), (PIN, out.count(PIN))
    assert "&amp;lt;" not in out and "&amp;gt;" not in out and "&amp;amp;" not in out, (
        "double-escaped entity"
    )
    assert ("/" + "Users/") not in out, "personal path detected"

    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"duplicate section IDs: {dupes}"
    assert bal(out) == 0, ("document tag imbalance", bal(out))

    size_bytes = len(out.encode("utf-8"))
    assert size_bytes < MAX_BYTES, ("size guard", size_bytes)

    if DRY:
        print(f"[dry-run] pending_promotions={len(TARGET_IDS)}; sections={len(all_ids)}; bytes={size_bytes}")
        return

    with open(ENG_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    print(f"Pass 616 applied: promoted={len(TARGET_IDS)}; sections={len(all_ids)}; bytes={size_bytes}")


if __name__ == "__main__":
    main()
