#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 602: Add a project picker (#welcome-add-project-picker) in artifacts/engineer-designs.html.

Adds a Beta frame `#welcome-add-project-picker` (`Welcome & Sidebar · Add a project picker`)
right after `#settings-reset-app-data` (+ matching TOC link) mirroring Eng 3's signed-off
Add a project redesign (Welcome Step 2 + Sidebar `+ Add project` modal):
1. Main Welcome Step 2 frame inside the calm Orbyn Engineering shell:
   - Always-mounted editable mono folder path input + top-right `Choose folder…` with
     quiet borderless `⌘O` hint
   - Clickable collapsed breadcrumb trail (`~ › … › orbyn-engineering › repo › orbyn-compute`)
   - Current folder action card (sunken surface + strong border, Git repo icon + `orbyn-compute`
     + soft `Git repo` pill + muted parent path `…/orbyn-engineering/repo` + solid `Add "orbyn-compute"`)
   - Clean `Folders` list (`↑ Up to repo` + short subfolder names only: `crates`, `desktop`,
     `docs`, `migrations`, `scripts`, `target` — zero repeated full paths, zero `"Folder"` labels)
   - Secondary footer below 1px divider (`New project`, `Clone a repository`) + Step footer
     (`Back`, `Skip for now`, disabled `Continue`)
2. Compact side-by-side state cards right below:
   - State A: `✓ Added` + `Added` row + enabled solid `Continue`
   - State B: Sibling Git repos & Sidebar `+ Add project` modal (`repo` parent with
     `orbyn-compute`, `orbyn-engineering`, `orbyn-planner` + `Add` ghost buttons, plus plain
     `scratch` folder without noisy `"Folder"` label)
3. Leaves legacy `#welcome-add-project`, `#welcome-add-project-added`, and `#add-project`
   anchors untouched and notes them cleanly in the frame description.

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


def titlebar_html():
    return (
        '<div class="tb">'
        '<div class="lights"><i></i><i></i><i></i></div>'
        '<span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
        '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
        '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</div>'
    )


def calm_empty_sidebar():
    return (
        '<aside class="side p597-side" aria-label="Workspace sidebar">'
        '<div class="p582-qjump"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>&#8984;K</kbd></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg>Issues</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg>Skills</div>'
        '<div class="p598-sproj" style="margin-top:8px"><span class="nm" style="color:var(--t3);font-weight:500">Projects</span>'
        '<span class="p598-proj-add" aria-label="Add project"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>'
        '<div class="p602-side-empty">No projects added yet</div>'
        '<div class="p597-sfoot">'
        '<div class="p585-foot-pill"><svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg><span>Engines</span><span class="p585-cnt">1</span></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
        '</div>'
        '</aside>'
    )


