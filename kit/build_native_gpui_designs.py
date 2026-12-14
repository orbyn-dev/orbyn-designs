#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Idempotent generator for artifacts/native-gpui-designs.html.

Reads tokens/native-tokens.json (single source of truth for GPUI, Web/PWA,
iOS SwiftUI, and Android Compose), validates its schema, and generates the
self-contained 7-frame design specification gallery in
artifacts/native-gpui-designs.html.

Supports --dry-run (reports pending_changes=0 when up to date).
"""
from html.parser import HTMLParser
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKENS_PATH = os.path.join(ROOT, "tokens", "native-tokens.json")
OUT_PATH = os.path.join(ROOT, "artifacts", "native-gpui-designs.html")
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


def validate_tokens(tokens):
    req_top = {"meta", "themes", "platform", "layout", "motion", "botFaces"}
    missing_top = req_top - set(tokens.keys())
    assert not missing_top, f"Missing top-level token keys: {sorted(missing_top)}"

    meta = tokens["meta"]
    assert meta["branch"] == "native-gpui-redesign", meta["branch"]
    assert meta["pillStyle"] == "borderless-soft-fill", meta.get("pillStyle")
    assert meta["iconContract"] == {"strokeWidthPx": 1, "style": "crisp-hairline"}, meta.get("iconContract")
    fonts = meta["fonts"]
    assert fonts["ui"] == "Geist", fonts["ui"]
    assert fonts["mono"] == "JetBrains Mono", fonts["mono"]
    assert fonts["monoLigatures"] is False, "monoLigatures must be false"

    for th_name in ("light", "dark", "dim"):
        assert th_name in tokens["themes"], f"Missing theme: {th_name}"
        th = tokens["themes"][th_name]
        assert set(th["surfaces"].keys()) >= {"bg", "main", "raise", "popover", "sel", "hover"}
        assert set(th["borders"].keys()) >= {"line", "line2"}
        assert set(th["text"].keys()) >= {"t1", "t2", "t3", "t4"}
        assert set(th["button"].keys()) >= {"btn", "btnt"}
        assert set(th["semantic"].keys()) >= {
            "accent", "accentBg",
            "green", "greenBg",
            "amber", "amberBg",
            "red", "redBg",
            "purple", "purpleBg",
        }
        forbidden_borders = {"accentBorder", "greenBorder", "amberBorder", "redBorder"} & set(th["semantic"].keys())
        assert not forbidden_borders, f"{th_name}: forbidden colored-border pill tokens: {sorted(forbidden_borders)}"
        assert set(th["roles"].keys()) >= {"chief", "builder", "reviewer", "researcher"}
        assert set(th["shadows"].keys()) >= {"popover", "sheet", "card"}

    plat = tokens["platform"]
    assert plat["macos"]["titlebarHeight"] == 38
    assert plat["macos"]["trafficLightsInset"] == 76
    assert plat["macos"]["vibrancy"] == "sidebar"
    assert plat["macos"]["shortcutGlyph"] == "Cmd"
    assert plat["windows"]["titlebarHeight"] == 40
    assert plat["windows"]["captionButtonsWidth"] == 138
    assert plat["windows"]["backdrop"] == "mica"
    assert plat["windows"]["shortcutGlyph"] == "Ctrl"

    lay = tokens["layout"]
    assert lay["radii"] == [4, 6, 8, 10, 12, 14, 20, 999]
    assert lay["composerRadius"] == 20
    assert lay["menuRadius"] == 14
    assert lay["spacing"]["base"] == 4
    assert lay["paneSizes"] == {
        "sidebarWidth": 244,
        "inspectorWidth": 380,
        "trayWidth": 336,
        "mobileMaxWidth": 430,
    }

    mot = tokens["motion"]
    assert mot["fpsTarget"] == 120
    assert mot["springs"]["snappy"] == {"stiffness": 480, "damping": 34, "mass": 1}
    assert mot["springs"]["drawer"] == {"stiffness": 360, "damping": 32, "mass": 1}
    assert mot["springs"]["handoff"] == {"stiffness": 280, "damping": 24, "mass": 1}
    assert mot["reduceMotion"] == {"durationMs": 120, "easing": "linear", "disableTranslation": True}

    faces = tokens["botFaces"]
    expected_states = ("idle", "thinking", "coding", "reviewing", "waiting", "done", "failed")
    assert set(faces.keys()) == set(expected_states), set(faces.keys())
    for st_name in expected_states:
        props = set(faces[st_name]["gpuProperties"])
        assert props <= {"transform", "opacity"} and props, (st_name, props)


def check_html_output(label, out, expected_sids):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"{label}: exceeded size guard: {byte_len}"
    assert "/Users/" not in out, f"{label}: personal path detected"
    assert all(ord(ch) < 128 for ch in out), f"{label}: non-ASCII character detected in HTML"
    assert "prefers-reduced-motion:reduce" in out or "prefers-reduced-motion: reduce" in out
    for bad_bd in ("--accent-bd", "--green-bd", "--amber-bd", "--red-bd"):
        assert bad_bd not in out, f"{label}: colored pill border token {bad_bd} must not appear"
    assert ".ng-pill{" in out and "border:none" in out.split(".ng-pill{", 1)[1].split("}", 1)[0]

    # Verify every CSS rule using font-family:var(--mono) disables ligatures
    for m in re.finditer(r"\{[^}]*font-family\s*:\s*var\(--mono\)[^}]*\}", out):
        rule = m.group(0)
        assert "font-variant-ligatures:none" in rule or "font-variant-ligatures: none" in rule, (
            "Mono rule missing font-variant-ligatures:none",
            rule[:140],
        )

    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    assert all_ids == expected_sids, (all_ids, expected_sids)

    for sid in expected_sids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)

    b_out = bal(out)
    assert b_out == 0, (label, "HTML balance non-zero", b_out)

    syms = set(re.findall(r'<symbol\b[^>]*\bid="([^"]+)"', out))
    uses = set(re.findall(r'<use\b[^>]*\bhref="#([^"]+)"', out))
    missing = uses - syms
    assert not missing, f"{label}: missing SVG symbols: {sorted(missing)}"

    all_dom_ids = set(re.findall(r'\bid="([^"]+)"', out))
    toc_m = TOC_RE.search(out)
    assert toc_m, "missing <nav class='toc'>"
    toc_body = toc_m.group(2)
    broken_toc = [
        m.group(1)
        for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', toc_body)
        if m.group(1) not in all_dom_ids
    ]
    assert not broken_toc, f"{label}: broken TOC links: {broken_toc}"
    out_no_toc = out[: toc_m.start()] + out[toc_m.end() :]
    broken_prose = [
        m.group(1)
        for m in re.finditer(r'<a\b[^>]*href="#([^"]+)"[^>]*>', out_no_toc)
        if m.group(1) not in all_dom_ids
    ]
    assert not broken_prose, f"{label}: broken internal anchors: {broken_prose}"
    return len(all_ids), byte_len


# ---------------------------------------------------------------------------
# SVG Helpers & Inline Symbol Defs
# ---------------------------------------------------------------------------

EYES_BY_ROLE = {
    "build": '<g class="ng-eyes"><rect x="23" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/><rect x="36.2" y="27.5" width="4.8" height="9.2" rx="2.4" fill="#ffffff"/></g>',
    "review": '<g class="ng-eyes"><rect x="24.2" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/><rect x="35.6" y="26.5" width="4.2" height="7.5" rx="2.1" fill="#ffffff"/></g>',
    "chief": '<g class="ng-eyes"><rect x="24.2" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/><rect x="35.4" y="30.5" width="4.4" height="10" rx="2.2" fill="#1c1406"/></g>',
    "research": '<g class="ng-eyes" fill="#ffffff"><rect x="23.8" y="27.2" width="4.5" height="9.6" rx="2.25"/><rect x="35.7" y="28.6" width="4.5" height="7.6" rx="2.25"/></g>',
}


def bot_face(role, size_px=24):
    return (
        f'<svg class="ng-face" style="width:{size_px}px;height:{size_px}px" viewBox="0 0 64 64" aria-hidden="true">'
        f'<use href="#bot-{role}-head"/>{EYES_BY_ROLE[role]}</svg>'
    )


def provider_logo(slug, size_px=14):
    return f'<svg class="ng-pl" style="width:{size_px}px;height:{size_px}px" aria-hidden="true"><use href="#pl-{slug}"/></svg>'


def icon(name, cls="ic sm"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


SVG_DEFS = """<svg class="defs" width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="m-eng-tray" viewBox="-1 -1 18 18"><defs><mask id="ng-engknock" maskUnits="userSpaceOnUse" x="-292" y="-292" width="600" height="600"><rect x="-292" y="-292" width="600" height="600" fill="#fff"/><circle cx="12.24" cy="3.76" r="3.3" fill="currentColor"/></mask></defs><g mask="url(#ng-engknock)"><circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="2"/></g><polyline points="5.6,5.6 7.9,7.8 5.6,10" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/><line x1="9.2" y1="10" x2="10.8" y2="10" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/><circle cx="12.24" cy="3.76" r="2.4" fill="currentColor"/></symbol>
  <symbol id="m-eng-16" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="2"/><polyline points="5.6,5.6 7.9,7.8 5.6,10" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/><line x1="9.2" y1="10" x2="10.8" y2="10" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/><circle cx="12.24" cy="3.76" r="2.4" fill="var(--accent)"/></symbol>
  <symbol id="m-eng-20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="none" stroke="currentColor" stroke-width="2"/><polyline points="6.9,6.8 9.6,9.5 6.9,12.2" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><line x1="11.4" y1="12.2" x2="13.4" y2="12.2" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><circle cx="15.66" cy="4.34" r="2.8" fill="var(--accent)"/></symbol>
  <symbol id="m-eng-24" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9.75" fill="none" stroke="currentColor" stroke-width="2.5"/><polyline points="8.2,8.2 11.6,11.6 8.2,15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><line x1="13.6" y1="15" x2="16.2" y2="15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="18.89" cy="5.11" r="3.3" fill="var(--accent)"/></symbol>
  <symbol id="bot-chief-head" viewBox="0 0 64 64"><circle cx="32" cy="9.5" r="2.8" fill="var(--role-chief)"/><path d="M26.8 17.7 C30 14.5 34 14.5 37.2 17.7 L49.8 30.3 C53 33.5 53 37.5 49.8 40.7 L37.2 53.3 C34 56.5 30 56.5 26.8 53.3 L14.2 40.7 C11 37.5 11 33.5 14.2 30.3 Z" fill="var(--role-chief)"/><path d="M28.2 19.6 C30.6 17.2 33.4 17.2 35.8 19.6 L44.5 28.3" fill="none" stroke="rgba(255,255,255,.32)" stroke-width="1.6" stroke-linecap="round"/></symbol>
  <symbol id="bot-build-head" viewBox="0 0 64 64"><path d="M21 14 H28 L30 16.5 H34 L36 14 H43 L51 22 V42 L43 50 H21 L13 42 V22 Z" fill="var(--role-builder)" stroke="var(--role-builder)" stroke-width="2" stroke-linejoin="round"/><path d="M18 22 L22 18 H27" fill="none" stroke="rgba(255,255,255,.28)" stroke-width="1.5" stroke-linecap="round"/></symbol>
  <symbol id="bot-review-head" viewBox="0 0 64 64"><path d="M14 21 C14 16.6 17.6 13 22 13 H42 C46.4 13 50 16.6 50 21 V32.5 C50 43.2 41.6 49.8 32 53 C22.4 49.8 14 43.2 14 32.5 Z" fill="var(--role-reviewer)"/><rect x="19" y="23.5" width="26" height="13.5" rx="6.75" fill="rgba(6,36,25,.28)"/><path d="M40.5 18.2 L42.3 20 L45.5 16.6" fill="none" stroke="rgba(255,255,255,.88)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="bot-research-head" viewBox="0 0 64 64"><path d="M32 13 C39.2 13 42.6 16.4 43.4 20.6 C47.6 21.4 51 24.8 51 32 C51 39.2 47.6 42.6 43.4 43.4 C42.6 47.6 39.2 51 32 51 C24.8 51 21.4 47.6 20.6 43.4 C16.4 42.6 13 39.2 13 32 C13 24.8 16.4 21.4 20.6 20.6 C21.4 16.4 24.8 13 32 13 Z" fill="var(--role-researcher)"/><path d="M21 20.5 C23.2 17.8 26.2 16.5 29.5 16.3" fill="none" stroke="rgba(255,255,255,.32)" stroke-width="1.6" stroke-linecap="round"/></symbol>
  <symbol id="pl-claude" viewBox="0 0 16 16"><circle cx="8" cy="8" r="1.9" fill="currentColor"/><path d="M8 6.15V1.65M9.09 6.5L11.2 3.59M9.76 7.43L14.04 6.04M9.76 8.57L13.18 9.68M9.09 9.5L11.73 13.14M8 9.85V13.45M6.91 9.5L4.27 13.14M6.24 8.57L2.82 9.68M6.24 7.43L1.96 6.04M6.91 6.5L4.8 3.59" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></symbol>
  <symbol id="pl-codex" viewBox="0 0 16 16"><g fill="none" stroke="currentColor" stroke-width="1.1"><rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(0 8 8)"/><rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(60 8 8)"/><rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(120 8 8)"/><rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(180 8 8)"/><rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(240 8 8)"/><rect x="6.45" y="1.8" width="4.1" height="6.8" rx="2.05" transform="rotate(300 8 8)"/></g></symbol>
  <symbol id="pl-gemini" viewBox="0 0 16 16"><path d="M8 1.2C8.55 5.25 10.75 7.45 14.8 8C10.75 8.55 8.55 10.75 8 14.8C7.45 10.75 5.25 8.55 1.2 8C5.25 7.45 7.45 5.25 8 1.2Z" fill="currentColor"/></symbol>
  <symbol id="pl-cursor" viewBox="0 0 16 16"><path d="M8 1.4L13.7 4.7V11.3L8 14.6L2.3 11.3V4.7Z" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round"/><path d="M8 1.4L13.7 4.7L8 8L2.3 4.7Z" fill="currentColor" fill-opacity="0.22"/><path d="M8 8L13.7 4.7V11.3L8 14.6Z" fill="currentColor" fill-opacity="0.72"/><path d="M2.3 4.7L8 8M13.7 4.7L8 8V14.6" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/></symbol>
  <symbol id="pl-opencode" viewBox="0 0 16 16"><rect x="2" y="2" width="12" height="12" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.35"/><path d="M6.4 5.2H4.9V10.8H6.4M9.6 5.2H11.1V10.8H9.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="pl-ollama" viewBox="0 0 16 16"><path d="M5.4 6V3.1C5.4 2.3 6.5 2.1 6.9 2.8L7.7 4.6H8.3L9.1 2.8C9.5 2.1 10.6 2.3 10.6 3.1V6C11.9 6.6 12.6 7.8 12.6 9.3C12.6 11.8 10.7 13.7 8 13.7C5.3 13.7 3.4 11.8 3.4 9.3C3.4 7.8 4.1 6.6 5.4 6Z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/><circle cx="6.2" cy="8.6" r="0.8" fill="currentColor"/><circle cx="9.8" cy="8.6" r="0.8" fill="currentColor"/><path d="M7.2 10.6L8 11.3L8.8 10.6" fill="none" stroke="currentColor" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="pl-aider" viewBox="0 0 16 16"><rect x="1.75" y="2.5" width="12.5" height="11" rx="2.3" fill="none" stroke="currentColor" stroke-width="1.35"/><path d="M4.6 5.8L7.3 8L4.6 10.2M8.4 10.2H11.4" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="pl-kimi" viewBox="0 0 16 16"><path d="M10.4 12.6A5.2 5.2 0 1 1 8.8 2.6A4.1 4.1 0 1 0 12.7 10.2A5.1 5.1 0 0 1 10.4 12.6Z" fill="currentColor"/><path d="M11.8 2.2L12.3 4L14.1 4.5L12.3 5L11.8 6.8L11.3 5L9.5 4.5L11.3 4Z" fill="currentColor"/></symbol>
  <symbol id="pl-deepseek" viewBox="0 0 16 16"><path d="M1.7 10.2C1.7 6.8 3.6 5.4 6.2 5.4C8.1 5.4 9.2 7.0 10.6 8.0C11.2 8.5 11.8 8.1 12.0 7.1C11.2 6.0 11.4 4.5 12.7 4.4C13.3 5.2 13.3 6.0 13.1 6.6C14.0 6.8 14.3 7.7 14.1 8.7C13.5 8.6 13.0 8.3 12.6 7.9C12.0 11.1 9.6 13.5 6.0 13.5C3.2 13.5 1.7 12.1 1.7 10.2Z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/><path d="M5.2 3.8C5.0 2.8 4.3 2.3 3.5 2.4M6.3 3.8C6.5 2.8 7.2 2.3 8.0 2.4" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/><circle cx="4.2" cy="8.9" r="0.75" fill="currentColor"/></symbol>
  <symbol id="pl-custom" viewBox="0 0 16 16"><path d="M6.2 2.4V5M9.8 2.4V5M4.5 5H11.5V7.8C11.5 9.7 9.9 11.2 8 11.2C6.1 11.2 4.5 9.7 4.5 7.8V5ZM8 11.2V13.8" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></symbol>
  <symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
  <symbol id="i-up" viewBox="0 0 24 24"><path d="M12 19V5M6.5 10.5L12 5l5.5 5.5"/></symbol>
  <symbol id="i-down" viewBox="0 0 24 24"><path d="M7 10l5 5 5-5"/></symbol>
  <symbol id="i-left" viewBox="0 0 24 24"><path d="M14.5 6l-6 6 6 6"/></symbol>
  <symbol id="i-right" viewBox="0 0 24 24"><path d="M9.5 6l6 6-6 6"/></symbol>
  <symbol id="i-x" viewBox="0 0 24 24"><path d="M7 7l10 10M17 7L7 17"/></symbol>
  <symbol id="i-check2" viewBox="0 0 24 24"><path d="M5.5 12.5l4 4 9-9"/></symbol>
  <symbol id="i-branch" viewBox="0 0 24 24"><circle cx="6.5" cy="5.5" r="2"/><circle cx="6.5" cy="18.5" r="2"/><circle cx="17.5" cy="7.5" r="2"/><path d="M6.5 7.5v9M17.5 9.5c0 4.5-5 4.5-9.5 7.5"/></symbol>
  <symbol id="i-pr" viewBox="0 0 24 24"><circle cx="6" cy="6" r="2.2"/><circle cx="6" cy="18" r="2.2"/><circle cx="18" cy="18" r="2.2"/><path d="M6 8.2v7.6M18 15.8V9.5A3 3 0 0 0 15 6.5h-4M13 4.5l-2 2 2 2"/></symbol>
  <symbol id="i-hash" viewBox="0 0 24 24"><path d="M9.5 4l-2 16M16.5 4l-2 16M4.5 9h15M4 15h15"/></symbol>
  <symbol id="i-users" viewBox="0 0 24 24"><circle cx="9" cy="8.5" r="3.2"/><path d="M3.5 19c.8-3 3-4.5 5.5-4.5s4.7 1.5 5.5 4.5"/><path d="M15.5 5.6a3.2 3.2 0 0 1 0 5.8M17.5 14.8c1.5.6 2.6 2 3 4.2"/></symbol>
  <symbol id="i-chart" viewBox="0 0 24 24"><path d="M5 20v-6M12 20V5M19 20v-10"/></symbol>
  <symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></symbol>
  <symbol id="i-brain" viewBox="0 0 24 24"><path d="M9 4.5a3 3 0 0 0-3 3 3 3 0 0 0-1.5 5.5A3 3 0 0 0 9 19.5h.5V4.5zM15 4.5a3 3 0 0 1 3 3 3 3 0 0 1 1.5 5.5A3 3 0 0 1 15 19.5h-.5V4.5z"/></symbol>
  <symbol id="i-book" viewBox="0 0 24 24"><path d="M4.5 5.5A2 2 0 0 1 6.5 3.5h12v15h-12a2 2 0 0 0-2 2z"/><path d="M4.5 20.5v-15M8.5 7.5h6"/></symbol>
  <symbol id="i-gear" viewBox="0 0 24 24"><path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/></symbol>
  <symbol id="i-cpu" viewBox="0 0 24 24"><rect x="6.5" y="6.5" width="11" height="11" rx="1.5"/><path d="M9.5 3.5v3M14.5 3.5v3M9.5 17.5v3M14.5 17.5v3M3.5 9.5h3M3.5 14.5h3M17.5 9.5h3M17.5 14.5h3"/></symbol>
  <symbol id="i-sidebar" viewBox="0 0 24 24"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M9.5 4.5v15"/></symbol>
  <symbol id="i-panel" viewBox="0 0 24 24"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M14.5 4.5v15"/></symbol>
  <symbol id="i-term" viewBox="0 0 24 24"><rect x="3" y="4.5" width="18" height="15" rx="2.5"/><path d="M7.5 10l3 2-3 2M12.5 15h4"/></symbol>
  <symbol id="i-diff" viewBox="0 0 24 24"><path d="M14 3.5H7.5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2V8z"/><path d="M14 3.5V8h4.5M9.5 11.5h5M12 9v5M9.5 16.5h5"/></symbol>
  <symbol id="i-folder" viewBox="0 0 24 24"><path d="M3.5 7.5a2 2 0 0 1 2-2h3.8l2 2h7.2a2 2 0 0 1 2 2v7.5a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/></symbol>
  <symbol id="i-doc" viewBox="0 0 24 24"><path d="M14 3.5H7.5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2V8z"/><path d="M14 3.5V8h4.5M9 13h6M9 16.5h4"/></symbol>
  <symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 3.5l7 2.8v5.4c0 4.3-3 7.5-7 8.8-4-1.3-7-4.5-7-8.8V6.3z"/></symbol>
  <symbol id="i-sparkle" viewBox="0 0 24 24"><path d="M12 4l1.8 5.2L19 11l-5.2 1.8L12 18l-1.8-5.2L5 11l5.2-1.8z"/></symbol>
  <symbol id="i-clip" viewBox="0 0 24 24"><path d="M20 11.5l-8 8a5 5 0 0 1-7-7l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7L9.7 17.2a1.7 1.7 0 0 1-2.4-2.4L15 7.2"/></symbol>
  <symbol id="i-trash" viewBox="0 0 24 24"><path d="M4.5 7h15M9.5 7V5h5v2M6.5 7l1 12.5h9l1-12.5"/></symbol>
  <symbol id="i-max" viewBox="0 0 24 24"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/></symbol>
  <symbol id="i-pause" viewBox="0 0 24 24"><path d="M8.5 5.5v13M15.5 5.5v13"/></symbol>
  <symbol id="i-refresh" viewBox="0 0 24 24"><path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 4.5v4h-4"/></symbol>
  <symbol id="i-alert" viewBox="0 0 24 24"><path d="M12 4l9 15.5H3z"/><path d="M12 10v4M12 17h.01"/></symbol>
  <symbol id="i-layers" viewBox="0 0 24 24"><path d="M12 4l8.5 4.5L12 13 3.5 8.5z"/><path d="M3.5 12.5L12 17l8.5-4.5M3.5 16.5L12 21l8.5-4.5"/></symbol>
  <symbol id="i-edit" viewBox="0 0 24 24"><path d="M15.5 4.5l4 4L8 20H4v-4z"/><path d="M13.5 6.5l4 4"/></symbol>
  <symbol id="i-pin" viewBox="0 0 24 24"><path d="M14.5 4.5l5 5-2 2-1.5-.5-4 4 .5 3-2 2-3.5-3.5-3.5 3.5-.5-.5 3.5-3.5L3 13.5l2-2 3 .5 4-4-.5-1.5z"/></symbol>
  <symbol id="i-archive" viewBox="0 0 24 24"><rect x="3.5" y="4.5" width="17" height="4" rx="1"/><path d="M5 8.5v9.5a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 18V8.5M10 12.5h4"/></symbol>
