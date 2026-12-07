#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 584: Zero-Defect 6-Viewport Responsive Spec & Sync
- artifacts/engineer-designs.html: add #shell-responsive-matrix right after #shell-topbar-minimal + TOC link
- artifacts/compute-designs.html: add #compute-responsive-mobile right before #compute-tokens-and-icons + TOC link
- artifacts/recap-designs.html: add #recap-responsive-mobile at end + TOC link
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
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


# ==============================================================================
# 1. Engineer Designs (#shell-responsive-matrix)
# ==============================================================================
ENG_CSS_ANCHOR = ".p582-kv b{font-weight:500;color:var(--t1)}\n</style>"
ENG_CSS_MARKER = "/* Pass 584: Responsive 900 to 390 matrix */"
ENG_CSS_BLOCK = """.p582-kv b{font-weight:500;color:var(--t1)}
/* Pass 584: Responsive 900 to 390 matrix */
.p584-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;align-items:start}
.p584-vp{position:relative;height:352px;background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.p584-badge{margin-left:auto;display:inline-flex;align-items:center;height:20px;padding:0 7px;border-radius:999px;background:var(--raise);border:1px solid var(--line);color:var(--t3);font-family:var(--mono);font-size:10.5px;white-space:nowrap;flex:none}
.p584-scrim{position:absolute;top:44px;left:0;right:0;bottom:0;background:rgba(0,0,0,.22);z-index:2}
.p584-sheet-r{position:absolute;top:44px;right:0;bottom:0;width:332px;background:var(--main);border-left:1px solid var(--line2);z-index:3;display:flex;flex-direction:column;box-shadow:-8px 0 24px rgba(0,0,0,.14)}
.p584-rtabs{height:44px;padding:8px 8px 0;background:var(--bg);border-bottom:1px solid var(--line);display:flex;align-items:flex-end;gap:2px;flex:none;overflow-x:auto;scrollbar-width:none}
.p584-rtabs::-webkit-scrollbar{display:none}
.p584-rtabs .p582-rtab{flex-shrink:0}
.p584-sgrid{display:grid;grid-template-columns:168px minmax(0,1fr);flex:1;min-height:0}
.p584-srail{background:var(--bg);border-right:1px solid var(--line);padding:10px 8px;display:flex;flex-direction:column;gap:2px}
.p584-sbody{position:relative;padding:14px 18px;display:flex;flex-direction:column;gap:10px;min-width:0}
.p584-toast{position:absolute;right:16px;bottom:16px;z-index:4;background:var(--main);border:1px solid var(--line2);border-radius:10px;padding:8px 12px;box-shadow:0 8px 24px rgba(0,0,0,.16);display:flex;align-items:center;gap:8px;max-width:270px}
.p584-strip{display:flex;align-items:center;gap:6px;padding:8px 14px;border-bottom:1px solid var(--line);background:var(--bg);overflow-x:auto;scrollbar-width:none;flex:none}
.p584-strip::-webkit-scrollbar{display:none}
.p584-chip{flex-shrink:0;height:28px;padding:0 10px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--t2);font-size:12px;display:inline-flex;align-items:center;white-space:nowrap}
.p584-chip.on{background:var(--sel);border-color:var(--line2);color:var(--t1);font-weight:500}
.p584-kb-list{padding:6px 16px 12px;display:flex;flex-direction:column;overflow:hidden;flex:1}
.p584-kb-item{padding:9px 0;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:4px;min-width:0}
.p584-kb-item:last-child{border-bottom:0}
.p584-kb-r1{display:flex;align-items:center;gap:8px;min-width:0}
.p584-kb-act{font-size:12.5px;font-weight:500;color:var(--t1);flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.p584-kb-keys{display:inline-flex;align-items:center;gap:4px;flex:none}
.p584-kbd{min-width:22px;height:22px;padding:0 6px;border-radius:6px;background:var(--raise);border:1px solid var(--line2);font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t1);display:inline-grid;place-items:center;margin:0}
.p584-kb-when{font-size:11.5px;color:var(--t3);font-family:var(--mono);font-variant-ligatures:none}
.p584-mob-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;height:352px}
.p584-mob{position:relative;border:1px solid var(--line2);border-radius:12px;overflow:hidden;background:var(--main);display:flex;flex-direction:column;min-width:0}
.p584-mob-bar{height:44px;padding:0 6px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:4px;flex:none;background:var(--main)}
.p584-tap{min-width:44px;min-height:44px;border-radius:8px;display:inline-flex;align-items:center;justify-content:center;color:var(--t2);flex:none}
.p584-drawer-scrim{position:absolute;inset:0;background:rgba(0,0,0,.28);z-index:2}
.p584-drawer{position:absolute;top:0;left:0;bottom:0;width:204px;background:var(--bg);border-right:1px solid var(--line2);z-index:3;padding:8px 10px;display:flex;flex-direction:column;gap:2px}
.p584-focus-row{outline:2px solid var(--t1);outline-offset:-2px;background:var(--sel);color:var(--t1)}
</style>"""

ENG_TOC_OLD = '<a href="#shell-topbar-minimal">Top bar &amp; Less-Text Policy <span class="pill planned">Planned</span></a>'
ENG_TOC_NEW = (
    '<a href="#shell-topbar-minimal">Top bar &amp; Less-Text Policy <span class="pill planned">Planned</span></a>'
    '<a href="#shell-responsive-matrix">Responsive · 900 to 390</a>'
)

