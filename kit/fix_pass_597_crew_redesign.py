#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 597: Crew + Chief of Staff + Orbyn Bot Faces redesign frames.

Adds 5 Planned frames to artifacts/engineer-designs.html right after
#shell-wave4-calm-settings-compaction (plus TOC links in the same position):
  1. #crew-bot-faces            — Hero Bot Face Showcase, Live Bot Motion States (6 GPU-only states), 6-state pill strip, scale reference
  2. #crew-sidebar-redesign      — 224px left rail with project Bots (18px animated faces) + Chief of Staff Threads (3 states)
  3. #crew-home-team            — 3-tab Crew home (Team, Activity, Inbox) + Activity & Inbox previews
  4. #crew-thread-chief-of-staff — Thread header live Bot Face strip, shared transcript, @ picker, 320px drawer
  5. #crew-project-setup        — Chief of Staff auto-detected proposal, 4-row role table, workspace rules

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

SECTION_IDS = (
    "crew-bot-faces",
    "crew-sidebar-redesign",
    "crew-home-team",
    "crew-thread-chief-of-staff",
    "crew-project-setup",
)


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


def insert_before_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:90], src.count(anchor))
    return src.replace(anchor, block + anchor, 1), 1


def insert_after_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:90], src.count(anchor))
    return src.replace(anchor, anchor + block, 1), 1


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


def check_html_file(label, inp, out, check_sids):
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
    b_in = bal(inp)
    b_out = bal(out)
    assert b_out == b_in, (label, "HTML balance shifted", b_in, b_out)
    syms = set(re.findall(r'<symbol\b[^>]*\bid="([^"]+)"', out))
    uses = set(re.findall(r'<use\b[^>]*\bhref="#([^"]+)"', out))
    missing = uses - syms
    assert not missing, f"{label}: missing SVG symbols: {sorted(missing)}"
    return len(all_ids), byte_len


