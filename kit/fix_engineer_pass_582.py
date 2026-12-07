#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 582: Orbyn Engineering Shell Redesign
- Update <section id="shell-console"> (Orbyn-taste left rail, 44px de-cluttered top bar,
  44px browser-style right sidebar tabs with zero overlapping drawers)
- Add 3 Planned frames right after shell-console:
  shell-right-tabs, shell-left-orbyn, shell-topbar-minimal
- Update <nav class="toc"> links with <span class="pill planned">Planned</span>
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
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


CSS_ANCHOR = ".sc-err,.dlg p.sc-err{color:var(--red);font-size:12.5px;margin:0}\n</style>"
CSS_MARKER = "/* Pass 582: Orbyn shell redesign */"
CSS_BLOCK = """.sc-err,.dlg p.sc-err{color:var(--red);font-size:12.5px;margin:0}
/* Pass 582: Orbyn shell redesign */
.toc a{display:inline-flex;align-items:center;gap:6px}
.pill.planned{display:inline-flex;align-items:center;height:18px;padding:0 7px;border-radius:999px;background:transparent;border:1px solid var(--rule);color:var(--ink3);font-size:10.5px;font-weight:500;letter-spacing:0;vertical-align:middle;white-space:nowrap}
section h2 .pill.planned{height:22px;padding:0 9px;font-size:11.5px;margin-left:10px}
.p582-side{width:224px;background:var(--bg);padding:50px 10px 0;display:flex;flex-direction:column;gap:1px;min-height:0;overflow:hidden}
.p582-qjump{display:flex;align-items:center;gap:8px;height:28px;border-radius:6px;background:var(--raise);padding:0 9px;color:var(--t3);font-size:12.5px;margin-bottom:6px;flex:none}
.p582-qjump kbd{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3)}
.p582-nav{height:28px;padding:0 8px;border-radius:6px;display:flex;align-items:center;gap:9px;color:var(--t2);font-size:13px;flex:none;white-space:nowrap}
.p582-nav.on{background:var(--sel);color:var(--t1)}
.p582-seg{display:grid;grid-template-columns:1fr 1fr;gap:2px;padding:2px;border-radius:6px;background:var(--sel);margin:10px 0 4px;flex:none}
.p582-seg span{height:22px;border-radius:5px;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:500;color:var(--t3);white-space:nowrap}
.p582-seg span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)}
.p582-proj{display:flex;align-items:center;gap:6px;height:24px;padding:0 8px;margin-top:8px;font-size:11.5px;font-weight:600;color:var(--t2);flex:none;position:relative}
.p582-proj .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.p582-pcnt{margin-left:auto;font-weight:400;font-size:11px;color:var(--t3);font-family:var(--mono);font-variant-ligatures:none}
.p582-padd{width:20px;height:20px;border-radius:5px;display:inline-grid;place-items:center;color:var(--t3);opacity:0;flex:none}
.p582-proj.hov .p582-padd,.p582-proj:hover .p582-padd{opacity:1;background:var(--raise);color:var(--t1)}
.p582-row{height:28px;padding:0 8px 0 14px;border-radius:6px;display:flex;align-items:center;gap:8px;color:var(--t2);font-size:12.5px;flex:none;min-width:0}
.p582-row.on{background:var(--sel);color:var(--t1)}
.p582-row .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.p582-row .tm{font-size:11px;color:var(--t3);font-family:var(--mono);font-variant-ligatures:none;flex:none}
.p582-dot{width:7px;height:7px;border-radius:50%;flex:none}
.p582-dot.ink{background:var(--t1)}
.p582-dot.amber{background:var(--amber)}
.p582-dot.red{background:var(--red)}
.p582-foot{margin-top:auto;border-top:1px solid var(--line);padding:6px 0 8px;background:var(--bg);flex:none}
.p582-bar{height:44px;padding:0 12px 0 20px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:10px;flex:none;min-width:0;background:var(--main)}
.p582-bar h3{margin:0;font-size:13.5px;line-height:1.2;font-weight:500;letter-spacing:0;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.p582-branch{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 8px;border-radius:6px;background:var(--raise);color:var(--t2);font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;flex:none;white-space:nowrap}
.p582-acts{margin-left:auto;display:flex;align-items:center;gap:4px;flex:none}
.p582-git{display:inline-flex;align-items:center;gap:5px;height:28px;padding:0 9px;border-radius:6px;background:var(--raise);color:var(--t1);font-size:12.5px;font-weight:500;white-space:nowrap}
.p582-panel{width:380px;background:var(--main);border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}
.p582-rtabs{height:44px;padding:8px 8px 0;background:var(--bg);border-bottom:1px solid var(--line);display:flex;align-items:flex-end;gap:2px;flex:none;min-width:0}
.p582-rtab{height:30px;padding:0 7px 0 10px;border-radius:7px 7px 0 0;display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--t3);min-width:0;white-space:nowrap;position:relative}
.p582-rtab.on{height:31px;margin-bottom:-1px;background:var(--main);color:var(--t1);box-shadow:inset 1px 0 0 var(--line),inset -1px 0 0 var(--line),inset 0 1px 0 var(--line);z-index:1}
.p582-rtab .x{width:16px;height:16px;border-radius:4px;display:inline-grid;place-items:center;color:var(--t4);flex:none}
.p582-rtab.on .x{color:var(--t2)}
.p582-rtab .x .ic{width:11px;height:11px}
.p582-radd{width:26px;height:26px;margin:0 0 2px 2px;border-radius:6px;display:inline-grid;place-items:center;color:var(--t3);flex:none}
.p582-radd.on{background:var(--sel);color:var(--t1)}
.p582-empty{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:24px;text-align:center}
.p582-empty b{font-size:13.5px;font-weight:500;color:var(--t1)}
.p582-rfoot{height:36px;padding:0 14px;border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;font-size:12px;color:var(--t3);flex:none}
.p582-stage{width:1160px;height:auto;box-sizing:border-box;padding:28px;display:flex;flex-direction:column;gap:20px;background:var(--bg)}
.p582-card{background:var(--main);border:1px solid var(--line2);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.p582-thbox{--bg:#f6f6f6;--main:#fff;--raise:rgba(0,0,0,.035);--sel:rgba(0,0,0,.065);--line:rgba(0,0,0,.07);--line2:rgba(0,0,0,.12);--t1:rgba(0,0,0,.92);--t2:rgba(0,0,0,.74);--t3:rgba(0,0,0,.60);--t4:rgba(0,0,0,.44);--amber:#c2710a;--red:#c22020;background:var(--bg);color:var(--t1);border:1px solid var(--line2);border-radius:12px;overflow:hidden;position:relative}
.p582-thbox[data-th="dark"]{--bg:#000;--main:#0a0a0a;--raise:rgba(255,255,255,.05);--sel:rgba(255,255,255,.085);--line:rgba(255,255,255,.075);--line2:rgba(255,255,255,.14);--t1:rgba(255,255,255,.94);--t2:rgba(255,255,255,.74);--t3:rgba(255,255,255,.58);--t4:rgba(255,255,255,.42);--amber:#fbbf24;--red:#f05252}
.p582-thbox[data-th="dim"]{--bg:#101010;--main:#161616;--raise:rgba(255,255,255,.04);--sel:rgba(255,255,255,.08);--line:rgba(255,255,255,.08);--line2:rgba(255,255,255,.14);--t1:rgba(255,255,255,.92);--t2:rgba(255,255,255,.78);--t3:rgba(255,255,255,.64);--t4:rgba(255,255,255,.48);--amber:hsl(40 78% 63%);--red:hsl(4 82% 67%)}
.p582-kv{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-top:1px solid var(--line);font-size:12px;color:var(--t3)}
.p582-kv:first-child{border-top:0}
.p582-kv b{font-weight:500;color:var(--t1)}
</style>"""

