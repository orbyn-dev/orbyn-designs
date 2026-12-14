#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 613: Full Native Desktop UI/UX Redesign in artifacts/engineer-designs.html.

Inserts five `Planned` frames right after `#harness-parallel-runs-summary`
(with matching `<nav class="toc">` links and scoped `.p613-*` Light/Dark/Dim CSS):
1. `#native-desktop-primitives` (Step 8A: Shared Native Component Primitives for web/src/ui/)
2. `#native-crew-team-cards` (Wave 2: Crew Team Cards & Right-Panel Header Alignment)
3. `#native-session-plan-bots` (Wave 4: SessionPlanDialog, SessionSummary & Bots UI)
4. `#native-resizable-terminal` (Wave 7: Resizable Native TerminalPanel & TerminalInput)
5. `#native-ide-header-tray` (Wave 8B: IDE-Docked Header & Menu-Bar Tray Popover)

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
# 1. Scoped .p613-* CSS (Light / Dark / Dim parity, mono ligatures disabled)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 613: Full Native Desktop UI/UX Redesign */"
CSS_ANCHOR = '</style>\n<svg width="0" height="0" style'
CSS_BLOCK = (
    f"\n{CSS_MARKER}\n"
    '.app{--p613-popover:rgba(255,255,255,.94);--p613-sh:0 10px 28px rgba(0,0,0,.10),0 1px 3px rgba(0,0,0,.06);--p613-sheet-sh:0 18px 44px rgba(0,0,0,.13),0 2px 6px rgba(0,0,0,.06);--p613-term-bg:#fafafa;--p613-blue-bd:rgba(29,78,216,.24);--p613-ok-bd:rgba(4,108,78,.24);--p613-red-bd:rgba(194,32,32,.28);--p613-split-act:#1d4ed8;--p613-split-bg:rgba(29,78,216,.12);--p613-danger:#c22020;--p613-danger-bg:rgba(239,68,68,.09);--p613-focus:rgba(29,78,216,.9);--p613-track:rgba(0,0,0,.09);--p613-grab:rgba(0,0,0,.26)}\n'
    '.app[data-th="dark"]{--p613-popover:rgba(20,20,22,.94);--p613-sh:0 12px 32px rgba(0,0,0,.62),0 0 0 1px rgba(255,255,255,.06);--p613-sheet-sh:0 22px 48px rgba(0,0,0,.72),0 0 0 1px rgba(255,255,255,.07);--p613-term-bg:#050506;--p613-blue-bd:rgba(96,165,250,.32);--p613-ok-bd:rgba(52,211,153,.28);--p613-red-bd:rgba(240,82,82,.34);--p613-split-act:#60a5fa;--p613-split-bg:rgba(96,165,250,.15);--p613-danger:#f87171;--p613-danger-bg:rgba(239,68,68,.15);--p613-focus:#60a5fa;--p613-track:rgba(255,255,255,.12);--p613-grab:rgba(255,255,255,.32)}\n'
    '.app[data-th="dim"]{--p613-popover:rgba(28,28,32,.95);--p613-sh:0 12px 30px rgba(0,0,0,.48),0 0 0 1px rgba(255,255,255,.06);--p613-sheet-sh:0 20px 44px rgba(0,0,0,.56),0 0 0 1px rgba(255,255,255,.07);--p613-term-bg:#121214;--p613-blue-bd:rgba(147,197,253,.32);--p613-ok-bd:rgba(110,231,183,.28);--p613-red-bd:rgba(248,113,113,.32);--p613-split-act:#93c5fd;--p613-split-bg:rgba(147,197,253,.14);--p613-danger:#fca5a5;--p613-danger-bg:rgba(248,113,113,.15);--p613-focus:#93c5fd;--p613-track:rgba(255,255,255,.14);--p613-grab:rgba(255,255,255,.34)}\n'
    '.p613-stage{width:1200px;height:auto;box-sizing:border-box;padding:16px;display:flex;flex-direction:column;gap:16px;background:var(--bg)}\n'
    '.p613-stage-20{padding:20px;gap:14px}\n'
    '.p613-mono{font-family:var(--mono);font-variant-ligatures:none}\n'
    '.p613-kicker{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);letter-spacing:.01em}\n'
    '.p613-pl{width:14px;height:14px;flex:none;color:var(--t2)}\n'
    '.p613-btn{height:30px;padding:0 11px;border-radius:7px;font:inherit;font-size:12px;font-weight:500;display:inline-flex;align-items:center;justify-content:center;gap:6px;white-space:nowrap;border:1px solid transparent;cursor:pointer;line-height:1;flex:none}\n'
    '.p613-btn.sm{height:26px;padding:0 9px;font-size:11.5px;border-radius:6px}\n'
    '.p613-btn.pri{background:var(--btn);color:var(--btnt);border-color:var(--btn)}\n'
    '.p613-btn.sec{background:var(--main);color:var(--t1);border-color:var(--line2)}\n'
    '.p613-btn.gho{background:transparent;color:var(--t2);border-color:transparent}\n'
    '.p613-btn.gho.hov{background:var(--raise);color:var(--t1)}\n'
    '.p613-btn.dan{background:var(--p613-danger-bg);color:var(--p613-danger);border-color:var(--p613-red-bd)}\n'
    '.p613-ibtn{width:26px;height:26px;padding:0;border-radius:6px;border:1px solid transparent;background:transparent;color:var(--t3);display:inline-flex;align-items:center;justify-content:center;flex:none}\n'
    '.p613-ibtn.on{background:var(--raise);color:var(--t1);border-color:var(--line)}\n'
    '.p613-seg{height:28px;padding:2px;border-radius:8px;background:var(--raise);border:1px solid var(--line);display:inline-flex;align-items:center;gap:2px;flex:none}\n'
    '.p613-seg-i{height:22px;padding:0 9px;border-radius:6px;font-size:11.5px;font-weight:500;color:var(--t3);display:inline-flex;align-items:center;justify-content:center;white-space:nowrap}\n'
    '.p613-seg-i.on{background:var(--main);color:var(--t1);box-shadow:0 1px 2px rgba(0,0,0,.08);border:1px solid var(--line)}\n'
    '.p613-pill{display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 7px;border-radius:999px;font-size:11px;font-weight:500;white-space:nowrap;flex:none;border:1px solid var(--line)}\n'
    '.p613-pill.work{background:var(--blue-bg);border-color:var(--p613-blue-bd);color:var(--blue)}\n'
    '.p613-pill.done{background:var(--green-bg);border-color:var(--p613-ok-bd);color:var(--green)}\n'
    '.p613-pill.wait{background:var(--amber-bg);border-color:var(--amber-line);color:var(--amber-text)}\n'
    '.p613-pill.fail{background:var(--red-bg);border-color:var(--p613-red-bd);color:var(--red)}\n'
    '.p613-pill.prev{background:var(--raise);border-color:var(--line2);color:var(--t2)}\n'
    '.p613-dot{width:6px;height:6px;border-radius:50%;flex:none;background:currentColor}\n'
    '.p613-meter{height:6px;width:100%;border-radius:999px;background:var(--p613-track);overflow:hidden}\n'
    '.p613-meter-fill{height:100%;border-radius:999px;background:var(--blue)}\n'
    '.p613-meter-fill.ok{background:var(--green)}\n'
    '.p613-meter-fill.lim{background:var(--amber)}\n'
    '.p613-badge{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 7px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-size:11px;font-weight:500;color:var(--t2);white-space:nowrap;flex:none}\n'
    '.p613-cnt{display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2);flex:none}\n'
    '.p613-disc{border:1px solid var(--line2);border-radius:9px;background:var(--bg);overflow:hidden;min-width:0}\n'
    '.p613-disc-hd{height:36px;padding:0 10px;display:flex;align-items:center;gap:7px;font-size:12px;font-weight:600;color:var(--t1);min-width:0}\n'
    '.p613-disc-hd.open{background:var(--main);border-bottom:1px solid var(--line)}\n'
    '.p613-disc-chev{width:14px;height:14px;stroke:currentColor;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;color:var(--t3);flex:none;transition:transform 140ms ease}\n'
    '.p613-disc-chev.rot{transform:rotate(90deg)}\n'
    '.p613-disc-meta{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;font-weight:400;color:var(--t3);white-space:nowrap}\n'
    '.p613-disc-body{background:var(--main);padding:8px;display:flex;flex-direction:column;gap:6px}\n'
    '.p613-spec-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;align-items:stretch}\n'
    '.p613-spec-card{background:var(--main);border:1px solid var(--line2);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:11px;min-width:0}\n'
    '.p613-spec-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;min-width:0}\n'
    '.p613-spec-hd b{font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-sel-trig{height:30px;padding:0 10px;border-radius:8px;background:var(--main);border:1px solid var(--line2);display:flex;align-items:center;gap:7px;font-size:12px;font-weight:500;color:var(--t1)}\n'
    '.p613-sel-trig .ic{margin-left:auto;color:var(--t3)}\n'
    '.p613-pop{border-radius:10px;background:var(--p613-popover);backdrop-filter:blur(16px);border:1px solid var(--line2);box-shadow:var(--p613-sh);padding:4px;display:flex;flex-direction:column;gap:2px}\n'
    '.p613-pop-item{height:30px;padding:0 8px;border-radius:7px;display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t2)}\n'
    '.p613-pop-item.on{background:var(--sel);color:var(--t1);font-weight:500}\n'
    '.p613-pop-sub{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3)}\n'
    '.p613-pop-chk{color:var(--blue);flex:none}\n'
    '.p613-btn-row{display:flex;align-items:center;gap:7px;flex-wrap:wrap}\n'
    '.p613-seg-wrap{display:flex;align-items:center;justify-content:space-between;gap:8px;padding-top:8px;border-top:1px solid var(--line)}\n'
    '.p613-pills-wrap{display:flex;align-items:center;gap:6px;flex-wrap:wrap}\n'
    '.p613-meter-card{border:1px solid var(--line);border-radius:9px;background:var(--bg);padding:9px 10px;display:flex;flex-direction:column;gap:7px}\n'
    '.p613-meter-top{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11.5px;color:var(--t2)}\n'
    '.p613-meter-top b{color:var(--t1);font-weight:600}\n'
    '.p613-split-demo{display:flex;flex-direction:column;gap:10px;flex:1}\n'
    '.p613-split-box{border:1px solid var(--line2);border-radius:9px;background:var(--bg);overflow:hidden;display:flex;flex-direction:column}\n'
    '.p613-split-pane{padding:8px 10px;font-size:11.5px;color:var(--t2);display:flex;align-items:center;justify-content:space-between}\n'
    '.p613-split-zone{height:5px;position:relative;display:flex;align-items:center;justify-content:center;background:transparent}\n'
    '.p613-split-zone::before{content:"";position:absolute;left:0;right:0;height:1px;background:var(--line2)}\n'
    '.p613-split-zone.act{background:var(--p613-split-bg)}\n'
    '.p613-split-zone.act::before{height:2px;background:var(--p613-split-act)}\n'
    '.p613-grab{width:32px;height:3px;border-radius:999px;background:var(--p613-grab);position:relative;z-index:1}\n'
    '.p613-split-zone.act .p613-grab{background:var(--p613-split-act)}\n'
    '.p613-ladder{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}\n'
    '.p613-swatch{border:1px solid var(--line2);border-radius:8px;padding:7px 9px;display:flex;flex-direction:column;gap:2px;min-width:0}\n'
    '.p613-swatch b{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t1)}\n'
    '.p613-swatch span{font-size:10.5px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-sw-bg{background:var(--bg)}.p613-sw-main{background:var(--main)}.p613-sw-raise{background:var(--raise)}.p613-sw-pop{background:var(--p613-popover);box-shadow:var(--p613-sh)}'
    '.p613-sw-line{background:var(--main);border-color:var(--line)}.p613-sw-line2{background:var(--main);border-color:var(--line2);border-width:1.5px}\n'
    '.p613-crew-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;align-items:stretch}\n'
    '.p613-crew-card{background:var(--main);border:1px solid var(--line2);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:10px;min-width:0}\n'
    '.p613-crew-top{display:flex;align-items:center;gap:10px;min-width:0}\n'
    '.p613-crew-who{display:flex;flex-direction:column;gap:1px;min-width:0;flex:1}\n'
    '.p613-crew-who b{font-size:13px;font-weight:600;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-crew-who span{font-size:11.5px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-prov-chip{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 8px;border-radius:7px;background:var(--bg);border:1px solid var(--line);font-size:11.5px;color:var(--t2);align-self:flex-start;max-width:100%}\n'
    '.p613-prov-chip b{font-weight:600;color:var(--t1)}\n'
    '.p613-clamp2{margin:0;font-size:12px;line-height:1.45;color:var(--t2);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:35px}\n'
    '.p613-crew-foot{margin-top:auto;padding-top:10px;border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:8px}\n'
    '.p613-crew-actions{display:flex;align-items:center;gap:7px;margin-left:auto}\n'
    '.p613-hdr-strip{background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}\n'
    '.p613-hdr-bar{height:44px;display:grid;grid-template-columns:minmax(0,1fr) 1px 448px;background:var(--bg);border-bottom:1px solid var(--line)}\n'
    '.p613-hdr-thread{padding:0 10px 0 14px;display:flex;align-items:center;gap:8px;min-width:0;background:var(--main)}\n'
    '.p613-hdr-ttl{font-size:13px;font-weight:600;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-hdr-end-l{margin-left:auto;display:flex;align-items:center;gap:6px;flex:none}\n'
    '.p613-hdr-vdiv{background:var(--line2)}\n'
    '.p613-hdr-right{padding:0 10px 0 8px;display:flex;align-items:flex-end;gap:4px;min-width:0;background:var(--bg)}\n'
    '.p613-rtab{height:31px;padding:0 9px;border-radius:8px 8px 0 0;display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--t3);white-space:nowrap;flex:none}\n'
    '.p613-rtab.on{background:var(--main);color:var(--t1);font-weight:500;border:1px solid var(--line2);border-bottom-color:var(--main);margin-bottom:-1px}\n'
    '.p613-barend{margin-left:auto;align-self:center;display:flex;align-items:center;gap:6px;padding:3px 6px;border-radius:7px;border:1px dashed var(--p613-blue-bd);background:var(--blue-bg);flex:none}\n'
    '.p613-hdr-note{padding:8px 14px;display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:11.5px;color:var(--t2);background:var(--main)}\n'
    '.p613-plan-grid{display:grid;grid-template-columns:680px minmax(0,1fr);gap:24px;align-items:start}\n'
    '.p613-sheet{background:var(--p613-popover);backdrop-filter:blur(16px);border:1px solid var(--line2);border-radius:12px;box-shadow:var(--p613-sheet-sh);overflow:hidden;display:flex;flex-direction:column;min-width:0}\n'
    '.p613-sheet-hd{padding:14px 16px 12px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:8px;background:var(--main)}\n'
    '.p613-sheet-top{display:flex;align-items:center;justify-content:space-between;gap:10px}\n'
    '.p613-sheet-top b{font-size:15px;font-weight:600;color:var(--t1);letter-spacing:-.01em}\n'
    '.p613-meta-row{display:flex;align-items:center;gap:6px;flex-wrap:wrap}\n'
    '.p613-sheet-body{padding:14px 16px;display:flex;flex-direction:column;gap:12px;background:var(--main)}\n'
    '.p613-prog-box{display:flex;flex-direction:column;gap:6px}\n'
    '.p613-prog-hd{display:flex;align-items:center;justify-content:space-between;font-size:12px;color:var(--t2)}\n'
    '.p613-prog-hd b{color:var(--t1);font-weight:600}\n'
    '.p613-steps{border:1px solid var(--line);border-radius:9px;background:var(--bg);overflow:hidden}\n'
    '.p613-step{padding:8px 10px;display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t1);border-bottom:1px solid var(--line);min-width:0}\n'
    '.p613-step:last-child{border-bottom:0}\n'
    '.p613-step-ic{width:16px;height:16px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;flex:none;font-size:10px}\n'
    '.p613-step-ic.done{background:var(--green-bg);color:var(--green);border:1px solid var(--p613-ok-bd)}\n'
    '.p613-step-ic.work{background:var(--blue-bg);color:var(--blue);border:1px solid var(--p613-blue-bd)}\n'
    '.p613-step-ic.todo{background:var(--main);color:var(--t4);border:1px solid var(--line2)}\n'
    '.p613-step-ttl{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-step-ttl.muted{color:var(--t3)}\n'
    '.p613-bot-row{height:38px;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:var(--bg);display:flex;align-items:center;gap:8px;min-width:0}\n'
    '.p613-bot-info{display:flex;align-items:center;gap:7px;min-width:0;flex:1}\n'
    '.p613-bot-info b{font-size:12px;font-weight:600;color:var(--t1);white-space:nowrap}\n'
    '.p613-bot-info span{font-size:11px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-jump{width:14px;height:14px;stroke:currentColor;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;color:var(--t3);flex:none}\n'
    '.p613-chk-strip{padding:9px 12px;border-radius:9px;background:var(--raise);border:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:10px}\n'
    '.p613-chk-l{display:flex;align-items:center;gap:8px;font-size:11.5px;color:var(--t2);min-width:0}\n'
    '.p613-chk-l b{color:var(--t1);font-weight:600;white-space:nowrap}\n'
    '.p613-sum-panel{background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;min-width:0}\n'
    '.p613-sum-hd{height:40px;padding:0 12px;border-bottom:1px solid var(--line);background:var(--bg);display:flex;align-items:center;justify-content:space-between}\n'
    '.p613-sum-hd b{font-size:12.5px;font-weight:600;color:var(--t1)}\n'
    '.p613-sum-body{padding:12px;display:flex;flex-direction:column;gap:8px}\n'
    '.p613-wb{width:100%;background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}\n'
    '.p613-wb-top{height:42px;padding:0 14px;background:var(--bg);display:flex;align-items:center;justify-content:space-between;font-size:11.5px;color:var(--t3)}\n'
    '.p613-term-split{height:6px;position:relative;display:flex;align-items:center;justify-content:center;background:var(--p613-split-bg);border-top:1px solid var(--p613-split-act);border-bottom:1px solid var(--p613-split-act)}\n'
    '.p613-term-hint{position:absolute;right:12px;top:-29px;height:21px;padding:0 8px;border-radius:6px;background:var(--p613-popover);border:1px solid var(--line2);box-shadow:var(--p613-sh);font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t2);display:inline-flex;align-items:center;gap:5px}\n'
    '.p613-term-hd{height:36px;padding:0 8px 0 10px;background:var(--bg);border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:8px}\n'
    '.p613-term-tabs{display:flex;align-items:center;gap:4px;min-width:0}\n'
    '.p613-ttab{height:26px;padding:0 8px;border-radius:6px;display:inline-flex;align-items:center;gap:6px;font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t3);white-space:nowrap}\n'
    '.p613-ttab.on{background:var(--main);color:var(--t1);border:1px solid var(--line2)}\n'
    '.p613-term-acts{display:flex;align-items:center;gap:6px;flex:none}\n'
    '.p613-term-out{background:var(--p613-term-bg);padding:12px 14px;font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;line-height:1.58;color:var(--t2);display:flex;flex-direction:column;gap:2px}\n'
    '.p613-tcmd{color:var(--t1);font-weight:500}\n'
    '.p613-tok{color:var(--green)}\n'
    '.p613-tmuted{color:var(--t3)}\n'
    '.p613-term-foot{padding:10px 14px 12px;border-top:1px solid var(--line);background:var(--main);display:flex;align-items:center;gap:10px}\n'
    '.p613-term-in{flex:1;height:30px;padding:0 10px;border-radius:8px;border:1px solid var(--line2);background:var(--bg);display:flex;align-items:center;font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t2);min-width:0}\n'
    '.p613-term-keys{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap;flex:none}\n'
    '.p613-ide-grid{display:flex;align-items:flex-start;justify-content:space-between;gap:24px}\n'
    '.p613-ide-col{width:760px;display:flex;flex-direction:column;gap:14px;min-width:0}\n'
    '.p613-dock{background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}\n'
    '.p613-dock.w360{width:360px}.p613-dock.w520{width:520px}\n'
    '.p613-dock-hd{height:40px;padding:0 10px 0 12px;background:var(--bg);border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px;min-width:0}\n'
    '.p613-dock-ttl{flex:1;min-width:0;font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-av-stack{display:inline-flex;align-items:center;flex:none}\n'
    '.p613-av{width:20px;height:20px;border-radius:50%;background:var(--main);border:1.5px solid var(--bg);display:grid;place-items:center;margin-left:-5px}\n'
    '.p613-av:first-child{margin-left:0}\n'
    '.p613-dock-msg{padding:10px 12px;font-size:12px;color:var(--t2);line-height:1.45;background:var(--main)}\n'
    '.p613-dock-comp{padding:8px 10px 10px;border-top:1px solid var(--line);background:var(--main);display:flex;flex-direction:column;gap:7px}\n'
    '.p613-dock-box{height:30px;padding:0 10px;border-radius:8px;border:1px solid var(--line2);background:var(--bg);display:flex;align-items:center;justify-content:space-between;font-size:12px;color:var(--t3)}\n'
    '.p613-dock-bar{display:flex;align-items:center;justify-content:space-between;gap:8px}\n'
    '.p613-send{width:24px;height:24px;border-radius:7px;background:var(--btn);color:var(--btnt);display:inline-flex;align-items:center;justify-content:center;flex:none}\n'
    '.p613-tray-col{width:340px;display:flex;flex-direction:column;gap:8px;flex:none}\n'
    '.p613-menubar{height:26px;padding:0 10px;border-radius:8px;background:var(--main);border:1px solid var(--line);display:flex;align-items:center;justify-content:flex-end;gap:10px;font-size:11px;color:var(--t3)}\n'
    '.p613-tray-ic{width:24px;height:20px;border-radius:5px;background:var(--sel);color:var(--t1);display:inline-flex;align-items:center;justify-content:center}\n'
    '.p613-tray{border-radius:12px;background:var(--p613-popover);backdrop-filter:blur(18px);border:1px solid var(--line2);box-shadow:var(--p613-sheet-sh);overflow:hidden;display:flex;flex-direction:column}\n'
    '.p613-tray-hd{padding:11px 12px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:8px}\n'
    '.p613-tray-brand{display:flex;align-items:center;gap:7px;font-size:12.5px;font-weight:600;color:var(--t1)}\n'
    '.p613-tray-sec{padding:8px 10px;display:flex;flex-direction:column;gap:5px;border-bottom:1px solid var(--line)}\n'
    '.p613-tray-row{height:28px;padding:0 6px;border-radius:7px;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--t1);min-width:0}\n'
    '.p613-tray-row.hov{background:var(--raise)}\n'
    '.p613-tray-st{width:18px;height:18px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;flex:none;border:1px solid var(--line)}\n'
    '.p613-tray-st.work{background:var(--blue-bg);border-color:var(--p613-blue-bd);color:var(--blue)}\n'
    '.p613-tray-st.done{background:var(--green-bg);border-color:var(--p613-ok-bd);color:var(--green)}\n'
    '.p613-tray-row-ttl{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p613-tray-age{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);flex:none}\n'
    '.p613-tray-usage{margin:8px 10px;padding:9px 10px;border-radius:9px;background:var(--bg);border:1px solid var(--line);display:flex;flex-direction:column;gap:6px}\n'
    '.p613-tray-menu{padding:4px 6px 6px;display:flex;flex-direction:column;gap:1px}\n'
    '.p613-tray-mitem{height:28px;padding:0 8px;border-radius:6px;display:flex;align-items:center;justify-content:space-between;font-size:12px;color:var(--t1)}\n'
    '.p613-tray-mitem.on{background:var(--sel)}\n'
    '.p613-tray-mitem.quit{color:var(--t2)}\n'
    '.p613-kbd{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3)}\n'
    '.p613-mdiv{height:1px;background:var(--line);margin:3px 6px}\n'
    '.p613-hdr-note code,.p613-dock-msg code,section[id^="native-"]>p code{font-family:var(--mono);font-variant-ligatures:none}\n'
    '@media (prefers-reduced-motion:reduce){.p613-disc-chev{transition:none}}\n'
    '</style>\n<svg width="0" height="0" style'
)