# ---------------------------------------------------------------------------
# 1. CSS Block (.p597-*) + GPU-only Bot Motion Keyframes
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 597: Crew + Chief of Staff + Orbyn Bot Faces */"
CSS_ANCHOR = ".p596-tbl td:first-child{font-family:var(--mono);font-variant-ligatures:none;color:var(--t1)}\n</style>"
CSS_BLOCK = (
    ".p596-tbl td:first-child{font-family:var(--mono);font-variant-ligatures:none;color:var(--t1)}\n"
    f"{CSS_MARKER}\n"
    ".app{"
    "--p597-chief:#f59e0b;--p597-chief-halo:rgba(245,158,11,.15);"
    "--p597-build:#2563eb;--p597-build-halo:rgba(37,99,235,.14);"
    "--p597-review:#059669;--p597-review-halo:rgba(5,150,105,.14);"
    "--p597-research:#7c3aed;--p597-research-halo:rgba(124,58,237,.14);"
    "--p597-pill-bg:#ffffff;--p597-pill-bd:rgba(0,0,0,.09);--p597-pill-sh:0 3px 10px rgba(0,0,0,.08),0 1px 2px rgba(0,0,0,.04);"
    "--p597-pop-bg:#ffffff;--p597-pop-sh:0 12px 32px rgba(0,0,0,.14),0 0 0 1px var(--line2)"
    "}\n"
    '.app[data-th="dark"]{'
    "--p597-chief:#fbbf24;--p597-chief-halo:rgba(251,191,36,.16);"
    "--p597-build:#3b82f6;--p597-build-halo:rgba(59,130,246,.16);"
    "--p597-review:#10b981;--p597-review-halo:rgba(16,185,129,.16);"
    "--p597-research:#8b5cf6;--p597-research-halo:rgba(139,92,246,.16);"
    "--p597-pill-bg:#1a1a1a;--p597-pill-bd:rgba(255,255,255,.16);--p597-pill-sh:0 4px 12px rgba(0,0,0,.5);"
    "--p597-pop-bg:#141414;--p597-pop-sh:0 14px 36px rgba(0,0,0,.65),0 0 0 1px var(--line2)"
    "}\n"
    '.app[data-th="dim"]{'
    "--p597-chief:#fbbf24;--p597-chief-halo:rgba(251,191,36,.15);"
    "--p597-build:#3b82f6;--p597-build-halo:rgba(59,130,246,.15);"
    "--p597-review:#10b981;--p597-review-halo:rgba(16,185,129,.15);"
    "--p597-research:#8b5cf6;--p597-research-halo:rgba(139,92,246,.15);"
    "--p597-pill-bg:#222222;--p597-pill-bd:rgba(255,255,255,.16);--p597-pill-sh:0 4px 12px rgba(0,0,0,.38);"
    "--p597-pop-bg:#1c1c1c;--p597-pop-sh:0 14px 36px rgba(0,0,0,.5),0 0 0 1px var(--line2)"
    "}\n"
    ".p597-stage{padding:24px;gap:18px;background:var(--bg)}\n"
    ".p597-card{background:var(--main);border:1px solid var(--line2);border-radius:14px;padding:20px 22px;display:flex;flex-direction:column;gap:16px;min-width:0}\n"
    ".p597-card-hd{display:flex;align-items:center;justify-content:space-between;gap:12px;min-width:0}\n"
    ".p597-card-hd b{font-size:13.5px;font-weight:600;color:var(--t1)}\n"
    ".p597-card-hd span{font-size:12px;color:var(--t3)}\n"
    ".p597-hero-row{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px;padding-top:8px}\n"
    ".p597-motion-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;padding-top:8px}\n"
    ".p597-bot-tile{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:18px 10px 13px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:9px;min-width:0}\n"
    ".p597-bot-tile b{font-size:13px;font-weight:600;color:var(--t1);line-height:1.25}\n"
    ".p597-bot-tile small{font-size:11.5px;color:var(--t3);line-height:1.25}\n"
    ".p597-mspec{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3)}\n"
    ".p597-halo{position:relative;border-radius:50%;display:grid;place-items:center;flex:none}\n"
    '.p597-halo::before{content:"";position:absolute;inset:0;border-radius:50%;pointer-events:none;z-index:0}\n'
    ".p597-halo.chief::before{background:var(--p597-chief-halo)}\n"
    ".p597-halo.build::before{background:var(--p597-build-halo)}\n"
    ".p597-halo.review::before{background:var(--p597-review-halo)}\n"
    ".p597-halo.research::before{background:var(--p597-research-halo)}\n"
    ".p597-halo.warn::before{background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)}\n"
    ".p597-halo.err::before{background:var(--red-bg);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--red) 35%,transparent)}\n"
    ".p597-halo.sz-84{width:84px;height:84px;margin-top:6px}\n"
    ".p597-halo.sz-72{width:72px;height:72px;margin-top:6px}\n"
    ".p597-halo.sz-64{width:64px;height:64px;margin-top:6px}\n"
    ".p597-halo.sz-40{width:40px;height:40px}\n"
    ".p597-halo.sz-34{width:34px;height:34px}\n"
    ".p597-halo.sz-28{width:28px;height:28px}\n"
    ".p597-halo-dash{width:84px;height:84px;margin-top:6px;border-radius:50%;border:1.5px dashed var(--line2);background:var(--raise);display:grid;place-items:center;color:var(--t3);flex:none}\n"
    ".p597-face{display:block;flex:none;position:relative;z-index:1}\n"
    ".p597-face.sz-64{width:64px;height:64px}\n"
    ".p597-face.sz-56{width:56px;height:56px}\n"
    ".p597-face.sz-48{width:48px;height:48px}\n"
    ".p597-face.sz-32{width:32px;height:32px}\n"
    ".p597-face.sz-28{width:28px;height:28px}\n"
    ".p597-face.sz-24{width:24px;height:24px}\n"
    ".p597-face.sz-20{width:20px;height:20px}\n"
    ".p597-face.sz-18{width:18px;height:18px}\n"
    ".p597-eyes{transform-box:fill-box;transform-origin:center}\n"
    ".p597-fpill{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 9px;border-radius:999px;background:var(--p597-pill-bg);border:1px solid var(--p597-pill-bd);box-shadow:var(--p597-pill-sh);font-size:11px;font-weight:500;color:var(--t1);white-space:nowrap;flex:none}\n"
    ".p597-fpill.float{position:absolute;top:-11px;left:50%;transform:translateX(-50%);z-index:2}\n"
    ".p597-fpill.warn{background:var(--amber-bg);border-color:var(--amber-line);color:var(--amber-text);box-shadow:0 2px 8px rgba(0,0,0,.06)}\n"
    ".p597-fpill.err{background:var(--red-bg);border-color:color-mix(in srgb,var(--red) 35%,transparent);color:var(--red);box-shadow:0 2px 8px rgba(0,0,0,.06)}\n"
    ".p597-fpill.idle{color:var(--t3)}\n"
    ".p597-sdot{width:6px;height:6px;border-radius:50%;flex:none}\n"
    ".p597-sdot.chief{background:var(--p597-chief)}\n"
    ".p597-sdot.build{background:var(--p597-build)}\n"
    ".p597-sdot.review{background:var(--p597-review)}\n"
    ".p597-sdot.research{background:var(--p597-research)}\n"
    ".p597-sdot.amber{background:var(--amber)}\n"
    ".p597-sdot.red{background:var(--red)}\n"
    ".p597-sdot.muted{background:var(--t4)}\n"
    ".p597-spin-sm{width:10px;height:10px;border-radius:50%;border:1.5px solid var(--line2);border-top-color:var(--t1);border-right-color:var(--t1);flex:none;animation:p597-spin .9s linear infinite}\n"
    "/* GPU-composited Bot Face Micro-Animations (transform & opacity only) */\n"
    "@keyframes p597-blink{0%,44%,48%,94%,100%{transform:scaleY(1)}46%{transform:scaleY(.12)}}\n"
    "@keyframes p597-look{0%,15%,85%,100%{transform:translateX(0)}30%,45%{transform:translateX(-1.5px)}60%,75%{transform:translateX(1.5px)}}\n"
    "@keyframes p597-halo-think{0%,100%{transform:scale(1);opacity:.85}50%{transform:scale(1.05);opacity:1}}\n"
    "@keyframes p597-bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}\n"
    "@keyframes p597-halo-work{0%,100%{transform:scale(1);opacity:.8}50%{transform:scale(1.06);opacity:1}}\n"
    "@keyframes p597-dot-pulse{0%,100%{opacity:1}50%{opacity:.45}}\n"
    "@keyframes p597-compact{0%,100%{transform:scale(1)}50%{transform:scale(.92)}}\n"
    "@keyframes p597-spin{to{transform:rotate(360deg)}}\n"
    "@keyframes p597-halo-wait{0%,100%{transform:scale(1);opacity:.78}50%{transform:scale(1.08);opacity:1}}\n"
    ".p597-anim-idle .p597-eyes{animation:p597-blink 4.5s ease-in-out infinite}\n"
    ".p597-anim-thinking .p597-eyes{animation:p597-look 3.2s ease-in-out infinite}\n"
    ".p597-anim-thinking::before{animation:p597-halo-think 3.2s ease-in-out infinite}\n"
    ".p597-anim-working .p597-face{animation:p597-bob 2.2s ease-in-out infinite}\n"
    ".p597-anim-working::before{animation:p597-halo-work 2.2s ease-in-out infinite}\n"
    ".p597-anim-working .p597-sdot{animation:p597-dot-pulse 1.6s ease-in-out infinite}\n"
    ".p597-anim-compacting .p597-face{animation:p597-compact 1.8s ease-in-out infinite}\n"
    ".p597-anim-waiting::before{animation:p597-halo-wait 2.6s ease-in-out infinite}\n"
    "@media (prefers-reduced-motion:reduce){"
    ".p597-anim-idle .p597-eyes,.p597-anim-thinking .p597-eyes,.p597-anim-thinking::before,"
    ".p597-anim-working .p597-face,.p597-anim-working::before,.p597-anim-working .p597-sdot,"
    ".p597-anim-compacting .p597-face,.p597-spin-sm,.p597-anim-waiting::before{animation:none!important}"
    "}\n"
    ".p597-split-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:stretch}\n"
    ".p597-split-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;align-items:stretch}\n"
    ".p597-pill-strip{display:flex;flex-wrap:wrap;gap:9px;align-items:center}\n"
    ".p597-scale-list{display:flex;flex-direction:column;gap:10px}\n"
    ".p597-scale-row{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:9px 12px;border-radius:10px;background:var(--bg);border:1px solid var(--line);min-width:0}\n"
    ".p597-scale-meta{display:flex;align-items:center;gap:8px;min-width:0}\n"
    ".p597-scale-sz{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;padding:1px 6px;border-radius:5px;background:var(--raise);border:1px solid var(--line);color:var(--t2)}\n"
    "/* Redesigned 224px Crew Sidebar */\n"
    ".p597-side{width:224px;background:var(--bg);padding:12px 10px 8px;display:flex;flex-direction:column;gap:1px;min-height:0;overflow:hidden;border-right:1px solid var(--line)}\n"
    ".app.uni.has-side .side.p597-side{padding-top:50px}\n"
    ".p597-sproj{display:flex;align-items:center;gap:6px;height:25px;padding:0 6px;margin-top:8px;font-size:11.5px;font-weight:600;color:var(--t1);flex:none;min-width:0}\n"
    ".p597-sproj .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}\n"
    ".p597-subgrp{display:flex;align-items:center;justify-content:space-between;height:21px;padding:0 8px 0 14px;margin-top:2px;font-size:11px;font-weight:500;color:var(--t3);flex:none}\n"
    ".p597-subadd{width:18px;height:18px;border-radius:4px;display:inline-grid;place-items:center;color:var(--t3)}\n"
    ".p597-botrow{height:27px;padding:0 6px 0 14px;border-radius:6px;display:flex;align-items:center;gap:7px;font-size:12.5px;color:var(--t2);flex:none;min-width:0}\n"
    ".p597-botrow.on{background:var(--sel);color:var(--t1);font-weight:500}\n"
    ".p597-botrow .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p597-btag{font-size:10.5px;padding:1px 6px;border-radius:999px;background:var(--p597-pill-bg);border:1px solid var(--p597-pill-bd);color:var(--t2);white-space:nowrap;flex:none}\n"
    ".p597-bacts{display:inline-flex;align-items:center;gap:3px;flex:none}\n"
    ".p597-bact{height:19px;padding:0 6px;border-radius:5px;background:var(--main);border:1px solid var(--line2);font-size:10.5px;font-weight:500;color:var(--t1);white-space:nowrap}\n"
    ".p597-setup-row{height:28px;padding:0 8px 0 12px;border-radius:6px;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--amber-text);background:var(--amber-bg);border:1px solid var(--amber-line);margin:2px 0 2px 6px;flex:none}\n"
    ".p597-th-row{height:26px;padding:0 8px 0 14px;border-radius:6px;display:flex;align-items:center;gap:7px;font-size:12.5px;color:var(--t2);flex:none;min-width:0}\n"
    ".p597-th-row.on{background:var(--sel);color:var(--t1)}\n"
    ".p597-th-row .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p597-th-row .tm{font-size:11px;color:var(--t3);font-family:var(--mono);font-variant-ligatures:none;flex:none}\n"
    ".p597-sfoot{margin-top:auto;border-top:1px solid var(--line);padding-top:6px;display:flex;flex-direction:column;gap:1px;flex:none}\n"
    ".p597-sb-card{background:var(--main);border:1px solid var(--line2);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}\n"
    ".p597-sb-frame{display:grid;grid-template-columns:224px minmax(0,1fr);height:588px;min-height:0}\n"
    ".p597-sb-edge{background:var(--main);padding:16px 14px;display:flex;flex-direction:column;gap:8px;min-width:0}\n"
    ".p597-sb-note{font-size:11.5px;color:var(--t3);line-height:1.45}\n"
    ".p597-win{width:100%;height:652px;background:var(--bg);border:1px solid var(--line2);border-radius:14px;overflow:hidden}\n"
    ".p597-wmain{background:var(--main);display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}\n"
    ".p597-hbar{height:44px;padding:0 20px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:14px;flex:none;min-width:0;background:var(--main)}\n"
    ".p597-hbar h3{margin:0;font-size:14px;font-weight:600;color:var(--t1);white-space:nowrap}\n"
    ".p597-proj-pick{display:inline-flex;align-items:center;gap:5px;height:26px;padding:0 9px;border-radius:7px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t2);white-space:nowrap}\n"
    ".p597-tabs{display:inline-flex;align-items:center;gap:4px;margin-left:8px;height:44px}\n"
    ".p597-tab{height:44px;padding:0 10px;display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:500;color:var(--t3);border-bottom:2px solid transparent;white-space:nowrap}\n"
    ".p597-tab.on{color:var(--t1);border-bottom-color:var(--t1)}\n"
    ".p597-tcnt{display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:var(--raise);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2)}\n"
    ".p597-fluid{padding:24px 32px;display:flex;flex-direction:column;gap:18px;width:100%;max-width:none;min-width:0;flex:1}\n"
    ".p597-team-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;width:100%}\n"
    ".p597-tcard{background:var(--bg);border:1px solid var(--line2);border-radius:12px;padding:20px 14px 14px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px;min-width:0}\n"
    ".p597-tcard b{font-size:13.5px;font-weight:600;color:var(--t1);margin-top:2px}\n"
    ".p597-modpill{display:inline-flex;align-items:center;height:20px;padding:0 8px;border-radius:999px;background:var(--main);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2);white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}\n"
    ".p597-task{font-size:12px;color:var(--t2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}\n"
    ".p597-tcard-acts{display:flex;align-items:center;gap:6px;margin-top:auto;padding-top:6px;width:100%;justify-content:center}\n"
    ".p597-setup-cta{background:var(--bg);border:1px solid var(--line2);border-radius:12px;padding:14px 18px;display:flex;align-items:center;gap:14px;min-width:0}\n"
    ".p597-tx{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}\n"
    ".p597-tx b{font-size:13px;font-weight:600;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n"
    ".p597-tx small{font-size:12px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n"
    ".p597-pv-list{display:flex;flex-direction:column;gap:8px}\n"
    ".p597-pv-row{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:10px;background:var(--bg);border:1px solid var(--line);min-width:0}\n"
    ".p597-pv-row .p597-tx b{font-size:12.5px;font-weight:500}\n"
    ".p597-pv-row .p597-tx small{font-size:11.5px}\n"
    ".p597-mob-snip{margin-top:4px;padding:10px 12px;border-radius:10px;border:1px dashed var(--line2);background:var(--bg);display:flex;align-items:center;justify-content:space-between;gap:10px}\n"
    ".p597-strip{display:inline-flex;align-items:center;gap:6px;margin-left:auto;margin-right:6px}\n"
    ".p597-sbot{position:relative;border-radius:50%;padding:2px;display:inline-grid;place-items:center;border:1.5px solid transparent}\n"
    ".p597-sbot.on{border-color:var(--t1);background:var(--sel)}\n"
    ".p597-sbadge{position:absolute;top:-4px;right:-4px;min-width:10px;height:10px;border-radius:999px;border:1.5px solid var(--main);background:var(--p597-chief);z-index:2}\n"
    ".p597-sbadge.build{background:var(--p597-build)}\n"
    ".p597-sbadge.review{background:var(--p597-review)}\n"
    ".p597-sbadge.research{background:var(--t4)}\n"
    ".p597-tcol{flex:1;min-width:0;display:flex;flex-direction:column;min-height:0;background:var(--main);position:relative}\n"
    ".p597-tscroll{flex:1;min-height:0;padding:16px 24px 10px;display:flex;flex-direction:column;gap:10px;overflow:hidden}\n"
    ".p597-msg{display:flex;align-items:flex-start;gap:10px;min-width:0}\n"
    ".p597-msg-body{display:flex;flex-direction:column;gap:4px;min-width:0;flex:1}\n"
    ".p597-msg-hd{display:flex;align-items:center;gap:7px;font-size:12.5px}\n"
    ".p597-msg-hd b{font-weight:600;color:var(--t1)}\n"
    ".p597-msg-txt{font-size:13px;color:var(--t2);line-height:1.45}\n"
    ".p597-msg-txt code{font-family:var(--mono);font-variant-ligatures:none;font-size:12px;color:var(--t1);background:var(--raise);padding:1px 5px;border-radius:5px}\n"
    ".p597-delcard{border:1px solid var(--line2);border-radius:10px;background:var(--bg);overflow:hidden;display:flex;flex-direction:column}\n"
    ".p597-delrow{display:flex;align-items:center;gap:9px;padding:8px 12px;border-top:1px solid var(--line);font-size:12px;min-width:0}\n"
    ".p597-delrow:first-child{border-top:0}\n"
    ".p597-delrow b{font-weight:500;color:var(--t1)}\n"
    ".p597-comp-wrap{padding:0 20px 14px;position:relative;flex:none}\n"
    ".p597-mpop{position:absolute;left:28px;bottom:98px;width:276px;background:var(--p597-pop-bg);border-radius:11px;box-shadow:var(--p597-pop-sh);padding:6px;display:flex;flex-direction:column;gap:2px;z-index:5}\n"
    ".p597-mitem{display:flex;align-items:center;gap:8px;padding:6px 8px;border-radius:7px;font-size:12.5px;color:var(--t2)}\n"
    ".p597-mitem.on{background:var(--sel);color:var(--t1)}\n"
    ".p597-mitem b{font-weight:500;color:var(--t1)}\n"
    ".p597-mitem small{margin-left:auto;font-size:11px;color:var(--t3)}\n"
    ".p597-comp{border:1px solid var(--line2);border-radius:13px;background:var(--main);padding:11px 13px 9px;display:flex;flex-direction:column;gap:9px}\n"
    ".p597-comp-tx{font-size:13px;color:var(--t2);min-height:22px}\n"
    ".p597-at{display:inline-block;padding:0 4px;border-radius:4px;background:var(--sel);color:var(--t1);font-weight:500}\n"
    ".p597-comp-bar{display:flex;align-items:center;gap:6px;flex-wrap:nowrap}\n"
    ".p597-tseg{display:inline-flex;padding:2px;border-radius:8px;background:var(--raise);border:1px solid var(--line);gap:2px;flex:none}\n"
    ".p597-tseg span{height:22px;padding:0 9px;border-radius:6px;display:inline-flex;align-items:center;font-size:11.5px;font-weight:500;color:var(--t3);white-space:nowrap}\n"
    ".p597-tseg span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)}\n"
    ".p597-drawer{width:320px;background:var(--main);border-left:1px solid var(--line2);display:flex;flex-direction:column;min-width:0;min-height:0;box-shadow:-10px 0 28px rgba(0,0,0,.08)}\n"
    ".p597-dhd{height:44px;padding:0 12px 0 14px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:9px;flex:none}\n"
    ".p597-dhd b{font-size:13.5px;font-weight:600;color:var(--t1)}\n"
    ".p597-dbody{padding:14px 16px;display:flex;flex-direction:column;gap:12px;flex:1;min-height:0}\n"
    ".p597-dmeta{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;gap:7px}\n"
    ".p597-drow{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12px;color:var(--t3)}\n"
    ".p597-drow b{font-weight:500;color:var(--t1)}\n"
    ".p597-tcalls{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:var(--bg)}\n"
    ".p597-tc{display:flex;align-items:center;gap:8px;padding:8px 10px;border-top:1px solid var(--line);font-size:12px;color:var(--t2);min-width:0}\n"
    ".p597-tc:first-child{border-top:0}\n"
    ".p597-tc code{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}\n"
    ".p597-dfoot{padding:10px 16px;border-top:1px solid var(--line);display:flex;align-items:center;gap:8px;flex:none}\n"
    ".p597-banner{background:var(--amber-bg);border:1px solid var(--amber-line);border-radius:12px;padding:13px 16px;display:flex;align-items:center;gap:12px;min-width:0}\n"
    ".p597-banner .p597-tx small{font-size:12px;color:var(--t2);white-space:normal}\n"
    ".p597-rtbl{border:1px solid var(--line2);border-radius:12px;overflow:hidden;background:var(--main)}\n"
    ".p597-rhd,.p597-rrow{display:grid;grid-template-columns:168px minmax(0,1.4fr) 128px 132px 96px;align-items:center;gap:10px;padding:10px 14px}\n"
    ".p597-rhd{background:var(--bg);border-bottom:1px solid var(--line);font-size:11.5px;font-weight:500;color:var(--t3);padding-block:8px}\n"
    ".p597-rrow{border-top:1px solid var(--line);font-size:12.5px;color:var(--t2)}\n"
    ".p597-rrow:nth-child(2){border-top:0}\n"
    ".p597-rwho{display:flex;align-items:center;gap:9px;min-width:0}\n"
    ".p597-rwho b{font-weight:600;color:var(--t1);white-space:nowrap}\n"
    ".p597-sel{display:inline-flex;align-items:center;justify-content:space-between;gap:6px;height:28px;padding:0 9px;border-radius:7px;background:var(--bg);border:1px solid var(--line2);font-size:12px;color:var(--t1);white-space:nowrap;min-width:0}\n"
    ".p597-rules{border:1px solid var(--line2);border-radius:12px;background:var(--main);padding:0 16px;display:flex;flex-direction:column}\n"
    ".p597-rule{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:11px 0;border-top:1px solid var(--line);min-width:0}\n"
    ".p597-rule:first-child{border-top:0}\n"
    ".p597-rule b{display:block;font-size:13px;font-weight:500;color:var(--t1)}\n"
    ".p597-rule small{display:block;font-size:11.5px;color:var(--t3)}\n"
    ".p597-step{display:inline-flex;align-items:center;border:1px solid var(--line2);border-radius:8px;background:var(--bg);height:28px;overflow:hidden}\n"
    ".p597-step span{width:28px;height:28px;display:grid;place-items:center;font-family:var(--mono);font-variant-ligatures:none;font-size:12px;color:var(--t2)}\n"
    ".p597-step b{width:30px;text-align:center;font-family:var(--mono);font-variant-ligatures:none;font-size:12px;font-weight:600;color:var(--t1);border-inline:1px solid var(--line);line-height:28px}\n"
    ".p597-chips{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}\n"
    "</style>"
)