</svg>"""


def build_theme_css(tokens):
    def vars_for(th):
        s = th["surfaces"]
        b = th["borders"]
        t = th["text"]
        bt = th["button"]
        sem = th["semantic"]
        r = th["roles"]
        sh = th["shadows"]
        return (
            f"--bg:{s['bg']};--main:{s['main']};--raise:{s['raise']};--popover:{s['popover']};"
            f"--sel:{s['sel']};--hover:{s['hover']};--line:{b['line']};--line2:{b['line2']};"
            f"--t1:{t['t1']};--t2:{t['t2']};--t3:{t['t3']};--t4:{t['t4']};"
            f"--btn:{bt['btn']};--btnt:{bt['btnt']};"
            f"--accent:{sem['accent']};--accent-bg:{sem['accentBg']};"
            f"--green:{sem['green']};--green-bg:{sem['greenBg']};"
            f"--amber:{sem['amber']};--amber-bg:{sem['amberBg']};"
            f"--red:{sem['red']};--red-bg:{sem['redBg']};"
            f"--purple:{sem['purple']};--purple-bg:{sem['purpleBg']};"
            f"--role-chief:{r['chief']};--role-builder:{r['builder']};--role-reviewer:{r['reviewer']};--role-researcher:{r['researcher']};"
            f"--sh-pop:{sh['popover']};--sh-sheet:{sh['sheet']};--sh-card:{sh['card']}"
        )

    lt = vars_for(tokens["themes"]["light"])
    dk = vars_for(tokens["themes"]["dark"])
    dm = vars_for(tokens["themes"]["dim"])
    return (
        f".app,.phone,.ng-th-card{{{lt}}}\n"
        f'.app[data-th="dark"],.phone[data-th="dark"],.ng-th-card[data-th="dark"]{{{dk}}}\n'
        f'.app[data-th="dim"],.phone[data-th="dim"],.ng-th-card[data-th="dim"]{{{dm}}}\n'
    )


BASE_CSS = """
:root{--page:#f4f4f3;--ink:#121212;--ink2:#5a5a58;--ink3:#8b8b88;--rule:#e2e2df;--chip:#fff;--chip-on:#121212;--chip-on-ink:#fff;
  --sans:"Geist",system-ui,-apple-system,"Segoe UI",sans-serif;--mono:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace}