ENG_NEW_SECTION = (
    '<section id="shell-responsive-matrix">'
    '<h2>Responsive · 900 to 390 <span class="pill planned">Planned</span></h2>'
    '<p>Zero-defect 6-viewport responsive matrix (1440×900, 1280×800, 900×700, 768×900, 640×800, 390×844): overlay right panel flush at top: 44 px with non-crushed horizontal tabs, single-rail Settings (&lt;= 1080 px) with bottom-right toast, 2-row stacked Keybindings (&lt;= 720 px), and single-row 44 px mobile chrome with slide-over drawer and &gt;= 44 px tap targets.</p>'
    '<div class="stage"><div class="app p582-stage">'
    '<div class="p584-grid">'

    # Card 1: 900x700 Right Overlay (44px flush)
    '<div class="tcol">'
    '<div class="cap">900×700 · Right overlay flush at top: 44 px (0 px gap) + uncrushed tabs</div>'
    '<div class="p584-vp">'
    '<div class="p582-bar" style="padding:0 10px 0 12px">'
    '<span class="icb" aria-label="Toggle sidebar"><svg class="ic sm" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
    '<h3>Fix login redirect</h3>'
    '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>fix/login</span>'
    '<div class="p582-acts">'
    '<span class="p582-git">Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="icb on" aria-label="Right panel open"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
    '<span class="icb" aria-label="More"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
    '</div></div>'
    '<div style="padding:14px 16px;display:flex;flex-direction:column;gap:10px;opacity:.55">'
    '<div class="you" style="max-width:210px">Fix redirect to honour <code>next</code>.</div>'
    '<div class="say" style="max-width:210px">Updated <code>auth/redirect.ts</code> and 2 tests.</div>'
    '</div>'
    '<div class="p584-scrim" aria-hidden="true"></div>'
    '<aside class="p584-sheet-r" aria-label="Overlay inspector">'
    '<div class="p584-rtabs" role="tablist" aria-label="Inspector tabs">'
    '<span class="p582-rtab on" role="tab" aria-selected="true"><span>Changes</span><span class="x"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Memory</span><span class="x"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Details</span><span class="x"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Terminal</span><span class="x"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-radd" aria-label="Open tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
    '</div>'
    '<div style="padding:12px 14px;display:flex;flex-direction:column;gap:8px;font-size:12px">'
    '<div style="display:flex;align-items:center;gap:8px"><span class="p584-badge" style="margin-left:0">top: 44 px · 0 px gap</span><span class="p584-badge">flex-shrink: 0 tabs</span></div>'
    '<div class="fli on"><span class="xm m">M</span><span class="nm">auth/redirect.ts</span><span class="num">+2 −1</span></div>'
    '<div class="d2"><div class="hh2">@@ after(req)</div>'
    '<div class="l del"><i>15</i><b>−</b><code>  return &quot;/home&quot;</code></div>'
    '<div class="l add"><i>15</i><b>+</b><code>  return inside(next) ? next : &quot;/&quot;</code></div>'
    '</div></div></aside></div></div>'

    # Card 2: 900x700 Single-Rail Settings
    '<div class="tcol">'
    '<div class="cap">900×700 · Single-rail Settings (&lt;= 1080 px) + bottom-right toast</div>'
    '<div class="p584-vp">'
    '<div class="p582-bar" style="padding:0 12px">'
    '<span class="icb" aria-label="Toggle sidebar"><svg class="ic sm" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
    '<span class="ghost sm"><svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>Back</span>'
    '<h3>Settings</h3>'
    '<span class="p584-badge">App rail auto-collapsed · 660 px+</span>'
    '</div>'
    '<div class="p584-sgrid">'
    '<nav class="p584-srail" aria-label="Settings categories">'
    '<div class="p582-nav"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg>General</div>'
    '<div class="p582-nav on"><svg class="ic sm" aria-hidden="true"><use href="#i-sun"/></svg>Appearance</div>'
    '<div class="p582-nav"><svg class="ic sm" aria-hidden="true"><use href="#i-keyboard"/></svg>Keybindings</div>'
    '<div class="p582-nav"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg>Models</div>'
    '<div class="p582-nav"><svg class="ic sm" aria-hidden="true"><use href="#i-plug"/></svg>MCP</div>'
    '</nav>'
    '<div class="p584-sbody">'
    '<div style="font-size:14px;font-weight:500;color:var(--t1)">Appearance</div>'
    '<div class="p582-kv"><span>Theme</span><b>Light · Dark · Dim</b></div>'
    '<div class="p582-kv"><span>Density</span><b>Compact (28 px rows)</b></div>'
    '<div class="p582-kv"><span>Sidebar width</span><b>224 px (resizable)</b></div>'
    '<div class="p582-kv"><span>Toast anchor</span><b>Bottom-right · 16 px inset</b></div>'
    '<div class="p584-toast" role="status">'
    '<svg class="ic sm" style="color:var(--t1)" aria-hidden="true"><use href="#i-check"/></svg>'
    '<div style="display:flex;flex-direction:column;gap:1px"><b style="font-size:12px;font-weight:500;color:var(--t1)">Settings saved</b><span style="font-size:11px;color:var(--t3)">Appearance updated</span></div>'
    '</div>'
    '</div></div></div></div>'

    # Card 3: 640x800 Stacked Keybindings
    '<div class="tcol">'
    '<div class="cap">640×800 · Stacked 2-row Keybindings (&lt;= 720 px) · zero clipped keycaps</div>'
    '<div class="p584-vp">'
    '<div class="p582-bar" style="padding:0 12px">'
    '<span class="icb" aria-label="Open drawer"><svg class="ic sm" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
    '<h3>Settings</h3>'
    '<span class="p584-badge">&lt;= 720 px · 2-row list</span>'
    '</div>'
    '<div class="p584-strip" role="tablist" aria-label="Mobile settings strip">'
    '<span class="p584-chip">General</span>'
    '<span class="p584-chip">Appearance</span>'
    '<span class="p584-chip on">Keybindings</span>'
    '<span class="p584-chip">Models</span>'
    '<span class="p584-chip">MCP</span>'
    '</div>'
    '<div class="p584-kb-list">'
    '<div class="p584-kb-item"><div class="p584-kb-r1"><span class="p584-kb-act">Toggle right panel</span><span class="p584-kb-keys"><kbd class="p584-kbd">⌘</kbd><kbd class="p584-kbd">\\</kbd><span class="ghost sm">Edit</span></span></div><span class="p584-kb-when">When: Workspace · global</span></div>'
    '<div class="p584-kb-item"><div class="p584-kb-r1"><span class="p584-kb-act">Command palette</span><span class="p584-kb-keys"><kbd class="p584-kbd">⇧</kbd><kbd class="p584-kbd">⌘</kbd><kbd class="p584-kbd">P</kbd><span class="ghost sm">Edit</span></span></div><span class="p584-kb-when">When: Everywhere</span></div>'
    '<div class="p584-kb-item"><div class="p584-kb-r1"><span class="p584-kb-act">Quick jump</span><span class="p584-kb-keys"><kbd class="p584-kbd">⌘</kbd><kbd class="p584-kbd">K</kbd><span class="ghost sm">Edit</span></span></div><span class="p584-kb-when">When: Workspace · not in input</span></div>'
    '<div class="p584-kb-item"><div class="p584-kb-r1"><span class="p584-kb-act">New thread</span><span class="p584-kb-keys"><kbd class="p584-kbd">⌘</kbd><kbd class="p584-kbd">N</kbd><span class="ghost sm">Edit</span></span></div><span class="p584-kb-when">When: Project active</span></div>'
    '</div></div></div>'

    # Card 4: 390x844 Mobile Shell & Drawer
    '<div class="tcol">'
    '<div class="cap">390×844 · Single-row 44 px topbar + slide-over drawer + &gt;= 44 px tap targets</div>'
    '<div class="p584-mob-pair">'
    '<div class="p584-mob">'
    '<div class="p584-mob-bar">'
    '<span class="p584-tap" role="button" aria-label="Open navigation"><svg class="ic sm" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
    '<b style="font-size:13px;font-weight:500;color:var(--t1);flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Fix login redirect</b>'
    '<span class="p584-tap" style="min-width:44px;padding:0 6px;font-size:12px;gap:4px" role="button">Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="p584-tap" role="button" aria-label="Right panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
    '</div>'
    '<div style="padding:10px 12px;display:flex;flex-direction:column;gap:8px;flex:1">'
    '<span class="p584-badge" style="margin-left:0;width:max-content">&lt; 420 px · project chip hidden</span>'
    '<div class="you" style="font-size:12px">Fix redirect to use <code>next</code>.</div>'
    '<div class="say" style="font-size:12px">Updated <code>auth/redirect.ts</code>.</div>'
    '</div>'
    '<div style="border-top:1px solid var(--line);padding:8px 10px 12px;background:var(--main);display:flex;align-items:center;gap:8px">'
    '<span style="flex:1;font-size:12px;color:var(--t3)">Reply…</span>'
    '<span class="btn" style="min-width:44px;min-height:44px;padding:0 12px;border-radius:10px" role="button">Send</span>'
    '</div></div>'

    '<div class="p584-mob">'
    '<div class="p584-mob-bar" style="opacity:.4"><span class="p584-tap"><svg class="ic sm" aria-hidden="true"><use href="#i-sidebar"/></svg></span><b style="font-size:13px;font-weight:500">Fix login redirect</b></div>'
    '<div class="p584-drawer-scrim" aria-hidden="true"></div>'
    '<aside class="p584-drawer" aria-label="Mobile navigation drawer">'
    '<div style="padding:2px;display:flex;flex-direction:column;gap:2px;flex:1">'
    '<div class="p582-qjump" style="min-height:44px;margin-bottom:4px"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
    '<div class="p582-nav" style="min-height:44px"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
    '<div class="p582-proj" style="margin-top:4px"><span class="nm">orbyn-engineering</span><span class="p582-pcnt">2</span></div>'
    '<div class="p582-row p584-focus-row" style="min-height:44px"><span class="nm">Fix login redirect</span><span class="p582-dot amber"></span></div>'
    '<div class="p582-row" style="min-height:44px"><span class="nm">Project icon picker</span><span class="p582-dot ink"></span></div>'
    '<div style="margin-top:auto;border-top:1px solid var(--line);padding-top:6px">'
    '<div class="p582-nav" style="min-height:44px"><svg class="ic sm" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
    '<div style="font-size:10.5px;color:var(--t3);padding:2px 8px">2 px clearance · Esc · focus return</div>'
    '</div></div></aside></div>'
    '</div></div>'

    '</div></div></div></section>'
)