# ---------------------------------------------------------------------------
# 2. Original Orbyn Geometric Bot Face Head Symbols + Layered Eyes Helper
# ---------------------------------------------------------------------------

SVG_MARKER = '<symbol id="bot-chief-head"'
SVG_ANCHOR = (
    '<symbol id="i-flow" viewBox="0 0 24 24">'
    '<rect x="3.5" y="4" width="6" height="5" rx="1.2"/>'
    '<rect x="14.5" y="15" width="6" height="5" rx="1.2"/>'
    '<path d="M6.5 9v4.5a2 2 0 0 0 2 2h6"/></symbol>\n</svg>'
)
SVG_BLOCK = (
    '<symbol id="i-flow" viewBox="0 0 24 24">'
    '<rect x="3.5" y="4" width="6" height="5" rx="1.2"/>'
    '<rect x="14.5" y="15" width="6" height="5" rx="1.2"/>'
    '<path d="M6.5 9v4.5a2 2 0 0 0 2 2h6"/></symbol>\n'
    '</svg>\n'
    '<svg width="0" height="0" style="position:absolute" aria-hidden="true">\n'
    '  <symbol id="bot-chief-head" viewBox="0 0 64 64">'
    '<circle cx="32" cy="9.5" r="2.8" fill="var(--p597-chief)"/>'
    '<path d="M26.8 17.7 C30 14.5 34 14.5 37.2 17.7 L49.8 30.3 C53 33.5 53 37.5 49.8 40.7 L37.2 53.3 C34 56.5 30 56.5 26.8 53.3 L14.2 40.7 C11 37.5 11 33.5 14.2 30.3 Z" fill="var(--p597-chief)"/>'
    '<path d="M28.2 19.6 C30.6 17.2 33.4 17.2 35.8 19.6 L44.5 28.3" fill="none" stroke="rgba(255,255,255,.32)" stroke-width="1.6" stroke-linecap="round"/>'
    '</symbol>\n'
    '  <symbol id="bot-build-head" viewBox="0 0 64 64">'
    '<path d="M21 14 H28 L30 16.5 H34 L36 14 H43 L51 22 V42 L43 50 H21 L13 42 V22 Z" fill="var(--p597-build)" stroke="var(--p597-build)" stroke-width="2" stroke-linejoin="round"/>'
    '<path d="M18 22 L22 18 H27" fill="none" stroke="rgba(255,255,255,.28)" stroke-width="1.5" stroke-linecap="round"/>'
    '</symbol>\n'
    '  <symbol id="bot-review-head" viewBox="0 0 64 64">'
    '<path d="M14 21 C14 16.6 17.6 13 22 13 H42 C46.4 13 50 16.6 50 21 V32.5 C50 43.2 41.6 49.8 32 53 C22.4 49.8 14 43.2 14 32.5 Z" fill="var(--p597-review)"/>'
    '<rect x="19" y="23.5" width="26" height="13.5" rx="6.75" fill="rgba(6,36,25,.28)"/>'
    '<path d="M40.5 18.2 L42.3 20 L45.5 16.6" fill="none" stroke="rgba(255,255,255,.88)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '</symbol>\n'
    '  <symbol id="bot-research-head" viewBox="0 0 64 64">'
    '<path d="M32 13 C39.2 13 42.6 16.4 43.4 20.6 C47.6 21.4 51 24.8 51 32 C51 39.2 47.6 42.6 43.4 43.4 C42.6 47.6 39.2 51 32 51 C24.8 51 21.4 47.6 20.6 43.4 C16.4 42.6 13 39.2 13 32 C13 24.8 16.4 21.4 20.6 20.6 C21.4 16.4 24.8 13 32 13 Z" fill="var(--p597-research)"/>'
    '<path d="M21 20.5 C23.2 17.8 26.2 16.5 29.5 16.3" fill="none" stroke="rgba(255,255,255,.32)" stroke-width="1.6" stroke-linecap="round"/>'
    '</symbol>\n'
    '</svg>'
)

