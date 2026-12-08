#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 596: Cross-App Shell Parity & Calm Workspace Sync.

- artifacts/compute-designs.html:
  1. Add elevated Command Palette surface/ring tokens across Light (--elev: #ffffff),
     Dark (--elev: #141414), and Dim (--elev: #1c1c1c) themes, and ensure borderless
     sidebar `Quick jump ⌘K` keycaps.
  2. Upgrade `#compute-shell` `⌘K` Command Palette modal to `feat/cmdk-chrome-parity`:
     `min(560px, calc(100vw - 32px))`, `14px` radius, inset `36px` rounded search input
     (`Search or jump…`, `1.5px` focus ring, no inner `ESC` pill), sentence-case muted
     groups (`Actions`, `Navigate`, `Settings`), `36px` rows with `16px` (`1.5px` stroke)
     icons + soft rounded active row fill, and `42px` keycap footer (`↑` `↓` Navigate ·
     `Enter` Select · `Esc` Close).

- artifacts/engineer-designs.html:
  1. Upgrade sidebar `Quick jump ⌘K` CSS (`.search`, `.p582-qjump`, and their `kbd`) to
     `height: 32px; border: 0; border-radius: 9px;` soft raised fill + borderless `⌘K`,
     and update `#shell-left-orbyn` trigger spec copy.
  2. Add one compact Beta frame `#shell-wave4-calm-settings-compaction` right after
     `#shell-wave4-fluid-providers` (+ TOC link right after `#shell-wave4-fluid-providers`)
     showing Calm Settings (`Basics`, `Workspace`, collapsed `▸ Advanced`, `General` +
     `<AdvancedGroup>`) and Compaction UX (`t3code`-parity) + sanitized PR `<details>` /
     Chat GFM pipe-table preview.

Idempotent; supports --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMP_PATH = os.path.join(ROOT, "artifacts", "compute-designs.html")
ENG_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000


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
    if new in src:
        return src, 0
    assert src.count(old) == 1, ("mismatch", old[:90], src.count(old))
    return src.replace(old, new), 1


def insert_after_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:90], src.count(anchor))
    return src.replace(anchor, anchor + block, 1), 1


def insert_before_if_missing(src, marker, anchor, block):
    if marker in src:
        assert src.count(marker) == 1, ("duplicate marker", marker)
        return src, 0
    assert src.count(anchor) == 1, ("anchor mismatch", anchor[:90], src.count(anchor))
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
# 1. artifacts/compute-designs.html
# ---------------------------------------------------------------------------

CMP_TOKENS_LIGHT_OLD = (
    "  --c1:#3b82f6;--c2:#16a34a;--c3:#a855f7;--c4:#f97316;\n"
    "  --sh-pop:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);\n"
    "  --mk-bg:#f4f3ee;--mk-ink:#1a1a1a;"
)
CMP_TOKENS_LIGHT_NEW = (
    "  --c1:#3b82f6;--c2:#16a34a;--c3:#a855f7;--c4:#f97316;\n"
    "  --elev:#ffffff;--cmdk-ring:rgba(0,0,0,.22);\n"
    "  --sh-pop:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);\n"
    "  --mk-bg:#f4f3ee;--mk-ink:#1a1a1a;"
)

CMP_TOKENS_DARK_OLD = (
    '.app[data-th="dark"]{\n'
    "  --bg:#000;--main:#0a0a0a;--raise:rgba(255,255,255,.05);--sel:rgba(255,255,255,.085);"
)
CMP_TOKENS_DARK_NEW = (
    '.app[data-th="dark"]{\n'
    "  --bg:#000;--main:#0a0a0a;--elev:#141414;--cmdk-ring:rgba(255,255,255,.26);--raise:rgba(255,255,255,.05);--sel:rgba(255,255,255,.085);"
)

CMP_TOKENS_DIM_OLD = (
    '.app[data-th="dim"]{\n'
    "  --bg:#101010;--main:#161616;--raise:rgba(255,255,255,.04);--sel:rgba(255,255,255,.08);"
)
CMP_TOKENS_DIM_NEW = (
    '.app[data-th="dim"]{\n'
    "  --bg:#101010;--main:#161616;--elev:#1c1c1c;--cmdk-ring:rgba(255,255,255,.26);--raise:rgba(255,255,255,.04);--sel:rgba(255,255,255,.08);"
)

