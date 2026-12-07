#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 594: Sync GitHub Achievements hexagonal vector medallions (orbyn-recap)
in place inside artifacts/recap-designs.html.

Matches the shipped/final vector medallion implementation in orbyn-recap
(web/src/ui/achievement-icons.ts, web/src/styles/story.css,
web/src/story/scenes/persona.ts, web/src/share/poster/templates.ts):
  - <style>: --th-fg-secondary, ligature-disabled .ps .mn, light/dark/dim
    contrast-verified metallic tier tokens (Gold, Silver, Bronze, Neutral),
    .persona-achievements / .ach-medallion / .ach-tier-tag DOM medallion rules,
    and .pbadge / .pach-* SVG poster rules.
  - #recap-scene-10-persona: 44x44 hexagonal vector medallions directly below
    .persona-line (Desktop + Phone) with tier rims, x4/x3/x2 tier tags, and
    hover/focus labels (data-label, title, aria-label).
  - #recap-studio: toggleable Achievements chip next to Badges in "On the
    poster" (Desktop + Phone) and a single non-truncated row of 6 hexagonal
    vector medallions on the Calendar Post preview posters.
  - #recap-scene-11-summary & #recap-poster-png: keep the shared Calendar Post
    1080x1350 composition in sync with #recap-studio.