# ==============================================================================
# 2. Compute Designs (#compute-responsive-mobile)
# ==============================================================================
CMP_CSS_ANCHOR = ".pair-code-value{font-size:16px;font-weight:500;letter-spacing:.08em;color:var(--t1);background:var(--main);border:1px solid var(--line);border-radius:8px;padding:4px 10px}\n</style>"
CMP_CSS_MARKER = "/* Pass 584: Compute responsive & mobile matrix */"
CMP_CSS_BLOCK = """.pair-code-value{font-size:16px;font-weight:500;letter-spacing:.08em;color:var(--t1);background:var(--main);border:1px solid var(--line);border-radius:8px;padding:4px 10px}
/* Pass 584: Compute responsive & mobile matrix */
.pill.planned{display:inline-flex;align-items:center;height:22px;padding:0 9px;border-radius:999px;background:transparent;border:1px solid var(--rule);color:var(--ink3);font-size:11.5px;font-weight:500;letter-spacing:0;white-space:nowrap}
.c584-row1{display:grid;grid-template-columns:390px minmax(0,1fr);gap:20px;align-items:start}
.c584-row2{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;align-items:start}
.c584-col{display:flex;flex-direction:column;gap:8px;min-width:0}
.c584-cap{font-size:12px;color:var(--t3)}
.c584-frame{position:relative;border:1px solid var(--line2);border-radius:12px;background:var(--main);overflow:hidden;display:flex;flex-direction:column;min-width:0}
.c584-bar{height:44px;padding:0 10px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px;background:var(--main);flex:none}
.c584-tap{min-width:44px;min-height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;color:var(--t2);flex:none}
.c584-scrim{position:absolute;inset:0;background:rgba(0,0,0,.3);z-index:2}
.c584-drawer{position:absolute;top:0;left:0;bottom:0;width:224px;background:var(--bg);border-right:1px solid var(--line2);z-index:3;padding:10px 8px;display:flex;flex-direction:column;gap:2px}
.c584-focus{outline:2px solid var(--t1);outline-offset:-2px;background:var(--sel);color:var(--t1)}
.c584-stack-slider{display:flex;flex-direction:column;gap:6px;padding:8px 0;border-top:1px solid var(--line);min-width:0}
.c584-stack-slider:first-of-type{border-top:0}
.c584-stack-top{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:12px;color:var(--t2)}
.c584-stack-top b{font-family:var(--mono);color:var(--t1);font-weight:500}
.c584-strip{display:flex;align-items:center;gap:6px;padding:8px 12px;border-bottom:1px solid var(--line);background:var(--bg);overflow-x:auto;scrollbar-width:none;flex:none}
.c584-strip::-webkit-scrollbar{display:none}
.c584-chip{flex-shrink:0;min-height:36px;padding:0 11px;border-radius:999px;border:1px solid var(--line);color:var(--t2);font-size:12px;display:inline-flex;align-items:center;white-space:nowrap}
.c584-chip.on{background:var(--sel);border-color:var(--line2);color:var(--t1);font-weight:500}
.c584-wrap-path{font-family:var(--mono);font-size:11px;color:var(--t3);overflow-wrap:anywhere;word-break:break-word}
.c584-sheet{margin-top:auto;background:var(--main);border-top:1px solid var(--line2);border-radius:16px 16px 0 0;box-shadow:0 -8px 24px rgba(0,0,0,.22);display:flex;flex-direction:column;z-index:3}
.c584-grab{width:36px;height:4px;border-radius:999px;background:var(--line2);margin:8px auto 4px}
.c584-safe-bar{background:var(--main);border-top:1px solid var(--line);padding:10px 12px 18px;display:flex;align-items:center;gap:8px}
</style>"""