CMP_SEARCH_KBD_OLD = ".search kbd{margin-left:auto;font-family:var(--mono);font-size:10.5px;color:var(--t4)}"
CMP_SEARCH_KBD_NEW = ".search kbd{margin-left:auto;border:0;background:transparent;padding:0;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t4)}"

CMP_CMDK_CSS_OLD = (
    ".cmdk-backdrop{position:absolute;inset:0;z-index:30;background:rgba(0,0,0,.32);display:flex;align-items:flex-start;justify-content:center;padding-top:90px}\n"
    ".cmdk{width:480px;background:var(--main);border:1px solid var(--line2);border-radius:12px;box-shadow:var(--sh-pop);overflow:hidden;display:flex;flex-direction:column}\n"
    ".cmdk-head{display:flex;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid var(--line);color:var(--t3)}\n"
    ".cmdk-list{display:flex;flex-direction:column;padding:6px;gap:2px}\n"
    ".cmdk-item{border-radius:8px;padding:8px 10px;display:flex;align-items:center;gap:10px;color:var(--t2);font-size:13px}\n"
    ".cmdk-item.on{background:var(--sel);color:var(--t1)}\n"
    ".cmdk-hint{margin-left:auto;font-family:var(--mono);font-size:11px;color:var(--t3)}"
)
CMP_CMDK_CSS_NEW = (
    ".cmdk-backdrop{position:absolute;inset:0;z-index:30;background:rgba(0,0,0,.34);backdrop-filter:blur(2px);display:flex;align-items:flex-start;justify-content:center;padding-top:46px}\n"
    ".cmdk{width:min(560px,calc(100vw - 32px));max-width:calc(100% - 32px);background:var(--elev);border:1px solid var(--line2);border-radius:14px;box-shadow:var(--sh-pop);overflow:hidden;display:flex;flex-direction:column}\n"
    ".cmdk-search-wrap{padding:12px 12px 8px;border-bottom:1px solid var(--line)}\n"
    ".cmdk-input{height:36px;padding:0 12px;border-radius:10px;background:var(--raise);box-shadow:inset 0 0 0 1.5px var(--cmdk-ring);display:flex;align-items:center;gap:9px;color:var(--t3);font-size:13px}\n"
    ".cmdk-input .ic{width:16px;height:16px;stroke-width:1.5;color:var(--t3)}\n"
    ".cmdk-list{display:flex;flex-direction:column;padding:6px 8px 8px;gap:1px}\n"
    ".cmdk-grp{font-size:11.5px;font-weight:500;color:var(--t3);padding:8px 10px 4px}\n"
    ".cmdk-grp:first-child{padding-top:4px}\n"
    ".cmdk-item{height:36px;border-radius:9px;padding:0 10px;display:flex;align-items:center;gap:10px;color:var(--t2);font-size:13px}\n"
    ".cmdk-item .ic{width:16px;height:16px;stroke-width:1.5;color:var(--t3)}\n"
    ".cmdk-item.on{background:var(--sel);color:var(--t1)}\n"
    ".cmdk-item.on .ic{color:var(--t1)}\n"
    ".cmdk-hint{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t3)}\n"
    ".cmdk-foot{height:42px;padding:0 14px;border-top:1px solid var(--line);background:var(--raise);display:flex;align-items:center;gap:12px;font-size:11.5px;color:var(--t3)}\n"
    ".cmdk-fpair{display:inline-flex;align-items:center;gap:5px}\n"
    ".cmdk-k{display:inline-flex;align-items:center;justify-content:center;min-width:20px;height:20px;padding:0 5px;border-radius:5px;background:var(--elev);border:1px solid var(--line2);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2)}"
)

CMP_SHELL_P_OLD = (
    "<p>Unified 44 px macOS overlay titlebar clearing traffic lights at (16, 24), `.tbi` collapse toggle (⌘\\), "
    "resizable 224 px sidebar (180–420 px via `.sbrail`), `Quick jump` (⌘K) command palette, sticky `Settings`, "
    "and bottom-right `.toast-stack`.</p>"
)
CMP_SHELL_P_NEW = (
    "<p>Unified 44 px macOS overlay titlebar clearing traffic lights at (16, 24), `.tbi` collapse toggle (⌘\\), "
    "resizable 224 px sidebar (180–420 px via `.sbrail`), borderless `Quick jump ⌘K` trigger (32 px, 9 px radius), "
    "Pass 596 `⌘K` command palette (`min(560px, calc(100vw - 32px))`, 14 px elevated surface, inset 36 px search "
    "with 1.5 px focus ring, sentence-case groups, 36 px rows, 42 px keycap footer), sticky `Settings`, and "
    "bottom-right `.toast-stack`.</p>"
)