Idempotent; supports --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RCP_PATH = os.path.join(ROOT, "artifacts", "recap-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000
EXPECTED_SECTIONS = 38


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


def extract_section_span(src, sid):
    marker = f'<section id="{sid}">'
    assert src.count(marker) == 1, (sid, src.count(marker))
    start = src.index(marker)
    depth = 0
    for m in re.finditer(r"<section\b[^>]*>|</section>", src[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return start, start + m.end()
    raise AssertionError(f"unclosed section {sid}")


def extract_section(src, sid):
    start, end = extract_section_span(src, sid)
    return src[start:end]


def rep_if(s, old, new, expected_count=1):
    """Idempotent exact-count string replacement; returns (updated, applied_count)."""
    if old not in s:
        assert new in s, ("missing both old and new", old[:90])
        return s, 0
    cnt = s.count(old)
    assert cnt == expected_count, ("count mismatch", old[:90], cnt, expected_count)
    return s.replace(old, new), cnt


def rep_in_section(src, sid, old, new, expected_count=1):
    """Idempotent exact-count string replacement scoped to a single <section>."""
    start, end = extract_section_span(src, sid)
    sec = src[start:end]
    updated_sec, applied = rep_if(sec, old, new, expected_count)
    if applied == 0:
        return src, 0
    return src[:start] + updated_sec + src[end:], applied


def check_html_file(label, out):
    byte_len = len(out.encode("utf-8"))
    assert byte_len < MAX_BYTES, f"{label}: exceeded size guard: {byte_len}"
    assert "/Users/" not in out, f"{label}: personal path detected"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    assert len(all_ids) == EXPECTED_SECTIONS, (
        f"{label}: expected {EXPECTED_SECTIONS} sections, got {len(all_ids)}"
    )
    for sid in all_ids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)
    full_b = bal(out)
    assert full_b == 0, (label, "unbalanced full HTML", full_b)
    return len(all_ids), byte_len


# ==============================================================================
# Shared Orbyn Recap achievement vector geometry (from achievement-icons.ts)
# ==============================================================================
HEX_PATH = (
    "M18.97 3.75Q22 2 25.03 3.75L36.29 10.25Q39.32 12 39.32 15.5"
    "L39.32 28.5Q39.32 32 36.29 33.75L25.03 40.25Q22 42 18.97 40.25"
    "L7.71 33.75Q4.68 32 4.68 28.5L4.68 15.5Q4.68 12 7.71 10.25Z"
)

ACHIEVEMENT_PATHS = {
    "pair-extraordinaire": [
        "M6.75 8.5a2.75 2.75 0 1 0 5.5 0a2.75 2.75 0 1 0-5.5 0",
        "M4.5 18.5v-.8a4.5 4.5 0 0 1 9 0v.8",
        "M13.25 9.2a2.25 2.25 0 1 0 4.5 0a2.25 2.25 0 1 0-4.5 0",
        "M15.8 13.8a3.8 3.8 0 0 1 3.7 3.8v.9",
    ],
    "pull-shark": [
        "M3.5 17.5c2.1-1.3 4.2-1.3 6.3 0s4.2 1.3 6.3 0c1.4-.9 2.9-1.1 4.4-.6",
        "M7.5 16.2C8.3 10.6 11.4 6.4 16 5c-1.4 3.4-1.2 7.2.4 11.2",
        "M11.5 12.2a3.8 3.8 0 0 1 2.4-1.2",
    ],
    "starstruck": [
        "M11.5 4.8l2.1 4.5 4.9.6-3.6 3.4.9 4.9-4.3-2.4-4.3 2.4.9-4.9-3.6-3.4 4.9-.6Z",
        "M19 4.2v3.6M17.2 6h3.6",
    ],
    "galaxy-brain": [
        "M5.45 16.59A8 3.4-35 1 0 18.55 7.41A8 3.4-35 1 0 5.45 16.59",
        "M5.45 7.41A8 3.4 35 1 0 18.55 16.59A8 3.4 35 1 0 5.45 7.41",
        "M10.2 12a1.8 1.8 0 1 0 3.6 0a1.8 1.8 0 1 0-3.6 0",
    ],
    "quickdraw": [
        "M13.2 3.5L5.8 13.2h5.4l-1.4 7.3 8.4-10.2h-5.4l.4-6.8Z",
    ],
    "yolo": [
        "M12 3.8c2.8 2.2 4.2 5.4 4.2 8.8l-1.5 2.4H9.3l-1.5-2.4C7.8 9.2 9.2 6 12 3.8Z",
        "M7.8 12.4l-2.6 2.6v2.2l3.4-1.4",
        "M16.2 12.4l2.6 2.6v2.2l-3.4-1.4",
        "M10.6 10.2a1.4 1.4 0 1 0 2.8 0a1.4 1.4 0 1 0-2.8 0",
        "M10.4 17.8l1.6 2.6 1.6-2.6",
    ],
}

SAMPLE_ACHIEVEMENTS = [
    ("pair-extraordinaire", "Pair Extraordinaire", 4),
    ("pull-shark", "Pull Shark", 4),
    ("starstruck", "Starstruck", 3),
    ("galaxy-brain", "Galaxy Brain", 2),
    ("quickdraw", "Quickdraw", 1),
    ("yolo", "YOLO", 1),
]


def build_dom_medallion(slug, name, tier):
    label = f"{name} ×{tier}" if tier > 1 else name
    aria_label = f"{name}, tier ×{tier}" if tier > 1 else name
    glyph_paths = "".join(
        f'<path d="{d}" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>'
        for d in ACHIEVEMENT_PATHS[slug]
    )
    tier_tag = f'<span class="ach-tier-tag mono" aria-hidden="true">×{tier}</span>' if tier > 1 else ""
    return (
        f'<li class="ach-medallion" data-tier="{tier}" data-label="{label}" title="{label}" aria-label="{aria_label}" tabindex="0">'
        f'<svg class="ach-svg" viewBox="0 0 44 44" width="44" height="44" fill="none" aria-hidden="true">'
        f'<path class="ach-hex-bg" d="{HEX_PATH}"/>'
        f'<path class="ach-hex-rim" d="{HEX_PATH}"/>'
        f'<g class="ach-glyph" transform="translate(10 10)">{glyph_paths}</g>'
        f"</svg>"
        f"{tier_tag}"
        f"</li>"
    )


def build_dom_medallion_row(phone=False):
    cls = "persona-achievements phone" if phone else "persona-achievements"
    items = "".join(build_dom_medallion(slug, name, tier) for slug, name, tier in SAMPLE_ACHIEVEMENTS)
    return f'<ul class="{cls}" aria-label="GitHub achievements">{items}</ul>'


def build_svg_medallion(slug, tier, x, y):
    # Matches templates.ts: size = Math.round(32 * 1.9) = 61, scale = 61 / 44 = 1.3864
    glyph_paths = "".join(f'<path d="{d}"/>' for d in ACHIEVEMENT_PATHS[slug])
    tier_badge = (
        f'<rect class="pach-tag-bg" x="33.4" y="42.4" width="30" height="21" rx="10.5"/>'
        f'<text class="pach-tag-fg mn" x="48.4" y="57.8" font-size="15" font-weight="600" text-anchor="middle">×{tier}</text>'
        if tier > 1
        else ""
    )
    return (
        f'<g class="pach" data-tier="{tier}" transform="translate({x} {y})">'
        f'<g transform="scale(1.3864)">'
        f'<path class="pach-bg" d="{HEX_PATH}"/>'
        f'<path class="pach-rim" d="{HEX_PATH}"/>'
        f'<g class="pach-glyph" transform="translate(10 10)">{glyph_paths}</g>'
        f"</g>"
        f"{tier_badge}"
        f"</g>"
    )


def build_svg_medallion_row(x0=72, y=902, step=74):
    return "".join(
        build_svg_medallion(slug, tier, x0 + i * step, y)
        for i, (slug, _name, tier) in enumerate(SAMPLE_ACHIEVEMENTS)
    )


# ==============================================================================
# 1. CSS additions (Orbyn Recap hexagonal vector medallions + theme tokens)
# ==============================================================================
MEDALLION_CSS = (
    "/* Pass 594: GitHub Achievements hexagonal vector medallions (orbyn-recap) */\n"
    ":root,:root[data-theme=\"light\"],.th-light{--th-fg-secondary:rgba(0,0,0,0.52);--ach-cutout:#ffffff}\n"
    "@media (prefers-color-scheme:dark){:root:not([data-theme]){--th-fg-secondary:rgba(255,255,255,0.5);--ach-cutout:#0d0d0d}}\n"
    ":root[data-theme=\"dark\"],.th-dark{--th-fg-secondary:rgba(255,255,255,0.5);--ach-cutout:#0d0d0d}\n"
    ":root[data-theme=\"dim\"],.th-dim{--th-fg-secondary:rgba(255,255,255,0.62);--ach-cutout:#181818}\n"
    ".persona-achievements{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 0;padding:0;list-style:none}\n"
    ".persona-achievements.phone{margin:0}\n"
    ".ach-medallion,.pach{--ach-rim:var(--th-bd-strong);--ach-glow:transparent;--ach-badge-bg:#52525b;--ach-badge-fg:#ffffff}\n"
    ".ach-medallion[data-tier=\"2\"],.pach[data-tier=\"2\"]{--ach-rim:#9a5b25;--ach-glow:rgba(154,91,37,0.10);--ach-badge-bg:#7c4619;--ach-badge-fg:#ffffff}\n"
    ".ach-medallion[data-tier=\"3\"],.pach[data-tier=\"3\"]{--ach-rim:#64748b;--ach-glow:rgba(100,116,139,0.10);--ach-badge-bg:#475569;--ach-badge-fg:#ffffff}\n"
    ".ach-medallion[data-tier=\"4\"],.pach[data-tier=\"4\"]{--ach-rim:#c2710a;--ach-glow:rgba(194,113,10,0.10);--ach-badge-bg:#8f5004;--ach-badge-fg:#ffffff}\n"
    "@media (prefers-color-scheme:dark){\n"
    "  :root:not([data-theme]) .ach-medallion,:root:not([data-theme]) .pach{--ach-rim:rgba(255,255,255,0.18);--ach-glow:rgba(255,255,255,0.03);--ach-badge-bg:#27272a;--ach-badge-fg:#f4f4f5}\n"
    "  :root:not([data-theme]) .ach-medallion[data-tier=\"2\"],:root:not([data-theme]) .pach[data-tier=\"2\"]{--ach-rim:#d99058;--ach-glow:rgba(217,144,88,0.12);--ach-badge-bg:#d99058;--ach-badge-fg:#1a0e05}\n"
    "  :root:not([data-theme]) .ach-medallion[data-tier=\"3\"],:root:not([data-theme]) .pach[data-tier=\"3\"]{--ach-rim:#cbd5e1;--ach-glow:rgba(203,213,225,0.10);--ach-badge-bg:#cbd5e1;--ach-badge-fg:#0f172a}\n"
    "  :root:not([data-theme]) .ach-medallion[data-tier=\"4\"],:root:not([data-theme]) .pach[data-tier=\"4\"]{--ach-rim:#fbbf24;--ach-glow:rgba(251,191,36,0.12);--ach-badge-bg:#fbbf24;--ach-badge-fg:#141004}\n"
    "}\n"
    ":root[data-theme=\"dark\"] .ach-medallion,:root[data-theme=\"dark\"] .pach,:root[data-theme=\"dim\"] .ach-medallion,:root[data-theme=\"dim\"] .pach,.th-dark .ach-medallion,.th-dark .pach,.th-dim .ach-medallion,.th-dim .pach{--ach-rim:rgba(255,255,255,0.18);--ach-glow:rgba(255,255,255,0.03);--ach-badge-bg:#27272a;--ach-badge-fg:#f4f4f5}\n"
    ":root[data-theme=\"dark\"] .ach-medallion[data-tier=\"2\"],:root[data-theme=\"dark\"] .pach[data-tier=\"2\"],:root[data-theme=\"dim\"] .ach-medallion[data-tier=\"2\"],:root[data-theme=\"dim\"] .pach[data-tier=\"2\"],.th-dark .ach-medallion[data-tier=\"2\"],.th-dark .pach[data-tier=\"2\"],.th-dim .ach-medallion[data-tier=\"2\"],.th-dim .pach[data-tier=\"2\"]{--ach-rim:#d99058;--ach-glow:rgba(217,144,88,0.12);--ach-badge-bg:#d99058;--ach-badge-fg:#1a0e05}\n"
    ":root[data-theme=\"dark\"] .ach-medallion[data-tier=\"3\"],:root[data-theme=\"dark\"] .pach[data-tier=\"3\"],:root[data-theme=\"dim\"] .ach-medallion[data-tier=\"3\"],:root[data-theme=\"dim\"] .pach[data-tier=\"3\"],.th-dark .ach-medallion[data-tier=\"3\"],.th-dark .pach[data-tier=\"3\"],.th-dim .ach-medallion[data-tier=\"3\"],.th-dim .pach[data-tier=\"3\"]{--ach-rim:#cbd5e1;--ach-glow:rgba(203,213,225,0.10);--ach-badge-bg:#cbd5e1;--ach-badge-fg:#0f172a}\n"
    ":root[data-theme=\"dark\"] .ach-medallion[data-tier=\"4\"],:root[data-theme=\"dark\"] .pach[data-tier=\"4\"],:root[data-theme=\"dim\"] .ach-medallion[data-tier=\"4\"],:root[data-theme=\"dim\"] .pach[data-tier=\"4\"],.th-dark .ach-medallion[data-tier=\"4\"],.th-dark .pach[data-tier=\"4\"],.th-dim .ach-medallion[data-tier=\"4\"],.th-dim .pach[data-tier=\"4\"]{--ach-rim:#fbbf24;--ach-glow:rgba(251,191,36,0.12);--ach-badge-bg:#fbbf24;--ach-badge-fg:#141004}\n"
    ".th-light .ach-medallion,.th-light .pach{--ach-rim:var(--th-bd-strong);--ach-glow:transparent;--ach-badge-bg:#52525b;--ach-badge-fg:#ffffff}\n"
    ".th-light .ach-medallion[data-tier=\"2\"],.th-light .pach[data-tier=\"2\"]{--ach-rim:#9a5b25;--ach-glow:rgba(154,91,37,0.10);--ach-badge-bg:#7c4619;--ach-badge-fg:#ffffff}\n"
    ".th-light .ach-medallion[data-tier=\"3\"],.th-light .pach[data-tier=\"3\"]{--ach-rim:#64748b;--ach-glow:rgba(100,116,139,0.10);--ach-badge-bg:#475569;--ach-badge-fg:#ffffff}\n"
    ".th-light .ach-medallion[data-tier=\"4\"],.th-light .pach[data-tier=\"4\"]{--ach-rim:#c2710a;--ach-glow:rgba(194,113,10,0.10);--ach-badge-bg:#8f5004;--ach-badge-fg:#ffffff}\n"
    ".ach-medallion{position:relative;display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;flex:none;cursor:default;outline:none;transition:transform 150ms cubic-bezier(.16,1,.3,1)}\n"
    ".ach-medallion:hover,.ach-medallion:focus-visible{transform:translateY(-2px);z-index:2}\n"
    ".ach-medallion:focus-visible{border-radius:10px;box-shadow:0 0 0 2px var(--th-bg-page),0 0 0 4px var(--th-text-title)}\n"
    ".ach-medallion::after{content:attr(data-label);position:absolute;left:50%;bottom:calc(100% + 8px);z-index:10;padding:5px 9px;border-radius:8px;background:var(--th-card-bg);border:1px solid var(--th-bd-default);box-shadow:0 4px 14px rgba(0,0,0,0.14);color:var(--th-text-title);font:500 12px/1.2 var(--sans);white-space:nowrap;transform:translate(-50%,4px);opacity:0;pointer-events:none;transition:opacity 140ms ease,transform 140ms ease}\n"
    ".ach-medallion:hover::after,.ach-medallion:focus-visible::after{opacity:1;transform:translate(-50%,0)}\n"
    ".ach-medallion:first-child::after{left:0;transform:translateY(4px)}\n"
    ".ach-medallion:first-child:hover::after,.ach-medallion:first-child:focus-visible::after{transform:translateY(0)}\n"
    ".ach-svg{display:block;width:44px;height:44px}\n"
    ".ach-hex-bg,.pach-bg{fill:var(--th-sf-05)}\n"
    ".ach-hex-rim,.pach-rim{fill:var(--ach-glow);stroke:var(--ach-rim);stroke-width:1.5;stroke-linejoin:round}\n"
    ".ach-glyph{color:var(--th-text-heading)}\n"
    ".ach-tier-tag{position:absolute;right:-2px;bottom:-2px;display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:16px;padding:0 4px;border-radius:999px;border:1.5px solid var(--th-bg-page);background:var(--ach-badge-bg);color:var(--ach-badge-fg);font-size:10px;font-weight:600;line-height:1;font-variant-numeric:tabular-nums;font-variant-ligatures:none;pointer-events:none}\n"
    ".pbadge{fill:none;stroke:var(--hl);stroke-width:2}\n"
    ".pach-glyph path{fill:none;stroke:var(--th-text-heading);stroke-width:1.75;stroke-linecap:round;stroke-linejoin:round}\n"
    ".pach-tag-bg{fill:var(--ach-badge-bg);stroke:var(--ach-cutout);stroke-width:2.1}\n"
    ".pst.img .pach-tag-bg{stroke:var(--th-bg-page)}\n"
    ".pach-tag-fg{fill:var(--ach-badge-fg)}\n"
)

STYLE_PATCHES = [
    (
        ".ps .mn{font-family:var(--mono)}",
        ".ps .mn{font-family:var(--mono);font-variant-numeric:tabular-nums;font-variant-ligatures:none}",
        1,
    ),
    (
        ".btn-dis-bordered{height:44px;padding:0 16px;border-radius:12px;border:1px solid var(--th-bd-default);background:var(--th-input-bg);color:var(--th-text-hint);font-size:14px;font-weight:500;cursor:not-allowed;display:inline-flex;align-items:center;justify-content:center}\n</style>",
        ".btn-dis-bordered{height:44px;padding:0 16px;border-radius:12px;border:1px solid var(--th-bd-default);background:var(--th-input-bg);color:var(--th-text-hint);font-size:14px;font-weight:500;cursor:not-allowed;display:inline-flex;align-items:center;justify-content:center}\n"
        + MEDALLION_CSS
        + "</style>",
        1,
    ),
]

# ==============================================================================
# 2. #recap-scene-10-persona
# ==============================================================================
ACH_MEDALLIONS_DESKTOP = build_dom_medallion_row(phone=False)
ACH_MEDALLIONS_PHONE = build_dom_medallion_row(phone=True)

PERSONA_PATCHES = [
    (
        '<p>The Persona scene at rest: the persona title and its line on the left, and all 365 days sorted from busiest to quietest in one square grid on the right, the busiest day in the highlight colour and the empty days last. On phone the grid stacks under the words.</p>',
        '<p>The Persona scene at rest: the persona title, its line, and a row of 44×44 hexagonal vector GitHub Achievements medallions directly below <code>.persona-line</code> (Gold, Silver, Bronze, and neutral rims, crisp internal vector glyphs, <code>×N</code> tier badges, hover/focus name labels, hidden when empty) on the left, and all 365 days sorted from busiest to quietest in one square grid on the right, the busiest day in the highlight colour and the empty days last. On phone the grid stacks under the words and achievements.</p>',
        1,
    ),
    (
        '<div class="pl" style="width:460px"><p class="t-eb" style="height:20px;margin:0 0 12px">2026 in one word</p><h3 class="t-disp" style="font-size:115px;margin:0 0 12px;height:230px">Long<br>streak</h3><p class="t-lede" style="margin:0">Once you started, you kept going for weeks.</p></div>',
        '<div class="pl" style="width:460px"><p class="t-eb" style="height:20px;margin:0 0 12px">2026 in one word</p><h3 class="t-disp" style="font-size:115px;margin:0 0 12px;height:230px">Long<br>streak</h3><p class="t-lede persona-line" style="margin:0">Once you started, you kept going for weeks.</p>' + ACH_MEDALLIONS_DESKTOP + '</div>',
        1,
    ),
    (
        '<div class="sb" style="height:656px;padding-top:52px"><div class="bk" style="height:20px;margin-bottom:8px"><p class="t-eb" style="height:20px">2026 in one word</p></div><div class="bk" style="height:56px;margin-bottom:8px"><h3 class="t-disp" style="height:56px;font-size:56px">Long streak</h3></div><div class="bk" style="height:52px;margin-bottom:20px"><p class="t-lede" style="height:52px">Once you started, you kept going for weeks.</p></div><div class="bk" style="height:355px;margin-bottom:12px">',
        '<div class="sb" style="height:656px;padding-top:24px"><div class="bk" style="height:20px;margin-bottom:6px"><p class="t-eb" style="height:20px">2026 in one word</p></div><div class="bk" style="height:56px;margin-bottom:8px"><h3 class="t-disp" style="height:56px;font-size:56px">Long streak</h3></div><div class="bk" style="height:52px;margin-bottom:12px"><p class="t-lede persona-line" style="height:52px">Once you started, you kept going for weeks.</p></div><div class="bk" style="height:44px;margin-bottom:16px">' + ACH_MEDALLIONS_PHONE + '</div><div class="bk" style="height:355px;margin-bottom:12px">',
        1,
    ),
]

# ==============================================================================
# 3. Calendar Post poster SVG update (Badges + Hexagonal Achievement Medallions)
# ==============================================================================
OLD_POSTER_BODY = (
    '<use href="#cal-cells" transform="translate(72 869) scale(1.7714)"/>'
    '<rect x="72" y="1061" width="432.4" height="26" rx="4" fill="#3178c6"/>'
    '<rect x="508.4" y="1061" width="193.2" height="26" rx="4" fill="#dea584"/>'
    '<rect x="705.6" y="1061" width="128.8" height="26" rx="4" fill="#3572a5"/>'
    '<rect x="838.4" y="1061" width="92" height="26" rx="4" fill="#00add8"/>'
    '<rect x="934.4" y="1061" width="73.6" height="26" rx="4" fill="#f1e05a"/>'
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

NEW_POSTER_BODY = (
    # Outlined milestone badge pills row (lead block after stats)
    '<rect class="pbadge" x="72" y="828" width="272" height="50" rx="25"/>'
    '<text class="pft" x="96" y="864" font-size="34" font-weight="400">50-day streak</text>'
    '<rect class="pbadge" x="358" y="828" width="236" height="50" rx="25"/>'
    '<text class="pft" x="382" y="864" font-size="34" font-weight="400">1,000+ club</text>'
    '<rect class="pbadge" x="608" y="828" width="236" height="50" rx="25"/>'
    '<text class="pft" x="632" y="864" font-size="34" font-weight="400">5 languages</text>'
    # Single-row hexagonal vector GitHub Achievements medallions (zero truncation)
    + build_svg_medallion_row(x0=72, y=902, step=74)
    # Calendar & Language bar (body blocks)
    + '<use href="#cal-cells" transform="translate(72 998) scale(1.7714)"/>'
    '<rect x="72" y="1154" width="432.4" height="26" rx="4" fill="#3178c6"/>'
    '<rect x="508.4" y="1154" width="193.2" height="26" rx="4" fill="#dea584"/>'
    '<rect x="705.6" y="1154" width="128.8" height="26" rx="4" fill="#3572a5"/>'
    '<rect x="838.4" y="1154" width="92" height="26" rx="4" fill="#00add8"/>'
    '<rect x="934.4" y="1154" width="73.6" height="26" rx="4" fill="#f1e05a"/>'
    '<rect x="72" y="1199" width="24" height="24" rx="5" fill="#3178c6"/>'
    '<text class="pft" x="108" y="1222" font-size="34" font-weight="400">TypeScript</text>'
    '<text class="pfm mn" x="356" y="1222" font-size="34" font-weight="400" text-anchor="end">47%</text>'
    '<rect x="384" y="1199" width="24" height="24" rx="5" fill="#dea584"/>'
    '<text class="pft" x="420" y="1222" font-size="34" font-weight="400">Rust</text>'
    '<text class="pfm mn" x="668" y="1222" font-size="34" font-weight="400" text-anchor="end">21%</text>'
    '<rect x="696" y="1199" width="24" height="24" rx="5" fill="#3572a5"/>'
    '<text class="pft" x="732" y="1222" font-size="34" font-weight="400">Python</text>'
    '<text class="pfm mn" x="980" y="1222" font-size="34" font-weight="400" text-anchor="end">14%</text>'
    '<rect x="72" y="1249" width="24" height="24" rx="5" fill="#00add8"/>'
    '<text class="pft" x="108" y="1272" font-size="34" font-weight="400">Go</text>'
    '<text class="pfm mn" x="356" y="1272" font-size="34" font-weight="400" text-anchor="end">10%</text>'
    '<rect x="384" y="1249" width="24" height="24" rx="5" fill="#f1e05a"/>'
    '<text class="pft" x="420" y="1272" font-size="34" font-weight="400">JavaScript</text>'
    '<text class="pfm mn" x="668" y="1272" font-size="34" font-weight="400" text-anchor="end">8%</text>'
)

OLD_DESC_TAIL = (
    'Languages: TypeScript 47%, Rust 21%, Python 14%, Go 10%, JavaScript 8%. '
    'Template Calendar, format Post, 1080 by 1350.</desc>'
)
NEW_DESC_TAIL = (
    'Languages: TypeScript 47%, Rust 21%, Python 14%, Go 10%, JavaScript 8%. '
    'Badges: 50-day streak, 1,000+ club, 5 languages. '
    'Achievements: Pair Extraordinaire ×4, Pull Shark ×4, Starstruck ×3, '
    'Galaxy Brain ×2, Quickdraw, YOLO. '
    'Template Calendar, format Post, 1080 by 1350.</desc>'
)

# ==============================================================================
# 4. #recap-studio ("On the poster" Badges + Achievements chips + poster rows)
# ==============================================================================
STUDIO_PATCHES = [
    (
        'Format chips, Share with Share... as the primary, Post to, then text links). On phone the poster comes first, then the three thumbnails in one row (they fit, so nothing scrolls sideways), the chips and the Post to row',
        'Format chips, On the poster toggle chips (Badges and Achievements), Share with Share... as the primary, Post to, then text links). On the preview poster, outlined milestone badge pills and a single non-truncated row of 6 hexagonal vector GitHub Achievements medallions (Gold, Silver, Bronze, and neutral rims with <code>×N</code> tier badges) sit above the calendar. On phone the poster comes first, then the three thumbnails in one row (they fit, so nothing scrolls sideways), the Format and On the poster chips, and the Post to row',
        1,
    ),
    (
        '<div><h4>Format</h4><div class="chips" role="group" aria-label="Format"><button type="button" class="chip" aria-pressed="true">Post</button><button type="button" class="chip" aria-pressed="false">Story</button><button type="button" class="chip" aria-pressed="false">Wide</button></div></div><div><h4>Share</h4>',
        '<div><h4>Format</h4><div class="chips" role="group" aria-label="Format"><button type="button" class="chip" aria-pressed="true">Post</button><button type="button" class="chip" aria-pressed="false">Story</button><button type="button" class="chip" aria-pressed="false">Wide</button></div></div><div><h4>On the poster</h4><div class="chips" role="group" aria-label="On the poster"><button type="button" class="chip" aria-pressed="true">Badges</button><button type="button" class="chip" aria-pressed="true">Achievements</button></div></div><div><h4>Share</h4>',
        1,
    ),
    (
        '<div style="height:58px;margin-bottom:14px;flex:none"><h4 class="ph4">Format</h4><div class="chips" role="group" aria-label="Format"><button type="button" class="chip" aria-pressed="true">Post</button><button type="button" class="chip" aria-pressed="false">Story</button><button type="button" class="chip" aria-pressed="false">Wide</button></div></div><div style="height:62px;margin-bottom:18px;flex:none"><h4 class="ph4">Post to</h4>',
        '<div style="height:58px;margin-bottom:14px;flex:none"><h4 class="ph4">Format</h4><div class="chips" role="group" aria-label="Format"><button type="button" class="chip" aria-pressed="true">Post</button><button type="button" class="chip" aria-pressed="false">Story</button><button type="button" class="chip" aria-pressed="false">Wide</button></div></div><div style="height:58px;margin-bottom:14px;flex:none"><h4 class="ph4">On the poster</h4><div class="chips" role="group" aria-label="On the poster"><button type="button" class="chip" aria-pressed="true">Badges</button><button type="button" class="chip" aria-pressed="true">Achievements</button></div></div><div style="height:62px;margin-bottom:18px;flex:none"><h4 class="ph4">Post to</h4>',
        2,
    ),
    (
        '<div class="phin" style="margin-top:-158px;padding-top:0px;padding-bottom:12px">',
        '<div class="phin" style="margin-top:-230px;padding-top:0px;padding-bottom:12px">',
        1,
    ),
    (OLD_DESC_TAIL, NEW_DESC_TAIL, 3),
    (OLD_POSTER_BODY, NEW_POSTER_BODY, 6),
]

SUMMARY_PATCHES = [
    (OLD_DESC_TAIL, NEW_DESC_TAIL, 2),
    (OLD_POSTER_BODY, NEW_POSTER_BODY, 4),
]

POSTER_PNG_PATCHES = [
    (OLD_DESC_TAIL, NEW_DESC_TAIL, 1),
    (OLD_POSTER_BODY, NEW_POSTER_BODY, 1),
]


def main():
    with open(RCP_PATH, encoding="utf-8") as f:
        src = f.read()
    out = src
    pending = 0

    for old, new, cnt in STYLE_PATCHES:
        out, n = rep_if(out, old, new, cnt)
        pending += n

    for old, new, cnt in PERSONA_PATCHES:
        out, n = rep_in_section(out, "recap-scene-10-persona", old, new, cnt)
        pending += n

    for old, new, cnt in STUDIO_PATCHES:
        out, n = rep_in_section(out, "recap-studio", old, new, cnt)
        pending += n

    for old, new, cnt in SUMMARY_PATCHES:
        out, n = rep_in_section(out, "recap-scene-11-summary", old, new, cnt)
        pending += n

    for old, new, cnt in POSTER_PNG_PATCHES:
        out, n = rep_in_section(out, "recap-poster-png", old, new, cnt)
        pending += n

    sec_cnt, byte_len = check_html_file("recap-designs.html", out)

    if DRY:
        print(
            f"DRY RUN OK: {pending} pending changes, recap={sec_cnt} sections, "
            f"0 duplicates, balanced HTML, {byte_len} B."
        )
        return

    with open(RCP_PATH, "w", encoding="utf-8") as f:
        f.write(out)
    print(
        f"APPLIED OK: {pending} changes applied, recap={sec_cnt} sections, "
        f"0 duplicates, balanced HTML, {byte_len} B."
    )


if __name__ == "__main__":
    main()
