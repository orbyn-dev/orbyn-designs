#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 587: Full In-Place Audit & Sync of compute-designs.html & recap-designs.html
against shipped orbyn-compute (#28, #29), orbyn-recap (Pass 582, UX-001..UX-005),
and briefs/orbyn-house-rules.md.
Idempotent; supports --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMP_PATH = os.path.join(ROOT, "artifacts", "compute-designs.html")
RCP_PATH = os.path.join(ROOT, "artifacts", "recap-designs.html")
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


def rep_if(s, old, new, expected_count=1):
    """Idempotent exact-count string replacement."""
    if old not in s:
        assert new in s, ("missing both old and new", old[:90])
        return s
    cnt = s.count(old)
    assert cnt == expected_count, ("count mismatch", old[:90], cnt, expected_count)
    return s.replace(old, new)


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


def check_html_file(label, out):
    assert len(out.encode("utf-8")) < MAX_BYTES, f"{label}: exceeded size guard: {len(out)}"
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    for sid in all_ids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)
    full_b = bal(out)
    assert full_b == 0, (label, "unbalanced full HTML", full_b)
    return len(all_ids)


# ==============================================================================
# 1. Compute Designs (orbyn-compute #28, #29 & house rules)
# ==============================================================================
CMP_PATCHES = [
    # 1a. Light tokens (--amber-text #8f5004, --red #c22020)
    (
        "--amber:#c2710a;--amber-text:#9a5705;--amber-bg:rgba(245,158,11,.07);--amber-line:rgba(217,119,6,.32);\n"
        "  --red:#d42a2a;--red-bg:rgba(239,68,68,.07);--danger-bg:#d42a2a;--on-red:#fff;",
        "--amber:#c2710a;--amber-text:#8f5004;--amber-bg:rgba(245,158,11,.07);--amber-line:rgba(217,119,6,.32);\n"
        "  --red:#c22020;--red-bg:rgba(239,68,68,.07);--danger-bg:#d42a2a;--on-red:#fff;",
        1,
    ),
    # 1b. font-variant-ligatures: none on .mono, .term, .term-output
    (
        ".mono{font-family:var(--mono);font-size:11.5px;font-variant-numeric:tabular-nums}",
        ".mono{font-family:var(--mono);font-size:11.5px;font-variant-numeric:tabular-nums;font-variant-ligatures:none}",
        1,
    ),
    (
        ".term{font-family:var(--mono);font-size:11.5px;line-height:1.6;color:var(--t2);background:var(--raise);border:1px solid var(--line);border-radius:10px;padding:10px 12px;white-space:pre-wrap;margin:0}",
        ".term{font-family:var(--mono);font-size:11.5px;font-variant-ligatures:none;line-height:1.6;color:var(--t2);background:var(--raise);border:1px solid var(--line);border-radius:10px;padding:10px 12px;white-space:pre-wrap;margin:0}",
        1,
    ),
    (
        ".term-output{margin:0;padding:12px;border-radius:8px;background:#0d1016;color:#e6edf3;border:1px solid rgba(255,255,255,.12);font-family:var(--mono);font-size:12px;line-height:1.5;white-space:pre-wrap}",
        ".term-output{margin:0;padding:12px;border-radius:8px;background:#0d1016;color:#e6edf3;border:1px solid rgba(255,255,255,.12);font-family:var(--mono);font-variant-ligatures:none;font-size:12px;line-height:1.5;white-space:pre-wrap}",
        1,
    ),
    # 2a. #compute-shell & #compute-fleet-wide header (drop .sub, match FleetView Live + Refresh)
    (
        '<div class="ph"><h3>Fleet</h3><span class="sub">3 nodes registered · 2 ready</span><div class="acts"><span class="ghost"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span><span class="btn"><svg class="ic sm"><use href="#i-plus"/></svg>Run Encrypted Job</span></div></div>',
        '<div class="ph"><h3>Fleet</h3><div class="acts"><span class="pillx on"><span class="dot on"></span>Live</span><span class="ghost"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span></div></div>',
        2,
    ),
    # 2b. #compute-fleet-wide table block header (orbyn-compute#28)
    (
        '<div class="bh"><b>Registered Compute Nodes</b><span>Polled every 3 s · E2E attested</span></div>',
        '<div class="bh"><b>Machines</b></div>',
        1,
    ),
    # 2c. #compute-fleet-budget header (drop .sub)
    (
        '<div class="ph"><h3>Fleet</h3><span class="sub">Editing remote budget · linux-gpu-01</span></div>',
        '<div class="ph"><h3>Fleet</h3><div class="acts"><span class="pillx on"><span class="dot on"></span>Live</span><span class="ghost"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span></div></div>',
        1,
    ),
    # 2d. #compute-fleet-compact header (drop .sub)
    (
        '<div class="ph"><h3>Fleet</h3><span class="sub">3 nodes · 2 ready</span><div class="acts"><span class="ghost sm"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span><span class="btn sm"><svg class="ic sm"><use href="#i-plus"/></svg>Run Job</span></div></div>',
        '<div class="ph"><h3>Fleet</h3><div class="acts"><span class="pillx on"><span class="dot on"></span>Live</span><span class="ghost sm"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span></div></div>',
        1,
    ),
    # 2e. #compute-machine-telemetry description, header (<=3 right controls, pills beside h3), and Less-Text rows
    (
        '<p>Inline machine rename, 4 live 2 s telemetry `.tele-card` tiles with SVG `&lt;Sparkline&gt;` (`accent`, `default`, `amber`), `Share local compute` + `Start daemon on login` toggles, and resource budget sliders capped by the local ceiling.</p>',
        '<p>Header with `Ready` and `Quiet` pills beside the title and strictly &lt;= 3 right controls (`Pause`, `Drain`, `Resume`), 4 live 2 s telemetry `.tele-card` tiles with SVG `&lt;Sparkline&gt;` (`accent`, `default`, `amber`), `Share local compute` + `Start daemon on login` toggles, and resource budget sliders capped by the local ceiling.</p>',
        1,
    ),
    (
        '          <div class="ph">\n'
        '            <h3>This Machine</h3>\n'
        '            <div class="rename-form"><span class="field">MacBook Pro (M4 Max)</span><span class="ghost sm">Rename</span></div>\n'
        '            <div class="acts"><span class="ghost"><svg class="ic sm"><use href="#i-pause"/></svg>Pause</span><span class="ghost">Drain</span></div>\n'
        '          </div>',
        '          <div class="ph">\n'
        '            <h3>This Machine</h3>\n'
        '            <span class="pillx green">Ready</span>\n'
        '            <span class="pillx amber">Quiet</span>\n'
        '            <div class="acts"><span class="ghost"><svg class="ic sm"><use href="#i-pause"/></svg>Pause</span><span class="ghost">Drain</span><span class="btn"><svg class="ic sm"><use href="#i-play"/></svg>Resume</span></div>\n'
        '          </div>',
        1,
    ),
    (
        '<div class="card-h"><h4>Role &amp; Daemon Service</h4><span class="pillx green">launchd active</span></div>\n'
        '                <div class="srow"><div class="lab2"><b>Share local compute</b><small>Accept encrypted leases from your trusted devices</small></div><span class="tgl on"></span></div>\n'
        '                <div class="srow"><div class="lab2"><b>Start daemon on login</b><small>Registers user launchd / systemd / Windows Service</small></div><span class="tgl on"></span></div>\n'
        '                <div class="srow"><div class="lab2"><b>Execution sandbox</b><small>Container isolation preferred over host process</small></div><div class="segx"><span class="on">Container</span><span>Process</span></div></div>',
        '<div class="card-h"><h4>Role &amp; Sharing</h4><span class="t3">Node &amp; Client</span></div>\n'
        '                <div class="srow"><div class="lab2"><b>Share local compute</b></div><span class="tgl on"></span></div>\n'
        '                <div class="srow"><div class="lab2"><b>Start daemon on login</b><small>launchd enabled</small></div><span class="tgl on"></span></div>\n'
        '                <div class="srow"><div class="lab2"><b>Sandbox Isolation</b></div><div class="segx"><span class="on">Container</span><span>Process</span></div></div>',
        1,
    ),
    (
        '<div class="card-h"><h4>Active Resource Budget</h4><span class="t3 mono">ceiling 14c · 48 GiB</span></div>',
        '<div class="card-h"><h4>Active Resource Budget</h4><span class="t3 mono">Max 14c · 48 GiB</span></div>',
        1,
    ),
    # 2f. #compute-machine-schedule-cas header & Less-Text CAS card
    (
        '<div class="ph"><h3>This Machine · Schedule &amp; Storage</h3><span class="sub">MacBook Pro (M4 Max)</span></div>',
        '<div class="ph"><h3>This Machine</h3><span class="pillx green">Ready</span><span class="pillx amber">Quiet</span><div class="acts"><span class="ghost"><svg class="ic sm"><use href="#i-pause"/></svg>Pause</span><span class="ghost">Drain</span><span class="btn"><svg class="ic sm"><use href="#i-play"/></svg>Resume</span></div></div>',
        1,
    ),
    (
        '<span class="t3" style="font-size:12px">Currently inside quiet hours · non-urgent jobs paused</span>',
        '<span class="t3" style="font-size:12px">Quiet hours active</span>',
        1,
    ),
    (
        '<small class="t3">Last prune reclaimed 640 MiB across 148 expired blobs.</small>',
        '<div class="kv"><span>Blobs</span><b class="mono">148</b></div>',
        1,
    ),
    # 2g. #compute-jobs-master-detail header (drop .sub, Run Job)
    (
        '<div class="ph"><h3>Jobs &amp; Logs</h3><span class="sub">E2E encrypted payloads &amp; artifacts</span><div class="acts"><span class="ghost"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span><span class="btn"><svg class="ic sm"><use href="#i-plus"/></svg>Run Encrypted Job</span></div></div>',
        '<div class="ph"><h3>Jobs &amp; Logs</h3><div class="acts"><span class="field mono" style="height:28px;width:110px">job_...</span><span class="ghost"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span><span class="btn"><svg class="ic sm"><use href="#i-plus"/></svg>Run Job</span></div></div>',
        1,
    ),
    # 2h. #compute-jobs-run-modal (drop modal subtitle per orbyn-compute#28)
    (
        '<div><h4>Run Encrypted Job</h4><p>Envelope-encrypted locally before dispatch to Compute Hub.</p></div>',
        '<div><h4>Run Encrypted Job</h4></div>',
        1,
    ),
    # 2i. #compute-settings-account & #compute-settings-appearance-mcp headers (drop .sub)
    (
        '<div class="ph"><h3>Settings</h3><span class="sub">Desktop engine · OS keychain keys</span></div>',
        '<div class="ph"><h3>Account</h3></div>',
        1,
    ),
    (
        '<div class="ph"><h3>Settings</h3><span class="sub">Appearance &amp; MCP &amp; Agents</span></div>',
        '<div class="ph"><h3>Appearance &amp; MCP</h3></div>',
        1,
    ),
    # 2j. #compute-web-dashboard (drop .sub, Less-Text copy matching orbyn-compute#28)
    (
        '<div class="ph"><h3>Fleet</h3><span class="sub">Web Dashboard · read &amp; node controls only</span><div class="acts"><span class="ghost"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span></div></div>',
        '<div class="ph"><h3>Fleet</h3><div class="acts"><span class="pillx on"><span class="dot on"></span>Live</span><span class="ghost"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span></div></div>',
        1,
    ),
    (
        '<small class="t3">Token lives in memory only and is cleared on disconnect or tab close.</small>',
        '<small class="t3">Memory only · clears on tab close</small>',
        1,
    ),
    (
        '<span class="t2">Job payloads, logs, and artifacts never expose keys to the browser. Decrypt locally in the Desktop app or CLI.</span>',
        '<span class="t2">Decrypts locally in Desktop or CLI.</span>',
        1,
    ),
    # 3. #compute-responsive-mobile: promote Planned -> Beta & align breakpoints with docs/design-handoff.md
    (
        '<h2>Responsive · 768 to 390<span class="pill planned">Planned</span></h2>\n'
        '    <p>6-viewport responsive contracts for Orbyn Compute: &lt;= 767 px auto-collapsed slide-over drawer + scrim with 2 px focus clearance, &lt;= 820 px stacked <code>Jobs &amp; Logs</code> (<code>.jobs-grid</code> + wrapping <code>.ph .acts</code>), &lt;= 560 px stacked <code>This Machine</code> resource sliders, horizontal mobile <code>Settings</code> strip with <code>overflow-wrap: anywhere</code>, and 390×844 safe-area <code>TerminalDrawer</code> / <code>RunJobModal</code> sheets.</p>',
        '<h2>Responsive · 768 to 390<span class="pill beta">Beta</span></h2>\n'
        '    <p>6-viewport responsive contracts shipped in <code>orbyn-compute#29</code>: &lt;= 767 px auto-collapsed slide-over drawer + scrim with 2 px focus clearance, &lt;= 860 px stacked <code>Jobs &amp; Logs</code> (<code>.split.jobs-split</code> + <code>@container (max-width: 640px)</code> <code>.shards-table</code>), &lt;= 640 px stacked <code>This Machine</code> sliders (<code>.srow:not(.srow-toggle)</code> + <code>.slider-row</code>), &lt;= 767 px wrapped <code>Settings</code> tabs (<code>.settings-nav-tabs</code>) + <code>.path-wrap</code>, <code>@container (max-width: 719px)</code> <code>FleetView</code> cards, and 390×844 safe-area sheets.</p>',
        1,
    ),
    (
        '<span class="c584-cap">&lt;= 820 px · Stacked Jobs &amp; Logs (.jobs-grid + wrapping .ph .acts)</span>',
        '<span class="c584-cap">&lt;= 860 px · Stacked Jobs &amp; Logs (.split.jobs-split + @container 640 px shards)</span>',
        1,
    ),
    (
        '<div class="acts"><span class="ghost sm"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span><span class="btn sm"><svg class="ic sm"><use href="#i-plus"/></svg>Run Encrypted Job</span></div>',
        '<div class="acts"><span class="ghost sm"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span><span class="btn sm"><svg class="ic sm"><use href="#i-plus"/></svg>Run Job</span></div>',
        1,
    ),
    (
        '<span class="c584-cap">&lt;= 560 px · Stacked This Machine resource sliders</span>',
        '<span class="c584-cap">&lt;= 640 px · Stacked This Machine sliders (.srow + .slider-row)</span>',
        1,
    ),
    (
        '<span class="c584-cap">&lt;= 767 px · Horizontal Settings strip + wrapped paths</span>',
        '<span class="c584-cap">&lt;= 767 px · Wrapped Settings tabs (.settings-nav-tabs) + .path-wrap</span>',
        1,
    ),
    # 4. #compute-tokens-and-icons & footer note
    (
        '<div class="sw-row"><span class="sw-chip" style="background:#c2710a"></span><span class="mono">--amber #c2710a · --red #d42a2a</span></div>',
        '<div class="sw-row"><span class="sw-chip" style="background:#c22020"></span><span class="mono">--amber #c2710a · --amber-text #8f5004 · --red #c22020</span></div>',
        1,
    ),
    (
        'All 13 Orbyn Compute frames tagged Beta and synchronized with desktop/src/ and assets/compute-logo/.',
        'All 14 Orbyn Compute frames tagged Beta and synchronized with desktop/src/ and assets/compute-logo/.',
        1,
    ),
]