CMP_CMDK_HTML_OLD = (
    '        <div class="cmdk-backdrop">\n'
    '          <div class="cmdk" role="dialog" aria-label="Quick jump">\n'
    '            <div class="cmdk-head"><svg class="ic sm"><use href="#i-search"/></svg><span style="color:var(--t1)">Jump to view, node, or action…</span><span class="mono t4">ESC</span></div>\n'
    '            <div class="cmdk-list">\n'
    '              <div class="cmdk-item on"><svg class="ic sm"><use href="#i-cpu"/></svg><span>Go to Fleet</span><span class="cmdk-hint">G F</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic sm"><use href="#i-laptop"/></svg><span>Go to This Machine</span><span class="cmdk-hint">G M</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic sm"><use href="#i-term"/></svg><span>Go to Jobs &amp; Logs</span><span class="cmdk-hint">G J</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic sm"><use href="#i-plus"/></svg><span>Run new encrypted job</span><span class="cmdk-hint">⌘N</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic sm"><use href="#i-pause"/></svg><span>Pause MacBook Pro (M4 Max)</span><span class="cmdk-hint">Node</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic sm"><use href="#i-refresh"/></svg><span>Refresh fleet</span><span class="cmdk-hint">⌘R</span></div>\n'
    '            </div>\n'
    '          </div>\n'
    '        </div>'
)
CMP_CMDK_HTML_NEW = (
    '        <div class="cmdk-backdrop">\n'
    '          <div class="cmdk" role="dialog" aria-label="Quick jump">\n'
    '            <div class="cmdk-search-wrap"><div class="cmdk-input"><svg class="ic" aria-hidden="true"><use href="#i-search"/></svg><span>Search or jump…</span></div></div>\n'
    '            <div class="cmdk-list">\n'
    '              <div class="cmdk-grp">Actions</div>\n'
    '              <div class="cmdk-item on"><svg class="ic" aria-hidden="true"><use href="#i-moon"/></svg><span>Toggle theme</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic" aria-hidden="true"><use href="#i-plus"/></svg><span>Run encrypted job</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic" aria-hidden="true"><use href="#i-pause"/></svg><span>Pause sharing</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic" aria-hidden="true"><use href="#i-refresh"/></svg><span>Refresh daemon status</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg><span>Hide sidebar</span><span class="cmdk-hint">⌘\\</span></div>\n'
    '              <div class="cmdk-grp">Navigate</div>\n'
    '              <div class="cmdk-item"><svg class="ic" aria-hidden="true"><use href="#i-cpu"/></svg><span>Fleet</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic" aria-hidden="true"><use href="#i-laptop"/></svg><span>This Machine</span></div>\n'
    '              <div class="cmdk-item"><svg class="ic" aria-hidden="true"><use href="#i-term"/></svg><span>Jobs &amp; Logs</span></div>\n'
    '              <div class="cmdk-grp">Settings</div>\n'
    '              <div class="cmdk-item"><svg class="ic" aria-hidden="true"><use href="#i-user"/></svg><span>Account</span></div>\n'
    '            </div>\n'
    '            <div class="cmdk-foot">\n'
    '              <span class="cmdk-fpair"><kbd class="cmdk-k">↑</kbd><kbd class="cmdk-k">↓</kbd><span>Navigate</span></span>\n'
    '              <span class="cmdk-fpair"><kbd class="cmdk-k">Enter</kbd><span>Select</span></span>\n'
    '              <span class="cmdk-fpair"><kbd class="cmdk-k">Esc</kbd><span>Close</span></span>\n'
    '            </div>\n'
    '          </div>\n'
    '        </div>'
)


# ---------------------------------------------------------------------------
# 2. artifacts/engineer-designs.html
# ---------------------------------------------------------------------------