:root[data-theme="dark"]{--page:#070708;--ink:#f1f1ef;--ink2:#a3a3a0;--ink3:#74746f;--rule:#242426;--chip:#121214;--chip-on:#f1f1ef;--chip-on-ink:#070708;color-scheme:dark}
:root[data-theme="dim"]{--page:#111113;--ink:#f1f1ef;--ink2:#b3b3b0;--ink3:#858580;--rule:#29292d;--chip:#1a1a1d;--chip-on:#f1f1ef;--chip-on-ink:#111113;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--ink);font-family:var(--sans);font-size:14px;line-height:1.5;-webkit-font-smoothing:antialiased;padding:32px 16px 72px}
.wrap{width:1200px;max-width:100%;margin:0 auto;display:flex;flex-direction:column;gap:48px}
header{display:flex;flex-wrap:wrap;gap:18px 36px;align-items:flex-end;justify-content:space-between}
h1{font-size:28px;font-weight:500;margin:0;letter-spacing:-.02em}
.lede{color:var(--ink2);margin:8px 0 0;max-width:74ch}
.seg-outer{display:flex;flex-direction:column;gap:6px}
.seg-outer>span{font-size:11px;color:var(--ink3);letter-spacing:.05em;text-transform:uppercase}
.seg-outer div{display:flex;background:var(--chip);border:1px solid var(--rule);border-radius:10px;padding:3px;gap:2px}
.seg-outer button{font:inherit;font-size:13px;border:0;background:transparent;color:var(--ink2);padding:5px 13px;border-radius:7px;cursor:pointer}
.seg-outer button[aria-pressed="true"]{background:var(--chip-on);color:var(--chip-on-ink)}
.seg-outer button:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.toc{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.toc a{font-size:12.5px;color:var(--ink2);text-decoration:none;padding:4px 11px;border-radius:999px;border:1px solid var(--rule);background:var(--chip)}
.toc a:hover,.toc a:focus-visible{color:var(--ink);border-color:var(--ink3)}
section{display:flex;flex-direction:column;gap:14px}
section h2{font-size:20px;font-weight:500;margin:0;letter-spacing:-.015em;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
section>p{margin:0;color:var(--ink2);max-width:86ch}
.sbb-label{display:inline-flex;align-items:center;height:21px;padding:0 9px;border:1px solid var(--rule);border-radius:999px;font-size:11px;font-weight:500;color:var(--ink2)}
.stage{overflow-x:auto;border-radius:16px}
.app{width:1200px;background:var(--bg);color:var(--t1);font-family:var(--sans);font-size:13px;line-height:1.45;border-radius:16px;overflow:hidden;border:1px solid var(--line2);display:flex;flex-direction:column}
.ng-pad{padding:18px;display:flex;flex-direction:column;gap:16px}
.mono,code,kbd{font-family:var(--mono);font-variant-ligatures:none}
.ic{width:15px;height:15px;stroke:currentColor;fill:none;stroke-width:1.45;stroke-linecap:round;stroke-linejoin:round;flex:none}
.ic.sm{width:13px;height:13px;stroke-width:1.55}
.ng-pl{flex:none;color:var(--t2)}
.ng-face{display:block;flex:none;position:relative;z-index:1}
.ng-eyes{transform-box:fill-box;transform-origin:center}

/* Shared orbyn-native-ui primitives */
.ng-card{background:var(--main);border:1px solid var(--line);border-radius:14px;padding:15px;display:flex;flex-direction:column;gap:11px;min-width:0}
.ng-card-hd{display:flex;align-items:center;justify-content:space-between;gap:8px;min-width:0}
.ng-card-hd b{font-size:12.5px;font-weight:600;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ng-kicker{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3);white-space:nowrap}
.ng-btn{height:28px;padding:0 12px;border-radius:999px;font:inherit;font-size:12px;font-weight:500;display:inline-flex;align-items:center;justify-content:center;gap:6px;white-space:nowrap;border:1px solid transparent;line-height:1;flex:none}
.ng-btn.sm{height:25px;padding:0 10px;font-size:11.5px;border-radius:999px}
.ng-btn.pri{background:var(--btn);color:var(--btnt);border-color:var(--btn)}
.ng-btn.sec{background:var(--main);color:var(--t1);border-color:var(--line)}
.ng-btn.gho{background:transparent;color:var(--t2)}
.ng-btn.gho.hov{background:var(--hover);color:var(--t1)}
.ng-btn.dan{background:var(--red-bg);color:var(--red);border-color:transparent}
.ng-ibtn{width:26px;height:26px;border-radius:999px;border:1px solid transparent;display:inline-flex;align-items:center;justify-content:center;color:var(--t3);flex:none}
.ng-ibtn.on{background:var(--raise);color:var(--t1)}
.ng-seg{height:28px;padding:2px;border-radius:999px;background:var(--raise);border:1px solid var(--line);display:inline-flex;align-items:center;gap:2px;flex:none}
.ng-seg-i{height:22px;padding:0 10px;border-radius:999px;font-size:11.5px;font-weight:500;color:var(--t3);display:inline-flex;align-items:center;justify-content:center;white-space:nowrap}
.ng-seg-i.on{background:var(--main);color:var(--t1);box-shadow:var(--sh-card)}
.ng-pill{display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 8px;border-radius:999px;font-size:11px;font-weight:500;white-space:nowrap;flex:none;border:none}
.ng-pill.work{background:var(--accent-bg);color:var(--accent)}
.ng-pill.done{background:var(--green-bg);color:var(--green)}
.ng-pill.wait{background:var(--amber-bg);color:var(--amber)}
.ng-pill.fail{background:var(--red-bg);color:var(--red)}
.ng-pill.think{background:var(--purple-bg);color:var(--purple)}
.ng-pill.prev{background:var(--raise);color:var(--t2)}
.ng-dot{width:6px;height:6px;border-radius:50%;flex:none;background:currentColor}
.ng-badge{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 9px;border-radius:999px;background:var(--raise);border:none;font-size:11px;font-weight:500;color:var(--t2);white-space:nowrap;flex:none}
.ng-cnt{display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:var(--raise);border:none;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t2);flex:none}
.ng-meter{height:6px;width:100%;border-radius:999px;background:var(--sel);overflow:hidden}
.ng-meter-fill{height:100%;border-radius:999px;background:var(--accent)}
.ng-meter-fill.ok{background:var(--green)}
.ng-meter-fill.lim{background:var(--amber)}

/* GPU-only BotFace animations (transform & opacity only) */
.ng-halo{position:relative;border-radius:50%;display:grid;place-items:center;flex:none}
.ng-halo::before{content:"";position:absolute;inset:0;border-radius:50%;pointer-events:none;z-index:0}
.ng-halo.chief::before{background:rgba(245,158,11,.14)}
.ng-halo.build::before{background:rgba(37,99,235,.13)}
.ng-halo.review::before{background:rgba(5,150,105,.13)}
.ng-halo.research::before{background:rgba(124,58,237,.13)}
.ng-halo.wait::before{background:var(--amber-bg)}
.ng-halo.fail::before{background:var(--red-bg)}
.ng-halo.done::before{background:var(--green-bg)}
@keyframes ng-blink{0%,44%,48%,94%,100%{transform:scaleY(1)}46%{transform:scaleY(.12)}}
@keyframes ng-breathe{0%,100%{transform:scale(1);opacity:.85}50%{transform:scale(1.06);opacity:1}}
@keyframes ng-glance{0%,15%,85%,100%{transform:translateX(0)}30%,45%{transform:translateX(-1.6px)}60%,75%{transform:translateX(1.6px)}}
@keyframes ng-bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}
@keyframes ng-scan{0%,100%{transform:translateX(-2px);opacity:.65}50%{transform:translateX(2px);opacity:1}}
@keyframes ng-wait-ring{0%,100%{transform:scale(1);opacity:.78}50%{transform:scale(1.09);opacity:1}}
@keyframes ng-settle{0%,100%{transform:scale(1)}40%{transform:scale(1.06)}}
@keyframes ng-alert-op{0%,100%{opacity:1}50%{opacity:.55}}
@keyframes ng-flow-dot{0%{transform:translateX(-12px);opacity:0}25%,75%{opacity:1}100%{transform:translateX(12px);opacity:0}}
.ng-st-idle .ng-eyes{animation:ng-blink 4.5s ease-in-out infinite}
.ng-st-idle::before{animation:ng-breathe 4.5s ease-in-out infinite}
.ng-st-thinking .ng-eyes{animation:ng-glance 3.2s ease-in-out infinite}
.ng-st-thinking::before{animation:ng-breathe 3.2s ease-in-out infinite}
.ng-st-coding .ng-face{animation:ng-bob 2.0s ease-in-out infinite}
.ng-st-coding::before{animation:ng-breathe 2.0s ease-in-out infinite}
.ng-st-reviewing .ng-eyes{animation:ng-scan 2.4s ease-in-out infinite}
.ng-st-waiting::before{animation:ng-wait-ring 2.6s ease-in-out infinite}
.ng-st-done .ng-face{animation:ng-settle 2.4s ease-in-out infinite}
.ng-st-failed::before{animation:ng-alert-op 1.8s ease-in-out infinite}
.ng-flow-dot{animation:ng-flow-dot 1.8s linear infinite}

/* Frame 1: Tokens & Motion */
.ng-th-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.ng-th-card{background:var(--bg);color:var(--t1);border:1px solid var(--line);border-radius:14px;padding:15px;display:flex;flex-direction:column;gap:11px;min-width:0}
.ng-sw-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.ng-sw{border:1px solid var(--line);border-radius:9px;padding:7px 8px;display:flex;flex-direction:column;gap:2px;min-width:0}
.ng-sw b{font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t1)}
.ng-sw span{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ng-role-dots{display:flex;gap:6px;flex-wrap:wrap}
.ng-role-chip{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 9px;border-radius:999px;background:var(--main);border:none;font-size:11px;color:var(--t2)}
.ng-spec3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.ng-kv-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 0;border-top:1px solid var(--line);font-size:12px;color:var(--t2)}
.ng-kv-row:first-child{border-top:0}
.ng-kv-row b{color:var(--t1);font-weight:500}
.ng-curve-box{background:var(--bg);border:none;border-radius:10px;padding:10px;display:flex;flex-direction:column;gap:8px}

/* Frame 2: Components & BotFaces */
.ng-face-sheet{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px}
.ng-face-tile{background:var(--bg);border:none;border-radius:12px;padding:12px 8px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:7px;min-width:0}
.ng-face-tile b{font-size:12px;font-weight:600;color:var(--t1)}
.ng-face-tile small{font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t3)}
.ng-comp-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.ng-sel-trig{height:30px;padding:0 11px;border-radius:999px;background:var(--main);border:1px solid var(--line);display:flex;align-items:center;gap:7px;font-size:12px;color:var(--t1)}
.ng-pop{border-radius:14px;background:var(--popover);border:1px solid var(--line);box-shadow:var(--sh-pop);padding:5px;display:flex;flex-direction:column;gap:2px}
.ng-pop-i{height:28px;padding:0 9px;border-radius:9px;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--t2)}
.ng-pop-i.on{background:var(--sel);color:var(--t1);font-weight:500}
.ng-menu{border-radius:14px;background:var(--popover);border:1px solid var(--line);box-shadow:var(--sh-pop);padding:5px;display:flex;flex-direction:column;gap:2px}
.ng-menu-i{height:29px;padding:0 9px;border-radius:9px;display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t1)}
.ng-menu-i.hov{background:var(--hover)}
.ng-menu-i.dan{color:var(--red)}
.ng-menu-sep{height:1px;background:var(--line);margin:3px 6px}
.ng-kbd{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:10.5px;color:var(--t3)}
.ng-disc{border-top:1px solid var(--line);padding-top:6px}
.ng-disc:first-of-type{border-top:0;padding-top:0}
.ng-disc-hd{height:30px;padding:0 4px;display:flex;align-items:center;gap:7px;font-size:12px;font-weight:600;color:var(--t1)}
.ng-disc-body{padding:4px 0 2px;display:flex;flex-direction:column;gap:2px}
.ng-bot-row{height:32px;padding:0 8px;border-radius:9px;border:none;background:var(--bg);display:flex;align-items:center;gap:8px}
.ng-split-box{border:1px solid var(--line);border-radius:11px;background:var(--bg);overflow:hidden}
.ng-split-pane{padding:8px 10px;font-size:11.5px;color:var(--t2);display:flex;justify-content:space-between}
.ng-split-zone{height:5px;position:relative;display:flex;align-items:center;justify-content:center}
.ng-split-zone::before{content:"";position:absolute;left:0;right:0;height:1px;background:var(--line2)}
.ng-split-zone.act{background:var(--accent-bg)}
.ng-split-zone.act::before{height:2px;background:var(--accent)}
.ng-grab{width:32px;height:3px;border-radius:999px;background:var(--t4);position:relative;z-index:1}
.ng-split-zone.act .ng-grab{background:var(--accent)}
.ng-logo-strip{display:flex;flex-wrap:wrap;gap:6px}
.ng-logo-pill{height:26px;padding:0 10px;border-radius:999px;background:var(--bg);border:none;display:inline-flex;align-items:center;gap:5px;font-size:11px;color:var(--t2);white-space:nowrap}

/* Frame 3: Main Workspace */
.ng-tb{height:38px;padding:0 14px;background:var(--bg);border-bottom:1px solid var(--line);display:flex;align-items:center;gap:10px}
.ng-lights{display:flex;gap:7px;width:62px;flex:none}
.ng-lights i{width:11px;height:11px;border-radius:50%;display:block;background:var(--line2)}
.ng-lights i.r{background:#ff5f57}.ng-lights i.y{background:#febc2e}.ng-lights i.g{background:#28c840}
.ng-ws-grid{display:grid;grid-template-columns:244px minmax(0,1fr) 380px;min-height:660px}
.ng-side{background:var(--bg);border-right:1px solid var(--line);padding:10px;display:flex;flex-direction:column;gap:2px;min-width:0}
.ng-qjump{height:30px;padding:0 10px;border-radius:999px;background:var(--main);border:1px solid var(--line);display:flex;align-items:center;gap:7px;color:var(--t3);font-size:12px;margin-bottom:6px}
.ng-snav{height:28px;padding:0 9px;border-radius:8px;display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--t2)}
.ng-snav.on{background:var(--sel);color:var(--t1);font-weight:500}
.ng-sgrp{font-size:11px;font-weight:500;color:var(--t3);padding:10px 9px 4px;display:flex;align-items:center;justify-content:space-between}
.ng-thr{height:27px;padding:0 9px 0 18px;border-radius:8px;display:flex;align-items:center;gap:7px;font-size:12px;color:var(--t2);min-width:0}
.ng-thr.on{background:var(--sel);color:var(--t1);font-weight:500}
.ng-thr .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ng-center{background:var(--main);display:flex;flex-direction:column;min-width:0}
.ng-th-hdr{height:44px;padding:0 18px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px}
.ng-collab-strip{margin:12px 18px 0;padding:5px 8px;border-radius:999px;background:var(--bg);border:none;display:flex;align-items:center;gap:6px;flex-wrap:nowrap}
.ng-collab-node{display:inline-flex;align-items:center;gap:5px;height:26px;padding:0 9px 0 4px;border-radius:999px;background:transparent;border:none;font-size:11.5px;color:var(--t2);white-space:nowrap;flex:none}
.ng-collab-node.act{background:var(--accent-bg);color:var(--t1);font-weight:500}
.ng-collab-arc{display:inline-flex;align-items:center;color:var(--t4);font-size:11px}
.ng-thread-body{flex:1;padding:16px 20px;display:flex;flex-direction:column;gap:14px}
.ng-user-msg{align-self:flex-end;max-width:82%;background:var(--bg);border:none;border-radius:18px 18px 4px 18px;padding:10px 14px;font-size:12.5px;color:var(--t1)}
.ng-code-card{border:1px solid var(--line);border-radius:14px;background:var(--bg);overflow:hidden}
.ng-code-hd{height:29px;padding:0 12px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t3)}
.ng-code-pre{padding:10px 12px;font-family:var(--mono);font-variant-ligatures:none;font-size:11px;line-height:1.55;color:var(--t2);white-space:pre;overflow:hidden}
.ng-ask-card{border:none;background:var(--amber-bg);border-radius:14px;padding:11px 14px;display:flex;align-items:center;justify-content:space-between;gap:10px}
.ng-comp{margin:2px 18px 16px;border:1px solid var(--line);border-radius:20px;background:var(--main);box-shadow:var(--sh-pop);padding:12px 14px;display:flex;flex-direction:column;gap:10px}
.ng-insp{background:var(--bg);border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0}
.ng-insp-tabs{height:44px;padding:0 12px;border-bottom:1px solid var(--line);background:var(--bg);display:flex;align-items:center;gap:4px}
.ng-rtab{height:28px;padding:0 10px;border-radius:999px;display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--t3)}
.ng-rtab.on{background:var(--main);color:var(--t1);font-weight:500;box-shadow:var(--sh-card)}
.ng-insp-float{background:var(--main);border:1px solid var(--line);border-radius:14px;box-shadow:var(--sh-pop);padding:13px;display:flex;flex-direction:column;gap:11px}
.ng-trace-row{height:30px;padding:0 2px;border-top:1px solid var(--line);display:flex;align-items:center;gap:8px}
.ng-trace-row:first-child{border-top:0}
.ng-win-bar{height:40px;padding:0 14px;background:var(--bg);border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;font-size:11.5px;color:var(--t2)}