# ==============================================================================
# 2. Recap Designs (orbyn-recap Pass 582 & UX-001..UX-005)
# ==============================================================================
OLD_CAL_STATS = (
    '<text class="pft" x="72" y="617.6" font-size="60" font-weight="500" letter-spacing="-0.03em">1,853</text>'
    '<text class="pfm" x="72" y="661.8" font-size="34" font-weight="400">contributions</text>'
    '<text class="pft" x="384" y="617.6" font-size="60" font-weight="500" letter-spacing="-0.03em">241</text>'
    '<text class="pfm" x="384" y="661.8" font-size="34" font-weight="400">active days</text>'
    '<text class="pft" x="696" y="617.6" font-size="60" font-weight="500" letter-spacing="-0.03em">50 days</text>'
    '<text class="pfm" x="696" y="661.8" font-size="34" font-weight="400">longest streak</text>'
    '<text class="pft" x="72" y="745.4" font-size="60" font-weight="500" letter-spacing="-0.03em">130</text>'
    '<text class="pfm" x="72" y="789.6" font-size="34" font-weight="400">pull requests</text>'
    '<text class="pft" x="384" y="745.4" font-size="60" font-weight="500" letter-spacing="-0.03em">200</text>'
    '<text class="pfm" x="384" y="789.6" font-size="34" font-weight="400">reviews</text>'
    '<text class="pfhl" x="696" y="745.4" font-size="60" font-weight="500" letter-spacing="-0.03em">Nov 17</text>'
    '<text class="pfm" x="696" y="789.6" font-size="34" font-weight="400">busiest day</text>'
)