EYES_BY_ROLE = {
    "chief": '<g class="p597-eyes"><rect x="24.2" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/><rect x="35.4" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/></g>',
    "build": '<g class="p597-eyes"><rect x="23" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/><rect x="36.2" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/></g>',
    "review": '<g class="p597-eyes"><rect x="24.2" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/><rect x="35.6" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/></g>',
    "research": '<g class="p597-eyes"><rect x="23.8" y="27.2" width="4.5" height="9.6" rx="2.25" fill="#ffffff"/><rect x="35.7" y="28.6" width="4.5" height="7.6" rx="2.25" fill="#ffffff"/></g>',
}


def bot_face(role, size_cls, extra_style=""):
    st = f' style="{extra_style}"' if extra_style else ""
    return (
        f'<svg class="p597-face {size_cls}" viewBox="0 0 64 64"{st} aria-hidden="true">'
        f'<use href="#bot-{role}-head"/>{EYES_BY_ROLE[role]}</svg>'
    )


# ---------------------------------------------------------------------------
# 3. TOC Links + Redesigned Cohesive Sidebar Helper
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#shell-wave4-calm-settings-compaction">Shell · Wave 4 calm settings, compaction &amp; markdown</a>'
TOC_MARKER = '<a href="#crew-bot-faces">'
TOC_BLOCK = (
    '<a href="#crew-bot-faces">Crew · Orbyn Bot Face avatar system</a>'
    '<a href="#crew-sidebar-redesign">Crew · Redesigned sidebar with project bots &amp; Chief of Staff threads</a>'
    '<a href="#crew-home-team">Crew · 3-tab home: Team, Activity, Inbox</a>'
    '<a href="#crew-thread-chief-of-staff">Crew · Chief of Staff thread &amp; Bot Session drawer</a>'
    '<a href="#crew-project-setup">Crew · Per-project setup &amp; Chief of Staff proposal</a>'
)


