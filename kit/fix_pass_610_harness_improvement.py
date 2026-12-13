#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 610: Harness Improvement Initiative (Phases 1 & 2) in artifacts/engineer-designs.html.

Inserts two `Planned` frames right after `#sem-review-certificate-settings`
(with matching `<nav class="toc">` links and scoped `.p610-*` Light/Dark/Dim CSS):
1. `#harness-worker-helpers` (Phase 1: Selected-worker Helpers & Attribution States)
   - Reuses existing `PanelHost` detail panel visual language & tokens.
   - 3 side-by-side state cards in a 1200px stage:
     - State 1: Confirmed helpers (collapsed by default + expanded preview, scrubbed rows,
       "Earlier attempt helpers never leak into the next attempt.")
     - State 2: Thread-level helper row ("Thread helpers (1)", "Linked to thread" badge,
       "Kept at thread level; not attached to a specific attempt.")
     - State 3: Unsupported engine / no reliable link ("Activity unavailable", never false "0 helpers")
2. `#harness-parallel-runs-summary` (Phase 2: See parallel runs: Summary, Retries & Edge States)
   - Wide 844px desktop panel side-by-side with narrow 320px responsive panel (clean stacking,
     zero clipping, visible keyboard focus ring, reduced-motion safe disclosure).
   - Verbatim invoice replay summary, distinct role pills (queue time excluded), expandable
     `Attempts (3)` history with superseded Attempt 1 preserved.
   - Bottom 4-column Edge States strip: Single-Builder, Serial, Interrupted, Missing timestamps.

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

TOC_RE = re.compile(r'(<nav\b[^>]*class="toc"[^>]*>)(.*?)(</nav>)', re.DOTALL)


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


def insert_after_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:120], src.count(anchor))
    return src.replace(anchor, anchor + block, 1), 1


def insert_before_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:120], src.count(anchor))
    return src.replace(anchor, block + anchor, 1), 1