ENG_SEARCH_CSS_OLD = (
    ".search{display:flex;align-items:center;gap:8px;height:32px;border-radius:9px;background:var(--raise);padding:0 10px;color:var(--t3);margin-bottom:6px}\n"
    ".search kbd{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px}"
)
ENG_SEARCH_CSS_NEW = (
    ".search{display:flex;align-items:center;gap:8px;height:32px;border:0;border-radius:9px;background:var(--raise);padding:0 10px;color:var(--t3);font-size:13px;margin-bottom:6px}\n"
    ".search kbd{margin-left:auto;border:0;background:transparent;padding:0;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t4)}"
)

ENG_QJUMP_CSS_OLD = (
    ".p582-qjump{display:flex;align-items:center;gap:8px;height:28px;border-radius:6px;background:var(--raise);padding:0 9px;color:var(--t3);font-size:12.5px;margin-bottom:6px;flex:none}\n"
    ".p582-qjump kbd{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3)}"
)
ENG_QJUMP_CSS_NEW = (
    ".p582-qjump{display:flex;align-items:center;gap:8px;height:32px;border:0;border-radius:9px;background:var(--raise);padding:0 10px;color:var(--t3);font-size:13px;margin-bottom:6px;flex:none}\n"
    ".p582-qjump kbd{margin-left:auto;border:0;background:transparent;padding:0;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t4)}"
)

ENG_ORBYN_P_OLD = "Features Quick jump ⌘K (28 px, 6 px radius),"
ENG_ORBYN_P_NEW = "Features Quick jump ⌘K (32 px, 9 px radius, borderless ⌘K),"

ENG_ORBYN_KV_OLD = "<span>Search button</span><b>Quick jump ⌘K (28 px, 6 px)</b>"
ENG_ORBYN_KV_NEW = "<span>Search button</span><b>Quick jump ⌘K (32 px, 9 px, borderless)</b>"

