#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 591: Wave 4 Non-Centric Fluid Layouts, No Settings ×,
Taller Composer + Full Access Default, Single Collapsible Claude (SDK/CLI)
+ Unified + Add provider (All 11 t3code Providers), and Containment Polish.

- artifacts/engineer-designs.html:
  1. Update #shell-wave3-polish in place (promote to Beta; align Settings card to non-centric fluid with zero ×).
  2. Add #shell-wave4-fluid-providers right after #shell-wave3-polish + TOC link.

Idempotent; supports --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
    if old not in src and new in src:
        return src, 0
    assert src.count(old) == 1, ("mismatch", old[:90], src.count(old))
    return src.replace(old, new), 1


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
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    for sid in check_sids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    b_in = bal(inp)
    b_out = bal(out)
    assert b_out == b_in, (label, "HTML balance shifted", b_in, b_out)
    return len(all_ids), byte_len


CSS_ANCHOR = (
    ".p585-tag-row{display:flex;flex-wrap:wrap;gap:6px;font-family:var(--mono);"
    "font-variant-ligatures:none;font-size:11px;color:var(--t2)}\n</style>"
)
CSS_MARKER = "/* Pass 591: Wave 4 fluid layouts, composer & providers */"
CSS_BLOCK = (
    ".p585-tag-row{display:flex;flex-wrap:wrap;gap:6px;font-family:var(--mono);"
    "font-variant-ligatures:none;font-size:11px;color:var(--t2)}\n"
    "/* Pass 591: Wave 4 fluid layouts, composer & providers */\n"
    ".p591-vp{position:relative;min-height:418px;background:var(--main);border:1px solid var(--line2);"
    "border-radius:12px;overflow:hidden;display:flex;flex-direction:column}\n"
    ".p591-shell{display:grid;grid-template-columns:150px minmax(0,1fr);flex:1;min-height:0}\n"
    ".p591-fluid{background:var(--main);padding:14px 16px;display:flex;flex-direction:column;gap:9px;min-width:0;flex:1}\n"
    ".p591-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;padding-bottom:8px;"
    "border-bottom:1px solid var(--line);min-width:0}\n"
    ".p591-hd b{font-size:13.5px;font-weight:500;color:var(--t1)}\n"
    ".p591-fgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;width:100%}\n"
    ".p591-fbox{background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px;"
    "display:flex;flex-direction:column;gap:3px;min-width:0}\n"
    ".p591-fbox b{font-size:11.5px;font-weight:500;color:var(--t1)}\n"
    ".p591-fbox span{font-size:11px;color:var(--t3);line-height:1.35}\n"
    ".p591-map-wrap{margin-top:auto;padding:14px 10px 10px;background:var(--bg);border:1px solid var(--line);"
    "border-radius:9px;display:flex;flex-direction:column;gap:6px}\n"
    ".p591-prov-box{border:1px solid var(--line2);border-radius:10px;background:var(--main);overflow:hidden}\n"
    ".p591-prov-row{display:flex;align-items:center;gap:8px;padding:8px 11px;background:var(--bg);"
    "border-bottom:1px solid var(--line);min-width:0}\n"
    ".p591-prov-row b{font-size:12.5px;font-weight:500;color:var(--t1)}\n"
    ".p591-ver{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;padding:1px 6px;"
    "border-radius:999px;background:var(--raise);border:1px solid var(--line);color:var(--t2);white-space:nowrap}\n"
    ".p591-upd{margin-left:auto;display:inline-flex;align-items:center;height:22px;padding:0 8px;border-radius:6px;"
    "background:var(--raise);border:1px solid var(--line2);font-size:11px;font-weight:500;color:var(--t1);white-space:nowrap}\n"
    ".p591-radio-list{padding:7px 10px;display:flex;flex-direction:column;gap:5px}\n"
    ".p591-radio{display:flex;align-items:center;gap:8px;padding:6px 8px;border-radius:7px;"
    "border:1px solid var(--line);font-size:11.5px;color:var(--t2);min-width:0}\n"
    ".p591-radio.on{background:var(--sel);border-color:var(--line2);color:var(--t1)}\n"
    ".p591-dot{width:12px;height:12px;border-radius:50%;border:1.5px solid var(--t3);display:inline-grid;place-items:center;flex:none}\n"
    ".p591-radio.on .p591-dot{border-color:var(--t1)}\n"
    ".p591-radio.on .p591-dot::after{content:\"\";width:6px;height:6px;border-radius:50%;background:var(--t1)}\n"
    ".p591-chips{display:flex;flex-wrap:wrap;gap:5px}\n"
    ".p591-chip{display:inline-flex;align-items:center;gap:4px;height:22px;padding:0 8px;border-radius:999px;"
    "background:var(--bg);border:1px solid var(--line);font-size:11px;color:var(--t2);white-space:nowrap}\n"
    ".p591-chip.on{background:var(--sel);border-color:var(--line2);color:var(--t1);font-weight:500}\n"
    ".p591-comp{border:1px solid var(--line2);background:var(--main);border-radius:14px;padding:14px 16px 10px;"
    "display:flex;flex-direction:column;gap:10px;width:100%}\n"
    ".p591-comp-ta{font-size:12px;line-height:1.45;color:var(--t1);min-height:148px;display:flex;flex-direction:column;gap:5px}\n"
    ".p591-perm{display:inline-flex;align-items:center;gap:5px;height:26px;padding:0 8px;border-radius:7px;"
    "background:var(--amber-bg);color:var(--amber-text);font-size:11.5px;font-weight:500;white-space:nowrap}\n"
    ".p591-scroll-card{border:1px solid var(--line2);border-radius:12px;overflow:hidden;background:var(--main);display:flex;flex-direction:column}\n"
    ".p591-scroll-in{max-height:108px;overflow-y:auto;padding:8px 10px;display:flex;flex-direction:column;gap:5px}\n"
    ".p591-scroll-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:5px 8px;"
    "border-radius:6px;background:var(--bg);border:1px solid var(--line);font-size:11.5px;color:var(--t2)}\n"
    ".p591-branch-cell{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;padding:7px 9px;"
    "border-radius:8px;background:var(--bg);border:1px solid var(--line);min-width:0}\n"
    ".p591-branch-txt{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t1);"
    "min-width:0;overflow-wrap:anywhere;line-height:1.35}\n"
    ".p591-banner{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 10px;"
    "border-radius:8px;background:var(--raise);border:1px solid var(--line);font-size:11.5px;color:var(--t2)}\n"
    ".p591-actbar{display:flex;align-items:center;justify-content:flex-end;gap:6px;flex-wrap:wrap;padding-top:2px}\n"
    ".p591-btn{display:inline-flex;align-items:center;gap:5px;height:25px;padding:0 9px;border-radius:7px;"
    "background:var(--btn);color:var(--btnt);font-size:11.5px;font-weight:500;white-space:nowrap;flex:none}\n"
    ".p591-ghost{display:inline-flex;align-items:center;gap:5px;height:25px;padding:0 9px;border-radius:7px;"
    "background:var(--raise);border:1px solid var(--line);color:var(--t2);font-size:11.5px;font-weight:500;white-space:nowrap;flex:none}\n"
    "</style>"
)