def crew_sidebar_html(
    crew_active=True,
    thread_active=False,
    hover_bot=False,
    unconfigured=False,
    proj_name="orbyn-engineering",
):
    crew_cls = "p582-nav on" if crew_active else "p582-nav"
    th1_cls = "p597-th-row on" if thread_active else "p597-th-row"
    if unconfigured:
        bots_block = (
            '<div class="p597-subgrp"><span>Bots</span><span class="p597-subadd" aria-label="Add bot"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
            f'<div class="p597-setup-row">{bot_face("chief", "sz-18")}<span style="font-weight:500">Set up team</span><svg class="ic sm" style="margin-left:auto" aria-hidden="true"><use href="#i-right"/></svg></div>'
        )
        threads_block = (
            '<div class="p597-subgrp"><span>Threads</span></div>'
            '<div class="p597-th-row"><span class="nm">Calendar feed token</span><span class="tm">3h</span></div>'
            '<div class="p597-th-row"><span class="nm">Sync state model</span><span class="tm">1d</span></div>'
        )
    else:
        b_row_cls = "p597-botrow on p597-anim-working" if hover_bot else "p597-botrow p597-anim-working"
        b_right = (
            '<span class="p597-bacts"><span class="p597-bact">Session</span><span class="p597-bact">Chat</span></span>'
            if hover_bot
            else '<span class="p597-btag">Building</span>'
        )
        bots_block = (
            '<div class="p597-subgrp"><span>Bots</span><span class="p597-subadd" aria-label="Add bot"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
            f'<div class="p597-botrow p597-anim-thinking">{bot_face("chief", "sz-18")}<span class="nm">Chief of Staff</span><span class="p597-sdot chief" title="Planning"></span></div>'
            f'<div class="{b_row_cls}">{bot_face("build", "sz-18")}<span class="nm">Builder</span>{b_right}</div>'
            f'<div class="p597-botrow p597-anim-idle">{bot_face("review", "sz-18")}<span class="nm">Reviewer</span><span class="p597-sdot muted" title="Idle"></span></div>'
            f'<div class="p597-botrow p597-anim-idle">{bot_face("research", "sz-18")}<span class="nm">Researcher</span><span class="p597-sdot muted" title="Idle"></span></div>'
        )
        threads_block = (
            '<div class="p597-subgrp"><span>Threads</span></div>'
            f'<div class="{th1_cls}"><span class="nm">Fix login redirect</span><span class="p582-dot ink" title="Running"></span></div>'
            '<div class="p597-th-row"><span class="nm">Project icon picker</span><span class="tm">14m</span></div>'
        )

    return (
        '<aside class="side p597-side" aria-label="Workspace sidebar">'
        '<div class="p582-qjump"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
        f'<div class="{crew_cls}"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg>Issues</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg>Skills</div>'
        f'<div class="p597-sproj"><svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg><span class="nm">{proj_name}</span></div>'
        + bots_block
        + threads_block +
        '<div class="p597-sproj" style="margin-top:6px"><svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg><span class="nm">orbyn-compute</span></div>'
        '<div class="p597-sfoot">'
        '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
        '</div>'
        '</aside>'
    )


def titlebar_html():
    return (
        '<div class="tb">'
        '<div class="lights"><i></i><i></i><i></i></div>'
        '<span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
        '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
        '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</div>'
    )


# ---------------------------------------------------------------------------
# 4. Five Redesign Sections
# ---------------------------------------------------------------------------

SEC_1 = (
    '<section id="crew-bot-faces">'
    '<h2>Crew · Orbyn Bot Face avatar system <span class="sbb-label">Planned</span></h2>'
    '<p>100% original geometric Orbyn Bot Faces with calm GPU-composited micro-animations (transform &amp; opacity only; '
    'disabled automatically under prefers-reduced-motion: reduce), soft pastel circular halos, and floating elevated status pills '
    'across Light (#ffffff), Dark (#1a1a1a), and Dim (#222222): Hero Roster, Live Bot Motion States (Idle, Thinking, Working, '
    'Compacting, Waiting on you, Failed), 6-state pill strip, and 56 px / 28 px / 24 px scale reference.</p>'
    '<div class="stage"><div class="app p582-stage p597-stage">'

    '<div class="p597-card">'
    '<div class="p597-card-hd"><b>Orbyn Bot Faces · Hero Roster</b><span>64 px geometric heads · soft pastel halos · elevated floating pills</span></div>'
    '<div class="p597-hero-row">'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo chief sz-84 p597-anim-thinking">'
    '<span class="p597-fpill float"><i class="p597-sdot chief" aria-hidden="true"></i>Planning</span>'
    + bot_face("chief", "sz-64") +
    '</div>'
    '<b>Chief of Staff</b><small>Lead</small>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo build sz-84 p597-anim-working">'
    '<span class="p597-fpill float"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
    + bot_face("build", "sz-64") +
    '</div>'
    '<b>Builder</b><small>Writer · Isolated</small>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo review sz-84 p597-anim-thinking">'
    '<span class="p597-fpill float"><i class="p597-sdot review" aria-hidden="true"></i>Reviewing diff</span>'
    + bot_face("review", "sz-64") +
    '</div>'
    '<b>Reviewer</b><small>Read-only gate</small>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo research sz-84 p597-anim-working">'
    '<span class="p597-fpill float"><i class="p597-sdot research" aria-hidden="true"></i>Reading code</span>'
    + bot_face("research", "sz-64") +
    '</div>'
    '<b>Researcher</b><small>Read-only</small>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo-dash"><svg class="ic" style="width:22px;height:22px" aria-hidden="true"><use href="#i-plus"/></svg></div>'
    '<b>+ Custom bot</b><small>Add role</small>'
    '</div>'

    '</div>'
    '</div>'

    '<div class="p597-card">'
    '<div class="p597-card-hd"><b>Live Bot Motion States</b><span>GPU-only (transform · opacity) · respects prefers-reduced-motion: reduce</span></div>'
    '<div class="p597-motion-grid">'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo research sz-64 p597-anim-idle">'
    '<span class="p597-fpill float idle"><i class="p597-sdot muted" aria-hidden="true"></i>Idle</span>'
    + bot_face("research", "sz-48") +
    '</div>'
    '<b>Idle</b><span class="p597-mspec">Blink · 4.5s</span>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo chief sz-64 p597-anim-thinking">'
    '<span class="p597-fpill float"><i class="p597-sdot chief" aria-hidden="true"></i>Thinking</span>'
    + bot_face("chief", "sz-48") +
    '</div>'
    '<b>Thinking</b><span class="p597-mspec">Look + halo · 3.2s</span>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo build sz-64 p597-anim-working">'
    '<span class="p597-fpill float"><i class="p597-sdot build" aria-hidden="true"></i>Working</span>'
    + bot_face("build", "sz-48") +
    '</div>'
    '<b>Working</b><span class="p597-mspec">Bob + pulse · 2.2s</span>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo review sz-64 p597-anim-compacting">'
    '<span class="p597-fpill float"><span class="p597-spin-sm" aria-hidden="true"></span>Compacting</span>'
    + bot_face("review", "sz-48") +
    '</div>'
    '<b>Compacting</b><span class="p597-mspec">Compress · 1.8s</span>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo warn sz-64 p597-anim-waiting">'
    '<span class="p597-fpill float warn"><i class="p597-sdot amber" aria-hidden="true"></i>Waiting</span>'
    + bot_face("chief", "sz-48") +
    '</div>'
    '<b>Waiting on you</b><span class="p597-mspec">Amber pulse · 2.6s</span>'
    '</div>'

    '<div class="p597-bot-tile">'
    '<div class="p597-halo err sz-64 p597-anim-failed">'
    '<span class="p597-fpill float err"><i class="p597-sdot red" aria-hidden="true"></i>Failed</span>'
    + bot_face("build", "sz-48") +
    '</div>'
    '<b>Failed</b><span class="p597-mspec">Static alert · 0 loop</span>'
    '</div>'

    '</div>'
    '</div>'

    '<div class="p597-split-2">'

    '<div class="p597-card">'
    '<div class="p597-card-hd"><b>6-State Status Pill Strip</b><span>Elevated on all themes</span></div>'
    '<div class="p597-pill-strip">'
    '<span class="p597-fpill"><i class="p597-sdot chief" aria-hidden="true"></i>Planning</span>'
    '<span class="p597-fpill"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
    '<span class="p597-fpill"><i class="p597-sdot review" aria-hidden="true"></i>Reviewing diff</span>'
    '<span class="p597-fpill warn"><i class="p597-sdot amber" aria-hidden="true"></i>Waiting on you</span>'
    '<span class="p597-fpill"><span class="p597-spin-sm" aria-hidden="true"></span>Compacting</span>'
    '<span class="p597-fpill idle"><i class="p597-sdot muted" aria-hidden="true"></i>Idle</span>'
    '</div>'
    '<span class="t3" style="font-size:12px">Under prefers-reduced-motion: reduce, all loops halt while pills and colors stay clear.</span>'
    '</div>'

    '<div class="p597-card">'
    '<div class="p597-card-hd"><b>Scale Reference</b><span>Team · Strip · Transcript</span></div>'
    '<div class="p597-scale-list">'
    '<div class="p597-scale-row"><div class="p597-scale-meta"><span class="p597-scale-sz">56px</span><b>Team card</b></div><div class="p597-halo build sz-72 p597-anim-working" style="width:62px;height:62px;margin-top:4px"><span class="p597-fpill float" style="height:19px;font-size:10px;padding:0 7px;top:-9px"><i class="p597-sdot build" aria-hidden="true"></i>Building</span>' + bot_face("build", "sz-56", "width:48px;height:48px") + '</div></div>'
    '<div class="p597-scale-row"><div class="p597-scale-meta"><span class="p597-scale-sz">28px</span><b>Thread header strip</b></div><div class="p597-halo build sz-34 p597-anim-working"><span class="p597-sbadge build" aria-hidden="true"></span>' + bot_face("build", "sz-28") + '</div></div>'
    '<div class="p597-scale-row"><div class="p597-scale-meta"><span class="p597-scale-sz">24px</span><b>Transcript attribution</b></div><div class="p597-msg-hd"><div class="p597-halo chief sz-28">' + bot_face("chief", "sz-24") + '</div><b>Chief of Staff</b></div></div>'
    '</div>'
    '</div>'

    '</div>'
    '</div></div></section>'
)