def extract_section(src, sid):
    marker = f'<section id="{sid}">'
    assert src.count(marker) == 1, (sid, src.count(marker))
    start = src.index(marker)
    depth = 0
    for m in re.finditer(r"<section\b[^>]*>|</section>", src[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return src[start : start + m.end()]
    raise AssertionError(f"unclosed section {sid}")


def check_html_file(label, out, check_sids, ascii_sids=None, require_zero_bal=True):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"{label}: exceeded size guard: {byte_len}"
    assert "/Users/" not in out, f"{label}: personal path detected"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    for sid in check_sids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)
        if ascii_sids is None or sid in ascii_sids:
            assert all(ord(ch) < 128 for ch in sec_html), (label, sid, "non-ASCII char in HTML")
    if require_zero_bal:
        b_out = bal(out)
        assert b_out == 0, (label, "HTML balance non-zero", b_out)
    syms = set(re.findall(r'<symbol\b[^>]*\bid="([^"]+)"', out))
    uses = set(re.findall(r'<use\b[^>]*\bhref="#([^"]+)"', out))
    missing = uses - syms
    assert not missing, f"{label}: missing SVG symbols: {sorted(missing)}"

    all_dom_ids = set(re.findall(r'\bid="([^"]+)"', out))
    toc_m = TOC_RE.search(out)
    if toc_m:
        toc_body = toc_m.group(2)
        broken_toc = [
            m.group(1)
            for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', toc_body)
            if m.group(1) not in all_dom_ids
        ]
        assert not broken_toc, f"{label}: broken TOC links: {broken_toc[:20]}"
    out_no_toc = out[: toc_m.start()] + out[toc_m.end() :] if toc_m else out
    broken_prose = [
        m.group(1)
        for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', out_no_toc)
        if m.group(1) not in all_dom_ids
    ]
    assert not broken_prose, f"{label}: broken internal anchors in prose: {broken_prose[:20]}"
    return len(all_ids), byte_len


# ---------------------------------------------------------------------------
# 1. Scoped .p610-* CSS (Light / Dark / Dim parity, mono ligatures disabled)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 610: Harness Improvement Initiative Phases 1 & 2 */"
CSS_ANCHOR = "/* Futures style end */</style>"
CSS_BLOCK = (
    "/* Futures style end */\n"
    f"{CSS_MARKER}\n"
    '.app{--p610-blue-bd:rgba(29,78,216,.24);--p610-ok-bd:rgba(4,108,78,.24);--p610-focus:rgba(29,78,216,.92)}\n'
    '.app[data-th="dark"]{--p610-blue-bd:rgba(96,165,250,.30);--p610-ok-bd:rgba(52,211,153,.28);--p610-focus:#60a5fa}\n'
    '.app[data-th="dim"]{--p610-blue-bd:rgba(147,197,253,.30);--p610-ok-bd:rgba(110,231,183,.28);--p610-focus:#93c5fd}\n'
    '.p610-stage{width:1200px;box-sizing:border-box;padding:16px;gap:14px;background:var(--bg)}\n'
    '.p610-stage-p2{padding:12px;gap:12px}\n'
    '.p610-hgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;align-items:stretch}\n'
    '.p610-panel{background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;min-width:0}\n'
    '.p610-panel .p601-rtabs{padding:7px 8px 0;height:40px}\n'
    '.p610-state-tag{margin-left:auto;margin-bottom:5px;font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3);background:var(--main);border:1px solid var(--line);border-radius:6px;padding:1px 6px;white-space:nowrap;flex:none}\n'
    '.p610-subhd{min-height:46px;padding:8px 12px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:8px;background:var(--main);min-width:0}\n'
    '.p610-who{display:flex;align-items:center;gap:8px;min-width:0;flex:1}\n'
    '.p610-who-tx{display:flex;flex-direction:column;gap:1px;min-width:0}\n'
    '.p610-who-tx b{font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p610-mono-sub{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p610-pill-ok{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 7px;border-radius:999px;background:var(--green-bg);border:1px solid var(--p610-ok-bd);color:var(--green);font-size:11px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p610-pill-ok .ic{width:11px;height:11px}\n'
    '.p610-blue-pill{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 7px;border-radius:999px;background:var(--blue-bg);border:1px solid var(--p610-blue-bd);color:var(--blue);font-size:10.5px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p610-amber-pill{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 8px;border-radius:999px;background:var(--amber-bg);border:1px solid var(--amber-line);color:var(--amber-text);font-size:11px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p610-tag-pill{display:inline-flex;align-items:center;height:20px;padding:0 7px;border-radius:999px;background:var(--raise);border:1px solid var(--line);color:var(--t2);font-size:10.5px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p610-pbody{padding:12px;display:flex;flex-direction:column;gap:9px;flex:1;min-width:0}\n'
    '.p610-lbl{font-size:10.5px;font-weight:500;color:var(--t3);letter-spacing:.01em}\n'
    '.p610-disc-box{display:flex;align-items:center;gap:7px;padding:7px 10px;border:1px solid var(--line2);border-radius:9px;background:var(--bg);font-size:12px;color:var(--t1);cursor:pointer}\n'
    '.p610-disc-box b{font-weight:600;font-size:12px;color:var(--t1)}\n'
    '.p610-disc-hint{margin-left:auto;font-size:10.5px;color:var(--t3);white-space:nowrap}\n'
    '.p610-disc{border:1px solid var(--line2);border-radius:9px;background:var(--bg);overflow:hidden;min-width:0}\n'
    '.p610-disc-sum{list-style:none;display:flex;align-items:center;gap:7px;padding:7px 10px;font-size:12px;color:var(--t1);cursor:pointer;user-select:none}\n'
    '.p610-disc-sum::-webkit-details-marker{display:none}\n'
    '.p610-disc-sum:hover{background:var(--raise)}\n'
    '.p610-disc-sum:focus-visible{outline:2px solid var(--p610-focus);outline-offset:-2px;border-radius:7px}\n'
    '.p610-disc-sum b{font-weight:600;font-size:12px;color:var(--t1)}\n'
    '.p610-tri{display:inline-block;width:12px;text-align:center;font-size:13px;line-height:1;color:var(--t3);flex:none;transition:transform 140ms ease}\n'
    '.p610-disc:not([open]) .p610-tri{transform:rotate(-90deg)}\n'
    '.p610-disc-body{border-top:1px solid var(--line);background:var(--main);padding:8px;display:flex;flex-direction:column;gap:7px;min-width:0}\n'
    '.p610-disc-meta{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap}\n'
    '.p610-hrow{border:1px solid var(--line);border-radius:8px;background:var(--bg);padding:8px 10px;display:flex;flex-direction:column;gap:5px;min-width:0}\n'
    '.p610-hrow-ttl{font-size:12px;font-weight:500;color:var(--t1);line-height:1.35;overflow-wrap:anywhere}\n'
    '.p610-hrow-meta{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}\n'
    '.p610-src-badge{display:inline-flex;align-items:center;height:19px;padding:0 7px;border-radius:6px;background:var(--main);border:1px solid var(--line);font-size:10.5px;font-weight:500;color:var(--t2);white-space:nowrap}\n'
    '.p610-thread-card{border:1px solid var(--line2);border-radius:9px;background:var(--bg);overflow:hidden;display:flex;flex-direction:column;min-width:0}\n'
    '.p610-thread-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;border-bottom:1px solid var(--line);background:var(--bg)}\n'
    '.p610-thread-hd b{font-size:12px;font-weight:600;color:var(--t1)}\n'
    '.p610-thread-body{padding:8px;background:var(--main);display:flex;flex-direction:column;gap:6px}\n'
    '.p610-muted-box{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;border:1px dashed var(--line2);border-radius:9px;background:var(--bg);font-size:11.5px;color:var(--t2)}\n'
    '.p610-mono-muted{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap}\n'
    '.p610-unavail{border:1px solid var(--line2);border-radius:10px;background:var(--bg);padding:12px;display:flex;flex-direction:column;gap:6px;min-width:0}\n'
    '.p610-unavail-hd{display:flex;align-items:center;gap:7px;color:var(--t1)}\n'
    '.p610-unavail-hd .ic{color:var(--t3);flex:none}\n'
    '.p610-unavail-hd b{font-size:12.5px;font-weight:600;color:var(--t1)}\n'
    '.p610-unavail p{margin:0;font-size:12px;line-height:1.45;color:var(--t2)}\n'
    '.p610-rule-list{margin:0;padding:9px 11px 9px 24px;border:1px solid var(--line);border-radius:9px;background:var(--bg);display:flex;flex-direction:column;gap:4px;font-size:11.5px;color:var(--t3);line-height:1.4}\n'
    '.p610-calm-note{margin-top:auto;display:flex;align-items:flex-start;gap:7px;padding:8px 10px;border-radius:8px;background:var(--raise);border:1px solid var(--line);font-size:11.5px;line-height:1.4;color:var(--t2)}\n'
    '.p610-calm-note .ic{color:var(--t3);flex:none;margin-top:2px}\n'
    '.p610-p2-top{display:flex;gap:12px;align-items:stretch}\n'
    '.p610-wide{width:844px;box-sizing:border-box;flex:none;background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;min-width:0}\n'
    '.p610-narrow{width:320px;box-sizing:border-box;flex:none;background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;min-width:0}\n'
    '.p610-p2-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 14px;background:var(--bg);border-bottom:1px solid var(--line);min-width:0}\n'
    '.p610-p2-hd-l{display:flex;align-items:center;gap:8px;min-width:0}\n'
    '.p610-p2-hd-l b{font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p610-eyebrow{font-size:11px;font-weight:600;color:var(--t3);white-space:nowrap}\n'
    '.p610-p2-body{padding:14px;display:flex;flex-direction:column;gap:12px;flex:1;min-width:0}\n'
    '.p610-narrow .p610-p2-hd{padding:9px 12px}\n'
    '.p610-narrow .p610-p2-body{padding:11px;gap:10px}\n'
    '.p610-sum-box{display:flex;flex-direction:column;gap:5px;min-width:0}\n'
    '.p610-sum-box h3{margin:0;font-size:16px;font-weight:600;letter-spacing:-.01em;color:var(--t1);line-height:1.3}\n'
    '.p610-narrow .p610-sum-box h3{font-size:14.5px}\n'
    '.p610-sum-box p{margin:0;font-size:12.5px;line-height:1.48;color:var(--t2);overflow-wrap:anywhere}\n'
    '.p610-narrow .p610-sum-box p{font-size:12px}\n'
    '.p610-role-bar{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:8px 10px;border-radius:9px;background:var(--bg);border:1px solid var(--line)}\n'
    '.p610-role-pill{display:inline-flex;align-items:center;gap:5px;height:21px;padding:0 8px;border-radius:999px;background:var(--main);border:1px solid var(--line);font-size:11px;font-weight:500;color:var(--t2);white-space:nowrap}\n'
    '.p610-role-pill.is-writer{background:var(--sel);border-color:var(--line2);color:var(--t1);font-weight:600}\n'
    '.p610-rdot{width:6px;height:6px;border-radius:50%;background:var(--green);flex:none}\n'
    '.p610-rsep{width:1px;height:14px;background:var(--line2);margin:0 2px;flex:none}\n'
    '.p610-queue-note{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap}\n'
    '.p610-att-list{display:flex;flex-direction:column;gap:8px;padding:9px;background:var(--main);border-top:1px solid var(--line);min-width:0}\n'
    '.p610-att-group{border:1px solid var(--line);border-radius:8px;background:var(--bg);padding:8px 10px;display:flex;flex-direction:column;gap:6px;min-width:0}\n'
    '.p610-att-group.is-verify{background:var(--raise)}\n'
    '.p610-att-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-width:0;font-size:12px;color:var(--t2)}\n'
    '.p610-att-who{display:inline-flex;align-items:center;gap:6px;min-width:196px;color:var(--t1);font-weight:600}\n'
    '.p610-att-msg{font-size:12px;color:var(--t2);overflow-wrap:anywhere}\n'
    '.p610-att-end{margin-left:auto;display:inline-flex;align-items:center;gap:6px;flex:none}\n'
    '.p610-mono-chip{display:inline-flex;align-items:center;height:19px;padding:0 6px;border-radius:5px;background:var(--main);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;font-weight:500;color:var(--t1);white-space:nowrap}\n'
    '.p610-mono-chip.is-muted{color:var(--t3);background:var(--raise)}\n'
    '.p610-sha{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2);background:var(--main);border:1px solid var(--line);padding:1px 5px;border-radius:4px;white-space:nowrap}\n'
    '.p610-sha.is-muted{color:var(--t3);background:var(--raise)}\n'
    '.p610-att-sub{display:flex;align-items:center;gap:7px;flex-wrap:wrap;padding-top:6px;border-top:1px dashed var(--line);font-size:11.5px;color:var(--t3);min-width:0}\n'
    '.p610-sub-indent{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t4);flex:none}\n'
    '.p610-sub-msg{color:var(--t3);overflow-wrap:anywhere}\n'
    '.p610-sup-pill{margin-left:auto;display:inline-flex;align-items:center;height:19px;padding:0 7px;border-radius:999px;background:var(--raise);border:1px solid var(--line);color:var(--t3);font-size:10.5px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p610-muted-chip{margin-left:auto;display:inline-flex;align-items:center;height:19px;padding:0 7px;border-radius:999px;background:var(--main);border:1px solid var(--line);color:var(--t3);font-size:10.5px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p610-focus-ring{outline:2px solid var(--p610-focus);outline-offset:-2px;border-radius:7px}\n'
    '.p610-focus-lbl{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--blue);white-space:nowrap}\n'
    '.p610-nrow-top{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap;min-width:0}\n'
    '.p610-nrow-top b{font-size:12px;font-weight:600;color:var(--t1);overflow-wrap:anywhere}\n'
    '.p610-nrow-meta{display:flex;align-items:center;gap:5px;flex-wrap:wrap;min-width:0}\n'
    '.p610-nrow-desc{font-size:11.5px;color:var(--t2);line-height:1.38;overflow-wrap:anywhere}\n'
    '.p610-narrow-sub{display:flex;flex-direction:column;gap:4px;padding-top:6px;border-top:1px dashed var(--line);font-size:11px;color:var(--t3);min-width:0}\n'
    '.p610-narrow-foot{margin-top:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3);padding-top:2px}\n'
    '.p610-edge-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;align-items:stretch}\n'
    '.p610-edge-card{background:var(--main);border:1px solid var(--line2);border-radius:11px;padding:11px 13px;display:flex;flex-direction:column;gap:6px;min-width:0}\n'
    '.p610-edge-top{display:flex;align-items:center;justify-content:space-between;gap:8px;min-width:0}\n'
    '.p610-edge-k{font-size:11px;font-weight:600;color:var(--t3);white-space:nowrap}\n'
    '.p610-edge-tag{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3);background:var(--bg);border:1px solid var(--line);padding:1px 6px;border-radius:999px;white-space:nowrap}\n'
    '.p610-edge-ttl{font-size:13.5px;font-weight:600;color:var(--t1)}\n'
    '.p610-edge-card p{margin:0;font-size:12px;line-height:1.42;color:var(--t2);overflow-wrap:anywhere}\n'
    '@media (prefers-reduced-motion:reduce){.p610-tri{transition:none}}\n'
    "</style>"
)


# ---------------------------------------------------------------------------
# 2. Shared SVG Face & Icon Helpers
# ---------------------------------------------------------------------------

EYES_BY_ROLE = {
    "build": '<g class="p597-eyes"><rect x="23" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/><rect x="36.2" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/></g>',
    "review": '<g class="p597-eyes"><rect x="24.2" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/><rect x="35.6" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/></g>',
    "chief": '<g class="p597-eyes"><rect x="24.2" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/><rect x="35.4" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/></g>',
}


def bot_face(role, size_cls):
    return (
        f'<svg class="p597-face {size_cls}" viewBox="0 0 64 64" aria-hidden="true">'
        f'<use href="#bot-{role}-head"/>{EYES_BY_ROLE[role]}</svg>'
    )


def passed_pill(label="Passed"):
    return (
        '<span class="p610-pill-ok">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>'
        f'<span>{label}</span></span>'
    )


# ---------------------------------------------------------------------------
# 3. TOC & Sections
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#sem-review-certificate-settings">PR Summary &amp; Settings &middot; sem Review Certificate &amp; Local Status</a>'
TOC_MARKER = '<a href="#harness-worker-helpers">'
TOC_LINKS = (
    '<a href="#harness-worker-helpers">Crew &middot; Selected-worker Helpers &amp; Attribution States</a>'
    '<a href="#harness-parallel-runs-summary">Crew &middot; See parallel runs: Summary, Retries &amp; Edge States</a>'
)

SEC_ANCHOR = '<section id="crew-bot-faces">'
SEC_MARKER = '<section id="harness-worker-helpers">'


def build_worker_helpers_section():
    card1 = (
        '<div class="p610-panel">'
        '<div class="p601-rtabs" role="tablist" aria-label="Panel tabs">'
        f'<span class="p601-rtab on" role="tab" tabindex="0" aria-selected="true">{bot_face("build", "sz-14")}<span>Builder</span><span class="x" role="button" aria-label="Close Builder"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
        f'<span class="p601-rtab" role="tab" tabindex="-1" aria-selected="false">{bot_face("review", "sz-14")}<span>Reviewer</span></span>'
        '<span class="p610-state-tag">State 1</span>'
        '</div>'
        '<div class="p610-subhd">'
        '<div class="p610-who">'
        f'<div class="p597-halo build sz-28 p605-static">{bot_face("build", "sz-24")}</div>'
        '<div class="p610-who-tx"><b>Builder &middot; CSV export</b><span class="p610-mono-sub">Attempt 2 &middot; 9a3f1c</span></div>'
        '</div>'
        + passed_pill("Passed")
        + '</div>'
        '<div class="p601-dstrip"><span>Claude &middot; Sonnet &middot; Confirmed by task ID</span></div>'
        '<div class="p610-pbody">'
        '<div class="p610-lbl">Default state (collapsed)</div>'
        '<div class="p610-disc-box" role="button" aria-expanded="false" tabindex="0">'
        '<span class="p610-tri" aria-hidden="true">&#9656;</span>'
        '<b>Helpers (2)</b>'
        '<span class="p610-disc-hint">Collapsed by default</span>'
        '</div>'
        '<div class="p610-lbl">Expanded preview</div>'
        '<details class="p610-disc" open>'
        '<summary class="p610-disc-sum">'
        '<span class="p610-tri" aria-hidden="true">&#9662;</span>'
        '<b>Helpers (2) &middot; Confirmed by task ID</b>'
        '</summary>'
        '<div class="p610-disc-body">'
        '<div class="p610-hrow">'
        '<div class="p610-hrow-ttl">Check rounding helper edge cases</div>'
        '<div class="p610-hrow-meta"><span class="p610-src-badge">Claude activity</span>' + passed_pill("Done") + '</div>'
        '</div>'
        '<div class="p610-hrow">'
        '<div class="p610-hrow-ttl">Verify decimal currency fixtures</div>'
        '<div class="p610-hrow-meta"><span class="p610-src-badge">Crew helper</span>' + passed_pill("Done") + '</div>'
        '</div>'
        '</div>'
        '</details>'
        '<div class="p610-calm-note">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>'
        '<span>Earlier attempt helpers never leak into the next attempt.</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    card2 = (
        '<div class="p610-panel">'
        '<div class="p601-rtabs" role="tablist" aria-label="Panel tabs">'
        f'<span class="p601-rtab on" role="tab" tabindex="0" aria-selected="true">{bot_face("chief", "sz-14")}<span>Thread</span><span class="x" role="button" aria-label="Close Thread"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
        f'<span class="p601-rtab" role="tab" tabindex="-1" aria-selected="false">{bot_face("build", "sz-14")}<span>Builder</span></span>'
        '<span class="p610-state-tag">State 2</span>'
        '</div>'
        '<div class="p610-subhd">'
        '<div class="p610-who">'
        f'<div class="p597-halo chief sz-28 p605-static">{bot_face("chief", "sz-24")}</div>'
        '<div class="p610-who-tx"><b>Thread &middot; Fix invoice export</b><span class="p610-mono-sub">Child linked only to thread</span></div>'
        '</div>'
        '<span class="p610-blue-pill">Linked to thread</span>'
        '</div>'
        '<div class="p601-dstrip"><span>Codex &middot; Child thread ID &middot; No attempt ID</span></div>'
        '<div class="p610-pbody">'
        '<div class="p610-thread-card">'
        '<div class="p610-thread-hd">'
        '<b>Thread helpers (1)</b>'
        '<span class="p610-blue-pill">Linked to thread</span>'
        '</div>'
        '<div class="p610-thread-body">'
        '<div class="p610-hrow">'
        '<div class="p610-hrow-ttl">Investigate export header encoding</div>'
        '<div class="p610-hrow-meta"><span class="p610-src-badge">Linked to thread</span>' + passed_pill("Done") + '</div>'
        '</div>'
        '</div>'
        '</div>'
        '<div class="p610-muted-box">'
        '<span>Builder &middot; Attempt 2 helpers</span>'
        '<span class="p610-mono-muted">Not attached</span>'
        '</div>'
        '<div class="p610-calm-note">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
        '<span>Kept at thread level; not attached to a specific attempt.</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    card3 = (
        '<div class="p610-panel">'
        '<div class="p601-rtabs" role="tablist" aria-label="Panel tabs">'
        f'<span class="p601-rtab on" role="tab" tabindex="0" aria-selected="true">{bot_face("build", "sz-14")}<span>Builder</span><span class="x" role="button" aria-label="Close Builder"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
        '<span class="p601-rtab" role="tab" tabindex="-1" aria-selected="false"><span>Changes</span></span>'
        '<span class="p610-state-tag">State 3</span>'
        '</div>'
        '<div class="p610-subhd">'
        '<div class="p610-who">'
        f'<div class="p597-halo build sz-28 p605-static">{bot_face("build", "sz-24")}</div>'
        '<div class="p610-who-tx"><b>Builder &middot; Download naming</b><span class="p610-mono-sub">Attempt 1 &middot; 7d2a8b</span></div>'
        '</div>'
        + passed_pill("Passed")
        + '</div>'
        '<div class="p601-dstrip"><span>Older snapshot / unsupported driver</span></div>'
        '<div class="p610-pbody">'
        '<div class="p610-unavail" role="status">'
        '<div class="p610-unavail-hd">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-cloudoff"/></svg>'
        '<b>Activity unavailable</b>'
        '</div>'
        '<p>This engine or snapshot does not report confirmed helper links.</p>'
        '</div>'
        '<ul class="p610-rule-list">'
        '<li>Never shows a false &ldquo;0 helpers&rdquo; badge.</li>'
        '<li>Never matches helpers by title, model, or timing.</li>'
        '<li>Keeps raw prompts, private paths, and reasoning out of the map.</li>'
        '</ul>'
        '<div class="p610-calm-note">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
        '<span>Existing summary and commit details remain available.</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="harness-worker-helpers">'
        '<h2>Crew &middot; Selected-worker Helpers &amp; Attribution States <span class="sbb-label">Planned</span></h2>'
        '<p>Phase 1 of the Harness Improvement Initiative inside existing <code>PanelHost</code> selected-worker details '
        '(zero new sidebar, toolbar, or global layout). Confirmed helpers stay collapsed by default and render scrubbed '
        'task titles, source badges, and state pills only when linked by task ID; thread-only children stay at thread '
        'level; unsupported engines or snapshots show calm <code>Activity unavailable</code> instead of a false '
        '<code>0 helpers</code>.</p>'
        '<div class="stage"><div class="app p582-stage p610-stage">'
        '<div class="p610-hgrid">'
        + card1
        + card2
        + card3
        + '</div>'
        '</div></div>'
        '</section>'
    )


def build_parallel_runs_section():
    wide_panel = (
        '<div class="p610-wide" aria-label="See parallel runs wide desktop panel">'
        '<div class="p610-p2-hd">'
        '<div class="p610-p2-hd-l"><span class="p610-eyebrow">See parallel runs</span><b>Improve invoice exports</b></div>'
        '<span class="p604-narrow-badge">Recorded invoice replay &middot; 844px</span>'
        '</div>'
        '<div class="p610-p2-body">'
        '<div class="p610-sum-box">'
        '<h3>2 Builders &middot; 28.6 seconds working together</h3>'
        '<p>CSV export and download naming ran in parallel. Review found a precision issue. The original Builder fixed it, then QA and review passed on the updated commit.</p>'
        '</div>'
        '<div class="p610-role-bar" aria-label="Role counts">'
        '<span class="p610-role-pill is-writer"><i class="p610-rdot" aria-hidden="true"></i>2 active writers</span>'
        '<span class="p610-rsep" aria-hidden="true"></span>'
        '<span class="p610-role-pill">1 Reviewer</span>'
        '<span class="p610-role-pill">1 QA</span>'
        '<span class="p610-role-pill">1 Helper</span>'
        '<span class="p610-queue-note">Queue time excluded</span>'
        '</div>'
        '<details class="p610-disc" open>'
        '<summary class="p610-disc-sum">'
        '<span class="p610-tri" aria-hidden="true">&#9662;</span>'
        '<b>Attempts (3)</b>'
        '<span class="p610-disc-meta">Current evidence + superseded history</span>'
        '</summary>'
        '<div class="p610-att-list">'
        '<div class="p610-att-group">'
        '<div class="p610-att-row">'
        f'<span class="p610-att-who">{bot_face("build", "sz-16")}<span>Builder 1 &middot; CSV export</span></span>'
        '<span class="p610-mono-chip">Attempt 2</span>'
        '<code class="p610-sha">9a3f1c</code>'
        '<span class="p610-att-msg">Fixed precision issue</span>'
        '<span class="p610-att-end">' + passed_pill("Passed") + '</span>'
        '</div>'
        '<div class="p610-att-sub">'
        '<span class="p610-sub-indent" aria-hidden="true">&#8627;</span>'
        '<span class="p610-mono-chip is-muted">Attempt 1</span>'
        '<code class="p610-sha is-muted">4c1b0e</code>'
        '<span class="p610-sub-msg">Review found precision issue</span>'
        '<span class="p610-sup-pill">Superseded</span>'
        '</div>'
        '</div>'
        '<div class="p610-att-group">'
        '<div class="p610-att-row">'
        f'<span class="p610-att-who">{bot_face("build", "sz-16")}<span>Builder 2 &middot; Download naming</span></span>'
        '<span class="p610-mono-chip">Attempt 1</span>'
        '<code class="p610-sha">7d2a8b</code>'
        '<span class="p610-att-msg">Ran in parallel with CSV export</span>'
        '<span class="p610-att-end">' + passed_pill("Passed") + '</span>'
        '</div>'
        '</div>'
        '<div class="p610-att-group is-verify">'
        '<div class="p610-att-row">'
        f'<span class="p610-att-who">{bot_face("review", "sz-16")}<span>Verification</span></span>'
        '<span class="p610-att-msg">QA &amp; Review passed on updated commit <code class="p610-sha">9a3f1c</code></span>'
        '<span class="p610-muted-chip">Counted separately from writers</span>'
        '</div>'
        '</div>'
        '</div>'
        '</details>'
        '<div class="p610-calm-note">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
        '<span>Overlap computed from union of intervals with at least 2 distinct active writers; superseded attempts stay in history.</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    narrow_panel = (
        '<div class="p610-narrow" aria-label="See parallel runs narrow 320px panel">'
        '<div class="p610-p2-hd">'
        '<div class="p610-p2-hd-l"><b>See parallel runs</b></div>'
        '<span class="p604-narrow-badge">320px</span>'
        '</div>'
        '<div class="p610-p2-body">'
        '<div class="p610-sum-box">'
        '<h3>2 Builders &middot; 28.6 seconds working together</h3>'
        '<p>CSV export and download naming ran in parallel. Review found a precision issue. The original Builder fixed it, then QA and review passed on the updated commit.</p>'
        '</div>'
        '<div class="p610-role-bar">'
        '<span class="p610-role-pill is-writer"><i class="p610-rdot" aria-hidden="true"></i>2 active writers</span>'
        '<span class="p610-role-pill">1 Reviewer</span>'
        '<span class="p610-role-pill">1 QA</span>'
        '<span class="p610-role-pill">1 Helper</span>'
        '</div>'
        '<details class="p610-disc" open>'
        '<summary class="p610-disc-sum p610-focus-ring">'
        '<span class="p610-tri" aria-hidden="true">&#9662;</span>'
        '<b>Attempts (3)</b>'
        '<span class="p610-focus-lbl">Focus ring</span>'
        '</summary>'
        '<div class="p610-att-list">'
        '<div class="p610-att-group">'
        '<div class="p610-nrow-top"><b>Builder 1 &middot; CSV export</b>' + passed_pill("Passed") + '</div>'
        '<div class="p610-nrow-meta"><span class="p610-mono-chip">Attempt 2</span><code class="p610-sha">9a3f1c</code></div>'
        '<div class="p610-nrow-desc">Fixed precision issue</div>'
        '<div class="p610-narrow-sub">'
        '<div class="p610-nrow-meta"><span class="p610-mono-chip is-muted">Attempt 1</span><code class="p610-sha is-muted">4c1b0e</code><span class="p610-sup-pill">Superseded</span></div>'
        '<span>Review found precision issue</span>'
        '</div>'
        '</div>'
        '<div class="p610-att-group">'
        '<div class="p610-nrow-top"><b>Builder 2 &middot; Download naming</b>' + passed_pill("Passed") + '</div>'
        '<div class="p610-nrow-meta"><span class="p610-mono-chip">Attempt 1</span><code class="p610-sha">7d2a8b</code></div>'
        '<div class="p610-nrow-desc">Ran in parallel with CSV export</div>'
        '</div>'
        '<div class="p610-att-group is-verify">'
        '<div class="p610-nrow-top"><b>Verification</b><span class="p610-muted-chip">Separate</span></div>'
        '<div class="p610-nrow-desc">QA &amp; Review passed on updated commit <code class="p610-sha">9a3f1c</code></div>'
        '</div>'
        '</div>'
        '</details>'
        '<div class="p610-narrow-foot">Zero clipping &middot; reduced-motion safe</div>'
        '</div>'
        '</div>'
    )

    edge_strip = (
        '<div class="p610-edge-grid" aria-label="Parallel runs edge states">'
        '<div class="p610-edge-card">'
        '<div class="p610-edge-top"><span class="p610-edge-k">Single-Builder</span><span class="p610-edge-tag">1 active writer</span></div>'
        '<div class="p610-edge-ttl">1 Builder</div>'
        '<p>Single-file checkout update. Ran with one writer.</p>'
        '</div>'
        '<div class="p610-edge-card">'
        '<div class="p610-edge-top"><span class="p610-edge-k">Serial</span><span class="p610-edge-tag">No overlap</span></div>'
        '<div class="p610-edge-ttl">2 Builders &middot; Serial</div>'
        '<p>Writers ran one after another; no parallel overlap.</p>'
        '</div>'
        '<div class="p610-edge-card">'
        '<div class="p610-edge-top"><span class="p610-edge-k">Interrupted</span><span class="p610-amber-pill">Interrupted</span></div>'
        '<div class="p610-edge-ttl">Pending reconciliation</div>'
        '<p>Awaiting persisted evidence before reconciliation.</p>'
        '</div>'
        '<div class="p610-edge-card">'
        '<div class="p610-edge-top"><span class="p610-edge-k">Missing timestamps</span><span class="p610-edge-tag">Timing omitted</span></div>'
        '<div class="p610-edge-ttl">2 Builders</div>'
        '<p>Timing omitted because run timestamps are incomplete.</p>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="harness-parallel-runs-summary">'
        '<h2>Crew &middot; See parallel runs: Summary, Retries &amp; Edge States <span class="sbb-label">Planned</span></h2>'
        '<p>Phase 2 of the Harness Improvement Initiative for the existing <code>See parallel runs</code> view: '
        'compact invoice replay summary (<code>2 Builders &middot; 28.6 seconds working together</code>), distinct active '
        'writer count separate from Reviewer, QA, and Helper (queue time excluded), expandable <code>Attempts (3)</code> '
        'preserving superseded history, <code>844px</code> desktop + <code>320px</code> narrow responsive parity with '
        'visible focus ring and reduced-motion disclosure, and four non-parallel edge states that never invent '
        '<code>0.0s</code> or <code>NaN</code>.</p>'
        '<div class="stage"><div class="app p582-stage p610-stage p610-stage-p2">'
        '<div class="p610-p2-top">'
        + wide_panel
        + narrow_panel
        + '</div>'
        + edge_strip
        + '</div></div>'
        '</section>'
    )


def apply_pass(src):
    changes = 0

    if CSS_MARKER in src:
        assert src.count(CSS_MARKER) == 1, ("duplicate marker", CSS_MARKER)
    else:
        assert src.count(CSS_ANCHOR) == 1, ("anchor mismatch", CSS_ANCHOR[:120], src.count(CSS_ANCHOR))
        src = src.replace(CSS_ANCHOR, CSS_BLOCK, 1)
        changes += 1

    toc_m = TOC_RE.search(src)
    assert toc_m, 'missing <nav class="toc">'
    toc_open, toc_body, toc_close = toc_m.groups()
    new_toc_body, c = insert_after_if_missing(toc_body, TOC_MARKER, TOC_ANCHOR, TOC_LINKS)
    if c:
        src = src[: toc_m.start()] + toc_open + new_toc_body + toc_close + src[toc_m.end() :]
        changes += c

    sections_html = build_worker_helpers_section() + build_parallel_runs_section()
    src, c = insert_before_if_missing(src, SEC_MARKER, SEC_ANCHOR, sections_html)
    changes += c

    return src, changes


def main():
    with open(ENG_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    out, changes = apply_pass(src)
    total_sids, byte_len = check_html_file(
        "engineer-designs.html",
        out,
        check_sids=[
            "sem-review-certificate-settings",
            "harness-worker-helpers",
            "harness-parallel-runs-summary",
            "crew-bot-faces",
        ],
        ascii_sids=[
            "sem-review-certificate-settings",
            "harness-worker-helpers",
            "harness-parallel-runs-summary",
        ],
        require_zero_bal=True,
    )

    if DRY:
        print(
            f"[dry-run] pending changes: {changes}; "
            f"sections: {total_sids}; bytes: {byte_len}"
        )
        return

    if changes:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(out)
    print(
        f"[apply] changes: {changes}; "
        f"sections: {total_sids}; bytes: {byte_len}"
    )


if __name__ == "__main__":
    main()