TOC_OLD = '<a href="#shell-wave3-polish">Shell · Wave 3 rules</a>'
TOC_NEW = (
    '<a href="#shell-wave3-polish">Shell · Wave 3 rules</a>'
    '<a href="#shell-wave4-fluid-providers">Shell · Wave 4 fluid, composer &amp; providers</a>'
)

WAVE3_HEAD_OLD = '<h2>Shell · Wave 3 rules <span class="pill planned">Planned</span></h2>'
WAVE3_HEAD_NEW = '<h2>Shell · Wave 3 rules <span class="sbb-label">Beta</span></h2>'

WAVE3_P_OLD = (
    '<p>Wave 3 live-app visual polish rules across Engineering: aligned 44 px topbar and right-panel tab bar '
    '(max 3 right controls; strictly + / ⤢ / × with zero duplicate … or clipped icons), centered wide-screen measure '
    '(max-width: 960 px; margin-inline: auto across .settings-crumbs, .settings-head, and .settings-body with × '
    'anchored inside the header; 1080 px tables; 760 px Reading column), single-line Engines 1 footer pill and '
    'full readable empty project names, non-inverted Ledger sidebar hierarchy, and zero shipped Planned or “not built” UI stubs.</p>'
)
WAVE3_P_NEW = (
    '<p>Wave 3 live-app visual polish rules across Engineering (superseded in Settings measure by Pass 591): '
    'aligned 44 px topbar and right-panel tab bar (max 3 right controls; strictly + / ⤢ / × with zero duplicate … or clipped icons), '
    'non-centric full-width fluid Settings (width: 100%; max-width: none; padding: 24px 32px; zero × close button; '
    '760 px Reading column), single-line Engines 1 footer pill and full readable empty project names, '
    'non-inverted Ledger sidebar hierarchy, and zero shipped Planned or “not built” UI stubs.</p>'
)