NEW_CAL_STATS = (
    '<text class="pft" x="72" y="617.6" font-size="60" font-weight="500" letter-spacing="-0.03em">1,853</text>'
    '<text class="pfm" x="72" y="661.8" font-size="34" font-weight="400">contributions</text>'
    '<text class="pft" x="384" y="617.6" font-size="60" font-weight="500" letter-spacing="-0.03em">241</text>'
    '<text class="pfm" x="384" y="661.8" font-size="34" font-weight="400">active days</text>'
    '<text class="pft" x="696" y="617.6" font-size="60" font-weight="500" letter-spacing="-0.03em">50 days</text>'
    '<text class="pfm" x="696" y="661.8" font-size="34" font-weight="400">longest streak</text>'
    '<text class="pft" x="72" y="745.4" font-size="48" font-weight="500" letter-spacing="-0.024em">TypeScript</text>'
    '<text class="pfm" x="72" y="789.6" font-size="34" font-weight="400">top language</text>'
    '<text class="pft" x="384" y="745.4" font-size="60" font-weight="500" letter-spacing="-0.03em">Jun</text>'
    '<text class="pfm" x="384" y="789.6" font-size="34" font-weight="400">peak month</text>'
    '<text class="pft" x="696" y="745.4" font-size="60" font-weight="500" letter-spacing="-0.03em">130</text>'
    '<text class="pfm" x="696" y="789.6" font-size="34" font-weight="400">pull requests</text>'
)

