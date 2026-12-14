#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 606: Built-In `sem` Semantic VCS UI in artifacts/engineer-designs.html.

Adds two Planned frames right after `#provider-logos-surfaces` and before `#crew-bot-faces`
(with matching TOC links):
1. `#sem-changes-panel` (`Changes · Semantic diff toggle & entity navigation`):
   - Full right-side `Changes` panel (`PanelHost`) inside the calm Orbyn Engineering shell
     paired beside a Chief-of-Staff thread (`Fix login redirect`, branch `fix/login`).
   - Native 44px `PanelHost` tab strip (`[Changes x]` active, `[<BotFace 14px> Builder]`,
     `[+] | [...] [max] [x]`).
   - Clean toolbar: segmented `Line | Semantic` toggle (`Semantic` active) + summary count
     (`6 entities · 2 files`) + subtle `3 callers` impact chip.
   - Entity list grouped by file (`web/src/auth/redirect.ts`, `web/src/auth/redirect.test.ts`)
     with entity kind mono tags (`fn`, `struct`, `type`, `test`), entity names (`validateNextUrl`,
     `resolveRedirect`, `RedirectPolicy`, `parseLegacyNext`), semantic change-kind pills
     (`Modified` cobalt, `Added` emerald, `Renamed` violet `from parseNext`, `Deleted` red),
     affected-caller pills (`2 callers` with preview drawer, `1 caller`), and click-to-jump
     line ranges (`L14-L48 >`).
   - Graceful fallback mini-callout showing standard Git `Line` diff fallback for unsupported
     file types or missing `sem`.

2. `#sem-review-certificate-settings` (`PR Summary & Settings · sem Review Certificate & Local Status`):
   - Surface 2 (Left): PR Summary / `Reviewer` Bot Review Certificate card with 24px Reviewer
     BotFace, `Review Certificate`, `Local sem` mono pill, `4 entities · 2 tests`, compact
     changed-entities list, calm amber untouched-callers warning (`CallbackPage.tsx:84`),
     affected-tests list (`redirect.test.ts · 2 passed`, `callback.test.ts · queued`), and quiet
     local-only footer note.
   - Surface 3 (Right): Calm Settings (`Settings -> Advanced -> Maintenance`) `Semantic VCS (sem)`
     status row with green `100% local · Offline` pill, 32-language zero-setup subtitle,
     right-aligned `v0.14.2 · Bundled helper` + `Verify` quiet button.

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
# 1. Shared BotFace / chrome helpers (matching Pass 597 / 601 / 604 / 605)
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


def titlebar_html():
    return (
        '<div class="tb">'
        '<div class="lights"><i></i><i></i><i></i></div>'
        '<span class="tbi" aria-label="Hide sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
        '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
        '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</div>'
    )


def sidebar_html():
    return (
        '<aside class="side p597-side" aria-label="Workspace sidebar">'
        '<div class="p582-qjump"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Quick jump<kbd>&#8984;K</kbd></div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-edit"/></svg>New thread</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-hash"/></svg>Issues</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-chart"/></svg>Usage</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg>Skills</div>'
        '<div class="p598-sproj"><svg class="ic sm t3" aria-hidden="true"><use href="#i-down"/></svg>'
        '<span class="nm">orbyn-engineering</span>'
        '<span class="p598-proj-add" aria-label="New thread in orbyn-engineering"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
        '</div>'
        '<div class="p598-th-row">'
        '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-down"/></svg>'
        f'{bot_face("chief", "sz-16")}'
        '<span class="nm">Fix login redirect</span>'
        '<span class="tm">now</span>'
        '</div>'
        '<div class="p598-nbots">'
        f'<div class="p598-nbot p597-anim-idle">{bot_face("build", "sz-16")}<span class="nm">Builder</span><span class="p598-nbot-pill muted">Done</span></div>'
        f'<div class="p598-nbot p597-anim-idle">{bot_face("review", "sz-16")}<span class="nm">Reviewer</span><span class="p598-nbot-pill muted">Ready</span></div>'
        '</div>'
        '<div class="p598-th-row">'
        '<svg class="ic sm p598-chv" aria-hidden="true"><use href="#i-right"/></svg>'
        f'{bot_face("chief", "sz-16")}'
        '<span class="nm">Project icon picker</span>'
        '<span class="tm">14m</span>'
        '</div>'
        '<div class="p598-sproj" style="margin-top:6px"><svg class="ic sm t3" aria-hidden="true"><use href="#i-right"/></svg><span class="nm">orbyn-compute</span></div>'
        '<div class="p597-sfoot">'
        '<div class="p585-foot-pill">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-cpu"/></svg>'
        '<span>Engines</span>'
        '<span class="p585-cnt">2</span>'
        '</div>'
        '<div class="p582-nav"><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</div>'
        '</div>'
        '</aside>'
    )


# ---------------------------------------------------------------------------
# 2. Scoped .p606-* CSS (Light / Dark / Dim parity, mono no-ligatures)
# ---------------------------------------------------------------------------