# ---------------------------------------------------------------------------
# 2. Shared SVG Face & Icon Helpers
# ---------------------------------------------------------------------------

EYES_BY_ROLE = {
    "build": '<g class="p597-eyes"><rect x="23" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/><rect x="36.2" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/></g>',
    "review": '<g class="p597-eyes"><rect x="24.2" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/><rect x="35.6" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/></g>',
    "chief": '<g class="p597-eyes"><rect x="24.2" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/><rect x="35.4" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/></g>',
    "research": '<g class="p597-eyes" fill="#fff"><rect x="23.8" y="27.2" width="4.5" height="9.6" rx="2.25"/><rect x="35.7" y="28.6" width="4.5" height="7.6" rx="2.25"/></g>',
}


def bot_face(role, size_cls):
    return (
        f'<svg class="p597-face {size_cls}" viewBox="0 0 64 64" aria-hidden="true">'
        f'<use href="#bot-{role}-head"/>{EYES_BY_ROLE[role]}</svg>'
    )


def provider_logo(slug):
    return f'<svg class="p613-pl" aria-hidden="true"><use href="#pl-{slug}"/></svg>'


def icon(name, cls="ic sm"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


# ---------------------------------------------------------------------------
# 3. TOC & Sections
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#harness-parallel-runs-summary">Crew &middot; See parallel runs: Summary, Retries &amp; Edge States</a>'
TOC_MARKER = '<a href="#native-desktop-primitives">'
TOC_LINKS = (
    '<a href="#native-desktop-primitives">Components &middot; Native Desktop Primitives (web/src/ui/)</a>'
    '<a href="#native-crew-team-cards">Crew &middot; Native Team Cards &amp; Zero Header Gap</a>'
    '<a href="#native-session-plan-bots">Thread &middot; Native Session Plan, Bots List &amp; Checkpoint</a>'
    '<a href="#native-resizable-terminal">Panels &middot; Resizable Native Terminal &amp; Input Chrome</a>'
    '<a href="#native-ide-header-tray">Desktop &middot; IDE-Docked Header &amp; Menu-Bar Tray Popover</a>'
)

SEC_ANCHOR = '<section id="crew-bot-faces">'
SEC_MARKER = '<section id="native-desktop-primitives">'


def build_primitives_section():
    c1 = (
        '<div class="p613-spec-card">'
        '<div class="p613-spec-hd"><b>1. NativeSelect &amp; Popover</b><span class="p613-kicker">30px / 10px</span></div>'
        '<div class="p613-sel-trig">'
        + provider_logo("claude")
        + '<span>Claude &middot; Sonnet 4.5</span>'
        + icon("down")
        + '</div>'
        '<div class="p613-pop" role="listbox" aria-label="Cross-provider model picker">'
        '<div class="p613-pop-item on">'
        + provider_logo("claude")
        + '<span>Claude &middot; Sonnet 4.5</span>'
        '<span class="p613-pop-sub">Default</span>'
        '<svg class="ic sm p613-pop-chk" aria-hidden="true"><use href="#i-check2"/></svg>'
        '</div>'
        '<div class="p613-pop-item">'
        + provider_logo("codex")
        + '<span>Codex &middot; GPT-5.2</span>'
        '<span class="p613-pop-sub">High</span>'
        '</div>'
        '<div class="p613-pop-item">'
        + provider_logo("deepseek")
        + '<span>DeepSeek &middot; Reasoner</span>'
        '<span class="p613-pop-sub">API</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    c2 = (
        '<div class="p613-spec-card">'
        '<div class="p613-spec-hd"><b>2. DisclosureRow</b><span class="p613-kicker">36px row</span></div>'
        '<div class="p613-disc">'
        '<div class="p613-disc-hd">'
        '<svg class="p613-disc-chev" aria-hidden="true"><use href="#i-right"/></svg>'
        '<span>Linked work</span>'
        '<span class="p613-cnt">1</span>'
        '<span class="p613-disc-meta">Collapsed</span>'
        '</div>'
        '</div>'
        '<div class="p613-disc">'
        '<div class="p613-disc-hd open">'
        '<svg class="p613-disc-chev rot" aria-hidden="true"><use href="#i-right"/></svg>'
        '<span>Bots</span>'
        '<span class="p613-cnt">2</span>'
        '<span class="p613-disc-meta">Zero raw triangle</span>'
        '</div>'
        '<div class="p613-disc-body">'
        '<div class="p613-bot-row">'
        + bot_face("build", "sz-18")
        + '<div class="p613-bot-info"><b>Builder</b><span>Codex</span></div>'
        '<span class="p613-pill work"><i class="p613-dot" aria-hidden="true"></i>Working</span>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )

    c3 = (
        '<div class="p613-spec-card">'
        '<div class="p613-spec-hd"><b>3. Buttons &amp; Segmented Control</b><span class="p613-kicker">30px / 28px</span></div>'
        '<div class="p613-btn-row">'
        '<span class="p613-btn pri">Primary</span>'
        '<span class="p613-btn sec">Secondary</span>'
        '<span class="p613-btn gho hov">Ghost</span>'
        '<span class="p613-btn dan">Danger</span>'
        '</div>'
        '<div class="p613-seg-wrap">'
        '<span class="p613-kicker">Segmented</span>'
        '<div class="p613-seg" role="tablist" aria-label="Terminal mode">'
        '<span class="p613-seg-i">Suggest</span>'
        '<span class="p613-seg-i on">Shell</span>'
        '<span class="p613-seg-i">Engine</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    c4 = (
        '<div class="p613-spec-card">'
        '<div class="p613-spec-hd"><b>4. Status Pills &amp; Usage Meter</b><span class="p613-kicker">6px bar</span></div>'
        '<div class="p613-pills-wrap">'
        '<span class="p613-pill work"><i class="p613-dot" aria-hidden="true"></i>Working</span>'
        '<span class="p613-pill done">' + icon("check2") + 'Done</span>'
        '<span class="p613-pill wait"><i class="p613-dot" aria-hidden="true"></i>Waiting</span>'
        '<span class="p613-pill fail">Failed</span>'
        '<span class="p613-pill prev">Preview</span>'
        '</div>'
        '<div class="p613-meter-card">'
        '<div class="p613-meter-top"><span>Weekly plan usage</span><b>74%</b></div>'
        '<div class="p613-meter"><div class="p613-meter-fill" style="width:74%"></div></div>'
        '<div class="p613-meter-top"><span>Limit state</span><b>100%</b></div>'
        '<div class="p613-meter"><div class="p613-meter-fill lim" style="width:100%"></div></div>'
        '</div>'
        '</div>'
    )

    c5 = (
        '<div class="p613-spec-card">'
        '<div class="p613-spec-hd"><b>5. PaneSplitter</b><span class="p613-kicker">5px hit zone</span></div>'
        '<div class="p613-split-demo">'
        '<div class="p613-split-box">'
        '<div class="p613-split-pane"><span>Idle hairline</span><span class="p613-kicker">1px --line2</span></div>'
        '<div class="p613-split-zone"><span class="p613-grab" aria-hidden="true"></span></div>'
        '<div class="p613-split-pane"><span>Lower pane</span><span class="p613-kicker">32x3px pill</span></div>'
        '</div>'
        '<div class="p613-split-box">'
        '<div class="p613-split-pane"><span>Active hover / drag</span><span class="p613-kicker">2px highlight</span></div>'
        '<div class="p613-split-zone act"><span class="p613-grab" aria-hidden="true"></span></div>'
        '<div class="p613-split-pane"><span>Live reflow</span><span class="p613-kicker">Arrow keys</span></div>'
        '</div>'
        '</div>'
        '</div>'
    )

    c6 = (
        '<div class="p613-spec-card">'
        '<div class="p613-spec-hd"><b>6. Surface &amp; Vibrancy Ladder</b><span class="p613-kicker">3 themes</span></div>'
        '<div class="p613-ladder">'
        '<div class="p613-swatch p613-sw-bg"><b>--bg</b><span>Window canvas</span></div>'
        '<div class="p613-swatch p613-sw-main"><b>--main</b><span>Primary pane</span></div>'
        '<div class="p613-swatch p613-sw-raise"><b>--raise</b><span>Inset control</span></div>'
        '<div class="p613-swatch p613-sw-pop"><b>--popover</b><span>Vibrancy float</span></div>'
        '<div class="p613-swatch p613-sw-line"><b>--line</b><span>Hairline rule</span></div>'
        '<div class="p613-swatch p613-sw-line2"><b>--line2</b><span>Control border</span></div>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="native-desktop-primitives">'
        '<h2>Components &middot; Native Desktop Primitives (web/src/ui/) <span class="sbb-label">Planned</span></h2>'
        '<p>Step 8A unified component primitives in <code>web/src/ui/</code> replacing raw browser '
        '<code>&lt;select&gt;</code> popups, native <code>&lt;details&gt;</code> triangles, unstyled link-buttons, '
        'and non-resizable pane dividers across Light, Dark, and Dim themes.</p>'
        '<div class="stage"><div class="app p613-stage">'
        '<div class="p613-spec-grid">'
        + c1 + c2 + c3 + c4 + c5 + c6 +
        '</div>'
        '</div></div>'
        '</section>'
    )


def build_crew_team_section():
    cards = [
        (
            "chief",
            "Chief of Staff",
            "Coordinator &middot; Auto-plan",
            '<span class="p613-pill done">' + icon("check2") + 'Ready</span>',
            "claude",
            "Claude",
            "Opus 4.6",
            "Orchestrates Crew tasks, attaches live SessionPlan revisions, and routes escalations to the right worker.",
            "2 active threads",
        ),
        (
            "build",
            "Builder",
            "Implementation &middot; Worktree",
            '<span class="p613-pill work"><i class="p613-dot" aria-hidden="true"></i>Active</span>',
            "codex",
            "Codex",
            "GPT-5.2",
            "Implements scoped changes in isolated checkouts and runs targeted build checks.",
            "1 running task",
        ),
        (
            "review",
            "Reviewer",
            "Verification &middot; Diffs",
            '<span class="p613-pill prev">Idle</span>',
            "deepseek",
            "DeepSeek",
            "Reasoner",
            "Audits diffs for regressions, missing tests, and edge-case contract drift before sign-off.",
            "Last pass 14m ago",
        ),
    ]

    card_html = []
    for role, name, sub, pill, prov_slug, prov_name, model, desc, foot_meta in cards:
        card_html.append(
            '<div class="p613-crew-card">'
            '<div class="p613-crew-top">'
            f'<div class="p597-halo {role} sz-34">{bot_face(role, "sz-24")}</div>'
            f'<div class="p613-crew-who"><b>{name}</b><span>{sub}</span></div>'
            + pill +
            '</div>'
            f'<div class="p613-prov-chip">{provider_logo(prov_slug)}<b>{prov_name}</b><span>&middot;</span><span class="p613-mono">{model}</span></div>'
            f'<p class="p613-clamp2">{desc}</p>'
            '<div class="p613-crew-foot">'
            f'<span class="p613-kicker">{foot_meta}</span>'
            '<div class="p613-crew-actions">'
            '<span class="p613-btn sec sm">Edit</span>'
            '<span class="p613-btn pri sm">New thread</span>'
            '</div>'
            '</div>'
            '</div>'
        )

    hdr_strip = (
        '<div class="p613-hdr-strip" aria-label="Thread and right-panel header alignment">'
        '<div class="p613-hdr-bar">'
        '<div class="p613-hdr-thread">'
        '<span class="p613-hdr-ttl">Fix cross-provider setup</span>'
        '<span class="p613-badge">' + icon("branch") + '<span class="p613-mono">feat/crew-picker</span></span>'
        '<div class="p613-hdr-end-l">'
        '<span class="p613-btn sec sm">Plan</span>'
        '<span class="p613-btn gho hov sm">' + icon("diff") + 'Diff</span>'
        '</div>'
        '</div>'
        '<div class="p613-hdr-vdiv" aria-hidden="true"></div>'
        '<div class="p613-hdr-right">'
        '<div class="p613-rtab on">' + bot_face("research", "sz-14") + '<span>Researcher</span>' + icon("x") + '</div>'
        '<div class="p613-rtab">' + bot_face("build", "sz-14") + '<span>Builder</span>' + icon("x") + '</div>'
        '<span class="p613-ibtn" aria-label="New tab">' + icon("plus") + '</span>'
        '<div class="p613-barend" title="Reserved --bar-end-width">'
        '<span class="p613-kicker">--bar-end-width</span>'
        '<span class="p613-ibtn on">' + icon("panel") + '</span>'
        '</div>'
        '</div>'
        '</div>'
        '<div class="p613-hdr-note">'
        '<span><b>Right panel open:</b> Thread header ends flush at the 1px divider (0px dead gap); '
        '<code>Researcher</code> and <code>Builder</code> tabs stay full-width without clipping.</span>'
        '<span class="p613-kicker">Collapsed panel: --bar-end-width moves to Thread header</span>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="native-crew-team-cards">'
        '<h2>Crew &middot; Native Team Cards &amp; Zero Header Gap <span class="sbb-label">Planned</span></h2>'
        '<p>Wave 2 redesigns Crew Team cards as equal-height surfaces with 2-line clamped responsibilities, '
        'provider-logo chips, and anchored <code>Edit</code> / <code>New thread</code> actions (removing raw '
        '<code>&lt;details&gt;Bot details&lt;/details&gt;</code> voids), while scoping <code>--bar-end-width</code> '
        'exclusively to the rightmost visible pane.</p>'
        '<div class="stage"><div class="app p613-stage">'
        '<div class="p613-crew-grid">'
        + "".join(card_html) +
        '</div>'
        + hdr_strip +
        '</div></div>'
        '</section>'
    )


def build_session_plan_section():
    steps = [
        ("done", "1. Define shared native UI primitives in web/src/ui/", "Chief of Staff", False),
        ("done", "2. Replace raw Bot details disclosure on Crew cards", "Builder", False),
        ("work", "3. Scope --bar-end-width to rightmost pane header", "Builder", False),
        ("todo", "4. Add draggable top splitter to TerminalPanel", "Builder", True),
        ("todo", "5. Verify Light, Dark & Dim contrast across views", "Reviewer", True),
    ]
    step_rows = []
    for st, ttl, owner, muted in steps:
        ic_html = icon("check2") if st == "done" else ('<i class="p613-dot" aria-hidden="true"></i>' if st == "work" else "")
        ttl_cls = "p613-step-ttl muted" if muted else "p613-step-ttl"
        step_rows.append(
            '<div class="p613-step">'
            f'<span class="p613-step-ic {st}" aria-hidden="true">{ic_html}</span>'
            f'<span class="{ttl_cls}">{ttl}</span>'
            f'<span class="p613-badge">{owner}</span>'
            '</div>'
        )

    left_sheet = (
        '<div class="p613-sheet" aria-label="SessionPlanDialog redesign">'
        '<div class="p613-sheet-hd">'
        '<div class="p613-sheet-top">'
        '<b>Native desktop UI &amp; Crew picker</b>'
        '<span class="p613-ibtn on" aria-label="Close plan">' + icon("x") + '</span>'
        '</div>'
        '<div class="p613-meta-row">'
        '<span class="p613-badge">' + provider_logo("claude") + 'Opus 4.6</span>'
        '<span class="p613-badge">' + icon("branch") + '<span class="p613-mono">feat/native-ui</span></span>'
        '<span class="p613-pill done">' + icon("check2") + 'Rev 3 &middot; Auto-synced</span>'
        '</div>'
        '</div>'
        '<div class="p613-sheet-body">'
        '<div class="p613-prog-box">'
        '<div class="p613-prog-hd"><span>Session plan checklist</span><b>3 of 5 steps &middot; 60%</b></div>'
        '<div class="p613-meter"><div class="p613-meter-fill" style="width:60%"></div></div>'
        '</div>'
        '<div class="p613-steps">'
        + "".join(step_rows) +
        '</div>'
        '<div class="p613-disc">'
        '<div class="p613-disc-hd open">'
        '<svg class="p613-disc-chev rot" aria-hidden="true"><use href="#i-right"/></svg>'
        '<span>Bots</span>'
        '<span class="p613-cnt">2</span>'
        '<span class="p613-disc-meta">Click row to open tab</span>'
        '</div>'
        '<div class="p613-disc-body">'
        '<div class="p613-bot-row">'
        + bot_face("build", "sz-20")
        + '<div class="p613-bot-info"><b>Builder</b><span>Codex &middot; GPT-5.2</span></div>'
        '<span class="p613-pill work"><i class="p613-dot" aria-hidden="true"></i>Working</span>'
        '<svg class="p613-jump" aria-hidden="true"><use href="#i-right"/></svg>'
        '</div>'
        '<div class="p613-bot-row">'
        + bot_face("review", "sz-20")
        + '<div class="p613-bot-info"><b>Reviewer</b><span>DeepSeek &middot; Reasoner</span></div>'
        '<span class="p613-pill done">' + icon("check2") + 'Done</span>'
        '<svg class="p613-jump" aria-hidden="true"><use href="#i-right"/></svg>'
        '</div>'
        '</div>'
        '</div>'
        '<div class="p613-chk-strip">'
        '<div class="p613-chk-l">' + icon("clock") + '<b>Since you left</b><span>3 events since 14:22</span></div>'
        '<span class="p613-btn sec sm">Set checkpoint</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    right_summary = (
        '<div class="p613-sum-panel" aria-label="SessionSummary disclosure stack">'
        '<div class="p613-sum-hd">'
        '<b>SessionSummary</b>'
        '<span class="p613-kicker">464px right panel</span>'
        '</div>'
        '<div class="p613-sum-body">'
        '<div class="p613-disc">'
        '<div class="p613-disc-hd open">'
        '<svg class="p613-disc-chev rot" aria-hidden="true"><use href="#i-right"/></svg>'
        '<span>Bots</span>'
        '<span class="p613-cnt">2</span>'
        '<span class="p613-disc-meta">1 working</span>'
        '</div>'
        '<div class="p613-disc-body">'
        '<div class="p613-bot-row">'
        + bot_face("build", "sz-18")
        + '<div class="p613-bot-info"><b>Builder</b><span>Codex &middot; GPT-5.2</span></div>'
        '<span class="p613-pill work"><i class="p613-dot" aria-hidden="true"></i>Working</span>'
        '<svg class="p613-jump" aria-hidden="true"><use href="#i-right"/></svg>'
        '</div>'
        '<div class="p613-bot-row">'
        + bot_face("review", "sz-18")
        + '<div class="p613-bot-info"><b>Reviewer</b><span>DeepSeek</span></div>'
        '<span class="p613-pill done">' + icon("check2") + 'Done</span>'
        '<svg class="p613-jump" aria-hidden="true"><use href="#i-right"/></svg>'
        '</div>'
        '</div>'
        '</div>'
        '<div class="p613-disc">'
        '<div class="p613-disc-hd">'
        '<svg class="p613-disc-chev" aria-hidden="true"><use href="#i-right"/></svg>'
        '<span>Linked work</span>'
        '<span class="p613-cnt">1</span>'
        '<span class="p613-disc-meta">PR #3312</span>'
        '</div>'
        '</div>'
        '<div class="p613-disc">'
        '<div class="p613-disc-hd">'
        '<svg class="p613-disc-chev" aria-hidden="true"><use href="#i-right"/></svg>'
        '<span>Latest changes</span>'
        '<span class="p613-cnt">4 files</span>'
        '<span class="p613-disc-meta">+184 -62</span>'
        '</div>'
        '</div>'
        '<div class="p613-disc">'
        '<div class="p613-disc-hd">'
        '<svg class="p613-disc-chev" aria-hidden="true"><use href="#i-right"/></svg>'
        '<span>Background tasks</span>'
        '<span class="p613-cnt">1</span>'
        '<span class="p613-disc-meta">vitest watch</span>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="native-session-plan-bots">'
        '<h2>Thread &middot; Native Session Plan, Bots List &amp; Checkpoint <span class="sbb-label">Planned</span></h2>'
        '<p>Wave 4 gives <code>SessionPlanDialog</code> (<code>680px</code>) clear hierarchy with auto-synced '
        'revision pills, step-to-bot checklist progress, styled <code>Bots (2)</code> jump rows, and a compact '
        '<code>Since you left</code> strip, paired with the <code>464px</code> <code>SessionSummary</code> '
        'disclosure stack using zero raw <code>&lt;details&gt;</code> triangles.</p>'
        '<div class="stage"><div class="app p613-stage">'
        '<div class="p613-plan-grid">'
        + left_sheet + right_summary +
        '</div>'
        '</div></div>'
        '</section>'
    )


def build_terminal_section():
    return (
        '<section id="native-resizable-terminal">'
        '<h2>Panels &middot; Resizable Native Terminal &amp; Input Chrome <span class="sbb-label">Planned</span></h2>'
        '<p>Wave 7 collapses the dual terminal header into one compact <code>36px</code> tab and action bar, '
        'adds a draggable top splitter with pointer and keyboard resize (live <code>xterm</code> reflow), and '
        'cleans up <code>TerminalInput</code> by removing the stray duplicate <code>Shell</code> label.</p>'
        '<div class="stage"><div class="app p613-stage p613-stage-20">'
        '<div class="p613-wb" aria-label="Resizable bottom workbench terminal">'
        '<div class="p613-wb-top">'
        '<span>Workbench &middot; Split pane above terminal</span>'
        '<span></span>'
        '</div>'
        '<div class="p613-term-split">'
        '<span class="p613-grab" aria-hidden="true"></span>'
        '<span class="p613-term-hint">260px &middot; Drag or &uarr;/&darr; to resize</span>'
        '</div>'
        '<div class="p613-term-hd">'
        '<div class="p613-term-tabs" role="tablist" aria-label="Terminal tabs">'
        '<span class="p613-ttab on" role="tab" aria-selected="true">' + icon("term") + '<span>zsh &middot; main</span>' + icon("x") + '</span>'
        '<span class="p613-ttab" role="tab" aria-selected="false"><span>cargo test</span>' + icon("x") + '</span>'
        '<span class="p613-ibtn" aria-label="New terminal">' + icon("plus") + '</span>'
        '</div>'
        '<div class="p613-term-acts">'
        '<span class="p613-pill done"><i class="p613-dot" aria-hidden="true"></i>Connected</span>'
        '<span class="p613-btn sec sm">Add selection</span>'
        '<span class="p613-ibtn" aria-label="Clear terminal">' + icon("trash") + '</span>'
        '<span class="p613-ibtn" aria-label="Maximize terminal">' + icon("max") + '</span>'
        '<span class="p613-ibtn" aria-label="Close terminal">' + icon("x") + '</span>'
        '</div>'
        '</div>'
        '<div class="p613-term-out">'
        '<div class="p613-tcmd">$ cargo nextest run -p orbyn-core session_plan</div>'
        '<div><span class="p613-tok">PASS</span> [ 0.42s] orbyn-core session_plan::auto_attach_preserves_rev</div>'
        '<div><span class="p613-tok">PASS</span> [ 0.18s] orbyn-core session_plan::sync_bot_step_status</div>'
        '<div class="p613-tcmd">$ npm --prefix web test -- TerminalPanel.test.tsx</div>'
        '<div class="p613-tmuted">14 passed (14) &middot; xterm fitAddon reflow verified on drag and ArrowUp/ArrowDown</div>'
        '</div>'
        '<div class="p613-term-foot">'
        '<div class="p613-seg" role="tablist" aria-label="Input mode">'
        '<span class="p613-seg-i">Suggest</span>'
        '<span class="p613-seg-i on">Shell</span>'
        '<span class="p613-seg-i">Engine</span>'
        '</div>'
        '<div class="p613-term-in">git diff --stat HEAD~1</div>'
        '<span class="p613-term-keys">&crarr; Run &middot; &#8984;K Clear</span>'
        '</div>'
        '</div>'
        '</div></div>'
        '</section>'
    )


def build_ide_header_tray_section():
    narrow_dock = (
        '<div class="p613-dock w360" aria-label="Narrow 360px IDE docked thread">'
        '<div class="p613-dock-hd">'
        '<span class="p613-dock-ttl">Orbyn native UI polish</span>'
        '<div class="p613-av-stack" aria-label="Active bots">'
        f'<span class="p613-av">{bot_face("chief", "sz-14")}</span>'
        f'<span class="p613-av">{bot_face("build", "sz-14")}</span>'
        '</div>'
        '<span class="p613-badge"><span class="p613-mono">feat/ui</span></span>'
        '</div>'
        '<div class="p613-dock-msg">'
        'Docked <b>360px</b> header drops the redundant <code>[|]</code> panel toggle and compacts bot avatars to '
        '<code>20px</code> so the thread title stays readable.'
        '</div>'
        '<div class="p613-dock-comp">'
        '<div class="p613-dock-box"><span>Ask Chief of Staff...</span><span class="p613-kicker">360px</span></div>'
        '<div class="p613-dock-bar">'
        '<span class="p613-badge">' + provider_logo("claude") + 'Opus 4.6</span>'
        '<span class="p613-send" aria-label="Send">' + icon("up") + '</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    medium_dock = (
        '<div class="p613-dock w520" aria-label="Medium 520px IDE docked thread">'
        '<div class="p613-dock-hd">'
        '<span class="p613-dock-ttl">Orbyn native UI polish</span>'
        '<div class="p613-av-stack" aria-label="Active bots">'
        f'<span class="p613-av">{bot_face("chief", "sz-14")}</span>'
        f'<span class="p613-av">{bot_face("build", "sz-14")}</span>'
        f'<span class="p613-av">{bot_face("review", "sz-14")}</span>'
        '</div>'
        '<span class="p613-badge">' + icon("branch") + '<span class="p613-mono">feat/native-ui</span></span>'
        '<span class="p613-btn sec sm">Plan</span>'
        '</div>'
        '<div class="p613-dock-msg">'
        'Docked <b>520px</b> thread keeps full title legibility, compact <code>20px</code> bot avatars, branch '
        'pill, and <code>Plan</code> trigger with clean bottom composer breathing room.'
        '</div>'
        '<div class="p613-dock-comp">'
        '<div class="p613-dock-box"><span>Ask Chief of Staff or @Builder...</span><span class="p613-kicker">520px</span></div>'
        '<div class="p613-dock-bar">'
        '<div class="p613-btn-row">'
        '<span class="p613-badge">' + provider_logo("claude") + 'Opus 4.6</span>'
        '<span class="p613-badge">Auto</span>'
        '</div>'
        '<span class="p613-send" aria-label="Send">' + icon("up") + '</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    tray_popover = (
        '<div class="p613-tray-col" aria-label="Menu-bar tray popover">'
        '<div class="p613-menubar">'
        '<span class="p613-tray-ic"><svg class="ic sm" aria-hidden="true"><use href="#m-eng-tray"/></svg></span>'
        '<span>Thu 14:25</span>'
        '</div>'
        '<div class="p613-tray">'
        '<div class="p613-tray-hd">'
        '<div class="p613-tray-brand"><svg class="ic" aria-hidden="true"><use href="#m-eng-16"/></svg><span>Orbyn Engineering</span></div>'
        '<span class="p613-pill work"><i class="p613-dot" aria-hidden="true"></i>2 running</span>'
        '</div>'
        '<div class="p613-tray-sec">'
        '<div class="p613-tray-row hov">'
        '<span class="p613-tray-st work"><i class="p613-dot" aria-hidden="true"></i></span>'
        '<span class="p613-tray-row-ttl">Native desktop UI polish</span>'
        '<span class="p613-tray-age">2m</span>'
        '</div>'
        '<div class="p613-tray-row">'
        '<span class="p613-tray-st work"><i class="p613-dot" aria-hidden="true"></i></span>'
        '<span class="p613-tray-row-ttl">Cross-provider setup</span>'
        '<span class="p613-tray-age">5m</span>'
        '</div>'
        '<div class="p613-tray-row">'
        '<span class="p613-tray-st done">' + icon("check2") + '</span>'
        '<span class="p613-tray-row-ttl">Session plan auto-sync</span>'
        '<span class="p613-tray-age">18m</span>'
        '</div>'
        '</div>'
        '<div class="p613-tray-usage">'
        '<div class="p613-meter-top"><b>Plan usage</b><span class="p613-badge">Pro</span></div>'
        '<div class="p613-meter-top"><span>74% of weekly limit</span><span class="p613-kicker">Resets Thu 09:00</span></div>'
        '<div class="p613-meter"><div class="p613-meter-fill" style="width:74%"></div></div>'
        '</div>'
        '<div class="p613-tray-menu">'
        '<div class="p613-tray-mitem on"><span>New thread</span><span class="p613-kbd">&#8984;N</span></div>'
        '<div class="p613-tray-mitem"><span>Quick jump</span><span class="p613-kbd">&#8984;K</span></div>'
        '<div class="p613-tray-mitem"><span>Settings&hellip;</span><span class="p613-kbd">&#8984;,</span></div>'
        '<div class="p613-mdiv" aria-hidden="true"></div>'
        '<div class="p613-tray-mitem quit"><span>Quit Orbyn</span><span class="p613-kbd">&#8984;Q</span></div>'
        '</div>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="native-ide-header-tray">'
        '<h2>Desktop &middot; IDE-Docked Header &amp; Menu-Bar Tray Popover <span class="sbb-label">Planned</span></h2>'
        '<p>Wave 8B removes the redundant right-panel toggle from IDE-docked thread headers and shrinks bot avatars '
        'to <code>20px</code> so titles stay readable at <code>360px</code> and <code>520px</code>, paired with a '
        'native vibrancy Menu-Bar Tray Popover featuring running threads, a <code>6px</code> plan-usage meter, and '
        'aligned keyboard shortcuts.</p>'
        '<div class="stage"><div class="app p613-stage">'
        '<div class="p613-ide-grid">'
        '<div class="p613-ide-col">'
        + narrow_dock + medium_dock +
        '</div>'
        + tray_popover +
        '</div>'
        '</div></div>'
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

    sections_html = (
        build_primitives_section()
        + build_crew_team_section()
        + build_session_plan_section()
        + build_terminal_section()
        + build_ide_header_tray_section()
    )
    src, c = insert_before_if_missing(src, SEC_MARKER, SEC_ANCHOR, sections_html)
    changes += c

    return src, changes


def main():
    with open(ENG_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    out, changes = apply_pass(src)
    p613_sids = [
        "native-desktop-primitives",
        "native-crew-team-cards",
        "native-session-plan-bots",
        "native-resizable-terminal",
        "native-ide-header-tray",
    ]
    total_sids, byte_len = check_html_file(
        "engineer-designs.html",
        out,
        check_sids=[
            "harness-parallel-runs-summary",
            *p613_sids,
            "crew-bot-faces",
        ],
        ascii_sids=[
            "harness-parallel-runs-summary",
            *p613_sids,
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