OLD_LANG_POST = (
    '<rect x="72" y="1106" width="24" height="24" rx="5" fill="#3178c6"/>'
    '<text class="pft" x="108" y="1129" font-size="34" font-weight="400">TypeScript</text>'
    '<text class="pfm mn" x="372" y="1129" font-size="34" font-weight="400" text-anchor="end">47%</text>'
    '<rect x="384" y="1106" width="24" height="24" rx="5" fill="#dea584"/>'
    '<text class="pft" x="420" y="1129" font-size="34" font-weight="400">Rust</text>'
    '<text class="pfm mn" x="684" y="1129" font-size="34" font-weight="400" text-anchor="end">21%</text>'
    '<rect x="696" y="1106" width="24" height="24" rx="5" fill="#3572a5"/>'
    '<text class="pft" x="732" y="1129" font-size="34" font-weight="400">Python</text>'
    '<text class="pfm mn" x="996" y="1129" font-size="34" font-weight="400" text-anchor="end">14%</text>'
    '<rect x="72" y="1156" width="24" height="24" rx="5" fill="#00add8"/>'
    '<text class="pft" x="108" y="1179" font-size="34" font-weight="400">Go</text>'
    '<text class="pfm mn" x="372" y="1179" font-size="34" font-weight="400" text-anchor="end">10%</text>'
    '<rect x="384" y="1156" width="24" height="24" rx="5" fill="#f1e05a"/>'
    '<text class="pft" x="420" y="1179" font-size="34" font-weight="400">JavaScript</text>'
    '<text class="pfm mn" x="684" y="1179" font-size="34" font-weight="400" text-anchor="end">8%</text>'
)