CMP_TOC_OLD = '        <a href="#compute-tokens-and-icons">Tokens, Icons &amp; Marks</a>'
CMP_TOC_NEW = (
    '        <a href="#compute-responsive-mobile">Responsive · 768 to 390</a>\n'
    '        <a href="#compute-tokens-and-icons">Tokens, Icons &amp; Marks</a>'
)

CMP_ANCHOR = '  <p class="group-h">Design Tokens, Inline Icons &amp; Official Brand Marks</p>'
CMP_NEW_SECTION = (
    '  <p class="group-h">Responsive &amp; Mobile Matrix</p>\n\n'
    '  <section id="compute-responsive-mobile">\n'
    '    <h2>Responsive · 768 to 390<span class="pill planned">Planned</span></h2>\n'
    '    <p>6-viewport responsive contracts for Orbyn Compute: &lt;= 767 px auto-collapsed slide-over drawer + scrim with 2 px focus clearance, &lt;= 820 px stacked <code>Jobs &amp; Logs</code> (<code>.jobs-grid</code> + wrapping <code>.ph .acts</code>), &lt;= 560 px stacked <code>This Machine</code> resource sliders, horizontal mobile <code>Settings</code> strip with <code>overflow-wrap: anywhere</code>, and 390×844 safe-area <code>TerminalDrawer</code> / <code>RunJobModal</code> sheets.</p>\n'
    '    <div class="stage">\n'
    '      <div class="app sheetonly">\n'
    '        <div class="sheetpad">\n'
    '          <div class="c584-row1">\n'
    '            <div class="c584-col">\n'
    '              <span class="c584-cap">&lt;= 767 px · Auto-collapsed slide-over drawer + scrim (2 px focus clearance)</span>\n'
    '              <div class="c584-frame" style="height:404px">\n'
    '                <div class="c584-bar" style="opacity:.45"><span class="c584-tap"><svg class="ic"><use href="#i-sidebar"/></svg></span><b style="font-size:15px">Fleet</b></div>\n'
    '                <div style="padding:14px;display:grid;grid-template-columns:1fr 1fr;gap:10px;opacity:.4"><div class="stat"><small>Nodes</small><b>3</b></div><div class="stat"><small>Ready</small><b>2</b></div></div>\n'
    '                <div class="c584-scrim" aria-hidden="true"></div>\n'
    '                <aside class="c584-drawer" aria-label="Mobile compute drawer">\n'
    '                  <div style="padding:2px;display:flex;flex-direction:column;gap:2px;flex:1">\n'
    '                    <div class="search" style="min-height:44px"><svg class="ic sm"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>\n'
    '                    <div class="nav c584-focus" style="min-height:44px"><svg class="ic"><use href="#i-cpu"/></svg><span class="lbl">Fleet</span><span class="n">3</span></div>\n'
    '                    <div class="nav" style="min-height:44px"><svg class="ic"><use href="#i-laptop"/></svg><span class="lbl">This Machine</span><span class="dot green" style="margin-left:auto"></span></div>\n'
    '                    <div class="nav" style="min-height:44px"><svg class="ic"><use href="#i-term"/></svg><span class="lbl">Jobs &amp; Logs</span><span class="n">4</span></div>\n'
    '                    <div class="nav bottom" style="min-height:44px;border-top:1px solid var(--line);border-radius:0;padding-top:6px"><svg class="ic"><use href="#i-gear"/></svg><span class="lbl">Settings</span></div>\n'
    '                  </div>\n'
    '                </aside>\n'
    '              </div>\n'
    '            </div>\n'
    '            <div class="c584-col">\n'
    '              <span class="c584-cap">&lt;= 820 px · Stacked Jobs &amp; Logs (.jobs-grid + wrapping .ph .acts)</span>\n'
    '              <div class="c584-frame" style="height:404px">\n'
    '                <div class="ph" style="min-height:44px;padding:10px 16px;border-bottom:1px solid var(--line)">\n'
    '                  <h3 style="font-size:17px">Jobs &amp; Logs</h3>\n'
    '                  <div class="acts"><span class="ghost sm"><svg class="ic sm"><use href="#i-refresh"/></svg>Refresh</span><span class="btn sm"><svg class="ic sm"><use href="#i-plus"/></svg>Run Encrypted Job</span></div>\n'
    '                </div>\n'
    '                <div class="queue-bar" style="padding:8px 16px"><div class="queue-bar-stats"><span class="pillx green"><i class="dot green"></i>Active</span><span class="mono t2">2 / 32 queued</span></div><span class="ghost sm">Pause Queue</span></div>\n'
    '                <div style="padding:12px 16px;display:flex;flex-direction:column;gap:10px;flex:1;overflow:hidden">\n'
    '                  <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">\n'
    '                    <div class="job-item on" style="border:1px solid var(--line2)"><div class="job-item-top"><span class="mono">4a91f20c</span><span class="pillx green">Running</span></div><span class="t3" style="font-size:11.5px">rust:1.86-slim · 3/4</span></div>\n'
    '                    <div class="job-item" style="border:1px solid var(--line)"><div class="job-item-top"><span class="mono">9c20e11b</span><span class="pillx">Done</span></div><span class="t3" style="font-size:11.5px">python:3.12 · 1/1</span></div>\n'
    '                  </div>\n'
    '                  <div class="card" style="padding:10px 12px;gap:6px">\n'
    '                    <div class="card-h"><h4>Job 4a91f20c · Shards</h4><span class="btn sm"><svg class="ic sm"><use href="#i-download"/></svg>Download All</span></div>\n'
    '                    <div class="kv"><span>shard-0 · MacBook Pro</span><b class="mono">4.2 s</b></div>\n'
    '                    <div class="kv"><span>shard-2 · MacBook Pro</span><b class="mono" style="color:var(--green)">Running</b></div>\n'
    '                  </div>\n'
    '                  <pre class="term" style="font-size:11px">[shard-0] running 42 tests ... ok (4.21s)\n[shard-1] running 38 tests ... ok (3.84s)</pre>\n'
    '                </div>\n'
    '              </div>\n'
    '            </div>\n'
    '          </div>\n'
    '          <div class="c584-row2">\n'
    '            <div class="c584-col">\n'
    '              <span class="c584-cap">&lt;= 560 px · Stacked This Machine resource sliders</span>\n'
    '              <div class="c584-frame" style="height:360px;padding:14px 16px;gap:10px">\n'
    '                <div class="card-h"><h4>Active Resource Budget</h4><span class="pillx">max-width: 100%</span></div>\n'
    '                <div class="c584-stack-slider"><div class="c584-stack-top"><span>CPU cores</span><b>10 / 14</b></div><span class="slider-track" style="margin:4px 0"><i style="width:72%"></i></span></div>\n'
    '                <div class="c584-stack-slider"><div class="c584-stack-top"><span>CPU utilization cap</span><b>80%</b></div><span class="slider-track" style="margin:4px 0"><i style="width:80%"></i></span></div>\n'
    '                <div class="c584-stack-slider"><div class="c584-stack-top"><span>RAM cap</span><b>32 GiB</b></div><span class="slider-track" style="margin:4px 0"><i style="width:66%"></i></span></div>\n'
    '                <div class="c584-stack-slider"><div class="c584-stack-top"><span>Politeness mode</span><b>shared</b></div><div class="segx" style="width:100%;justify-content:space-between"><span>dedicated</span><span class="on">shared</span><span>idle_only</span></div></div>\n'
    '              </div>\n'
    '            </div>\n'
    '            <div class="c584-col">\n'
    '              <span class="c584-cap">&lt;= 767 px · Horizontal Settings strip + wrapped paths</span>\n'
    '              <div class="c584-frame" style="height:360px">\n'
    '                <div class="c584-bar"><span class="c584-tap"><svg class="ic"><use href="#i-sidebar"/></svg></span><b style="font-size:15px">Settings</b></div>\n'
    '                <div class="c584-strip" role="tablist" aria-label="Mobile settings categories"><span class="c584-chip">Account</span><span class="c584-chip">Appearance</span><span class="c584-chip on">MCP &amp; Agents</span><span class="c584-chip">About</span></div>\n'
    '                <div style="padding:12px 14px;display:flex;flex-direction:column;gap:10px">\n'
    '                  <div class="card" style="padding:10px 12px;gap:6px"><div class="card-h"><h4>Windsurf</h4><span class="pillx">Not configured</span></div><span class="c584-wrap-path">~/.codeium/windsurf/mcp_config.json</span><span class="btn" style="min-height:44px;justify-content:center">Configure</span></div>\n'
    '                  <div class="card" style="padding:10px 12px;gap:6px"><div class="card-h"><h4>Antigravity</h4><span class="pillx green">Configured</span></div><span class="c584-wrap-path">~/.gemini/antigravity/mcp_config.json</span></div>\n'
    '                </div>\n'
    '              </div>\n'
    '            </div>\n'
    '            <div class="c584-col">\n'
    '              <span class="c584-cap">390×844 · Safe-area TerminalDrawer / RunJobModal sheet</span>\n'
    '              <div class="c584-frame" style="height:360px;background:var(--bg)">\n'
    '                <div class="c584-bar" style="opacity:.45"><span class="c584-tap"><svg class="ic"><use href="#i-sidebar"/></svg></span><b>Fleet</b></div>\n'
    '                <div class="c584-scrim" aria-hidden="true"></div>\n'
    '                <div class="c584-sheet" role="dialog" aria-label="Mobile TerminalDrawer">\n'
    '                  <span class="c584-grab" aria-hidden="true"></span>\n'
    '                  <div style="padding:4px 12px 8px;display:flex;align-items:center;justify-content:space-between;gap:8px;border-bottom:1px solid var(--line)">\n'
    '                    <div style="min-width:0"><b style="font-size:13px;display:block">Remote Shell · M4 Max</b><span class="pillx green" style="margin-top:3px"><svg class="ic sm"><use href="#i-lock"/></svg>X25519</span></div>\n'
    '                    <span class="c584-tap" aria-label="Close"><svg class="ic"><use href="#i-x"/></svg></span>\n'
    '                  </div>\n'
    '                  <pre class="term-output" style="margin:10px 12px;padding:8px 10px;font-size:11px;border-radius:8px">$ df -h /work\nFilesystem   Size  Avail\n/dev/disk3  460G   218G</pre>\n'
    '                  <div class="c584-safe-bar">\n'
    '                    <span class="field mono" style="flex:1;min-height:44px">$ cargo test</span>\n'
    '                    <span class="btn" style="min-height:44px;padding:0 14px">Send</span>\n'
    '                  </div>\n'
    '                </div>\n'
    '              </div>\n'
    '            </div>\n'
    '          </div>\n'
    '        </div>\n'
    '      </div>\n'
    '    </div>\n'
    '  </section>\n\n'
    '  <p class="group-h">Design Tokens, Inline Icons &amp; Official Brand Marks</p>'
)


