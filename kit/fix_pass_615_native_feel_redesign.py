#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 615: Canonical Native-Feel Design System Refresh in artifacts/engineer-designs.html.

Reads and validates `tokens/orbyn-native-feel-tokens.json`, then inserts seven
`Planned` frames right after `#native-ide-header-tray` (with matching
`<nav class="toc">` links and scoped `.p615-*` Light/Dark/Dim CSS):
1. `#nf-tokens-primitives`
2. `#nf-main-workspace`
3. `#nf-living-crew-hub`
4. `#nf-workbench-terminal`
5. `#nf-prs-issues`
6. `#nf-settings-appearance`
7. `#nf-context-menu-tray`

Idempotent; supports --dry-run.
"""
import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG_PATH = os.path.join(ROOT, "artifacts", "engineer-designs.html")
TOKENS_PATH = os.path.join(ROOT, "tokens", "orbyn-native-feel-tokens.json")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000

TOC_RE = re.compile(r'(<nav\b[^>]*class="toc"[^>]*>)(.*?)(</nav>)', re.DOTALL)

FRAME_IDS = [
    "nf-tokens-primitives",
    "nf-main-workspace",
    "nf-living-crew-hub",
    "nf-workbench-terminal",
    "nf-prs-issues",
    "nf-settings-appearance",
    "nf-context-menu-tray",
]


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


def load_and_validate_tokens():
    with open(TOKENS_PATH, "r", encoding="utf-8") as f:
        tokens = json.load(f)

    meta = tokens["meta"]
    assert meta["issue"] == "orbyn-dev/orbyn-designs#1030"
    assert meta["pillStyle"] == "borderless-soft-fill"
    assert meta["iconContract"] == {"strokeWidthPx": 1, "style": "crisp-hairline"}
    assert meta["fonts"] == {
        "ui": "Geist",
        "mono": "JetBrains Mono",
        "monoLigatures": False,
    }

    for theme_name in ("light", "dark", "dim"):
        t = tokens["themes"][theme_name]
        for req in ("bg", "main", "line", "actionBorder", "statusPills", "roles", "shadows"):
            assert req in t, f"missing {req} in theme {theme_name}"
        for pill_name, pill_val in t["statusPills"].items():
            assert "bg" in pill_val and "text" in pill_val, (theme_name, pill_name)
            for forbidden in ("border", "borderColor", "outline"):
                assert forbidden not in pill_val, (
                    f"forbidden border token on {theme_name}.statusPills.{pill_name}"
                )
        for role_name in ("chief", "builder", "reviewer", "researcher"):
            assert role_name in t["roles"], (theme_name, role_name)
        for sh_name in ("popover", "sheet", "composer", "inspector"):
            assert sh_name in t["shadows"], (theme_name, sh_name)

    layout = tokens["layout"]
    assert layout["sidebarWidth"] == 244
    assert layout["inspectorWidth"] == 380
    assert layout["settingsContentMaxWidth"] == 680
    assert layout["terminalHeaderHeight"] == 36
    assert layout["trayWidth"] == 336
    assert layout["radii"] == {
        "composer": 20,
        "userBubble": 18,
        "menu": 14,
        "card": 14,
        "inspector": 14,
        "pill": 999,
    }

    motion = tokens["motion"]
    assert motion["fpsTarget"] == 120
    assert motion["springs"]["snappy"] == {"k": 480, "d": 34}
    assert motion["springs"]["drawer"] == {"k": 360, "d": 32}
    assert motion["springs"]["handoff"] == {"k": 280, "d": 24}
    for state in ("idle", "thinking", "coding", "reviewing", "waiting", "done", "failed"):
        st = motion["botFaces"][state]
        assert st["properties"] == ["transform", "opacity"], (state, st["properties"])

    return tokens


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


# ---------------------------------------------------------------------------
# 1. Scoped .p615-* CSS generated from tokens/orbyn-native-feel-tokens.json
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 615: Canonical Native-Feel Design System Refresh */"
CSS_ANCHOR = '</style>\n<svg width="0" height="0" style'


def build_css_block(tokens):
    th_l = tokens["themes"]["light"]
    th_d = tokens["themes"]["dark"]
    th_m = tokens["themes"]["dim"]
    lay = tokens["layout"]
    rad = lay["radii"]

    def theme_vars(t):
        sp = t["statusPills"]
        rl = t["roles"]
        sh = t["shadows"]
        return (
            f'--bg:{t["bg"]};--main:{t["main"]};--raise:{t["raise"]};--sel:{t["sel"]};'
            f'--line:{t["line"]};--line2:{t["actionBorder"]};'
            f'--t1:{t["text"]["primary"]};--t2:{t["text"]["secondary"]};'
            f'--t3:{t["text"]["tertiary"]};--t4:{t["text"]["muted"]};'
            f'--btn:{t["primaryButton"]["bg"]};--btnt:{t["primaryButton"]["text"]};'
            f'--p615-act-bd:{t["actionBorder"]};--p615-pop:{t["popoverSurface"]};'
            f'--p615-bubble:{t["userBubble"]};'
            f'--p615-sh-pop:{sh["popover"]};--p615-sh-sheet:{sh["sheet"]};'
            f'--p615-sh-comp:{sh["composer"]};--p615-sh-insp:{sh["inspector"]};'
            f'--p615-w-bg:{sp["working"]["bg"]};--p615-w-tx:{sp["working"]["text"]};'
            f'--p615-ok-bg:{sp["done"]["bg"]};--p615-ok-tx:{sp["done"]["text"]};'
            f'--p615-wt-bg:{sp["waiting"]["bg"]};--p615-wt-tx:{sp["waiting"]["text"]};'
            f'--p615-fl-bg:{sp["failed"]["bg"]};--p615-fl-tx:{sp["failed"]["text"]};'
            f'--p615-pv-bg:{sp["preview"]["bg"]};--p615-pv-tx:{sp["preview"]["text"]};'
            f'--p615-pl-bg:{sp["pathLink"]["bg"]};--p615-pl-tx:{sp["pathLink"]["text"]};'
            f'--p615-r-chief:{rl["chief"]["accent"]};--p615-r-chief-s:{rl["chief"]["soft"]};'
            f'--p615-r-build:{rl["builder"]["accent"]};--p615-r-build-s:{rl["builder"]["soft"]};'
            f'--p615-r-rev:{rl["reviewer"]["accent"]};--p615-r-rev-s:{rl["reviewer"]["soft"]};'
            f'--p615-r-res:{rl["researcher"]["accent"]};--p615-r-res-s:{rl["researcher"]["soft"]}'
        )

    rules = [
        f".app.p615-stage{{{theme_vars(th_l)};--p615-term:#fafafa;--p615-track:rgba(0,0,0,.08);--p615-diff-add:rgba(16,185,129,.08);--p615-diff-del:rgba(239,68,68,.07);width:1200px;height:auto;display:flex;flex-direction:column;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:var(--bg);color:var(--t1);box-sizing:border-box}}",
        f'.app[data-th="dark"].p615-stage{{{theme_vars(th_d)};--p615-term:#050506;--p615-track:rgba(255,255,255,.11);--p615-diff-add:rgba(16,185,129,.12);--p615-diff-del:rgba(239,68,68,.12)}}',
        f'.app[data-th="dim"].p615-stage{{{theme_vars(th_m)};--p615-term:#111113;--p615-track:rgba(255,255,255,.12);--p615-diff-add:rgba(52,211,153,.11);--p615-diff-del:rgba(248,113,113,.11)}}',
        ".p615-pad{padding:20px;gap:16px}",
        ".p615-mono,section[id^=\"nf-\"] code,.p615-code,.p615-kbd,.p615-kicker,.p615-path,.p615-term-line{font-family:var(--mono);font-variant-ligatures:none}",
        ".p615-kicker{font-size:10.5px;color:var(--t3);letter-spacing:.01em}",
        ".p615-ic{width:15px;height:15px;stroke:currentColor;fill:none;stroke-width:1.45;stroke-linecap:round;stroke-linejoin:round;flex:none}",
        ".p615-ic.xs{width:13px;height:13px}",
        ".p615-pl{width:14px;height:14px;flex:none;color:var(--t2)}",
        # Borderless whisper-soft status pills (ZERO borders)
        f".p615-pill{{display:inline-flex;align-items:center;gap:5px;height:21px;padding:0 8px;border-radius:{rad['pill']}px;border:0;font-size:11px;font-weight:500;white-space:nowrap;flex:none;line-height:1}}",
        ".p615-pill.work{background:var(--p615-w-bg);color:var(--p615-w-tx)}",
        ".p615-pill.done{background:var(--p615-ok-bg);color:var(--p615-ok-tx)}",
        ".p615-pill.wait{background:var(--p615-wt-bg);color:var(--p615-wt-tx)}",
        ".p615-pill.fail{background:var(--p615-fl-bg);color:var(--p615-fl-tx)}",
        ".p615-pill.prev{background:var(--p615-pv-bg);color:var(--p615-pv-tx)}",
        ".p615-dot{width:5.5px;height:5.5px;border-radius:50%;background:currentColor;flex:none}",
        f".p615-path{{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 7px;border-radius:{rad['pill']}px;border:0;background:var(--p615-pl-bg);color:var(--p615-pl-tx);font-size:11px}}",
        # Hairline rounded-full Action Pills & primary buttons
        f".p615-act{{height:28px;padding:0 12px;border-radius:{rad['pill']}px;font-size:12px;font-weight:500;display:inline-flex;align-items:center;justify-content:center;gap:5px;white-space:nowrap;flex:none;line-height:1;cursor:pointer}}",
        ".p615-act.sm{height:24px;padding:0 10px;font-size:11.5px}",
        ".p615-act.pri{background:var(--btn);color:var(--btnt);border:1px solid var(--btn)}",
        ".p615-act.hair{background:var(--main);color:var(--t1);border:1px solid var(--p615-act-bd)}",
        ".p615-act.gho{background:transparent;color:var(--t2);border:1px solid transparent}",
        ".p615-act.del{background:transparent;color:var(--p615-fl-tx);border:1px solid var(--p615-act-bd)}",
        ".p615-ibtn{width:26px;height:26px;border-radius:999px;display:inline-flex;align-items:center;justify-content:center;color:var(--t3);flex:none}",
        ".p615-ibtn.hair{border:1px solid var(--p615-act-bd);background:var(--main);color:var(--t1)}",
        ".p615-ibtn.on{background:var(--sel);color:var(--t1)}",
        # Native controls: ToggleSwitch, Segmented, Popover, Disclosure, Splitter
        ".p615-sw{width:30px;height:18px;border-radius:999px;background:var(--sel);padding:2px;display:inline-flex;align-items:center;flex:none;border:1px solid var(--line)}",
        ".p615-sw i{width:12px;height:12px;border-radius:50%;background:var(--main);box-shadow:0 1px 2px rgba(0,0,0,.18);display:block}",
        ".p615-sw.on{background:var(--btn);border-color:var(--btn);justify-content:flex-end}",
        ".p615-sw.on i{background:var(--btnt)}",
        ".p615-seg{height:26px;padding:2px;border-radius:999px;background:var(--raise);border:1px solid var(--line);display:inline-flex;align-items:center;gap:2px;flex:none}",
        ".p615-seg-i{height:20px;padding:0 9px;border-radius:999px;font-size:11px;font-weight:500;color:var(--t3);display:inline-flex;align-items:center;white-space:nowrap}",
        ".p615-seg-i.on{background:var(--main);color:var(--t1);box-shadow:0 1px 2px rgba(0,0,0,.08)}",
        f".p615-pop{{border-radius:{rad['menu']}px;background:var(--p615-pop);backdrop-filter:blur(18px);border:1px solid var(--line);box-shadow:var(--p615-sh-pop);padding:4px;display:flex;flex-direction:column;gap:1px}}",
        ".p615-pop-i{height:28px;padding:0 8px;border-radius:8px;display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t2)}",
        ".p615-pop-i.on{background:var(--sel);color:var(--t1);font-weight:500}",
        ".p615-pop-i.del{color:var(--p615-fl-tx)}",
        ".p615-mdiv{height:1px;background:var(--line);margin:3px 6px}",
        ".p615-sel{height:28px;padding:0 9px;border-radius:8px;background:var(--main);border:1px solid var(--p615-act-bd);display:flex;align-items:center;gap:7px;font-size:12px;color:var(--t1)}",
        ".p615-disc{border-top:1px solid var(--line);padding:7px 2px;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--t2)}",
        ".p615-split{height:5px;position:relative;display:flex;align-items:center;justify-content:center}",
        ".p615-split::before{content:'';position:absolute;left:0;right:0;height:1px;background:var(--line)}",
        ".p615-split.act::before{height:2px;background:var(--p615-w-tx)}",
        ".p615-grab{width:32px;height:3px;border-radius:999px;background:var(--t4);position:relative;z-index:1}",
        ".p615-split.act .p615-grab{background:var(--p615-w-tx)}",
        # Frame 1 grid & 7-state GPU BotFace animations
        ".p615-g3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}",
        f".p615-card{{background:var(--main);border:1px solid var(--line);border-radius:{rad['card']}px;padding:14px;display:flex;flex-direction:column;gap:10px;min-width:0}}",
        ".p615-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12.5px;font-weight:600;color:var(--t1)}",
        ".p615-swatches{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}",
        ".p615-th-mini{border:1px solid var(--line);border-radius:10px;padding:8px;display:flex;flex-direction:column;gap:5px}",
        ".p615-th-bar{height:24px;border-radius:6px;display:grid;grid-template-columns:20px 1fr;overflow:hidden;border:1px solid rgba(128,128,128,.16)}",
        ".p615-row{display:flex;align-items:center;gap:6px;flex-wrap:wrap}",
        ".p615-bot7{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px}",
        ".p615-bot-tile{border:1px solid var(--line);border-radius:11px;padding:10px 6px;display:flex;flex-direction:column;align-items:center;gap:6px;background:var(--bg);text-align:center}",
        ".p615-bot-idle .p597-eyes{animation:p597-blink 4.5s cubic-bezier(.22,1,.36,1) infinite}",
        ".p615-bot-thinking .p597-eyes{animation:p597-look 3.2s ease-in-out infinite}",
        ".p615-bot-coding .p597-face{animation:p597-bob 2s ease-in-out infinite}",
        ".p615-bot-reviewing .p597-face{animation:p615-tilt 2.6s ease-in-out infinite}",
        ".p615-bot-waiting{animation:p615-wait 2.4s ease-in-out infinite}",
        ".p615-bot-done .p597-face{animation:p615-settle .42s cubic-bezier(.22,1,.36,1) 1}",
        ".p615-bot-failed{opacity:.78}.p615-bot-failed .p597-face{animation:p615-shake .52s cubic-bezier(.36,.07,.19,.97) 1}",
        "@keyframes p615-tilt{0%,100%{transform:rotate(0deg)}45%{transform:rotate(-5deg)}}",
        "@keyframes p615-wait{0%,100%{opacity:1}50%{opacity:.72}}",
        "@keyframes p615-settle{0%{transform:translateY(-2px) scale(.97)}100%{transform:translateY(0) scale(1)}}",
        "@keyframes p615-shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-2px)}75%{transform:translateX(2px)}}",
        # Window chrome & Titlebar
        ".p615-win-bar{height:38px;padding:0 12px 0 14px;display:grid;grid-template-columns:230px 1fr auto;align-items:center;border-bottom:1px solid var(--line);background:var(--bg)}",
        ".p615-tl{display:inline-flex;align-items:center;gap:7px;width:62px;flex:none}",
        ".p615-tl i{width:11px;height:11px;border-radius:50%;display:block;opacity:.85}",
        ".p615-tl-r{background:#ff5f57}.p615-tl-y{background:#febc2e}.p615-tl-g{background:#28c840}",
        # Frame 2: Main Workspace (244px sidebar | main thread | 380px floating inspector)
        f".p615-ws{{display:grid;grid-template-columns:{lay['sidebarWidth']}px minmax(0,1fr) {lay['inspectorWidth']}px;min-height:600px;background:var(--main)}}",
        ".p615-sb{background:var(--bg);border-right:1px solid var(--line);padding:10px;display:flex;flex-direction:column;gap:8px;min-width:0}",
        ".p615-qj{flex:1;height:28px;padding:0 9px;border-radius:8px;border:1px solid var(--line);background:var(--main);display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t3);min-width:0}",
        ".p615-nav-i{height:27px;padding:0 8px;border-radius:7px;display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t2);min-width:0}",
        ".p615-nav-i.on{background:var(--sel);color:var(--t1);font-weight:500}",
        ".p615-ell{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}",
        ".p615-sb-lbl{padding:6px 8px 2px;font-size:10.5px;font-weight:500;color:var(--t3);display:flex;align-items:center;justify-content:space-between}",
        ".p615-sb-foot{margin-top:auto;padding-top:8px;border-top:1px solid var(--line)}",
        ".p615-canvas{display:flex;flex-direction:column;min-width:0;background:var(--main)}",
        ".p615-th-hd{height:40px;padding:0 16px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:10px}",
        ".p615-strip{padding:8px 16px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:10px;background:var(--main)}",
        ".p615-handoff{display:flex;align-items:center;gap:6px;min-width:0}",
        ".p615-node{display:inline-flex;align-items:center;gap:5px;padding:2px 7px 2px 3px;border-radius:999px;font-size:11.5px;color:var(--t2)}",
        ".p615-node.on{background:var(--raise);color:var(--t1);font-weight:500}",
        ".p615-arc{width:14px;height:8px;color:var(--t4);flex:none}",
        ".p615-msgs{flex:1;padding:16px 22px;display:flex;flex-direction:column;gap:14px}",
        f".p615-ubub{{align-self:flex-end;max-width:78%;padding:9px 13px;border-radius:{rad['userBubble']}px;background:var(--p615-bubble);color:var(--t1);font-size:12.5px;line-height:1.45}}",
        ".p615-prose{font-size:12.5px;line-height:1.55;color:var(--t1);display:flex;flex-direction:column;gap:8px}",
        f".p615-need{{border:1px solid var(--line);border-radius:{rad['card']}px;padding:11px 13px;display:flex;align-items:center;justify-content:space-between;gap:12px}}",
        ".p615-comp-wrap{padding:0 18px 14px}",
        f".p615-comp{{border-radius:{rad['composer']}px;border:1px solid var(--line);background:var(--main);box-shadow:var(--p615-sh-comp);padding:10px 12px 9px;display:flex;flex-direction:column;gap:9px}}",
        ".p615-comp-foot{display:flex;align-items:center;justify-content:space-between;gap:8px}",
        ".p615-send{width:26px;height:26px;border-radius:999px;background:var(--btn);color:var(--btnt);display:inline-flex;align-items:center;justify-content:center;flex:none}",
        ".p615-insp-wrap{padding:10px 10px 10px 0;background:var(--main);display:flex}",
        f".p615-insp{{flex:1;border-radius:{rad['inspector']}px;border:1px solid var(--line);background:var(--bg);box-shadow:var(--p615-sh-insp);display:flex;flex-direction:column;overflow:hidden;min-width:0}}",
        ".p615-insp-hd{height:38px;padding:0 10px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between}",
        ".p615-insp-row{padding:8px 12px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px;font-size:12px}",
        # Frame 3: Living Crew Hub
        ".p615-g4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}",
        ".p615-crew-foot{margin-top:auto;padding-top:9px;border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:6px}",
        ".p615-g2-plan{display:grid;grid-template-columns:1.15fr .85fr;gap:14px}",
        ".p615-meter{height:6px;border-radius:999px;background:var(--p615-track);overflow:hidden}",
        ".p615-meter>i{display:block;height:100%;border-radius:999px;background:var(--p615-w-tx)}",
        ".p615-step{padding:7px 0;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px;font-size:12px;min-width:0}",
        ".p615-step:last-child{border-bottom:0}",
        # Frame 4: IDE Workbench & Minimal 36px Terminal
        f".p615-ide{{display:grid;grid-template-columns:{lay['sidebarWidth']}px minmax(0,1fr);min-height:540px;background:var(--main)}}",
        ".p615-search-in{height:28px;padding:0 9px;border-radius:8px;border:1px solid var(--line);background:var(--main);display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t3)}",
        ".p615-tree-r{height:24px;display:flex;align-items:center;gap:6px;font-size:12px;color:var(--t2);border-radius:6px;padding-right:6px}",
        ".p615-tree-r.on{background:var(--sel);color:var(--t1);font-weight:500}",
        ".p615-diff-hd{height:38px;padding:0 14px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between}",
        ".p615-diff-body{padding:8px 0;font-size:11.5px;line-height:1.6}",
        ".p615-dline{padding:0 14px;display:grid;grid-template-columns:34px 1fr;gap:10px;white-space:pre}",
        ".p615-dline.add{background:var(--p615-diff-add)}.p615-dline.del{background:var(--p615-diff-del)}",
        f".p615-term-hd{{height:{lay['terminalHeaderHeight']}px;padding:0 10px;background:var(--bg);border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between}}",
        ".p615-ttab{height:24px;padding:0 9px;border-radius:7px;background:var(--main);border:1px solid var(--line);display:inline-flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t1)}",
        ".p615-term-out{flex:1;background:var(--p615-term);padding:12px 14px;font-size:11.5px;line-height:1.58;color:var(--t2);display:flex;flex-direction:column;gap:3px}",
        ".p615-term-in{padding:8px 14px;border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;font-size:11.5px;color:var(--t2)}",
        # Frame 5: Calm 3-Column PRs & Issues
        ".p615-pr-grid{display:grid;grid-template-columns:276px minmax(0,1fr) 276px;min-height:480px;background:var(--main)}",
        ".p615-pr-item{padding:9px 10px;border-radius:9px;display:flex;flex-direction:column;gap:3px}",
        ".p615-pr-item.on{background:var(--sel)}",
        ".p615-rail{background:var(--bg);border-left:1px solid var(--line);padding:14px;display:flex;flex-direction:column;gap:14px}",
        ".p615-chk-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:5px 0;font-size:12px}",
        # Frame 6: Settings & Appearance
        ".p615-set-grid{display:grid;grid-template-columns:216px minmax(0,1fr);min-height:520px;background:var(--main)}",
        f".p615-set-in{{max-width:{lay['settingsContentMaxWidth']}px;width:100%;margin:0 auto;padding:22px 24px;display:flex;flex-direction:column;gap:16px}}",
        ".p615-set-row{padding:11px 0;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:12px}",
        ".p615-th-card{border:1px solid var(--line);border-radius:11px;padding:9px;display:flex;flex-direction:column;gap:7px;background:var(--bg)}",
        ".p615-th-card.on{border-color:var(--btn);box-shadow:0 0 0 1px var(--btn)}",
        # Frame 7: Context Menu & 336px Tray
        f".p615-ov-grid{{display:grid;grid-template-columns:minmax(0,1fr) {lay['trayWidth']}px;gap:24px;align-items:start}}",
        f".p615-tray{{width:{lay['trayWidth']}px;border-radius:{rad['menu']}px;background:var(--p615-pop);backdrop-filter:blur(18px);border:1px solid var(--line);box-shadow:var(--p615-sh-sheet);overflow:hidden;display:flex;flex-direction:column}}",
        ".p615-tray-sec{padding:8px 10px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:4px}",
        ".p615-tray-row{height:27px;padding:0 7px;border-radius:7px;display:flex;align-items:center;gap:7px;font-size:12px}",
        ".p615-tray-row.on{background:var(--raise)}",
        # Reduced motion compliance
        "@media (prefers-reduced-motion:reduce){.p615-bot-idle .p597-eyes,.p615-bot-thinking .p597-eyes,.p615-bot-coding .p597-face,.p615-bot-reviewing .p597-face,.p615-bot-waiting,.p615-bot-done .p597-face,.p615-bot-failed .p597-face{animation:none!important;transition:opacity 120ms ease}}",
    ]
    return f"\n{CSS_MARKER}\n" + "\n".join(rules) + f"\n{CSS_ANCHOR}"


# ---------------------------------------------------------------------------
# 2. Helpers
# ---------------------------------------------------------------------------

EYES_BY_ROLE = {
    "build": '<g class="p597-eyes"><rect x="23" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/><rect x="36.2" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/></g>',
    "review": '<g class="p597-eyes"><rect x="24.2" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/><rect x="35.6" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/></g>',
    "chief": '<g class="p597-eyes"><rect x="24.2" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/><rect x="35.4" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/></g>',
    "research": '<g class="p597-eyes" fill="#fff"><rect x="23.8" y="27.2" width="4.5" height="9.6" rx="2.25"/><rect x="35.7" y="28.6" width="4.5" height="7.6" rx="2.25"/></g>',
}


def bot_face(role, size_cls, state=None):
    svg = (
        f'<svg class="p597-face {size_cls}" viewBox="0 0 64 64" aria-hidden="true">'
        f'<use href="#bot-{role}-head"/>{EYES_BY_ROLE[role]}</svg>'
    )
    if state:
        return f'<span class="p615-bot-{state}" style="display:inline-flex">{svg}</span>'
    return svg


def ic(name, cls="p615-ic"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def pl(slug):
    return f'<svg class="p615-pl" aria-hidden="true"><use href="#pl-{slug}"/></svg>'


def pill(kind, label, icon_name=None, dot=False):
    lead = ic(icon_name, "p615-ic xs") if icon_name else ('<i class="p615-dot" aria-hidden="true"></i>' if dot else "")
    return f'<span class="p615-pill {kind}">{lead}{label}</span>'


def sw(on=False):
    return f'<span class="p615-sw{" on" if on else ""}" aria-hidden="true"><i></i></span>'


def win_bar(left_txt="", center_txt="", right_html=""):
    return (
        '<div class="p615-win-bar">'
        '<div style="display:flex;align-items:center;gap:10px">'
        '<span class="p615-tl" aria-hidden="true"><i class="p615-tl-r"></i><i class="p615-tl-y"></i><i class="p615-tl-g"></i></span>'
        f'<span style="font-size:12px;font-weight:500;color:var(--t2)">{left_txt}</span>'
        '</div>'
        f'<div style="text-align:center;font-size:12px;font-weight:500;color:var(--t2)">{center_txt}</div>'
        f'<div style="display:flex;align-items:center;gap:8px;justify-content:flex-end">{right_html}</div>'
        '</div>'
    )


def collab_strip(active_role="build"):
    nodes = [
        ("chief", "Chief", "done"),
        ("build", "Builder", "coding"),
        ("review", "Reviewer", "idle"),
        ("research", "Researcher", "thinking"),
    ]
    parts = []
    for idx, (r, lbl, st) in enumerate(nodes):
        on = " on" if r == active_role else ""
        parts.append(f'<span class="p615-node{on}">{bot_face(r, "sz-20", st)}<span>{lbl}</span></span>')
        if idx < len(nodes) - 1:
            parts.append('<svg class="p615-arc" viewBox="0 0 14 8" aria-hidden="true"><path d="M1 4h11m-3-3l3 3-3 3" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return (
        '<div class="p615-strip">'
        f'<div class="p615-handoff">{"".join(parts)}</div>'
        + pill("wait", "Needs you (1)", dot=True)
        + '</div>'
    )


# ---------------------------------------------------------------------------
# 3. TOC & Seven Planned Frames
# ---------------------------------------------------------------------------

TOC_ANCHOR = '<a href="#native-ide-header-tray">Desktop &middot; IDE-Docked Header &amp; Menu-Bar Tray Popover</a>'
TOC_MARKER = '<a href="#nf-tokens-primitives">'
TOC_LINKS = (
    '<a href="#nf-tokens-primitives">Phase 0 &middot; Native-Feel Tokens, Borderless Pills &amp; 120fps Primitives</a>'
    '<a href="#nf-main-workspace">Phase 0 &middot; Main Workspace, Living Strip, Composer &amp; Inspector</a>'
    '<a href="#nf-living-crew-hub">Phase 0 &middot; Living Crew Hub, Collaboration Strip &amp; Auto Session Plan</a>'
    '<a href="#nf-workbench-terminal">Phase 0 &middot; IDE Workbench: Explorer, Diff/Code &amp; Minimal 36px Terminal</a>'
    '<a href="#nf-prs-issues">Phase 0 &middot; Calm 3-Column Pull Requests &amp; Issues</a>'
    '<a href="#nf-settings-appearance">Phase 0 &middot; Settings: Theme Thumbnails &amp; Provider Engines</a>'
    '<a href="#nf-context-menu-tray">Phase 0 &middot; 14px Native Context Menu &amp; 336px Menu-Bar Tray</a>'
)

SEC_ANCHOR = '<section id="crew-bot-faces">'
SEC_MARKER = '<section id="nf-tokens-primitives">'


def build_frame_1():
    c1 = (
        '<div class="p615-card">'
        '<div class="p615-hd"><span>1. Surface Ladder &amp; Fonts</span><span class="p615-kicker">Light / Dark / Dim</span></div>'
        '<div class="p615-swatches">'
        '<div class="p615-th-mini" style="background:#f9f9fa;color:#111"><div class="p615-th-bar"><span style="background:#f9f9fa"></span><span style="background:#fff"></span></div><b style="font-size:11px">Light</b><span class="p615-kicker" style="color:rgba(0,0,0,.55)">#f9f9fa / #fff</span></div>'
        '<div class="p615-th-mini" style="background:#000;color:#fff;border-color:rgba(255,255,255,.1)"><div class="p615-th-bar"><span style="background:#000"></span><span style="background:#0a0a0a"></span></div><b style="font-size:11px">Dark</b><span class="p615-kicker" style="color:rgba(255,255,255,.55)">#000 / #0a0a0a</span></div>'
        '<div class="p615-th-mini" style="background:#101010;color:#fff;border-color:rgba(255,255,255,.1)"><div class="p615-th-bar"><span style="background:#101010"></span><span style="background:#161616"></span></div><b style="font-size:11px">Dim</b><span class="p615-kicker" style="color:rgba(255,255,255,.55)">#101010 / #161616</span></div>'
        '</div>'
        '<div class="p615-row"><span class="p615-path">Geist UI</span><span class="p615-path">JetBrains Mono: != >= -></span></div>'
        '<span class="p615-kicker">1px hairline icons &middot; monoLigatures: false</span>'
        '</div>'
    )
    c2 = (
        '<div class="p615-card">'
        '<div class="p615-hd"><span>2. Borderless Pills &amp; Actions</span><span class="p615-kicker">0px status border</span></div>'
        '<div class="p615-row">'
        + pill("work", "Working", dot=True)
        + pill("done", "Done", "check2")
        + pill("wait", "Needs you", dot=True)
        + pill("fail", "Failed")
        + pill("prev", "Preview")
        + '<span class="p615-path">tokens.css:14</span>'
        '</div>'
        '<div class="p615-row" style="padding-top:4px;border-top:1px solid var(--line)">'
        '<span class="p615-act pri sm">Approve</span>'
        '<span class="p615-act hair sm">Edit</span>'
        '<span class="p615-act hair sm">Peek</span>'
        '<span class="p615-act hair sm">Review</span>'
        '<span class="p615-act del sm">Delete</span>'
        '</div>'
        '<span class="p615-kicker">Soft translucent fills &middot; rounded-full hairline pills</span>'
        '</div>'
    )
    c3 = (
        '<div class="p615-card">'
        '<div class="p615-hd"><span>3. Native Controls &amp; Splitter</span><span class="p615-kicker">14px menu</span></div>'
        '<div class="p615-row" style="justify-content:space-between">'
        '<div class="p615-row">' + sw(False) + sw(True) + '<span class="p615-kicker">ToggleSwitch</span></div>'
        '<div class="p615-seg"><span class="p615-seg-i on">ADE</span><span class="p615-seg-i">IDE</span></div>'
        '</div>'
        '<div class="p615-sel">' + pl("claude") + '<span>Claude &middot; Sonnet 4.5</span><span style="margin-left:auto">' + ic("down", "p615-ic xs") + '</span></div>'
        '<div class="p615-disc">' + ic("right", "p615-ic xs") + '<span>DisclosureRow</span><span class="p615-path" style="margin-left:auto">3</span></div>'
        '<div class="p615-split act"><span class="p615-grab" aria-hidden="true"></span></div>'
        '</div>'
    )

    states = [
        ("chief", "idle", "Idle", "prev"),
        ("research", "thinking", "Thinking", "work"),
        ("build", "coding", "Coding", "work"),
        ("review", "reviewing", "Reviewing", "done"),
        ("chief", "waiting", "Waiting", "wait"),
        ("build", "done", "Done", "done"),
        ("review", "failed", "Failed", "fail"),
    ]
    tiles = "".join(
        f'<div class="p615-bot-tile">{bot_face(r, "sz-32", st)}{pill(pk, lbl)}<span class="p615-kicker">{st}</span></div>'
        for r, st, lbl, pk in states
    )
    bot_sheet = (
        '<div class="p615-card">'
        '<div class="p615-hd">'
        '<span>4. 120fps GPU Springs &amp; 7-State BotFace Motion</span>'
        '<span class="p615-kicker">snappy k:480 d:34 &middot; drawer k:360 d:32 &middot; handoff k:280 d:24 &middot; transform &amp; opacity only</span>'
        '</div>'
        f'<div class="p615-bot7">{tiles}</div>'
        '</div>'
    )
    return (
        '<section id="nf-tokens-primitives">'
        '<h2>Phase 0 &middot; Native-Feel Tokens, Borderless Pills &amp; 120fps Primitives <span class="sbb-label">Planned</span></h2>'
        '<p>Canonical token sheet (<code>tokens/orbyn-native-feel-tokens.json</code>) locking Light (<code>#f9f9fa</code>/<code>#ffffff</code>), '
        'Dark (<code>#000000</code>/<code>#0a0a0a</code>), and Dim (<code>#101010</code>/<code>#161616</code>), borderless whisper-soft status pills, '
        'hairline action pills, <code>1px</code> icons, <code>JetBrains Mono</code> with ligatures off, and 7 GPU-only <code>BotFace</code> states.</p>'
        '<div class="stage"><div class="app p615-stage p615-pad">'
        f'<div class="p615-g3">{c1}{c2}{c3}</div>'
        f'{bot_sheet}'
        '</div></div></section>'
    )


def build_frame_2():
    sidebar = (
        '<aside class="p615-sb" aria-label="Sidebar">'
        '<div class="p615-row">'
        f'<div class="p615-qj">{ic("search", "p615-ic xs")}<span class="p615-ell">Quick jump</span><span class="p615-kbd">&#8984;K</span></div>'
        f'<span class="p615-ibtn hair" aria-label="New thread">{ic("plus", "p615-ic xs")}</span>'
        '</div>'
        f'<div class="p615-nav-i">{ic("users")}<span>Crew</span></div>'
        f'<div class="p615-nav-i">{ic("pr")}<span>Pull requests</span></div>'
        f'<div class="p615-nav-i">{ic("bug")}<span>Issues</span></div>'
        f'<div class="p615-nav-i">{ic("inbox")}<span>Inbox</span>' + pill("wait", "1") + '</div>'
        '<div class="p615-sb-lbl"><span>Projects</span><span class="p615-kicker">2</span></div>'
        f'<div class="p615-nav-i" style="font-weight:500;color:var(--t1)">{ic("folder")}<span class="p615-ell">orbyn-engineering</span></div>'
        '<div class="p615-nav-i on" style="padding-left:22px"><span class="p615-ell">Native-feel sidebar &amp; composer</span></div>'
        '<div class="p615-nav-i" style="padding-left:22px"><span class="p615-ell">Fix cross-provider setup</span></div>'
        '<div class="p615-nav-i" style="padding-left:22px"><span class="p615-ell">Terminal splitter polish</span></div>'
        f'<div class="p615-disc" style="padding-left:8px">{ic("right", "p615-ic xs")}<span>Settled</span><span class="p615-kicker" style="margin-left:auto">4</span></div>'
        f'<div class="p615-sb-foot"><div class="p615-nav-i">{ic("gear")}<span>Settings</span><span class="p615-kbd" style="margin-left:auto">&#8984;,</span></div></div>'
        '</aside>'
    )
    canvas = (
        '<div class="p615-canvas">'
        '<div class="p615-th-hd">'
        '<div class="p615-row"><b style="font-size:13px;font-weight:600">Native-feel sidebar &amp; composer</b><span class="p615-path">feat/pass-615</span></div>'
        '<div class="p615-seg"><span class="p615-seg-i on">ADE</span><span class="p615-seg-i">IDE</span></div>'
        '</div>'
        + collab_strip("build")
        + '<div class="p615-msgs">'
        '<div class="p615-ubub">Make the sidebar airy like Codex, keep all 4 Crew bots alive, and tighten the Needs you card.</div>'
        '<div class="p615-prose">'
        '<p style="margin:0">Updated the translucent <code>244px</code> sidebar, removed bordered status badges, and anchored the floating <code>20px</code> composer pill across '
        '<span class="p615-path">tokens.css:14</span> and <span class="p615-path">Sidebar.tsx:88</span>.</p>'
        '<div class="p615-need">'
        '<div style="display:flex;flex-direction:column;gap:4px">'
        '<div class="p615-row">' + pill("wait", "Needs you", dot=True) + '<b style="font-size:12.5px">Run Light, Dark &amp; Dim screenshot check?</b></div>'
        '<span style="font-size:11.5px;color:var(--t3)">Captures 7 updated frames across theme matrices</span>'
        '</div>'
        '<div class="p615-row"><span class="p615-act hair sm">Deny</span><span class="p615-act pri sm">Approve</span></div>'
        '</div></div></div>'
        '<div class="p615-comp-wrap"><div class="p615-comp">'
        '<div style="font-size:12.5px;color:var(--t3)">Ask Chief of Staff or @Builder&hellip;</div>'
        '<div class="p615-comp-foot">'
        '<div class="p615-row">'
        f'<span class="p615-ibtn">{ic("plus", "p615-ic xs")}</span>'
        '<span class="p615-act hair sm">' + pl("claude") + '<span>Claude &middot; Opus 4.6</span>' + ic("down", "p615-ic xs") + '</span>'
        '<span class="p615-act gho sm">High</span>'
        '</div>'
        f'<span class="p615-send" aria-label="Send">{ic("up", "p615-ic xs")}</span>'
        '</div></div></div>'
        '</div>'
    )
    insp = (
        '<div class="p615-insp-wrap"><aside class="p615-insp" aria-label="Inspector">'
        '<div class="p615-insp-hd">'
        '<div class="p615-seg"><span class="p615-seg-i on">Changes</span><span class="p615-seg-i">Memory</span><span class="p615-seg-i">Plan</span></div>'
        f'<span class="p615-ibtn">{ic("panel", "p615-ic xs")}</span>'
        '</div>'
        '<div class="p615-insp-row" style="justify-content:space-between"><b style="font-size:12px">4 changed files</b><span class="p615-kicker">+184 &minus;42</span></div>'
        '<div class="p615-insp-row">' + ic("doc", "p615-ic xs") + '<span class="p615-ell p615-mono">web/src/styles/tokens.css</span><span class="p615-kicker">+64 &minus;18</span></div>'
        '<div class="p615-insp-row">' + ic("doc", "p615-ic xs") + '<span class="p615-ell p615-mono">web/src/app/Sidebar.tsx</span><span class="p615-kicker">+52 &minus;14</span></div>'
        '<div class="p615-insp-row">' + ic("doc", "p615-ic xs") + '<span class="p615-ell p615-mono">web/src/features/thread/Composer.tsx</span><span class="p615-kicker">+48 &minus;8</span></div>'
        '<div class="p615-insp-row">' + ic("doc", "p615-ic xs") + '<span class="p615-ell p615-mono">web/src/features/crew/BotStrip.tsx</span><span class="p615-kicker">+20 &minus;2</span></div>'
        '</aside></div>'
    )
    return (
        '<section id="nf-main-workspace">'
        '<h2>Phase 0 &middot; Main Workspace, Living Strip, Composer &amp; Inspector <span class="sbb-label">Planned</span></h2>'
        '<p>Airy <code>244px</code> translucent sidebar (<code>Quick jump</code> + <code>+</code>), <code>20px</code> <code>BotFace</code> collaboration strip, '
        'right-aligned <code>18px</code> user bubble, unboxed prose with borderless <code>path:line</code> pills, understated <code>Needs you</code> card, '
        'floating <code>20px</code> Composer pill, and <code>14px</code> floating Right Inspector with single <code>ADE | IDE</code> toggle.</p>'
        '<div class="stage"><div class="app p615-stage">'
        + win_bar("Orbyn Engineering", "orbyn-engineering", '<span class="p615-kicker">main &middot; 2 active</span>')
        + f'<div class="p615-ws">{sidebar}{canvas}{insp}</div>'
        '</div></div></section>'
    )


def build_frame_3():
    crew_specs = [
        ("chief", "Chief of Staff", "Coordinator", "done", "Ready", "claude", "Opus 4.6", "Coordinates Crew tasks, maintains Session Plan Rev 3, and routes escalations."),
        ("build", "Builder", "Implementation", "work", "Coding", "codex", "GPT-5.2", "Implements scoped UI and shell slices in isolated worktrees and verifies builds."),
        ("review", "Reviewer", "Verification", "done", "Reviewing", "deepseek", "Reasoner", "Audits diffs for contract drift, visual polish, and missing verification checks."),
        ("research", "Researcher", "Architecture", "work", "Thinking", "gemini", "2.5 Pro", "Traces platform vibrancy, Mica hooks, and token consistency across targets."),
    ]
    cards = []
    for role, name, sub, pk, ptxt, slug, model, desc in crew_specs:
        cards.append(
            '<div class="p615-card">'
            '<div class="p615-row" style="justify-content:space-between;flex-wrap:nowrap">'
            f'<div class="p615-row" style="flex-wrap:nowrap;min-width:0">{bot_face(role, "sz-28", "idle" if pk == "done" else "coding")}<div style="min-width:0"><b style="display:block;font-size:12.5px">{name}</b><span class="p615-kicker">{sub}</span></div></div>'
            + pill(pk, ptxt, dot=(pk == "work"))
            + '</div>'
            f'<div class="p615-row">{pl(slug)}<span style="font-size:11.5px;font-weight:500">{model}</span></div>'
            f'<p style="margin:0;font-size:11.5px;line-height:1.45;color:var(--t2)">{desc}</p>'
            '<div class="p615-crew-foot">'
            '<span class="p615-act hair sm">Edit</span>'
            '<div class="p615-row"><span class="p615-act hair sm">New thread</span><span class="p615-act pri sm">Peek</span></div>'
            '</div></div>'
        )

    plan = (
        '<div class="p615-card">'
        '<div class="p615-hd"><span>Auto Session Plan</span><span class="p615-row">' + pill("prev", "Rev 3 &middot; Auto-synced") + '</span></div>'
        '<div class="p615-row" style="justify-content:space-between"><span style="font-size:12px;color:var(--t2)">3 of 5 steps complete</span><b style="font-size:12px">60%</b></div>'
        '<div class="p615-meter"><i style="width:60%"></i></div>'
        '<div>'
        '<div class="p615-step">' + pill("done", "Done", "check2") + '<span class="p615-ell">Lock canonical token sheet</span>' + pill("prev", "Chief") + '</div>'
        '<div class="p615-step">' + pill("done", "Done", "check2") + '<span class="p615-ell">Refresh 244px sidebar &amp; composer</span>' + pill("prev", "Builder") + '</div>'
        '<div class="p615-step">' + pill("work", "Live", dot=True) + '<span class="p615-ell">Audit contrast across Light / Dark / Dim</span>' + pill("prev", "Reviewer") + '</div>'
        '</div>'
        '<div class="p615-row" style="justify-content:space-between;padding-top:4px">'
        '<span class="p615-kicker">Since you left: 2 steps finished &middot; 0 blockers</span>'
        '<span class="p615-path">Plan Rev 3</span>'
        '</div></div>'
    )
    peek = (
        '<div class="p615-card">'
        '<div class="p615-hd">'
        '<div class="p615-row">' + bot_face("build", "sz-20", "coding") + '<span>Live Bot Peek &middot; Builder</span></div>'
        '<div class="p615-row"><span class="p615-act hair sm">Pause</span><span class="p615-act pri sm">Steer</span></div>'
        '</div>'
        '<div class="p615-term-out" style="border-radius:10px;border:1px solid var(--line)">'
        '<span class="p615-term-line" style="color:var(--t1)">[14:24:11] Editing web/src/app/Sidebar.tsx</span>'
        '<span class="p615-term-line">[14:24:14] Applied borderless StatusPill tokens</span>'
        '<span class="p615-term-line" style="color:var(--p615-ok-tx)">[14:24:18] typecheck passed (0 errors)</span>'
        '</div>'
        '<div class="p615-row" style="justify-content:space-between;margin-top:auto">'
        '<span class="p615-kicker">Worktree: pass-615-native-feel</span>'
        + pill("work", "Coding", dot=True)
        + '</div></div>'
    )
    return (
        '<section id="nf-living-crew-hub">'
        '<h2>Phase 0 &middot; Living Crew Hub, Collaboration Strip &amp; Auto Session Plan <span class="sbb-label">Planned</span></h2>'
        '<p>Four equal-height Crew cards (<code>Chief of Staff</code>, <code>Builder</code>, <code>Reviewer</code>, <code>Researcher</code>) '
        'with animated <code>BotFace</code> avatars, canonical provider SVG marks, borderless pills, and hairline <code>Edit</code> / <code>New thread</code> / '
        'solid <code>Peek</code> actions, paired with the signature collaboration strip, above-the-fold Auto Session Plan, and Live Bot Peek.</p>'
        '<div class="stage"><div class="app p615-stage p615-pad">'
        f'<div class="p615-card" style="padding:0;overflow:hidden">{collab_strip("build")}</div>'
        f'<div class="p615-g4">{"".join(cards)}</div>'
        f'<div class="p615-g2-plan">{plan}{peek}</div>'
        '</div></div></section>'
    )


def build_frame_4():
    explorer = (
        '<aside class="p615-sb" aria-label="Explorer">'
        f'<div class="p615-search-in">{ic("search", "p615-ic xs")}<span>Filter files&hellip;</span></div>'
        '<div style="display:flex;flex-direction:column;gap:2px;margin-top:4px">'
        f'<div class="p615-tree-r">{ic("down", "p615-ic xs")}{ic("folder", "p615-ic xs")}<span>web</span></div>'
        f'<div class="p615-tree-r" style="padding-left:14px">{ic("down", "p615-ic xs")}{ic("folder", "p615-ic xs")}<span>src</span></div>'
        f'<div class="p615-tree-r" style="padding-left:28px">{ic("down", "p615-ic xs")}{ic("folder", "p615-ic xs")}<span>styles</span></div>'
        f'<div class="p615-tree-r on" style="padding-left:44px">{ic("doc", "p615-ic xs")}<span class="p615-ell">tokens.css</span></div>'
        f'<div class="p615-tree-r" style="padding-left:28px">{ic("down", "p615-ic xs")}{ic("folder", "p615-ic xs")}<span>ui/native</span></div>'
        f'<div class="p615-tree-r" style="padding-left:44px">{ic("doc", "p615-ic xs")}<span class="p615-ell">StatusPill.tsx</span></div>'
        f'<div class="p615-tree-r" style="padding-left:44px">{ic("doc", "p615-ic xs")}<span class="p615-ell">ToggleSwitch.tsx</span></div>'
        f'<div class="p615-tree-r" style="padding-left:28px;color:var(--t3)">{ic("right", "p615-ic xs")}{ic("folder", "p615-ic xs")}<span>assets</span></div>'
        f'<div class="p615-tree-r" style="padding-left:14px">{ic("doc", "p615-ic xs")}<span class="p615-ell">package.json</span></div>'
        f'<div class="p615-tree-r">{ic("right", "p615-ic xs")}{ic("folder", "p615-ic xs")}<span>desktop/src-tauri</span></div>'
        '</div></aside>'
    )
    diff_lines = [
        ("12", "", "  --radius-composer: 20px;"),
        ("13", "del", "- --pill-border: 1px solid rgba(29, 78, 216, 0.24);"),
        ("14", "add", "+ --pill-border: 0; /* borderless soft fill */"),
        ("15", "add", "+ --font-mono-ligatures: none; /* != >= -> */"),
        ("16", "", "  --sidebar-width: 244px;"),
    ]
    diff_html = "".join(
        f'<div class="p615-dline {cls}"><span class="p615-kicker">{ln}</span><span class="p615-code">{txt}</span></div>'
        for ln, cls, txt in diff_lines
    )
    right = (
        '<div class="p615-canvas">'
        '<div class="p615-diff-hd">'
        '<div class="p615-row">' + ic("doc", "p615-ic xs") + '<b class="p615-mono" style="font-size:12px">web/src/styles/tokens.css</b><span class="p615-kicker">+14 &minus;6</span></div>'
        '<div class="p615-seg"><span class="p615-seg-i on">Diff</span><span class="p615-seg-i">Code</span></div>'
        '</div>'
        f'<div class="p615-diff-body">{diff_html}</div>'
        '<div class="p615-split act"><span class="p615-grab" aria-hidden="true"></span></div>'
        '<div class="p615-term-hd">'
        '<div class="p615-row">'
        '<span class="p615-ttab"><span style="width:6px;height:6px;border-radius:50%;background:var(--p615-ok-tx)"></span>' + ic("term", "p615-ic xs") + '<span class="p615-mono">orbyn-engineering</span>' + ic("x", "p615-ic xs") + '</span>'
        f'<span class="p615-ibtn">{ic("plus", "p615-ic xs")}</span>'
        '</div>'
        '<div class="p615-row">' + ic("panel", "p615-ic xs") + ic("trash", "p615-ic xs") + ic("max", "p615-ic xs") + '</div>'
        '</div>'
        '<div class="p615-term-out">'
        '<span class="p615-term-line" style="color:var(--t1)">$ npm run typecheck &amp;&amp; cargo check</span>'
        '<span class="p615-term-line" style="color:var(--p615-ok-tx)">typecheck: 0 errors &middot; cargo check: 0 warnings</span>'
        '<span class="p615-term-line">artifacts/engineer-designs.html ready</span>'
        '</div>'
        '<div class="p615-term-in"><span class="p615-mono">git status -sb</span><span class="p615-kbd">&crarr; Run &middot; &#8984;K Clear</span></div>'
        '</div>'
    )
    return (
        '<section id="nf-workbench-terminal">'
        '<h2>Phase 0 &middot; IDE Workbench: Explorer, Diff/Code &amp; Minimal 36px Terminal <span class="sbb-label">Planned</span></h2>'
        '<p>Tucked search filter inside Explorer with <code>1px</code> icons and clean nested/empty-folder indentation, '
        'minimal <code>Diff | Code</code> viewer, draggable splitter, and whisper-clean single <code>36px</code> Terminal bar.</p>'
        '<div class="stage"><div class="app p615-stage">'
        + win_bar("Orbyn Engineering", "web/src/styles/tokens.css", '<div class="p615-seg"><span class="p615-seg-i">ADE</span><span class="p615-seg-i on">IDE</span></div>')
        + f'<div class="p615-ide">{explorer}{right}</div>'
        '</div></div></section>'
    )


def build_frame_5():
    pr_list = (
        '<aside class="p615-sb" style="width:auto" aria-label="Pull requests list">'
        f'<div class="p615-search-in">{ic("search", "p615-ic xs")}<span>Filter pull requests&hellip;</span></div>'
        '<div class="p615-row">' + pill("prev", "All") + pill("work", "Open") + pill("prev", "Merged") + '</div>'
        '<div class="p615-pr-item on">'
        '<div class="p615-row">' + ic("pr", "p615-ic xs") + '<b class="p615-ell" style="font-size:12px">Phase 2: Main Workspace native refresh</b></div>'
        '<span class="p615-kicker">#3428 &middot; 12m &middot; +184 &minus;42</span>'
        '</div>'
        '<div class="p615-pr-item">'
        '<div class="p615-row">' + ic("pr", "p615-ic xs") + '<span class="p615-ell" style="font-size:12px">Phase 1: Borderless primitives &amp; vibrancy</span></div>'
        '<span class="p615-kicker">#3427 &middot; 2h &middot; +310 &minus;95</span>'
        '</div>'
        '<div class="p615-pr-item">'
        '<div class="p615-row">' + ic("bug", "p615-ic xs") + '<span class="p615-ell" style="font-size:12px">Fix right-panel resize flicker on Dim</span></div>'
        '<span class="p615-kicker">#3426 &middot; Perf tracker</span>'
        '</div>'
        '</aside>'
    )
    center = (
        '<div class="p615-canvas" style="padding:16px 20px;gap:12px">'
        '<div class="p615-row" style="justify-content:space-between">'
        '<div class="p615-row">' + pill("done", "Open", "pr") + '<b style="font-size:14.5px">Phase 2: Main Workspace native refresh</b></div>'
        '<div class="p615-row"><span class="p615-act hair sm">Review</span><span class="p615-act pri sm">Approve</span></div>'
        '</div>'
        '<div class="p615-row" style="justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:8px">'
        '<div class="p615-seg"><span class="p615-seg-i on">Summary</span><span class="p615-seg-i">Changes +184 &minus;42</span></div>'
        '<span class="p615-path">feat/phase-2 -&gt; main</span>'
        '</div>'
        '<div class="p615-prose">'
        '<p style="margin:0">Replaces legacy bordered status badges across the thread canvas with borderless soft fills, '
        'moves the composer into a <code>20px</code> floating pill, and connects <span class="p615-path">Sidebar.tsx:88</span> to the <code>244px</code> vibrancy rail.</p>'
        '<p style="margin:0;color:var(--t2)">Verified across Light, Dark, and Dim with <code>font-variant-ligatures: none</code>.</p>'
        '</div></div>'
    )
    rail = (
        '<aside class="p615-rail" aria-label="Checks and reviewers">'
        '<div><div class="p615-hd" style="margin-bottom:6px"><span>Checks</span><span class="p615-kicker">4 / 4</span></div>'
        '<div class="p615-chk-row"><span>typecheck</span>' + pill("done", "Passing", "check2") + '</div>'
        '<div class="p615-chk-row"><span>unit-tests</span>' + pill("done", "Passing", "check2") + '</div>'
        '<div class="p615-chk-row"><span>arch-check</span>' + pill("done", "Passing", "check2") + '</div>'
        '<div class="p615-chk-row"><span>playwright-ui</span>' + pill("done", "Passing", "check2") + '</div>'
        '</div>'
        '<div style="border-top:1px solid var(--line);padding-top:10px"><div class="p615-hd" style="margin-bottom:6px"><span>Reviewers</span></div>'
        '<div class="p615-chk-row"><span class="p615-row">' + bot_face("review", "sz-18", "idle") + '<span>Reviewer</span></span>' + pill("done", "Approved") + '</div>'
        '<div class="p615-chk-row"><span class="p615-row">' + bot_face("chief", "sz-18", "idle") + '<span>Chief</span></span>' + pill("wait", "Requested") + '</div>'
        '</div>'
        '<div style="border-top:1px solid var(--line);padding-top:10px"><div class="p615-hd" style="margin-bottom:6px"><span>Labels</span></div>'
        '<div class="p615-row">' + pill("prev", "ui-redesign") + pill("work", "phase-2") + pill("prev", "native-feel") + '</div>'
        '</div></aside>'
    )
    return (
        '<section id="nf-prs-issues">'
        '<h2>Phase 0 &middot; Calm 3-Column Pull Requests &amp; Issues <span class="sbb-label">Planned</span></h2>'
        '<p>Searchable PR/Issue list with tucked filter input, calm center canvas with <code>Summary | Changes</code>, borderless <code>Open</code> pill, '
        'hairline <code>Review</code> + solid <code>Approve</code> actions, and right rail with borderless <code>Passing</code> check pills.</p>'
        '<div class="stage"><div class="app p615-stage">'
        + win_bar("Orbyn Engineering", "Pull requests &middot; #3428", pill("done", "4/4 Checks", "check2"))
        + f'<div class="p615-pr-grid">{pr_list}{center}{rail}</div>'
        '</div></div></section>'
    )


def build_frame_6():
    rail = (
        '<aside class="p615-sb" style="width:auto" aria-label="Settings navigation">'
        f'<div class="p615-nav-i on">{ic("sun")}<span>Appearance</span></div>'
        f'<div class="p615-nav-i">{ic("cpu")}<span>Engines &amp; Providers</span></div>'
        f'<div class="p615-nav-i">{ic("users")}<span>Crew &amp; Roles</span></div>'
        f'<div class="p615-nav-i">{ic("keyboard")}<span>Shortcuts</span></div>'
        f'<div class="p615-nav-i">{ic("bell")}<span>Notifications</span></div>'
        f'<div class="p615-nav-i">{ic("chart")}<span>Usage &amp; Plan</span></div>'
        '</aside>'
    )
    thumbs = (
        '<div class="p615-g3">'
        '<div class="p615-th-card on">'
        '<div class="p615-th-bar" style="height:44px;grid-template-columns:28px 1fr"><span style="background:#f9f9fa;border-right:1px solid rgba(0,0,0,.07);padding:6px 4px;display:flex;flex-direction:column;gap:4px"><i style="height:3px;border-radius:2px;background:rgba(0,0,0,.16)"></i><i style="height:3px;border-radius:2px;background:rgba(0,0,0,.09)"></i></span><span style="background:#fff;padding:7px 8px;display:flex;flex-direction:column;gap:5px"><i style="width:48%;height:4px;border-radius:2px;background:rgba(0,0,0,.14)"></i><i style="width:72%;height:4px;border-radius:2px;background:rgba(0,0,0,.08)"></i></span></div>'
        '<div class="p615-row" style="justify-content:space-between"><b style="font-size:12px">Light</b>' + ic("check2", "p615-ic xs") + '</div>'
        '</div>'
        '<div class="p615-th-card">'
        '<div class="p615-th-bar" style="height:44px;grid-template-columns:28px 1fr"><span style="background:#000;border-right:1px solid rgba(255,255,255,.08);padding:6px 4px;display:flex;flex-direction:column;gap:4px"><i style="height:3px;border-radius:2px;background:rgba(255,255,255,.22)"></i><i style="height:3px;border-radius:2px;background:rgba(255,255,255,.12)"></i></span><span style="background:#0a0a0a;padding:7px 8px;display:flex;flex-direction:column;gap:5px"><i style="width:48%;height:4px;border-radius:2px;background:rgba(255,255,255,.2)"></i><i style="width:72%;height:4px;border-radius:2px;background:rgba(255,255,255,.1)"></i></span></div>'
        '<div class="p615-row"><b style="font-size:12px">Dark</b></div>'
        '</div>'
        '<div class="p615-th-card">'
        '<div class="p615-th-bar" style="height:44px;grid-template-columns:28px 1fr"><span style="background:#101010;border-right:1px solid rgba(255,255,255,.09);padding:6px 4px;display:flex;flex-direction:column;gap:4px"><i style="height:3px;border-radius:2px;background:rgba(255,255,255,.22)"></i><i style="height:3px;border-radius:2px;background:rgba(255,255,255,.12)"></i></span><span style="background:#161616;padding:7px 8px;display:flex;flex-direction:column;gap:5px"><i style="width:48%;height:4px;border-radius:2px;background:rgba(255,255,255,.2)"></i><i style="width:72%;height:4px;border-radius:2px;background:rgba(255,255,255,.1)"></i></span></div>'
        '<div class="p615-row"><b style="font-size:12px">Dim</b></div>'
        '</div></div>'
    )
    providers = [
        ("claude", "Claude", "claude-cli", "done", "Connected", True),
        ("codex", "Codex", "codex-app", "done", "Connected", True),
        ("opencode", "OpenCode", "opencode", "done", "Connected", True),
        ("cursor", "Cursor", "cursor-agent", "prev", "Available", False),
        ("gemini", "Gemini", "gemini-cli", "done", "Connected", True),
        ("deepseek", "DeepSeek", "dsh &middot; ACP", "prev", "Preview", True),
    ]
    prov_rows = "".join(
        '<div class="p615-set-row">'
        f'<div class="p615-row">{pl(slug)}<b style="font-size:12.5px">{name}</b><span class="p615-kicker">{cli}</span></div>'
        f'<div class="p615-row">{pill(pk, ptxt)}{sw(on)}</div>'
        '</div>'
        for slug, name, cli, pk, ptxt, on in providers
    )
    content = (
        '<div class="p615-canvas"><div class="p615-set-in">'
        '<div><b style="font-size:14px">Appearance</b><span class="p615-kicker" style="display:block">680px unboxed hairline layout</span></div>'
        + thumbs
        + '<div class="p615-set-row"><div><b style="font-size:12.5px;display:block">Translucent sidebar vibrancy</b><span class="p615-kicker">macOS NSVisualEffectView / Windows Mica</span></div>' + sw(True) + '</div>'
        + '<div class="p615-set-row"><div><b style="font-size:12.5px;display:block">Disable monospace ligatures</b><span class="p615-kicker">Keeps !=, >=, and -&gt; exact</span></div>' + sw(True) + '</div>'
        + '<div style="padding-top:4px"><b style="font-size:14px">Engines &amp; Providers</b></div>'
        + prov_rows
        + '</div></div>'
    )
    return (
        '<section id="nf-settings-appearance">'
        '<h2>Phase 0 &middot; Settings: Theme Thumbnails &amp; Provider Engines <span class="sbb-label">Planned</span></h2>'
        '<p>Calm 2-column Settings with a <code>680px</code> centered unboxed hairline column, visual Light / Dark / Dim thumbnail cards, '
        'native pill <code>ToggleSwitch</code> controls, and canonical provider SVG logos including DeepSeek as <code>dsh &middot; ACP</code> (<code>Preview</code>).</p>'
        '<div class="stage"><div class="app p615-stage">'
        + win_bar("Settings", "", '<span class="p615-kbd">&#8984;,</span>')
        + f'<div class="p615-set-grid">{rail}{content}</div>'
        '</div></div></section>'
    )


def build_frame_7():
    left_col = (
        '<div style="display:flex;flex-direction:column;gap:14px">'
        '<div class="p615-card" style="gap:12px">'
        '<div class="p615-hd"><span>14px Floating Context Menu</span><span class="p615-kicker">1px icons &middot; single-letter shortcuts</span></div>'
        '<div style="display:grid;grid-template-columns:220px 210px;gap:16px;align-items:start">'
        '<div class="p615-sb" style="border:1px solid var(--line);border-radius:10px">'
        '<div class="p615-nav-i on"><span class="p615-ell">Native-feel sidebar</span></div>'
        '<div class="p615-nav-i"><span class="p615-ell">Fix cross-provider setup</span></div>'
        '<div class="p615-nav-i"><span class="p615-ell">Terminal splitter polish</span></div>'
        '</div>'
        '<div class="p615-pop" role="menu" aria-label="Thread context menu">'
        f'<div class="p615-pop-i on">{ic("edit", "p615-ic xs")}<span>Rename</span><span class="p615-kbd" style="margin-left:auto">R</span></div>'
        f'<div class="p615-pop-i">{ic("pin", "p615-ic xs")}<span>Pin to sidebar</span><span class="p615-kbd" style="margin-left:auto">P</span></div>'
        '<div class="p615-mdiv" aria-hidden="true"></div>'
        f'<div class="p615-pop-i">{ic("archive", "p615-ic xs")}<span>Archive thread</span><span class="p615-kbd" style="margin-left:auto">A</span></div>'
        f'<div class="p615-pop-i del">{ic("trash", "p615-ic xs")}<span>Delete thread</span></div>'
        '</div></div></div>'
        '<div class="p615-card">'
        '<div class="p615-hd"><span>macOS &amp; Windows OS Shell Parity</span><span class="p615-kicker">Same interior everywhere</span></div>'
        '<div class="p615-row" style="justify-content:space-between"><b>macOS</b><span class="p615-kicker">38px titlebar &middot; 76px traffic lights &middot; vibrancy: sidebar &middot; &#8984;</span></div>'
        '<div class="p615-row" style="justify-content:space-between;border-top:1px solid var(--line);padding-top:8px"><b>Windows 11</b><span class="p615-kicker">40px titlebar &middot; 138px caption buttons &middot; backdrop: mica &middot; Ctrl</span></div>'
        '</div></div>'
    )
    tray_col = (
        '<div style="display:flex;flex-direction:column;gap:8px">'
        '<div style="height:26px;padding:0 10px;border-radius:8px;background:var(--main);border:1px solid var(--line);display:flex;align-items:center;justify-content:flex-end;gap:10px;font-size:11px;color:var(--t3)">'
        '<span style="width:24px;height:20px;border-radius:5px;background:var(--sel);color:var(--t1);display:inline-flex;align-items:center;justify-content:center"><svg class="p615-ic xs" aria-hidden="true"><use href="#m-eng-tray"/></svg></span>'
        '<span>Thu 14:25</span>'
        '</div>'
        '<div class="p615-tray" aria-label="336px Menu-Bar Tray Popover">'
        '<div style="padding:11px 12px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between">'
        '<div class="p615-row"><svg class="p615-ic" aria-hidden="true"><use href="#m-eng-16"/></svg><b style="font-size:12.5px">Orbyn Engineering</b></div>'
        + pill("work", "2 running", dot=True)
        + '</div>'
        '<div class="p615-tray-sec">'
        '<div class="p615-tray-row on"><i class="p615-dot" style="color:var(--p615-w-tx)"></i><span class="p615-ell">Native-feel workspace</span><span class="p615-kicker">2m</span></div>'
        '<div class="p615-tray-row"><i class="p615-dot" style="color:var(--p615-w-tx)"></i><span class="p615-ell">Cross-provider setup</span><span class="p615-kicker">5m</span></div>'
        '<div class="p615-tray-row"><i class="p615-dot" style="color:var(--p615-ok-tx)"></i><span class="p615-ell">Session plan auto-sync</span><span class="p615-kicker">18m</span></div>'
        '</div>'
        '<div style="padding:9px 12px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:5px">'
        '<div class="p615-row" style="justify-content:space-between"><b style="font-size:11.5px">Plan usage</b>' + pill("prev", "Pro") + '</div>'
        '<div class="p615-row" style="justify-content:space-between"><span class="p615-kicker">74% of weekly limit</span><span class="p615-kicker">Resets Thu 09:00</span></div>'
        '<div class="p615-meter"><i style="width:74%"></i></div>'
        '</div>'
        '<div style="padding:4px 6px 6px">'
        '<div class="p615-pop-i on"><span>New thread</span><span class="p615-kbd" style="margin-left:auto">&#8984;N</span></div>'
        '<div class="p615-pop-i"><span>Quick jump</span><span class="p615-kbd" style="margin-left:auto">&#8984;K</span></div>'
        '<div class="p615-pop-i"><span>Settings&hellip;</span><span class="p615-kbd" style="margin-left:auto">&#8984;,</span></div>'
        '<div class="p615-mdiv" aria-hidden="true"></div>'
        '<div class="p615-pop-i"><span>Quit Orbyn</span><span class="p615-kbd" style="margin-left:auto">&#8984;Q</span></div>'
        '</div></div></div>'
    )
    return (
        '<section id="nf-context-menu-tray">'
        '<h2>Phase 0 &middot; 14px Native Context Menu &amp; 336px Menu-Bar Tray <span class="sbb-label">Planned</span></h2>'
        '<p>Elevated <code>14px</code> native context menu (<code>1px</code> icons, right-aligned shortcut keys, subtle red <code>Delete thread</code>) '
        'paired with the <code>336px</code> macOS/Windows Menu-Bar Tray Popover sharing identical interior surfaces, borderless <code>2 running</code> pill, '
        'and <code>6px</code> Plan Usage meter.</p>'
        '<div class="stage"><div class="app p615-stage p615-pad">'
        f'<div class="p615-ov-grid">{left_col}{tray_col}</div>'
        '</div></div></section>'
    )


def apply_pass(src, tokens):
    changes = 0
    css_block = build_css_block(tokens)

    if CSS_MARKER in src:
        assert src.count(CSS_MARKER) == 1, ("duplicate marker", CSS_MARKER)
    else:
        assert src.count(CSS_ANCHOR) == 1, ("anchor mismatch", src.count(CSS_ANCHOR))
        src = src.replace(CSS_ANCHOR, css_block, 1)
        changes += 1

    toc_m = TOC_RE.search(src)
    assert toc_m, 'missing <nav class="toc">'
    toc_open, toc_body, toc_close = toc_m.groups()
    new_toc_body, c = insert_after_if_missing(toc_body, TOC_MARKER, TOC_ANCHOR, TOC_LINKS)
    if c:
        src = src[: toc_m.start()] + toc_open + new_toc_body + toc_close + src[toc_m.end() :]
        changes += c

    sections_html = (
        build_frame_1()
        + build_frame_2()
        + build_frame_3()
        + build_frame_4()
        + build_frame_5()
        + build_frame_6()
        + build_frame_7()
    )
    src, c = insert_before_if_missing(src, SEC_MARKER, SEC_ANCHOR, sections_html)
    changes += c
    return src, changes


def verify(out):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"exceeded size guard: {byte_len}"
    assert "/Users/" not in out, "personal path detected"

    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"duplicate section IDs: {dupes}"

    for sid in FRAME_IDS:
        sec_html = extract_section(out, sid)
        assert bal(sec_html) == 0, (sid, "unbalanced HTML")
        assert all(ord(ch) < 128 for ch in sec_html), (sid, "non-ASCII char in HTML")

    assert bal(out) == 0, "HTML balance non-zero"
    syms = set(re.findall(r'<symbol\b[^>]*\bid="([^"]+)"', out))
    uses = set(re.findall(r'<use\b[^>]*\bhref="#([^"]+)"', out))
    missing = uses - syms
    assert not missing, f"missing SVG symbols: {sorted(missing)}"

    all_dom_ids = set(re.findall(r'\bid="([^"]+)"', out))
    toc_m = TOC_RE.search(out)
    if toc_m:
        broken_toc = [
            m.group(1)
            for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', toc_m.group(2))
            if m.group(1) not in all_dom_ids
        ]
        assert not broken_toc, f"broken TOC links: {broken_toc[:20]}"

    # Enforce CSS contracts in the Pass 615 block
    css_start = out.index(CSS_MARKER)
    css_end = out.index(CSS_ANCHOR, css_start)
    p615_css = out[css_start:css_end]
    assert "font-variant-ligatures:none" in p615_css
    assert "prefers-reduced-motion:reduce" in p615_css
    assert ".p615-pill{display:inline-flex;align-items:center;gap:5px;height:21px;padding:0 8px;border-radius:999px;border:0;" in p615_css

    return len(all_ids), byte_len


def main():
    tokens = load_and_validate_tokens()
    with open(ENG_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    out, changes = apply_pass(src, tokens)
    total_sids, byte_len = verify(out)

    if DRY:
        print(
            f"[dry-run] pending_changes={changes}; "
            f"sections={total_sids}; bytes={byte_len}"
        )
        return

    if changes:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(out)
    print(f"[apply] changes={changes}; sections={total_sids}; bytes={byte_len}")


if __name__ == "__main__":
    main()
