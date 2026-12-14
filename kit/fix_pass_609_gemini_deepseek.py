#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 609: First-Class Gemini CLI & DeepSeek Harness (dsh) in artifacts/engineer-designs.html.

Updates:
1. Inserts canonical monochrome `#pl-deepseek` SVG whale <symbol> inside <svg class="defs">
   right after `#pl-kimi` (before `#pl-custom`).
2. Updates `#provider-brand-logos` Specimen Grid from 9 to 10 canonical marks (adds `DeepSeek`
   `#pl-deepseek`, `dsh · ACP · Preview` right after `Kimi` before `Custom / ACP`, and switches
   `.p604-sgrid` to a symmetric 2x5 layout).
3. Adds a new `Planned` companion frame `#provider-gemini-deepseek` right after
   `#provider-logos-surfaces` (with matching TOC link and scoped `.p609-*` CSS across Light,
   Dark, and Dim):
   - Left column (`Settings -> Providers`): Gemini CLI (`#pl-gemini`, `Ready`, toggle On,
     install/sign-in hint card) and DeepSeek (`#pl-deepseek`, `Preview`, `Not installed`,
     `Install`, `npm i -g @deepseek-ai/dsh`, dynamic `DSH_PERMISSION_MODE` + zero-key note).
   - Right column (`Composer Model Picker` & `Settings -> Crew`): Gemini (`Gemini 2.5 Pro`,
     `Gemini 2.5 Flash`) & DeepSeek (`Preview`, `DeepSeek Reasoner`, `DeepSeek Chat` with
     `reasoning_effort` tag), plus `Researcher` (`Gemini 2.5 Pro`, `Default`) and `Reviewer`
     (`DeepSeek Reasoner`, `High`).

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


def rep_once(src, old, new):
    if new in src and old not in src:
        return src, 0
    assert src.count(old) == 1, ("mismatch", old[:120], src.count(old))
    return src.replace(old, new, 1), 1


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
# 1. Canonical #pl-deepseek SVG Symbol
# ---------------------------------------------------------------------------

KIMI_SYMBOL = (
    '  <symbol id="pl-kimi" viewBox="0 0 16 16">'
    '<path d="M10.4 12.6A5.2 5.2 0 1 1 8.8 2.6A4.1 4.1 0 1 0 12.7 10.2A5.1 5.1 0 0 1 10.4 12.6Z" fill="currentColor"/>'
    '<path d="M11.8 2.2L12.3 4L14.1 4.5L12.3 5L11.8 6.8L11.3 5L9.5 4.5L11.3 4Z" fill="currentColor"/></symbol>\n'
)

DEEPSEEK_MARKER = '<symbol id="pl-deepseek"'
DEEPSEEK_SYMBOL = (
    '  <symbol id="pl-deepseek" viewBox="0 0 16 16">'
    '<path d="M1.7 10.2C1.7 6.8 3.6 5.4 6.2 5.4C8.1 5.4 9.2 7.0 10.6 8.0C11.2 8.5 11.8 8.1 12.0 7.1C11.2 6.0 11.4 4.5 12.7 4.4C13.3 5.2 13.3 6.0 13.1 6.6C14.0 6.8 14.3 7.7 14.1 8.7C13.5 8.6 13.0 8.3 12.6 7.9C12.0 11.1 9.6 13.5 6.0 13.5C3.2 13.5 1.7 12.1 1.7 10.2Z" '
    'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M5.2 3.8C5.0 2.8 4.3 2.3 3.5 2.4M6.3 3.8C6.5 2.8 7.2 2.3 8.0 2.4" '
    'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="4.2" cy="8.9" r="0.75" fill="currentColor"/></symbol>\n'
)


# ---------------------------------------------------------------------------
# 2. Specimen Grid (9 -> 10 marks, symmetric 2x5 grid)
# ---------------------------------------------------------------------------

SGRID_OLD = ".p604-sgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;padding:14px 16px}"
SGRID_NEW = ".p604-sgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;padding:14px 16px}"

SPEC_DESC_OLD = "Spec covers all 9 canonical symbols,"
SPEC_DESC_NEW = "Spec covers all 10 canonical symbols,"

SPEC_HD_OLD = "<small>9 monochrome marks &middot; Light, Dark, and Dim adaptive via currentColor</small>"
SPEC_HD_NEW = "<small>10 canonical marks &middot; Light, Dark, and Dim adaptive via currentColor</small>"