CSS_MARKER = "/* Pass 606: Built-In sem Semantic VCS UI */"
CSS_ANCHOR = "</style>\n<svg width="
CSS_BLOCK = (
    f"{CSS_MARKER}\n"
    ".app{--p606-mod:#1d4ed8;--p606-mod-bg:rgba(59,130,246,.10);--p606-mod-bd:rgba(29,78,216,.24);"
    "--p606-add:#046c4e;--p606-add-bg:rgba(16,185,129,.10);--p606-add-bd:rgba(4,108,78,.24);"
    "--p606-ren:#6d28d9;--p606-ren-bg:rgba(124,58,237,.10);--p606-ren-bd:rgba(109,40,217,.24);"
    "--p606-del:#c22020;--p606-del-bg:rgba(239,68,68,.09);--p606-del-bd:rgba(194,32,32,.24)}\n"
    ".app[data-th=\"dark\"]{--p606-mod:#60a5fa;--p606-mod-bg:rgba(59,130,246,.15);--p606-mod-bd:rgba(96,165,250,.30);"
    "--p606-add:#34d399;--p606-add-bg:rgba(16,185,129,.14);--p606-add-bd:rgba(52,211,153,.28);"
    "--p606-ren:#c084fc;--p606-ren-bg:rgba(168,85,247,.16);--p606-ren-bd:rgba(192,132,252,.32);"
    "--p606-del:#f05252;--p606-del-bg:rgba(239,68,68,.13);--p606-del-bd:rgba(240,82,82,.30)}\n"
    ".app[data-th=\"dim\"]{--p606-mod:#93c5fd;--p606-mod-bg:rgba(59,130,246,.15);--p606-mod-bd:rgba(147,197,253,.30);"
    "--p606-add:#6ee7b7;--p606-add-bg:rgba(16,185,129,.14);--p606-add-bd:rgba(110,231,183,.28);"
    "--p606-ren:#d8b4fe;--p606-ren-bg:rgba(168,85,247,.16);--p606-ren-bd:rgba(216,180,254,.30);"
    "--p606-del:hsl(4 82% 67%);--p606-del-bg:hsl(4 72% 54% / .15);--p606-del-bd:hsl(4 82% 67% / .32)}\n"
    ".app.uni.has-side.p606-win{height:auto;min-height:700px}\n"
    ".p606-panel{width:448px;background:var(--main);border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}\n"
    ".p606-cbarh{display:flex;align-items:center;justify-content:space-between;gap:6px;padding:7px 10px;border-bottom:1px solid var(--line);background:var(--main);flex:none;min-width:0;flex-wrap:nowrap}\n"
    ".p606-cbarh .p597-tseg span{height:20px;padding:0 7px;font-size:11px}\n"
    ".p606-cbarh-meta{display:inline-flex;align-items:center;gap:5px;min-width:0;flex-wrap:nowrap}\n"
    ".p606-csum{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap}\n"
    ".p606-cchip{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 7px;border-radius:999px;background:var(--raise);border:1px solid var(--line2);font-family:var(--mono);font-variant-ligatures:none;font-size:10px;font-weight:500;color:var(--t1);white-space:nowrap;cursor:pointer}\n"
    ".p606-cbarh-local{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 6px;border-radius:999px;background:var(--p606-add-bg);border:1px solid var(--p606-add-bd);font-size:10px;font-weight:500;color:var(--p606-add);white-space:nowrap;flex:none}\n"
    ".p606-cbarh-local .ic{width:10px;height:10px}\n"
    ".p606-cdot{width:5px;height:5px;border-radius:50%;background:var(--p606-mod);flex:none}\n"
    ".p606-cbody{padding:10px 12px 12px;display:flex;flex-direction:column;gap:10px;min-width:0;flex:1}\n"
    ".p606-fgrp{border:1px solid var(--line);border-radius:10px;background:var(--bg);overflow:hidden;display:flex;flex-direction:column;min-width:0}\n"
    ".p606-fhd{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 10px;border-bottom:1px solid var(--line);background:var(--bg);min-width:0}\n"
    ".p606-fhd-l{display:inline-flex;align-items:center;gap:6px;min-width:0;color:var(--t2)}\n"
    ".p606-fname{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;font-weight:500;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p606-fcnt{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap;flex:none}\n"
    ".p606-erow{display:flex;align-items:center;gap:6px;padding:7px 10px;background:var(--main);border-bottom:1px solid var(--line);min-width:0;font-size:12px}\n"
    ".p606-erow:last-child{border-bottom:0}\n"
    ".p606-erow.is-active{background:color-mix(in srgb,var(--p606-mod) 5%,var(--main))}\n"
    ".p606-ekind{display:inline-flex;align-items:center;justify-content:center;min-width:34px;height:18px;padding:0 5px;border-radius:5px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10px;font-weight:500;color:var(--t3);flex:none}\n"
    ".p606-ename{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;font-weight:500;color:var(--t1);min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p606-erow-r{margin-left:auto;display:inline-flex;align-items:center;gap:6px;flex:none}\n"
    ".p606-ck{display:inline-flex;align-items:center;height:18px;padding:0 6px;border-radius:999px;font-size:10.5px;font-weight:500;border:1px solid transparent;white-space:nowrap;flex:none}\n"
    ".p606-ck.is-mod{color:var(--p606-mod);background:var(--p606-mod-bg);border-color:var(--p606-mod-bd)}\n"
    ".p606-ck.is-add{color:var(--p606-add);background:var(--p606-add-bg);border-color:var(--p606-add-bd)}\n"
    ".p606-ck.is-ren{color:var(--p606-ren);background:var(--p606-ren-bg);border-color:var(--p606-ren-bd)}\n"
    ".p606-ck.is-del{color:var(--p606-del);background:var(--p606-del-bg);border-color:var(--p606-del-bd)}\n"
    ".p606-renfrom{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3);white-space:nowrap;margin-right:2px}\n"
    ".p606-caller{display:inline-flex;align-items:center;height:18px;padding:0 6px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t2);white-space:nowrap;cursor:pointer}\n"
    ".p606-caller.is-open{background:var(--sel);border-color:var(--line2);color:var(--t1);font-weight:500}\n"
    ".p606-jump{display:inline-flex;align-items:center;gap:2px;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap;cursor:pointer}\n"
    ".p606-jump:hover{color:var(--t1)}\n"
    ".p606-jump .ic{width:11px;height:11px}\n"
    ".p606-cprev{background:var(--bg);border-bottom:1px solid var(--line);padding:7px 10px 8px 12px;display:flex;flex-direction:column;gap:6px}\n"
    ".p606-hunk{border:1px solid var(--line);border-radius:7px;background:var(--main);overflow:hidden;display:flex;flex-direction:column}\n"
    ".p606-hline{display:flex;align-items:baseline;gap:8px;padding:2px 8px;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;line-height:1.45;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n"
    ".p606-hline.ctx{color:var(--t3)}\n"
    ".p606-hline.del{background:var(--p606-del-bg);color:var(--p606-del)}\n"
    ".p606-hline.add{background:var(--p606-add-bg);color:var(--p606-add)}\n"
    ".p606-hln{color:var(--t4);min-width:14px;text-align:right;user-select:none;flex:none}\n"
    ".p606-cprev-hd{font-size:10.5px;font-weight:500;color:var(--t3);display:flex;align-items:center;justify-content:space-between}\n"
    ".p606-cprev-row{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11px;color:var(--t2);min-width:0}\n"
    ".p606-cprev-loc{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p606-cprev-sym{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3);flex:none}\n"
    ".p606-fallback{border:1px dashed var(--line2);border-radius:9px;background:var(--bg);padding:8px 10px;display:flex;flex-direction:column;gap:4px;min-width:0}\n"
    ".p606-fb-top{display:flex;align-items:center;gap:6px;min-width:0;flex-wrap:wrap}\n"
    ".p606-fb-top b{font-size:11.5px;font-weight:600;color:var(--t1)}\n"
    ".p606-fb-tag{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3);background:var(--main);border:1px solid var(--line);border-radius:5px;padding:1px 5px}\n"
    ".p606-fb-mode{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t2);background:var(--main);border:1px solid var(--line);border-radius:999px;padding:1px 7px}\n"
    ".p606-fb-tx{margin:0;font-size:11px;line-height:1.4;color:var(--t3)}\n"
    ".p606-fb-tx code{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2);background:var(--raise);padding:0 4px;border-radius:4px}\n"
    ".p606-win .you code{font-family:var(--mono);font-variant-ligatures:none;font-size:12px}\n"
    ".p606-tquote{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2);background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:7px 10px;display:flex;align-items:center;justify-content:space-between;gap:8px}\n"
    ".p606-stage{width:1160px;height:auto;box-sizing:border-box;padding:20px;gap:16px;background:var(--bg)}\n"
    ".p606-s23-grid{display:grid;grid-template-columns:minmax(0,0.97fr) minmax(0,1.03fr);gap:16px;align-items:stretch}\n"
    ".p606-surf-body{padding:16px;display:flex;flex-direction:column;gap:12px;flex:1;min-width:0}\n"
    ".p606-cert{border:1px solid var(--line2);border-radius:12px;background:var(--bg);overflow:hidden;display:flex;flex-direction:column;min-width:0;flex:1}\n"
    ".p606-cert-hd{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 13px;background:var(--main);border-bottom:1px solid var(--line);flex-wrap:nowrap}\n"
    ".p606-cert-hd-r{display:inline-flex;align-items:center;gap:6px;flex:none}\n"
    ".p606-signoff{display:inline-flex;align-items:center;gap:4px;height:19px;padding:0 6px;border-radius:999px;font-size:10px;font-weight:500;white-space:nowrap;flex:none}\n"
    ".p606-signoff.is-warn{background:var(--amber-bg);border:1px solid var(--amber-line);color:var(--amber-text)}\n"
    ".p606-digest{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t2);background:var(--main);border:1px solid var(--line);border-radius:5px;padding:1px 6px;white-space:nowrap;flex:none}\n"
    ".p606-cert-who{display:inline-flex;align-items:center;gap:7px;min-width:0;flex:none}\n"
    ".p606-cert-who b{font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap}\n"
    ".p606-local-pill{display:inline-flex;align-items:center;height:18px;padding:0 6px;border-radius:999px;background:var(--raise);border:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t2);white-space:nowrap}\n"
    ".p606-cert-sum{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap}\n"
    ".p606-cert-sec{padding:10px 14px;display:flex;flex-direction:column;gap:6px;border-bottom:1px solid var(--line);background:var(--main)}\n"
    ".p606-cert-lbl{font-size:11px;font-weight:600;color:var(--t3);letter-spacing:.01em}\n"
    ".p606-crow{display:flex;align-items:center;gap:8px;padding:4px 0;font-size:12px;min-width:0}\n"
    ".p606-crow-file{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);margin-left:auto;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".p606-warn{margin:10px 14px;padding:9px 11px;border-radius:9px;background:var(--amber-bg);border:1px solid var(--amber-line);display:flex;align-items:center;gap:9px;min-width:0}\n"
    ".p606-warn-ic{color:var(--amber);flex:none}\n"
    ".p606-warn-tx{display:flex;flex-direction:column;gap:1px;min-width:0;flex:1}\n"
    ".p606-warn-tx b{font-size:11.5px;font-weight:600;color:var(--amber-text)}\n"
    ".p606-warn-tx span{font-size:11px;color:var(--t2);overflow-wrap:anywhere}\n"
    ".p606-warn-tx code{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t1);background:color-mix(in srgb,var(--amber) 12%,transparent);padding:1px 4px;border-radius:4px}\n"
    ".p606-warn-act{display:inline-flex;align-items:center;gap:3px;height:24px;padding:0 8px;border-radius:6px;background:var(--main);border:1px solid var(--amber-line);font-size:11px;font-weight:500;color:var(--amber-text);white-space:nowrap;flex:none;cursor:pointer}\n"
    ".p606-warn-act .ic{width:11px;height:11px}\n"
    ".p606-trow{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:4px 0;font-size:12px}\n"
    ".p606-tfile{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t1)}\n"
    ".p606-test-ok{display:inline-flex;align-items:center;gap:4px;font-family:var(--mono);font-variant-ligatures:none;font-size:11px;font-weight:500;color:var(--p606-add)}\n"
    ".p606-test-q{display:inline-flex;align-items:center;gap:4px;font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t3)}\n"
    ".p606-test-ok .ic,.p606-test-q .ic{width:12px;height:12px}\n"
    ".p606-cert-foot{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:9px 14px;background:var(--bg);font-size:11px;color:var(--t3);margin-top:auto}\n"
    ".p606-cert-foot-l{display:inline-flex;align-items:center;gap:6px;min-width:0}\n"
    ".p606-cert-foot .ic{width:12px;height:12px;flex:none}\n"
    ".p606-cert-foot code{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2)}\n"
    ".p606-calm-pane{border:1px solid var(--line2);border-radius:12px;background:var(--main);padding:16px 18px;display:flex;flex-direction:column;gap:12px;flex:1;min-width:0}\n"
    ".p606-sem-box{border:1px solid var(--line2);border-radius:10px;background:var(--bg);padding:12px 13px;display:flex;flex-direction:column;gap:8px;margin:2px 0}\n"
    ".p606-sem-head{display:flex;align-items:center;justify-content:space-between;gap:6px;min-width:0;flex-wrap:wrap}\n"
    ".p606-sem-ttl{display:inline-flex;align-items:center;gap:6px;min-width:0;flex-wrap:nowrap}\n"
    ".p606-sem-ttl b{font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap}\n"
    ".p606-offline-pill{display:inline-flex;align-items:center;gap:4px;height:18px;padding:0 6px;border-radius:999px;background:var(--p606-add-bg);border:1px solid var(--p606-add-bd);font-size:10px;font-weight:500;color:var(--p606-add);white-space:nowrap}\n"
    ".p606-offline-pill .ic{width:10px;height:10px}\n"
    ".p606-sem-sub{font-size:11.5px;line-height:1.45;color:var(--t2);margin:0}\n"
    ".p606-sem-right{margin-left:auto;display:inline-flex;align-items:center;gap:6px;flex:none}\n"
    ".p606-sem-ver{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3);white-space:nowrap}\n"
    ".p606-verify{height:24px;padding:0 9px;font-size:11.5px;cursor:pointer}\n"
    ".p606-sem-path{display:flex;align-items:center;justify-content:space-between;gap:8px;padding-top:8px;border-top:1px solid var(--line);font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);flex-wrap:wrap}\n"
    "@media (max-width:980px){.p606-s23-grid{grid-template-columns:1fr}}\n"
)