WAVE3_CARD2_OLD = (
    '<div class="cap">2. Wide-screen Settings (max-width: 960 px) · single-line Engines 1 · uncrushed projects</div>'
    '<div class="p585-vp"><div class="p585-shell"><aside class="p585-side" aria-label="Sidebar with empty projects and footer pill">'
    '<div class="p582-qjump" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
    '<div class="p582-nav" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
    '<div class="p582-proj"><span class="nm">orbyn-engineering</span><span class="p582-pcnt">2</span></div>'
    '<div class="p582-row" style="height:24px;font-size:12px"><span class="nm">Fix login redirect</span><span class="p582-dot amber"></span></div>'
    '<div class="p582-proj"><span class="nm">orbyn-planner</span><span class="p582-pcnt">0</span></div>'
    '<div class="p582-proj"><span class="nm">orbyn-compute</span><span class="p582-pcnt">0</span></div>'
    '<div class="p582-foot"><div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
    '<div class="p582-nav on" style="height:28px;font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div></div></aside>'
    '<div class="p585-wide"><div class="p585-center-col"><div class="p585-crumbs"><span>Settings</span><span>/</span><span style="color:var(--t1)">Providers</span></div>'
    '<div class="p585-pg-hd"><b>Providers</b><span class="icb" style="width:24px;height:24px;border-radius:6px" role="button" aria-label="Close Settings"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></div>'
    '<div style="font-size:11.5px;color:var(--t3)">.settings-crumbs, .settings-head (× anchored), .settings-body</div>'
    '<div class="p582-card" style="padding:8px 12px;gap:2px">'
    '<div class="p582-kv"><span>Measure</span><b>max-width: 960px; margin-inline: auto</b></div>'
    '<div class="p582-kv"><span>.set-tbl.prov</span><b>Uncollapsed (&gt;= 800 px)</b></div>'
    '<div class="p582-kv"><span>Dashboards / tables</span><b>max-width: 1080px; margin: 0 auto</b></div>'
    '<div class="p582-kv"><span>Header ×</span><b>Inside 960 px header edge</b></div>'
    '<div class="p582-kv"><span>Empty project row</span><b>Full name + quiet 0</b></div>'
    '</div></div></div></div></div>'
)

WAVE3_CARD2_NEW = (
    '<div class="cap">2. Non-centric fluid Settings (zero × button) · single-line Engines 1 · uncrushed projects</div>'
    '<div class="p585-vp"><div class="p585-shell"><aside class="p585-side" aria-label="Sidebar with empty projects and footer pill">'
    '<div class="p582-qjump" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
    '<div class="p582-nav" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
    '<div class="p582-proj"><span class="nm">orbyn-engineering</span><span class="p582-pcnt">2</span></div>'
    '<div class="p582-row" style="height:24px;font-size:12px"><span class="nm">Fix login redirect</span><span class="p582-dot amber"></span></div>'
    '<div class="p582-proj"><span class="nm">orbyn-planner</span><span class="p582-pcnt">0</span></div>'
    '<div class="p582-proj"><span class="nm">orbyn-compute</span><span class="p582-pcnt">0</span></div>'
    '<div class="p582-foot"><div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
    '<div class="p582-nav on" style="height:28px;font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div></div></aside>'
    '<div class="p585-wide" style="gap:8px"><div class="p585-crumbs"><span>Settings</span><span>/</span><span style="color:var(--t1)">Providers</span></div>'
    '<div class="p585-pg-hd"><b>Providers</b></div>'
    '<div style="font-size:11.5px;color:var(--t3)">.settings-crumbs, .settings-head (zero ×), .settings-body</div>'
    '<div class="p582-card" style="padding:8px 12px;gap:2px">'
    '<div class="p582-kv"><span>Settings measure</span><b>width: 100%; max-width: none; 24px 32px</b></div>'
    '<div class="p582-kv"><span>.set-tbl.prov</span><b>Uncollapsed (&gt;= 800 px)</b></div>'
    '<div class="p582-kv"><span>Close button</span><b>None (sidebar / ⌘[ / Esc)</b></div>'
    '<div class="p582-kv"><span>Thread prose only</span><b>780–820 px centered measure</b></div>'
    '<div class="p582-kv"><span>Empty project row</span><b>Full name + quiet 0</b></div>'
    '</div></div></div></div>'
)