CUSTOM_TILE_ANCHOR = (
    '<div class="p604-stile"><div class="p604-swells">'
    '<div class="p604-swell" title="Custom / ACP 16px">'
)
DEEPSEEK_TILE_MARKER = '<div class="p604-smeta-top"><b>DeepSeek</b><code>#pl-deepseek</code></div>'
DEEPSEEK_TILE = (
    '<div class="p604-stile">'
    '<div class="p604-swells">'
    '<div class="p604-swell" title="DeepSeek 16px"><svg class="p604-logo sz-16" viewBox="0 0 16 16" role="img" aria-label="DeepSeek"><title>DeepSeek</title><use href="#pl-deepseek"/></svg><span>16px</span></div>'
    '<div class="p604-swell" title="DeepSeek 14px"><svg class="p604-logo sz-14" viewBox="0 0 16 16" role="img" aria-label="DeepSeek"><title>DeepSeek</title><use href="#pl-deepseek"/></svg><span>14px</span></div>'
    '</div>'
    '<div class="p604-smeta">'
    '<div class="p604-smeta-top"><b>DeepSeek</b><code>#pl-deepseek</code></div>'
    '<small>dsh &middot; ACP &middot; Preview</small>'
    '</div>'
    '</div>'
)


# ---------------------------------------------------------------------------
# 3. Scoped .p609-* CSS (Light / Dark / Dim parity)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 609: First-Class Gemini CLI & DeepSeek Harness (dsh) */"
CSS_ANCHOR = '@media (prefers-reduced-motion:reduce){.e2 .e2-replay{transition:none}.e2 *,.e2 *::before{animation:none!important}}\n</style>'
CSS_BLOCK = (
    '@media (prefers-reduced-motion:reduce){.e2 .e2-replay{transition:none}.e2 *,.e2 *::before{animation:none!important}}\n'
    f'{CSS_MARKER}\n'
    '.app{--p609-prev-bd:rgba(29,78,216,.22)}\n'
    '.app[data-th="dark"],.app[data-th="dim"]{--p609-prev-bd:rgba(96,165,250,.28)}\n'
    '.p609-stage{width:1200px;box-sizing:border-box;padding:20px;gap:16px;background:var(--bg)}\n'
    '.p609-grid{display:grid;grid-template-columns:minmax(0,1.04fr) minmax(0,.96fr);gap:16px;align-items:stretch}\n'
    '.p609-col{display:flex;flex-direction:column;gap:16px;min-width:0}\n'
    '.p609-card{background:var(--main);border:1px solid var(--line2);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;min-width:0}\n'
    '.p609-col>.p609-card:last-child{flex:1}\n'
    '.p609-card-hd{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 16px;background:var(--bg);border-bottom:1px solid var(--line);min-width:0;flex-wrap:wrap}\n'
    '.p609-card-hd b{font-size:13px;font-weight:600;color:var(--t1)}\n'
    '.p609-card-hd small{font-size:11.5px;color:var(--t3);margin-left:8px;font-weight:400}\n'
    '.p609-body{padding:14px 16px;display:flex;flex-direction:column;gap:12px;flex:1;min-width:0}\n'
    '.p609-prov{border:1px solid var(--line2);border-radius:12px;background:var(--bg);padding:12px 14px;display:flex;flex-direction:column;gap:10px;min-width:0}\n'
    '.p609-prov-top{display:flex;align-items:center;gap:10px;min-width:0}\n'
    '.p609-prov-ic{width:32px;height:32px;border-radius:9px;background:var(--main);border:1px solid var(--line2);display:inline-grid;place-items:center;color:var(--t1);flex:none}\n'
    '.p609-prov-meta{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}\n'
    '.p609-prov-name{display:flex;align-items:center;gap:7px;min-width:0}\n'
    '.p609-prov-name b{font-size:13px;font-weight:600;color:var(--t1);white-space:nowrap}\n'
    '.p609-prov-sub{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
    '.p609-prov-acts{display:inline-flex;align-items:center;gap:8px;flex:none}\n'
    '.p609-preview-pill{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 7px;border-radius:999px;background:var(--blue-bg);color:var(--blue);box-shadow:inset 0 0 0 1px var(--p609-prev-bd);font-size:11px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p609-muted-pill{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 8px;border-radius:999px;background:var(--raise);border:1px solid var(--line);color:var(--t3);font-size:11.5px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p609-btn{display:inline-flex;align-items:center;justify-content:center;height:26px;padding:0 10px;border-radius:7px;background:var(--main);border:1px solid var(--line2);color:var(--t1);font-size:11.5px;font-weight:500;white-space:nowrap;flex:none}\n'
    '.p609-hint{border:1px solid var(--line);border-radius:10px;background:var(--main);padding:10px 12px;display:flex;flex-direction:column;gap:7px;min-width:0}\n'
    '.p609-cmd-row{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:11.5px;color:var(--t3)}\n'
    '.p609-cmd{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t1);background:var(--raise);border:1px solid var(--line);padding:2px 7px;border-radius:6px;white-space:nowrap}\n'
    '.p609-note-row{display:flex;align-items:center;gap:7px;font-size:11.5px;color:var(--t2);line-height:1.4;min-width:0}\n'
    '.p609-note-row svg{flex:none;color:var(--t3)}\n'
    '.p609-note-row code{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t1);background:var(--raise);padding:1px 5px;border-radius:4px}\n'
    '.p609-foot-note{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 12px;border-radius:10px;background:var(--bg);border:1px solid var(--line);font-size:11.5px;color:var(--t3);flex-wrap:wrap}\n'
    '.p609-foot-note b{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t1)}\n'
    '.p609-mp{border:1px solid var(--line2);border-radius:11px;background:var(--main);overflow:hidden;display:flex;flex-direction:column}\n'
    '.p609-mp-chips{display:flex;gap:6px;padding:9px 10px;background:var(--bg);border-bottom:1px solid var(--line);flex-wrap:wrap}\n'
    '.p609-mp-list{padding:5px 7px 8px;display:flex;flex-direction:column;gap:2px}\n'
    '.p609-tag{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2);background:var(--raise);border:1px solid var(--line);padding:1px 6px;border-radius:5px;white-space:nowrap}\n'
    '.p609-crew-tbl{border:1px solid var(--line2);border-radius:11px;overflow:hidden;background:var(--main)}\n'
    '.p609-crew-hd,.p609-crew-row{display:grid;grid-template-columns:138px minmax(176px,1fr) 86px 52px;align-items:center;gap:10px;padding:9px 12px}\n'
    '.p609-crew-hd{background:var(--bg);border-bottom:1px solid var(--line);font-size:11px;font-weight:500;color:var(--t3);padding-block:7px}\n'
    '.p609-crew-row{border-top:1px solid var(--line);font-size:12px;color:var(--t2)}\n'
    '.p609-crew-row:nth-child(2){border-top:0}\n'
    '</style>'
)