NEW_LANG_POST = (
    '<rect x="72" y="1106" width="24" height="24" rx="5" fill="#3178c6"/>'
    '<text class="pft" x="108" y="1129" font-size="34" font-weight="400">TypeScript</text>'
    '<text class="pfm mn" x="356" y="1129" font-size="34" font-weight="400" text-anchor="end">47%</text>'
    '<rect x="384" y="1106" width="24" height="24" rx="5" fill="#dea584"/>'
    '<text class="pft" x="420" y="1129" font-size="34" font-weight="400">Rust</text>'
    '<text class="pfm mn" x="668" y="1129" font-size="34" font-weight="400" text-anchor="end">21%</text>'
    '<rect x="696" y="1106" width="24" height="24" rx="5" fill="#3572a5"/>'
    '<text class="pft" x="732" y="1129" font-size="34" font-weight="400">Python</text>'
    '<text class="pfm mn" x="980" y="1129" font-size="34" font-weight="400" text-anchor="end">14%</text>'
    '<rect x="72" y="1156" width="24" height="24" rx="5" fill="#00add8"/>'
    '<text class="pft" x="108" y="1179" font-size="34" font-weight="400">Go</text>'
    '<text class="pfm mn" x="356" y="1179" font-size="34" font-weight="400" text-anchor="end">10%</text>'
    '<rect x="384" y="1156" width="24" height="24" rx="5" fill="#f1e05a"/>'
    '<text class="pft" x="420" y="1179" font-size="34" font-weight="400">JavaScript</text>'
    '<text class="pfm mn" x="668" y="1179" font-size="34" font-weight="400" text-anchor="end">8%</text>'
)