TOC_OLD = '<a href="#shell-console">Console layout</a>'
TOC_NEW = (
    '<a href="#shell-console">Console layout</a>'
    '<a href="#shell-right-tabs">Right sidebar · Browser-style tabs <span class="pill planned">Planned</span></a>'
    '<a href="#shell-left-orbyn">Left sidebar · Orbyn session list <span class="pill planned">Planned</span></a>'
    '<a href="#shell-topbar-minimal">Top bar &amp; Less-Text Policy <span class="pill planned">Planned</span></a>'
)


def sidebar_html(hovered_project=False):
    proj_cls = "p582-proj hov" if hovered_project else "p582-proj"
    return (
        '<aside class="side p582-side">'
        '<div class="p582-qjump"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-clock"/></svg>Scheduled</div>'
        '<div class="p582-seg" role="tablist" aria-label="Left bar view">'
        '<span class="on" role="tab" aria-selected="true">Threads</span>'
        '<span role="tab" aria-selected="false">Files</span>'
        '</div>'
        '<div class="p582-proj"><span class="nm">orbyn-engineering</span><span class="p582-pcnt">2</span><span class="p582-padd" role="button" aria-label="New thread in orbyn-engineering"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
        '<div class="p582-row on"><span class="nm">Fix login redirect</span><span class="p582-dot amber" title="Waiting for you" aria-label="Waiting for you"></span></div>'
        '<div class="p582-row"><span class="nm">Project icon picker</span><span class="p582-dot ink" title="Running" aria-label="Running"></span></div>'
        '<div class="p582-row"><span class="nm">Usage cost filters</span><span class="tm">2m</span></div>'
        '<div class="p582-row"><span class="nm">Settings scoped rows</span><span class="tm">1d</span></div>'
        f'<div class="{proj_cls}"><span class="nm">orbyn-planner</span><span class="p582-pcnt">1</span><span class="p582-padd" role="button" aria-label="New thread in orbyn-planner"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
        '<div class="p582-row"><span class="nm">Calendar feed token</span><span class="tm">3h</span></div>'
        '<div class="p582-row"><span class="nm">Flaky E2E shard</span><span class="p582-dot red" title="Failed" aria-label="Failed"></span></div>'
        '<div class="p582-proj"><span class="nm">orbyn-engine</span><span class="p582-pcnt">4</span><span class="p582-padd" role="button" aria-label="New thread in orbyn-engine"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
        '<div class="p582-foot"><div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div></div>'
        '</aside>'
    )