# ---------------------------------------------------------------------------
# 4. Shared Helpers
# ---------------------------------------------------------------------------

EYES_BY_ROLE = {
    "review": '<g class="p597-eyes"><rect x="24.2" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/><rect x="35.6" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/></g>',
    "research": '<g class="p597-eyes"><rect x="23.8" y="27.2" width="4.5" height="9.6" rx="2.25" fill="#ffffff"/><rect x="35.7" y="28.6" width="4.5" height="7.6" rx="2.25" fill="#ffffff"/></g>',
}


def bot_face(role, size_cls):
    return (
        f'<svg class="p597-face {size_cls}" viewBox="0 0 64 64" aria-hidden="true">'
        f'<use href="#bot-{role}-head"/>{EYES_BY_ROLE[role]}</svg>'
    )


def provider_logo(slug, size_px=14, label=None):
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
# 5. TOC & New Section #provider-gemini-deepseek
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#provider-logos-surfaces">Shell &middot; Provider Logos in Bot Session Tabs, Sidebar Footer &amp; Settings &rarr; Engines</a>'
TOC_MARKER = '<a href="#provider-gemini-deepseek">'
TOC_LINK = '<a href="#provider-gemini-deepseek">Providers &middot; First-Class Gemini CLI &amp; DeepSeek Harness (dsh)</a>'

SEC_ANCHOR = '<section id="sem-changes-panel">'
SEC_MARKER = '<section id="provider-gemini-deepseek">'


