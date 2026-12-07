#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 585: Wave 3 Live-App Visual Rules & Design Sync
- artifacts/engineer-designs.html: add #shell-wave3-polish right after #shell-responsive-matrix + TOC link
Idempotent; --dry-run."""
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


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
    return s.replace(a, b)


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


def check_html_file(label, out, expected_sids):
    assert len(out.encode("utf-8")) < MAX_BYTES, f"{label}: exceeded size guard: {len(out)}"
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    for sid in expected_sids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    return len(all_ids)


CSS_ANCHOR = ".p584-focus-row{outline:2px solid var(--t1);outline-offset:-2px;background:var(--sel);color:var(--t1)}\n</style>"
CSS_MARKER = "/* Pass 585: Wave 3 live-app polish rules */"
CSS_BLOCK = """.p584-focus-row{outline:2px solid var(--t1);outline-offset:-2px;background:var(--sel);color:var(--t1)}
/* Pass 585: Wave 3 live-app polish rules */
.p585-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;align-items:start}
.p585-vp{position:relative;height:368px;background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.p585-split-bar{display:grid;grid-template-columns:minmax(0,1fr) 236px;flex:none;height:44px;border-bottom:1px solid var(--line)}
.p585-tbar{height:44px;padding:0 10px 0 12px;display:flex;align-items:center;gap:6px;min-width:0;background:var(--main)}
.p585-tbar h3{margin:0;font-size:13px;font-weight:500;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.p585-meta{display:inline-flex;align-items:center;gap:4px;height:22px;padding:0 7px;border-radius:6px;background:var(--raise);color:var(--t2);font-family:var(--mono);font-variant-ligatures:none;font-size:11px;white-space:nowrap;flex:none}
.p585-rtabs{height:44px;padding:8px 8px 0;background:var(--bg);border-left:1px solid var(--line);display:flex;align-items:flex-end;gap:2px;min-width:0}
.p585-rctrls{margin-left:auto;display:flex;align-items:center;gap:1px;padding-bottom:5px;flex-shrink:0}
.p585-rctrls .icb{width:24px;height:24px;border-radius:6px}
.p585-split-body{display:grid;grid-template-columns:minmax(0,1fr) 236px;flex:1;min-height:0}
.p585-rpane{background:var(--main);border-left:1px solid var(--line);padding:12px 14px;display:flex;flex-direction:column;gap:8px;min-width:0}
.p585-shell{display:grid;grid-template-columns:182px minmax(0,1fr);flex:1;min-height:0}
.p585-side{background:var(--bg);border-right:1px solid var(--line);padding:10px 8px 0;display:flex;flex-direction:column;gap:1px;min-height:0;overflow:hidden}
.p585-foot-pill{height:28px;padding:0 8px;border-radius:6px;display:flex;align-items:center;gap:8px;color:var(--t2);font-size:12.5px;white-space:nowrap;flex:none}
.p585-cnt{margin-left:auto;display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:18px;padding:0 6px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2);white-space:nowrap;flex:none}
.p585-wide{background:var(--main);padding:14px 16px;display:flex;flex-direction:column;min-width:0;position:relative}
.p585-center-col{width:100%;max-width:292px;margin-inline:auto;display:flex;flex-direction:column;gap:8px;min-width:0;flex:1}
.p585-crumbs{font-size:11px;color:var(--t3);display:flex;align-items:center;gap:5px}
.p585-pg-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;padding-bottom:8px;border-bottom:1px solid var(--line)}
.p585-pg-hd b{font-size:14px;font-weight:500;color:var(--t1)}
.p585-ledger-grp{display:flex;align-items:center;gap:6px;height:22px;padding:0 8px;margin-top:6px;font-size:11px;font-weight:600;color:var(--t3);flex:none}
.p585-ledger-grp .p582-pcnt{margin-left:auto}
.p585-crew-bg{background:var(--bg);padding:16px 18px;display:flex;flex-direction:column;gap:12px;flex:1;min-height:0}
.p585-legend{display:inline-flex;align-items:center;gap:14px;font-size:11.5px;color:var(--t3);white-space:nowrap}
.p585-legend-item{display:inline-flex;align-items:center;gap:6px}
.p585-line-solid{width:18px;height:0;border-top:1.5px solid var(--t2);display:inline-block}
.p585-line-dash{width:18px;height:0;border-top:1.5px dashed var(--t3);display:inline-block}
.p585-wcard{background:var(--main);border:1px solid var(--line2);border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;gap:8px}
.p585-wcard-hd{display:flex;align-items:center;gap:8px}
.p585-wcard-hd b{font-size:13px;font-weight:500;color:var(--t1)}
.p585-st{margin-left:auto;display:inline-flex;align-items:center;height:20px;padding:0 8px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-size:11px;color:var(--t2);white-space:nowrap}
.p585-tag-row{display:flex;flex-wrap:wrap;gap:6px;font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2)}
</style>"""

TOC_OLD = '<a href="#shell-responsive-matrix">Responsive · 900 to 390</a>'
TOC_NEW = (
    '<a href="#shell-responsive-matrix">Responsive · 900 to 390</a>'
    '<a href="#shell-wave3-polish">Shell · Wave 3 rules</a>'
)

NEW_SECTION = (
    '<section id="shell-wave3-polish">'
    '<h2>Shell · Wave 3 rules <span class="pill planned">Planned</span></h2>'
    '<p>Wave 3 live-app visual polish rules across Engineering: aligned 44 px topbar and right-panel tab bar (max 3 right controls; strictly + / ⤢ / × with zero duplicate … or clipped icons), centered wide-screen measure (max-width: 960 px; margin-inline: auto across .settings-crumbs, .settings-head, and .settings-body with × anchored inside the header; 1080 px tables; 760 px Reading column), single-line Engines 1 footer pill and full readable empty project names, non-inverted Ledger sidebar hierarchy, and zero shipped Planned or “not built” UI stubs.</p>'
    '<div class="stage"><div class="app p582-stage">'
    '<div class="p585-grid">'

    # Card 1: Aligned 44px Topbar + Right-Panel Tab Bar
    '<div class="tcol">'
    '<div class="cap">1. Aligned 44 px topbar + right-panel tab bar · &lt;= 3 right controls · + / ⤢ / × only</div>'
    '<div class="p585-vp">'
    '<div class="p585-split-bar">'
    '<div class="p585-tbar">'
    '<h3>New thread</h3>'
    '<span class="p585-meta"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>main</span>'
    '<span class="p585-meta">kqa</span>'
    '<span class="p585-meta"><svg class="ic sm" aria-hidden="true"><use href="#i-link"/></svg>Linked 1</span>'
    '<div class="p582-acts">'
    '<span class="p582-git" role="button">Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="icb on" role="button" aria-label="Toggle right panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
    '<span class="icb" role="button" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
    '</div></div>'
    '<div class="p585-rtabs" role="tablist" aria-label="Panel tabs">'
    '<span class="p582-rtab on" role="tab" aria-selected="true"><span>Crew</span><span class="x" role="button" aria-label="Close Crew"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Devices</span></span>'
    '<span class="p585-rctrls">'
    '<span class="icb" role="button" aria-label="Open tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
    '<span class="icb" role="button" aria-label="Expand panel"><svg class="ic sm" aria-hidden="true"><use href="#i-max"/></svg></span>'
    '<span class="icb" role="button" aria-label="Close panel"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
    '</span>'
    '</div></div>'
    '<div class="p585-split-body">'
    '<div style="padding:16px 14px;display:flex;flex-direction:column;gap:10px">'
    '<div class="you" style="max-width:220px;font-size:12px">Sync Wave 3 shell alignment rules.</div>'
    '<div class="say" style="max-width:230px;font-size:12px">Continuous 44 px hairline across topbar and tabs.</div>'
    '<div style="margin-top:auto;display:flex;flex-wrap:wrap;gap:6px">'
    '<span class="p584-badge" style="margin-left:0">44 px shared hairline</span>'
    '<span class="p584-badge" style="margin-left:0">&lt;= 3 right controls</span>'
    '<span class="p584-badge" style="margin-left:0">Linked 1 in left group</span>'
    '</div></div>'
    '<div class="p585-rpane">'
    '<div style="font-size:12px;font-weight:500;color:var(--t1)">Right-panel controls</div>'
    '<div class="p582-kv"><span>After tabs</span><b>+ · ⤢ · × only</b></div>'
    '<div class="p582-kv"><span>Duplicate …</span><b>Removed (0)</b></div>'
    '<div class="p582-kv"><span>Right edge</span><b>8 px pad · flex-shrink: 0</b></div>'
    '<div class="p582-kv"><span>Clipped icons</span><b>0 px overflow</b></div>'
    '</div></div></div></div>'

    # Card 2: Wide-Screen Centered Settings (max-width: 960px) + Footer Pill & Empty Projects
    '<div class="tcol">'
    '<div class="cap">2. Wide-screen Settings (max-width: 960 px) · single-line Engines 1 · uncrushed projects</div>'
    '<div class="p585-vp">'
    '<div class="p585-shell">'
    '<aside class="p585-side" aria-label="Sidebar with empty projects and footer pill">'
    '<div class="p582-qjump" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
    '<div class="p582-nav" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
    '<div class="p582-proj"><span class="nm">orbyn-engineering</span><span class="p582-pcnt">2</span></div>'
    '<div class="p582-row" style="height:24px;font-size:12px"><span class="nm">Fix login redirect</span><span class="p582-dot amber"></span></div>'
    '<div class="p582-proj"><span class="nm">orbyn-planner</span><span class="p582-pcnt">0</span></div>'
    '<div class="p582-proj"><span class="nm">orbyn-compute</span><span class="p582-pcnt">0</span></div>'
    '<div class="p582-foot">'
    '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
    '<div class="p582-nav on" style="height:28px;font-size:12.5px"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
    '</div></aside>'
    '<div class="p585-wide">'
    '<div class="p585-center-col">'
    '<div class="p585-crumbs"><span>Settings</span><span>/</span><span style="color:var(--t1)">Providers</span></div>'
    '<div class="p585-pg-hd"><b>Providers</b><span class="icb" style="width:24px;height:24px;border-radius:6px" role="button" aria-label="Close Settings"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></div>'
    '<div style="font-size:11.5px;color:var(--t3)">.settings-crumbs, .settings-head (× anchored), .settings-body</div>'
    '<div class="p582-card" style="padding:8px 12px;gap:2px">'
    '<div class="p582-kv"><span>Measure</span><b>max-width: 960px; margin-inline: auto</b></div>'
    '<div class="p582-kv"><span>.set-tbl.prov</span><b>Uncollapsed (&gt;= 800 px)</b></div>'
    '<div class="p582-kv"><span>Dashboards / tables</span><b>max-width: 1080px; margin: 0 auto</b></div>'
    '<div class="p582-kv"><span>Header ×</span><b>Inside 960 px header edge</b></div>'
    '<div class="p582-kv"><span>Empty project row</span><b>Full name + quiet 0</b></div>'
    '</div></div></div></div></div></div>'

    # Card 3: Non-Inverted Ledger Mode Sidebar
    '<div class="tcol">'
    '<div class="cap">3. Non-inverted Ledger sidebar · top nav → middle triage → bottom Engines 1 + Settings</div>'
    '<div class="p585-vp">'
    '<div class="p585-shell" style="grid-template-columns:206px minmax(0,1fr)">'
    '<aside class="p585-side" aria-label="Ledger mode sidebar">'
    '<div class="p582-qjump" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
    '<div class="p582-nav" style="height:24px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
    '<div class="p582-nav" style="height:24px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
    '<div class="p582-nav" style="height:24px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
    '<div class="p582-nav" style="height:24px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
    '<div class="p582-nav" style="height:24px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>Scheduled</div>'
    '<div class="p585-ledger-grp" style="color:var(--red)"><span>Failed</span><span class="p582-pcnt">1</span></div>'
    '<div class="p582-row" style="height:24px;font-size:12px"><span class="nm">Flaky E2E shard</span><span class="p582-dot red"></span></div>'
    '<div class="p585-ledger-grp"><span>Done today</span><span class="p582-pcnt">2</span></div>'
    '<div class="p582-row" style="height:24px;font-size:12px"><span class="nm">Fix login redirect</span><span class="tm">2m</span></div>'
    '<div class="p585-ledger-grp"><span>Projects</span><span class="p582-pcnt">2</span></div>'
    '<div class="p582-row" style="height:24px;font-size:12px"><span class="nm">orbyn-engineering</span><span class="tm">2</span></div>'
    '<div class="p582-row" style="height:24px;font-size:12px"><span class="nm">orbyn-planner</span><span class="tm">0</span></div>'
    '<div class="p582-foot">'
    '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
    '<div class="p582-nav" style="height:26px;font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
    '</div></aside>'
    '<div style="padding:14px 16px;display:flex;flex-direction:column;gap:8px;min-width:0">'
    '<div style="font-size:12.5px;font-weight:500;color:var(--t1)">All 3 layout modes keep rail hierarchy</div>'
    '<div class="p582-kv"><span>Top (fixed)</span><b>Quick jump ⌘K + nav</b></div>'
    '<div class="p582-kv"><span>Middle (scroll)</span><b>Failed / Done today / Projects</b></div>'
    '<div class="p582-kv"><span>Bottom (auto)</span><b>Engines 1 + Settings</b></div>'
    '<div class="p582-kv"><span>Console mode</span><b>224 px rail · docked tabs</b></div>'
    '<div class="p582-kv"><span>Ledger mode</span><b>Triage-first scroll · never inverted</b></div>'
    '<div class="p582-kv"><span>Reading mode</span><b>Right panel hidden · 760 px col</b></div>'
    '</div></div></div></div>'

    # Card 4: Clean Crew Map Worker Card (Zero [Planned] / Stubs)
    '<div class="tcol">'
    '<div class="cap">4. Clean Crew Map worker card · real data only · zero [Planned] or “not built” stubs</div>'
    '<div class="p585-vp">'
    '<div class="p585-crew-bg">'
    '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px">'
    '<b style="font-size:13px;font-weight:500;color:var(--t1)">Crew Map</b>'
    '<div class="p585-legend" aria-label="Diagram legend">'
    '<span class="p585-legend-item"><i class="p585-line-solid"></i>started by</span>'
    '<span class="p585-legend-item"><i class="p585-line-dash"></i>talking to</span>'
    '</div></div>'
    '<div class="p585-wcard">'
    '<div class="p585-wcard-hd">'
    '<span class="p582-dot ink"></span>'
    '<b>worker-auth</b>'
    '<span class="p585-st">Stopped</span>'
    '</div>'
    '<div class="p585-tag-row"><span>claude · Stopped · sonnet · Medium · 3s · .github/workflows</span></div>'
    '<div style="display:flex;flex-direction:column">'
    '<div class="p582-kv"><span>Engine</span><b>claude</b></div>'
    '<div class="p582-kv"><span>Model</span><b>sonnet</b></div>'
    '<div class="p582-kv"><span>Effort</span><b>Medium</b></div>'
    '<div class="p582-kv"><span>Duration</span><b>3s</b></div>'
    '<div class="p582-kv"><span>Scope</span><b style="font-family:var(--mono);font-size:11.5px">.github/workflows</b></div>'
    '</div></div>'
    '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:auto">'
    '<span class="p584-badge" style="margin-left:0">0 [Planned] pills in app</span>'
    '<span class="p584-badge" style="margin-left:0">0 “not built” stub cards</span>'
    '<span class="p584-badge" style="margin-left:0">Visual legend only</span>'
    '</div></div></div></div>'

    '</div></div></div></section>'
)


def main():
    src = open(ENG_PATH, encoding="utf-8").read()
    out = src

    if CSS_MARKER not in out:
        out = rep(out, CSS_ANCHOR, CSS_BLOCK)

    if '#shell-wave3-polish' not in out:
        out = rep(out, TOC_OLD, TOC_NEW)
        target_sec = extract_section(out, "shell-responsive-matrix")
        out = rep(out, target_sec, target_sec + NEW_SECTION)

    total_sections = check_html_file(
        "engineer-designs.html",
        out,
        ("shell-responsive-matrix", "shell-wave3-polish"),
    )

    if DRY:
        print(f"DRY RUN OK: {total_sections} sections, 0 duplicates, balanced HTML.")
        return

    with open(ENG_PATH, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"APPLIED OK: {total_sections} sections, 0 duplicates, balanced HTML.")


if __name__ == "__main__":
    main()