OLD_LANG_STORY = (
    '<rect x="72" y="1510" width="24" height="24" rx="5" fill="#3178c6"/>'
    '<text class="pft" x="108" y="1533" font-size="34" font-weight="400">TypeScript</text>'
    '<text class="pfm mn" x="372" y="1533" font-size="34" font-weight="400" text-anchor="end">47%</text>'
    '<rect x="384" y="1510" width="24" height="24" rx="5" fill="#dea584"/>'
    '<text class="pft" x="420" y="1533" font-size="34" font-weight="400">Rust</text>'
    '<text class="pfm mn" x="684" y="1533" font-size="34" font-weight="400" text-anchor="end">21%</text>'
    '<rect x="696" y="1510" width="24" height="24" rx="5" fill="#3572a5"/>'
    '<text class="pft" x="732" y="1533" font-size="34" font-weight="400">Python</text>'
    '<text class="pfm mn" x="996" y="1533" font-size="34" font-weight="400" text-anchor="end">14%</text>'
    '<rect x="72" y="1560" width="24" height="24" rx="5" fill="#00add8"/>'
    '<text class="pft" x="108" y="1583" font-size="34" font-weight="400">Go</text>'
    '<text class="pfm mn" x="372" y="1583" font-size="34" font-weight="400" text-anchor="end">10%</text>'
    '<rect x="384" y="1560" width="24" height="24" rx="5" fill="#f1e05a"/>'
    '<text class="pft" x="420" y="1583" font-size="34" font-weight="400">JavaScript</text>'
    '<text class="pfm mn" x="684" y="1583" font-size="34" font-weight="400" text-anchor="end">8%</text>'
)

NEW_LANG_STORY = (
    '<rect x="72" y="1510" width="24" height="24" rx="5" fill="#3178c6"/>'
    '<text class="pft" x="108" y="1533" font-size="34" font-weight="400">TypeScript</text>'
    '<text class="pfm mn" x="356" y="1533" font-size="34" font-weight="400" text-anchor="end">47%</text>'
    '<rect x="384" y="1510" width="24" height="24" rx="5" fill="#dea584"/>'
    '<text class="pft" x="420" y="1533" font-size="34" font-weight="400">Rust</text>'
    '<text class="pfm mn" x="668" y="1533" font-size="34" font-weight="400" text-anchor="end">21%</text>'
    '<rect x="696" y="1510" width="24" height="24" rx="5" fill="#3572a5"/>'
    '<text class="pft" x="732" y="1533" font-size="34" font-weight="400">Python</text>'
    '<text class="pfm mn" x="980" y="1533" font-size="34" font-weight="400" text-anchor="end">14%</text>'
    '<rect x="72" y="1560" width="24" height="24" rx="5" fill="#00add8"/>'
    '<text class="pft" x="108" y="1583" font-size="34" font-weight="400">Go</text>'
    '<text class="pfm mn" x="356" y="1583" font-size="34" font-weight="400" text-anchor="end">10%</text>'
    '<rect x="384" y="1560" width="24" height="24" rx="5" fill="#f1e05a"/>'
    '<text class="pft" x="420" y="1583" font-size="34" font-weight="400">JavaScript</text>'
    '<text class="pfm mn" x="668" y="1583" font-size="34" font-weight="400" text-anchor="end">8%</text>'
)