# ---------------------------------------------------------------------------
# 1. Scoped .p602-* CSS
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 602: Add a project picker */"
CSS_ANCHOR = ".p601-dstrip span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}\n</style>"
CSS_BLOCK = (
    ".p601-dstrip span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}\n"
    f"{CSS_MARKER}\n"
    ".app{--p602-focus-bd:rgba(17,17,17,.45);--p602-focus-ring:rgba(17,17,17,.11);--p602-ok-bg:rgba(22,163,74,.10);--p602-ok-bd:rgba(22,163,74,.28);--p602-ok-tx:#15803d;--p602-elev:#ffffff}\n"
    '.app[data-th="dark"]{--p602-focus-bd:rgba(255,255,255,.46);--p602-focus-ring:rgba(255,255,255,.14);--p602-ok-bg:rgba(74,222,128,.12);--p602-ok-bd:rgba(74,222,128,.32);--p602-ok-tx:#4ade80;--p602-elev:#141414}\n'
    '.app[data-th="dim"]{--p602-focus-bd:rgba(255,255,255,.44);--p602-focus-ring:rgba(255,255,255,.13);--p602-ok-bg:rgba(74,222,128,.12);--p602-ok-bd:rgba(74,222,128,.32);--p602-ok-tx:#4ade80;--p602-elev:#1c1c1c}\n'
    ".p602-stage{padding:24px;gap:18px;background:var(--bg)}\n"
    ".app.uni.has-side.p597-win.p602-win{height:auto;min-height:660px}\n"
    ".p602-win .p597-side{height:auto}\n"
    ".p602-side-empty{padding:4px 8px;font-size:11.5px;color:var(--t4)}\n"
    ".p602-main{background:var(--main);padding:24px 32px;display:flex;flex-direction:column;align-items:center;min-width:0}\n"
    ".p602-doc{width:100%;max-width:700px;display:flex;flex-direction:column;gap:12px;min-width:0}\n"
    ".p602-hd{display:flex;flex-direction:column;gap:4px}\n"
    ".p602-hd h4{margin:0;font-size:21px;font-weight:600;letter-spacing:-.015em;color:var(--t1)}\n"
    ".p602-hd p{margin:0;font-size:13px;color:var(--t3)}\n"
    ".p602-picker{border:1px solid var(--line2);border-radius:12px;background:var(--main);overflow:hidden;display:flex;flex-direction:column;min-width:0}\n"
    ".p602-pathbar{display:flex;align-items:center;gap:8px;padding:10px 12px 8px;min-width:0}\n"
    ".p602-pathinp{flex:1;min-width:0;height:36px;padding:0 11px;border-radius:9px;border:1px solid var(--line2);background:var(--bg);display:flex;align-items:center;gap:8px;color:var(--t1)}\n"
    ".p602-pathinp.is-focused{border-color:var(--p602-focus-bd);box-shadow:0 0 0 3px var(--p602-focus-ring);background:var(--main)}\n"
    ".p602-path-txt{font-family:var(--mono);font-variant-ligatures:none;font-size:12px;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;flex:1}\n"
    ".p602-caret{display:inline-block;width:1.5px;height:14px;background:var(--t1);vertical-align:-2px;margin-left:1px;border-radius:1px}\n"
    ".p602-choose{display:inline-flex;align-items:center;gap:7px;height:36px;padding:0 12px;border-radius:9px;border:1px solid var(--line2);background:var(--bg);color:var(--t1);font-size:12.5px;font-weight:500;white-space:nowrap;flex:none}\n"
    ".p602-kbd{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;font-weight:400;color:var(--t3);border:0;background:transparent;padding:0}\n"
    ".p602-crumbs{display:flex;align-items:center;flex-wrap:wrap;gap:4px;padding:0 14px 9px;font-size:12px;color:var(--t3)}\n"
    ".p602-crumb{padding:1px 4px;border-radius:5px;color:var(--t2);cursor:pointer}\n"
    ".p602-crumb:hover{background:var(--raise);color:var(--t1)}\n"
    ".p602-crumb.is-cur{font-weight:600;color:var(--t1)}\n"
    ".p602-csep{color:var(--t4);font-size:11.5px;user-select:none}\n"
    ".p602-cur-wrap{padding:0 12px 10px}\n"
    ".p602-cur{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 12px;border-radius:10px;background:var(--bg);border:1.5px solid var(--line2);min-width:0}\n"
    ".p602-cur-main{display:flex;align-items:center;gap:9px;min-width:0;flex:1}\n"
    ".p602-cur-info{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}\n"
    ".p602-cur-top{display:flex;align-items:center;gap:7px;min-width:0;flex-wrap:wrap}\n"
    ".p602-cur-nm{font-size:13px;font-weight:600;color:var(--t1);white-space:nowrap}\n"
    ".p602-cur-parent{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t3);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p602-pill{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 8px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-size:11px;font-weight:500;color:var(--t2);white-space:nowrap;flex:none}\n"
    ".p602-pill.is-added{background:var(--p602-ok-bg);border-color:var(--p602-ok-bd);color:var(--p602-ok-tx);font-weight:600}\n"
    ".p602-add-primary{display:inline-flex;align-items:center;justify-content:center;height:30px;padding:0 12px;border-radius:8px;background:var(--btn);color:var(--btnt);font-size:12px;font-weight:500;white-space:nowrap;flex:none}\n"
    ".p602-add-ghost{display:inline-flex;align-items:center;justify-content:center;height:26px;padding:0 10px;border-radius:7px;background:var(--main);border:1px solid var(--line2);color:var(--t1);font-size:11.5px;font-weight:500;white-space:nowrap;flex:none}\n"
    ".p602-list-hd{padding:4px 14px 4px;font-size:11px;font-weight:500;color:var(--t3);display:flex;align-items:center;justify-content:space-between}\n"
    ".p602-flist{display:flex;flex-direction:column;padding:0 6px 6px}\n"
    ".p602-frow{display:flex;align-items:center;gap:9px;height:31px;padding:0 8px;border-radius:7px;font-size:12.5px;color:var(--t1);min-width:0}\n"
    ".p602-frow.is-up{color:var(--t2)}\n"
    ".p602-frow.is-hover{background:var(--raise)}\n"
    ".p602-fnm{font-size:12.5px;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}\n"
    ".p602-fchv{margin-left:auto;color:var(--t4);flex:none}\n"
    ".p602-secfoot{border-top:1px solid var(--line);padding:6px;display:flex;flex-direction:column;gap:1px;background:var(--main)}\n"
    ".p602-srow{display:flex;align-items:center;gap:9px;height:31px;padding:0 8px;border-radius:7px;font-size:12.5px;color:var(--t1);min-width:0}\n"
    ".p602-srow-hint{margin-left:auto;font-size:11.5px;color:var(--t3);white-space:nowrap}\n"
    ".p602-stepfoot{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-top:4px}\n"
    ".p602-stepfoot-r{display:flex;align-items:center;gap:8px}\n"
    ".p602-btn-disabled{opacity:.42;cursor:not-allowed}\n"
    ".p602-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:stretch}\n"
    ".p602-scard{background:var(--main);border:1px solid var(--line2);border-radius:14px;padding:16px 18px;display:flex;flex-direction:column;gap:12px;min-width:0}\n"
    ".p602-scard-hd{display:flex;align-items:baseline;justify-content:space-between;gap:8px;min-width:0}\n"
    ".p602-scard-hd b{font-size:13px;font-weight:600;color:var(--t1)}\n"
    ".p602-scard-hd span{font-size:11.5px;color:var(--t3);white-space:nowrap}\n"
    ".p602-added-box{border:1px solid var(--line);border-radius:10px;background:var(--bg);overflow:hidden}\n"
    ".p602-added-row{display:flex;align-items:center;gap:9px;padding:9px 12px;min-width:0}\n"
    ".p602-modal{border:1px solid var(--line2);border-radius:12px;background:var(--p602-elev);box-shadow:var(--p597-pop-sh);overflow:hidden;display:flex;flex-direction:column;min-width:0}\n"
    ".p602-modal-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:11px 14px 8px;border-bottom:1px solid var(--line)}\n"
    ".p602-modal-hd b{font-size:13px;font-weight:600;color:var(--t1)}\n"
    ".p602-sibl-row{display:flex;align-items:center;gap:8px;min-height:36px;padding:4px 8px;border-radius:8px;min-width:0}\n"
    ".p602-sibl-row.is-hover{background:var(--raise)}\n"
    "</style>"
)