SEC_2_SIDEBAR = (
    '<section id="crew-sidebar-redesign">'
    '<h2>Crew · Redesigned sidebar with project bots &amp; Chief of Staff threads <span class="sbb-label">Planned</span></h2>'
    '<p>224 px left rail across three states: Compute-style 32 px borderless 9 px-radius Quick jump ⌘K pill, primary '
    'New thread (Chief of Staff), calm 28 px workspace nav (Crew, Pull requests, Issues, Usage, Skills), per-project Bots '
    'sub-group with 18 px geometric Bot Faces + live status, clean Chief-of-Staff Threads sub-group (zero sub-worker spam), '
    'and pinned Engines 1 + Settings footer.</p>'
    '<div class="stage"><div class="app p582-stage p597-stage">'
    '<div class="p597-split-3">'

    '<div class="tcol">'
    '<div class="cap">1. Expanded project · live Bots + Threads</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + crew_sidebar_html(crew_active=True, thread_active=False, hover_bot=False, unconfigured=False, proj_name="orbyn-engineering") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">Live roster</b>'
    '<span class="p597-sb-note">18 px Bot Faces live under Bots (+) while normal Threads stay Chief-of-Staff only.</span>'
    '</div></div></div></div>'

    '<div class="tcol">'
    '<div class="cap">2. Hover/active Bot row · Session / Chat</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + crew_sidebar_html(crew_active=False, thread_active=False, hover_bot=True, unconfigured=False, proj_name="orbyn-engineering") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">Quick actions</b>'
    '<span class="p597-sb-note">Hovering or selecting a bot reveals Session or direct Chat without leaving the rail.</span>'
    '</div></div></div></div>'

    '<div class="tcol">'
    '<div class="cap">3. Unconfigured project · quiet Set up team</div>'
    '<div class="p597-sb-card"><div class="p597-sb-frame">'
    + crew_sidebar_html(crew_active=False, thread_active=False, hover_bot=False, unconfigured=True, proj_name="orbyn-planner") +
    '<div class="p597-sb-edge">'
    '<b style="font-size:12.5px">First-run setup</b>'
    '<span class="p597-sb-note">Projects without a team show one calm Set up team prompt under Bots.</span>'
    '</div></div></div></div>'

    '</div>'
    '</div></div></section>'
)

SEC_3_HOME = (
    '<section id="crew-home-team">'
    '<h2>Crew · 3-tab home: Team, Activity, Inbox <span class="sbb-label">Planned</span></h2>'
    '<p>Full-width fluid Crew workspace (padding: 24px 32px) paired with the redesigned 224 px sidebar and a calm 3-tab header '
    '(Team, Activity 2, Inbox 1 replacing the 9-tab maze): 4-card Bot Face Team grid, compact unconfigured-project '
    'prompt for Chief of Staff setup, plus side-by-side Activity and Inbox tab previews and a 390×844 mobile Team card snippet.</p>'
    '<div class="stage"><div class="app p582-stage p597-stage">'

    '<div class="app uni has-side p597-win">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
    + crew_sidebar_html(crew_active=True, thread_active=False) +
    '<main class="p597-wmain">'
    '<div class="p597-hbar">'
    '<h3>Crew</h3>'
    '<span class="p597-proj-pick" role="button" aria-haspopup="menu">orbyn-engineering<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<nav class="p597-tabs" aria-label="Crew views">'
    '<span class="p597-tab on">Team</span>'
    '<span class="p597-tab">Activity<span class="p597-tcnt">2</span></span>'
    '<span class="p597-tab">Inbox<span class="p597-tcnt">1</span></span>'
    '</nav>'
    '<span class="btn" style="margin-left:auto"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add bot</span>'
    '</div>'
    '<div class="p597-fluid">'
    '<div class="p597-team-grid">'

    '<div class="p597-tcard">'
    '<div class="p597-halo chief sz-72 p597-anim-thinking"><span class="p597-fpill float"><i class="p597-sdot chief" aria-hidden="true"></i>Planning</span>' + bot_face("chief", "sz-56") + '</div>'
    '<b>Chief of Staff</b>'
    '<span class="p597-modpill">Claude SDK · Sonnet</span>'
    '<span class="p597-task">Triaging Fix login redirect</span>'
    '<div class="p597-tcard-acts"><span class="p591-ghost">Open session</span><span class="p591-ghost">Edit</span></div>'
    '</div>'

    '<div class="p597-tcard">'
    '<div class="p597-halo build sz-72 p597-anim-working"><span class="p597-fpill float"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>' + bot_face("build", "sz-56") + '</div>'
    '<b>Builder</b>'
    '<span class="p597-modpill">Codex · GPT-5.4</span>'
    '<span class="p597-task">Editing auth/redirect.ts</span>'
    '<div class="p597-tcard-acts"><span class="p591-ghost">Open session</span><span class="p591-ghost">Edit</span></div>'
    '</div>'

    '<div class="p597-tcard">'
    '<div class="p597-halo review sz-72 p597-anim-thinking"><span class="p597-fpill float"><i class="p597-sdot review" aria-hidden="true"></i>Reviewing diff</span>' + bot_face("review", "sz-56") + '</div>'
    '<b>Reviewer</b>'
    '<span class="p597-modpill">Claude SDK · Opus</span>'
    '<span class="p597-task">Checking PR #3065 diff</span>'
    '<div class="p597-tcard-acts"><span class="p591-ghost">Open session</span><span class="p591-ghost">Edit</span></div>'
    '</div>'

    '<div class="p597-tcard">'
    '<div class="p597-halo research sz-72 p597-anim-working"><span class="p597-fpill float"><i class="p597-sdot research" aria-hidden="true"></i>Reading code</span>' + bot_face("research", "sz-56") + '</div>'
    '<b>Researcher</b>'
    '<span class="p597-modpill">OpenCode · Gemini</span>'
    '<span class="p597-task">Tracing session middleware</span>'
    '<div class="p597-tcard-acts"><span class="p591-ghost">Open session</span><span class="p591-ghost">Edit</span></div>'
    '</div>'

    '</div>'

    '<div class="p597-setup-cta">'
    '<div class="p597-halo chief sz-40">' + bot_face("chief", "sz-32") + '</div>'
    '<div class="p597-tx"><b>orbyn-planner · New project — not set up yet</b><small>Chief of Staff can scan this repository and propose roles.</small></div>'
    '<span class="btn" style="margin-left:auto">Set up with Chief of Staff</span>'
    '</div>'

    '</div>'
    '</main>'
    '</div>'
    '</div>'

    '<div class="p597-split-2">'

    '<div class="p597-card">'
    '<div class="p597-card-hd"><b>Activity tab preview</b><span>Live delegation flow</span></div>'
    '<div class="p597-pv-list">'
    '<div class="p597-pv-row">'
    '<div class="p597-halo chief sz-28">' + bot_face("chief", "sz-24") + '</div>'
    '<svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg>'
    '<div class="p597-halo build sz-28 p597-anim-working">' + bot_face("build", "sz-24") + '</div>'
    '<div class="p597-tx"><b>Builder · auth/redirect.ts</b><small>Running 1m 12s · wt/fix-login</small></div>'
    '<span class="p591-ghost">Stop</span><span class="p591-ghost">Reassign</span>'
    '</div>'
    '<div class="p597-pv-row">'
    '<div class="p597-halo review sz-28 p597-anim-idle">' + bot_face("review", "sz-24") + '</div>'
    '<div class="p597-tx"><b>Reviewer · Diff review gate</b><small>Queued after Builder completes tests</small></div>'
    '<span class="p591-ghost">Resume</span><span class="p591-ghost">Reassign</span>'
    '</div>'
    '</div>'
    '</div>'

    '<div class="p597-card">'
    '<div class="p597-card-hd"><b>Inbox tab preview</b><span>Unified actionable queue</span></div>'
    '<div class="p597-pv-list">'
    '<div class="p597-pv-row">'
    '<span class="dot amber" aria-hidden="true"></span>'
    '<div class="p597-tx"><b>Approval · <span class="mono">git push origin fix/login</span></b><small>Requested by Builder</small></div>'
    '<span class="p591-ghost">Deny</span><span class="p591-btn">Allow</span>'
    '</div>'
    '<div class="p597-pv-row">'
    '<span class="dot amber" aria-hidden="true"></span>'
    '<div class="p597-tx"><b>Question · Builder</b><small>Keep legacy /home fallback when ?legacy=1?</small></div>'
    '<span class="p591-ghost">Reply</span>'
    '</div>'
    '<div class="p597-pv-row">'
    '<span class="st ok">APPROVE</span>'
    '<div class="p597-tx"><b>PR #3065 · Ready to merge</b><small>Reviewed by Reviewer · 6/6 checks green</small></div>'
    '<span class="p591-btn">Merge</span>'
    '</div>'
    '</div>'
    '<div class="p597-mob-snip">'
    '<div style="display:flex;align-items:center;gap:10px;min-width:0">'
    '<div class="p597-halo build sz-34 p597-anim-working">' + bot_face("build", "sz-28") + '</div>'
    '<div style="min-width:0"><b style="display:block;font-size:12px">390×844 mobile Team card</b><small class="t3" style="font-size:11px">Stacks single-column with 44 px Open session target</small></div>'
    '</div>'
    '<span class="p591-ghost" style="height:32px;padding:0 10px">Open</span>'
    '</div>'
    '</div>'

    '</div>'
    '</div></div></section>'
)