RCP_PATCHES = [
    # 1. Tokens & base styles (Pass 582 + UX-001..UX-005)
    (
        '--th-bg-page:#f9f9f9;',
        '--th-bg-page:#f6f6f6;',
        2,
    ),
    (
        '--st-danger-fg:#dc2626;',
        '--st-danger-fg:#c22020;',
        2,
    ),
    (
        '--st-danger-fg:#f04848;',
        '--st-danger-fg:#f05252;',
        3,
    ),
    (
        '--st-danger-fg:hsl(4 82% 67%);',
        '--st-danger-fg:#f05252;',
        2,
    ),
    (
        '.mono{font-family:var(--mono)}',
        '.mono{font-family:var(--mono);font-variant-numeric:tabular-nums;font-variant-ligatures:none}',
        1,
    ),
    # 2. Disabled .launch/.btn 1px --th-bd-default border (UX-004)
    (
        '.launch{height:44px;min-width:112px;padding:0 24px;border:0;border-radius:12px;background:var(--hl);color:var(--th-btn-text);font-size:15px;font-weight:500;cursor:pointer;flex:none}',
        '.launch{height:44px;min-width:112px;padding:0 24px;border:1px solid transparent;border-radius:12px;background:var(--hl);color:var(--th-btn-text);font-size:15px;font-weight:500;cursor:pointer;flex:none}',
        1,
    ),
    (
        '.launch:disabled{background:var(--th-on-10);color:var(--th-text-hint);cursor:not-allowed}',
        '.launch:disabled{background:var(--th-input-bg);color:var(--th-text-hint);border-color:var(--th-bd-default);cursor:not-allowed}',
        1,
    ),
    (
        '<div class="st-note">Name is empty: --th-on-10 fill, --th-text-hint text, no pointer.</div>',
        '<div class="st-note">Name is empty: --th-input-bg fill, 1 px --th-bd-default border, --th-text-hint text, no pointer.</div>',
        1,
    ),
    (
        '.btn-dis-bordered{height:44px;padding:0 16px;border-radius:12px;border:1px solid var(--th-bd-default);background:var(--th-on-10);color:var(--th-text-hint);font-size:14px;font-weight:500;cursor:not-allowed;display:inline-flex;align-items:center;justify-content:center}',
        '.btn-dis-bordered{height:44px;padding:0 16px;border-radius:12px;border:1px solid var(--th-bd-default);background:var(--th-input-bg);color:var(--th-text-hint);font-size:14px;font-weight:500;cursor:not-allowed;display:inline-flex;align-items:center;justify-content:center}',
        1,
    ),
    # 3. Opaque docked .studio-bar with 1px top hairline across Share Studio / Summary / Card phone frames (UX-001)
    (
        '.sbar{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:12px 16px;background:var(--th-bg-page);flex:none;height:64px}',
        '.sbar{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:12px 16px;background:var(--th-bg-page);border-top:1px solid var(--th-bd-default);flex:none;height:64px}',
        1,
    ),
    (
        '.studio-bar{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:12px 16px calc(12px + env(safe-area-inset-bottom,16px));background:var(--th-bg-page);border-top:1px solid var(--th-bd-default);flex:none}',
        '.studio-bar{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:12px 16px calc(12px + env(safe-area-inset-bottom,12px));background:var(--th-bg-page);border-top:1px solid var(--th-bd-default);flex:none}',
        1,
    ),
    (
        '<div class="phin" style="margin-top:-139px;padding-top:0px">',
        '<div class="phin" style="margin-top:-158px;padding-top:0px;padding-bottom:12px">',
        1,
    ),
    (
        '<div class="sbar"><button type="button" class="pri">Share...</button><button type="button" class="ghost">Save image</button></div>',
        '<div class="studio-bar"><button type="button" class="pri">Share...</button><button type="button" class="ghost">Save image</button></div>',
        8,
    ),
    (
        'with a sticky bottom bar holding Share... and Save image and the text links at the page end.',
        'with an opaque docked <code>.studio-bar</code> (1 px top hairline) holding Share... and Save image and the text links clear above the bar.',
        1,
    ),
    # 4. Poster frames (#recap-poster-png, #recap-scene-11-summary & Calendar Post/Story SVGs): TypeScript / Jun column gutter (UX-002)
    (OLD_CAL_STATS, NEW_CAL_STATS, 34),
    (OLD_LANG_POST, NEW_LANG_POST, 30),
    (OLD_LANG_STORY, NEW_LANG_STORY, 4),
    (
        '<text class="pft" x="592" y="367.1" font-size="46" font-weight="500" letter-spacing="-0.03em">200</text>'
        '<text class="pfm" x="592" y="411.3" font-size="34" font-weight="400">reviews</text>'
        '<text class="pfhl" x="872" y="367.1" font-size="46" font-weight="500" letter-spacing="-0.03em">Nov 17</text>'
        '<text class="pfm" x="872" y="411.3" font-size="34" font-weight="400">busiest day</text>',
        '<text class="pft" x="592" y="367.1" font-size="44" font-weight="500" letter-spacing="-0.024em">TypeScript</text>'
        '<text class="pfm" x="592" y="411.3" font-size="34" font-weight="400">top language</text>'
        '<text class="pft" x="872" y="367.1" font-size="46" font-weight="500" letter-spacing="-0.03em">Jun</text>'
        '<text class="pfm" x="872" y="411.3" font-size="34" font-weight="400">peak month</text>',
        1,
    ),
    (
        '1,853 contributions, 241 active days, a 50-day longest streak, 130 pull requests, 200 reviews, busiest day Nov 17. The year as two half-years of weekly squares, the busiest day in the highlight colour. Languages (top three):',
        '1,853 contributions, 241 active days, a 50-day longest streak, top language TypeScript, peak month Jun, 130 pull requests. The year as two half-years of weekly squares, the busiest day in the highlight colour. Languages (top three):',
        1,
    ),
    (
        '1,853 contributions, 241 active days, a 50-day longest streak, 130 pull requests, 200 reviews, busiest day Nov 17. The year as 53 weeks of squares',
        '1,853 contributions, 241 active days, a 50-day longest streak, top language TypeScript, peak month Jun, 130 pull requests. The year as 53 weeks of squares',
        17,
    ),
    (
        '1,853 contributions, 241 active days, a 50-day longest streak, 130 pull requests, 200 reviews, busiest day Nov 17. The year as two half-years of weekly squares, the busiest day in the highlight colour. Languages:',
        '1,853 contributions, 241 active days, a 50-day longest streak, top language TypeScript, peak month Jun, 130 pull requests. The year as two half-years of weekly squares, the busiest day in the highlight colour. Languages:',
        2,
    ),
    # 5. Promote #recap-responsive-mobile Planned -> Beta & sync stats card with TypeScript / Jun
    (
        'section h2 .pill.planned{display:inline-flex;align-items:center;height:22px;padding:0 9px;border-radius:999px;background:transparent;border:1px solid var(--th-bd-default);color:var(--th-text-muted);font-size:11.5px;font-weight:500;letter-spacing:0;vertical-align:middle;margin-left:10px}',
        'section h2 .pill.planned,section h2 .pill.beta{display:inline-flex;align-items:center;height:22px;padding:0 9px;border-radius:999px;background:transparent;border:1px solid var(--th-bd-default);color:var(--th-text-muted);font-size:11.5px;font-weight:500;letter-spacing:0;vertical-align:middle;margin-left:10px}\n'
        'section h2 .pill.beta{background:var(--th-on-08);color:var(--th-text-title)}',
        1,
    ),
    (
        '<h2>Responsive &amp; mobile (UX-001–UX-005) <span class="pill planned">Planned</span></h2>',
        '<h2>Responsive &amp; mobile (UX-001–UX-005) <span class="pill beta">Beta</span></h2>',
        1,
    ),
    (
        '<div class="r584-stat"><b>130</b><span>pull requests</span></div><div class="r584-stat"><b>200</b><span>reviews</span></div><div class="r584-stat"><b style="color:var(--hl)">Nov 17</b><span>busiest day</span></div>',
        '<div class="r584-stat"><b style="font-size:16px">TypeScript</b><span>top language</span></div><div class="r584-stat"><b>Jun</b><span>peak month</span></div><div class="r584-stat"><b>130</b><span>pull requests</span></div>',
        1,
    ),
]


def apply_patches(src, patches):
    out = src
    for old, new, cnt in patches:
        out = rep_if(out, old, new, cnt)
    return out


def main():
    cmp_src = open(CMP_PATH, encoding="utf-8").read()
    cmp_out = apply_patches(cmp_src, CMP_PATCHES)
    cmp_cnt = check_html_file("compute-designs.html", cmp_out)

    rcp_src = open(RCP_PATH, encoding="utf-8").read()
    rcp_out = apply_patches(rcp_src, RCP_PATCHES)
    rcp_cnt = check_html_file("recap-designs.html", rcp_out)

    if DRY:
        print(f"DRY RUN OK: compute={cmp_cnt} sections, recap={rcp_cnt} sections, 0 duplicates, balanced HTML.")
        return

    with open(CMP_PATH, "w", encoding="utf-8") as f:
        f.write(cmp_out)
    with open(RCP_PATH, "w", encoding="utf-8") as f:
        f.write(rcp_out)
    print(f"APPLIED OK: compute={cmp_cnt} sections, recap={rcp_cnt} sections, 0 duplicates, balanced HTML.")


if __name__ == "__main__":
    main()