# ---------------------------------------------------------------------------
# 2. Section & TOC definitions
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#settings-reset-app-data">Settings · Maintenance — Reset app data</a>'
TOC_MARKER = '<a href="#welcome-add-project-picker">'
TOC_LINK = '<a href="#welcome-add-project-picker">Welcome &amp; Sidebar &middot; Add a project picker</a>'

SEC_ANCHOR = '<section id="shell-sidebar-dragging">'
SEC_MARKER = '<section id="welcome-add-project-picker">'

SUBFOLDERS = ("crates", "desktop", "docs", "migrations", "scripts", "target")

MAIN_PICKER_HTML = (
    '<div class="p602-picker">'
    '<div class="p602-pathbar">'
    '<div class="p602-pathinp is-focused" role="textbox" aria-label="Folder path">'
    '<svg class="ic sm t3" aria-hidden="true"><use href="#i-folder"/></svg>'
    '<span class="p602-path-txt">~/Documents/Github/orbyn-engineering/repo/orbyn-compute/<span class="p602-caret" aria-hidden="true"></span></span>'
    '</div>'
    '<span class="p602-choose" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg><span>Choose folder&hellip;</span><span class="p602-kbd">&#8984;O</span></span>'
    '</div>'
    '<div class="p602-crumbs" aria-label="Folder path breadcrumbs">'
    '<span class="p602-crumb">~</span><span class="p602-csep">&rsaquo;</span>'
    '<span class="p602-crumb">&hellip;</span><span class="p602-csep">&rsaquo;</span>'
    '<span class="p602-crumb">orbyn-engineering</span><span class="p602-csep">&rsaquo;</span>'
    '<span class="p602-crumb">repo</span><span class="p602-csep">&rsaquo;</span>'
    '<span class="p602-crumb is-cur">orbyn-compute</span>'
    '</div>'
    '<div class="p602-cur-wrap">'
    '<div class="p602-cur">'
    '<div class="p602-cur-main">'
    '<svg class="ic" aria-hidden="true"><use href="#i-git"/></svg>'
    '<div class="p602-cur-info">'
    '<div class="p602-cur-top"><span class="p602-cur-nm">orbyn-compute</span><span class="p602-pill">Git repo</span></div>'
    '<span class="p602-cur-parent">&hellip;/orbyn-engineering/repo</span>'
    '</div>'
    '</div>'
    '<span class="p602-add-primary" role="button">Add "orbyn-compute"</span>'
    '</div>'
    '</div>'
    '<div class="p602-list-hd"><span>Folders</span></div>'
    '<div class="p602-flist">'
    '<div class="p602-frow is-up"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg><span class="p602-fnm">Up to repo</span></div>'
    + "".join(
        f'<div class="p602-frow"><svg class="ic sm t3" aria-hidden="true"><use href="#i-folder"/></svg><span class="p602-fnm">{name}</span><svg class="ic sm p602-fchv" aria-hidden="true"><use href="#i-right"/></svg></div>'
        for name in SUBFOLDERS
    )
    + '</div>'
    '<div class="p602-secfoot">'
    '<div class="p602-srow"><svg class="ic sm t3" aria-hidden="true"><use href="#i-plus"/></svg><span>New project</span><span class="p602-srow-hint">README and first commit</span></div>'
    '<div class="p602-srow"><svg class="ic sm t3" aria-hidden="true"><use href="#i-download"/></svg><span>Clone a repository</span><span class="p602-srow-hint">Git URL or owner/name</span></div>'
    '</div>'
    '</div>'
)