# ==============================================================================
# 3. Recap Designs (#recap-responsive-mobile)
# ==============================================================================
RCP_CSS_ANCHOR = ".ph4{margin:0 0 6px;height:20px;font-size:13px;line-height:20px;font-weight:400;color:var(--th-text-muted)}\n</style>"
RCP_CSS_MARKER = "/* Pass 584: Recap responsive & mobile fixes (UX-001 to UX-005) */"
RCP_CSS_BLOCK = """.ph4{margin:0 0 6px;height:20px;font-size:13px;line-height:20px;font-weight:400;color:var(--th-text-muted)}
/* Pass 584: Recap responsive & mobile fixes (UX-001 to UX-005) */
section h2 .pill.planned{display:inline-flex;align-items:center;height:22px;padding:0 9px;border-radius:999px;background:transparent;border:1px solid var(--th-bd-default);color:var(--th-text-muted);font-size:11.5px;font-weight:500;letter-spacing:0;vertical-align:middle;margin-left:10px}
.studio-bar{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:12px 16px calc(12px + env(safe-area-inset-bottom,16px));background:var(--th-bg-page);border-top:1px solid var(--th-bd-default);flex:none}
.studio-bar button{width:100%;min-height:44px}
.r584-tap{min-height:44px!important;min-width:44px}
.r584-card{border:1px solid var(--th-bd-default);border-radius:12px;background:var(--th-card-bg);padding:14px;display:flex;flex-direction:column;gap:10px}
.r584-card h4{margin:0;font-size:13px;font-weight:500;color:var(--th-text-title);display:flex;align-items:center;justify-content:space-between;gap:8px}
.r584-stats-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.r584-stat b{display:block;font-size:18px;font-weight:500;line-height:1.1;color:var(--th-text-heading);font-variant-numeric:tabular-nums}
.r584-stat span{display:block;font-size:11.5px;color:var(--th-text-muted);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.r584-src-row{display:flex;align-items:center;gap:10px;min-width:0;padding:6px 0;border-top:1px solid var(--th-bd-default);font-size:13px}
.r584-src-row:first-child{border-top:0;padding-top:0}
.r584-src-name{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-family:var(--mono);font-size:12.5px;color:var(--th-text-title)}
.r584-src-cnt{flex:none;font-family:var(--mono);font-size:12.5px;color:var(--th-text-muted);font-variant-numeric:tabular-nums}
.btn-dis-bordered{height:44px;padding:0 16px;border-radius:12px;border:1px solid var(--th-bd-default);background:var(--th-on-10);color:var(--th-text-hint);font-size:14px;font-weight:500;cursor:not-allowed;display:inline-flex;align-items:center;justify-content:center}
</style>"""