SHELL_CONSOLE_HTML = (
    '<section id="shell-console">'
    '<h2>Console layout<span class="sbb-label">Beta</span></h2>'
    '<p>Pass 582 redesign: Orbyn-taste 224 px left rail (Quick jump ⌘K, compact nav, Threads | Files toggle, quiet project headers, 28 px single-line rows with 3-colour status dots, sticky Settings), unified 44 px thread top bar (title and branch left; max 3 right controls: Git ▾, panel toggle ⌘\\, and … overflow), and 44 px browser-style right inspector tabs (Changes ×, Memory ×, Details ×, +) with zero overlapping slide-over drawers.</p>'
    '<div class="stage"><div class="app uni has-side">'
    '<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
    '<span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
    '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
    '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span></div>'
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
    + sidebar_html()
    + '<main class="emain">'
    '<div class="ecol">'
    '<div class="p582-bar">'
    '<h3>Fix login redirect</h3>'
    '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>fix/login</span>'
    '<div class="p582-acts">'
    '<span class="p582-git" role="button" aria-haspopup="menu" aria-label="Git actions"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="icb on" role="button" aria-label="Toggle right panel" title="Toggle right panel (⌘\\)"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
    '<span class="icb" role="button" aria-haspopup="menu" aria-label="More actions" title="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
    '</div></div>'
    '<div class="tl" style="padding-top:18px"><div class="col">'
    '<div class="you">Find out why login sends people back to /home instead of the page they were on.</div>'
    '<div class="say">The redirect ignores the <code>next</code> parameter, so everyone lands on /home. I changed it to use <code>next</code> when it points inside the app, and <code>/</code> otherwise.</div>'
    '<div class="steps">'
    '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Read 4 files</div>'
    '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Edited <span class="t2">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div>'
    '<div class="step"><svg class="ic sm" style="color:var(--red)" aria-hidden="true"><use href="#i-x"/></svg><span class="t2">npm test</span><span class="fail" style="font-weight:400">2 of 48 failed</span><a>Output</a></div>'
    '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Updated 2 tests to expect the original page</div>'
    '</div>'
    '<div class="ask apr" role="group" aria-label="Approval needed">'
    '<div class="apr-top"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span class="apr-wait">Waiting for approval</span></div>'
    '<div class="apr-tg"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span class="apr-c">git push origin fix/login</span></div>'
    '<div class="apr-kv"><span>Why</span><b>Supervised mode asks before network commands.</b></div>'
    '<div class="apr-line"><span class="ghost" role="button" aria-haspopup="menu">More</span><span class="ghost apr-al" role="button">Always allow this command</span><span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div>'
    '</div></div></div>'
    '<div class="ecomp"><span class="phd">Type a reply to decline with feedback</span>'
    '<div class="r"><span class="icb"><svg class="ic" aria-hidden="true"><use href="#i-clip"/></svg></span>'
    '<span class="pick" style="opacity:.6">Opus 5.5<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="pick" style="opacity:.6"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg>High</span>'
    '<span class="pick" style="opacity:.6"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>Supervised</span>'
    '<span class="send" role="button" aria-label="Stop"><svg class="ic" aria-hidden="true"><use href="#i-stop"/></svg></span></div></div>'
    '</div>'
    '<aside class="p582-panel" aria-label="Right inspector">'
    '<div class="p582-rtabs" role="tablist" aria-label="Inspector tabs">'
    '<span class="p582-rtab on" role="tab" aria-selected="true"><span>Changes</span><span class="x" role="button" aria-label="Close Changes"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Memory</span><span class="x" role="button" aria-label="Close Memory"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Details</span><span class="x" role="button" aria-label="Close Details"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-radd" role="button" aria-haspopup="menu" aria-label="Open tab" title="Open tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
    '</div>'
    '<div class="pbody x2-pbody">'
    '<div class="ch2"><div class="chrow"><span class="scope" role="button" aria-haspopup="menu" aria-label="Scope: Working tree">Working tree<svg class="ic xs" aria-hidden="true"><use href="#i-down"/></svg></span><span class="num x2n">+4 <span class="r">−3</span></span><span class="x2sp"></span><span class="icb" role="button" aria-label="Refresh"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg></span></div></div>'
    '<div class="fl2" style="padding:6px 8px"><div class="fli on"><span class="xm m">M</span><span class="nm">auth/redirect.ts</span><span class="num">+2 −1</span></div><div class="fli"><span class="xm m">M</span><span class="nm">auth/redirect.test.ts</span><span class="num">+2 −2</span></div></div>'
    '<div class="d2"><div class="hh2">@@ after(req)</div>'
    '<div class="l"><i>14</i><b></b><code>export function after(req) {</code></div>'
    '<div class="l del"><i>15</i><b>−</b><code>  return &quot;/home&quot;</code></div>'
    '<div class="l add"><i>15</i><b>+</b><code>  const next = req.query.next</code></div>'
    '<div class="l add"><i>16</i><b>+</b><code>  return inside(next) ? next : &quot;/&quot;</code></div>'
    '<div class="l"><i>17</i><b></b><code>}</code></div></div>'
    '<div class="x2foot" style="margin-top:auto"><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-pr"/></svg>Create pull request</span></div>'
    '</div></aside>'
    '</main></div></div></div></section>'
)