SEC_4_THREAD = (
    '<section id="crew-thread-chief-of-staff">'
    '<h2>Crew · Chief of Staff thread &amp; Bot Session drawer <span class="sbb-label">Planned</span></h2>'
    '<p>Normal thread shell with the redesigned 224 px sidebar, live 28 px Bot Face Strip in the thread header, '
    'shared transcript with Chief of Staff and Builder attribution (24 px faces), crisp Delegation Card, open @ Mention Picker '
    'and Team | Solo composer toggle, and the 320 px right slide-over Bot Session Drawer for Builder.</p>'
    '<div class="stage"><div class="app uni has-side">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr) 320px">'
    + crew_sidebar_html(crew_active=False, thread_active=True) +

    '<div class="p597-tcol">'
    '<div class="p582-bar">'
    '<h3>Fix login redirect</h3>'
    '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>main</span>'
    '<div class="p597-strip" role="group" aria-label="Active bots">'
    '<div class="p597-sbot" title="Chief of Staff · Planning"><span class="p597-sbadge" aria-hidden="true"></span><div class="p597-halo chief sz-34 p597-anim-thinking">' + bot_face("chief", "sz-28") + '</div></div>'
    '<div class="p597-sbot on" title="Builder · Building app"><span class="p597-sbadge build" aria-hidden="true"></span><div class="p597-halo build sz-34 p597-anim-working">' + bot_face("build", "sz-28") + '</div></div>'
    '<div class="p597-sbot" title="Reviewer · Queued"><span class="p597-sbadge review" aria-hidden="true"></span><div class="p597-halo review sz-34 p597-anim-idle">' + bot_face("review", "sz-28") + '</div></div>'
    '<div class="p597-sbot" title="Researcher · Idle"><span class="p597-sbadge research" aria-hidden="true"></span><div class="p597-halo research sz-34 p597-anim-idle">' + bot_face("research", "sz-28") + '</div></div>'
    '</div>'
    '<div class="p582-acts" style="margin-left:0">'
    '<span class="p582-git"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="icb on" aria-label="Toggle panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
    '<span class="icb" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
    '</div>'
    '</div>'

    '<div class="p597-tscroll">'
    '<div class="you">Fix the login redirect so users return to the page they came from, then verify edge cases.</div>'

    '<div class="p597-msg">'
    '<div class="p597-halo chief sz-28">' + bot_face("chief", "sz-24") + '</div>'
    '<div class="p597-msg-body">'
    '<div class="p597-msg-hd"><b>Chief of Staff</b><span class="p597-fpill" style="height:19px;font-size:10.5px;padding:0 7px">Lead</span></div>'
    '<div class="p597-msg-txt">I assigned Builder to update <code>auth/redirect.ts</code> in an isolated worktree and queued Reviewer for the diff check.</div>'
    '</div>'
    '</div>'

    '<div class="p597-delcard">'
    '<div class="p597-delrow">'
    '<div class="p597-halo build sz-28 p597-anim-working">' + bot_face("build", "sz-24") + '</div>'
    '<b>Builder</b><span>auth/redirect.ts</span>'
    '<span class="p596-pill">wt/fix-login</span>'
    '<span class="p597-fpill" style="margin-left:auto"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
    '</div>'
    '<div class="p597-delrow">'
    '<div class="p597-halo review sz-28">' + bot_face("review", "sz-24") + '</div>'
    '<b>Reviewer</b><span>Diff review gate</span>'
    '<span class="p597-fpill idle" style="margin-left:auto"><i class="p597-sdot muted" aria-hidden="true"></i>Queued</span>'
    '</div>'
    '</div>'

    '<div class="p597-msg">'
    '<div class="p597-halo build sz-28 p597-anim-working">' + bot_face("build", "sz-24") + '</div>'
    '<div class="p597-msg-body">'
    '<div class="p597-msg-hd"><b>Builder</b><span class="p597-fpill" style="height:19px;font-size:10.5px;padding:0 7px"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span></div>'
    '<div class="p597-msg-txt">Added internal path validation for <code>next</code> and updated 2 redirect tests. Running suite now.</div>'
    '</div>'
    '</div>'
    '</div>'

    '<div class="p597-comp-wrap">'
    '<div class="p597-mpop" role="listbox" aria-label="Mention bot">'
    '<div class="p597-mitem on">' + bot_face("build", "sz-20") + '<b>@Builder</b><small>wt/fix-login</small></div>'
    '<div class="p597-mitem">' + bot_face("review", "sz-20") + '<b>@Reviewer</b><small>Queued</small></div>'
    '<div class="p597-mitem">' + bot_face("research", "sz-20") + '<b>@Researcher</b><small>Idle</small></div>'
    '<div class="p597-mitem"><svg class="ic sm" style="width:20px;color:var(--t3)" aria-hidden="true"><use href="#i-users"/></svg><b>@everyone</b><small>All bots</small></div>'
    '</div>'
    '<div class="p597-comp">'
    '<div class="p597-comp-tx">Ask anything, or @ a bot… <span class="p597-at">@B</span></div>'
    '<div class="p597-comp-bar">'
    '<span class="icb" aria-label="Attach"><svg class="ic sm" aria-hidden="true"><use href="#i-clip"/></svg></span>'
    '<div class="p597-tseg" role="tablist" aria-label="Reply scope"><span class="on" role="tab" aria-selected="true">Team</span><span role="tab" aria-selected="false">Solo</span></div>'
    '<span class="pick">Sonnet 4.6<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg>Medium</span>'
    '<span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>Full access</span>'
    '<span class="send" style="margin-left:auto" aria-label="Send"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
    '</div>'
    '</div>'
    '</div>'

    '</div>'

    '<aside class="p597-drawer" aria-label="Builder bot session drawer">'
    '<div class="p597-dhd">'
    '<div class="p597-halo build sz-40 p597-anim-working">' + bot_face("build", "sz-32") + '</div>'
    '<b>Builder</b>'
    '<span class="p597-fpill"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
    '<span class="icb" style="margin-left:auto" aria-label="Close drawer"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
    '</div>'
    '<div class="p597-dbody">'
    '<div class="p597-dmeta">'
    '<div class="p597-drow"><span>Model</span><b>Claude SDK · Sonnet</b></div>'
    '<div class="p597-drow"><span>Worktree</span><b class="mono">wt/fix-login</b></div>'
    '<div class="p597-drow"><span>Context</span><b>42%</b></div>'
    '<div class="meter"><i style="width:42%"></i></div>'
    '</div>'
    '<div style="font-size:11.5px;font-weight:600;color:var(--t3)">Tool calls</div>'
    '<div class="p597-tcalls">'
    '<div class="p597-tc"><svg class="ic sm t3" aria-hidden="true"><use href="#i-eye"/></svg><code>Read auth/redirect.ts (14–48)</code></div>'
    '<div class="p597-tc"><svg class="ic sm t3" aria-hidden="true"><use href="#i-edit"/></svg><code>Edit auth/redirect.ts (+12 −4)</code></div>'
    '<div class="p597-tc"><span class="p597-spin-sm" aria-hidden="true"></span><code>Run npm test -- redirect</code></div>'
    '</div>'
    '</div>'
    '<div class="p597-dfoot">'
    '<span class="p591-ghost" style="color:var(--red);flex:1;justify-content:center"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg>Stop</span>'
    '<span class="p591-btn" style="flex:1;justify-content:center">View diff</span>'
    '</div>'
    '</aside>'

    '</div>'
    '</div></div></section>'
)