RCP_TOC_OLD = '<a href="#recap-avatar">Avatar</a></nav>'
RCP_TOC_NEW = '<a href="#recap-avatar">Avatar</a><a href="#recap-responsive-mobile">Responsive &amp; mobile</a></nav>'

RCP_TAIL_OLD = '<p class="note">Sample data: the year 2026 is drawn from a seeded generator'
RCP_NEW_SECTION = (
    '<section id="recap-responsive-mobile">'
    '<h2>Responsive &amp; mobile (UX-001–UX-005) <span class="pill planned">Planned</span></h2>'
    '<p>6-viewport responsive fixes across Share Studio, Poster PNG, and <code>/stats</code>: opaque docked <code>.studio-bar</code> (<code>Save image</code> + <code>Share...</code>) with a 1 px top hairline and safe-area bottom clearance at &lt;= 1099 px so it never slices across <code>Post to</code> or <code>Template</code> labels (UX-001), widened poster <code>statsBlock</code> gutter (<code>at.w / cols - 48</code>, UX-002), ellipsized <code>/stats</code> source labels (<code>news.ycombinator.com</code>) at 390×844 (UX-003), visible 1 px border on <code>.btn:disabled</code> (UX-004), and &gt;= 44 px mobile tap targets with 8 px spacing at &lt;= 640 px (UX-005).</p>'
    '<div class="stage"><div class="pair">'

    # Figure 1: Phone 390x740 Share studio opaque .studio-bar + >=44px controls
    '<figure class="fr"><figcaption>Phone, 390 by 740 · Opaque .studio-bar &amp; &gt;= 44 px tap targets (UX-001, UX-005)</figcaption>'
    '<div class="frame p" style="width:390px;height:740px"><div class="phw">'
    '<div class="phs" style="padding:0 16px"><div class="phin" style="padding-top:14px;gap:18px;padding-bottom:16px">'
    '<div style="height:260px;background:var(--th-card-bg);border-radius:16px;padding:16px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--th-bd-default)">'
    '<div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:13px;font-weight:500">Orbyn Recap</span><span class="tag">Sample data</span></div>'
    '<div><div style="font-size:24px;font-weight:500;letter-spacing:-.02em">Long streak</div><div style="font-size:13px;color:var(--th-text-muted)">1,853 contributions · 241 active days</div></div>'
    '<div class="r584-stats-grid" style="gap:12px"><div class="r584-stat"><b>50d</b><span>streak</span></div><div class="r584-stat"><b>130</b><span>PRs</span></div><div class="r584-stat"><b>200</b><span>reviews</span></div></div>'
    '</div>'
    '<div><h4 class="ph4">Template</h4>'
    '<div class="tscr"><button type="button" class="tb on"><span class="tbb"><span class="tbi" style="width:92px;height:64px"></span></span><span class="tbl">Calendar</span></button><button type="button" class="tb"><span class="tbb"><span class="tbi" style="width:92px;height:64px"></span></span><span class="tbl">Portrait</span></button><button type="button" class="tb"><span class="tbb"><span class="tbi" style="width:92px;height:64px"></span></span><span class="tbl">Sorted</span></button></div></div>'
    '<div><h4 class="ph4">Format (&gt;= 44 px tap height, 8 px gap)</h4>'
    '<div class="chips" style="gap:8px"><button type="button" class="chip r584-tap" aria-pressed="true">Post</button><button type="button" class="chip r584-tap" aria-pressed="false">Story</button><button type="button" class="chip r584-tap" aria-pressed="false">Wide</button></div></div>'
    '<div><h4 class="ph4">Post to (clear above .studio-bar)</h4>'
    '<div class="ptr" style="gap:8px"><button type="button" class="ghost r584-tap">X</button><button type="button" class="ghost r584-tap">LinkedIn</button><button type="button" class="ghost r584-tap">Bluesky</button></div></div>'
    '</div></div>'
    '<div class="studio-bar" style="padding-bottom:24px">'
    '<button type="button" class="pri">Share...</button>'
    '<button type="button" class="ghost">Save image</button>'
    '</div></div></div></figure>'

    # Figure 2: 390x844 UX-002, UX-003, UX-004
    '<figure class="fr"><figcaption>Phone, 390 by 740 · statsBlock gutter, /stats ellipsis, .btn:disabled border (UX-002..004)</figcaption>'
    '<div class="frame p" style="width:390px;height:740px;padding:18px 16px;display:flex;flex-direction:column;gap:14px">'
    '<div class="r584-card"><h4>Poster statsBlock gutter <span class="tag">at.w / cols - 48</span></h4>'
    '<div class="r584-stats-grid">'
    '<div class="r584-stat"><b>1,853</b><span>contributions</span></div>'
    '<div class="r584-stat"><b>241</b><span>active days</span></div>'
    '<div class="r584-stat"><b>50 days</b><span>longest streak</span></div>'
    '<div class="r584-stat"><b>130</b><span>pull requests</span></div>'
    '<div class="r584-stat"><b>200</b><span>reviews</span></div>'
    '<div class="r584-stat"><b style="color:var(--hl)">Nov 17</b><span>busiest day</span></div>'
    '</div></div>'
    '<div class="r584-card"><h4>/stats · Ellipsized source labels <span class="tag">UX-003</span></h4>'
    '<div>'
    '<div class="r584-src-row"><span class="r584-src-name">news.ycombinator.com/item?id=42091823</span><span class="r584-src-cnt">1,420</span></div>'
    '<div class="r584-src-row"><span class="r584-src-name">github.com/trending?since=weekly</span><span class="r584-src-cnt">864</span></div>'
    '<div class="r584-src-row"><span class="r584-src-name">lobste.rs/s/orbyn_recap_2026</span><span class="r584-src-cnt">312</span></div>'
    '</div></div>'
    '<div class="r584-card"><h4>.btn:disabled 1 px border &amp; &gt;= 44 px targets <span class="tag">UX-004 · UX-005</span></h4>'
    '<div style="display:flex;gap:8px;flex-wrap:wrap">'
    '<button type="button" class="btn-dis-bordered" disabled>Launch (disabled)</button>'
    '<button type="button" class="btn-dis-bordered" disabled>Save image</button>'
    '</div>'
    '<div style="display:flex;gap:8px;align-items:center">'
    '<button type="button" class="ib boxed r584-tap" aria-label="Theme"><svg class="ic" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="3"/></svg></button>'
    '<button type="button" class="ghost r584-tap">Compare</button>'
    '<span style="font-size:12px;color:var(--th-text-muted)">44×44 px · 8 px gap</span>'
    '</div></div>'
    '</div></figure>'

    # Figure 3: <= 1099px (900x700) Studio docked bar
    '<figure class="fr"><figcaption>Narrow desktop, 900 by 700 (&lt;= 1099 px) · Docked .studio-bar with 1 px hairline</figcaption>'
    '<div class="frame" style="width:460px;height:740px"><div class="phw">'
    '<div class="phs" style="padding:20px 24px"><div class="phin" style="gap:16px">'
    '<div style="display:flex;align-items:center;justify-content:space-between"><span class="wm">Share studio</span><span class="tag">&lt;= 1099 px</span></div>'
    '<div style="height:310px;border-radius:18px;background:var(--th-card-bg);border:1px solid var(--th-bd-default);padding:20px;display:flex;flex-direction:column;justify-content:space-between">'
    '<div style="display:flex;justify-content:space-between"><span style="font-size:14px;font-weight:500">Orbyn Recap · 2026</span><span class="tag">Calendar</span></div>'
    '<div style="font-size:32px;font-weight:500;letter-spacing:-.025em">Sample Person</div>'
    '<div class="r584-stats-grid"><div class="r584-stat"><b>1,853</b><span>contributions</span></div><div class="r584-stat"><b>241</b><span>active days</span></div><div class="r584-stat"><b>50 days</b><span>longest streak</span></div></div>'
    '</div>'
    '<div><h4 class="ph4">Template</h4><div class="chips" style="gap:8px"><button type="button" class="chip" aria-pressed="true">Calendar</button><button type="button" class="chip" aria-pressed="false">Portrait</button><button type="button" class="chip" aria-pressed="false">Sorted</button></div></div>'
    '<div><h4 class="ph4">Post to</h4><div class="ptr" style="gap:8px"><button type="button" class="ghost">X</button><button type="button" class="ghost">LinkedIn</button><button type="button" class="ghost">Bluesky</button></div></div>'
    '</div></div>'
    '<div class="studio-bar" style="padding-bottom:18px">'
    '<button type="button" class="pri">Share...</button>'
    '<button type="button" class="ghost">Save image</button>'
    '</div></div></div></figure>'

    '</div></div></section>\n'
    + RCP_TAIL_OLD
)