# ---------------------------------------------------------------------------
# 3. Frame 1: #sem-changes-panel
# ---------------------------------------------------------------------------

def build_sem_changes_section():
    center_col = (
        '<div class="p597-tcol p600-tcol">'
        '<div class="p582-bar">'
        '<h3>Fix login redirect</h3>'
        '<span class="p582-branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>fix/login</span>'
        '<div class="p597-strip" role="group" aria-label="Active bots">'
        f'<div class="p597-sbot" title="Chief of Staff &middot; Ready"><span class="p597-sbadge" aria-hidden="true"></span><div class="p597-halo chief sz-34 p605-static">{bot_face("chief", "sz-28")}</div></div>'
        f'<div class="p597-sbot" title="Builder &middot; Done"><span class="p597-sbadge build" aria-hidden="true"></span><div class="p597-halo build sz-34 p605-static">{bot_face("build", "sz-28")}</div></div>'
        f'<div class="p597-sbot" title="Reviewer &middot; Ready"><span class="p597-sbadge review" aria-hidden="true"></span><div class="p597-halo review sz-34 p605-static">{bot_face("review", "sz-28")}</div></div>'
        f'<div class="p597-sbot" title="Researcher &middot; Idle"><span class="p597-sbadge research" aria-hidden="true"></span><div class="p597-halo research sz-34 p605-static">{bot_face("research", "sz-28")}</div></div>'
        '</div>'
        '<div class="p582-acts" style="margin-left:0">'
        '<span class="icb" role="button" aria-label="Terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg></span>'
        '<span class="icb on" role="button" aria-label="Show side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
        '</div>'
        '</div>'
        '<div class="p597-tscroll">'
        '<div class="you">Update login redirect handling so internal <code>?next=</code> URLs are preserved and verify caller impact locally.</div>'
        '<div class="p597-msg">'
        f'<div class="p597-halo chief sz-28 p605-static">{bot_face("chief", "sz-24")}</div>'
        '<div class="p597-msg-body">'
        '<div class="p597-msg-hd"><b>Chief of Staff</b><span class="p597-fpill" style="height:19px;font-size:10.5px;padding:0 7px">Lead</span></div>'
        '<div class="p597-msg-txt">Builder finished the redirect changes in <code>web/src/auth/redirect.ts</code> and updated tests. Local <code>sem</code> indexed <b>6 entities across 2 files</b> and flagged <b>3 static callers</b> across login handlers.</div>'
        '<div class="p606-tquote"><span>sem diff --json &middot; sem impact --diff HEAD</span><span>18ms local</span></div>'
        '</div>'
        '</div>'
        '<div class="p597-delcard">'
        '<div class="p597-delrow">'
        f'<div class="p597-halo build sz-28 p605-static">{bot_face("build", "sz-24")}</div>'
        '<b>Builder</b><span>6 entities &middot; 2 files</span><span class="p596-pill">wt/fix-login</span>'
        '<span class="p597-fpill p605-ok" style="margin-left:auto"><svg class="ic xs" aria-hidden="true"><use href="#i-check"/></svg>Done</span>'
        '</div>'
        '<div class="p597-delrow">'
        f'<div class="p597-halo review sz-28 p605-static">{bot_face("review", "sz-24")}</div>'
        '<b>Reviewer</b><span>sem certify &middot; 3 callers</span>'
        '<span class="p597-fpill idle" style="margin-left:auto"><i class="p597-sdot muted" aria-hidden="true"></i>Ready</span>'
        '</div>'
        '</div>'
        '</div>'
        '<div class="p597-comp-wrap">'
        '<div class="p597-comp">'
        '<div class="p597-comp-tx">Ask Chief of Staff or @mention a bot...</div>'
        '<div class="p597-comp-bar">'
        '<span class="icb" aria-label="Attach"><svg class="ic sm" aria-hidden="true"><use href="#i-clip"/></svg></span>'
        '<div class="p597-tseg" role="group" aria-label="Mode"><span class="on">Team</span><span>Solo</span></div>'
        '<span class="pick"><svg class="p604-logo sz-13" viewBox="0 0 16 16" aria-hidden="true"><use href="#pl-claude"/></svg>Opus 4.6<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>'
        '<span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>Full access</span>'
        '<span class="send" style="margin-left:auto" aria-label="Send"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )

    right_panel = (
        '<aside class="p606-panel" aria-label="Changes panel">'
        '<div class="p601-rtabs" role="tablist" aria-label="Panel tabs">'
        '<span class="p601-rtab on" role="tab" tabindex="0" aria-selected="true">'
        '<span>Changes</span>'
        '<span class="x" role="button" aria-label="Close Changes"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
        '</span>'
        '<span class="p601-rtab" role="tab" tabindex="-1" aria-selected="false">'
        f'{bot_face("build", "sz-14")}'
        '<span>Builder</span>'
        '</span>'
        '<span class="p601-rctrls">'
        '<span class="icb" role="button" aria-label="Open tab" title="Open tab"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span>'
        '<span class="p601-rsep" aria-hidden="true"></span>'
        '<span class="icb" role="button" aria-label="More actions" title="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
        '<span class="icb" role="button" aria-label="Maximize panel" title="Maximize panel"><svg class="ic sm" aria-hidden="true"><use href="#i-max"/></svg></span>'
        '<span class="icb" role="button" aria-label="Close panel" title="Close panel"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span>'
        '</span>'
        '</div>'
        '<div class="p606-cbarh">'
        '<div class="p597-tseg" role="group" aria-label="Diff view mode">'
        '<span>Line</span>'
        '<span class="on">Semantic</span>'
        '</div>'
        '<div class="p606-cbarh-meta">'
        '<span class="p606-csum">6 entities &middot; 2 files</span>'
        '<span class="p606-cchip" role="button" tabindex="0" title="Preview affected callers">'
        '<i class="p606-cdot" aria-hidden="true"></i>3 callers'
        '</span>'
        '<span class="p606-cbarh-local"><svg class="ic xs" aria-hidden="true"><use href="#i-lock"/></svg>Local &middot; Offline</span>'
        '</div>'
        '</div>'
        '<div class="p606-cbody">'
        '<div class="p606-fgrp" aria-label="web/src/auth/redirect.ts">'
        '<div class="p606-fhd">'
        '<span class="p606-fhd-l"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg><span class="p606-fname">web/src/auth/redirect.ts</span></span>'
        '<span class="p606-fcnt">4 entities</span>'
        '</div>'
        '<div class="p606-erow is-active">'
        '<span class="p606-ekind">fn</span>'
        '<span class="p606-ename">validateNextUrl</span>'
        '<span class="p606-erow-r">'
        '<span class="p606-ck is-mod">Modified</span>'
        '<span class="p606-caller is-open" role="button" tabindex="0" aria-expanded="true">2 callers</span>'
        '<span class="p606-jump" role="button" tabindex="0">L14&ndash;L48<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</span>'
        '</div>'
        '<div class="p606-cprev" aria-label="Structural hunk and callers for validateNextUrl">'
        '<div class="p606-hunk" aria-label="Structural diff hunk">'
        '<div class="p606-hline ctx"><span class="p606-hln">26</span><span>const rawNext = req.query.next;</span></div>'
        '<div class="p606-hline del"><span class="p606-hln">27</span><span>- return rawNext || &#39;/&#39;;</span></div>'
        '<div class="p606-hline add"><span class="p606-hln">27</span><span>+ return isSafeRelative(rawNext) ? rawNext : &#39;/&#39;;</span></div>'
        '</div>'
        '<div class="p606-cprev-hd"><span>Affected callers (2)</span><span>Click to jump</span></div>'
        '<div class="p606-cprev-row"><span class="p606-cprev-loc">web/src/login/LoginForm.tsx:42</span><span class="p606-cprev-sym">onSubmit &rsaquo;</span></div>'
        '<div class="p606-cprev-row"><span class="p606-cprev-loc">web/src/login/CallbackPage.tsx:84</span><span class="p606-cprev-sym">handleCallback &rsaquo;</span></div>'
        '</div>'
        '<div class="p606-erow">'
        '<span class="p606-ekind">fn</span>'
        '<span class="p606-ename">resolveRedirect</span>'
        '<span class="p606-erow-r">'
        '<span class="p606-ck is-mod">Modified</span>'
        '<span class="p606-caller" role="button" tabindex="0" aria-expanded="false">1 caller</span>'
        '<span class="p606-jump" role="button" tabindex="0">L50&ndash;L79<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</span>'
        '</div>'
        '<div class="p606-erow">'
        '<span class="p606-ekind">type</span>'
        '<span class="p606-ename">RedirectPolicy</span>'
        '<span class="p606-erow-r">'
        '<span class="p606-ck is-add">Added</span>'
        '<span class="p606-jump" role="button" tabindex="0">L5&ndash;L12<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</span>'
        '</div>'
        '<div class="p606-erow">'
        '<span class="p606-ekind">fn</span>'
        '<span class="p606-ename">parseLegacyNext</span>'
        '<span class="p606-erow-r">'
        '<span class="p606-ck is-ren">Renamed</span>'
        '<span class="p606-renfrom">from parseNext</span>'
        '<span class="p606-jump" role="button" tabindex="0">L81&ndash;L96<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</span>'
        '</div>'
        '</div>'
        '<div class="p606-fgrp" aria-label="web/src/auth/redirect.test.ts">'
        '<div class="p606-fhd">'
        '<span class="p606-fhd-l"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg><span class="p606-fname">web/src/auth/redirect.test.ts</span></span>'
        '<span class="p606-fcnt">2 entities</span>'
        '</div>'
        '<div class="p606-erow">'
        '<span class="p606-ekind">struct</span>'
        '<span class="p606-ename">RedirectCase</span>'
        '<span class="p606-erow-r">'
        '<span class="p606-ck is-add">Added</span>'
        '<span class="p606-jump" role="button" tabindex="0">L6&ndash;L14<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</span>'
        '</div>'
        '<div class="p606-erow">'
        '<span class="p606-ekind">test</span>'
        '<span class="p606-ename">legacyRedirectFallback</span>'
        '<span class="p606-erow-r">'
        '<span class="p606-ck is-del">Deleted</span>'
        '<span class="p606-jump" role="button" tabindex="0">L44&ndash;L58<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</span>'
        '</div>'
        '</div>'
        '<div class="p606-fallback" role="note" aria-label="Graceful fallback to standard Git Line diff">'
        '<div class="p606-fb-top">'
        '<svg class="ic sm t3" aria-hidden="true"><use href="#i-info"/></svg>'
        '<b>Graceful fallback</b>'
        '<span class="p606-fb-tag">.svg &middot; .lock &middot; missing sem</span>'
        '<span class="p606-fb-mode">Line diff</span>'
        '</div>'
        '<p class="p606-fb-tx">Unsupported file types or a missing <code>sem</code> helper fall back cleanly to standard Git <code>Line</code> diff without errors.</p>'
        '</div>'
        '</div>'
        '</aside>'
    )

    return (
        '<section id="sem-changes-panel">'
        '<h2>Changes &middot; Semantic diff toggle &amp; entity navigation <span class="sbb-label">Planned</span></h2>'
        '<p>Phase 2 design for built-in local <code>sem</code> semantic VCS in the right-side <code>Changes</code> panel (<code>PanelHost</code>) beside a Chief-of-Staff thread: native <code>44px</code> tab strip (<code>[Changes &times;]</code> active, <code>[&lt;BotFace 14px&gt; Builder]</code>, <code>[+] | [&middot;&middot;&middot;] [&#x2922;] [&times;]</code>), segmented <code>Line | Semantic</code> toggle (<code>Semantic</code> active), summary count (<code>6 entities &middot; 2 files</code>) and <code>3 callers</code> impact chip, file-grouped entities with mono kind tags (<code>fn</code>, <code>struct</code>, <code>type</code>, <code>test</code>), semantic change-kind pills (<code>Modified</code>, <code>Added</code>, <code>Renamed</code>, <code>Deleted</code>), inline caller preview, click-to-jump line ranges (<code>L14&ndash;L48 &rsaquo;</code>), and graceful fallback to standard Git <code>Line</code> diff.</p>'
        '<div class="stage">'
        '<div class="app uni has-side p606-win">'
        f'{titlebar_html()}'
        '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr) 448px">'
        f'{sidebar_html()}'
        f'{center_col}'
        f'{right_panel}'
        '</div>'
        '</div>'
        '</div>'
        '</section>'
    )


# ---------------------------------------------------------------------------
# 4. Frame 2: #sem-review-certificate-settings
# ---------------------------------------------------------------------------

def build_sem_cert_settings_section():
    surface2 = (
        '<div class="p604-card">'
        '<div class="p604-card-hd" style="flex-wrap:nowrap">'
        '<div><b>Surface 2 &middot; PR Summary / Reviewer Bot</b><small>Crew &rarr; Activity</small></div>'
        '<span class="p604-narrow-badge">sem certify</span>'
        '</div>'
        '<div class="p606-surf-body">'
        '<article class="p606-cert" aria-label="Reviewer Bot Review Certificate">'
        '<div class="p606-cert-hd">'
        '<div class="p606-cert-who">'
        f'<div class="p597-halo review sz-28 p605-static">{bot_face("review", "sz-24")}</div>'
        '<b>Review Certificate</b>'
        '<span class="p606-local-pill">Local sem</span>'
        '</div>'
        '<div class="p606-cert-hd-r">'
        '<span class="p606-cert-sum">4 entities &middot; 2 tests</span>'
        '<span class="p606-signoff is-warn">1 caller warning</span>'
        '</div>'
        '</div>'
        '<div class="p606-cert-sec">'
        '<div class="p606-cert-lbl">Changed entities</div>'
        '<div class="p606-crow">'
        '<span class="p606-ekind">fn</span>'
        '<span class="p606-ename">validateNextUrl</span>'
        '<span class="p606-crow-file">web/src/auth/redirect.ts</span>'
        '<span class="p606-ck is-mod">Modified</span>'
        '</div>'
        '<div class="p606-crow">'
        '<span class="p606-ekind">fn</span>'
        '<span class="p606-ename">resolveRedirect</span>'
        '<span class="p606-crow-file">web/src/auth/redirect.ts</span>'
        '<span class="p606-ck is-mod">Modified</span>'
        '</div>'
        '<div class="p606-crow">'
        '<span class="p606-ekind">type</span>'
        '<span class="p606-ename">RedirectPolicy</span>'
        '<span class="p606-crow-file">web/src/auth/redirect.ts</span>'
        '<span class="p606-ck is-add">Added</span>'
        '</div>'
        '<div class="p606-crow">'
        '<span class="p606-ekind">fn</span>'
        '<span class="p606-ename">parseLegacyNext</span>'
        '<span class="p606-crow-file">web/src/auth/redirect.ts</span>'
        '<span class="p606-ck is-del">Deleted</span>'
        '</div>'
        '</div>'
        '<div class="p606-warn" role="status">'
        '<svg class="ic sm p606-warn-ic" aria-hidden="true"><use href="#i-alert"/></svg>'
        '<div class="p606-warn-tx">'
        '<b>1 untouched static caller left behind</b>'
        '<span><code>web/src/login/CallbackPage.tsx:84</code> &middot; <code>resolveRedirect</code></span>'
        '</div>'
        '<span class="p606-warn-act" role="button" tabindex="0">Jump to caller<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg></span>'
        '</div>'
        '<div class="p606-cert-sec" style="border-bottom:0">'
        '<div class="p606-cert-lbl">Affected tests</div>'
        '<div class="p606-trow">'
        '<span class="p606-tfile">redirect.test.ts</span>'
        '<span class="p606-test-ok"><svg class="ic xs" aria-hidden="true"><use href="#i-check"/></svg>2 passed</span>'
        '</div>'
        '<div class="p606-trow">'
        '<span class="p606-tfile">callback.test.ts</span>'
        '<span class="p606-test-q"><svg class="ic xs" aria-hidden="true"><use href="#i-clock"/></svg>queued</span>'
        '</div>'
        '</div>'
        '<div class="p606-cert-foot">'
        '<span class="p606-cert-foot-l"><svg class="ic xs" aria-hidden="true"><use href="#i-lock"/></svg><span>Local <code>sem certify</code> &mdash; zero uploads</span></span>'
        '<span class="p606-digest" title="Local cryptographic certificate digest">sha256:9f4a&#8230;c21e</span>'
        '</div>'
        '</article>'
        '</div>'
        '</div>'
    )

    surface3 = (
        '<div class="p604-card">'
        '<div class="p604-card-hd" style="flex-wrap:nowrap">'
        '<div><b>Surface 3 &middot; Settings &rarr; Advanced &rarr; Maintenance</b><small>Local status</small></div>'
        '<span class="p604-narrow-badge">Calm Settings</span>'
        '</div>'
        '<div class="p606-surf-body">'
        '<div class="p606-calm-pane">'
        '<div class="p585-crumbs"><span>Settings</span><span>/</span><span>Advanced</span><span>/</span><span style="color:var(--t1)">Maintenance</span></div>'
        '<div class="p598-hd"><h3>Maintenance</h3><p>Diagnostics, bundled local tools, app updates, and storage controls.</p></div>'
        '<div class="p598-srows">'
        '<div class="p598-srow">'
        '<div><b>App version</b><small>v0.14.2 &middot; up to date</small></div>'
        '<span class="p591-ghost">Check for updates</span>'
        '</div>'
        '</div>'
        '<div class="p606-sem-box" role="region" aria-label="Semantic VCS (sem) local status">'
        '<div class="p606-sem-head">'
        '<div class="p606-sem-ttl">'
        '<b>Semantic VCS (sem)</b>'
        '<span class="p606-offline-pill"><svg class="ic xs" aria-hidden="true"><use href="#i-lock"/></svg>100% local &middot; Offline</span>'
        '</div>'
        '<div class="p606-sem-right">'
        '<span class="p606-sem-ver">v0.14.2 &middot; Bundled helper</span>'
        '<span class="p591-ghost p606-verify" role="button" tabindex="0">Verify</span>'
        '</div>'
        '</div>'
        '<p class="p606-sem-sub">Bundled local-only entity diff, caller impact, and review certificates across 32 languages. Zero setup; never uploads code.</p>'
        '<div class="p606-sem-path">'
        '<span>Orbyn Engineering.app/Contents/Helpers/sem</span>'
        '<span>32 languages &middot; zero cloud client</span>'
        '</div>'
        '</div>'
        '<div class="p598-srows">'
        '<div class="p598-srow" style="border-bottom:0">'
        '<div><b>Background checks</b><small>Look for updates while the app runs</small></div>'
        '<span class="tgl on" role="switch" aria-checked="true" aria-label="Background checks"></span>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="sem-review-certificate-settings">'
        '<h2>PR Summary &amp; Settings &middot; sem Review Certificate &amp; Local Status <span class="sbb-label">Planned</span></h2>'
        '<p>Phase 2 companion surfaces for built-in local <code>sem</code>: (left) the PR Summary / <code>Reviewer</code> Bot <code>Review Certificate</code> card with changed entities, untouched static caller warning, affected tests, and offline verification note; (right) the Calm Settings <code>Settings &rarr; Advanced &rarr; Maintenance</code> status row confirming the bundled <code>100% local &middot; Offline</code> <code>sem</code> helper binary with zero setup and zero network uploads.</p>'
        '<div class="stage">'
        '<div class="app p582-stage p606-stage">'
        '<div class="p606-s23-grid">'
        f'{surface2}'
        f'{surface3}'
        '</div>'
        '</div>'
        '</div>'
        '</section>'
    )


# ---------------------------------------------------------------------------
# 5. TOC & Section Insertion
# ---------------------------------------------------------------------------

TOC_MARKER = 'href="#sem-changes-panel"'
TOC_ANCHOR = '<a href="#crew-bot-faces">Crew · Orbyn Bot Face avatar system</a>'
TOC_BLOCK = (
    '<a href="#sem-changes-panel">Changes &middot; Semantic diff toggle &amp; entity navigation</a>'
    '<a href="#sem-review-certificate-settings">PR Summary &amp; Settings &middot; sem Review Certificate &amp; Local Status</a>'
)

SEC_MARKER = '<section id="sem-changes-panel">'
SEC_ANCHOR = '<section id="crew-bot-faces">'


def main():
    with open(ENG_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    out = src
    changes = 0

    out, c = insert_before_if_missing(out, CSS_MARKER, CSS_ANCHOR, CSS_BLOCK)
    changes += c

    out, c = insert_before_if_missing(out, TOC_MARKER, TOC_ANCHOR, TOC_BLOCK)
    changes += c

    sec_block = build_sem_changes_section() + build_sem_cert_settings_section()
    out, c = insert_before_if_missing(out, SEC_MARKER, SEC_ANCHOR, sec_block)
    changes += c

    n_secs, n_bytes = check_html_file(
        "engineer-designs.html",
        out,
        check_sids=("sem-changes-panel", "sem-review-certificate-settings"),
        require_zero_bal=True,
    )

    if DRY:
        print(
            f"[DRY-RUN] Pass 606 pending_changes={changes} "
            f"sections={n_secs} bytes={n_bytes}"
        )
        return

    if changes:
        with open(ENG_PATH, "w", encoding="utf-8") as f:
            f.write(out)

    print(
        f"[APPLIED] Pass 606 applied_changes={changes} "
        f"sections={n_secs} bytes={n_bytes}"
    )


if __name__ == "__main__":
    main()