ENG_CSS_ANCHOR = (
    ".p591-ghost{display:inline-flex;align-items:center;gap:5px;height:25px;padding:0 9px;border-radius:7px;"
    "background:var(--raise);border:1px solid var(--line);color:var(--t2);font-size:11.5px;font-weight:500;white-space:nowrap;flex:none}\n"
    "</style>"
)
ENG_CSS_MARKER = "/* Pass 596: Calm Settings, Compaction UX & Markdown parity */"
ENG_CSS_BLOCK = (
    ".p591-ghost{display:inline-flex;align-items:center;gap:5px;height:25px;padding:0 9px;border-radius:7px;"
    "background:var(--raise);border:1px solid var(--line);color:var(--t2);font-size:11.5px;font-weight:500;white-space:nowrap;flex:none}\n"
    f"{ENG_CSS_MARKER}\n"
    ".p596-shell{display:grid;grid-template-columns:168px minmax(0,1fr);flex:1;min-height:0}\n"
    ".p596-srail{background:var(--bg);border-right:1px solid var(--line);padding:10px 8px;display:flex;flex-direction:column;gap:1px;min-width:0}\n"
    ".p596-sgrp{font-size:11px;font-weight:500;color:var(--t3);padding:8px 8px 3px}\n"
    ".p596-sgrp:first-child{padding-top:2px}\n"
    ".p596-snav{height:24px;padding:0 8px;border-radius:6px;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--t2);white-space:nowrap}\n"
    ".p596-snav.on{background:var(--sel);color:var(--t1);font-weight:500}\n"
    ".p596-snav.adv{margin-top:6px;padding-top:6px;border-top:1px solid var(--line);height:30px;color:var(--t3);border-radius:0}\n"
    ".p596-spane{background:var(--main);padding:14px 16px;display:flex;flex-direction:column;gap:9px;min-width:0}\n"
    ".p596-srows{border-top:1px solid var(--line);display:flex;flex-direction:column}\n"
    ".p596-srow{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:7px 0;border-bottom:1px solid var(--line);font-size:12px;color:var(--t1);min-width:0}\n"
    ".p596-srow small{display:block;font-size:11px;color:var(--t3)}\n"
    ".p596-pill{display:inline-flex;align-items:center;height:22px;padding:0 8px;border-radius:6px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2);white-space:nowrap}\n"
    ".p596-advbox{border:1px solid var(--line);border-radius:9px;background:var(--bg);overflow:hidden;margin-top:2px}\n"
    ".p596-advhd{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 10px;font-size:11.5px;font-weight:500;color:var(--t2);border-bottom:1px solid var(--line)}\n"
    ".p596-advbody{padding:0 10px;display:flex;flex-direction:column}\n"
    ".p596-advbody .p596-srow:last-child{border-bottom:0}\n"
    ".p596-stack{display:flex;flex-direction:column;gap:8px}\n"
    ".p596-cban{display:flex;align-items:center;gap:8px;padding:7px 10px;border-radius:8px;background:var(--bg);border:1px solid var(--line2);font-size:12px;color:var(--t1);min-width:0}\n"
    ".p596-cban.warn{background:var(--amber-bg);border-color:var(--amber-line)}\n"
    ".p596-cban.err{background:var(--red-bg);border-color:color-mix(in srgb,var(--red) 35%,transparent)}\n"
    ".p596-cban-acts{margin-left:auto;display:inline-flex;align-items:center;gap:6px;flex:none}\n"
    ".p596-spin{width:13px;height:13px;border-radius:50%;border:1.5px solid var(--line2);border-top-color:var(--t1);flex:none}\n"
    ".p596-div{display:flex;align-items:center;gap:10px;font-size:11px;color:var(--t3);padding:1px 0}\n"
    ".p596-div::before,.p596-div::after{content:\"\";flex:1;height:1px;background:var(--line)}\n"
    ".p596-div.err{color:var(--red)}\n"
    ".p596-md{border:1px solid var(--line);border-radius:9px;background:var(--bg);padding:8px 10px;font-size:11.5px;color:var(--t2);display:flex;flex-direction:column;gap:6px}\n"
    ".p596-md details{margin:0}\n"
    ".p596-md summary{cursor:pointer;font-weight:500;color:var(--t1);display:flex;align-items:center;gap:6px;list-style:none}\n"
    ".p596-md blockquote{margin:5px 0 4px;padding:2px 0 2px 9px;border-left:2px solid var(--line2);color:var(--t2)}\n"
    ".p596-md ul{margin:2px 0 0;padding-left:16px;display:flex;flex-direction:column;gap:2px}\n"
    ".p596-md kbd{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;padding:0 4px;border-radius:4px;background:var(--main);border:1px solid var(--line2);color:var(--t1)}\n"
    ".p596-tbl-card{border:1px solid var(--line);border-radius:9px;background:var(--main);overflow:hidden}\n"
    ".p596-tbl-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:5px 10px;background:var(--bg);border-bottom:1px solid var(--line);font-size:11px;color:var(--t3)}\n"
    ".p596-tbl{width:100%;border-collapse:collapse;font-size:11.5px}\n"
    ".p596-tbl th,.p596-tbl td{text-align:left;padding:5px 10px;border-top:1px solid var(--line);color:var(--t2)}\n"
    ".p596-tbl thead th{border-top:0;color:var(--t3);font-weight:500;font-size:11px}\n"
    ".p596-tbl td:first-child{font-family:var(--mono);font-variant-ligatures:none;color:var(--t1)}\n"
    "</style>"
)

ENG_TOC_ANCHOR = '<a href="#shell-wave4-fluid-providers">Shell · Wave 4 fluid, composer &amp; providers</a>'
ENG_TOC_LINK = '<a href="#shell-wave4-calm-settings-compaction">Shell · Wave 4 calm settings, compaction &amp; markdown</a>'