WAVE4_SECTION = (
    '<section id="shell-wave4-fluid-providers">'
    '<h2>Shell · Wave 4 fluid, composer &amp; providers <span class="pill planned">Planned</span></h2>'
    '<p>Pass 591 Wave 4 rules: non-centric full-width fluid workspace layouts (width: 100%; max-width: none; padding: 24px 32px) across Settings, Crew (Dashboard, Inbox, Map, Flow, Board, Lanes, Review, Approvals, Trust, Background), Skills, Memory, Usage, Scheduled, Issues, and Pulls while keeping only Thread chat prose centered at 780–820 px; zero × close button in Settings; one collapsible Claude row (SDK default + mutually exclusive CLI radio) and one unified + Add provider flow covering all 11 t3code providers; taller auto-grow composer (52–260 px, ~8–10 lines) defaulting to Full Access; and rounded scrollbar inset, &gt;= 12 px Crew Map top inset, wrapped PR branch cells, and single platform-appropriate Skills banner.</p>'
    '<div class="stage"><div class="app p582-stage"><div class="p585-grid">'

    # Card 1: Non-Centric Fluid Settings & Crew Workspace
    '<div class="tcol">'
    '<div class="cap">1. Non-centric fluid Settings &amp; Crew · 24px 32px · zero × in Settings · &gt;= 12px Crew Map top inset</div>'
    '<div class="p591-vp"><div class="p591-shell">'
    '<aside class="p585-side" aria-label="Fluid workspace sidebar">'
    '<div class="p582-qjump" style="height:25px;font-size:11.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
    '<div class="p582-nav" style="height:24px;font-size:11.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
    '<div class="p582-nav" style="height:24px;font-size:11.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
    '<div class="p582-nav" style="height:24px;font-size:11.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-book"/></svg>Skills</div>'
    '<div class="p582-nav" style="height:24px;font-size:11.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-pr"/></svg>Pulls</div>'
    '<div class="p582-foot">'
    '<div class="p585-foot-pill" style="height:25px;font-size:11.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
    '<div class="p582-nav on" style="height:25px;font-size:11.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
    '</div></aside>'
    '<div class="p591-fluid">'
    '<div class="p585-crumbs"><span>Settings</span><span>/</span><span style="color:var(--t1)">Workspace</span></div>'
    '<div class="p591-hd"><b>Workspace layout</b><span class="p584-badge">Exit: sidebar · ⌘[ · Esc (no ×)</span></div>'
    '<div class="p591-fgrid">'
    '<div class="p591-fbox"><b>Fluid workspaces</b><span>100% width, max-width: none, padding: 24px 32px across Settings, Crew, Skills, Memory, Usage, Scheduled, Issues &amp; Pulls.</span></div>'
    '<div class="p591-fbox"><b>Thread prose only</b><span>Only Thread chat prose keeps a centered reading measure (max-width: 780px–820px; margin-inline: auto).</span></div>'
    '</div>'
    '<div class="p591-map-wrap">'
    '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px"><b style="font-size:11.5px;font-weight:500;color:var(--t1)">Crew · Dashboard / Inbox / Map</b><span class="p584-badge" style="margin-left:0">top inset &gt;= 12px</span></div>'
    '<div class="p591-fgrid">'
    '<div class="p591-fbox" style="background:var(--main)"><b>Dashboard &amp; Inbox</b><span>Left-aligned headers + wide multi-col cards</span></div>'
    '<div class="p591-fbox" style="background:var(--main)"><b>Crew Map</b><span>Unclipped top border inside &gt;= 12px inset</span></div>'
    '</div></div>'
    '</div></div></div></div>'

    # Card 2: Single Collapsible Claude Row + Unified + Add provider
    '<div class="tcol">'
    '<div class="cap">2. Single collapsible Claude (SDK / CLI) · 1 + Add provider · all 11 t3code providers</div>'
    '<div class="p591-vp"><div class="p591-fluid">'
    '<div class="p591-hd"><b>Providers</b><div style="display:flex;align-items:center;gap:6px"><span class="p591-ghost">Check again</span><span class="p591-btn"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add provider</span></div></div>'
    '<div class="p591-prov-box">'
    '<div class="p591-prov-row"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg><b>Claude</b><span class="p591-ver">2.1.336</span><span class="p591-upd">Update</span></div>'
    '<div class="p591-radio-list" role="radiogroup" aria-label="Claude transport">'
    '<div class="p591-radio on" role="radio" aria-checked="true"><span class="p591-dot"></span><b style="font-weight:500;color:var(--t1)">Claude SDK (Default)</b><span style="margin-left:auto;font-size:11px;color:var(--t2)">✓ Active</span></div>'
    '<div class="p591-radio" role="radio" aria-checked="false"><span class="p591-dot"></span><span>Claude CLI</span><span style="margin-left:auto;font-size:11px;color:var(--t3)">Mutually exclusive</span></div>'
    '</div></div>'
    '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11.5px;color:var(--t3)"><span>Unified + Add provider picker (all 11 t3code providers)</span><span class="p584-badge" style="margin-left:0">11 / 11</span></div>'
    '<div class="p591-chips">'
    '<span class="p591-chip on">Claude</span>'
    '<span class="p591-chip">Codex</span>'
    '<span class="p591-chip">OpenCode</span>'
    '<span class="p591-chip">Cursor</span>'
    '<span class="p591-chip">Pi</span>'
    '<span class="p591-chip">Kiro</span>'
    '<span class="p591-chip">Muse</span>'
    '<span class="p591-chip">FX</span>'
    '<span class="p591-chip">ACP</span>'
    '<span class="p591-chip">Antigravity</span>'
    '<span class="p591-chip">Grok</span>'
    '</div>'
    '<div style="margin-top:auto;display:flex;flex-wrap:wrap;gap:6px">'
    '<span class="p584-badge" style="margin-left:0">Zero duplicate + Add engine</span>'
    '<span class="p584-badge" style="margin-left:0">Single Claude version + Update pill</span>'
    '</div>'
    '</div></div></div>'

    # Card 3: Taller Auto-Grow Composer + Full Access Default
    '<div class="tcol">'
    '<div class="cap">3. Taller auto-grow composer (52–260 px, ~8–10 lines) · Full Access default</div>'
    '<div class="p591-vp"><div class="p591-fluid" style="background:var(--bg)">'
    '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px"><span style="font-size:11.5px;color:var(--t3)">Thread composer · 14px 16px pad · min 52px / max 260px</span><span class="p584-badge" style="margin-left:0">780–820 px col</span></div>'
    '<div class="p591-comp">'
    '<div class="p591-comp-ta">'
    '<div>Refactor the shell layout rules so Settings, Crew, Skills, Memory, Usage, Scheduled, Issues, and Pulls spread across the full viewport width with left-aligned headers.</div>'
    '<div>Keep only Thread chat prose centered at 780–820 px, collapse Claude (SDK) and Claude (CLI) into one expandable provider row, and unify + Add provider across all 11 t3code engines.</div>'
    '<div>Default new threads to Full Access so local builds and tests run without friction while keeping Supervised, Ask, and Plan one click away.</div>'
    '</div>'
    '<div style="display:flex;align-items:center;gap:4px;border-top:1px solid var(--line);padding-top:8px">'
    '<span class="icb" style="width:26px;height:26px" aria-label="Attach"><svg class="ic sm" aria-hidden="true"><use href="#i-clip"/></svg></span>'
    '<span class="pick" style="font-size:11.5px;color:var(--t2)">Opus 5.5<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="pick" style="font-size:11.5px;color:var(--t2)"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg>High</span>'
    '<span class="p591-perm" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>Full Access<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="send" style="width:28px;height:28px;border-radius:8px" role="button" aria-label="Send"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg></span>'
    '</div></div>'
    '<div style="margin-top:auto;display:flex;flex-wrap:wrap;gap:6px;align-items:center">'
    '<span class="p584-badge" style="margin-left:0">Default: Full Access · Runs all commands without restrictions</span>'
    '<span class="p584-badge" style="margin-left:0">Alts: Supervised / Ask / Plan</span>'
    '</div>'
    '</div></div></div>'

    # Card 4: Containment & Scrollbar Inset
    '<div class="tcol">'
    '<div class="cap">4. Rounded scrollbar inset · wrapped PR branch · single OS Skills banner + unclipped bar</div>'
    '<div class="p591-vp"><div class="p591-fluid">'
    '<div class="p591-scroll-card">'
    '<div style="padding:6px 10px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;background:var(--bg)">'
    '<b style="font-size:11.5px;font-weight:500;color:var(--t1)">Rounded outer clip (overflow: hidden)</b>'
    '<span class="p584-badge" style="margin-left:0">Inner overflow-y: auto</span>'
    '</div>'
    '<div class="p591-scroll-in">'
    '<div class="p591-scroll-row"><span>scrollbar stays inside 12px radius</span><span class="p584-badge" style="margin-left:0">0 corner bleed</span></div>'
    '<div class="p591-scroll-row"><span>border-radius + overflow: hidden on card</span><span class="p584-badge" style="margin-left:0">clipped cleanly</span></div>'
    '<div class="p591-scroll-row"><span>scroll container inset inside border</span><span class="p584-badge" style="margin-left:0">macOS / WebKit</span></div>'
    '</div></div>'
    '<div class="p591-branch-cell">'
    '<div style="min-width:0;display:flex;flex-direction:column;gap:2px">'
    '<span style="font-size:11px;color:var(--t3)">PR branch cell (min-width: 0; overflow-wrap: anywhere)</span>'
    '<span class="p591-branch-txt">dependabot/npm_and_yarn/web/minimatch-11.0.10 → main</span>'
    '</div>'
    '<span class="p584-badge" style="margin-left:0">#412</span>'
    '</div>'
    '<div class="p591-banner">'
    '<span>macOS · Local skill runtime active (1 OS-matched banner; zero Windows hints)</span>'
    '<span class="p584-badge" style="margin-left:0">max 1</span>'
    '</div>'
    '<div class="p591-actbar" style="margin-top:auto;border-top:1px solid var(--line);padding-top:8px">'
    '<span class="p591-ghost">Discard</span>'
    '<span class="p591-ghost">Roll back</span>'
    '<span class="p591-ghost">Review update</span>'
    '<span class="p591-btn">Save</span>'
    '</div>'
    '</div></div></div>'

    '</div></div></div></section>'
)