STATE_A_CARD = (
    '<div class="p602-scard">'
    '<div class="p602-scard-hd"><b>State A &mdash; Added</b><span>&#10003; Added + Continue enabled</span></div>'
    '<div class="p602-cur">'
    '<div class="p602-cur-main">'
    '<svg class="ic" aria-hidden="true"><use href="#i-git"/></svg>'
    '<div class="p602-cur-info">'
    '<div class="p602-cur-top"><span class="p602-cur-nm">orbyn-compute</span><span class="p602-pill">Git repo</span></div>'
    '<span class="p602-cur-parent">&hellip;/orbyn-engineering/repo</span>'
    '</div>'
    '</div>'
    '<span class="p602-pill is-added">&#10003; Added</span>'
    '</div>'
    '<div class="p602-added-box">'
    '<div class="p602-list-hd" style="padding:7px 12px 2px"><span>Added</span></div>'
    '<div class="p602-added-row">'
    '<svg class="ic sm" style="color:var(--p602-ok-tx)" aria-hidden="true"><use href="#i-check"/></svg>'
    '<div class="p602-cur-info">'
    '<div class="p602-cur-top"><span class="p602-cur-nm" style="font-size:12.5px">orbyn-compute</span><span class="p602-pill">Git repo</span></div>'
    '<span class="p602-cur-parent">&hellip;/orbyn-engineering/repo</span>'
    '</div>'
    '</div>'
    '</div>'
    '<div class="p602-stepfoot" style="margin-top:auto;padding-top:6px">'
    '<span class="ghost">Back</span>'
    '<span class="btn">Continue</span>'
    '</div>'
    '</div>'
)

SIBLING_REPOS = ("orbyn-compute", "orbyn-engineering", "orbyn-planner")

STATE_B_CARD = (
    '<div class="p602-scard">'
    '<div class="p602-scard-hd"><b>State B &mdash; Sibling Git repos &amp; Sidebar + Add project modal</b><span>repo parent</span></div>'
    '<div class="p602-modal">'
    '<div class="p602-modal-hd"><b>Add a project</b><span class="icb" aria-label="Close"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></div>'
    '<div class="p602-pathbar" style="padding:8px 10px 6px;gap:6px">'
    '<div class="p602-pathinp" style="height:32px;padding:0 8px;gap:6px">'
    '<svg class="ic sm t3" aria-hidden="true"><use href="#i-folder"/></svg>'
    '<span class="p602-path-txt" style="font-size:11px">~/Documents/Github/orbyn-engineering/repo/</span>'
    '</div>'
    '<span class="p602-choose" style="height:32px;padding:0 9px;gap:5px;font-size:11.5px"><span>Choose folder&hellip;</span><span class="p602-kbd" style="font-size:10.5px">&#8984;O</span></span>'
    '</div>'
    '<div class="p602-crumbs" style="padding:0 12px 7px;font-size:11.5px">'
    '<span class="p602-crumb">~</span><span class="p602-csep">&rsaquo;</span>'
    '<span class="p602-crumb">&hellip;</span><span class="p602-csep">&rsaquo;</span>'
    '<span class="p602-crumb">orbyn-engineering</span><span class="p602-csep">&rsaquo;</span>'
    '<span class="p602-crumb is-cur">repo</span>'
    '</div>'
    '<div class="p602-list-hd" style="padding:2px 12px 4px"><span>Folders</span></div>'
    '<div class="p602-flist" style="padding:0 6px 8px">'
    + "".join(
        f'<div class="p602-sibl-row{" is-hover" if name == "orbyn-compute" else ""}">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-git"/></svg>'
        f'<span class="p602-fnm" style="font-weight:500">{name}</span>'
        '<span class="p602-pill">Git repo</span>'
        '<span class="p602-add-ghost" style="margin-left:auto" role="button">Add</span>'
        '</div>'
        for name in SIBLING_REPOS
    )
    + '<div class="p602-sibl-row">'
    '<svg class="ic sm t3" aria-hidden="true"><use href="#i-folder"/></svg>'
    '<span class="p602-fnm">scratch</span>'
    '<svg class="ic sm p602-fchv" aria-hidden="true"><use href="#i-right"/></svg>'
    '</div>'
    '</div>'
    '</div>'
    '</div>'
)