ENG_SECTION_MARKER = '<section id="shell-wave4-calm-settings-compaction">'
ENG_SECTION_ANCHOR = '<section id="shell-sidebar-dragging">'
ENG_SECTION_HTML = (
    '<section id="shell-wave4-calm-settings-compaction">'
    '<h2>Shell · Wave 4 calm settings, compaction &amp; markdown <span class="sbb-label">Beta</span></h2>'
    '<p>Pass 596 cross-app parity: calm plain-English Settings organized into Basics (General, Appearance, Providers, Chat) '
    'and Workspace (Projects, Browser, Source control, Tools and connectors, Keybindings) plus a collapsible ▸ Advanced '
    'group (auto-expands on search or visit) and quiet &lt;AdvancedGroup&gt; inline disclosure; t3code-parity compaction '
    'states (single-icon Context 90% full banner + Compact now, single-state Compacting conversation… spinner, danger '
    'error banner + Try again / ×, centered 1 px hairline transcript dividers); and sanitized GitHub HTML PR summaries '
    'plus no-blank-line GFM pipe-tables with flush-right Copy table.</p>'
    '<div class="stage"><div class="app p582-stage"><div class="p585-grid">'
    '<div class="tcol">'
    '<div class="cap">1. Calm, plain-English Settings · Basics / Workspace / ▸ Advanced + &lt;AdvancedGroup&gt;</div>'
    '<div class="p591-vp"><div class="p596-shell">'
    '<aside class="p596-srail" aria-label="Calm settings categories">'
    '<div class="p596-sgrp">Basics</div>'
    '<div class="p596-snav on"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg>General</div>'
    '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-sun"/></svg>Appearance</div>'
    '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg>Providers</div>'
    '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg>Chat</div>'
    '<div class="p596-sgrp">Workspace</div>'
    '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>Projects</div>'
    '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-globe"/></svg>Browser</div>'
    '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Source control</div>'
    '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-plug"/></svg>Tools and connectors</div>'
    '<div class="p596-snav"><svg class="ic sm" aria-hidden="true"><use href="#i-keyboard"/></svg>Keybindings</div>'
    '<div class="p596-snav adv"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg>Advanced</div>'
    '</aside>'
    '<div class="p596-spane">'
    '<div class="p585-crumbs"><span>Settings</span><span>/</span><span>Basics</span><span>/</span><span style="color:var(--t1)">General</span></div>'
    '<div class="p591-hd"><b>General</b><span class="p584-badge">▸ Advanced auto-expands on search</span></div>'
    '<div class="p596-srows">'
    '<div class="p596-srow"><div><span>Default workspace</span><small>Folder used for new projects</small></div><span class="p596-pill">~/Projects</span></div>'
    '<div class="p596-srow"><div><span>Automatic updates</span><small>Install signed releases in background</small></div><span class="tgl on" aria-label="Enabled"></span></div>'
    '<div class="p596-srow"><div><span>Restore open threads</span><small>Reopen last active workspace on launch</small></div><span class="tgl on" aria-label="Enabled"></span></div>'
    '</div>'
    '<div class="p596-advbox">'
    '<div class="p596-advhd"><span><svg class="ic sm" style="vertical-align:-2px;margin-right:5px" aria-hidden="true"><use href="#i-down"/></svg>Advanced</span><span class="p584-badge" style="margin-left:0">&lt;AdvancedGroup&gt;</span></div>'
    '<div class="p596-advbody">'
    '<div class="p596-srow"><div><span>Diagnostics</span><small>Include redacted crash logs</small></div><span class="tgl" aria-label="Disabled"></span></div>'
    '<div class="p596-srow"><div><span>Reset local layout</span><small>Restore default rail &amp; panel widths</small></div><span class="p591-ghost">Reset</span></div>'
    '</div></div>'
    '</div></div></div></div>'
    '<div class="tcol">'
    '<div class="cap">2. Compaction UX (t3code-parity) + sanitized PR &lt;details&gt; &amp; Chat GFM pipe-table</div>'
    '<div class="p591-vp"><div class="p591-fluid" style="gap:8px">'
    '<div class="p596-stack">'
    '<div class="p596-cban warn"><svg class="ic sm" style="color:var(--amber)" aria-hidden="true"><use href="#i-alert"/></svg><span>Context 90% full.</span><span class="p596-cban-acts"><span class="p591-btn">Compact now</span></span></div>'
    '<div class="p596-cban"><span class="p596-spin" aria-hidden="true"></span><span>Compacting conversation…</span></div>'
    '<div class="p596-cban err"><svg class="ic sm" style="color:var(--red)" aria-hidden="true"><use href="#i-alert"/></svg><span>Context compaction failed.</span><span class="p596-cban-acts"><span class="p591-ghost">Try again</span><span class="icb" style="width:22px;height:22px;border-radius:6px" aria-label="Dismiss"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span></div>'
    '<div class="p596-div">Conversation compacted · 184k → 19k tokens</div>'
    '<div class="p596-div err">Context compaction failed</div>'
    '</div>'
    '<div class="p596-md">'
    '<details open><summary><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg><span>PR summary · sanitized GitHub HTML</span><span class="p584-badge">&lt;details&gt;</span></summary>'
    '<blockquote>Synced <code>Quick jump</code> <kbd>⌘K</kbd> &amp; <del>28px</del> → 32px<sup>2</sup>.</blockquote>'
    '<ul><li>Sanitized <code>&lt;details&gt;</code>, lists, <sub>sub</sub> &amp; inline code</li><li>No raw script or event-handler pass-through</li></ul>'
    '</details>'
    '</div>'
    '<div class="p596-tbl-card">'
    '<div class="p596-tbl-hd"><span>Chat · GFM pipe-table (no blank line)</span><span class="p591-ghost" style="height:22px;padding:0 7px;font-size:11px"><svg class="ic sm" aria-hidden="true"><use href="#i-copy"/></svg>Copy table</span></div>'
    '<table class="p596-tbl"><thead><tr><th>Viewport</th><th>Shell</th><th>Trigger</th></tr></thead>'
    '<tbody><tr><td>1440×900</td><td>Fluid</td><td>32px / 9px</td></tr>'
    '<tr><td>390×844</td><td>Drawer</td><td>44px tap</td></tr></tbody></table>'
    '</div>'
    '</div></div></div>'
    '</div></div></div></section>'
)