/* Frame 4: Living Crew Hub */
.ng-crew4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.ng-crew-card{background:var(--main);border:1px solid var(--line);border-radius:14px;padding:15px;display:flex;flex-direction:column;gap:10px;min-width:0}
.ng-crew-clamp{margin:0;font-size:11.5px;line-height:1.48;color:var(--t2);min-height:34px}
.ng-crew-foot{margin-top:auto;padding-top:10px;border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:6px}
.ng-handoff-rail{background:var(--main);border:1px solid var(--line);border-radius:14px;padding:14px 16px;display:flex;flex-direction:column;gap:10px}
.ng-rail-flow{display:grid;grid-template-columns:minmax(0,1fr) 44px minmax(0,1fr) 44px minmax(0,1fr) 44px minmax(0,1fr);align-items:center;gap:4px}
.ng-rail-step{background:var(--bg);border:none;border-radius:12px;padding:9px 11px;display:flex;align-items:center;gap:8px;min-width:0}
.ng-rail-step.act{background:var(--accent-bg)}
.ng-rail-arrow{display:flex;flex-direction:column;align-items:center;gap:2px;color:var(--t3)}
.ng-hub-split{display:grid;grid-template-columns:1.1fr 1fr;gap:14px;align-items:stretch}
.ng-peek-card{background:var(--main);border:1px solid var(--line);border-radius:14px;padding:15px;display:flex;flex-direction:column;gap:11px;box-shadow:var(--sh-pop);min-width:0}

/* Frame 5: Native GPU Workbench */
.ng-wb-grid{display:grid;grid-template-columns:244px minmax(0,1fr);min-height:540px}
.ng-tree{padding:8px;display:flex;flex-direction:column;gap:2px}
.ng-tree-row{height:25px;padding-right:8px;border-radius:7px;display:flex;align-items:center;gap:6px;font-size:12px;color:var(--t2);white-space:nowrap}
.ng-tree-row.on{background:var(--sel);color:var(--t1);font-weight:500}
.ng-diff-row{display:grid;grid-template-columns:42px 18px minmax(0,1fr);font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;line-height:1.62;padding:0 12px 0 0}
.ng-diff-row.add{background:var(--green-bg);color:var(--t1)}
.ng-diff-row.del{background:var(--red-bg);color:var(--red)}
.ng-diff-ln{text-align:right;padding-right:10px;color:var(--t3);user-select:none}
.ng-term-out{background:var(--main);padding:13px 16px;font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;line-height:1.65;color:var(--t2);display:flex;flex-direction:column;gap:3px;flex:1}
.ng-term-tab{height:26px;padding:0 10px;border-radius:999px;background:var(--main);border:1px solid var(--line);display:inline-flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t1);font-weight:500}

/* Frame 6: Tray Popover */
.ng-tray-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;align-items:start}
.ng-os-col{background:var(--main);border:1px solid var(--line);border-radius:14px;padding:15px;display:flex;flex-direction:column;gap:12px;align-items:center}
.ng-os-bar{width:100%;height:28px;padding:0 12px;border-radius:10px;background:var(--bg);border:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;font-size:11.5px;color:var(--t2)}
.ng-tray{width:336px;border-radius:14px;background:var(--popover);border:1px solid var(--line);box-shadow:var(--sh-sheet);overflow:hidden;display:flex;flex-direction:column}
.ng-tray-hd{padding:11px 12px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between}
.ng-tray-sec{padding:8px 10px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:3px}
.ng-tray-row{height:28px;padding:0 8px;border-radius:8px;display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t1)}
.ng-tray-row.hov{background:var(--hover)}
.ng-tray-mitem{height:28px;padding:0 8px;border-radius:8px;display:flex;align-items:center;justify-content:space-between;font-size:12px;color:var(--t1)}
.ng-tray-mitem.on{background:var(--sel)}

/* Frame 7: Secondary & Mobile */
.ng-sec-mob{display:grid;grid-template-columns:minmax(0,1fr) 390px;gap:20px;align-items:start}
.ng-sec-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.ng-th-thumbs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.ng-th-thumb{border-radius:10px;border:1px solid var(--line);padding:6px;display:flex;flex-direction:column;gap:5px;min-width:0}
.ng-th-thumb.on{box-shadow:0 0 0 1.5px var(--t1)}
.ng-th-mini{height:34px;border-radius:6px;display:grid;grid-template-columns:18px 1fr;overflow:hidden;border:1px solid rgba(128,128,128,.18)}
.phone{width:390px;border-radius:36px;border:1px solid var(--line);background:var(--bg);color:var(--t1);font-family:var(--sans);overflow:hidden;box-shadow:var(--sh-sheet);display:flex;flex-direction:column}
.phone-top{height:38px;padding:0 20px;display:flex;align-items:center;justify-content:space-between;font-size:12px;font-weight:600}
.phone-body{padding:10px 14px 12px;display:flex;flex-direction:column;gap:10px;background:var(--main);flex:1}
.phone-tabbar{height:58px;border-top:1px solid var(--line);background:var(--bg);display:grid;grid-template-columns:repeat(4,1fr);align-items:center;padding:4px 8px 8px}
.phone-tab{display:flex;flex-direction:column;align-items:center;gap:3px;font-size:10.5px;color:var(--t3)}
.phone-tab.on{color:var(--t1);font-weight:500}

