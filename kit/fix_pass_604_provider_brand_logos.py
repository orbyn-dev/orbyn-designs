#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 604: T3-Code-style Engine & Provider Brand Logos (<ProviderLogo />) in artifacts/engineer-designs.html.

Adds:
1. Canonical monochrome/adaptive SVG <ProviderLogo /> symbols (#pl-claude, #pl-codex, #pl-gemini,
   #pl-cursor, #pl-opencode, #pl-ollama, #pl-aider, #pl-kimi, #pl-custom) inside <svg class="defs">.
2. Two Planned frames right after #orbyn-sidebar-redesign (and before #crew-bot-faces, with
   matching TOC links):
   - #provider-brand-logos:
     * Canonical <ProviderLogo /> Specimen Grid (all 9 marks at 16px + 14px, a11y + optical sizing spec)
     * Surface 1: Composer Model Picker (Team | Solo, [#pl-claude 14px] Sonnet 4.6, filter pills,
       group headers, proxied Ollama models under Codex with [#pl-ollama 12px] via Ollama pill)
     * Surface 2: Settings -> Crew & Project Crew Setup Compact Table (5 columns: Role, Model, Effort,
       Isolated, Enabled fitting cleanly at 1024px narrow widths)
   - #provider-logos-surfaces:
     * Surface 3: Right-panel PanelHost Bot Session Header & Details Panel
     * Surface 4: Sidebar Footer Engines Pill & Settings -> Engines (8 canonical 16px logos)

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


def check_html_file(label, out, check_sids, require_zero_bal=True):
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
        if sid in ("orbyn-sidebar-redesign", "provider-brand-logos", "provider-logos-surfaces"):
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
# 1. Canonical <ProviderLogo /> SVG Symbols (<svg class="defs">)
# ---------------------------------------------------------------------------

DEFS_MARKER = '<symbol id="pl-claude"'
DEFS_ANCHOR = '\n</svg>\n\n<div class="wrap">'
DEFS_BLOCK = (
    '\n</svg>\n'
    '<svg class="defs" width="0" height="0" style="position:absolute" aria-hidden="true">\n'
    '  <symbol id="pl-claude" viewBox="0 0 16 16">'
    '<circle cx="8" cy="8" r="1.9" fill="currentColor"/>'
    '<path d="M8 6.15V1.65M9.09 6.5L11.2 3.59M9.76 7.43L14.04 6.04M9.76 8.57L13.18 9.68M9.09 9.5L11.73 13.14M8 9.85V13.45M6.91 9.5L4.27 13.14M6.24 8.57L2.82 9.68M6.24 7.43L1.96 6.04M6.91 6.5L4.8 3.59" '
    'fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></symbol>\n'
    '  <symbol id="pl-codex" viewBox="0 0 16 16">'
    '<g fill="none" stroke="currentColor" stroke-width="1.1">'
    '<rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(0 8 8)"/>'
    '<rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(60 8 8)"/>'
    '<rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(120 8 8)"/>'
    '<rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(180 8 8)"/>'
    '<rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(240 8 8)"/>'
    '<rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(300 8 8)"/>'
    '</g></symbol>\n'
    '  <symbol id="pl-gemini" viewBox="0 0 16 16">'
    '<path d="M8 1.2C8.55 5.25 10.75 7.45 14.8 8C10.75 8.55 8.55 10.75 8 14.8C7.45 10.75 5.25 8.55 1.2 8C5.25 7.45 7.45 5.25 8 1.2Z" fill="currentColor"/></symbol>\n'
    '  <symbol id="pl-cursor" viewBox="0 0 16 16">'
    '<path d="M8 1.4L13.7 4.7V11.3L8 14.6L2.3 11.3V4.7Z" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round"/>'
    '<path d="M8 1.4L13.7 4.7L8 8L2.3 4.7Z" fill="currentColor" fill-opacity="0.22"/>'
    '<path d="M8 8L13.7 4.7V11.3L8 14.6Z" fill="currentColor" fill-opacity="0.72"/>'
    '<path d="M2.3 4.7L8 8M13.7 4.7L8 8V14.6" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/></symbol>\n'
    '  <symbol id="pl-opencode" viewBox="0 0 16 16">'
    '<rect x="2" y="2" width="12" height="12" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.35"/>'
    '<path d="M6.4 5.2H4.9V10.8H6.4M9.6 5.2H11.1V10.8H9.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></symbol>\n'
    '  <symbol id="pl-ollama" viewBox="0 0 16 16">'
    '<path d="M5.4 6V3.1C5.4 2.3 6.5 2.1 6.9 2.8L7.7 4.6H8.3L9.1 2.8C9.5 2.1 10.6 2.3 10.6 3.1V6C11.9 6.6 12.6 7.8 12.6 9.3C12.6 11.8 10.7 13.7 8 13.7C5.3 13.7 3.4 11.8 3.4 9.3C3.4 7.8 4.1 6.6 5.4 6Z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/>'
    '<circle cx="6.2" cy="8.6" r="0.8" fill="currentColor"/>'
    '<circle cx="9.8" cy="8.6" r="0.8" fill="currentColor"/>'
    '<path d="M7.2 10.6L8 11.3L8.8 10.6" fill="none" stroke="currentColor" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round"/></symbol>\n'
    '  <symbol id="pl-aider" viewBox="0 0 16 16">'
    '<rect x="1.75" y="2.5" width="12.5" height="11" rx="2.3" fill="none" stroke="currentColor" stroke-width="1.35"/>'
    '<path d="M4.6 5.8L7.3 8L4.6 10.2M8.4 10.2H11.4" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/></symbol>\n'
    '  <symbol id="pl-kimi" viewBox="0 0 16 16">'
    '<path d="M10.4 12.6A5.2 5.2 0 1 1 8.8 2.6A4.1 4.1 0 1 0 12.7 10.2A5.1 5.1 0 0 1 10.4 12.6Z" fill="currentColor"/>'
    '<path d="M11.8 2.2L12.3 4L14.1 4.5L12.3 5L11.8 6.8L11.3 5L9.5 4.5L11.3 4Z" fill="currentColor"/></symbol>\n'
    '  <symbol id="pl-custom" viewBox="0 0 16 16">'
    '<path d="M6.2 2.4V5M9.8 2.4V5M4.5 5H11.5V7.8C11.5 9.7 9.9 11.2 8 11.2C6.1 11.2 4.5 9.7 4.5 7.8V5ZM8 11.2V13.8" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/></symbol>\n'
    '</svg>\n\n<div class="wrap">'
)


# ---------------------------------------------------------------------------
# 2. Scoped .p604-* CSS (Light / Dark / Dim parity)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 604: Engine & Provider Brand Logos */"
CSS_ANCHOR = ".p603-rpanel{width:372px;background:var(--main);border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}\n</style>"
CSS_BLOCK = (
    ".p603-rpanel{width:372px;background:var(--main);border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}\n"
    f"{CSS_MARKER}\n"
    ".p604-logo{display:inline-block;flex:none;color:currentColor;vertical-align:middle}\n"
    ".p604-logo.sz-12{width:12px;height:12px}\n"
    ".p604-logo.sz-13{width:13px;height:13px}\n"
    ".p604-logo.sz-14{width:14px;height:14px}\n"
    ".p604-logo.sz-16{width:16px;height:16px}\n"
    ".p604-stage{width:1200px;box-sizing:border-box;padding:20px;gap:16px;background:var(--bg)}\n"
    ".p604-card{background:var(--main);border:1px solid var(--line2);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;min-width:0}\n"
    ".p604-card-hd{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 16px;background:var(--bg);border-bottom:1px solid var(--line);min-width:0;flex-wrap:wrap}\n"
    ".p604-card-hd b{font-size:13px;font-weight:600;color:var(--t1)}\n"
    ".p604-card-hd small{font-size:11.5px;color:var(--t3);margin-left:8px;font-weight:400}\n"
    ".p604-specs{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}\n"
    ".p604-spec-chip{height:21px;padding:0 8px;border-radius:999px;background:var(--main);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2);display:inline-flex;align-items:center;gap:4px;white-space:nowrap}\n"
    ".p604-sgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;padding:14px 16px}\n"
    ".p604-stile{border:1px solid var(--line);border-radius:10px;background:var(--bg);padding:10px 12px;display:flex;align-items:center;gap:12px;min-width:0}\n"
    ".p604-swells{display:inline-flex;align-items:center;gap:6px;flex:none}\n"
    ".p604-swell{display:inline-flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;width:36px;height:40px;border-radius:8px;background:var(--main);border:1px solid var(--line);color:var(--t1)}\n"
    ".p604-swell span{font-family:var(--mono);font-variant-ligatures:none;font-size:9.5px;line-height:1;color:var(--t4)}\n"
    ".p604-smeta{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}\n"
    ".p604-smeta-top{display:flex;align-items:center;gap:6px;min-width:0}\n"
    ".p604-smeta-top b{font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap}\n"
    ".p604-smeta-top code{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);background:var(--raise);padding:1px 5px;border-radius:4px}\n"
    ".p604-smeta small{font-size:11.5px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n"
    ".p604-contract{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;padding:10px 16px;border-top:1px solid var(--line);background:var(--bg)}\n"
    ".p604-citem{display:flex;flex-direction:column;gap:2px;min-width:0}\n"
    ".p604-citem b{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;font-weight:600;color:var(--t1)}\n"
    ".p604-citem span{font-size:11px;color:var(--t3);line-height:1.35}\n"
    ".p604-split-main{display:grid;grid-template-columns:504px minmax(0,1fr);gap:16px;align-items:stretch}\n"
    ".p604-surf-body{padding:14px 16px;display:flex;flex-direction:column;gap:12px;flex:1;min-width:0}\n"
    ".p604-mp{width:100%;max-width:480px;background:var(--main);border:1px solid var(--line2);border-radius:12px;box-shadow:0 10px 26px rgba(0,0,0,.09);overflow:hidden;display:flex;flex-direction:column;align-self:center}\n"
    ".p604-mp-search{display:flex;align-items:center;gap:8px;height:34px;margin:8px 8px 7px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t3);font-size:12.5px}\n"
    ".p604-mp-chips{display:flex;gap:5px;padding:0 8px 8px;flex-wrap:wrap}\n"
    ".p604-mp-chip{display:inline-flex;align-items:center;gap:5px;height:25px;padding:0 9px;border-radius:999px;font-size:11.5px;font-weight:500;color:var(--t2);border:1px solid var(--line2);background:var(--main);white-space:nowrap}\n"
    ".p604-mp-chip.on{background:var(--sel);color:var(--t1);border-color:var(--line2)}\n"
    ".p604-mp-list{border-top:1px solid var(--line);padding:4px 6px 8px;display:flex;flex-direction:column;gap:1px}\n"
    ".p604-mp-grp{display:flex;align-items:center;gap:6px;padding:8px 8px 4px;font-size:11.5px;font-weight:600;color:var(--t2)}\n"
    ".p604-mp-grp .st{margin-left:auto;font-size:10.5px;font-weight:500;padding:1px 7px;height:18px}\n"
    ".p604-mp-row{display:flex;align-items:center;gap:8px;min-height:38px;padding:5px 8px;border-radius:8px;color:var(--t2)}\n"
    ".p604-mp-row.on{background:var(--sel);color:var(--t1)}\n"
    ".p604-mp-row .mtx{display:flex;flex-direction:column;gap:1px;min-width:0;flex:1}\n"
    ".p604-mp-row .mtx-top{display:flex;align-items:center;gap:6px;flex-wrap:wrap}\n"
    ".p604-mp-row .mtx b{font-size:12.5px;font-weight:500;color:var(--t1)}\n"
    ".p604-mp-row .mtx small{font-size:11px;color:var(--t3)}\n"
    ".p604-via-pill{display:inline-flex;align-items:center;gap:4px;height:18px;padding:0 6px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-size:10.5px;font-weight:500;color:var(--t2);white-space:nowrap}\n"
    ".p604-comp{border:1px solid var(--line2);border-radius:12px;background:var(--bg);padding:10px 12px 9px;display:flex;flex-direction:column;gap:8px}\n"
    ".p604-comp-tx{font-size:12.5px;color:var(--t3)}\n"
    ".p604-comp-bar{display:flex;align-items:center;gap:4px;flex-wrap:nowrap}\n"
    ".p604-comp .icb{width:24px;height:24px;border-radius:6px;flex:none}\n"
    ".p604-comp .p597-tseg span{height:21px;padding:0 7px;font-size:11.5px}\n"
    ".p604-comp .send{width:26px;height:26px;flex:none}\n"
    ".p604-pick{display:inline-flex;align-items:center;gap:4px;height:24px;padding:0 7px;border-radius:7px;font-size:11.5px;font-weight:500;color:var(--t2);background:var(--main);border:1px solid var(--line);white-space:nowrap;flex:none}\n"
    ".p604-pick.on{color:var(--t1);background:var(--sel);border-color:var(--line2)}\n"
    ".p604-tbl{border:1px solid var(--line2);border-radius:11px;overflow:hidden;background:var(--main)}\n"
    ".p604-thd,.p604-trow{display:grid;grid-template-columns:minmax(136px,1.15fr) minmax(146px,1.25fr) 82px 80px 52px;align-items:center;gap:8px;padding:8px 12px}\n"
    ".p604-thd{background:var(--bg);border-bottom:1px solid var(--line);font-size:11px;font-weight:500;color:var(--t3);padding-block:7px}\n"
    ".p604-trow{border-top:1px solid var(--line);font-size:12px;color:var(--t2)}\n"
    ".p604-trow:nth-child(2){border-top:0}\n"
    ".p604-msel{display:inline-flex;align-items:center;gap:6px;height:28px;padding:0 8px;border-radius:7px;background:var(--bg);border:1px solid var(--line2);font-size:12px;font-weight:500;color:var(--t1);white-space:nowrap;min-width:0}\n"
    ".p604-msel span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;flex:1}\n"
    ".p604-proj-strip{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 12px;border-radius:10px;background:var(--bg);border:1px solid var(--line);font-size:12px;color:var(--t2);flex-wrap:wrap}\n"
    ".p604-proj-strip b{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t1)}\n"
    ".p604-narrow-badge{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;padding:2px 7px;border-radius:6px;background:var(--raise);border:1px solid var(--line);color:var(--t2)}\n"
    ".p604-s3-grid{display:grid;grid-template-columns:388px minmax(0,1fr);gap:16px;padding:16px;align-items:stretch}\n"
    ".p604-panel-wrap{border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;background:var(--main);min-width:0}\n"
    ".p604-dstrip{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 14px;border-bottom:1px solid var(--line);background:var(--bg);font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2);flex:none;min-width:0}\n"
    ".p604-dstrip-main{display:inline-flex;align-items:center;gap:6px;min-width:0;overflow:hidden}\n"
    ".p604-dstrip-main span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}\n"
    ".p604-details-col{display:flex;flex-direction:column;gap:12px;min-width:0}\n"
    ".p604-dcard{border:1px solid var(--line2);border-radius:12px;background:var(--bg);padding:12px 14px;display:flex;flex-direction:column;gap:10px;min-width:0}\n"
    ".p604-dcard-hd{display:flex;align-items:center;gap:8px;padding-bottom:8px;border-bottom:1px solid var(--line);min-width:0}\n"
    ".p604-dcard-hd b{font-size:13px;font-weight:600;color:var(--t1)}\n"
    ".p604-dkv{display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:12px;color:var(--t3);min-width:0}\n"
    ".p604-dval{display:inline-flex;align-items:center;gap:6px;color:var(--t1);font-weight:500;min-width:0;white-space:nowrap}\n"
    ".p604-s4-grid{display:grid;grid-template-columns:288px minmax(0,1fr);gap:16px;padding:16px;align-items:stretch}\n"
    ".p604-rail-box{border:1px solid var(--line2);border-radius:12px;overflow:hidden;background:var(--bg);display:flex;flex-direction:column;justify-content:space-between;min-width:0}\n"
    ".p604-rail-top{padding:12px 10px 8px;display:flex;flex-direction:column;gap:3px}\n"
    ".p604-foot-demo{padding:0 10px;height:44px;min-height:44px;border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:6px;background:var(--bg)}\n"
    ".p604-eng-pill{height:24px;padding:0 8px;border-radius:999px;background:var(--raise);border:1px solid var(--line);display:inline-flex;align-items:center;gap:5px;font-size:11.5px;font-weight:500;color:var(--t2);white-space:nowrap;flex:none}\n"
    ".p604-eng-icons{display:inline-flex;align-items:center;gap:3px;color:var(--t1)}\n"
    ".p604-eng-list{border:1px solid var(--line2);border-radius:12px;overflow:hidden;background:var(--main);display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}\n"
    ".p604-eng-row{display:flex;align-items:center;gap:10px;padding:9px 12px;border-bottom:1px solid var(--line);border-right:1px solid var(--line);min-width:0}\n"
    ".p604-eng-row:nth-child(2n){border-right:0}\n"
    ".p604-eng-row:nth-last-child(-n+2){border-bottom:0}\n"
    ".p604-eng-ic{width:28px;height:28px;border-radius:8px;background:var(--bg);border:1px solid var(--line);display:inline-grid;place-items:center;color:var(--t1);flex:none}\n"
    ".p604-eng-meta{display:flex;flex-direction:column;gap:1px;min-width:0;flex:1}\n"
    ".p604-eng-meta b{font-size:12.5px;font-weight:600;color:var(--t1)}\n"
    ".p604-eng-meta small{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n"
    ".p604-eng-act{height:24px;padding:0 9px;border-radius:6px;background:var(--raise);border:1px solid var(--line);font-size:11.5px;font-weight:500;color:var(--t1);display:inline-flex;align-items:center;flex:none}\n"
    "</style>"
)


# ---------------------------------------------------------------------------
# 3. Shared SVG Helpers
# ---------------------------------------------------------------------------

EYES_BY_ROLE = {
    "chief": '<g class="p597-eyes"><rect x="24.2" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/><rect x="35.4" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/></g>',
    "build": '<g class="p597-eyes"><rect x="23" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/><rect x="36.2" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/></g>',
    "review": '<g class="p597-eyes"><rect x="24.2" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/><rect x="35.6" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/></g>',
    "research": '<g class="p597-eyes"><rect x="23.8" y="27.2" width="4.5" height="9.6" rx="2.25" fill="#ffffff"/><rect x="35.7" y="28.6" width="4.5" height="7.6" rx="2.25" fill="#ffffff"/></g>',
}


def bot_face(role, size_cls):
    return (
        f'<svg class="p597-face {size_cls}" viewBox="0 0 64 64" aria-hidden="true">'
        f'<use href="#bot-{role}-head"/>{EYES_BY_ROLE[role]}</svg>'
    )


def provider_logo(slug, size_px=14, label=None):
    """Render <ProviderLogo /> using #pl-<slug>."""
    if label:
        a11y = f'role="img" aria-label="{label}"'
        title_html = f"<title>{label}</title>"
    else:
        a11y = 'aria-hidden="true"'
        title_html = ""
    return (
        f'<svg class="p604-logo sz-{size_px}" viewBox="0 0 16 16" {a11y}>'
        f'{title_html}<use href="#pl-{slug}"/></svg>'
    )


# ---------------------------------------------------------------------------
# 4. TOC & Section HTML (strictly ASCII + HTML entities)
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#crew-bot-faces">Crew · Orbyn Bot Face avatar system</a>'
TOC_MARKER = '<a href="#provider-brand-logos">'
TOC_LINKS = (
    '<a href="#provider-brand-logos">Components &middot; Engine &amp; Provider Brand Logos (&lt;ProviderLogo /&gt;)</a>'
    '<a href="#provider-logos-surfaces">Shell &middot; Provider Logos in Bot Session Tabs, Sidebar Footer &amp; Settings &rarr; Engines</a>'
)

SEC_ANCHOR = '<section id="crew-bot-faces">'
SEC_MARKER = '<section id="provider-brand-logos">'

SPECIMENS = [
    ("claude", "Claude", "#pl-claude", "10-ray geometric starburst"),
    ("codex", "Codex", "#pl-codex", "OpenAI hex-knot blossom"),
    ("gemini", "Gemini", "#pl-gemini", "4-point concave diamond star"),
    ("cursor", "Cursor", "#pl-cursor", "Isometric 3D prism cube"),
    ("opencode", "OpenCode", "#pl-opencode", "Framed square-code [ ]"),
    ("ollama", "Ollama", "#pl-ollama", "Minimalist geometric llama"),
    ("aider", "Aider", "#pl-aider", "Terminal prompt &gt;_ badge"),
    ("kimi", "Kimi", "#pl-kimi", "Crescent moon &amp; spark"),
    ("custom", "Custom / ACP", "#pl-custom", "Clean ACP plug fallback"),
]


def build_specimen_grid():
    tiles = []
    for slug, name, sym_id, desc in SPECIMENS:
        tiles.append(
            '<div class="p604-stile">'
            '<div class="p604-swells">'
            f'<div class="p604-swell" title="{name} 16px">{provider_logo(slug, 16, name)}<span>16px</span></div>'
            f'<div class="p604-swell" title="{name} 14px">{provider_logo(slug, 14, name)}<span>14px</span></div>'
            '</div>'
            '<div class="p604-smeta">'
            f'<div class="p604-smeta-top"><b>{name}</b><code>{sym_id}</code></div>'
            f'<small>{desc}</small>'
            '</div>'
            '</div>'
        )
    return (
        '<div class="p604-card">'
        '<div class="p604-card-hd">'
        '<div><b>Canonical &lt;ProviderLogo /&gt; Specimen Grid</b>'
        '<small>9 monochrome marks &middot; Light, Dark, and Dim adaptive via currentColor</small></div>'
        '<div class="p604-specs">'
        '<span class="p604-spec-chip">viewBox="0 0 16 16"</span>'
        '<span class="p604-spec-chip">currentColor</span>'
        '<span class="p604-spec-chip">aria-label + title</span>'
        '</div>'
        '</div>'
        '<div class="p604-sgrid">' + "".join(tiles) + '</div>'
        '<div class="p604-contract">'
        '<div class="p604-citem"><b>14px &middot; Inline pills &amp; chips</b><span>Composer trigger, filter pills, Crew Model dropdowns, metadata strips.</span></div>'
        '<div class="p604-citem"><b>16px &middot; Tables &amp; headers</b><span>Picker group headings, Settings &rarr; Engines list, Setup rows.</span></div>'
        '<div class="p604-citem"><b>13px / 12px &middot; Micro badges</b><span>Sidebar Engines pill (13px) and proxied via Ollama tag (12px).</span></div>'
        '<div class="p604-citem"><b>Accessibility contract</b><span>Icon-only: role="img" + aria-label + &lt;title&gt;. With label: aria-hidden="true".</span></div>'
        '</div>'
        '</div>'
    )


def build_surface_1():
    return (
        '<div class="p604-card">'
        '<div class="p604-card-hd">'
        '<div><b>Surface 1 &middot; Composer Model Picker</b>'
        '<small>Filter pills, provider headers &amp; proxied Ollama models</small></div>'
        '<span class="p604-narrow-badge">480px popover</span>'
        '</div>'
        '<div class="p604-surf-body">'
        '<div class="p604-mp" role="listbox" aria-label="Model picker">'
        '<div class="p604-mp-search"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg><span>Search models or providers&hellip;</span></div>'
        '<div class="p604-mp-chips" role="tablist" aria-label="Filter by provider">'
        '<span class="p604-mp-chip on" role="tab" aria-selected="true">All</span>'
        f'<span class="p604-mp-chip" role="tab" aria-selected="false">{provider_logo("claude", 14)}<span>Claude</span></span>'
        f'<span class="p604-mp-chip" role="tab" aria-selected="false">{provider_logo("codex", 14)}<span>Codex</span></span>'
        f'<span class="p604-mp-chip" role="tab" aria-selected="false">{provider_logo("gemini", 14)}<span>Gemini</span></span>'
        f'<span class="p604-mp-chip" role="tab" aria-selected="false">{provider_logo("opencode", 14)}<span>OpenCode</span></span>'
        '</div>'
        '<div class="p604-mp-list">'
        f'<div class="p604-mp-grp">{provider_logo("claude", 16)}<span>Claude</span><span class="st ok"><i class="sd"></i>Running</span></div>'
        '<div class="p604-mp-row on" role="option" aria-selected="true">'
        '<div class="mtx"><div class="mtx-top"><b>Sonnet 4.6</b></div><small>Balanced for everyday coding across the workspace.</small></div>'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>'
        '</div>'
        '<div class="p604-mp-row" role="option" aria-selected="false">'
        '<div class="mtx"><div class="mtx-top"><b>Opus 4.6</b></div><small>Deepest reasoning for architecture and multi-file edits.</small></div>'
        '</div>'
        f'<div class="p604-mp-grp">{provider_logo("codex", 16)}<span>Codex</span><span class="st ok"><i class="sd"></i>Ready</span></div>'
        '<div class="p604-mp-row" role="option" aria-selected="false">'
        '<div class="mtx"><div class="mtx-top"><b>GPT-5.4</b></div><small>Strong at long edits and autonomous test runs.</small></div>'
        '</div>'
        '<div class="p604-mp-row" role="option" aria-selected="false">'
        '<div class="mtx">'
        f'<div class="mtx-top"><b>qwen3:0.6b</b><span class="p604-via-pill">{provider_logo("ollama", 12)}<span>via Ollama</span></span></div>'
        '<small>Local Ollama model proxied cleanly through Codex.</small>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
        '<div class="p604-comp">'
        '<div class="p604-comp-tx">Ask anything, or @ a bot&hellip;</div>'
        '<div class="p604-comp-bar">'
        '<span class="icb" aria-label="Attach"><svg class="ic sm" aria-hidden="true"><use href="#i-clip"/></svg></span>'
        '<div class="p597-tseg" role="tablist" aria-label="Reply scope"><span class="on" role="tab" aria-selected="true">Team</span><span role="tab" aria-selected="false">Solo</span></div>'
        f'<span class="p604-pick on">{provider_logo("claude", 14)}<span>Sonnet 4.6</span><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
        '<span class="p604-pick"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg><span>Medium</span></span>'
        '<span class="p604-pick"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg><span>Full access</span></span>'
        '<span class="send" style="margin-left:auto" aria-label="Send"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )


def build_surface_2():
    rows = [
        ("chief", "Chief of Staff", "claude", "Sonnet 4.6", "Medium", '<span class="p598-muted">Read-only</span>', True),
        ("build", "Builder", "codex", "GPT-5.4", "High", '<span class="tgl on" role="switch" aria-checked="true" aria-label="Isolate Builder"></span>', True),
        ("review", "Reviewer", "claude", "Opus 4.6", "High", '<span class="tgl on" role="switch" aria-checked="true" aria-label="Isolate Reviewer"></span>', True),
        ("research", "Researcher", "opencode", "Gemini 2.5", "Medium", '<span class="tgl" role="switch" aria-checked="false" aria-label="Isolate Researcher"></span>', True),
    ]
    row_html = []
    for role, rname, logo_slug, model, effort, iso_cell, enabled in rows:
        tgl_cls = "tgl on" if enabled else "tgl"
        row_html.append(
            '<div class="p604-trow">'
            f'<div class="p598-rwho"><div class="p597-halo {role} sz-28">{bot_face(role, "sz-24")}</div>'
            f'<span class="p598-rname"><i class="p597-sdot {role}" aria-hidden="true"></i><span>{rname}</span></span></div>'
            f'<span class="p604-msel">{provider_logo(logo_slug, 14)}<span>{model}</span><svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
            f'<span class="p597-sel">{effort}<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
            f'<div>{iso_cell}</div>'
            f'<div><span class="{tgl_cls}" role="switch" aria-checked="true" aria-label="Enable {rname}"></span></div>'
            '</div>'
        )
    return (
        '<div class="p604-card">'
        '<div class="p604-card-hd">'
        '<div><b>Surface 2 &middot; Settings &rarr; Crew &amp; Project Crew Setup</b>'
        '<small>Compact [Logo] Model cells replace verbose Provider column</small></div>'
        '<span class="p604-narrow-badge">5 cols &middot; &lt;= 1024px safe</span>'
        '</div>'
        '<div class="p604-surf-body">'
        '<div class="p604-proj-strip">'
        '<div><b>Settings &rarr; Crew</b> &middot; Default team template</div>'
        '<span class="p598-scope-badge">5 columns fit without horizontal scroll</span>'
        '</div>'
        '<div class="p604-tbl">'
        '<div class="p604-thd"><span>Role</span><span>Model</span><span>Effort</span><span>Isolated</span><span>Enabled</span></div>'
        + "".join(row_html) +
        '</div>'
        '<div class="p604-proj-strip" style="margin-top:auto">'
        '<div style="display:flex;flex-direction:column;gap:2px">'
        '<div><b>orbyn-engineering</b> &middot; Project Crew Setup override</div>'
        '<span style="font-size:11.5px;color:var(--t3)">Collapsing the standalone Provider column into <code>[&lt;ProviderLogo /&gt; 14px] Model</code> frees 112px so <code>Role</code>, <code>Model</code>, <code>Effort</code>, <code>Isolated</code>, and <code>Enabled</code> fit cleanly at <code>1024px</code> narrow widths.</span>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )


SEC_PROVIDER_BRAND_LOGOS = (
    '<section id="provider-brand-logos">'
    '<h2>Components &middot; Engine &amp; Provider Brand Logos (&lt;ProviderLogo /&gt;) <span class="sbb-label">Planned</span></h2>'
    '<p>T3-Code-style monochrome/adaptive SVG <code>&lt;ProviderLogo /&gt;</code> system (<code>viewBox="0 0 16 16"</code>, '
    '<code>currentColor</code> across Light, Dark, and Dim) optically balanced at <code>14px</code> for inline pills/chips '
    'and <code>16px</code> for tables and group headers. Spec covers all 9 canonical symbols, the Composer Model Picker '
    '(including proxied Ollama models under Codex with <code>12px via Ollama</code>), and the 5-column '
    '<code>Settings &rarr; Crew</code> &amp; Project Crew Setup table fitting cleanly at <code>1024px</code> narrow widths.</p>'
    '<div class="stage"><div class="app p582-stage p604-stage">'
    + build_specimen_grid() +
    '<div class="p604-split-main">'
    + build_surface_1()
    + build_surface_2() +
    '</div>'
    '</div></div>'
    '</section>'
)


def build_surface_3():
    panel_host = (
        '<div class="p604-panel-wrap">'
        '<div class="p601-rtabs" role="tablist" aria-label="Panel tabs">'
        '<span class="p601-rtab on" role="tab" tabindex="0" aria-selected="true">'
        + bot_face("build", "sz-14") +
        '<span>Builder</span>'
        '<span class="x" role="button" aria-label="Close Builder"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
        '</span>'
        '<span class="p601-rtab" role="tab" tabindex="-1" aria-selected="false">'
        + bot_face("review", "sz-14") +
        '<span>Reviewer</span>'
        '</span>'
        '<span class="p601-rtab" role="tab" tabindex="-1" aria-selected="false"><span>Changes</span></span>'
        '<span class="p601-rctrls">'
        '<span class="icb" role="button" aria-label="Open tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
        '<span class="p601-rsep" aria-hidden="true"></span>'
        '<span class="icb" role="button" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
        '<span class="icb" role="button" aria-label="Maximize panel"><svg class="ic sm" aria-hidden="true"><use href="#i-max"/></svg></span>'
        '<span class="icb" role="button" aria-label="Close panel"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
        '</span>'
        '</div>'
        '<div class="p601-subhd">'
        '<div class="p600-dhd-main">'
        '<div class="p597-halo build sz-28 p597-anim-working">' + bot_face("build", "sz-24") + '</div>'
        '<b>Builder</b>'
        '<span class="p597-fpill"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
        '</div>'
        '<div class="p600-dhd-acts">'
        '<span class="icb on" style="width:26px;height:26px" role="button" aria-label="Info" title="Info"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg></span>'
        '<span class="icb" style="width:26px;height:26px" role="button" aria-label="View diff" title="View diff"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg></span>'
        '<span class="icb" style="width:26px;height:26px;color:var(--red)" role="button" aria-label="Stop" title="Stop"><svg class="ic sm" aria-hidden="true"><use href="#i-stop"/></svg></span>'
        '</div>'
        '</div>'
        '<div class="p604-dstrip" role="button" aria-expanded="false" aria-label="Session metadata">'
        f'<span class="p604-dstrip-main">{provider_logo("codex", 14)}<span>GPT-5.4 &middot; Isolated worktree</span></span>'
        '<svg class="ic sm" style="width:12px;height:12px;color:var(--t4);flex:none" aria-hidden="true"><use href="#i-right"/></svg>'
        '</div>'
        '<div class="p600-dbody" style="padding:10px 14px;gap:8px">'
        '<div class="p600-chat-user">'
        '<span class="p600-chat-role">You</span>'
        '<div class="p600-chat-txt">Wire ProviderLogo into PanelHost and verify Light/Dark/Dim contrast.</div>'
        '</div>'
        '<div class="p600-tc"><svg class="ic sm t3" aria-hidden="true"><use href="#i-edit"/></svg><code>Edit PanelHost.tsx (+14 -3)</code></div>'
        '<div class="p600-tc"><span class="p597-spin-sm" aria-hidden="true"></span><code>Run npm test -- ProviderLogo</code></div>'
        '</div>'
        '<div class="p600-dcomp">'
        '<div class="p600-dcomp-inp">Message Builder&hellip;</div>'
        '<span class="p600-dcomp-send" role="button" aria-label="Send message to Builder"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg></span>'
        '</div>'
        '</div>'
    )

    details_cards = (
        '<div class="p604-details-col">'
        '<div class="p604-dcard">'
        '<div class="p604-dcard-hd">'
        '<div class="p597-halo chief sz-28">' + bot_face("chief", "sz-24") + '</div>'
        '<div><b>Details &middot; Chief of Staff</b></div>'
        '<span class="p597-fpill" style="margin-left:auto"><i class="p597-sdot chief" aria-hidden="true"></i>Planning</span>'
        '</div>'
        '<div class="p604-dkv"><span>Engine &amp; Model</span>'
        f'<span class="p604-dval">{provider_logo("claude", 14)}<span>Sonnet 4.6 &middot; Claude SDK</span></span></div>'
        '<div class="p604-dkv"><span>Reasoning effort</span><span class="p604-dval">Medium</span></div>'
        '<div class="p604-dkv"><span>Worktree</span><span class="p604-dval" style="font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px">main (Read-only)</span></div>'
        '<div class="p604-dkv"><span>Context &amp; tokens</span><span class="p604-dval" style="font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px">18.4k / 200k</span></div>'
        '</div>'
        '<div class="p604-dcard">'
        '<div class="p604-dcard-hd">'
        '<div class="p597-halo build sz-28">' + bot_face("build", "sz-24") + '</div>'
        '<div><b>Details &middot; Builder (Expanded)</b></div>'
        '<span class="p597-fpill" style="margin-left:auto"><i class="p597-sdot build" aria-hidden="true"></i>Building app</span>'
        '</div>'
        '<div class="p604-dkv"><span>Engine &amp; Model</span>'
        f'<span class="p604-dval">{provider_logo("codex", 14)}<span>GPT-5.4 &middot; Codex</span></span></div>'
        '<div class="p604-dkv"><span>Worktree</span><span class="p604-dval" style="font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px">wt/provider-logos (Isolated)</span></div>'
        '<div class="p604-dkv"><span>Review &amp; Research</span>'
        f'<span class="p604-dval">{provider_logo("claude", 14)}<span>Opus 4.6</span><span style="color:var(--t3)">&middot;</span>{provider_logo("opencode", 14)}<span>Gemini 2.5</span></span></div>'
        '</div>'
        '</div>'
    )

    return (
        '<div class="p604-card">'
        '<div class="p604-card-hd">'
        '<div><b>Surface 3 &middot; Right-panel PanelHost Bot Session Header &amp; Details Panel</b>'
        '<small>44px flush sub-header, 1-line mono metadata strip &amp; Details engine attribution</small></div>'
        '<span class="p604-narrow-badge">14px inline &middot; BotFace + ProviderLogo</span>'
        '</div>'
        '<div class="p604-s3-grid">' + panel_host + details_cards + '</div>'
        '</div>'
    )


def build_surface_4():
    rail_box = (
        '<div class="p604-rail-box">'
        '<div class="p604-rail-top">'
        '<div class="p603-sproj" style="margin-top:0">'
        '<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg>'
        '<span class="p603-pdot" style="background:var(--c1)" aria-hidden="true"></span>'
        '<span class="nm">orbyn-engineering</span>'
        '</div>'
        '<div class="p598-th-row on">'
        '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-down"/></svg>'
        + bot_face("chief", "sz-16") +
        '<span class="nm">Provider brand logos</span>'
        '<span class="p582-dot ink" title="Running"></span>'
        '</div>'
        '<div class="p598-nbots">'
        '<div class="p598-nbot p597-anim-working">' + bot_face("build", "sz-16") + '<span class="nm">Builder</span><span class="p598-nbot-pill">Building</span></div>'
        '<div class="p598-nbot p597-anim-idle">' + bot_face("review", "sz-16") + '<span class="nm">Reviewer</span><span class="p598-nbot-pill muted">Queued</span></div>'
        '</div>'
        '<div class="p604-proj-strip" style="margin-top:10px;padding:8px 10px">'
        '<div style="display:flex;flex-direction:column;gap:3px">'
        '<b style="font-family:var(--sans);font-size:11.5px">44px Bottom Rail Spec</b>'
        '<span style="font-size:11px;color:var(--t3)">Single-row footer pairs <code>Settings</code> left with compact active engine marks (<code>13px</code>) + count right.</span>'
        '</div>'
        '</div>'
        '<div style="padding:8px 2px 0;display:flex;align-items:center;justify-content:space-between;gap:8px">'
        '<span style="font-size:11px;color:var(--t3)">3-engine state</span>'
        f'<div class="p604-eng-pill"><i class="p603-eng-dot" aria-hidden="true"></i><span class="p604-eng-icons">{provider_logo("claude", 13)}{provider_logo("codex", 13)}{provider_logo("gemini", 13)}</span><span>Engines</span><span class="p603-eng-cnt">3</span></div>'
        '</div>'
        '</div>'
        '<div class="p604-foot-demo">'
        '<div class="p603-foot-set" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg><span>Settings</span></div>'
        f'<div class="p604-eng-pill" role="button" title="Claude, Codex active"><i class="p603-eng-dot" aria-hidden="true"></i><span class="p604-eng-icons">{provider_logo("claude", 13)}{provider_logo("codex", 13)}</span><span>Engines</span><span class="p603-eng-cnt">2</span></div>'
        '</div>'
        '</div>'
    )

    engines = [
        ("claude", "Claude", "Claude Agent SDK &middot; v2.1.4", "Running", "ok", "Configure"),
        ("codex", "Codex", "OpenAI Codex CLI &middot; v0.42.0", "Ready", "ok", "Configure"),
        ("gemini", "Gemini", "Gemini CLI &middot; v0.9.1", "Ready", "ok", "Configure"),
        ("cursor", "Cursor", "Cursor Agent &middot; cursor-agent", "Ready", "ok", "Configure"),
        ("opencode", "OpenCode", "opencode 1.2.8 + Ollama proxy", "Ready", "ok", "Configure"),
        ("ollama", "Ollama", "127.0.0.1:11434 &middot; local", "4 models", "ok", "Configure"),
        ("aider", "Aider", "ACP &middot; aider 0.84.0", "Ready", "ok", "Configure"),
        ("kimi", "Kimi", "ACP &middot; kimi-cli", "Not signed in", "warn", "Sign in"),
    ]
    eng_rows = []
    for slug, name, sub, status, st_cls, act in engines:
        dot = '<i class="sd"></i>' if st_cls == "ok" else ""
        eng_rows.append(
            '<div class="p604-eng-row">'
            f'<div class="p604-eng-ic">{provider_logo(slug, 16, name)}</div>'
            f'<div class="p604-eng-meta"><b>{name}</b><small>{sub}</small></div>'
            f'<span class="st {st_cls}">{dot}{status}</span>'
            f'<span class="p604-eng-act" role="button">{act}</span>'
            '</div>'
        )

    return (
        '<div class="p604-card">'
        '<div class="p604-card-hd">'
        '<div><b>Surface 4 &middot; Sidebar Footer Engines Pill &amp; Settings &rarr; Engines</b>'
        '<small>Replaces generic C / G / A / K letter circles with canonical 16px &lt;ProviderLogo /&gt; marks</small></div>'
        '<span class="p604-narrow-badge">+ Add provider</span>'
        '</div>'
        '<div class="p604-s4-grid">'
        + rail_box +
        '<div class="p604-eng-list">' + "".join(eng_rows) + '</div>'
        '</div>'
        '</div>'
    )


SEC_PROVIDER_LOGOS_SURFACES = (
    '<section id="provider-logos-surfaces">'
    '<h2>Shell &middot; Provider Logos in Bot Session Tabs, Sidebar Footer &amp; Settings &rarr; Engines <span class="sbb-label">Planned</span></h2>'
    '<p>Cross-shell placement of <code>&lt;ProviderLogo /&gt;</code> in Orbyn Engineering: right-panel <code>PanelHost</code> '
    'bot session header (<code>&lt;BotFace 14px&gt; Builder &times;</code> tab, flush <code>44px</code> sub-header, '
    '1-line mono metadata strip <code>[#pl-codex 14px] GPT-5.4 &middot; Isolated worktree</code>, and side-by-side '
    '<code>Details</code> card with <code>[#pl-claude 14px] Sonnet 4.6 &middot; Claude SDK</code>), plus the single-row '
    '<code>44px</code> sidebar footer rail (<code>Settings</code> left, <code>&#9679; [#pl-claude 13px][#pl-codex 13px] Engines 2</code> right) '
    'and <code>Settings &rarr; Engines</code> replacing generic letter circles with canonical <code>16px</code> marks.</p>'
    '<div class="stage"><div class="app p582-stage p604-stage">'
    + build_surface_3()
    + build_surface_4() +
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

    if DEFS_MARKER in src:
        assert src.count(DEFS_MARKER) == 1, ("duplicate defs marker", DEFS_MARKER)
    else:
        assert src.count(DEFS_ANCHOR) == 1, ("defs anchor mismatch", src.count(DEFS_ANCHOR))
        src = src.replace(DEFS_ANCHOR, DEFS_BLOCK, 1)
        changes += 1

    toc_m = TOC_RE.search(src)
    assert toc_m, 'missing <nav class="toc">'
    toc_open, toc_body, toc_close = toc_m.groups()
    new_toc_body, c = insert_before_if_missing(toc_body, TOC_MARKER, TOC_ANCHOR, TOC_LINKS)
    if c:
        src = src[: toc_m.start()] + toc_open + new_toc_body + toc_close + src[toc_m.end() :]
        changes += c

    src, c = insert_before_if_missing(
        src,
        SEC_MARKER,
        SEC_ANCHOR,
        SEC_PROVIDER_BRAND_LOGOS + SEC_PROVIDER_LOGOS_SURFACES,
    )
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
            "orbyn-sidebar-redesign",
            "provider-brand-logos",
            "provider-logos-surfaces",
            "crew-bot-faces",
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