def main():
    cmp_in = open(CMP_PATH, encoding="utf-8").read()
    cmp_out = cmp_in
    cmp_changes = 0
    for old, new in (
        (CMP_TOKENS_LIGHT_OLD, CMP_TOKENS_LIGHT_NEW),
        (CMP_TOKENS_DARK_OLD, CMP_TOKENS_DARK_NEW),
        (CMP_TOKENS_DIM_OLD, CMP_TOKENS_DIM_NEW),
        (CMP_SEARCH_KBD_OLD, CMP_SEARCH_KBD_NEW),
        (CMP_CMDK_CSS_OLD, CMP_CMDK_CSS_NEW),
        (CMP_SHELL_P_OLD, CMP_SHELL_P_NEW),
        (CMP_CMDK_HTML_OLD, CMP_CMDK_HTML_NEW),
    ):
        cmp_out, c = rep_once(cmp_out, old, new)
        cmp_changes += c
    cmp_cnt, cmp_bytes = check_html_file("compute-designs.html", cmp_in, cmp_out, ("compute-shell",))

    eng_in = open(ENG_PATH, encoding="utf-8").read()
    eng_out = eng_in
    eng_changes = 0
    for old, new in (
        (ENG_SEARCH_CSS_OLD, ENG_SEARCH_CSS_NEW),
        (ENG_QJUMP_CSS_OLD, ENG_QJUMP_CSS_NEW),
        (ENG_ORBYN_P_OLD, ENG_ORBYN_P_NEW),
        (ENG_ORBYN_KV_OLD, ENG_ORBYN_KV_NEW),
    ):
        eng_out, c = rep_once(eng_out, old, new)
        eng_changes += c

    if ENG_CSS_MARKER not in eng_out:
        eng_out, c = rep_once(eng_out, ENG_CSS_ANCHOR, ENG_CSS_BLOCK)
        eng_changes += c
    eng_out, c = insert_after_if_missing(eng_out, ENG_TOC_LINK, ENG_TOC_ANCHOR, ENG_TOC_LINK)
    eng_changes += c
    eng_out, c = insert_before_if_missing(eng_out, ENG_SECTION_MARKER, ENG_SECTION_ANCHOR, ENG_SECTION_HTML)
    eng_changes += c

    eng_cnt, eng_bytes = check_html_file(
        "engineer-designs.html",
        eng_in,
        eng_out,
        ("shell-left-orbyn", "shell-wave4-fluid-providers", "shell-wave4-calm-settings-compaction"),
    )

    total_changes = cmp_changes + eng_changes
    if DRY:
        print(
            f"[dry-run] pending changes: {total_changes} "
            f"(compute={cmp_changes}, engineer={eng_changes}); "
            f"compute: {cmp_cnt} sections / {cmp_bytes:,} B; "
            f"engineer: {eng_cnt} sections / {eng_bytes:,} B"
        )
        return

    if cmp_out != cmp_in:
        with open(CMP_PATH, "w", encoding="utf-8") as f:
            f.write(cmp_out)
    if eng_out != eng_in:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(eng_out)
    print(
        f"Applied {total_changes} changes (compute={cmp_changes}, engineer={eng_changes}); "
        f"compute: {cmp_cnt} sections / {cmp_bytes:,} B; "
        f"engineer: {eng_cnt} sections / {eng_bytes:,} B"
    )


if __name__ == "__main__":
    main()