SEC_ADD_PROJECT_PICKER = (
    '<section id="welcome-add-project-picker">'
    '<h2>Welcome &amp; Sidebar &middot; Add a project picker <span class="sbb-label">Beta</span></h2>'
    '<p>Mirrors Eng 3&rsquo;s signed-off <strong>Add a project</strong> redesign across Welcome Step 2 and the Sidebar '
    '<code>+ Add project</code> modal: always-mounted editable mono path bar with crisp focus ring and top-right '
    '<code>Choose folder&hellip;</code> (borderless <code>&#8984;O</code> hint), clickable collapsed breadcrumbs, sunken current-folder '
    'action card with <code>Git repo</code> pill and flush-right <code>Add "orbyn-compute"</code>, clean short subfolder rows '
    '(<code>&uarr; Up to repo</code> + <code>crates</code>, <code>desktop</code>, <code>docs</code>, <code>migrations</code>, '
    '<code>scripts</code>, <code>target</code> with zero repeated full paths or noisy <code>Folder</code> labels), plus '
    'side-by-side <strong>Added</strong> and <strong>Sibling Git repos</strong> states. Legacy frames '
    '<code>#welcome-add-project</code>, <code>#welcome-add-project-added</code>, and <code>#add-project</code> keep the '
    'older repeated-path <code>Browse this computer</code> view so existing anchors stay intact.</p>'
    '<div class="stage">'
    '<div class="app p582-stage p602-stage">'
    '<div class="app uni has-side p597-win p602-win">'
    + titlebar_html() +
    '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
    + calm_empty_sidebar() +
    '<main class="p602-main">'
    '<div class="p602-doc">'
    '<div class="stepper" aria-label="Step 2 of 3"><i class="on"></i><i class="on"></i><i></i>'
    '<span class="t3" style="font-size:12px">Step 2 of 3</span></div>'
    '<div class="p602-hd"><h4>Add a project</h4><p>Open a local folder in place or clone a repo.</p></div>'
    + MAIN_PICKER_HTML +
    '<div class="p602-stepfoot">'
    '<span class="ghost">Back</span>'
    '<div class="p602-stepfoot-r">'
    '<span class="ghost">Skip for now</span>'
    '<span class="btn p602-btn-disabled" aria-disabled="true">Continue</span>'
    '</div>'
    '</div>'
    '</div>'
    '</main>'
    '</div>'
    '</div>'
    '<div class="p602-grid">'
    + STATE_A_CARD
    + STATE_B_CARD +
    '</div>'
    '</div>'
    '</div>'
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
    assert toc_m, "missing <nav class=\"toc\">"
    toc_open, toc_body, toc_close = toc_m.groups()
    new_toc_body, c = insert_after_if_missing(toc_body, TOC_MARKER, TOC_ANCHOR, TOC_LINK)
    if c:
        src = src[: toc_m.start()] + toc_open + new_toc_body + toc_close + src[toc_m.end() :]
        changes += c

    src, c = insert_before_if_missing(src, SEC_MARKER, SEC_ANCHOR, SEC_ADD_PROJECT_PICKER)
    changes += c
    return src, changes


def main():
    with open(ENG_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    out, changes = apply_pass(src)
    total_sids, byte_len = check_html_file(
        "engineer-designs.html",
        out,
        check_sids=["settings-reset-app-data", "welcome-add-project-picker"],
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