NEW_SECTIONS_HTML = (
    '<section id="shell-right-tabs">'
    '<h2>Right sidebar · Browser-style tabs <span class="pill planned">Planned</span></h2>'
    '<p>Replaces floating slide-over drawers (which left a broken sliver of the panel behind them) with a 44 px browser-style tab strip aligned to the main top bar. Tabs switch and close cleanly; + opens every inspector view; empty states stay at or under 6 words.</p>'
    '<div class="stage"><div class="app p582-stage">'
    '<div style="display:grid;grid-template-columns:460px minmax(0,1fr);gap:28px;align-items:start">'
    '<div class="tcol">'
    '<div class="cap">Active Memory tab · zero overlapping drawer · 3-word empty state</div>'
    '<div class="p582-card" style="width:460px;height:410px">'
    '<div class="p582-rtabs" role="tablist" aria-label="Inspector tabs">'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Changes</span><span class="x" role="button" aria-label="Close Changes"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab on" role="tab" aria-selected="true"><span>Memory</span><span class="x" role="button" aria-label="Close Memory"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Details</span><span class="x" role="button" aria-label="Close Details"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Terminal</span><span class="x" role="button" aria-label="Close Terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-radd" role="button" aria-label="Open tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
    '</div>'
    '<div class="p582-empty">'
    '<svg class="ic" style="width:20px;height:20px;color:var(--t3)" aria-hidden="true"><use href="#i-brain"/></svg>'
    '<b>No project memories</b>'
    '<span class="btn sm" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add memory</span>'
    '</div>'
    '<div class="p582-rfoot"><span>orbyn-engineering</span><span class="link" role="button">Manage</span></div>'
    '</div></div>'
    '<div class="tcol">'
    '<div class="cap">+ new-tab popover open · every tool lives in the tab strip</div>'
    '<div style="position:relative;width:460px;height:410px">'
    '<div class="p582-card" style="width:460px;height:180px">'
    '<div class="p582-rtabs" role="tablist" aria-label="Inspector tabs with menu open">'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Changes</span><span class="x" aria-label="Close Changes"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab on" role="tab" aria-selected="true"><span>Memory</span><span class="x" aria-label="Close Memory"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Details</span><span class="x" aria-label="Close Details"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-rtab" role="tab" aria-selected="false"><span>Terminal</span><span class="x" aria-label="Close Terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
    '<span class="p582-radd on" role="button" aria-expanded="true" aria-label="Open tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
    '</div>'
    '<div style="padding:18px 20px;display:flex;flex-direction:column;gap:8px">'
    '<div style="font-size:12px;color:var(--t3)">Tab contract</div>'
    '<div class="p582-kv"><span>Strip height</span><b>44 px (aligned to top bar)</b></div>'
    '<div class="p582-kv"><span>Slide-over drawers</span><b>None (banned)</b></div>'
    '</div></div>'
    '<div class="menu" role="menu" aria-label="Open inspector tab" style="right:0;top:40px;width:210px">'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg>Changes<kbd>⌘D</kbd></div>'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-files"/></svg>Files<kbd>⌘P</kbd></div>'
    '<div class="mi on" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-brain"/></svg>Memory</div>'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>Details</div>'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>Terminal</div>'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-globe"/></svg>Browser<kbd>⌘⇧J</kbd></div>'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg>Review</div>'
    '</div></div></div>'
    '</div></div></div></section>'

    '<section id="shell-left-orbyn">'
    '<h2>Left sidebar · Orbyn session list <span class="pill planned">Planned</span></h2>'
    '<p>Orbyn-taste 224 px rail (180–420 px resizable) matching Planner, Notes, and Compute across Light (#f6f6f6), Dark (#000000), and Dim (#101010). Features Quick jump ⌘K (28 px, 6 px radius), compact nav, Threads | Files toggle, quiet 11.5 px semibold project headers with hover-only +, 28 px single-line session rows with 3-colour status dots, and sticky Settings.</p>'
    '<div class="stage"><div class="app p582-stage">'
    '<div style="display:grid;grid-template-columns:224px 224px 224px minmax(0,1fr);gap:20px;align-items:start">'
    '<div class="tcol"><div class="cap">Light · #f6f6f6</div><div class="p582-thbox" data-th="light" style="width:224px;height:520px;display:flex;flex-direction:column">'
    '<div class="tb" style="position:absolute;top:0;left:0;height:44px;padding:0 10px 0 14px;display:flex;align-items:center;gap:4px;z-index:2"><div class="lights" style="margin-right:8px;gap:6px"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></div><span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span></div>'
    + sidebar_html(hovered_project=True)
    + '</div></div>'
    '<div class="tcol"><div class="cap">Dark · #000000</div><div class="p582-thbox" data-th="dark" style="width:224px;height:520px;display:flex;flex-direction:column">'
    '<div class="tb" style="position:absolute;top:0;left:0;height:44px;padding:0 10px 0 14px;display:flex;align-items:center;gap:4px;z-index:2"><div class="lights" style="margin-right:8px;gap:6px"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></div><span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span></div>'
    + sidebar_html(hovered_project=False)
    + '</div></div>'
    '<div class="tcol"><div class="cap">Dim · #101010</div><div class="p582-thbox" data-th="dim" style="width:224px;height:520px;display:flex;flex-direction:column">'
    '<div class="tb" style="position:absolute;top:0;left:0;height:44px;padding:0 10px 0 14px;display:flex;align-items:center;gap:4px;z-index:2"><div class="lights" style="margin-right:8px;gap:6px"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></div><span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span></div>'
    + sidebar_html(hovered_project=False)
    + '</div></div>'
    '<div class="tcol"><div class="cap">Sidebar spec · House-rules parity</div><div class="p582-card" style="padding:14px 16px;gap:4px">'
    '<div class="p582-kv"><span>Default width</span><b>224 px (180–420 px)</b></div>'
    '<div class="p582-kv"><span>Search button</span><b>Quick jump ⌘K (28 px, 6 px)</b></div>'
    '<div class="p582-kv"><span>Session rows</span><b>28 px single-line, 6 px radius</b></div>'
    '<div class="p582-kv"><span>Project headers</span><b>11.5 px semibold, hover-only +</b></div>'
    '<div class="p582-kv"><span>Amber dot</span><b>Waiting for you</b></div>'
    '<div class="p582-kv"><span>Ink dot</span><b>Running</b></div>'
    '<div class="p582-kv"><span>Red dot</span><b>Failed</b></div>'
    '<div class="p582-kv"><span>Muted time</span><b>Idle (e.g. 2m, 3h, 1d)</b></div>'
    '<div class="p582-kv"><span>Footer</span><b>Sticky Settings, 1 px hairline</b></div>'
    '</div></div>'
    '</div></div></div></section>'

    '<section id="shell-topbar-minimal">'
    '<h2>Top bar &amp; Less-Text Policy <span class="pill planned">Planned</span></h2>'
    '<p>Enforces the 44 px top-bar budget (thread title and branch on the left; max 3 controls on the right: Git ▾, panel toggle ⌘\\, and … overflow — zero competing Memory, Details, or Terminal drawer buttons) and the Less-Text Policy (empty states at most 6 words plus 1 action, no filler subtitles).</p>'
    '<div class="stage"><div class="app p582-stage">'
    '<div class="tcol">'
    '<div class="cap">Before (retired) · 6 competing top-bar buttons</div>'
    '<div class="p582-card" style="opacity:.58">'
    '<div class="p582-bar">'
    '<h3>Fix login redirect</h3>'
    '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>fix/login</span>'
    '<span class="status" style="margin-left:4px"><span class="dot amber"></span>Waiting for you</span>'
    '<div class="p582-acts">'
    '<span class="p582-git">Git ▾</span>'
    '<span class="dbtn">Memory</span>'
    '<span class="dbtn">Details</span>'
    '<span class="icb"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg></span>'
    '<span class="icb on"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
    '<span class="icb"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
    '</div></div></div></div>'
    '<div class="tcol" style="position:relative">'
    '<div class="cap">Now (Pass 582) · 44 px unified bar · max 3 right-side controls</div>'
    '<div class="p582-card" style="overflow:visible">'
    '<div class="p582-bar" style="border-radius:12px 12px 0 0">'
    '<h3>Fix login redirect</h3>'
    '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>fix/login</span>'
    '<div class="p582-acts">'
    '<span class="p582-git" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>Git<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
    '<span class="icb on" role="button" aria-label="Toggle right panel (⌘\\)"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
    '<span class="icb on" role="button" aria-expanded="true" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
    '</div></div>'
    '<div style="padding:14px 20px;display:flex;justify-content:space-between;align-items:flex-start;gap:20px">'
    '<div style="font-size:12px;color:var(--t3);display:flex;flex-direction:column;gap:4px">'
    '<b style="color:var(--t1);font-weight:500">Top-bar budget</b>'
    '<span>Left: thread title + branch pill</span>'
    '<span>Right: Git ▾, Right-panel toggle (⌘\\), … overflow</span>'
    '<span>Removed from bar: Memory, Details, Terminal buttons</span>'
    '</div>'
    '<div class="menu" role="menu" aria-label="Thread overflow menu" style="position:static;width:200px;box-shadow:0 6px 20px rgba(0,0,0,.12),0 0 0 1px var(--line2)">'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>Details</div>'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>Terminal</div>'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-brain"/></svg>Memory</div>'
    '<div class="msep"></div>'
    '<div class="mi" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-archive"/></svg>Archive thread</div>'
    '</div></div></div></div>'
    '<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px">'
    '<div class="p582-card" style="padding:14px 16px;gap:6px"><span style="font-size:11.5px;color:var(--t3)">Empty state · <= 6 words + 1 action</span><b style="color:var(--t1)">No project memories</b><div><span class="btn sm">Add memory</span></div></div>'
    '<div class="p582-card" style="padding:14px 16px;gap:6px"><span style="font-size:11.5px;color:var(--t3)">Empty state · <= 6 words + 1 action</span><b style="color:var(--t1)">No uncommitted changes</b><div><span class="ghost sm">Open files</span></div></div>'
    '<div class="p582-card" style="padding:14px 16px;gap:6px"><span style="font-size:11.5px;color:var(--t3)">Copy rule</span><b style="color:var(--t1)">No redundant subtitles</b><span style="font-size:12px;color:var(--t3)">Drop multi-sentence filler and duplicated status text.</span></div>'
    '</div></div></div></section>'
)


def main():
    src = open(HTML_PATH, encoding="utf-8").read()
    out = src

    if CSS_MARKER not in out:
        out = rep(out, CSS_ANCHOR, CSS_BLOCK)

    if '#shell-right-tabs' not in out:
        out = rep(out, TOC_OLD, TOC_NEW)

    if 'Pass 582 redesign:' not in out:
        old_shell = extract_section(out, "shell-console")
        out = rep(out, old_shell, SHELL_CONSOLE_HTML + NEW_SECTIONS_HTML)

    # Verification checks
    assert len(out.encode("utf-8")) < MAX_BYTES, f"exceeded size guard: {len(out)}"
    assert ("/Users/" + "anhdang") not in out, "personal path detected"
    for sid in ("shell-console", "shell-right-tabs", "shell-left-orbyn", "shell-topbar-minimal"):
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (sid, "unbalanced HTML", b)

    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"duplicate section IDs: {dupes}"

    if DRY:
        print("DRY RUN OK:", len(all_ids), "sections, 0 duplicates, balanced HTML.")
        return

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(out)
    print("APPLIED OK:", len(all_ids), "sections, 0 duplicates, balanced HTML.")


if __name__ == "__main__":
    main()