@media (prefers-reduced-motion:reduce){
  .ng-st-idle .ng-eyes,.ng-st-idle::before,.ng-st-thinking .ng-eyes,.ng-st-thinking::before,
  .ng-st-coding .ng-face,.ng-st-coding::before,.ng-st-reviewing .ng-eyes,.ng-st-waiting::before,
  .ng-st-done .ng-face,.ng-st-failed::before,.ng-flow-dot{animation:none!important;transition:none!important}
}
"""


def build_frame_1_tokens(tokens):
    th_cards = []
    for key, label in (("light", "Light"), ("dark", "Dark"), ("dim", "Dim")):
        th = tokens["themes"][key]
        s = th["surfaces"]
        b = th["borders"]
        sem = th["semantic"]
        r = th["roles"]
        th_cards.append(
            f'<div class="ng-th-card" data-th="{key}">'
            f'<div class="ng-card-hd"><b>{label}</b><span class="ng-kicker">bg {s["bg"]}</span></div>'
            '<div class="ng-sw-row">'
            f'<div class="ng-sw" style="background:{s["bg"]}"><b>bg</b><span>{s["bg"]}</span></div>'
            f'<div class="ng-sw" style="background:{s["main"]}"><b>main</b><span>{s["main"]}</span></div>'
            f'<div class="ng-sw" style="background:{s["raise"]}"><b>raise</b><span>surface</span></div>'
            f'<div class="ng-sw" style="background:{s["popover"]}"><b>popover</b><span>blur</span></div>'
            f'<div class="ng-sw" style="background:{s["sel"]}"><b>sel</b><span>active</span></div>'
            f'<div class="ng-sw" style="background:{s["main"]};border-color:{b["line2"]}"><b>line</b><span>hairline</span></div>'
            '</div>'
            '<div style="display:flex;gap:5px;flex-wrap:wrap">'
            f'<span class="ng-pill" style="background:{sem["accentBg"]};color:{sem["accent"]}">Accent</span>'
            f'<span class="ng-pill" style="background:{sem["greenBg"]};color:{sem["green"]}">Done</span>'
            f'<span class="ng-pill" style="background:{sem["amberBg"]};color:{sem["amber"]}">Waiting</span>'
            f'<span class="ng-pill" style="background:{sem["redBg"]};color:{sem["red"]}">Failed</span>'
            '</div>'
            '<div class="ng-role-dots">'
            f'<span class="ng-role-chip"><i class="ng-dot" style="background:{r["chief"]}"></i>Chief</span>'
            f'<span class="ng-role-chip"><i class="ng-dot" style="background:{r["builder"]}"></i>Builder</span>'
            f'<span class="ng-role-chip"><i class="ng-dot" style="background:{r["reviewer"]}"></i>Reviewer</span>'
            f'<span class="ng-role-chip"><i class="ng-dot" style="background:{r["researcher"]}"></i>Researcher</span>'
            '</div>'
            '</div>'
        )

    typo_card = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Typography Ramp</b><span class="ng-kicker">Geist + JetBrains Mono</span></div>'
        '<div style="display:flex;flex-direction:column;gap:6px">'
        '<div style="font-size:20px;font-weight:600;letter-spacing:-.02em;color:var(--t1)">20px Display &middot; Heading</div>'
        '<div style="font-size:15px;font-weight:600;color:var(--t1)">15px Section &middot; Sheet Title</div>'
        '<div style="font-size:13px;color:var(--t2)">13px Body &middot; Thread prose and calm controls</div>'
        '<div style="font-size:11.5px;color:var(--t3)">11.5px Meta &middot; Timestamps, captions, status pills</div>'
        '</div>'
        '<div class="ng-curve-box">'
        '<span class="ng-kicker">monoLigatures: false (font-variant-ligatures: none)</span>'
        '<code style="font-size:12px;color:var(--t1)">fn sync(a: &amp;str) -&gt; bool { a !== "" =&gt; true }</code>'
        '</div>'
        '</div>'
    )

    plat = tokens["platform"]
    lay = tokens["layout"]
    pill_style = tokens["meta"]["pillStyle"]
    icon_stroke = tokens["meta"]["iconContract"]["strokeWidthPx"]
    shell_card = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>OS Shell Hooks &amp; Craft Contract</b><span class="ng-kicker">macOS vs Windows</span></div>'
        '<div>'
        f'<div class="ng-kv-row"><span>Titlebar &amp; Inset</span><b>{plat["macos"]["titlebarHeight"]}px / {plat["macos"]["trafficLightsInset"]}px mac &middot; {plat["windows"]["titlebarHeight"]}px Win</b></div>'
        f'<div class="ng-kv-row"><span>OS Backdrop</span><b>{plat["macos"]["vibrancy"]} &middot; {plat["windows"]["backdrop"]}</b></div>'
        f'<div class="ng-kv-row"><span>pillStyle</span><b class="mono">{pill_style}</b></div>'
        f'<div class="ng-kv-row"><span>Floating Radii</span><b>composer {lay["composerRadius"]}px &middot; menu {lay["menuRadius"]}px</b></div>'
        f'<div class="ng-kv-row"><span>Icon Contract</span><b>{icon_stroke}px crisp stroke &middot; 999px action pills</b></div>'
        f'<div class="ng-kv-row"><span>Pane Widths</span><b>{lay["paneSizes"]["sidebarWidth"]} / {lay["paneSizes"]["inspectorWidth"]} / {lay["paneSizes"]["trayWidth"]} / {lay["paneSizes"]["mobileMaxWidth"]}px</b></div>'
        '</div>'
        '</div>'
    )

    mot = tokens["motion"]
    sp = mot["springs"]
    rm = mot["reduceMotion"]
    motion_card = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>120fps Spring Motion Curves</b><span class="ng-kicker">8.3ms frame budget</span></div>'
        '<div class="ng-curve-box">'
        '<svg viewBox="0 0 260 72" width="100%" height="72" aria-label="Spring response curves">'
        '<line x1="8" y1="60" x2="252" y2="60" stroke="var(--line2)" stroke-width="1"/>'
        '<line x1="8" y1="16" x2="252" y2="16" stroke="var(--line)" stroke-dasharray="3 3" stroke-width="1"/>'
        '<path d="M8 60 C 32 60, 42 10, 72 15 C 94 18, 118 16, 252 16" fill="none" stroke="var(--accent)" stroke-width="2"/>'
        '<path d="M8 60 C 44 60, 68 13, 108 16 C 142 17, 170 16, 252 16" fill="none" stroke="var(--green)" stroke-width="2"/>'
        '<path d="M8 60 C 52 60, 74 4, 112 18 C 138 22, 175 16, 252 16" fill="none" stroke="var(--role-chief)" stroke-width="2"/>'
        '</svg>'
        '</div>'
        '<div>'
        f'<div class="ng-kv-row"><span>snappy (controls, menus)</span><b>k={sp["snappy"]["stiffness"]} d={sp["snappy"]["damping"]}</b></div>'
        f'<div class="ng-kv-row"><span>drawer (inspector, sheets)</span><b>k={sp["drawer"]["stiffness"]} d={sp["drawer"]["damping"]}</b></div>'
        f'<div class="ng-kv-row"><span>handoff (crew strip)</span><b>k={sp["handoff"]["stiffness"]} d={sp["handoff"]["damping"]}</b></div>'
        f'<div class="ng-kv-row"><span>Reduce Motion</span><b>{rm["durationMs"]}ms {rm["easing"]} (no translate)</b></div>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="ng-tokens-motion">'
        '<h2>1. Tokens, Typography, OS Shell Hooks &amp; 120fps Motion <span class="sbb-label">native-tokens.json</span></h2>'
        '<p>Single source of truth driving <code>orbyn-native-theme</code> (GPUI Metal/DX12), Web/PWA, iOS SwiftUI, '
        'and Android Compose across Light, Dark, and Dim themes with unligatured <code>JetBrains Mono</code> and '
        '120fps spring physics.</p>'
        '<div class="stage"><div class="app ng-pad">'
        '<div class="ng-th-grid">' + "".join(th_cards) + '</div>'
        '<div class="ng-spec3">' + typo_card + shell_card + motion_card + '</div>'
        '</div></div>'
        '</section>'
    )


def build_frame_2_components():
    states = [
        ("idle", "chief", "Idle", "idle", "prev", "blink-breathe"),
        ("thinking", "research", "Thinking", "thinking", "think", "orbital-glance"),
        ("coding", "build", "Coding", "coding", "work", "rhythmic-pulse"),
        ("reviewing", "review", "Reviewing", "reviewing", "done", "scan-sweep"),
        ("waiting", "build", "Waiting", "waiting", "wait", "amber-breathe"),
        ("done", "review", "Done", "done", "done", "spring-settle"),
        ("failed", "build", "Failed", "failed", "fail", "calm-alert"),
    ]
    tiles = []
    for st, role, label, halo_cls, pill_cls, anim_name in states:
        extra_halo = st if st in ("waiting", "done", "failed") else role
        halo_map = {"waiting": "wait", "done": "done", "failed": "fail"}.get(extra_halo, role)
        tiles.append(
            '<div class="ng-face-tile">'
            f'<div class="ng-halo {halo_map} ng-st-{st}" style="width:52px;height:52px">{bot_face(role, 36)}</div>'
            f'<span class="ng-pill {pill_cls}"><i class="ng-dot" aria-hidden="true"></i>{label}</span>'
            f'<b>{anim_name}</b>'
            '<small>transform, opacity</small>'
            '</div>'
        )

    bot_sheet = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Animated 7-State Vector BotFace Expression Sheet</b>'
        '<span class="ng-kicker">GPU-only (transform + opacity) &middot; 120fps</span></div>'
        '<div class="ng-face-sheet">' + "".join(tiles) + '</div>'
        '</div>'
    )

    c1 = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>NativeSelect &amp; Model Popover</b><span class="ng-kicker">r=14 &middot; shadow</span></div>'
        '<div class="ng-sel-trig">' + provider_logo("claude") + '<span>Claude &middot; Opus 4.6</span>'
        '<span style="margin-left:auto;color:var(--t3)">' + icon("down") + '</span></div>'
        '<div class="ng-pop" role="listbox" aria-label="Model picker">'
        '<div class="ng-pop-i on">' + provider_logo("claude") + '<span>Claude &middot; Opus 4.6</span>'
        '<span class="ng-kicker" style="margin-left:auto">Default</span>' + icon("check2") + '</div>'
        '<div class="ng-pop-i">' + provider_logo("codex") + '<span>Codex &middot; GPT-5.2</span>'
        '<span class="ng-kicker" style="margin-left:auto">High</span></div>'
        '<div class="ng-pop-i">' + provider_logo("deepseek") + '<span>DeepSeek &middot; Reasoner</span>'
        '<span class="ng-kicker" style="margin-left:auto">API</span></div>'
        '</div>'
        '</div>'
    )

    c_menu = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Native Context Menu</b><span class="ng-kicker">r=14 &middot; 1px icons</span></div>'
        '<div class="ng-menu" role="menu" aria-label="Thread context menu">'
        '<div class="ng-menu-i hov">' + icon("edit") + '<span>Rename</span><kbd class="ng-kbd">R</kbd></div>'
        '<div class="ng-menu-i">' + icon("pin") + '<span>Pin to sidebar</span><kbd class="ng-kbd">P</kbd></div>'
        '<div class="ng-menu-sep"></div>'
        '<div class="ng-menu-i">' + icon("archive") + '<span>Archive thread</span><kbd class="ng-kbd">A</kbd></div>'
        '<div class="ng-menu-i dan">' + icon("trash") + '<span>Delete thread</span></div>'
        '</div>'
        '</div>'
    )

    c2 = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>DisclosureRow</b><span class="ng-kicker">Unboxed hairlines</span></div>'
        '<div class="ng-disc"><div class="ng-disc-hd">' + icon("right") + '<span>Linked work</span>'
        '<span class="ng-cnt">1</span><span class="ng-kicker" style="margin-left:auto">PR #3390</span></div></div>'
        '<div class="ng-disc"><div class="ng-disc-hd open">' + icon("down") + '<span>Bots</span>'
        '<span class="ng-cnt">2</span><span class="ng-kicker" style="margin-left:auto">Click to peek</span></div>'
        '<div class="ng-disc-body">'
        '<div class="ng-bot-row">' + bot_face("build", 18) + '<b style="font-size:12px">Builder</b>'
        '<span class="ng-kicker">Codex</span><span class="ng-pill work" style="margin-left:auto"><i class="ng-dot"></i>Coding</span></div>'
        '<div class="ng-bot-row">' + bot_face("review", 18) + '<b style="font-size:12px">Reviewer</b>'
        '<span class="ng-kicker">DeepSeek</span><span class="ng-pill done" style="margin-left:auto">Done</span></div>'
        '</div></div>'
        '</div>'
    )

    c3 = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Hairline Action Pills &amp; Segmented</b><span class="ng-kicker">r=999px</span></div>'
        '<div style="display:flex;gap:6px;flex-wrap:wrap">'
        '<span class="ng-btn pri sm">Approve</span>'
        '<span class="ng-btn sec sm">Edit</span>'
        '<span class="ng-btn sec sm">Peek</span>'
        '<span class="ng-btn gho hov sm">Review</span>'
        '<span class="ng-btn dan sm">Delete</span>'
        '</div>'
        '<div style="display:flex;align-items:center;justify-content:space-between;padding-top:8px;border-top:1px solid var(--line)">'
        '<span class="ng-kicker">Composer Mode</span>'
        '<div class="ng-seg"><span class="ng-seg-i on">Team</span><span class="ng-seg-i">Solo</span></div>'
        '</div>'
        '<div style="display:flex;align-items:center;justify-content:space-between">'
        '<span class="ng-kicker">Terminal Mode</span>'
        '<div class="ng-seg"><span class="ng-seg-i">Suggest</span><span class="ng-seg-i on">Shell</span><span class="ng-seg-i">Engine</span></div>'
        '</div>'
        '</div>'
    )

    c4 = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Borderless StatusPills &amp; Meter</b><span class="ng-kicker">Zero borders</span></div>'
        '<div style="display:flex;gap:5px;flex-wrap:wrap">'
        '<span class="ng-pill work"><i class="ng-dot"></i>Working</span>'
        '<span class="ng-pill done">' + icon("check2") + 'Done</span>'
        '<span class="ng-pill wait"><i class="ng-dot"></i>Waiting</span>'
        '<span class="ng-pill fail">Failed</span>'
        '<span class="ng-pill prev">Preview</span>'
        '</div>'
        '<div style="background:var(--bg);border-radius:10px;padding:10px 11px;display:flex;flex-direction:column;gap:7px">'
        '<div style="display:flex;justify-content:space-between;font-size:11.5px"><span>Weekly plan usage</span><b>74%</b></div>'
        '<div class="ng-meter"><div class="ng-meter-fill" style="width:74%"></div></div>'
        '<div style="display:flex;justify-content:space-between;font-size:11.5px"><span>Session limit</span><b>100%</b></div>'
        '<div class="ng-meter"><div class="ng-meter-fill lim" style="width:100%"></div></div>'
        '</div>'
        '</div>'
    )

    c5 = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>PaneSplitter</b><span class="ng-kicker">5px hit zone</span></div>'
        '<div class="ng-split-box">'
        '<div class="ng-split-pane"><span>Idle hairline</span><span class="ng-kicker">1px --line2</span></div>'
        '<div class="ng-split-zone"><span class="ng-grab"></span></div>'
        '<div class="ng-split-pane"><span>Lower pane</span><span class="ng-kicker">32x3px pill</span></div>'
        '</div>'
        '<div class="ng-split-box">'
        '<div class="ng-split-pane"><span>Active drag / focus</span><span class="ng-kicker">2px accent</span></div>'
        '<div class="ng-split-zone act"><span class="ng-grab"></span></div>'
        '<div class="ng-split-pane"><span>120fps reflow</span><span class="ng-kicker">Up / Down keys</span></div>'
        '</div>'
        '</div>'
    )

    logos = [
        ("claude", "Claude"), ("codex", "Codex"), ("gemini", "Gemini"), ("cursor", "Cursor"), ("opencode", "OpenCode"),
        ("ollama", "Ollama"), ("aider", "Aider"), ("kimi", "Kimi"), ("deepseek", "DeepSeek"), ("custom", "Custom"),
    ]
    logo_html = "".join(f'<div class="ng-logo-pill">{provider_logo(s, 13)}<span>{n}</span></div>' for s, n in logos)
    c6 = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>CommandPalette &amp; 10 ProviderLogos</b><span class="ng-kicker">&#8984;K / Ctrl+K &middot; All 10 providers</span></div>'
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">'
        '<div class="ng-qjump" style="margin-bottom:0;min-width:260px">' + icon("search") + '<span>Jump to thread, file, or bot...</span>'
        '<kbd style="margin-left:auto;font-size:10.5px">&#8984;K</kbd></div>'
        '<div class="ng-logo-strip" style="flex:1">' + logo_html + '</div>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="ng-components-botfaces">'
        '<h2>2. orbyn-native-ui Component Kit &amp; Animated BotFace Sheet <span class="sbb-label">10 ProviderLogos + 7 States</span></h2>'
        '<p>Unified native primitives shared across GPUI, Web/PWA, iOS, and Android: borderless soft status pills, '
        'rounded-full hairline action pills, <code>14px</code> floating context menus with <code>1px</code> stroke icons, '
        'and the GPU-composited 7-state <code>BotFace</code> sheet.</p>'
        '<div class="stage"><div class="app ng-pad">'
        + bot_sheet +
        '<div class="ng-comp-grid">' + c1 + c_menu + c2 + c3 + c4 + c5 + '</div>'
        + c6 +
        '</div></div>'
        '</section>'
    )


def build_frame_3_workspace():
    titlebar = (
        '<div class="ng-tb">'
        '<div class="ng-lights" aria-hidden="true"><i class="r"></i><i class="y"></i><i class="g"></i></div>'
        '<span class="ng-ibtn on">' + icon("sidebar") + '</span>'
        '<span class="ng-ibtn">' + icon("left") + '</span>'
        '<span class="ng-ibtn" style="opacity:.45">' + icon("right") + '</span>'
        '<div style="display:flex;align-items:center;gap:6px;margin-left:6px;font-size:12.5px">'
        '<b style="font-weight:600;color:var(--t1)">orbyn-engineering</b>'
        '<span style="color:var(--t4)">/</span>'
        '<span class="ng-badge">' + icon("branch") + '<span class="mono">feat/gpui-shell</span></span>'
        '</div>'
        '<div style="margin-left:auto;display:flex;align-items:center;gap:8px">'
        '<span class="ng-pill done"><i class="ng-dot"></i>Metal 120fps</span>'
        '<span class="ng-ibtn">' + icon("term") + '</span>'
        '<span class="ng-ibtn on">' + icon("panel") + '</span>'
        '</div>'
        '</div>'
    )

    sidebar = (
        '<aside class="ng-side">'
        '<div style="display:flex;gap:6px;align-items:center;margin-bottom:6px">'
        '<div class="ng-qjump" style="flex:1;margin-bottom:0">' + icon("search") + '<span>Quick jump</span><kbd style="margin-left:auto;font-size:10px">&#8984;K</kbd></div>'
        '<span class="ng-ibtn on" aria-label="New thread">' + icon("plus") + '</span>'
        '</div>'
        '<div class="ng-snav on">' + icon("users") + '<span>Crew</span><span class="ng-cnt" style="margin-left:auto">2</span></div>'
        '<div class="ng-snav">' + icon("pr") + '<span>Pull requests</span><span class="ng-kicker" style="margin-left:auto">3</span></div>'
        '<div class="ng-snav">' + icon("hash") + '<span>Issues</span></div>'
        '<div class="ng-snav">' + icon("layers") + '<span>Workspace</span></div>'
        '<div class="ng-sgrp"><span>Projects</span>' + icon("plus") + '</div>'
        '<div class="ng-snav" style="font-weight:500;color:var(--t1)">' + icon("down") + '<span>orbyn-engineering</span></div>'
        '<div class="ng-thr on"><span class="ng-dot" style="color:var(--accent)"></span><span class="nm">GPUI titlebar &amp; vibrancy</span><span class="ng-kicker">now</span></div>'
        '<div class="ng-thr"><span class="ng-dot" style="color:var(--amber)"></span><span class="nm">Crew handoff strip</span><span class="ng-kicker" style="color:var(--amber)">needs you</span></div>'
        '<div class="ng-thr"><span class="ng-dot" style="color:var(--green)"></span><span class="nm">Terminal PTY resize</span><span class="ng-kicker">18m</span></div>'
        '<div class="ng-snav">' + icon("right") + '<span>orbyn-contracts</span><span class="ng-kicker" style="margin-left:auto">2h</span></div>'
        '<div style="margin-top:auto;padding-top:8px;border-top:1px solid var(--line);display:flex;flex-direction:column;gap:2px">'
        '<div class="ng-snav">' + icon("cpu") + '<span>Engines</span><span class="ng-cnt" style="margin-left:auto">4</span></div>'
        '<div class="ng-snav">' + icon("gear") + '<span>Settings</span><span class="ng-kicker" style="margin-left:auto">&#8984;,</span></div>'
        '</div>'
        '</aside>'
    )

    center = (
        '<main class="ng-center">'
        '<div class="ng-th-hdr">'
        '<b style="font-size:13.5px;font-weight:600;color:var(--t1)">GPUI titlebar &amp; vibrancy</b>'
        '<span class="ng-badge">' + provider_logo("claude", 12) + 'Chief of Staff</span>'
        '<span class="ng-btn sec sm" style="margin-left:auto">Plan &middot; 60%</span>'
        '<span class="ng-btn sec sm">' + icon("diff") + 'Changes (3)</span>'
        '</div>'
        '<div class="ng-collab-strip" aria-label="Living Team Collaboration Strip">'
        '<div class="ng-collab-node"><div class="ng-halo chief" style="width:20px;height:20px">' + bot_face("chief", 16) + '</div>'
        '<span>Chief</span><span class="ng-kicker">0:14</span></div>'
        '<span class="ng-collab-arc">&rarr;</span>'
        '<div class="ng-collab-node act"><div class="ng-halo build ng-st-coding" style="width:20px;height:20px">' + bot_face("build", 16) + '</div>'
        '<span>Builder</span><span class="ng-kicker" style="color:var(--accent)">1:42</span></div>'
        '<span class="ng-collab-arc">&rarr;</span>'
        '<div class="ng-collab-node"><div class="ng-halo review" style="width:20px;height:20px">' + bot_face("review", 16) + '</div>'
        '<span>Reviewer</span><span class="ng-kicker">Next</span></div>'
        '<span class="ng-pill wait" style="margin-left:auto"><i class="ng-dot"></i>Needs you (1)</span>'
        '</div>'
        '<div class="ng-thread-body">'
        '<div class="ng-user-msg">Wire the GPUI titlebar vibrancy on macOS and Mica backdrop on Windows, then verify focus rings.</div>'
        '<div style="font-size:12.5px;color:var(--t2);line-height:1.58">'
        'Chief of Staff assigned the OS shell bridge to <b style="color:var(--t1)">Builder</b>. Updated '
        '<code style="font-size:11.5px;background:var(--raise);padding:1px 5px;border-radius:4px">orbyn-native-platform/src/macos.rs</code> '
        'and matched Windows Mica caption metrics.'
        '</div>'
        '<div style="display:flex;gap:6px;flex-wrap:wrap">'
        '<span class="ng-badge">' + icon("doc") + '<span class="mono">macos.rs:42</span></span>'
        '<span class="ng-badge">' + icon("doc") + '<span class="mono">windows.rs:88</span></span>'
        '<span class="ng-badge">' + icon("doc") + '<span class="mono">theme.rs:19</span></span>'
        '</div>'
        '<div class="ng-code-card">'
        '<div class="ng-code-hd"><span>desktop/orbyn-native/crates/orbyn-native-platform/src/macos.rs</span><span>Rust</span></div>'
        '<div class="ng-code-pre">pub fn configure_window(win: &amp;mut WindowHandle) {\n'
        '    win.set_titlebar(Titlebar::Unified {\n'
        '        height: 38.0, lights_inset: 76.0,\n'
        '    });\n'
        '    win.set_vibrancy(Vibrancy::SidebarMaterial);\n'
        '}</div>'
        '</div>'
        '<div class="ng-ask-card">'
        '<div style="display:flex;align-items:center;gap:9px;min-width:0">'
        '<div class="ng-halo wait ng-st-waiting" style="width:28px;height:28px">' + bot_face("build", 20) + '</div>'
        '<div style="min-width:0"><div style="font-size:12px;font-weight:600;color:var(--amber)">Needs you &middot; Builder</div>'
        '<div style="font-size:12px;color:var(--t1)">Run <code style="font-size:11px">cargo check -p orbyn-native-platform</code>?</div></div>'
        '</div>'
        '<div style="display:flex;gap:6px;flex:none">'
        '<span class="ng-btn sec sm">Deny</span><span class="ng-btn pri sm">Allow once</span>'
        '</div>'
        '</div>'
        '</div>'
        '<div class="ng-comp">'
        '<div style="display:flex;align-items:center;gap:6px">'
        '<span style="font-size:12.5px;color:var(--t3)">Ask Chief of Staff or @Builder...</span>'
        '<span class="ng-badge" style="margin-left:auto">' + icon("doc") + '<span class="mono">macos.rs</span></span>'
        '</div>'
        '<div style="display:flex;align-items:center;gap:6px">'
        '<div class="ng-seg" style="height:24px"><span class="ng-seg-i on" style="height:18px;font-size:11px">Team</span>'
        '<span class="ng-seg-i" style="height:18px;font-size:11px">Solo</span></div>'
        '<span class="ng-badge">' + provider_logo("claude", 12) + 'Opus 4.6 ' + icon("down") + '</span>'
        '<span class="ng-badge">' + icon("sparkle") + 'High</span>'
        '<span class="ng-badge">' + icon("shield") + 'Supervised</span>'
        '<span class="ng-ibtn" style="margin-left:auto;background:var(--btn);color:var(--btnt)">' + icon("up") + '</span>'
        '</div>'
        '</div>'
        '</main>'
    )

    inspector = (
        '<aside class="ng-insp">'
        '<div class="ng-insp-tabs">'
        '<div class="ng-rtab on">' + bot_face("build", 15) + '<span>Builder</span>' + icon("x") + '</div>'
        '<div class="ng-rtab">' + icon("diff") + '<span>Changes</span><span class="ng-cnt">3</span></div>'
        '<div class="ng-rtab">' + icon("layers") + '<span>Plan</span></div>'
        '<span class="ng-ibtn" style="margin-left:auto">' + icon("plus") + '</span>'
        '</div>'
        '<div style="padding:14px;display:flex;flex-direction:column;gap:12px">'
        '<div class="ng-insp-float">'
        '<div style="display:flex;align-items:center;justify-content:space-between">'
        '<div style="display:flex;align-items:center;gap:8px">'
        '<div class="ng-halo build ng-st-coding" style="width:30px;height:30px">' + bot_face("build", 22) + '</div>'
        '<div><b style="font-size:12.5px;display:block">Builder</b>'
        '<span class="ng-kicker">Codex &middot; GPT-5.2</span></div></div>'
        '<span class="ng-pill work"><i class="ng-dot"></i>Coding &middot; 1:42</span>'
        '</div>'
        '<div class="ng-disc"><div class="ng-disc-hd">' + icon("down") + '<span>Live Tool Trace</span>'
        '<span class="ng-cnt">3</span></div>'
        '<div class="ng-disc-body">'
        '<div class="ng-trace-row">' + icon("check2") + '<span class="mono" style="font-size:11px">read platform/mod.rs</span><span class="ng-kicker" style="margin-left:auto">0.1s</span></div>'
        '<div class="ng-trace-row">' + icon("check2") + '<span class="mono" style="font-size:11px">edit macos.rs (+48 -12)</span><span class="ng-kicker" style="margin-left:auto">0.4s</span></div>'
        '<div class="ng-trace-row"><span class="ng-dot" style="color:var(--amber)"></span><span class="mono" style="font-size:11px">cargo check (awaiting)</span><span class="ng-kicker" style="margin-left:auto;color:var(--amber)">waiting</span></div>'
        '</div></div>'
        '</div>'
        '<div class="ng-code-card" style="background:var(--main)">'
        '<div class="ng-code-hd"><span>windows.rs diff preview</span><span>+19 -4</span></div>'
        '<div class="ng-diff-row"><span class="ng-diff-ln">86</span><span> </span><span>DwmSetWindowAttribute(hwnd,</span></div>'
        '<div class="ng-diff-row add"><span class="ng-diff-ln">87</span><span>+</span><span>  DWMWA_SYSTEMBACKDROP_TYPE,</span></div>'
        '<div class="ng-diff-row add"><span class="ng-diff-ln">88</span><span>+</span><span>  &amp;DWMSBT_MAINWINDOW,</span></div>'
        '<div class="ng-diff-row"><span class="ng-diff-ln">89</span><span> </span><span>);</span></div>'
        '</div>'
        '</div>'
        '</aside>'
    )

    win_callout = (
        '<div class="ng-win-bar">'
        '<span><b>Windows Win32 / DirectX 12 Parity:</b> Same interior with 40px Mica titlebar, 138px native caption buttons, and Ctrl shortcuts.</span>'
        '<span class="ng-kicker">Snap Layouts + Mica enabled</span>'
        '</div>'
    )

    return (
        '<section id="ng-main-workspace">'
        '<h2>3. Main Workspace (macOS Vibrancy &amp; Windows Mica Parity) <span class="sbb-label">Unified Shell</span></h2>'
        '<p>True native GPUI desktop shell featuring the collapsible 244px vibrancy sidebar, pinned Living Team '
        'Collaboration Strip, streaming Thread Canvas with clickable <code>path:line</code> pills and inline approvals, '
        'Multi-Provider Composer, and 380px Right Inspector.</p>'
        '<div class="stage"><div class="app">'
        + titlebar +
        '<div class="ng-ws-grid">' + sidebar + center + inspector + '</div>'
        + win_callout +
        '</div></div>'
        '</section>'
    )


def build_frame_4_crew_hub():
    crew_cards_data = [
        ("chief", "Chief of Staff", "Coordinator &middot; Auto-plan", "done", "Ready", "claude", "Claude &middot; Opus 4.6",
         "Orchestrates Crew tasks, syncs SessionPlan Rev 3, and routes waiting approvals.", "2 active threads"),
        ("build", "Builder", "Implementation &middot; Worktree", "work", "Coding", "codex", "Codex &middot; GPT-5.2",
         "Writes scoped Rust/GPUI code inside isolated worktrees and runs targeted checks.", "Editing 4 files"),
        ("review", "Reviewer", "Verification &middot; Diffs", "done", "Reviewing", "deepseek", "DeepSeek &middot; Reasoner",
         "Audits diffs for regressions, missing tests, and contract drift before merge.", "Checking 3 hunks"),
        ("research", "Researcher", "Context &middot; Docs &amp; Web", "think", "Thinking", "gemini", "Gemini &middot; 2.5 Pro",
         "Maps platform APIs, AppKit/Win32 hooks, and dependency invariants on demand.", "Reading GPUI docs"),
    ]
    cards = []
    for role, name, sub, pill_cls, pill_txt, prov, mod, desc, foot in crew_cards_data:
        st_cls = {"Ready": "idle", "Coding": "coding", "Reviewing": "reviewing", "Thinking": "thinking"}[pill_txt]
        cards.append(
            '<div class="ng-crew-card">'
            '<div style="display:flex;align-items:center;gap:7px;min-width:0">'
            f'<div class="ng-halo {role} ng-st-{st_cls}" style="width:32px;height:32px">{bot_face(role, 22)}</div>'
            f'<div style="min-width:0;flex:1"><b style="font-size:13px;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{name}</b>'
            f'<span style="font-size:10.5px;color:var(--t3);display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{sub}</span></div>'
            f'<span class="ng-pill {pill_cls}"><i class="ng-dot"></i>{pill_txt}</span>'
            '</div>'
            f'<span class="ng-badge" style="align-self:flex-start">{provider_logo(prov, 12)}<span class="mono">{mod}</span></span>'
            f'<p class="ng-crew-clamp">{desc}</p>'
            '<div class="ng-crew-foot">'
            f'<span class="ng-kicker">{foot}</span>'
            '<div style="display:flex;gap:5px"><span class="ng-btn sec sm">Edit</span><span class="ng-btn pri sm">Peek</span></div>'
            '</div>'
            '</div>'
        )

    rail = (
        '<div class="ng-handoff-rail">'
        '<div class="ng-card-hd">'
        '<div style="display:flex;align-items:center;gap:8px">'
        '<b>Living Team Collaboration Strip</b>'
        '<span class="ng-pill done">' + icon("check2") + 'SessionPlan Rev 3 &middot; 60%</span>'
        '</div>'
        '<span class="ng-kicker">Click any bot to slide open live right-inspector peek (handoff spring k=280 d=24)</span>'
        '</div>'
        '<div class="ng-rail-flow">'
        '<div class="ng-rail-step"><div class="ng-halo chief" style="width:28px;height:28px">' + bot_face("chief", 20) + '</div>'
        '<div style="min-width:0"><b style="font-size:12px;display:block">Chief</b><span class="ng-kicker">0:12 &middot; Delegated</span></div></div>'
        '<div class="ng-rail-arrow"><span class="ng-dot ng-flow-dot" style="color:var(--accent)"></span><span class="ng-kicker">handoff</span></div>'
        '<div class="ng-rail-step act"><div class="ng-halo build ng-st-coding" style="width:28px;height:28px">' + bot_face("build", 20) + '</div>'
        '<div style="min-width:0"><b style="font-size:12px;display:block">Builder</b><span class="ng-kicker" style="color:var(--accent)">2:08 &middot; 4 files</span></div></div>'
        '<div class="ng-rail-arrow"><span class="ng-dot ng-flow-dot" style="color:var(--green)"></span><span class="ng-kicker">diff</span></div>'
        '<div class="ng-rail-step"><div class="ng-halo review ng-st-reviewing" style="width:28px;height:28px">' + bot_face("review", 20) + '</div>'
        '<div style="min-width:0"><b style="font-size:12px;display:block">Reviewer</b><span class="ng-kicker" style="color:var(--green)">0:34 &middot; Auditing</span></div></div>'
        '<div class="ng-rail-arrow"><span class="ng-kicker">+</span><span class="ng-kicker">async</span></div>'
        '<div class="ng-rail-step"><div class="ng-halo research ng-st-thinking" style="width:28px;height:28px">' + bot_face("research", 20) + '</div>'
        '<div style="min-width:0"><b style="font-size:12px;display:block">Researcher</b><span class="ng-kicker" style="color:var(--purple)">0:49 &middot; Docs</span></div></div>'
        '</div>'
        '</div>'
    )

    steps = [
        ("done", "1. Scaffold 5-crate GPUI workspace", "Chief"),
        ("done", "2. Implement Light/Dark/Dim native tokens", "Builder"),
        ("work", "3. Wire draggable 5px PaneSplitter", "Builder"),
        ("todo", "4. Verify 120fps scroll & reduce-motion", "Reviewer"),
        ("todo", "5. Sync mobile companion approval card", "Chief"),
    ]
    step_html = []
    for st, ttl, own in steps:
        ic = icon("check2") if st == "done" else ('<i class="ng-dot"></i>' if st == "work" else "")
        col = "var(--green)" if st == "done" else ("var(--accent)" if st == "work" else "var(--t4)")
        bg = "var(--green-bg)" if st == "done" else ("var(--accent-bg)" if st == "work" else "var(--bg)")
        step_html.append(
            '<div style="padding:8px 2px;display:flex;align-items:center;gap:9px;border-top:1px solid var(--line);font-size:12px">'
            f'<span style="width:17px;height:17px;border-radius:50%;display:inline-grid;place-items:center;background:{bg};color:{col};flex:none">{ic}</span>'
            f'<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{ttl}</span>'
            f'<span class="ng-badge">{own}</span>'
            '</div>'
        )

    plan_panel = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Auto Session Plan</b><span class="ng-pill done">' + icon("check2") + 'Rev 3 &middot; Auto-synced</span></div>'
        '<div style="display:flex;flex-direction:column;gap:6px">'
        '<div style="display:flex;justify-content:space-between;font-size:12px;color:var(--t2)"><span>Checklist progress</span><b>3 of 5 steps &middot; 60%</b></div>'
        '<div class="ng-meter"><div class="ng-meter-fill" style="width:60%"></div></div>'
        '</div>'
        '<div>' + "".join(step_html) + '</div>'
        '<div style="margin-top:auto;padding:9px 11px;border-radius:11px;background:var(--bg);display:flex;align-items:center;justify-content:space-between;gap:8px">'
        '<div style="display:flex;align-items:center;gap:7px;font-size:11.5px">' + icon("clock") + '<b>Since you left</b><span style="color:var(--t3)">3 updates since 14:22</span></div>'
        '<span class="ng-btn sec sm">Set checkpoint</span>'
        '</div>'
        '</div>'
    )

    peek_panel = (
        '<div class="ng-peek-card">'
        '<div class="ng-card-hd">'
        '<div style="display:flex;align-items:center;gap:8px">'
        '<div class="ng-halo build ng-st-coding" style="width:26px;height:26px">' + bot_face("build", 18) + '</div>'
        '<b>Live Bot Session Peek &middot; Builder</b>'
        '</div>'
        '<div style="display:flex;gap:5px"><span class="ng-btn sec sm">' + icon("pause") + 'Pause</span><span class="ng-btn pri sm">Steer</span></div>'
        '</div>'
        '<div style="padding:10px 12px;border-radius:11px;background:var(--bg);font-size:12px;color:var(--t2);line-height:1.5">'
        '<span class="ng-kicker" style="display:block;margin-bottom:3px">Streaming thought</span>'
        'Binding pointer drag delta on <code>PaneSplitter</code> to <code>splitter_offset_px</code> with 8.3ms frame clamping and ArrowUp/ArrowDown 16px steps.'
        '</div>'
        '<div class="ng-disc"><div class="ng-disc-hd">' + icon("down") + '<span>Active Calls</span><span class="ng-cnt">2</span></div>'
        '<div class="ng-disc-body">'
        '<div class="ng-trace-row">' + icon("check2") + '<span class="mono" style="font-size:11px">apply_patch splitter.rs</span><span class="ng-kicker" style="margin-left:auto">+64 -11</span></div>'
        '<div class="ng-trace-row"><span class="ng-dot" style="color:var(--accent)"></span><span class="mono" style="font-size:11px">cargo nextest run splitter</span><span class="ng-kicker" style="margin-left:auto;color:var(--accent)">14 passed</span></div>'
        '</div></div>'
        '<div style="margin-top:auto;display:flex;align-items:center;gap:8px;padding:7px 8px 7px 14px;border-radius:999px;border:1px solid var(--line);background:var(--main);box-shadow:var(--sh-card);font-size:12px;color:var(--t3)">'
        '<span>Steer Builder directly without leaving Chief thread...</span>'
        '<span class="ng-ibtn" style="margin-left:auto;background:var(--btn);color:var(--btnt)">' + icon("up") + '</span>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="ng-living-crew-hub">'
        '<h2>4. Living Collaborating Crew Hub &amp; Auto Session Plan <span class="sbb-label">Signature Flow</span></h2>'
        '<p>Equal-height 4-role animated Crew cards, the Living Team Collaboration Strip with animated handoff arcs '
        'and timers, Auto Session Plan synced to <code>ShellEvent::DataChanged</code>, and one-click Live Bot Session peek.</p>'
        '<div class="stage"><div class="app ng-pad">'
        '<div class="ng-crew4">' + "".join(cards) + '</div>'
        + rail +
        '<div class="ng-hub-split">' + plan_panel + peek_panel + '</div>'
        '</div></div>'
        '</section>'
    )


def build_frame_5_workbench():
    tree_items = [
        (0, "folder", "desktop", "", True),
        (1, "folder", "orbyn-native", "", True),
        (2, "folder", "crates", "", True),
        (3, "folder", "orbyn-native-theme", "", True),
        (4, "folder", "src", "", True),
        (5, "doc", "lib.rs", "M", False),
        (5, "doc", "tokens.rs", "A", True),
        (5, "folder", "empty_overrides", "", False),
        (4, "doc", "Cargo.toml", "", False),
        (3, "folder", "orbyn-native-ui", "", False),
        (3, "folder", "orbyn-native-platform", "", False),
        (2, "doc", "Cargo.lock", "", False),
    ]
    tree_rows = []
    for depth, ic_name, name, git_st, active in tree_items:
        pad_l = 8 + depth * 14
        cls = "ng-tree-row on" if (name == "tokens.rs") else "ng-tree-row"
        badge = ""
        if git_st == "M":
            badge = '<span class="ng-kicker" style="margin-left:auto;color:var(--amber)">M</span>'
        elif git_st == "A":
            badge = '<span class="ng-kicker" style="margin-left:auto;color:var(--green)">+</span>'
        tree_rows.append(
            f'<div class="{cls}" style="padding-left:{pad_l}px">'
            + icon(ic_name) +
            f'<span style="overflow:hidden;text-overflow:ellipsis">{name}</span>{badge}</div>'
        )

    explorer = (
        '<aside class="ng-side">'
        '<div class="ng-card-hd" style="padding:2px 4px 6px"><b>Explorer</b><span class="ng-kicker">Virtualized</span></div>'
        '<div class="ng-qjump">' + icon("search") + '<span>Filter files...</span><span class="ng-kicker" style="margin-left:auto">src/</span></div>'
        '<div class="ng-tree">' + "".join(tree_rows) + '</div>'
        '</aside>'
    )

    diff_lines = [
        ("038", " ", "pub struct ThemeTokens {", ""),
        ("039", " ", "    pub bg: Rgba,", ""),
        ("040", "-", "    pub panel: Rgba,", "del"),
        ("041", "+", "    pub main: Rgba,", "add"),
        ("042", "+", "    pub popover: Rgba,", "add"),
        ("043", "+", "    pub vibrancy: VibrancyMode,", "add"),
        ("044", " ", "    pub mono_ligatures: bool, // always false", ""),
        ("045", " ", "}", ""),
    ]
    diff_html = "".join(
        f'<div class="ng-diff-row {cls}"><span class="ng-diff-ln">{ln}</span><span>{sig}</span><span>{code}</span></div>'
        for ln, sig, code, cls in diff_lines
    )

    diff_pane = (
        '<div style="display:flex;flex-direction:column;background:var(--main)">'
        '<div style="height:42px;padding:0 16px;border-bottom:1px solid var(--line);background:var(--main);display:flex;align-items:center;gap:10px">'
        '<span class="mono" style="font-size:12px;font-weight:500;color:var(--t1)">crates/orbyn-native-theme/src/tokens.rs</span>'
        '<span class="ng-pill done">+3 -1</span>'
        '<div class="ng-seg" style="margin-left:auto;height:26px">'
        '<span class="ng-seg-i on" style="height:20px;font-size:11px">Line</span>'
        '<span class="ng-seg-i" style="height:20px;font-size:11px">Semantic</span>'
        '</div>'
        '<span class="ng-btn sec sm">Open in editor</span>'
        '</div>'
        '<div style="padding:12px 16px 28px;display:flex;flex-direction:column;gap:8px">'
        '<div style="border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--bg)">'
        '<div style="padding:6px 12px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;font-size:11px;color:var(--t3)">'
        '<span>@@ -38,6 +38,8 @@ impl ThemeTokens</span><span class="ng-kicker">Click line # to comment</span></div>'
        + diff_html +
        '</div>'
        '</div>'
        '</div>'
    )

    splitter = (
        '<div style="height:5px;position:relative;display:flex;align-items:center;justify-content:center;background:var(--accent-bg);border-top:1px solid var(--accent);border-bottom:1px solid var(--accent)">'
        '<span class="ng-grab" style="background:var(--accent)"></span>'
        '<span style="position:absolute;right:16px;top:-26px;height:20px;padding:0 9px;border-radius:999px;background:var(--popover);border:1px solid var(--line);box-shadow:var(--sh-pop);font-family:var(--mono);font-variant-ligatures:none;font-size:10px;color:var(--t2);display:inline-flex;align-items:center">'
        '240px &middot; Drag or Up/Down to resize</span>'
        '</div>'
    )

    terminal = (
        '<div style="display:flex;flex-direction:column;background:var(--main);flex:1">'
        '<div style="height:38px;padding:0 12px;border-bottom:1px solid var(--line);background:var(--bg);display:flex;align-items:center;justify-content:space-between;gap:8px">'
        '<div style="display:flex;align-items:center;gap:6px">'
        '<span class="ng-term-tab"><span class="ng-dot" style="color:var(--green)"></span>' + icon("term") + '<span class="mono">orbyn-engineering</span>' + icon("x") + '</span>'
        '<span class="ng-ibtn" aria-label="New shell tab">' + icon("plus") + '</span>'
        '</div>'
        '<div style="display:flex;align-items:center;gap:4px">'
        '<span class="ng-ibtn" aria-label="Expand terminal">' + icon("max") + '</span>'
        '<span class="ng-ibtn" aria-label="Close terminal">' + icon("x") + '</span>'
        '</div>'
        '</div>'
        '<div class="ng-term-out">'
        '<div style="color:var(--t1);font-weight:500">$ cargo nextest run -p orbyn-native-theme</div>'
        '<div><span style="color:var(--green)">PASS</span> [ 0.14s] orbyn-native-theme tokens::matches_native_tokens_json</div>'
        '<div><span style="color:var(--green)">PASS</span> [ 0.09s] orbyn-native-theme fonts::disables_mono_ligatures</div>'
        '<div style="color:var(--t1);font-weight:500">$ gpui-bench --fps 120 --scroll-rows 5000</div>'
        '<div style="color:var(--t3)">p99 frame time: 4.1ms (&lt;= 8.3ms budget) &middot; alacritty_terminal GPU canvas</div>'
        '</div>'
        '<div style="padding:10px 14px;border-top:1px solid var(--line);background:var(--main);display:flex;align-items:center;gap:10px">'
        '<div class="ng-seg"><span class="ng-seg-i">Suggest</span><span class="ng-seg-i on">Shell</span><span class="ng-seg-i">Engine</span></div>'
        '<div style="flex:1;height:30px;padding:0 12px;border-radius:999px;border:1px solid var(--line);background:var(--bg);display:flex;align-items:center;font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t2)">'
        'cargo clippy --workspace --all-targets</div>'
        '<span class="ng-kicker">&crarr; Run &middot; &#8984;K Clear</span>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="ng-workbench-terminal">'
        '<h2>5. Native GPU Workbench (Explorer, Diff/Code &amp; PTY Terminal) <span class="sbb-label">Zero xterm.js</span></h2>'
        '<p>Virtualized File Explorer with proper nested and empty-folder indentation, GPU Diff/Code viewer with '
        '<code>Line | Semantic</code> toggle, and resizable <code>alacritty_terminal</code> GPUI canvas with a single '
        '36px header and clean <code>Suggest | Shell | Engine</code> footer.</p>'
        '<div class="stage"><div class="app">'
        '<div class="ng-wb-grid">'
        + explorer +
        '<div style="display:flex;flex-direction:column;min-width:0">' + diff_pane + splitter + terminal + '</div>'
        '</div>'
        '</div></div>'
        '</section>'
    )


def build_tray_interior(shortcut_prefix):
    return (
        '<div class="ng-tray">'
        '<div class="ng-tray-hd">'
        '<div style="display:flex;align-items:center;gap:7px;font-size:12.5px;font-weight:600">'
        '<svg class="ic" aria-hidden="true"><use href="#m-eng-16"/></svg><span>Orbyn Engineering</span></div>'
        '<span class="ng-pill work"><i class="ng-dot"></i>2 running</span>'
        '</div>'
        '<div class="ng-tray-sec">'
        '<div class="ng-tray-row hov"><span class="ng-dot" style="color:var(--accent)"></span>'
        '<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">GPUI titlebar &amp; vibrancy</span>'
        '<span class="ng-kicker">2m</span></div>'
        '<div class="ng-tray-row"><span class="ng-dot" style="color:var(--amber)"></span>'
        '<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Crew handoff strip</span>'
        '<span class="ng-kicker" style="color:var(--amber)">needs you</span></div>'
        '<div class="ng-tray-row"><span style="color:var(--green)">' + icon("check2") + '</span>'
        '<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Terminal PTY resize</span>'
        '<span class="ng-kicker">18m</span></div>'
        '</div>'
        '<div style="margin:8px 10px;padding:9px 11px;border-radius:10px;background:var(--bg);display:flex;flex-direction:column;gap:6px">'
        '<div style="display:flex;justify-content:space-between;align-items:center;font-size:11.5px"><b>Plan usage</b><span class="ng-badge">Pro</span></div>'
        '<div style="display:flex;justify-content:space-between;font-size:11px;color:var(--t2)"><span>74% of weekly limit</span><span class="ng-kicker">Resets Thu 09:00</span></div>'
        '<div class="ng-meter"><div class="ng-meter-fill" style="width:74%"></div></div>'
        '</div>'
        '<div style="padding:4px 6px 6px;display:flex;flex-direction:column;gap:1px">'
        f'<div class="ng-tray-mitem on"><span>New thread</span><span class="ng-kicker">{shortcut_prefix}N</span></div>'
        f'<div class="ng-tray-mitem"><span>Quick jump</span><span class="ng-kicker">{shortcut_prefix}K</span></div>'
        f'<div class="ng-tray-mitem"><span>Settings&hellip;</span><span class="ng-kicker">{shortcut_prefix},</span></div>'
        '<div style="height:1px;background:var(--line);margin:3px 6px"></div>'
        f'<div class="ng-tray-mitem" style="color:var(--t2)"><span>Quit Orbyn</span><span class="ng-kicker">{shortcut_prefix}Q</span></div>'
        '</div>'
        '</div>'
    )


def build_frame_6_tray():
    macos_col = (
        '<div class="ng-os-col" aria-label="macOS NSStatusItem tray">'
        '<div class="ng-card-hd" style="width:100%"><b>macOS NSStatusItem</b><span class="ng-kicker">336px &middot; &#8984; shortcuts</span></div>'
        '<div class="ng-os-bar">'
        '<span>Finder &nbsp; File &nbsp; Edit &nbsp; View</span>'
        '<div style="display:flex;align-items:center;gap:8px">'
        '<span style="padding:2px 7px;border-radius:5px;background:var(--sel);color:var(--t1);display:inline-flex">'
        '<svg class="ic sm" aria-hidden="true"><use href="#m-eng-tray"/></svg></span>'
        '<span>Thu 14:25</span>'
        '</div>'
        '</div>'
        + build_tray_interior("&#8984;") +
        '</div>'
    )

    win_col = (
        '<div class="ng-os-col" aria-label="Windows system tray flyout">'
        '<div class="ng-card-hd" style="width:100%"><b>Windows System Tray Flyout</b><span class="ng-kicker">336px &middot; Ctrl shortcuts</span></div>'
        + build_tray_interior("Ctrl+") +
        '<div class="ng-os-bar">'
        '<span>Start &nbsp; Search &nbsp; Orbyn</span>'
        '<div style="display:flex;align-items:center;gap:8px">'
        '<span style="padding:2px 7px;border-radius:5px;background:var(--sel);color:var(--t1);display:inline-flex">'
        '<svg class="ic sm" aria-hidden="true"><use href="#m-eng-tray"/></svg></span>'
        '<span>14:25 &middot; 12/14</span>'
        '</div>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="ng-tray-popover">'
        '<h2>6. Menu-Bar / System Tray Popover (macOS + Windows Parity) <span class="sbb-label">Identical Interior</span></h2>'
        '<p>Side-by-side macOS <code>NSStatusItem</code> and Windows System Tray flyout proving 100% identical '
        '<code>336px</code> Orbyn interior (running threads, <code>6px</code> Plan Usage meter at 74%, aligned menu rows) '
        'with only OS anchor chrome and <code>&#8984;</code> / <code>Ctrl</code> glyphs adapted.</p>'
        '<div class="stage"><div class="app ng-pad">'
        '<div class="ng-tray-grid">' + macos_col + win_col + '</div>'
        '</div></div>'
        '</section>'
    )


def build_frame_7_secondary_mobile():
    sec_prs = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Pull Requests &amp; Code Review</b><span class="ng-kicker">3 active</span></div>'
        '<div class="ng-kv-row"><div style="min-width:0"><b>#3390 Living Crew Hub</b><div class="ng-kicker">+412 -96 &middot; feat/crew-hub</div></div>'
        '<div style="display:flex;align-items:center;gap:6px"><span class="ng-pill done">Approved</span><span class="ng-btn sec sm">Merge</span></div></div>'
        '<div class="ng-kv-row"><div style="min-width:0"><b>#3388 GPUI Shell + Tray</b><div class="ng-kicker">+280 -44 &middot; feat/gpui-shell</div></div>'
        '<div style="display:flex;align-items:center;gap:6px"><span class="ng-pill work">Open</span><span class="ng-btn sec sm">Review</span></div></div>'
        '<div class="ng-kv-row"><div style="min-width:0"><b>#3391 PTY Resize &amp; Splitter</b><div class="ng-kicker">Assigned: Builder</div></div>'
        '<div style="display:flex;align-items:center;gap:6px"><span class="ng-pill wait">Waiting</span><span class="ng-btn sec sm">Approve</span></div></div>'
        '</div>'
    )

    sec_usage = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Usage &amp; Performance Budgets</b><span class="ng-kicker">Verified</span></div>'
        '<div style="display:flex;justify-content:space-between;font-size:12px"><span>Weekly Plan</span><b>74%</b></div>'
        '<div class="ng-meter"><div class="ng-meter-fill" style="width:74%"></div></div>'
        '<div class="ng-kv-row"><span>Idle Memory</span><b style="color:var(--green)">84 MiB (&lt; 100 MiB)</b></div>'
        '<div class="ng-kv-row"><span>Cold Launch</span><b style="color:var(--green)">190 ms (&lt; 250 ms)</b></div>'
        '<div class="ng-kv-row"><span>Providers</span><span>' + provider_logo("claude", 12) + ' ' + provider_logo("codex", 12) + ' ' + provider_logo("deepseek", 12) + '</span></div>'
        '</div>'
    )

    sec_skills = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Skills &amp; Project Memory</b><span class="ng-kicker">3 active</span></div>'
        '<div style="display:flex;gap:5px;flex-wrap:wrap">'
        '<span class="ng-badge">' + icon("book") + 'orbyn-ui-design</span>'
        '<span class="ng-badge">' + icon("book") + 'rust-gpui</span>'
        '<span class="ng-badge">' + icon("book") + 'tdd</span>'
        '</div>'
        '<div style="padding:9px 11px;border-radius:10px;background:var(--bg);font-size:11.5px;color:var(--t2)">'
        '<span class="ng-kicker" style="display:block;margin-bottom:2px">Pinned Memory</span>'
        '<code>tokens/native-tokens.json</code> drives GPUI, Web/PWA, iOS SwiftUI, and Android Compose.'
        '</div>'
        '</div>'
    )

    thumbs = (
        '<div class="ng-th-thumbs">'
        '<div class="ng-th-thumb on">'
        '<div class="ng-th-mini"><div style="background:#f9f9fa;border-right:1px solid rgba(0,0,0,.06)"></div>'
        '<div style="background:#ffffff;padding:5px;display:flex;flex-direction:column;justify-content:space-between">'
        '<span style="height:4px;width:72%;border-radius:99px;background:rgba(0,0,0,.18);display:block"></span>'
        '<span style="height:7px;width:90%;border-radius:99px;background:rgba(37,99,235,.18);display:block"></span>'
        '</div></div><span style="font-size:11px;font-weight:500">Light</span></div>'
        '<div class="ng-th-thumb">'
        '<div class="ng-th-mini"><div style="background:#000000;border-right:1px solid rgba(255,255,255,.08)"></div>'
        '<div style="background:#0a0a0a;padding:5px;display:flex;flex-direction:column;justify-content:space-between">'
        '<span style="height:4px;width:72%;border-radius:99px;background:rgba(255,255,255,.22);display:block"></span>'
        '<span style="height:7px;width:90%;border-radius:99px;background:rgba(59,130,246,.30);display:block"></span>'
        '</div></div><span style="font-size:11px;color:var(--t2)">Dark</span></div>'
        '<div class="ng-th-thumb">'
        '<div class="ng-th-mini"><div style="background:#101010;border-right:1px solid rgba(255,255,255,.08)"></div>'
        '<div style="background:#161616;padding:5px;display:flex;flex-direction:column;justify-content:space-between">'
        '<span style="height:4px;width:72%;border-radius:99px;background:rgba(255,255,255,.22);display:block"></span>'
        '<span style="height:7px;width:90%;border-radius:99px;background:rgba(147,197,253,.28);display:block"></span>'
        '</div></div><span style="font-size:11px;color:var(--t2)">Dim</span></div>'
        '</div>'
    )
    sec_settings = (
        '<div class="ng-card">'
        '<div class="ng-card-hd"><b>Calm Settings &amp; Appearance</b><span class="ng-kicker">4 engines</span></div>'
        + thumbs +
        '<div>'
        '<div class="ng-kv-row"><span>Spring Physics</span><b>120fps (Reduce Motion aware)</b></div>'
        '<div class="ng-kv-row"><span>Keychain Auth</span><b>Personal token verified</b></div>'
        '<div class="ng-kv-row"><span>Onboarding</span><span class="ng-pill done">4/4 ready</span></div>'
        '</div>'
        '</div>'
    )

    phone = (
        '<div class="phone" aria-label="390px Mobile Companion">'
        '<div class="phone-top"><span>9:41</span><span class="ng-kicker">iOS / Android &middot; PWA</span><span>5G</span></div>'
        '<div class="phone-body">'
        '<div style="display:flex;align-items:center;justify-content:space-between">'
        '<div style="display:flex;align-items:center;gap:7px"><svg class="ic" aria-hidden="true"><use href="#m-eng-20"/></svg>'
        '<b style="font-size:15px">Orbyn Crew</b></div>'
        '<span class="ng-badge">' + icon("branch") + '<span class="mono">feat/gpui-shell</span></span>'
        '</div>'
        '<div style="padding:5px 8px;border-radius:999px;background:var(--bg);display:flex;align-items:center;justify-content:space-between;gap:4px">'
        '<span class="ng-collab-node" style="height:24px;padding:0 6px 0 4px">' + bot_face("chief", 14) + '<span>Chief</span></span>'
        '<span class="ng-kicker">&rarr;</span>'
        '<span class="ng-collab-node act" style="height:24px;padding:0 6px 0 4px">' + bot_face("build", 14) + '<span>Builder 1:42</span></span>'
        '<span class="ng-kicker">&rarr;</span>'
        '<span class="ng-collab-node" style="height:24px;padding:0 6px 0 4px">' + bot_face("review", 14) + '<span>Rev</span></span>'
        '</div>'
        '<div style="padding:10px 11px;border-radius:12px;background:var(--bg);display:flex;flex-direction:column;gap:6px">'
        '<div style="display:flex;justify-content:space-between;font-size:11.5px"><b>SessionPlan Rev 3</b><span class="ng-kicker">3/5 &middot; 60%</span></div>'
        '<div class="ng-meter"><div class="ng-meter-fill" style="width:60%"></div></div>'
        '</div>'
        '<div style="padding:11px 12px;border-radius:14px;background:var(--amber-bg);display:flex;flex-direction:column;gap:9px">'
        '<div style="display:flex;align-items:center;gap:8px">'
        '<div class="ng-halo wait ng-st-waiting" style="width:28px;height:28px">' + bot_face("build", 20) + '</div>'
        '<div><b style="font-size:12.5px;color:var(--amber);display:block">Needs You &middot; 1-Tap Approval</b>'
        '<span style="font-size:11.5px;color:var(--t1)">Run <code>cargo test -p orbyn-native-ui</code>?</span></div>'
        '</div>'
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">'
        '<span class="ng-btn sec" style="width:100%">Deny</span><span class="ng-btn pri" style="width:100%">Allow</span>'
        '</div>'
        '</div>'
        '<div style="padding:10px 11px;border-radius:12px;background:var(--bg);font-size:12px;color:var(--t2)">'
        '<b style="font-size:11.5px;color:var(--t1);display:block;margin-bottom:2px">Latest Handoff</b>'
        'Builder updated <code>splitter.rs</code> (+64 -11) and verified 14 unit checks.'
        '</div>'
        '<div style="margin-top:auto;padding:8px 10px 8px 12px;border-radius:20px;border:1px solid var(--line);background:var(--main);box-shadow:var(--sh-pop);display:flex;align-items:center;gap:7px">'
        + provider_logo("claude", 13) +
        '<span style="font-size:12px;color:var(--t3);flex:1">Reply to Chief of Staff...</span>'
        '<span class="ng-ibtn" style="background:var(--btn);color:var(--btnt)">' + icon("up") + '</span>'
        '</div>'
        '</div>'
        '<div class="phone-tabbar">'
        '<span class="phone-tab on">' + icon("users") + '<span>Crew</span></span>'
        '<span class="phone-tab">' + icon("doc") + '<span>Threads</span></span>'
        '<span class="phone-tab">' + icon("pr") + '<span>PRs</span></span>'
        '<span class="phone-tab">' + icon("chart") + '<span>Usage</span></span>'
        '</div>'
        '</div>'
    )

    return (
        '<section id="ng-secondary-mobile">'
        '<h2>7. Secondary Views &amp; 390px Mobile Companion (iOS/Android &amp; PWA) <span class="sbb-label">Cross-Platform</span></h2>'
        '<p>Compact Pull Requests, Issues, Usage, Skills/Memory, and Calm Settings views paired with the '
        '<code>390px</code> Mobile Companion showing the exact same Living Team Collaboration Strip, 1-tap '
        '<code>Needs You</code> approval card, Session Plan progress, and thumb-reachable composer.</p>'
        '<div class="stage"><div class="app ng-pad">'
        '<div class="ng-sec-mob">'
        '<div class="ng-sec-grid">' + sec_prs + sec_usage + sec_skills + sec_settings + '</div>'
        + phone +
        '</div>'
        '</div></div>'
        '</section>'
    )


def generate_html(tokens):
    theme_css = build_theme_css(tokens)
    toc_links = (
        '<a href="#ng-tokens-motion">1. Tokens &amp; 120fps Motion</a>'
        '<a href="#ng-components-botfaces">2. Components &amp; 7 BotFace States</a>'
        '<a href="#ng-main-workspace">3. Main Workspace (macOS / Win)</a>'
        '<a href="#ng-living-crew-hub">4. Living Crew Hub &amp; Session Plan</a>'
        '<a href="#ng-workbench-terminal">5. Native GPU Workbench &amp; Terminal</a>'
        '<a href="#ng-tray-popover">6. Tray Popover (macOS + Win)</a>'
        '<a href="#ng-secondary-mobile">7. Secondary &amp; 390px Mobile Companion</a>'
    )

    sections = (
        build_frame_1_tokens(tokens)
        + build_frame_2_components()
        + build_frame_3_workspace()
        + build_frame_4_crew_hub()
        + build_frame_5_workbench()
        + build_frame_6_tray()
        + build_frame_7_secondary_mobile()
    )

    script = """<script>