def main():
    # 1. Engineer
    eng_src = open(ENG_PATH, encoding="utf-8").read()
    eng_out = eng_src
    if ENG_CSS_MARKER not in eng_out:
        eng_out = rep(eng_out, ENG_CSS_ANCHOR, ENG_CSS_BLOCK)
    if '#shell-responsive-matrix' not in eng_out:
        eng_out = rep(eng_out, ENG_TOC_OLD, ENG_TOC_NEW)
    if '<section id="shell-responsive-matrix">' not in eng_out:
        anchor_sec = extract_section(eng_out, "shell-topbar-minimal")
        eng_out = rep(eng_out, anchor_sec, anchor_sec + ENG_NEW_SECTION)
    eng_cnt = check_html_file("engineer-designs.html", eng_out, ("shell-topbar-minimal", "shell-responsive-matrix"))

    # 2. Compute
    cmp_src = open(CMP_PATH, encoding="utf-8").read()
    cmp_out = cmp_src
    if CMP_CSS_MARKER not in cmp_out:
        cmp_out = rep(cmp_out, CMP_CSS_ANCHOR, CMP_CSS_BLOCK)
    if '#compute-responsive-mobile' not in cmp_out:
        cmp_out = rep(cmp_out, CMP_TOC_OLD, CMP_TOC_NEW)
    if '<section id="compute-responsive-mobile">' not in cmp_out:
        cmp_out = rep(cmp_out, CMP_ANCHOR, CMP_NEW_SECTION)
    cmp_cnt = check_html_file("compute-designs.html", cmp_out, ("compute-responsive-mobile", "compute-tokens-and-icons"))

    # 3. Recap
    rcp_src = open(RCP_PATH, encoding="utf-8").read()
    rcp_out = rcp_src
    if RCP_CSS_MARKER not in rcp_out:
        rcp_out = rep(rcp_out, RCP_CSS_ANCHOR, RCP_CSS_BLOCK)
    if '#recap-responsive-mobile' not in rcp_out:
        rcp_out = rep(rcp_out, RCP_TOC_OLD, RCP_TOC_NEW)
    if '<section id="recap-responsive-mobile">' not in rcp_out:
        rcp_out = rep(rcp_out, RCP_TAIL_OLD, RCP_NEW_SECTION)
    rcp_cnt = check_html_file("recap-designs.html", rcp_out, ("recap-avatar", "recap-responsive-mobile"))

    if DRY:
        print(f"DRY RUN OK: engineer={eng_cnt} sections, compute={cmp_cnt} sections, recap={rcp_cnt} sections.")
        return

    for path, content in ((ENG_PATH, eng_out), (CMP_PATH, cmp_out), (RCP_PATH, rcp_out)):
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    print(f"APPLIED OK: engineer={eng_cnt} sections, compute={cmp_cnt} sections, recap={rcp_cnt} sections.")


if __name__ == "__main__":
    main()