def build_left_column():
    gemini_card = (
        '<div class="p609-prov">'
        '<div class="p609-prov-top">'
        f'<div class="p609-prov-ic">{provider_logo("gemini", 16, "Gemini CLI")}</div>'
        '<div class="p609-prov-meta">'
        '<div class="p609-prov-name"><b>Gemini CLI</b></div>'
        '<span class="p609-prov-sub">via ACP &middot; @google/gemini-cli</span>'
        '</div>'
        '<div class="p609-prov-acts">'
        '<span class="st ok"><svg class="ic sm" style="width:11px;height:11px" aria-hidden="true"><use href="#i-check2"/></svg><span>Ready</span></span>'
        '<span class="tgl on" role="switch" aria-checked="true" aria-label="Enable Gemini CLI"></span>'
        '</div>'
        '</div>'
        '<div class="p609-hint">'
        '<div class="p609-cmd-row">'
        '<code class="p609-cmd">npm i -g @google/gemini-cli</code>'
        '<span>&middot;</span>'
        '<code class="p609-cmd">brew install gemini-cli</code>'
        '</div>'
        '<div class="p609-note-row">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>'
        '<span>Sign in via <code>gemini</code> CLI &mdash; Orbyn never stores Google keys</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    deepseek_card = (
        '<div class="p609-prov">'
        '<div class="p609-prov-top">'
        f'<div class="p609-prov-ic">{provider_logo("deepseek", 16, "DeepSeek")}</div>'
        '<div class="p609-prov-meta">'
        '<div class="p609-prov-name"><b>DeepSeek</b><span class="p609-preview-pill">Preview</span></div>'
        '<span class="p609-prov-sub">via ACP &middot; @deepseek-ai/dsh</span>'
        '</div>'
        '<div class="p609-prov-acts">'
        '<span class="p609-muted-pill">Not installed</span>'
        '<span class="p609-btn" role="button">Install</span>'
        '<span class="tgl" role="switch" aria-checked="false" aria-label="Enable DeepSeek"></span>'
        '</div>'
        '</div>'
        '<div class="p609-hint">'
        '<div class="p609-cmd-row">'
        '<code class="p609-cmd">npm i -g @deepseek-ai/dsh</code>'
        '<span>&middot;</span>'
        '<code class="p609-cmd">dsh --profile acp</code>'
        '</div>'
        '<div class="p609-note-row">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>'
        '<span>Dynamic <code>DSH_PERMISSION_MODE</code> per run &middot; zero keys stored in Orbyn</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    return (
        '<div class="p609-col">'
        '<div class="p609-card">'
        '<div class="p609-card-hd">'
        '<div><b>Settings &rarr; Providers</b>'
        '<small>First-class ACP engines &amp; setup hints</small></div>'
        '<span class="p604-narrow-badge">Zero-key ACP v1</span>'
        '</div>'
        '<div class="p609-body">'
        + gemini_card
        + deepseek_card
        + '<div class="p609-foot-note">'
        '<b>Hard Rule 1</b>'
        '<span>Credentials stay inside user-owned CLI configs; ambient keys are stripped on spawn.</span>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )


def build_right_column():
    picker_card = (
        '<div class="p609-card">'
        '<div class="p609-card-hd">'
        '<div><b>Composer Model Picker</b>'
        '<small>Gemini &amp; DeepSeek groups</small></div>'
        '<span class="p604-narrow-badge">session/set_config_option</span>'
        '</div>'
        '<div class="p609-body">'
        '<div class="p609-mp" role="listbox" aria-label="Model picker excerpt">'
        '<div class="p609-mp-chips" role="tablist" aria-label="Filter by provider">'
        '<span class="p604-mp-chip" role="tab" aria-selected="false">All</span>'
        f'<span class="p604-mp-chip" role="tab" aria-selected="false">{provider_logo("claude", 14)}<span>Claude</span></span>'
        f'<span class="p604-mp-chip on" role="tab" aria-selected="true">{provider_logo("gemini", 14)}<span>Gemini</span></span>'
        f'<span class="p604-mp-chip" role="tab" aria-selected="false">{provider_logo("deepseek", 14)}<span>DeepSeek</span></span>'
        '</div>'
        '<div class="p609-mp-list">'
        f'<div class="p604-mp-grp">{provider_logo("gemini", 16)}<span>Gemini</span><span class="st ok"><i class="sd"></i>Ready</span></div>'
        '<div class="p604-mp-row on" role="option" aria-selected="true">'
        '<div class="mtx"><div class="mtx-top"><b>Gemini 2.5 Pro</b></div><small>Deep reasoning and multimodal codebase analysis.</small></div>'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>'
        '</div>'
        '<div class="p604-mp-row" role="option" aria-selected="false">'
        '<div class="mtx"><div class="mtx-top"><b>Gemini 2.5 Flash</b></div><small>Fast, low-latency edits and quick verification runs.</small></div>'
        '</div>'
        f'<div class="p604-mp-grp">{provider_logo("deepseek", 16)}<span>DeepSeek</span><span class="p609-preview-pill">Preview</span><span class="p609-muted-pill" style="margin-left:auto">Not installed</span></div>'
        '<div class="p604-mp-row" role="option" aria-selected="false">'
        '<div class="mtx"><div class="mtx-top"><b>DeepSeek Reasoner</b><span class="p609-tag">reasoning_effort</span></div><small>Multi-step reasoning configured via dsh ACP options.</small></div>'
        '</div>'
        '<div class="p604-mp-row" role="option" aria-selected="false">'
        '<div class="mtx"><div class="mtx-top"><b>DeepSeek Chat</b><span class="p609-tag">reasoning_effort</span></div><small>Everyday coding with native Crew MCP tool attachment.</small></div>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )

    crew_rows = [
        ("research", "Researcher", "gemini", "Gemini 2.5 Pro", "Default"),
        ("review", "Reviewer", "deepseek", "DeepSeek Reasoner", "High"),
    ]
    row_html = []
    for role, rname, slug, model, effort in crew_rows:
        row_html.append(
            '<div class="p609-crew-row">'
            f'<div class="p598-rwho"><div class="p597-halo {role} sz-28">{bot_face(role, "sz-24")}</div>'
            f'<span class="p598-rname"><i class="p597-sdot {role}" aria-hidden="true"></i><span>{rname}</span></span></div>'
            f'<span class="p604-msel">{provider_logo(slug, 14)}<span>{model}</span><svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
            f'<span class="p597-sel">{effort}<svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg></span>'
            f'<div><span class="tgl on" role="switch" aria-checked="true" aria-label="Enable {rname}"></span></div>'
            '</div>'
        )

    crew_card = (
        '<div class="p609-card">'
        '<div class="p609-card-hd">'
        '<div><b>Settings &rarr; Crew</b>'
        '<small>Bot roster model &amp; effort routing</small></div>'
        '<span class="p604-narrow-badge">BotEffort &rarr; ACP</span>'
        '</div>'
        '<div class="p609-body">'
        '<div class="p609-crew-tbl">'
        '<div class="p609-crew-hd"><span>Role</span><span>Model</span><span>Effort</span><span>Enabled</span></div>'
        + "".join(row_html)
        + '</div>'
        '</div>'
        '</div>'
    )

    return '<div class="p609-col">' + picker_card + crew_card + '</div>'


SEC_GEMINI_DEEPSEEK = (
    '<section id="provider-gemini-deepseek">'
    '<h2>Providers &middot; First-Class Gemini CLI &amp; DeepSeek Harness (dsh) <span class="sbb-label">Planned</span></h2>'
    '<p>First-class promotion of <code>Gemini CLI</code> (<code>@google/gemini-cli</code>) and <code>DeepSeek</code> '
    '(<code>@deepseek-ai/dsh</code>, developer preview) across <code>Settings &rarr; Providers</code>, the Composer '
    'Model Picker, and <code>Settings &rarr; Crew</code>. Both speak standard ACP v1 over stdio with native Crew MCP '
    'tool attachment, zero credentials stored in Orbyn, and dynamic per-run <code>DSH_PERMISSION_MODE</code> + '
    '<code>reasoning_effort</code> configuration for <code>dsh</code>.</p>'
    '<div class="stage"><div class="app p582-stage p609-stage">'
    '<div class="p609-grid">'
    + build_left_column()
    + build_right_column()
    + '</div>'
    '</div></div>'
    '</section>'
)


def apply_pass(src):
    changes = 0

    src, c = insert_after_if_missing(src, DEEPSEEK_MARKER, KIMI_SYMBOL, DEEPSEEK_SYMBOL)
    changes += c

    src, c = rep_once(src, SGRID_OLD, SGRID_NEW)
    changes += c

    src, c = rep_once(src, SPEC_DESC_OLD, SPEC_DESC_NEW)
    changes += c

    src, c = rep_once(src, SPEC_HD_OLD, SPEC_HD_NEW)
    changes += c

    src, c = insert_before_if_missing(src, DEEPSEEK_TILE_MARKER, CUSTOM_TILE_ANCHOR, DEEPSEEK_TILE)
    changes += c

    if CSS_MARKER in src:
        assert src.count(CSS_MARKER) == 1, ("duplicate marker", CSS_MARKER)
    else:
        assert src.count(CSS_ANCHOR) == 1, ("anchor mismatch", CSS_ANCHOR[:120], src.count(CSS_ANCHOR))
        src = src.replace(CSS_ANCHOR, CSS_BLOCK, 1)
        changes += 1

    toc_m = TOC_RE.search(src)
    assert toc_m, 'missing <nav class="toc">'
    toc_open, toc_body, toc_close = toc_m.groups()
    new_toc_body, c = insert_after_if_missing(toc_body, TOC_MARKER, TOC_ANCHOR, TOC_LINK)
    if c:
        src = src[: toc_m.start()] + toc_open + new_toc_body + toc_close + src[toc_m.end() :]
        changes += c

    src, c = insert_before_if_missing(src, SEC_MARKER, SEC_ANCHOR, SEC_GEMINI_DEEPSEEK)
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
            "provider-brand-logos",
            "provider-logos-surfaces",
            "provider-gemini-deepseek",
            "sem-changes-panel",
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