(function(){
  var apps=document.querySelectorAll('.app,.phone');
  function theme(v){
    document.documentElement.dataset.theme=v;
    document.querySelectorAll('#th button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===v))});
    apps.forEach(function(a){a.dataset.th=v});
    try{localStorage.setItem('orbyn-ng-th',v)}catch(e){}
  }
  var start;try{start=localStorage.getItem('orbyn-ng-th')}catch(e){}
  if(!start){start='light'}
  theme(start);
  document.getElementById('th').addEventListener('click',function(e){
    var b=e.target.closest('button');
    if(b&&b.dataset.v)theme(b.dataset.v);
  });
})();
</script>"""

    return (
        '<!doctype html>\n<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<title>Orbyn Engineering - Pure Rust GPUI Native Desktop &amp; Unified Web/Mobile Redesign</title>\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&amp;family=JetBrains+Mono:wght@400;500&amp;display=swap">\n'
        '<style>\n' + BASE_CSS + '\n' + theme_css + '</style>\n'
        '</head>\n<body>\n'
        + SVG_DEFS + '\n'
        '<div class="wrap">\n'
        '<header>\n'
        '<div>\n'
        '<h1>Orbyn Engineering &middot; Native GPUI Design System</h1>\n'
        '<p class="lede">Unified Pure Rust GPUI (macOS Metal + Windows DirectX 12), Web/PWA, iOS SwiftUI, '
        'and Android Compose design system driven by <code>tokens/native-tokens.json</code> on branch '
        '<code>native-gpui-redesign</code>.</p>\n'
        '<nav class="toc" aria-label="Screens">' + toc_links + '</nav>\n'
        '</div>\n'
        '<div class="seg-outer"><span>Theme</span><div role="group" aria-label="Theme" id="th">'
        '<button type="button" data-v="light">Light</button>'
        '<button type="button" data-v="dark">Dark</button>'
        '<button type="button" data-v="dim">Dim</button>'
        '</div></div>\n'
        '</header>\n'
        + sections + '\n'
        '</div>\n'
        + script + '\n'
        '</body>\n</html>\n'
    )


def main():
    with open(TOKENS_PATH, "r", encoding="utf-8") as f:
        tokens = json.load(f)
    validate_tokens(tokens)

    html = generate_html(tokens)
    expected_sids = [
        "ng-tokens-motion",
        "ng-components-botfaces",
        "ng-main-workspace",
        "ng-living-crew-hub",
        "ng-workbench-terminal",
        "ng-tray-popover",
        "ng-secondary-mobile",
    ]
    total_sids, byte_len = check_html_output("native-gpui-designs.html", html, expected_sids)

    existing = None
    if os.path.exists(OUT_PATH):
        with open(OUT_PATH, "r", encoding="utf-8") as f:
            existing = f.read()
    pending_changes = 0 if existing == html else 1

    if DRY:
        print(f"[dry-run] pending_changes={pending_changes}; sections={total_sids}; bytes={byte_len}")
        return

    if pending_changes:
        os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
        with open(OUT_PATH, "w", encoding="utf-8") as f:
            f.write(html)
    print(f"[apply] changes={pending_changes}; sections={total_sids}; bytes={byte_len}")


if __name__ == "__main__":
    main()