def main():
    src = open(ENG_PATH, encoding="utf-8").read()
    out = src
    changes = 0

    if CSS_MARKER not in out:
        out, n = rep_once(out, CSS_ANCHOR, CSS_BLOCK)
        changes += n

    if WAVE3_HEAD_OLD in out:
        out, n = rep_once(out, WAVE3_HEAD_OLD, WAVE3_HEAD_NEW)
        changes += n

    if WAVE3_P_OLD in out:
        out, n = rep_once(out, WAVE3_P_OLD, WAVE3_P_NEW)
        changes += n

    if WAVE3_CARD2_OLD in out:
        out, n = rep_once(out, WAVE3_CARD2_OLD, WAVE3_CARD2_NEW)
        changes += n

    if '#shell-wave4-fluid-providers' not in out:
        out, n = rep_once(out, TOC_OLD, TOC_NEW)
        changes += n
        wave3_sec = extract_section(out, "shell-wave3-polish")
        out, n = rep_once(out, wave3_sec, wave3_sec + WAVE4_SECTION)
        changes += n

    total_sections, byte_len = check_html_file(
        "engineer-designs.html",
        src,
        out,
        ("shell-wave3-polish", "shell-wave4-fluid-providers"),
    )

    if DRY:
        print(
            f"DRY RUN OK: {changes} pending changes, {total_sections} sections, "
            f"0 duplicates, balanced HTML, {byte_len} B."
        )
        return

    with open(ENG_PATH, "w", encoding="utf-8") as f:
        f.write(out)
    print(
        f"APPLIED OK: {changes} changes applied, {total_sections} sections, "
        f"0 duplicates, balanced HTML, {byte_len} B."
    )


if __name__ == "__main__":
    main()