SEC_5_SETUP = (
    '<section id="crew-project-setup">'
    '<h2>Crew · Per-project setup &amp; Chief of Staff proposal <span class="sbb-label">Planned</span></h2>'
    '<p>Full-width fluid per-project Crew setup (padding: 24px 32px; max-width: none) with the redesigned 224 px sidebar: '
    'Chief of Staff auto-detected provider proposal banner (Save team setup + Re-scan), 4-row Role Mapping Table with '
    '32 px Bot Faces and Provider / Model / Effort dropdowns, and 3 calm Workspace Rules (Work mode: Isolated | Parallel, '
    'Max parallel bots: 3, Checks before closing: npm test, cargo test).</p>'
    '<div class="stage"><div class="app uni has-side">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
    + crew_sidebar_html(crew_active=True, thread_active=False) +

    '<main class="p597-wmain">'
    '<div class="p597-hbar">'
    '<div class="p585-crumbs" style="font-size:12.5px"><span>Crew</span><span>/</span><span class="mono">orbyn-engineering</span><span>/</span><span style="color:var(--t1);font-weight:500">Team setup</span></div>'
    '<span class="p591-ghost" style="margin-left:auto">Cancel</span>'
    '</div>'

    '<div class="p597-fluid" style="gap:16px">'

    '<div class="p597-banner">'
    '<div class="p597-halo chief sz-40 p597-anim-thinking">' + bot_face("chief", "sz-32") + '</div>'
    '<div class="p597-tx">'
    '<b>Chief of Staff proposal</b>'
    '<small>Detected Claude SDK, Codex, and OpenCode on this Mac. Review the suggested roles for orbyn-engineering.</small>'
    '</div>'
    '<span class="p591-ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Re-scan</span>'
    '<span class="btn">Save team setup</span>'
    '</div>'

    '<div class="p597-rtbl">'
    '<div class="p597-rhd"><span>Role</span><span>Responsibility</span><span>Provider</span><span>Model</span><span>Effort</span></div>'

    '<div class="p597-rrow">'
    '<div class="p597-rwho"><div class="p597-halo chief sz-40">' + bot_face("chief", "sz-32") + '</div><b>Chief of Staff</b></div>'
    '<span>Plans work, delegates tasks, summarizes results</span>'
    '<span class="p597-sel">Claude SDK<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p597-sel">Sonnet 4.6<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p597-sel">Medium<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '</div>'

    '<div class="p597-rrow">'
    '<div class="p597-rwho"><div class="p597-halo build sz-40">' + bot_face("build", "sz-32") + '</div><b>Builder</b></div>'
    '<span>Edits code and runs tests in isolated worktrees</span>'
    '<span class="p597-sel">Codex<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p597-sel">GPT-5.4<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p597-sel">High<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '</div>'

    '<div class="p597-rrow">'
    '<div class="p597-rwho"><div class="p597-halo review sz-40">' + bot_face("review", "sz-32") + '</div><b>Reviewer</b></div>'
    '<span>Audits diffs and checks before merge</span>'
    '<span class="p597-sel">Claude SDK<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p597-sel">Opus 4.6<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p597-sel">High<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '</div>'

    '<div class="p597-rrow">'
    '<div class="p597-rwho"><div class="p597-halo research sz-40">' + bot_face("research", "sz-32") + '</div><b>Researcher</b></div>'
    '<span>Reads codebases and traces edge cases</span>'
    '<span class="p597-sel">OpenCode<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p597-sel">Gemini 2.5<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p597-sel">Low<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '</div>'

    '</div>'

    '<div class="p597-rules">'
    '<div class="p597-rule">'
    '<div><b>Work mode</b><small>Keep each bot in its own worktree or share one checkout</small></div>'
    '<div class="p597-tseg" role="tablist" aria-label="Work mode"><span class="on" role="tab" aria-selected="true">Isolated</span><span role="tab" aria-selected="false">Parallel</span></div>'
    '</div>'
    '<div class="p597-rule">'
    '<div><b>Max parallel bots</b><small>Concurrent workers allowed in this repository</small></div>'
    '<div class="p597-step"><span>−</span><b>3</b><span>+</span></div>'
    '</div>'
    '<div class="p597-rule">'
    '<div><b>Checks before closing</b><small>Commands bots must pass before finishing</small></div>'
    '<div class="p597-chips"><span class="p596-pill">npm test</span><span class="p596-pill">cargo test</span><span class="p591-ghost">+ Add check</span></div>'
    '</div>'
    '</div>'

    '</div>'
    '</main>'

    '</div>'
    '</div></div></section>'
)

SECTIONS_MARKER = '<section id="crew-bot-faces">'
SECTIONS_ANCHOR = '<section id="shell-sidebar-dragging">'
SECTIONS_BLOCK = SEC_1 + SEC_2_SIDEBAR + SEC_3_HOME + SEC_4_THREAD + SEC_5_SETUP


def main():
    eng_in = open(ENG_PATH, encoding="utf-8").read()
    eng_out = eng_in
    changes = 0

    if CSS_MARKER not in eng_out:
        assert eng_out.count(CSS_ANCHOR) == 1, ("css anchor mismatch", eng_out.count(CSS_ANCHOR))
        eng_out = eng_out.replace(CSS_ANCHOR, CSS_BLOCK, 1)
        changes += 1

    if SVG_MARKER not in eng_out:
        assert eng_out.count(SVG_ANCHOR) == 1, ("svg anchor mismatch", eng_out.count(SVG_ANCHOR))
        eng_out = eng_out.replace(SVG_ANCHOR, SVG_BLOCK, 1)
        changes += 1

    eng_out, c = insert_after_if_missing(eng_out, TOC_MARKER, TOC_ANCHOR, TOC_BLOCK)
    changes += c

    eng_out, c = insert_before_if_missing(eng_out, SECTIONS_MARKER, SECTIONS_ANCHOR, SECTIONS_BLOCK)
    changes += c

    cnt, byte_len = check_html_file(
        "engineer-designs.html",
        eng_in,
        eng_out,
        SECTION_IDS,
    )

    if DRY:
        print(
            f"[dry-run] pending changes: {changes}; "
            f"engineer: {cnt} sections / {byte_len:,} B"
        )
        return

    if eng_out != eng_in:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(eng_out)
    print(
        f"Applied {changes} changes; "
        f"engineer: {cnt} sections / {byte_len:,} B"
    )


if __name__ == "__main__":
    main()
