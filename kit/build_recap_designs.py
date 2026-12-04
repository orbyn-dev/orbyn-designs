#!/usr/bin/env python3
"""Generate artifacts/recap-designs.html: Orbyn Recap website designs, passes 1 to 3.

Landing, loading and error screens, plus a states board. Stdlib only and
deterministic: rerun it and the output is byte-identical.
Tokens are copied from the Recap app's web/src/tokens.css and style.css
(the --th-* and --st-* values for Light, Dark and Dim, and --hl / --cell-*).
"""
import datetime
import re
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "artifacts", "recap-designs.html")

# ---------------------------------------------------------------- tokens
SHARED = {
    "--th-input-bg": "var(--th-bg-page)",
    "--th-input-text": "var(--th-text-title)",
    "--th-input-placeholder": "var(--th-text-muted)",
    "--cell-ink": "var(--th-text-heading)",
}
THEMES = {
    "light": {
        "--th-on-04": "rgba(0,0,0,0.04)", "--th-on-06": "rgba(0,0,0,0.06)",
        "--th-on-08": "rgba(0,0,0,0.08)", "--th-on-10": "rgba(0,0,0,0.1)",
        "--th-on-12": "rgba(0,0,0,0.12)", "--th-on-20": "rgba(0,0,0,0.2)",
        "--th-on-30": "rgba(0,0,0,0.3)",
        "--th-text-heading": "rgba(0,0,0,1.0)", "--th-text-title": "rgba(0,0,0,0.92)",
        "--th-text-strong": "rgba(0,0,0,0.82)", "--th-text-body": "rgba(0,0,0,0.66)",
        "--th-text-muted": "rgba(0,0,0,0.52)", "--th-text-hint": "rgba(0,0,0,0.46)",
        "--th-bg-page": "#f9f9f9", "--th-bd-default": "#e8e8e8", "--th-bd-strong": "#d0d0d0",
        "--th-input-bd": "#e0e0e0", "--th-input-bd-focus": "var(--th-on-20)",
        "--th-btn-bg": "rgba(0,0,0,0.92)", "--th-btn-text": "#ffffff",
        "--th-btn-bg-hover": "rgba(0,0,0,0.736)",
        "--th-btn-ghost-bd": "#e0e0e0", "--th-btn-ghost-text": "rgba(0,0,0,0.52)",
        "--th-btn-ghost-bd-hover": "#c8c8c8", "--th-btn-ghost-text-hover": "rgba(0,0,0,0.72)",
        "--th-btn-ghost-bg-hover": "rgba(0,0,0,0.025)",
        "--st-danger-fg": "#dc2626", "--st-danger-bg": "rgba(239,68,68,0.1)",
        "--st-danger-bd": "rgba(239,68,68,0.2)",
        "--own-alpha": "0.90", "--hl": "oklch(62.3% 0.214 259.815)", "--hl-tx": "color-mix(in oklab, oklch(62.3% 0.214 259.815) 78%, #000)", "--cell-ghost-alpha": "0.07",
        "color-scheme": "light",
    },
    "dark": {
        "--th-on-04": "rgba(255,255,255,0.04)", "--th-on-06": "rgba(255,255,255,0.06)",
        "--th-on-08": "rgba(255,255,255,0.08)", "--th-on-10": "rgba(255,255,255,0.1)",
        "--th-on-12": "rgba(255,255,255,0.12)", "--th-on-20": "rgba(255,255,255,0.2)",
        "--th-on-30": "rgba(255,255,255,0.3)",
        "--th-text-heading": "#ffffff", "--th-text-title": "rgba(255,255,255,0.95)",
        "--th-text-strong": "rgba(255,255,255,0.85)", "--th-text-body": "rgba(255,255,255,0.66)",
        "--th-text-muted": "rgba(255,255,255,0.5)", "--th-text-hint": "rgba(255,255,255,0.36)",
        "--th-bg-page": "#000000", "--th-bd-default": "rgba(255,255,255,0.08)",
        "--th-bd-strong": "rgba(255,255,255,0.14)",
        "--th-input-bd": "rgba(255,255,255,0.08)", "--th-input-bd-focus": "var(--th-on-20)",
        "--th-btn-bg": "#ffffff", "--th-btn-text": "#000000",
        "--th-btn-bg-hover": "rgba(255,255,255,0.8)",
        "--th-btn-ghost-bd": "rgba(255,255,255,0.1)", "--th-btn-ghost-text": "rgba(255,255,255,0.48)",
        "--th-btn-ghost-bd-hover": "rgba(255,255,255,0.18)",
        "--th-btn-ghost-text-hover": "rgba(255,255,255,0.72)",
        "--th-btn-ghost-bg-hover": "rgba(255,255,255,0.04)",
        "--st-danger-fg": "#f04848", "--st-danger-bg": "rgba(239,68,68,0.1)",
        "--st-danger-bd": "rgba(239,68,68,0.2)",
        "--own-alpha": "0.82", "--hl": "oklch(70.5% 0.213 47.604)", "--hl-tx": "oklch(70.5% 0.213 47.604)", "--cell-ghost-alpha": "0.1",
        "color-scheme": "dark",
    },
    "dim": {
        "--th-on-04": "rgba(255,255,255,0.04)", "--th-on-06": "rgba(255,255,255,0.06)",
        "--th-on-08": "rgba(255,255,255,0.08)", "--th-on-10": "rgba(255,255,255,0.1)",
        "--th-on-12": "rgba(255,255,255,0.12)", "--th-on-20": "rgba(255,255,255,0.2)",
        "--th-on-30": "rgba(255,255,255,0.3)",
        "--th-text-heading": "rgba(255,255,255,0.96)", "--th-text-title": "rgba(255,255,255,0.92)",
        "--th-text-strong": "rgba(255,255,255,0.86)", "--th-text-body": "rgba(255,255,255,0.78)",
        "--th-text-muted": "rgba(255,255,255,0.62)", "--th-text-hint": "rgba(255,255,255,0.52)",
        "--th-bg-page": "#101010", "--th-bd-default": "rgba(255,255,255,0.09)",
        "--th-bd-strong": "rgba(255,255,255,0.2)",
        "--th-input-bd": "rgba(255,255,255,0.12)", "--th-input-bd-focus": "#686864",
        "--th-btn-bg": "#ffffff", "--th-btn-text": "#000000",
        "--th-btn-bg-hover": "rgba(255,255,255,0.8)",
        "--th-btn-ghost-bd": "rgba(255,255,255,0.14)", "--th-btn-ghost-text": "rgba(255,255,255,0.62)",
        "--th-btn-ghost-bd-hover": "rgba(255,255,255,0.24)",
        "--th-btn-ghost-text-hover": "rgba(255,255,255,0.88)",
        "--th-btn-ghost-bg-hover": "rgba(255,255,255,0.05)",
        "--st-danger-fg": "hsl(4 82% 67%)", "--st-danger-bg": "hsl(4 72% 54% / .20)",
        "--st-danger-bd": "hsl(4 68% 58% / .34)",
        "--own-alpha": "0.85", "--hl": "hsl(82 64% 72%)", "--hl-tx": "hsl(82 64% 72%)", "--cell-ghost-alpha": "0.1",
        "color-scheme": "dark",
    },
}


def block(d):
    return "".join("%s:%s;" % kv for kv in d.items())


def token_css():
    light, dark, dim = THEMES["light"], THEMES["dark"], THEMES["dim"]
    shared = block(SHARED)
    return (
        ":root,:root[data-theme=\"light\"]{%s%s}\n" % (shared, block(light))
        + "@media (prefers-color-scheme:dark){:root:not([data-theme]){%s}}\n" % block(dark)
        + ":root[data-theme=\"dark\"]{%s}\n" % block(dark)
        + ":root[data-theme=\"dim\"]{%s}\n" % block(dim)
    )


# ---------------------------------------------------------------- sample year
class LCG:
    """Numerical Recipes LCG, seeded, deterministic."""

    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFF

    def next(self):
        self.s = (1664525 * self.s + 1013904223) & 0xFFFFFFFF
        return self.s / 4294967296.0


YEAR = 2026
START = datetime.date(YEAR, 1, 1)
NDAYS = (datetime.date(YEAR + 1, 1, 1) - START).days  # 365
OFFSET = (START.weekday() + 1) % 7  # weekday index with Sunday = 0
BUSIEST = datetime.date(YEAR, 11, 17)
STREAK = (datetime.date(YEAR, 3, 9), datetime.date(YEAR, 4, 27))


def sample_year():
    r = LCG(20260101)
    counts = []
    for i in range(NDAYS):
        d = START + datetime.timedelta(days=i)
        dow = (d.weekday() + 1) % 7
        p = 0.79 if 1 <= dow <= 5 else (0.16 if dow == 6 else 0.10)
        if d.month in (6, 7) and dow not in (0, 6):
            p -= 0.12  # a quieter summer
        in_streak = STREAK[0] <= d <= STREAK[1]
        active = in_streak or r.next() < p
        v = r.next()
        c = 0
        if active:
            base = 1 + int(v * v * 16)
            if 1 <= dow <= 5:
                base += int(r.next() * 4)
            c = base
        else:
            r.next()
        counts.append(c)
    counts[(BUSIEST - START).days] = 61
    # keep the longest streak at exactly the forced 50 days: the day after it is inactive,
    # and one isolated empty day later in the year is made active so the active-day count holds
    after = (STREAK[1] - START).days + 1
    if counts[after]:
        counts[after] = 0
        for i in range((datetime.date(YEAR, 9, 1) - START).days, NDAYS - 1):
            if counts[i - 1] == 0 and counts[i] == 0 and counts[i + 1] == 0:
                counts[i] = 3
                break
    return counts


def levels(counts):
    act = sorted(c for i, c in enumerate(counts) if c and i != (BUSIEST - START).days)
    q = [act[int(len(act) * f)] for f in (0.25, 0.5, 0.75)]
    out = []
    for i, c in enumerate(counts):
        if i == (BUSIEST - START).days:
            out.append("hl")
        elif c == 0:
            out.append("l0")
        elif c <= q[0]:
            out.append("l1")
        elif c <= q[1]:
            out.append("l2")
        elif c <= q[2]:
            out.append("l3")
        else:
            out.append("l4")
    return out


COUNTS = sample_year()
LEVELS = levels(COUNTS)
ACTIVE = sum(1 for c in COUNTS if c)
CELL, PITCH = 8.4, 10
NCOLS = (NDAYS + OFFSET + 6) // 7  # 53

# ordinal of each ink level to number for the one-row loader
_RANK = {"l0": 0, "l1": 1, "l2": 2, "l3": 3, "l4": 4, "hl": 4}


def cal_group():
    rects = []
    for i, lv in enumerate(LEVELS):
        col, row = (i + OFFSET) // 7, (i + OFFSET) % 7
        rects.append('<rect class="%s" x="%d" y="%d" width="%s" height="%s" rx="1.2"/>'
                     % (lv, col * PITCH, row * PITCH, CELL, CELL))
    return '<g id="cal-cells">%s</g>' % "".join(rects)


def row_group():
    """One row of 53 cells (the third day-row of each week). Cells behind the scan show their level; cells ahead of it are still ghost."""
    rects = []
    for c in range(NCOLS):
        i = c * 7 + 2 - OFFSET
        lv = LEVELS[i] if 0 <= i < NDAYS else "l0"
        if lv == "hl":
            lv = "l4"
        if c >= 18:
            lv = "l0"  # ahead of the scan: still ghost
        rects.append('<rect class="%s" x="%d" y="0" width="%s" height="%s" rx="1.2"/>'
                     % (lv, c * PITCH, CELL, CELL))
    return '<g id="row-cells">%s</g>' % "".join(rects)


BAND = [0.16, 0.28, 0.42, 0.56, 0.42, 0.28, 0.16]  # stepped alpha, no gradient


def band(center, rows):
    """Static mid-sweep frame: flat alpha steps on a few columns."""
    out = []
    hl_idx = (BUSIEST - START).days
    hl_pos = ((hl_idx + OFFSET) // 7, (hl_idx + OFFSET) % 7)
    for k, a in enumerate(BAND):
        col = center - 3 + k
        for r in range(rows):
            if rows > 1 and (col, r) == hl_pos:
                continue
            out.append('<rect class="sh" x="%d" y="%d" width="%s" height="%s" rx="1.2" fill-opacity="%s"/>'
                       % (col * PITCH, r * PITCH, CELL, CELL, a))
    return "".join(out)


def cal_svg():
    label = ("Sample year %d, one square per day: %d active days, busiest day %s"
             % (YEAR, ACTIVE, BUSIEST.strftime("%b %-d")))
    return ('<svg class="cal" viewBox="0 0 %s %s" role="img" aria-label="%s">'
            '<use href="#cal-cells"/><g>%s</g></svg>'
            % (52 * PITCH + CELL, 6 * PITCH + CELL, label, band(31, 7)))


def row_svg():
    return ('<svg class="cal" viewBox="0 0 %s %s" role="img" aria-label="Fifty-three squares in one row, a scan passing across">'
            '<use href="#row-cells"/><g>%s</g></svg>'
            % (52 * PITCH + CELL, CELL, band(21, 1)))


# ---------------------------------------------------------------- icons
ICONS = {
    "x": '<circle cx="8" cy="8" r="6.2"/><path d="M5.8 5.8l4.4 4.4M10.2 5.8l-4.4 4.4"/>',
    "clock": '<circle cx="8" cy="8" r="6.2"/><path d="M8 4.6V8l2.3 1.5"/>',
    "lock": '<rect x="3.4" y="7.2" width="9.2" height="6" rx="1.6"/><path d="M5.4 7.2V5.4a2.6 2.6 0 015.2 0v1.8"/>',
    "ban": '<circle cx="8" cy="8" r="6.2"/><path d="M3.6 12.4l8.8-8.8"/>',
    "chev": '<path d="M4 6.2l4 4 4-4"/>',
}


def sprite():
    syms = "".join('<symbol id="i-%s" viewBox="0 0 16 16">%s</symbol>' % kv for kv in ICONS.items())
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">'
            '<defs>%s%s%s</defs></svg>' % (syms, cal_group(), row_group()))


def icon(name, cls="ic"):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, name)


# ---------------------------------------------------------------- scene pieces
TAG = '<span class="tag">Sample data</span>'


def switch(cls="tsw", label="Theme"):
    return ('<div class="%s" role="group" aria-label="%s">%s</div>' % (
        cls, label,
        "".join('<button type="button" data-v="%s" aria-pressed="false">%s</button>' % (v, t)
                for v, t in (("light", "Light"), ("dark", "Dark"), ("dim", "Dim")))))


def theme_btn():
    """The single 36 px icon button: cycles Light, Dark, Dim; the icon shows the current theme."""
    sun = '<svg class="ic i-light" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="2.8"/><path d="M8 1.6v1.6M8 12.8v1.6M1.6 8h1.6M12.8 8h1.6M3.5 3.5l1.1 1.1M11.4 11.4l1.1 1.1M3.5 12.5l1.1-1.1M11.4 4.6l1.1-1.1"/></svg>'
    moon = '<svg class="ic i-dark" viewBox="0 0 16 16" aria-hidden="true"><path d="M13.2 9.6A5.6 5.6 0 016.4 2.8a5.6 5.6 0 106.8 6.8z"/></svg>'
    half = '<svg class="ic i-dim" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="5.6"/><path class="f" d="M8 2.4a5.6 5.6 0 010 11.2z"/></svg>'
    return '<button type="button" class="ib thb" aria-label="Theme: Light">%s%s%s</button>' % (sun, moon, half)


def head():
    return ('<div class="col rh"><span class="wm">Orbyn Recap</span>%s</div>' % theme_btn())


def foot():
    return ('<div class="col rfoot"><span>Public GitHub data only. Nothing is stored.</span>'
            '<a href="https://github.com/orbyn-dev" rel="noopener">orbyn-dev on GitHub</a></div>')


def user_field(uid, label, value="", invalid=False, focus=False, describedby=None, ph="username"):
    cls = "inp" + (" f" if focus else "") + (" inv" if invalid else "")
    extra = ' aria-invalid="true"' if invalid else ""
    if describedby:
        extra += ' aria-describedby="%s"' % describedby
    return ('<div class="uf"><label class="vh" for="%s">%s</label><span class="at" aria-hidden="true">@</span>'
            '<input class="%s" id="%s" type="text" value="%s" placeholder="%s" autocomplete="off" '
            'autocapitalize="none" spellcheck="false"%s></div>'
            % (uid, label, cls, uid, value, ph, extra))


def year_select(uid):
    opts = "".join('<option%s>%d</option>' % (" selected" if y == YEAR else "", y)
                   for y in range(YEAR, YEAR - 6, -1))
    return ('<div class="sel"><label class="vh" for="%s">Year</label><select class="inp" id="%s">%s</select>%s</div>'
            % (uid, uid, opts, icon("chev", "ic chev")))


def landing(p, v, name="", focus=False, compare=False, invalid=False, error=None, launch_focus=False, name2="", invalid2=False):
    """One landing-page scene. p is a unique id prefix, v is 'd' or 'p'."""
    errid = "%s-err" % p
    fields = user_field("%s-u1" % p, "GitHub username" if not compare else "First GitHub username",
                        name, invalid=invalid, focus=focus, describedby=errid if error else None)
    if compare:
        fields += user_field("%s-u2" % p, "Second GitHub username", name2, invalid=invalid2, describedby=errid if (error and invalid2) else None, ph="username")
    fields += year_select("%s-y" % p)
    fields += '<button type="submit" class="launch%s"%s>%s</button>' % (
        " f" if launch_focus else "", "" if (name and (name2 or not compare)) else " disabled", "Compare" if compare else "Launch")
    form = '<form class="rf" onsubmit="return false" novalidate><div class="fields">%s</div></form>' % fields

    sub = ""
    show_sample_link = not (error and error[0] == "no-token")
    if show_sample_link:
        sub += '<p class="or">Or <button type="button" class="lnk">watch a sample</button>.</p>'
    sub += ('<button type="button" class="lnk cmp" aria-expanded="%s">Compare two people%s</button>'
            % ("true" if compare else "false", icon("chev", "ic chev")))
    sub = '<div class="subs">%s</div>' % sub

    msg = ""
    if error:
        key, text, ic, action = error
        act = ""
        if action:
            act = '<button type="button" class="ghost">%s</button>' % action
        msg = ('<div class="errrow"><p class="err" id="%s" role="alert">%s<span>%s</span></p>%s</div>'
               % (errid, icon(ic, "ic err-ic"), text, act))

    main = ('<div class="col rm"><h3 class="hd">Your year on GitHub, one day at a time.</h3>'
            '<div class="slot"><div class="tagrow">%s</div>%s</div>%s%s%s</div>' % (TAG, cal_svg(), form, msg, sub))
    return '<div class="rc">%s%s%s</div>' % (head(), main, foot())


def loading(v):
    main = ('<div class="col rm mid"><div class="slot">%s</div>'
            '<p class="ld" role="status">Reading %d for @sample-person-example</p>'
            '<button type="button" class="ghost">Cancel</button></div>' % (row_svg(), YEAR))
    return '<div class="rc">%s%s%s</div>' % (head(), main, foot())


def pair(sid, builder, desktop=True, phone=True):
    out = '<div class="pair">'
    if desktop:
        out += ('<figure class="fr"><figcaption>Desktop, 1280 by 800</figcaption>'
                '<div class="frame d">%s</div></figure>' % builder("d"))
    if phone:
        out += ('<figure class="fr"><figcaption>Phone, 375 by 740</figcaption>'
                '<div class="frame p">%s</div></figure>' % builder("p"))
    return out + "</div>"


def section(sid, title, caption, body):
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage">%s</div></section>'
            % (sid, title, caption, body))


# ---------------------------------------------------------------- sections
ERRORS = [
    ("recap-error-not-found", "Error: user not found", "not-found",
     "We couldn't find that GitHub user.", "x", None, "sample-person-exampl", False,
     "The landing page after a lookup finds no such account. The typed name stays in the field and the message sits under the form in the danger colour with an icon. Nothing shakes."),
    ("recap-error-rate-limited", "Error: rate limited", "rate-limited",
     "GitHub is asking us to slow down. Try again in a few minutes.", "clock", "Try again", "sample-person-example", False,
     "The landing page when GitHub's rate limit is hit. The name is kept, the message sits under the form, and a ghost Try again button repeats the same request."),
    ("recap-error-no-token", "Error: no token", "no-token",
     "This server can't reach GitHub right now. Try the sample.", "lock", "Watch the sample", "sample-person-example", False,
     "The landing page when the server has no usable GitHub token. A ghost Watch the sample button replaces the Or watch a sample line so the sample is offered once."),
    ("recap-error-invalid-name", "Error: invalid name", "invalid-name",
     "Use a GitHub username: letters, numbers and single hyphens.", "x", None, "sample--person", True,
     "The landing page when the typed name cannot be a GitHub username. The input takes the danger border and is marked invalid for assistive tech. Launch stays enabled, so the person can submit again after fixing it."),
    ("recap-error-network", "Error: network", "network",
     "We couldn't reach the server. Check your connection.", "ban", "Try again", "sample-person-example", False,
     "The landing page when the browser cannot reach the server. The name is kept, the message sits under the form, and a ghost Try again button repeats the request."),
]


def states_board():
    def launch(label, cls="", dis=False):
        return '<button type="button" class="launch %s"%s>Launch</button>' % (cls, " disabled" if dis else "")

    def item(inner, name, note):
        return ('<div class="st-item">%s<div class="st-name">%s</div><div class="st-note">%s</div></div>'
                % (inner, name, note))

    def field(uid, cls, value, ph="username", extra=""):
        return ('<div class="uf"><label class="vh" for="%s">GitHub username</label><span class="at" aria-hidden="true">@</span>'
                '<input class="inp %s" id="%s" type="text" value="%s" placeholder="%s" autocomplete="off" spellcheck="false"%s></div>'
                % (uid, cls, uid, value, ph, extra))

    r1 = "".join([
        item(launch("d"), "Default", "Fill --hl, text --th-btn-text, radius 12, 44px tall."),
        item(launch("h", "h"), "Hover", "Opacity 0.88. No hover token exists for the accent fill, so it is derived."),
        item(launch("f", "f"), "Focus", "2px ring offset 2px in --th-text-title, keyboard focus only."),
        item(launch("a", "a"), "Pressed", "Opacity 0.72, no movement. Derived from the fill, like hover."),
        item(launch("x", "", True), "Disabled", "Name is empty: --th-on-10 fill, --th-text-hint text, no pointer."),
    ])
    r2 = "".join([
        item(field("st-i1", "", "", ), "Empty", "Placeholder in --th-input-placeholder, border --th-input-bd."),
        item(field("st-i2", "f", ""), "Focus", "Border --th-input-bd-focus plus a 2px ring offset 2px in --th-text-title."),
        item(field("st-i3", "", "sample-person-example"), "Filled", "Text in --th-input-text. Launch becomes enabled."),
        item(field("st-i4", "inv", "sample--person", extra=' aria-invalid="true"'), "Invalid",
             "Border --st-danger-fg. The message sits under the form, not in the field."),
    ])
    r3 = "".join([
        item('<button type="button" class="ghost">Try again</button>', "Ghost default", "--th-btn-ghost-bd and --th-btn-ghost-text, 40px tall."),
        item('<button type="button" class="ghost h">Try again</button>', "Ghost hover", "--th-btn-ghost-bd-hover, -text-hover and -bg-hover."),
        item('<button type="button" class="ghost f">Try again</button>', "Ghost focus", "Same 2px ring offset 2px."),
    ])
    return ('<div class="figure-wide"><figure class="fr"><figcaption>Desktop, 1280 wide</figcaption>'
            '<div class="frame d board"><div class="bd"><div class="st-h">Launch button</div><div class="st-row">%s</div>'
            '<div class="st-h">Username input</div><div class="st-row">%s</div>'
            '<div class="st-h">Ghost button</div><div class="st-row">%s</div></div></div></figure></div>'
            % (r1, r2, r3))


CSS = r"""
*,*::before,*::after{box-sizing:border-box}
html{font-synthesis:none}
:root{--sans:"Geist",system-ui,-apple-system,"Segoe UI",sans-serif;--mono:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace}
body{margin:0;background:var(--th-bg-page);color:var(--th-text-title);font-family:var(--sans);font-size:14px;line-height:1.5;-webkit-font-smoothing:antialiased;padding:32px max(16px,env(safe-area-inset-right,0px)) 72px max(16px,env(safe-area-inset-left,0px))}
button,input,select{font:inherit;color:inherit}
.wrap{max-width:1720px;margin:0 auto;display:flex;flex-direction:column;gap:56px}
.wrap>header{display:flex;flex-wrap:wrap;gap:20px 40px;align-items:flex-end;justify-content:space-between}
h1{font-size:28px;font-weight:500;margin:0;letter-spacing:-.02em;text-wrap:balance}
.lede{color:var(--th-text-body);margin:8px 0 0;max-width:62ch}
.pg{display:flex;flex-direction:column;gap:6px}.pg>span{font-size:13px;color:var(--th-text-muted)}
.tsw{display:inline-flex;gap:2px;padding:3px;border-radius:10px;border:1px solid var(--th-bd-default);background:var(--th-on-04)}
.tsw button{border:0;background:transparent;color:var(--th-text-body);font-size:13px;line-height:1;padding:7px 13px;border-radius:7px;cursor:pointer}
.tsw button[aria-pressed="true"]{background:var(--th-btn-bg);color:var(--th-btn-text)}
.tsw button:focus-visible,.lnk:focus-visible,.launch:focus-visible,.ghost:focus-visible,.inp:focus-visible{outline:2px solid var(--th-text-title);outline-offset:2px}
.idx{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px}
.idx a{color:var(--th-text-body);text-decoration:none}.idx a:hover{color:var(--th-text-title);text-decoration:underline}
section{display:flex;flex-direction:column;gap:14px;scroll-margin-top:24px}
section h2{font-size:20px;font-weight:500;margin:0;letter-spacing:-.01em}
section>p{margin:0;color:var(--th-text-body);max-width:76ch}
.stage{display:flex;flex-direction:column;gap:20px;overflow-x:auto;padding:2px}
.pair{display:flex;flex-wrap:wrap;gap:24px;align-items:flex-start}
.fr{margin:0;display:flex;flex-direction:column;gap:8px;flex:none}
.fr figcaption{font-size:12.5px;color:var(--th-text-muted)}
.note{font-size:12.5px;color:var(--th-text-muted);margin:0;max-width:80ch}
.inset{display:flex;flex-direction:column;gap:8px;align-items:flex-start;font-size:12.5px;color:var(--th-text-muted);padding:6px 4px}

/* ---- frames: the Recap screens, drawn with the Recap tokens ---- */
.frame{position:relative;overflow:hidden;background:var(--th-bg-page);color:var(--th-text-title);outline:1px solid var(--th-bd-default);outline-offset:-1px;border-radius:12px;font-size:15px;line-height:1.4;flex:none}
.frame.d{width:1280px;height:800px}
.frame.p{width:375px;height:740px}
.frame.board{height:auto;min-height:0}
.rc{display:flex;flex-direction:column;height:100%}
.col{width:100%;max-width:960px;margin:0 auto}
.p .col{padding:0 16px}
.rh{display:flex;align-items:center;justify-content:space-between;height:72px;flex:none}
.p .rh{height:60px}
.wm{font-size:17px;font-weight:500;letter-spacing:-.01em}
.rsw{background:transparent}
.rsw button{padding:7px 12px}
.rm{flex:1;display:flex;flex-direction:column;justify-content:center;min-height:0;padding-bottom:12px}
.hd{margin:0 0 36px;font-size:70px;line-height:1.05;letter-spacing:-.03em;font-weight:500;text-wrap:balance;max-width:14.5em}
.p .hd{font-size:36px;margin-bottom:24px}
.slot{margin-bottom:36px}
.p .slot{margin-bottom:24px}
svg.cal{display:block;width:100%;height:auto}
.l0,.l1,.l2,.l3,.l4,.sh{fill:var(--cell-ink)}
.l0{fill-opacity:var(--cell-ghost-alpha)}
.l1{fill-opacity:.30}.l2{fill-opacity:.52}.l3{fill-opacity:.76}.l4{fill-opacity:1}
.hl{fill:var(--hl);fill-opacity:1}
.tag{display:inline-flex;align-items:center;height:24px;padding:0 10px;border-radius:999px;background:var(--th-on-08);color:var(--th-text-body);font-size:14px;line-height:1;white-space:nowrap}
.tagrow{display:flex;height:24px;margin-bottom:8px}
.rf{margin:0}
.fields{display:flex;gap:12px;align-items:center}
.p .fields{flex-wrap:wrap;gap:8px}
.uf{position:relative;flex:1 1 0;min-width:0}
.p .uf{flex:1 1 100%}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.at{position:absolute;left:14px;top:0;height:44px;display:flex;align-items:center;color:var(--th-text-muted);pointer-events:none}
.inp{display:block;width:100%;height:44px;border-radius:12px;border:1px solid var(--th-input-bd);background:var(--th-input-bg);color:var(--th-input-text);font-size:16px;padding:0 14px;margin:0}
.uf .inp{padding-left:32px}
.inp::placeholder{color:var(--th-input-placeholder);opacity:1}
.inp:focus,.inp.f{background:var(--th-input-bg-focus,var(--th-input-bg));border-color:var(--th-input-bd-focus);outline:2px solid var(--th-text-title);outline-offset:2px}
.inp.inv{border-color:var(--st-danger-fg)}
.sel{position:relative;width:112px;flex:none}
.sel select{appearance:none;-webkit-appearance:none;padding-right:34px;font-family:var(--mono);font-size:15px;cursor:pointer}
.chev{position:absolute;right:12px;top:50%;margin-top:-7px;width:14px;height:14px;color:var(--th-text-muted);pointer-events:none}
.ic{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;flex:none}
.launch{height:44px;min-width:112px;padding:0 24px;border:0;border-radius:12px;background:var(--hl);color:var(--th-btn-text);font-size:15px;font-weight:500;cursor:pointer;flex:none}
.p .launch{flex:1}
.launch:hover:not(:disabled),.launch.h{opacity:.88}
.launch:active:not(:disabled),.launch.a{opacity:.72}
.launch.f{outline:2px solid var(--th-text-title);outline-offset:2px}
.launch:disabled{background:var(--th-on-10);color:var(--th-text-hint);cursor:not-allowed}
.ghost{height:40px;padding:0 16px;border-radius:12px;border:1px solid var(--th-btn-ghost-bd);background:transparent;color:var(--th-btn-ghost-text);font-size:14px;cursor:pointer;flex:none}
.ghost:hover,.ghost.h{border-color:var(--th-btn-ghost-bd-hover);color:var(--th-btn-ghost-text-hover);background:var(--th-btn-ghost-bg-hover)}
.ghost.f{outline:2px solid var(--th-text-title);outline-offset:2px}
.errrow{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin-top:16px}
.err{display:flex;align-items:flex-start;gap:8px;margin:0;color:var(--st-danger-fg);font-size:15px;line-height:1.4}
.err-ic{margin-top:2px}
.subs{display:flex;flex-wrap:wrap;align-items:center;gap:6px 24px;margin-top:16px;color:var(--th-text-body)}
.or{margin:0}
.lnk{display:inline-flex;align-items:center;gap:4px;border:0;background:none;padding:0;color:var(--th-text-body);font-size:15px;text-decoration:underline;text-underline-offset:3px;text-decoration-color:var(--th-on-30);cursor:pointer;border-radius:4px}
.lnk:hover{color:var(--th-text-title);text-decoration-color:currentColor}
.cmp .chev{position:static;margin:0;width:14px;height:14px;color:inherit}
.cmp[aria-expanded="true"] .chev{transform:rotate(180deg)}
.rfoot{display:flex;justify-content:space-between;align-items:center;gap:16px;height:64px;flex:none;font-size:14px;color:var(--th-text-muted)}
.rfoot a{color:var(--th-text-body);text-underline-offset:3px;text-decoration-color:var(--th-on-30)}
.p .rfoot{flex-direction:column;align-items:flex-start;justify-content:center;gap:2px;height:72px}
.mid{align-items:stretch}
.mid .slot{margin-bottom:28px}
.ld{margin:0 0 20px;font-size:18px;color:var(--th-text-body)}
.mid .ghost{align-self:flex-start}
.p .mid .ld{font-size:16px}

/* ---- states board ---- */
.bd{padding:40px 48px 48px;display:flex;flex-direction:column;gap:20px}
.st-h{font-size:20px;font-weight:500;letter-spacing:-.01em;margin-top:12px}
.st-h:first-child{margin-top:0}
.st-row{display:flex;gap:32px;align-items:flex-start}
.st-item{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:8px;align-items:flex-start}
.st-item .uf{width:100%;flex:none}
.st-name{font-size:14px;color:var(--th-text-title)}
.st-note{font-size:13px;color:var(--th-text-muted);max-width:30ch}
.mono{font-family:var(--mono)}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
"""

SCRIPT = """
(function(){
  var root=document.documentElement,KEY='orbyn-recap-designs-theme';
  function set(v,save){
    root.dataset.theme=v;
    document.querySelectorAll('.tsw button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===v))});
    if(save){try{localStorage.setItem(KEY,v)}catch(e){}}
  }
  var s=null;try{s=localStorage.getItem(KEY)}catch(e){}
  if(s!=='light'&&s!=='dark'&&s!=='dim'){
    var r=root.dataset.theme;
    s=(r==='light'||r==='dark'||r==='dim')?r:(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
  }
  set(s,false);
  document.addEventListener('click',function(e){var b=e.target.closest('.tsw button');if(b)set(b.dataset.v,true)});
})();
"""


# ================================================================ pass 2: the story
import math

HANDLE = "sample-person-example"
PERSON = "Sample Person"
N_SEG = 11  # ten scenes plus the summary that pass 3 adds
SEGS = {"d": None, "p": None}  # a story with a different count per view (the comparison skips In depth on phone)


def nseg(v):
    return SEGS[v] or N_SEG

WD = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
WDF = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONF = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
        "October", "November", "December"]


def dow(i):
    return (i + OFFSET) % 7


def date_of(i):
    return START + datetime.timedelta(days=i)


def g(x):
    return "%g" % round(x, 1)


def g2(x):
    return "%g" % round(x, 2)


# ---- aggregates from the one sample year
WD_DAYS, WD_TOT = [0] * 7, [0] * 7
MO_DAYS, MO_TOT = [0] * 12, [0] * 12
WD_LV = [[] for _ in range(7)]
MO_LV = [[] for _ in range(12)]
WD_IT = [[] for _ in range(7)]  # (count, level) per active day, in date order
MO_IT = [[] for _ in range(12)]
for _i, _c in enumerate(COUNTS):
    if _c:
        _w, _m = dow(_i), date_of(_i).month - 1
        WD_DAYS[_w] += 1
        WD_TOT[_w] += _c
        MO_DAYS[_m] += 1
        MO_TOT[_m] += _c
        WD_LV[_w].append(LEVELS[_i])
        MO_LV[_m].append(LEVELS[_i])
        WD_IT[_w].append((_c, LEVELS[_i]))
        MO_IT[_m].append((_c, LEVELS[_i]))
BUSY_I = (BUSIEST - START).days
# "Busiest" means most contributions (the sum of the day counts); active days are the secondary line.
BUSY_WD = WD_TOT.index(max(WD_TOT))
BUSY_MO = MO_TOT.index(max(MO_TOT))
# Bar scale shared by every bar of a chart: one square stands for BAR_UNIT contributions.
# Rule: squares = floor(total / BAR_UNIT + 0.5), at least 1. The square at contribution position
# (i + 0.5) * BAR_UNIT takes the ink of the active day that position falls in (days in date order),
# so squares keep their quartile inks and the busiest day stays solid --hl where it falls in a bar.
BAR_UNIT = 8


def bar_cells(items):
    total = sum(c for c, _ in items)
    n = max(1, int(total / BAR_UNIT + 0.5)) if total else 0
    out, k, acc = [], 0, items[0][0] if items else 0
    for i in range(n):
        pos = (i + 0.5) * BAR_UNIT
        while k < len(items) - 1 and pos >= acc:
            k += 1
            acc += items[k][0]
        out.append(items[k][1])
    return out
TOTAL = sum(COUNTS)
COMMITS = round(TOTAL * 0.78)


def longest_streak():
    best, cur, bs, s0 = 0, 0, 0, 0
    for i, c in enumerate(COUNTS):
        if c:
            if cur == 0:
                s0 = i
            cur += 1
            if cur > best:
                best, bs = cur, s0
        else:
            cur = 0
    return bs, best


STREAK_I, STREAK_N = longest_streak()
STREAK_SET = set(range(STREAK_I, STREAK_I + STREAK_N))


def md(i):
    d = date_of(i)
    return "%s %d" % (MON[d.month - 1], d.day)


def num(n):
    return "{:,}".format(n)


def lr(weights, total):
    """Largest remainder allocation of total across weights."""
    s = float(sum(weights))
    raw = [w * total / s for w in weights]
    out = [int(x) for x in raw]
    rest = total - sum(out)
    order = sorted(range(len(weights)), key=lambda k: (-(raw[k] - out[k]), k))
    for k in order[:rest]:
        out[k] += 1
    return out


LANGS = [("TypeScript", "#3178c6", 5230), ("Rust", "#dea584", 2410), ("Python", "#3572a5", 1560),
         ("Go", "#00add8", 1120), ("JavaScript", "#f1e05a", 870)]
LANG_CELLS = lr([w for _, _, w in LANGS], ACTIVE)
LANG_SHARE = lr([w for _, _, w in LANGS], 100)
REPOS = [("%s/atlas-ui" % HANDLE, "TypeScript", "#3178c6", 412), ("%s/tidepool" % HANDLE, "Rust", "#dea584", 268),
         ("%s/notebook-sync" % HANDLE, "Python", "#3572a5", 171), ("%s/relay" % HANDLE, "Go", "#00add8", 96),
         ("%s/site" % HANDLE, "JavaScript", "#f1e05a", 54)]
TOGETHER = [("pull requests", 130), ("reviews", 200), ("issues", 40)]
PERSONA_TITLE = "Long streak" if STREAK_N >= 40 else "Steady"
PERSONAS = [("Steady", "You showed up almost every day."), ("Reviewer", "You reviewed more than you opened."),
            ("Weekend builder", "You did your best work when the week went quiet."),
            ("Long streak", "Once you started, you kept going for weeks."),
            ("Big day", "One day outweighed the rest."),
            ("Explorer", "You moved between projects and kept finding new ground."),
            ("Quiet year", "A quiet year. Next year is yours.")]
PERSONA_LINE = dict(PERSONAS)[PERSONA_TITLE]


def levels2(counts):
    """Quartile levels for any year; the busiest day is hl."""
    top = counts.index(max(counts))
    act = sorted(c for i, c in enumerate(counts) if c and i != top)
    q = [act[int(len(act) * f)] for f in (0.25, 0.5, 0.75)] if act else [1, 1, 1]
    out = []
    for i, c in enumerate(counts):
        if i == top:
            out.append("hl")
        elif c == 0:
            out.append("l0")
        else:
            out.append("l1" if c <= q[0] else "l2" if c <= q[1] else "l3" if c <= q[2] else "l4")
    return out


def persona_counts(kind):
    r = LCG({"Steady": 11, "Reviewer": 12, "Weekend builder": 13, "Long streak": 14, "Big day": 15,
             "Explorer": 16, "Quiet year": 17}[kind])
    if kind == "Long streak":
        return list(COUNTS)
    out = []
    for i in range(NDAYS):
        d = dow(i)
        v, w = r.next(), r.next()
        if kind == "Steady":
            c = 1 + int(v * 9) if v < 0.92 else 0
        elif kind == "Reviewer":
            c = 1 + int(w * 7) if v < 0.58 else 0
        elif kind == "Weekend builder":
            c = (4 + int(w * 16)) if (d in (0, 6) and v < 0.85) else ((1 + int(w * 3)) if v < 0.22 else 0)
        elif kind == "Big day":
            c = 1 + int(w * 4) if v < 0.33 else 0
        elif kind == "Explorer":
            c = 1 + int(w * w * 30) if v < 0.5 else 0
        else:
            c = 1 + int(w * 3) if v < 0.11 else 0
        out.append(c)
    if kind == "Big day":
        out[200] = 140
    return out


# ---- geometry per frame size
VP = {
    "d": dict(W=1280, H=800, gut=64, stage=1120, head=70, fig=220, disp=115, chrome=72, padb=28,
              gap_w=32, gap_c=16, eb_gap=12, bar_top=20, bar_btn=10),
    "p": dict(W=375, H=740, gut=19, stage=337, head=36, fig=96, disp=56, chrome=64, padb=20,
              gap_w=20, gap_c=12, eb_gap=8, bar_top=16, bar_btn=6),
}


def cell(x, y, p, cls=None, fill=None):
    s = round(p * 0.84, 2)
    a = ' class="%s"' % cls if cls else ""
    f = ' fill="%s"' % fill if fill else ""
    return '<rect%s x="%s" y="%s" width="%s" height="%s" rx="%s"%s/>' % (a, g(x), g(y), g2(s), g2(s), g2(p * 0.12), f)


def svg(w, h, inner, label, cls="fld"):
    return ('<svg class="%s" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>'
            % (cls, w, h, w, h, label, inner))


def est_lines(text, size, width, k=0.47):
    return max(1, int(math.ceil(len(text) * size * k / width)))


class Body:
    def __init__(self, v):
        self.v = v
        self.items = []

    def add(self, name, html, h, gap=0):
        self.items.append((name, html, h, gap))

    def total(self):
        return (sum(h for _, _, h, _ in self.items) + sum(gp for *_, gp in self.items[:-1]))

    def fixed(self):
        return self.total() + (self.items[-1][3] if False else 0)


def rem(v, b):
    """Height left after the blocks placed so far, including the gap after the last one."""
    return avail(v) - b.total() - (b.items[-1][3] if b.items else 0)


def avail(v):
    P = VP[v]
    return P["H"] - P["chrome"] - P["padb"]


def eyebrow(v, text):
    return text, 20, VP[v]["eb_gap"]


def story_inner(v, k, body, hint=False, overlay=False):
    P = VP[v]
    av = avail(v)
    tot = body.total()
    assert tot <= av, "scene overflows: %s %s %d > %d" % (v, [i[0] for i in body.items], tot, av)
    pad = (av - tot) // 2
    segs = "".join('<span class="sg"><i style="width:%s"></i></span>' % ("100%" if n < k else "60%" if n == k else "0")
                   for n in range(1, nseg(v) + 1))
    items, y = "", P["chrome"] + pad
    boxes = []
    for idx, (name, html, h, gp) in enumerate(body.items):
        last = idx == len(body.items) - 1
        items += '<div class="bk" style="height:%dpx;margin-bottom:%dpx">%s</div>' % (h, 0 if last else gp, html)
        boxes.append((name, y, h))
        y += h + gp
    chrome = ('<div class="sch" style="height:%dpx;padding-top:%dpx">'
              '<div class="seg" role="progressbar" aria-label="Story progress" aria-valuemin="1" aria-valuemax="%d" aria-valuenow="%d">%s</div>'
              '<div class="sbt" style="margin-top:%dpx"><span class="tag">Sample data</span><span class="sp"></span>%s'
              '<button type="button" class="ib" aria-label="Pause">%s</button>'
              '<button type="button" class="ib" aria-label="Close">%s</button></div></div>'
              % (P["chrome"], P["bar_top"], nseg(v), k, segs, P["bar_btn"], theme_btn(), ico_pause(), ico_close()))
    out = ('<div class="st" style="padding:0 %dpx"><div class="sin">%s<div class="sb" style="height:%dpx;padding-top:%dpx">%s</div></div>%s</div>'
           % (P["gut"], chrome, av, pad, items,
              '<div class="hint">Tap or press &rarr; to continue</div>' if hint else ""))
    if overlay:
        ov = ""
        P_ = P
        side = (P["W"] - P["stage"]) // 2
        ov += '<div class="ov" style="top:0;height:%dpx;left:%dpx;right:%dpx"><b>chrome %d</b></div>' % (
            P["chrome"], side, side, P["chrome"])
        for name, yy, h in boxes:
            ov += '<div class="ov" style="top:%dpx;height:%dpx;left:%dpx;right:%dpx"><b>%s %d</b></div>' % (
                yy, h, side, side, name, h)
        out += ov
    return out, boxes, tot, pad


def ico(path):
    return '<svg class="ic" viewBox="0 0 16 16" aria-hidden="true">%s</svg>' % path


def ico_pause():
    return ico('<path d="M5.5 3.5v9M10.5 3.5v9"/>')


def ico_play():
    return ico('<path d="M5 3.4l7 4.6-7 4.6z"/>')


def ico_close():
    return ico('<path d="M4 4l8 8M12 4l-8 8"/>')


def frame_story(v, k, body, **kw):
    inner, boxes, tot, pad = story_inner(v, k, body, **kw)
    return '<div class="frame %s story">%s</div>' % (v, inner), boxes, tot


def text_block(cls, text, h):
    return '<p class="%s" style="height:%dpx">%s</p>' % (cls, h, text)


def head_block(v, text, lines=None):
    P = VP[v]
    n = lines or est_lines(text, P["head"], P["stage"])
    h = int(round(P["head"] * 1.05 * n))
    return '<h3 class="t-head" style="height:%dpx">%s</h3>' % (h, text), h


def fig_block(v, text):
    P = VP[v]
    return '<p class="t-fig" style="height:%dpx;font-size:%dpx">%s</p>' % (P["fig"], P["fig"], text), P["fig"]


def disp_block(v, text, lines=1):
    P = VP[v]
    h = P["disp"] * lines
    return '<h3 class="t-disp" style="height:%dpx;font-size:%dpx">%s</h3>' % (h, P["disp"], text), h


def lede_block(text, lines=1):
    return '<p class="t-lede" style="height:%dpx">%s</p>' % (26 * lines, text), 26 * lines


def cap_block(text, lines=1, cls="t-cap"):
    return '<p class="%s" style="height:%dpx">%s</p>' % (cls, 20 * lines, text), 20 * lines


def budget(v, body, reserve_gap):
    """Height left for a field once the other blocks and the gap before it are placed."""
    used = body.total() + reserve_gap
    return avail(v) - used


# ---------------------------------------------------------------- fields
def month_grids(v, W):
    cols, rows = (6, 2) if v == "d" else (3, 4)
    p = W / (cols * 7 + (cols - 1) * 2)
    gx = 2 * p
    mh = 6 * p
    out = []
    for m in range(12):
        c, r = m % cols, m // cols
        ox, oy = c * (7 * p + gx), r * (mh + 2 * p)
        first = datetime.date(YEAR, m + 1, 1)
        fi = (first - START).days
        nd = (datetime.date(YEAR + (m == 11), (m + 1) % 12 + 1, 1) - first).days
        for d in range(nd):
            i = fi + d
            slot = dow(i) + d  # offset by the month's first weekday
            slot = (first.weekday() + 1) % 7 + d
            out.append(cell(ox + (slot % 7) * p, oy + (slot // 7) * p, p, LEVELS[i]))
    H = int(math.ceil(rows * mh + (rows - 1) * 2 * p))
    return svg(int(W), H, "".join(out), "Twelve month grids of the sample year, one square per day"), H


HALF = (datetime.date(YEAR, 7, 1) - START).days  # first day of the second half-year


def half_pos(i, p, hgrid, gap):
    """Cell position when the year is two stacked half-years of 27 columns."""
    col, row = (i + OFFSET) // 7, (i + OFFSET) % 7
    if i < HALF:
        return col * p, row * p
    return (col - 26) * p, hgrid + gap + row * p


def total_calendar(v, W):
    if v == "p":
        p = W / 26.84
        hg, gap = 6.84 * p, 16
        out = []
        for i, lv in enumerate(LEVELS):
            x, y = half_pos(i, p, hg, gap)
            out.append(cell(x, y, p, lv))
        H = int(math.ceil(2 * hg + gap))
        return svg(int(W), H, "".join(out), "Sample year as two stacked half-years, January to June above July to December, one square per day"), H
    p = W / 52.84
    H = int(math.ceil(6.84 * p))
    inner = '<use href="#cal-cells" transform="scale(%.4f)"/>' % (p / 10)
    return svg(int(W), H, inner, "Sample year as 53 columns by 7 rows of squares"), H


def iso_view(W, H, yaw, pitch, hmax=9.0, top=0, leader=False, counts=None, lvls=None, mx=None, pre="d"):
    psi, el = math.radians(yaw), math.radians(pitch)
    sp, cp = math.sin(el), math.cos(el)
    sy_, cy_ = math.sin(psi), math.cos(psi)
    counts = COUNTS if counts is None else counts
    lvls = LEVELS if lvls is None else lvls
    mx = mx or max(counts)

    def pr(x, y, z):
        dx, dy = x - 26.5, y - 3.5
        return (dx * cy_ - dy * sy_, (dx * sy_ + dy * cy_) * sp - z * cp)

    items = []
    ins = 0.06
    for i, c in enumerate(counts):
        col, row = (i + OFFSET) // 7, (i + OFFSET) % 7
        depth = (col + 0.5 - 26.5) * sy_ + (row + 0.5 - 3.5) * cy_
        items.append((depth, i, col, row, hmax * math.sqrt(c / mx) if c else 0.0))
    items.sort(key=lambda t: (t[0], t[1]))
    faces = []  # (cls, pts)
    pts_all = []
    topc = None
    for depth, i, col, row, h in items:
        x0, x1, y0, y1 = col + ins, col + 1 - ins, row + ins, row + 1 - ins
        lv = lvls[i]
        k = {"l0": "0", "l1": "1", "l2": "2", "l3": "3", "l4": "4", "hl": "h"}[lv]
        quad = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        sides = []
        if h > 0:
            for nx, ny, p0, p1 in ((1, 0, (x1, y0), (x1, y1)), (-1, 0, (x0, y0), (x0, y1)),
                                   (0, 1, (x0, y1), (x1, y1)), (0, -1, (x0, y0), (x1, y0))):
                yr = nx * sy_ + ny * cy_
                if yr > 1e-6:
                    sides.append((yr, p0, p1))
            sides.sort(key=lambda s: -s[0])
            for n, (yr, p0, p1) in enumerate(sides[:2]):
                poly = [pr(p0[0], p0[1], 0), pr(p1[0], p1[1], 0), pr(p1[0], p1[1], h), pr(p0[0], p0[1], h)]
                faces.append(("%s%s%s" % (pre, k, "ab"[n]), poly))
                pts_all += poly
        tp = [pr(x, y, h) for x, y in quad]
        faces.append(("%s%st" % (pre, k), tp))
        pts_all += tp
        if i == BUSY_I:
            topc = (sum(p[0] for p in tp) / 4, sum(p[1] for p in tp) / 4)
    minx, maxx = min(p[0] for p in pts_all), max(p[0] for p in pts_all)
    miny, maxy = min(p[1] for p in pts_all), max(p[1] for p in pts_all)
    m = 4
    s = min((W - 2 * m) / (maxx - minx), (H - top - 2 * m) / (maxy - miny))
    ox = (W - (maxx - minx) * s) / 2 - minx * s
    oy = top + ((H - top) - (maxy - miny) * s) / 2 - miny * s
    paths = []
    for cls, poly in faces:
        d = "M" + "L".join("%s %s" % (g(x * s + ox), g(y * s + oy)) for x, y in poly) + "Z"
        paths.append('<path class="%s" d="%s"/>' % (cls, d))
    inner = '<g class="iso">%s</g>' % "".join(paths)
    if leader:
        lx, ly = topc[0] * s + ox, topc[1] * s + oy
        label = "%s, %s · %d" % (WD[dow(BUSY_I)], md(BUSY_I), COUNTS[BUSY_I])
        tx = min(max(lx, 66), W - 66)
        inner += ('<line class="ld-line" x1="%s" y1="%s" x2="%s" y2="%s"/><text class="tt" x="%s" y="14" text-anchor="middle" font-size="14">%s</text>'
                  % (g(lx), 22, g(lx), g(ly - 3), g(tx), label))
    return inner


PHONE_VIEW = (-55, 50)
PHONE_HMAX = 9.0


def iso_field(v, W, H):
    yaw, pit = (-30, 45) if v == "d" else PHONE_VIEW
    inner = iso_view(W, H, yaw, pit, hmax=9.0 if v == "d" else PHONE_HMAX, top=36, leader=True)
    return svg(int(W), int(H), inner, "Isometric view of the sample year, one column per day, height by square root of contributions"), int(H)


def stack_field(v, W, H, groups, labels, hl, cols, gapf, info):
    n = len(groups)
    maxn = max(len(x) for x in groups)
    rows_max = int(math.ceil(maxn / cols))
    top, axis = 52, 28
    p = min(W / (n * cols + (n - 1) * gapf), (H - top - axis) / rows_max)
    bw, gap = cols * p, gapf * p
    x0 = (W - (n * bw + (n - 1) * gap)) / 2
    yb = top + rows_max * p
    out = []
    fs = 14 if v == "d" else 12
    for b, grp in enumerate(groups):
        bx = x0 + b * (bw + gap)
        for j, lv in enumerate(grp):
            c, r = j % cols, j // cols
            cls = ("k" + lv[1]) if (b == hl) else lv
            if b == hl and lv == "hl":
                cls = "k4"
            out.append(cell(bx + c * p, yb - (r + 1) * p, p, cls))
        on = b == hl
        out.append('<text class="mn %s" x="%s" y="%s" text-anchor="middle" font-size="%d">%s</text>'
                   % ("tt" if on else "tmu", g(bx + bw / 2), g(yb + 20), fs, labels[b]))
        if on:
            top_y = yb - int(math.ceil(len(grp) / cols)) * p
            out.append('<text class="mn tt" x="%s" y="%s" text-anchor="middle" font-size="%d">%s</text>'
                       % (g(bx + bw / 2), g(top_y - 28), fs, info[0]))
            out.append('<text class="mn tmu" x="%s" y="%s" text-anchor="middle" font-size="%d">%s</text>'
                       % (g(bx + bw / 2), g(top_y - 8), fs - 1, info[1]))
    Hh = int(math.ceil(yb + axis))
    return Hh, out, p


def streak_two(v, W):
    p = W / 26.84
    hg, gap = 6.84 * p, 36
    out = []
    for i in range(NDAYS):
        if i == BUSY_I:
            continue
        x, y = half_pos(i, p, hg, gap)
        out.append(cell(x, y, p, "l4" if i in STREAK_SET else "l0"))
    x, y = half_pos(BUSY_I, p, hg, gap)
    sz = p * 0.84 * 1.7
    cx, cy = x + p * 0.42, y + p * 0.42
    out.append('<rect class="hl" x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (g(cx - sz / 2), g(cy - sz / 2), g2(sz), g2(sz), g2(p * 0.2)))
    fs = 11
    end_pad = 0
    for idx in (STREAK_I, STREAK_I + STREAK_N - 1):
        x, y = half_pos(idx, p, hg, gap)
        base = (hg if idx < HALF else 2 * hg + gap)
        cx = x + p * 0.42
        out.append('<line class="lead" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (g(cx), g(base + 3), g(cx), g(base + 11)))
        out.append('<text class="tt mn" x="%s" y="%s" text-anchor="middle" font-size="%d">%s</text>' % (g(cx), g(base + 11 + fs + 4), fs, md(idx)))
        if idx >= HALF:
            end_pad = 30
    H = int(math.ceil(2 * hg + gap + end_pad))
    return svg(int(W), H, "".join(out), "Sample year as two stacked half-years with the longest streak in ink and the busiest day in the highlight colour"), H


def streak_calendar(v, W):
    if v == "p":
        return streak_two(v, W)
    p = W / 52.84
    out = []
    for i, lv in enumerate(LEVELS):
        col, row = (i + OFFSET) // 7, (i + OFFSET) % 7
        if i == BUSY_I:
            continue
        out.append(cell(col * p, row * p, p, "l4" if i in STREAK_SET else "l0"))
    # busiest day at 1.7x, on top, centred on its own cell
    col, row = (BUSY_I + OFFSET) // 7, (BUSY_I + OFFSET) % 7
    s = p * 0.84 * 1.7
    cx, cy = col * p + p * 0.42, row * p + p * 0.42
    out.append('<rect class="hl" x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (g(cx - s / 2), g(cy - s / 2), g2(s), g2(s), g2(p * 0.2)))
    grid_h = 6.84 * p
    fs = 14 if v == "d" else 11
    lab = []
    for idx, anchor in ((STREAK_I, "start"), (STREAK_I + STREAK_N - 1, "end")):
        c = (idx + OFFSET) // 7
        x = c * p + p * 0.42
        lab.append('<line class="lead" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (g(x), g(grid_h + 3), g(x), g(grid_h + 11)))
        lab.append('<text class="tt mn" x="%s" y="%s" text-anchor="%s" font-size="%d">%s</text>'
                   % (g(x + (0 if anchor == "start" else 0)), g(grid_h + 11 + fs + 4), "middle", fs, md(idx)))
    H = int(math.ceil(grid_h + 11 + fs + 8))
    return svg(int(W), H, "".join(out) + "".join(lab), "Sample year with the longest streak in ink and the busiest day in the highlight colour"), H


def waffle(v, W, H):
    cols, rows = (37, 10) if v == "d" else (19, 20)
    p = min(W / cols, H / rows)
    seq = []
    for (name, colr, _), n in zip(LANGS, LANG_CELLS):
        seq += [colr] * n
    seq += [None] * (NDAYS - len(seq))
    out = []
    for i, colr in enumerate(seq):
        c, r = i // rows, i % rows
        out.append(cell(c * p, r * p, p, None if colr else "l0", colr))
    w, h = cols * p, rows * p
    return svg(int(W), int(math.ceil(h)), '<g transform="translate(%s 0)">%s</g>' % (g((W - w) / 2), "".join(out)),
               "Waffle of the sample year, days grouped by language"), int(math.ceil(h))


def legend(v):
    items = "".join('<span class="lg"><i style="background:%s"></i>%s<b class="mn">%d%%</b></span>' % (c, n, sh)
                    for (n, c, _), sh in zip(LANGS, LANG_SHARE))
    return '<div class="legend">%s</div>' % items


def together_field(v, W, H):
    P = VP[v]
    cols_n = 3
    gx = 48 if v == "d" else 12
    cw = (W - 2 * gx) / 3
    unit = 10
    cap = 21
    gc, gr = 7, 3
    p = cw / gc
    fs = P["head"]
    out = []
    ytop = 0
    for b, (name, n) in enumerate(TOGETHER):
        x0 = b * (cw + gx)
        out.append('<text class="tt" x="%s" y="%s" font-size="%d" font-weight="500" letter-spacing="-0.03em">%d</text>'
                   % (g(x0), g(fs * 0.85), fs, n))
        out.append('<text class="tmu" x="%s" y="%s" font-size="15">%s</text>' % (g(x0), g(fs + 22), name))
        gy = fs + 22 + (28 if v == "d" else 20)
        full = n // unit
        for j in range(cap):
            c, r = j % gc, j // gc
            out.append(cell(x0 + c * p, gy + r * p, p, "l4" if j < full else "l0"))
    Hh = int(math.ceil(fs + 22 + (28 if v == "d" else 20) + gr * p))
    return svg(int(W), Hh, "".join(out), "Three grids of squares: pull requests, reviews and issues on one shared unit"), Hh


def repos_field(v, W, H):
    cap = 42 if v == "d" else 21
    unit = 10 if v == "d" else 20
    out = []
    if v == "d":
        left, right = 300, 90
        p = (W - left - right) / cap
        rh = min(84, (H) / 5)
        for i, (name, lang, colr, n) in enumerate(REPOS):
            y = i * rh
            full = min(cap, int(round(n / float(unit))))
            out.append('<text class="tt" x="0" y="%s" font-size="15" font-weight="500">%s</text>' % (g(y + 20), name))
            out.append('<text class="tmu" x="0" y="%s" font-size="15">%s</text>' % (g(y + 42), lang))
            for j in range(cap):
                out.append(cell(left + j * p, y + 22 - p * 0.42, p, None if j < full else "l0", colr if j < full else None))
            out.append('<text class="tt mn" x="%s" y="%s" text-anchor="end" font-size="15">%d</text>' % (g(W), g(y + 27), n))
        Hh = int(rh * 5)
    else:
        right = 36
        p = (W - right) / cap
        rh = min(76, H / 5)
        for i, (name, lang, colr, n) in enumerate(REPOS):
            y = i * rh
            full = min(cap, int(round(n / float(unit))))
            out.append('<text class="tt" x="0" y="%s" font-size="15" font-weight="500">%s</text>' % (g(y + 16), name))
            out.append('<text class="tmu" x="%s" y="%s" text-anchor="end" font-size="15">%s</text>' % (g(W), g(y + 16), lang))
            for j in range(cap):
                out.append(cell(j * p, y + 28, p, None if j < full else "l0", colr if j < full else None))
            out.append('<text class="tt mn" x="%s" y="%s" text-anchor="end" font-size="15">%d</text>' % (g(W), g(y + 28 + p + 6) if False else g(y + 40), n))
        Hh = int(rh * 5)
    return svg(int(W), Hh, "".join(out), "Five repositories as runs of squares, one square per %d commits" % unit), Hh


def sorted_grid(counts, cols, rows, p, ox=0, oy=0, merged=False):
    lv = levels2(counts)
    order = sorted(range(len(counts)), key=lambda i: (-counts[i], i))
    cells = []
    for n, i in enumerate(order):
        c, r = n % cols, n // cols
        cells.append((ox + c * p, oy + r * p, lv[i]))
    if merged:
        by = {}
        s = p * 0.84
        for x, y, cl in cells:
            by.setdefault(cl, []).append("M%s %sh%svh-%sz" % (g(x), g(y), g(s), g(s)) if False else "M%s %sh%sv%sh-%sz" % (g(x), g(y), g(s), g(s), g(s)))
        return "".join('<path class="%s" d="%s"/>' % (cl, "".join(d)) for cl, d in by.items())
    return "".join(cell(x, y, p, cl) for x, y, cl in cells)


# ---------------------------------------------------------------- scenes
ANIM = {
    "01": "Cells assemble month by month with a wave spread of 900 ms. The display title rises 18px over 420 ms.",
    "02": "The odometer rolls each digit column over 1200 to 1500 ms. Cells recolour over about 330 ms.",
    "03": "Columns rise on the field spring (stiffness 140, damping 22) in wave order. It never rotates on its own; on release it springs to the nearest snap view (desktop -30, 0, 30; phone -55, -30, 0 degrees).",
    "04": "Cells regroup into bars on the field spring with a wave spread of 520 ms. The busiest total counts up over 900 to 1100 ms.",
    "05": "Cells regroup into bars on the field spring with a wave spread of 520 ms. The busiest total counts up over 900 to 1100 ms.",
    "06": "Streak cells take ink 1 in day order with a wave spread of 520 ms; the busiest day lifts to 1.7 times. The figure rolls over 1200 to 1500 ms.",
    "07": "Days regroup into language blocks with a wave spread of 700 ms. Shares count up over 900 to 1100 ms.",
    "08": "Stats count up over 900 to 1100 ms. Squares appear on the field spring, with spare squares fading in last.",
    "09": "Bars grow square by square with a wave spread of 520 ms. Counts count up over 900 to 1100 ms.",
    "10": "Days sort into place with a wave spread of 1100 ms. The display title rises 18px over 420 ms.",
}


def scene_hello(v):
    P, b = VP[v], Body(v)
    html, h = disp_block(v, PERSON, 1 if v == "d" else 2)
    b.add("display", html, h, 8)
    html, h = lede_block("@%s · 2026 on GitHub" % HANDLE, 1 if v == "d" else 2)
    b.add("lede", html, h, P["gap_w"])
    cap, ch = cap_block("Every square is one day of your year.")
    fixed = ch + P["gap_c"]
    f, fh = month_grids(v, P["stage"])
    b.add("field", f, fh, P["gap_c"])
    b.add("caption", cap, ch)
    return b


def scene_total(v):
    P, b = VP[v], Body(v)
    html, h = fig_block(v, num(TOTAL))
    b.add("figure", html, h, 20 if v == "d" else 8)
    html, h = lede_block("contributions in %d" % YEAR)
    b.add("lede", html, h, P["gap_w"])
    f, fh = total_calendar(v, P["stage"])
    b.add("field", f, fh, P["gap_c"])
    html, h = cap_block("%d active days · %s commits" % (ACTIVE, num(COMMITS)))
    b.add("caption", html, h)
    return b


def scene_depth(v):
    P, b = VP[v], Body(v)
    html, h = head_block(v, "Your year in depth.")
    b.add("headline", html, h, P["gap_w"])
    cap, ch = cap_block("Drag to turn it. Each column is one day.")
    H = rem(v, b) - P["gap_c"] - ch
    f, fh = iso_field(v, P["stage"], H)
    b.add("field", f, fh, P["gap_c"])
    b.add("caption", cap, ch)
    return b


def stack_scene(v, eb, head, items, tots, days, labels, hl, cols, gapf):
    groups = [bar_cells(x) for x in items]
    info = ("%d contributions" % tots[hl], "%d active days" % days[hl])
    P, b = VP[v], Body(v)
    b.add("eyebrow", text_block("t-eb", eb, 20), 20, P["eb_gap"])
    html, h = head_block(v, head)
    b.add("headline", html, h, P["gap_w"])
    H = rem(v, b)
    Hh, inner, _ = stack_field(v, P["stage"], H, groups, labels, hl, cols, gapf, info)
    b.add("field", svg(P["stage"], Hh, "".join(inner), eb + " as bars of squares, one square per %d contributions" % BAR_UNIT), Hh)
    return b


def scene_weekdays(v):
    cols = 4 if v == "d" else 2
    return stack_scene(v, "By weekday", "%ss were your busiest day." % WDF[BUSY_WD], WD_IT, WD_TOT, WD_DAYS, WD, BUSY_WD, cols, 1.2 if v == "d" else 1)


def scene_months(v):
    return stack_scene(v, "By month", "%s was your busiest month." % MONF[BUSY_MO], MO_IT, MO_TOT, MO_DAYS, [m[0] for m in MON], BUSY_MO, 2 if v == "d" else 1, 1.0)


def scene_streak(v):
    P, b = VP[v], Body(v)
    b.add("eyebrow", text_block("t-eb", "Longest streak", 20), 20, P["eb_gap"])
    html, h = fig_block(v, str(STREAK_N))
    b.add("figure", html, h, 20 if v == "d" else 8)
    html, h = lede_block("days in a row, %s to %s" % (md(STREAK_I), md(STREAK_I + STREAK_N - 1)))
    b.add("lede", html, h, P["gap_w"])
    f, fh = streak_calendar(v, P["stage"])
    b.add("field", f, fh, P["gap_c"])
    key = ('<div class="key"><span class="lg"><i style="background:var(--cell-ink)"></i>Streak day</span>'
           '<span class="lg"><i style="background:var(--hl)"></i>Busiest day</span></div>')
    b.add("key", key, 20)
    return b


def scene_languages(v):
    P, b = VP[v], Body(v)
    b.add("eyebrow", text_block("t-eb", "Languages", 20), 20, P["eb_gap"])
    html, h = head_block(v, "Mostly %s." % LANGS[0][0])
    b.add("headline", html, h, P["gap_w"])
    lh = 24 if v == "d" else 5 * 22 // 2 + 6
    lg = legend(v)
    lh = 24 if v == "d" else 74
    H = rem(v, b) - P["gap_c"] - lh
    f, fh = waffle(v, P["stage"], H)
    b.add("field", f, fh, P["gap_c"])
    b.add("legend", lg, lh)
    return b


def scene_together(v):
    P, b = VP[v], Body(v)
    b.add("eyebrow", text_block("t-eb", "With others", 20), 20, P["eb_gap"])
    html, h = head_block(v, "The work you shared.")
    b.add("headline", html, h, P["gap_w"])
    f, fh = together_field(v, P["stage"], 0)
    b.add("field", f, fh, P["gap_c"])
    html, h = cap_block("Each square is 10 pull requests, reviews or issues. 312 stars across 14 repositories, 58 followers.", 2 if v == "p" else 1)
    b.add("caption", html, h)
    return b


def scene_repos(v):
    P, b = VP[v], Body(v)
    b.add("eyebrow", text_block("t-eb", "Repositories", 20), 20, P["eb_gap"])
    html, h = head_block(v, "Where your commits went.")
    b.add("headline", html, h, P["gap_w"])
    cap, ch = cap_block("Each square is %d commits." % (10 if v == "d" else 20))
    H = rem(v, b) - P["gap_c"] - ch
    f, fh = repos_field(v, P["stage"], H)
    b.add("field", f, fh, P["gap_c"])
    b.add("caption", cap, ch)
    return b


def scene_persona(v):
    P, b = VP[v], Body(v)
    av = avail(v)
    if v == "d":
        gw = 612
        cols, rows = 19, 20
        capr, capg = 20, 16
        p = min(gw / cols, (av - capr - capg) / rows)
        gh = int(math.ceil(rows * p))
        inner = sorted_grid(COUNTS, cols, rows, p, ox=(gw - cols * p) / 2)
        grid = svg(gw, gh, inner, "All 365 days of the sample year sorted from busiest to quietest in one square grid")
        left = ('<div class="pl" style="width:%dpx"><p class="t-eb" style="height:20px;margin:0 0 12px">2026 in one word</p>'
                '<h3 class="t-disp" style="font-size:%dpx;margin:0 0 12px;height:%dpx">%s</h3>'
                '<p class="t-lede" style="margin:0">%s</p></div>' % (460, P["disp"], P["disp"] * 2, PERSONA_TITLE.replace(" ", "<br>"), PERSONA_LINE))
        right = '<div class="pr" style="width:%dpx">%s<p class="t-cap" style="height:20px;margin:%dpx 0 0">Your 365 days, busiest first.</p></div>' % (gw, grid, capg)
        h = gh + capg + capr
        b.add("persona", '<div class="prow">%s%s</div>' % (left, right), h)
    else:
        b.add("eyebrow", text_block("t-eb", "2026 in one word", 20), 20, 8)
        html, h = disp_block(v, PERSONA_TITLE)
        b.add("display", html, h, 8)
        html, h = lede_block(PERSONA_LINE, 2)
        b.add("lede", html, h, P["gap_w"])
        cap, ch = cap_block("Your 365 days, busiest first.")
        rows, cols = 20, 19
        W = P["stage"]
        p = min(W / cols, (rem(v, b) - P["gap_c"] - ch) / rows)
        gh = int(math.ceil(rows * p))
        inner = sorted_grid(COUNTS, cols, rows, p, ox=0)
        b.add("field", svg(W, gh, inner, "All 365 days of the sample year sorted from busiest to quietest in one square grid"), gh, P["gap_c"])
        b.add("caption", cap, ch)
    return b


SCENES = [
    ("01-hello", "Scene 1: Hello", scene_hello,
     "The Hello scene at rest: the display name, the lede and twelve month grids of the sample year (six by two on desktop, three by four on phone), shaded by level, with the caption.", 1),
    ("02-total", "Scene 2: Total", scene_total,
     "The Total scene at rest: the contributions figure as the odometer leaves it, its lede, the sample year as 53 columns by 7 rows shaded by quartile, and the caption with active days and commits. On desktop the calendar is 53 columns by 7 rows; phones stack two half-years (January to June above July to December, 27 columns each).", 2),
    ("03-depth", "Scene 3: In depth", scene_depth,
     "The in-depth scene at rest in its default view (yaw -30 degrees, pitch 45 degrees): one isometric column per day, height by the square root of the count, three shaded faces, the busiest day in the highlight colour with the hover readout and its leader. The desktop default is yaw -30 and pitch 45 degrees; the phone default is yaw -55 and pitch 50 degrees. The insets show the snap views: desktop -30, 0 and 30, phone -55, -30 and 0.", 3),
    ("04-weekdays", "Scene 4: Weekdays", scene_weekdays,
     "The Weekdays scene at rest: seven bars of squares, one square per 8 contributions, the busiest bar in the highlight colour with its contribution total and active days above it, and a mono axis. The headline is computed from the same data. Busiest means most contributions; active days are shown beneath.", 4),
    ("05-months", "Scene 5: Months", scene_months,
     "The Months scene at rest: twelve bars of squares, one square per 8 contributions, the busiest in the highlight colour with its contribution total and active days above it, and a mono axis from J to D. The headline is computed from the same data. Busiest means most contributions; active days are shown beneath.", 5),
    ("06-streak", "Scene 6: Streak", scene_streak,
     "The Streak scene at rest: the longest streak at ink level 1 in the calendar, the busiest day in the highlight colour at 1.7 times size on top, every other day ghost, with the start and end dates under the first and last streak cells and a two-swatch key. Phones stack two half-years (January to June above July to December), and the dates and the busiest-day callout stay on their real cells.", 6),
    ("07-languages", "Scene 7: Languages", scene_languages,
     "The Languages scene at rest: the year's days regrouped into language blocks with largest-remainder rounding, language colours as the only colour, and a legend of swatch, name and share. Empty days end the grid as ghosts.", 7),
    ("08-together", "Scene 8: Together", scene_together,
     "The Together scene at rest: three stats in a row, each with a grid of squares under it on one shared unit, spare squares faded, and a caption that names the unit.", 8),
    ("09-repositories", "Scene 9: Repositories", scene_repos,
     "The Repositories scene at rest: five rows of repository name and language, a run of squares in the repository colour with spare squares faded, and the commit count at the end of each bar. A caption names the unit: each square is 10 commits on desktop and 20 on phone (21 squares per bar instead of 42).", 9),
    ("10-persona", "Scene 10: Persona", scene_persona,
     "The Persona scene at rest: the persona title and its line on the left, and all 365 days sorted from busiest to quietest in one square grid on the right, the busiest day in the highlight colour and the empty days last. On phone the grid stacks under the words.", 10),
]


def scene_section(sid, title, fn, cap, k):
    figs = ""
    for v, lab in (("d", "Desktop, 1280 by 800"), ("p", "Phone, 375 by 740")):
        body = fn(v)
        html, _, _ = frame_story(v, k, body)
        figs += '<figure class="fr"><figcaption>%s</figcaption>%s</figure>' % (lab, html)
    extra = '<p class="anim">Animates: %s</p>' % ANIM[sid[:2]]
    if sid.startswith("03"):
        ins = ""
        for yaw, lab in ((-30, "Yaw -30 degrees, the default"), (0, "Yaw 0 degrees"), (30, "Yaw 30 degrees")):
            ins += ('<figure class="fr"><figcaption>%s</figcaption>%s</figure>'
                    % (lab, svg(360, 170, iso_view(360, 170, yaw, 45), "Snap view at yaw %d degrees" % yaw, "fld inset-svg")))
        pins = ""
        for yaw, lab in ((-55, "Phone: yaw -55 degrees, the default"), (-30, "Phone: yaw -30 degrees"), (0, "Phone: yaw 0 degrees")):
            pins += ('<figure class="fr"><figcaption>%s</figcaption>%s</figure>'
                     % (lab, svg(225, 190, iso_view(225, 190, yaw, 50, hmax=PHONE_HMAX), "Phone snap view at yaw %d degrees" % yaw, "fld inset-svg")))
        extra = ('<div class="insets"><p class="note">Inset: the desktop snap views, at pitch 45 degrees.</p><div class="pair">%s</div>'
                 '<p class="note">Inset: the phone snap views, at pitch 50 degrees.</p><div class="pair">%s</div></div>' % (ins, pins)) + extra
    return section("recap-scene-" + sid, title, cap, '<div class="pair">%s</div>%s' % (figs, extra))


def chrome_section():
    body = scene_total("d")
    d, _, _ = frame_story("d", 2, body, hint=True)
    p, _, _ = frame_story("p", 2, scene_total("p"))
    pair_html = ('<div class="pair"><figure class="fr"><figcaption>Desktop, 1280 by 800</figcaption>%s</figure>'
                 '<figure class="fr"><figcaption>Phone, 375 by 740</figcaption>%s</figure></div>' % (d, p))
    btns = ('<figure class="fr"><figcaption>Playing: the button shows pause</figcaption><button type="button" class="ib boxed" aria-label="Pause">%s</button></figure>'
            '<figure class="fr"><figcaption>Paused: the button shows play</figcaption><button type="button" class="ib boxed" aria-label="Play">%s</button></figure>'
            % (ico_pause(), ico_play()))
    tap = ('<figure class="fr"><figcaption>Tap zones, drawn on a phone-shaped frame</figcaption><div class="tapbox">'
           '<div class="tz back"><span>Back, left 30%</span></div><div class="tz fwd"><span>Forward, right 70%</span></div></div></figure>')
    def _bar(held):
        sg = "".join('<span class="sg"%s><i style="width:%s"></i></span>' % (' style="opacity:.4"' if (held and n == 2) else "", "100%" if n < 2 else "60%" if n == 2 else "0") for n in range(1, N_SEG + 1))
        return '<div class="seg" style="width:100%%">%s</div>' % sg
    hold = ('<figure class="fr"><figcaption>Playing: the segment fills</figcaption>' + _bar(False) + '</figure>'
            '<figure class="fr"><figcaption>Held: the pointer is down, the current segment dims to 40% and stops filling</figcaption>' + _bar(True) + '</figure>')
    keys = '<p class="note">Hold anywhere to pause. Keys: left arrow back, right arrow forward, Space pause or play, Escape close. The hint row shows on desktop only and the phone frame hides it.</p>'
    ins = '<div class="insets"><div class="pair">%s%s</div><div class="pair">%s</div>%s</div>' % (btns, tap, hold, keys)
    cap = ("Story chrome alone, on the Total scene: ten of eleven segments (the summary adds the last) with earlier segments full and the current one about 60%, "
           "the 36 px theme icon button (first of the right-hand icons; its icon shows the current theme and one press cycles Light, Dark, Dim), a pause button, a close button, a Sample data tag, and the desktop-only hint row. Insets show pause and play, the tap zones, and the press-and-hold state (the held segment dims to 40%; a scene dwells 6000 ms, or 8000 ms when its phone text runs over two lines).")
    return section("recap-chrome", "Story chrome", cap,
                   pair_html + ins + '<p class="anim">Animates: the current segment fills linearly over the scene dwell; the hint row fades out after the first scene. Reduced motion shows no fill animation and the story waits for input.</p>')


def persona_set_section():
    cells = ""
    for title, line in PERSONAS:
        cnt = persona_counts(title)
        cols, rows, p = 20, 19, 12
        inner = sorted_grid(cnt, cols, rows, p, merged=True)
        act = sum(1 for c in cnt if c)
        cells += ('<div class="pset"><div class="pt">%s</div><div class="pl2">%s</div>%s<div class="pm">%d active days</div></div>'
                  % (title, line, svg(cols * p, int(rows * p), inner, "%s: the year sorted busiest first" % title, "fld"), act))
    board = '<div class="frame d board"><div class="bd pgrid">%s</div></div>' % cells
    cap = ("The seven persona titles with their lines from the design record and the sorted-year miniature each would give, from seeded sample years. "
           "Levels are quartiles of each year's own active days, so the miniatures differ in how many days are active and in the single highlight day, not in ink spread.")
    return section("recap-persona-set", "Persona set", cap,
                   '<figure class="fr"><figcaption>Desktop, 1280 wide</figcaption>%s</figure>' % board)


def fit_section():
    figs = ""
    notes = ""
    for v, lab in (("d", "Desktop, 1280 by 800"), ("p", "Phone, 375 by 740")):
        body = scene_repos(v)
        html, boxes, tot = frame_story(v, 9, body, overlay=True)
        P = VP[v]
        pad = (avail(v) - tot) // 2
        figs += '<figure class="fr"><figcaption>%s</figcaption>%s</figure>' % (lab, html)
        parts = [("chrome", P["chrome"]), ("spare above", pad)]
        for idx, (n, _, h, gp) in enumerate(body.items):
            parts.append((n, h))
            if idx < len(body.items) - 1:
                parts.append(("gap", gp))
        parts += [("spare below", avail(v) - tot - pad), ("bottom margin", P["padb"])]
        notes += '<p class="note">%s: %s = %d.</p>' % (lab.split(",")[0], " + ".join("%s %d" % x for x in parts), sum(h for _, h in parts))
    heights = []
    for v in ("d", "p"):
        row = []
        for sid, _, fn, _, _ in SCENES:
            bd = fn(v)
            row.append("%s %d" % (sid[:2], VP[v]["chrome"] + bd.total() + VP[v]["padb"]))
        heights.append("%s: %s of %d" % ("Desktop" if v == "d" else "Phone", ", ".join(row), VP[v]["H"]))
    cap = ("A check that nothing scrolls inside a scene. The Repositories scene is drawn at both sizes with its content boxes outlined and labelled with their heights in px; "
           "every block has an explicit height, the sum is below the frame height, and the leftover is split above and below.")
    return section("recap-scene-fit", "Scene fit", cap,
                   '<div class="pair">%s</div>%s<p class="note">Used height (chrome + blocks + bottom margin) of every scene. %s.</p><p class="note">%s.</p>'
                   % (figs, notes, heights[0], heights[1]))


STORY_CSS = r"""
/* ---- story ---- */
.st{height:100%;position:relative}
.sin{width:100%;max-width:1120px;margin:0 auto}
.sch{display:flex;flex-direction:column}
.seg{display:flex;gap:4px;height:2px}
.sg{flex:1;height:2px;border-radius:1px;background:var(--th-on-12);overflow:hidden;display:block}
.sg i{display:block;height:100%;background:var(--th-text-title)}
.sbt{display:flex;align-items:center;gap:4px;height:36px}
.sp{flex:1}
.ib{width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:12px;background:transparent;color:var(--th-text-body);cursor:pointer;padding:0}
.ib:hover{background:var(--th-on-06);color:var(--th-text-title)}
.ib:focus-visible{outline:2px solid var(--th-text-title);outline-offset:2px}
.ib.boxed{border:1px solid var(--th-btn-ghost-bd)}
.ib .ic{width:18px;height:18px}
.sb{display:flex;flex-direction:column}
.bk{flex:none;min-width:0}
.bk>*{margin:0}
.t-eb{font-size:15px;line-height:20px;color:var(--th-text-muted)}
.t-head{font-size:70px;line-height:1.05;letter-spacing:-.03em;font-weight:500;text-wrap:balance}
.p .t-head{font-size:36px}
.t-fig{font-weight:500;line-height:1;letter-spacing:-.05em;font-variant-numeric:tabular-nums}
.t-disp{font-weight:500;line-height:1;letter-spacing:-.035em}
.t-lede{font-size:18px;line-height:26px;color:var(--th-text-body)}
.t-cap{font-size:14px;line-height:20px;color:var(--th-text-muted)}
.fld{display:block;overflow:visible}
.fld text{font-family:var(--sans)}
.fld .mn{font-family:var(--mono)}
.tt{fill:var(--th-text-title)}.tmu{fill:var(--th-text-muted)}
.ld-line,.lead{stroke:var(--hl);stroke-width:1}
.lead{stroke:var(--th-text-muted)}
.k1,.k2,.k3,.k4{fill:var(--hl)}
.k1{fill-opacity:.3}.k2{fill-opacity:.52}.k3{fill-opacity:.76}.k4{fill-opacity:1}
.iso path{stroke:var(--th-bg-page);stroke-width:.5;stroke-linejoin:round}
.key,.legend{display:flex;flex-wrap:wrap;gap:4px 20px;font-size:14px;line-height:20px;color:var(--th-text-body)}
.lg{display:inline-flex;align-items:center;gap:8px;white-space:nowrap}
.lg i{width:12px;height:12px;border-radius:3px;display:inline-block}
.lg b{font-weight:400;color:var(--th-text-muted);font-size:13px}
.hint{position:absolute;left:0;right:0;bottom:6px;text-align:center;font-size:13px;color:var(--th-text-muted)}
.prow{display:flex;gap:48px;align-items:center;height:100%}
.pl{flex:none}
.pr{flex:none}
.anim{margin:0;font-size:12.5px;color:var(--th-text-muted);max-width:90ch}
.insets{display:flex;flex-direction:column;gap:10px}
.inset-svg{outline:1px solid var(--th-bd-default);outline-offset:-1px;border-radius:8px;background:var(--th-bg-page)}
.ov{position:absolute;border:1px dashed var(--th-text-muted);pointer-events:none;z-index:2}
.ov b{position:absolute;right:2px;top:1px;font:400 11px/1 var(--mono);color:var(--th-text-title);background:var(--th-bg-page);padding:1px 3px}
.tapbox{position:relative;width:169px;height:333px;outline:1px solid var(--th-bd-default);outline-offset:-1px;border-radius:10px;background:var(--th-bg-page);overflow:hidden}
.tz{position:absolute;top:0;bottom:0;border:1px dashed var(--th-text-muted);display:flex;align-items:flex-end;justify-content:center;padding:8px;font-size:12px;color:var(--th-text-body);text-align:center}
.tz.back{left:0;width:30%}.tz.fwd{left:30%;right:0}
.pgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:40px 32px;padding:48px}
.pset{display:flex;flex-direction:column;gap:6px;min-width:0}
.pt{font-size:20px;font-weight:500;letter-spacing:-.01em}
.pl2{font-size:14px;color:var(--th-text-body);min-height:40px}
.pm{font-size:13px;color:var(--th-text-muted);font-family:var(--mono)}
"""


def story_color_css():
    rules = []
    am = {"1": 0.30, "2": 0.52, "3": 0.76, "4": 1.0}
    fm = {"t": 1.0, "a": 0.72, "b": 0.5}
    for k, a in am.items():
        for f, m in fm.items():
            rules.append(".d%s%s{fill:color-mix(in srgb,var(--cell-ink) %d%%,var(--th-bg-page))}" % (k, f, round(a * m * 100)))
    for f, m in fm.items():
        rules.append(".dh%s{fill:color-mix(in srgb,var(--hl) %d%%,var(--th-bg-page))}" % (f, round(m * 100)))
    rules.append(".d0t{fill:color-mix(in srgb,var(--cell-ink) calc(var(--cell-ghost-alpha)*100%),var(--th-bg-page))}")
    return "\n".join(rules) + "\n"


# ================================================================ pass 3: summary, poster, card
assert TOTAL == 1853 and ACTIVE == 241 and STREAK_N == 50 and md(BUSY_I) == "Nov 17"
QUIET_YEAR = 2021  # the year drawn for a person with no public activity
CARD_BG = {"light": "#ffffff", "dark": "rgba(255,255,255,0.05)", "dim": "rgba(255,255,255,0.032)"}
SAMPLE_PATH = "/sample/card?year=%d" % YEAR
PR_N, REV_N = TOGETHER[0][1], TOGETHER[1][1]
SAMPLE_STATS = [(num(TOTAL), "contributions", False), (str(ACTIVE), "active days", False),
                ("%d days" % STREAK_N, "longest streak", False), (str(PR_N), "pull requests", False),
                (str(REV_N), "reviews", False), (md(BUSY_I), "busiest day", True)]
QUIET_STATS = [("0", "contributions", False), ("0", "active days", False), ("0 days", "longest streak", False),
               ("0", "pull requests", False), ("0", "reviews", False), ("None", "busiest day", False)]
QUIET_LINE = dict(PERSONAS)["Quiet year"]


def theme_css3():
    out = ":root,:root[data-theme=\"light\"]{--th-card-bg:%s}\n" % CARD_BG["light"]
    out += "@media (prefers-color-scheme:dark){:root:not([data-theme]){--th-card-bg:%s}}\n" % CARD_BG["dark"]
    out += ":root[data-theme=\"dark\"]{--th-card-bg:%s}\n:root[data-theme=\"dim\"]{--th-card-bg:%s}\n" % (CARD_BG["dark"], CARD_BG["dim"])
    for t in ("light", "dark", "dim"):
        out += (".th-%s{%s%s--th-card-bg:%s;background:var(--th-bg-page);color:var(--th-text-title)}\n"
                % (t, block(SHARED), block(THEMES[t]), CARD_BG[t]))
    return out


CSS3 = r"""
/* ---- pass 3: summary, poster, card page ---- */
.pstw{aspect-ratio:4/5;flex:none}
.pst{width:100%;height:100%;background:var(--th-card-bg);border-radius:24px;overflow:hidden}
.pst.img{background:var(--th-bg-page);border-radius:0}
.pst svg{display:block;width:100%;height:100%}
.ps text{font-family:var(--sans);font-synthesis:none;font-variant-numeric:tabular-nums}
.ps .mn{font-family:var(--mono)}
.pfh{fill:var(--th-text-heading)}.pft{fill:var(--th-text-title)}.pfb{fill:var(--th-text-body)}.pfm{fill:var(--th-text-muted)}.pfhl{fill:var(--hl)}
.pill{fill:var(--th-on-08)}
.pri{height:40px;padding:0 16px;border-radius:12px;border:0;background:var(--th-btn-bg);color:var(--th-btn-text);font-size:14px;font-weight:500;cursor:pointer;flex:none;display:inline-flex;align-items:center;justify-content:center;gap:0}
.pri:hover,.pri.h{background:var(--th-btn-bg-hover)}
.pri:active,.pri.a{opacity:.72}
.pri:focus-visible{outline:2px solid var(--th-text-title);outline-offset:2px}
.pri.busy{pointer-events:none}
.dots{display:inline-flex;gap:3px;margin-left:10px}
.dots i{display:block;width:6px;height:6px;border-radius:1px;background:currentColor;opacity:.3}
.dots i:nth-child(2){opacity:.52}.dots i:nth-child(3){opacity:1}
.acts{display:flex;flex-wrap:wrap;justify-content:center;gap:12px}
.p .acts{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.p .acts button{width:100%;padding:0 8px}
.p .acts .w2{grid-column:1/-1}
.stt{font-size:14px;color:var(--th-text-muted)}
.srow{display:flex;align-items:center;gap:12px;min-height:40px}
.fb{display:flex;flex-direction:column;gap:8px;align-items:flex-start;width:100%}
.fb .inp{font-family:var(--mono);font-size:14px}
.fb label{font-size:14px;color:var(--th-text-body)}
.inp.ro{cursor:text}
.err.big{font-size:20px;line-height:1.35}
.cerr{display:flex;flex-direction:column;align-items:flex-start;gap:20px}
.cerr .errrow{margin-top:0}
.scl{position:relative;flex:none}
.scl>.frame{position:absolute;left:0;top:0;transform:scale(.5);transform-origin:0 0}
.frame.sc{overflow:auto;background:var(--th-on-06)}
.pngpad{padding:40px 100px;width:1280px}
.pngimg{width:1080px;height:1350px;outline:1px dashed var(--th-text-muted);outline-offset:0}
.tiles{display:flex;gap:16px;padding:0 36px;height:100%;align-items:center}
.tile{width:392px;flex:none;padding:16px;outline:1px solid var(--th-bd-default);outline-offset:-1px;border-radius:12px;display:flex;flex-direction:column;gap:12px}
.tile .tn{font-size:14px;color:var(--th-text-muted)}
.shw{padding:40px;width:1280px}
.shimg{width:1200px;height:630px;background:var(--th-bg-page);outline:1px dashed var(--th-text-muted)}
.shimg svg{display:block;width:100%;height:100%}
"""


# ---- the poster, drawn once in a 1080 by 1350 box and scaled by its container
def _t(x, y, size, txt, cls, weight=400, anchor=None, ls=None, mono=False):
    a = ' text-anchor="%s"' % anchor if anchor else ""
    l = ' letter-spacing="%s"' % ls if ls else ""
    return ('<text class="%s%s" x="%s" y="%s" font-size="%s" font-weight="%d"%s%s>%s</text>'
            % (cls, " mn" if mono else "", g(x), g(y), size, weight, a, l, txt))


def sprite3():
    year0 = datetime.date(QUIET_YEAR, 1, 1)
    off = (year0.weekday() + 1) % 7
    n = (datetime.date(QUIET_YEAR + 1, 1, 1) - year0).days
    rects = "".join('<rect class="l0" x="%d" y="%d" width="%s" height="%s" rx="1.2"/>'
                    % (((i + off) // 7) * PITCH, ((i + off) % 7) * PITCH, CELL, CELL) for i in range(n))
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">'
            '<defs><g id="cal-ghost">%s</g></defs></svg>' % rects)


CAL_VB_W = 52 * PITCH + CELL  # width of the 53 column calendar in cell units


def poster_alt(kind):
    if kind == "quiet":
        return ("Orbyn Recap %d poster for %s, @%s. Sample data. Persona: Quiet year. %s No public activity: "
                "0 contributions, 0 active days, a 0-day longest streak, 0 pull requests, 0 reviews, no busiest day. "
                "All 365 days are empty squares." % (QUIET_YEAR, PERSON, HANDLE, QUIET_LINE))
    return ("Orbyn Recap %d poster for %s, @%s. Sample data. Persona: %s. %s %s contributions, %d active days, "
            "a %d-day longest streak, %d pull requests, %d reviews, busiest day %s. The year as 53 weeks of squares, "
            "the busiest day in the highlight colour. Languages: %s."
            % (YEAR, PERSON, HANDLE, PERSONA_TITLE, PERSONA_LINE, num(TOTAL), ACTIVE, STREAK_N, PR_N, REV_N, md(BUSY_I),
               ", ".join("%s %d%%" % (n, s) for (n, _, _), s in zip(LANGS, LANG_SHARE))))


def poster_svg(uid, kind="sample"):
    return tpl_svg(uid, "calendar", "post", kind)


def preview_svg(uid):
    """The 1200 by 630 link-preview image: wordmark, name, persona and the calendar; no text under 34 px."""
    M, W = 52, 1200
    s = (W - 2 * M) / CAL_VB_W
    alt = ("Link preview, 1200 by 630: Orbyn Recap %d for %s, @%s, persona %s, with the year as 53 weeks of squares. Sample data."
           % (YEAR, PERSON, HANDLE, PERSONA_TITLE))
    p = [_t(M, 84, 34, "Orbyn Recap", "pft", 500, ls="-0.01em"),
         '<rect class="pill" x="%d" y="48" width="238" height="52" rx="26"/>' % (M + 224),
         _t(M + 248, 85, 34, "Sample data", "pfb"),
         _t(W - M, 84, 34, str(YEAR), "pfm", anchor="end", mono=True),
         _t(M, 206, 76, PERSON, "pfh", 500, ls="-0.035em"),
         _t(M, 252, 34, "@" + HANDLE, "pfm"),
         _t(M, 328, 48, PERSONA_TITLE, "pfh", 500, ls="-0.03em"),
         _t(M, 376, 36, PERSONA_LINE, "pfb"),
         '<use href="#cal-cells" transform="translate(%d 440) scale(%.4f)"/>' % (M, s)]
    return ('<svg class="ps" viewBox="0 0 1200 630" role="img" aria-labelledby="%s-t %s-d">'
            '<title id="%s-t">Link preview image for the card of %s</title><desc id="%s-d">%s</desc>%s</svg>'
            % (uid, uid, uid, PERSON, uid, alt, "".join(p)))


def poster_el(uid, kind="sample", style=""):
    return '<div class="pstw" style="%s"><div class="pst">%s</div></div>' % (style, poster_svg(uid, kind))


# ---- actions and page pieces
# summary_frame and card_frame live with the studio below


def fig(label, html):
    return '<figure class="fr"><figcaption>%s</figcaption>%s</figure>' % (label, html)


def animline(text):
    return '<p class="anim">Animates: %s</p>' % text


DESK, PHON = "Desktop, 1280 by 800", "Phone, 375 by 740"
POSTER_IN = ("The poster's calendar cells fly in from the Persona grid's last positions and settle in the poster slot on the field spring "
             "(stiffness 140, damping 22) with a wave spread of 520 ms; the poster rises 10 px and fades in over 420 ms with cubic-bezier(.16,1,.3,1), "
             "the six stats count up over 900 to 1100 ms, and the actions follow on a 60 to 120 ms stagger. Reduced motion: cells snap, text fades over 150 ms.")


def sec_summary():
    body = ('<div class="pair">%s%s</div>' % (fig(DESK, summary_frame("d", "sm-d")), fig(PHON, summary_frame("p", "sm-p"))))
    cap = ("The Summary story scene at rest: 11 of 11 progress segments full, the 36 px theme icon button first of the right-hand icons before Pause and Close, "
           "and the share studio (Calendar template, Post format) in place of the pass 3 action row: poster preview, template thumbnails, format chips, Share with Share... as primary, Post to, and the text links Watch again and Try another name. "
           "The poster text is 34 px or more at the 1080 export. Compare with someone is not offered for the sample, so it is not drawn here. "
           "Design assumption: the Sample data tag sits on the poster, so the story chrome drops its own tag here; the phone shows the top of the page with a sticky Share... and Save image bar (the end of the page is on the Share studio frame).")
    return section("recap-scene-11-summary", "Scene 11: Summary", cap, sprite3() + body + animline(POSTER_IN))


def sec_png():
    img = ('<div class="pngpad"><div class="pngimg"><div class="pst img">%s</div></div></div>' % poster_svg("png", "sample"))
    frame = ('<div class="frame d sc" tabindex="0" role="region" aria-label="Poster PNG, 1080 by 1350 pixels, scrollable">%s</div>' % img)
    notes = ('<ul class="note" style="margin:0;padding-left:18px"><li>The current theme\'s page colour and ink: the PNG is the poster drawn on the plain page, with no card surface and no rounded corners.</li>'
             '<li>Geist for words, JetBrains Mono for the year and the shares, nothing under 34 px, and the monogram S as the avatar.</li>'
             '<li>The calendar as 53 by 7 square cells, ink by quartile, the busiest day in the highlight colour.</li>'
             '<li>A flat language bar in language colours with the labels on the data.</li>'
             '<li>No stars, no gradients, no shadow. The dashed line marks the image edge and is not part of the PNG.</li></ul>')
    cap = ("The saved PNG at exactly 1080 by 1350 pixels, drawn 1:1 inside a scrollable 1280 by 800 stage; the page switch changes it to Light, Dark or Dim. "
           "It is the Calendar template at Post, the same composition as the on-screen poster, with every word at 34 px or more.")
    return section("recap-poster-png", "Poster PNG", cap,
                   fig("Desktop stage, 1280 by 800, scrolls to the full 1080 by 1350 image", frame) + notes
                   + animline("nothing; the PNG is a still, drawn once on a canvas when Save image is pressed."))


def sec_themes():
    tiles = ""
    for t, lab in (("light", "Light"), ("dark", "Dark"), ("dim", "Dim")):
        tiles += ('<div class="tile th-%s"><div class="tn">%s</div>%s</div>'
                  % (t, lab, poster_el("th-" + t, "sample", "width:360px;height:450px")))
    frame = '<div class="frame d"><div class="tiles">%s</div></div>' % tiles
    cap = ("The poster in Light, Dark and Dim side by side at 1/3 scale (360 by 450), each on its own page colour, so the three can be compared at once. "
           "Only the tokens change: the surface is --th-card-bg, the ink is the theme's ink, and the highlight is that theme's --hl.")
    return section("recap-poster-themes", "Poster in three themes", cap, fig("Desktop, 1280 by 800", frame)
                   + animline("nothing in this comparison; switching theme in the real app recolours cells over about 330 ms."))


def sec_card():
    body = '<div class="pair">%s%s%s</div>' % (fig(DESK, card_frame("d", "cd-d")), fig(PHON, card_frame("p", "cd-p")),
                                                fig("Phone, 375 by 740, end of the page", phone_studio("cd-p2", "card", end=True, watch="Watch the story")))
    cap = ("The card page at /{login}/card?year=: the studio on its own with no story chrome, a header with the wordmark and the theme icon button, and Watch the story in place of Watch again. "
           "On phone the footer, Public GitHub data only. Nothing is stored., closes the page after the links, under a sticky Share... and Save image bar. "
           "Compare with someone is not offered for the sample.")
    return section("recap-card-page", "Card page", cap, body + animline(
        POSTER_IN.replace("fly in from the Persona grid's last positions", "assemble from nothing (design assumption: the card page has no story to carry them in)")))


def sec_actions():
    def item(inner, name, note):
        return '<div class="st-item">%s<div class="st-name">%s</div><div class="st-note">%s</div></div>' % (inner, name, note)

    save = '<button type="button" class="pri%s">Save image</button>'
    r1 = "".join([
        item(save % "", "Default", "Primary: --th-btn-bg fill, --th-btn-text, radius 12, 40px tall."),
        item(save % " h", "Hover", "--th-btn-bg-hover, the house token."),
        item(save % " a", "Pressed", "Opacity 0.72, no movement. Derived, like the Launch button."),
        item('<button type="button" class="pri busy" aria-busy="true" aria-disabled="true">Saving...<span class="dots" aria-hidden="true"><i></i><i></i><i></i></span></button>',
             "Busy", "The label reads Saving... with three square cells at alpha 0.30, 0.52 and 1, flat. Pointer off."),
        item('<div class="srow"><button type="button" class="pri">Save image</button><span class="stt" role="status">Saved</span></div>',
             "Done", "The button returns at once; Saved sits beside it in --th-text-muted."),
    ])
    copy = '<button type="button" class="ghost">Copy link</button>'
    fb = ('<div class="fb"><label for="as-link">Select the link</label>'
          '<input class="inp ro" id="as-link" type="text" readonly value="%s" aria-describedby="as-copy-err"></div>' % SAMPLE_PATH)
    r2 = "".join([
        item(copy, "Default", "Ghost, 40px tall."),
        item('<div class="srow">%s<span class="stt" role="status">Link copied</span></div>' % copy,
             "Copied", "Link copied sits beside the button for 2 s, then the row returns to Default."),
        item('<p class="err" id="as-copy-err" role="alert">%s<span>Couldn\'t copy</span></p>%s' % (icon("x", "ic err-ic"), fb),
             "Failed", "Couldn't copy in --st-danger-fg, and a read-only input holds the link, ready to select."),
    ])
    r3 = "".join([
        item('<div class="fb"><button type="button" class="pri">Save image</button>'
             '<p class="err" role="alert">%s<span>Couldn\'t save the image. Try again.</span></p></div>' % icon("x", "ic err-ic"),
             "Save failed", "Danger text with an icon under the button. The button stays enabled so the person can try again."),
    ])
    board = ('<div class="frame d board"><div class="bd"><div class="st-h">Save image</div><div class="st-row">%s</div>'
             '<div class="st-h">Copy link</div><div class="st-row">%s</div>'
             '<div class="st-h">Save image failing</div><div class="st-row">%s<div class="st-item"></div><div class="st-item"></div><div class="st-item"></div><div class="st-item"></div></div></div></div>'
             % (r1, r2, r3))
    cap = ("The Save image and Copy link states, one row per action, and the failing save. Confirmations sit beside the button in --th-text-muted with no toast, as in the sharing rules; "
           "Link copied is the brief's wording where the design record says Copied. Design assumption: Saved also shows for 2 s, like Link copied, and the read-only fallback shows the path of the card URL (the real value starts with the site origin).")
    return section("recap-actions-states", "Action states", cap, fig("Desktop, 1280 wide", board)
                   + animline("the status text fades in over 150 ms and out over 200 ms; the busy cells step through alpha 0.30, 0.52 and 1 with a 330 ms colour cross-fade each (design assumption); reduced motion holds them still."))


CARD_ERRORS = [
    ("not-found", "We couldn't find that GitHub user.", "x", ["Try another name"], "A login that does not exist."),
    ("rate-limited", "GitHub is asking us to slow down. Try again in a few minutes.", "clock", ["Try another name"], "GitHub's rate limit is hit."),
    ("no-token", "This server can't reach GitHub right now. Try the sample.", "lock", ["Watch the sample", "Try another name"],
     "The server has no usable GitHub token. Design assumption: Watch the sample is added because the copy says Try the sample and the card page offers no other way to it."),
]


def card_error_frame(key, text, ic, btns):
    b = "".join('<button type="button" class="ghost">%s</button>' % x for x in btns)
    main = ('<div class="col rm"><div class="cerr"><p class="err big" id="ce-%s" role="alert">%s<span>%s</span></p>'
            '<div class="errrow">%s</div></div></div>' % (key, icon(ic, "ic err-ic"), text, b))
    return '<div class="frame d"><div class="rc">%s%s%s</div></div>' % (head(), main, foot())


def sec_card_errors():
    figs = ""
    for key, text, ic, btns, what in CARD_ERRORS:
        figs += fig("%s: %s Desktop at half size, 640 by 400 (the frame is 1280 by 800)" % (key.replace("-", " ").capitalize(), what),
                    '<div class="scl" style="width:640px;height:400px">%s</div>' % card_error_frame(key, text, ic, btns))
    cap = ("The card page for a login that cannot load, with the landing page's error copy word for word: not found, rate limited, and no token. "
           "Each shows the message in the danger colour with an icon and a ghost Try another name button; there is no poster, and no Sample data tag because no sample year is shown. "
           "Shown at half size, desktop only.")
    return section("recap-card-errors", "Card page errors", cap, '<div class="pair">%s</div>' % figs
                   + animline("the message rises 10 px and fades in over 420 ms with cubic-bezier(.16,1,.3,1); no shake. Reduced motion: it fades over 150 ms."))


def sec_no_activity():
    body = ('<div class="pair">%s%s</div><div class="pair">%s%s</div><div class="pair">%s</div>'
            % (fig("Summary, " + DESK, summary_frame("d", "na-sd", "quiet")), fig("Summary, " + PHON, summary_frame("p", "na-sp", "quiet")),
               fig("Card page, " + DESK, card_frame("d", "na-cd", "quiet")), fig("Card page, " + PHON + ", top of the page", card_frame("p", "na-cp", "quiet")),
               fig("Card page, " + PHON + ", end of the page (scrolled above the sticky bar)", phone_studio("na-cp2", "card", "quiet", end=True, watch="Watch the story"))))
    cap = ("A person with no public activity in the year, on the Summary and on the card page: the persona is Quiet year with the line “A quiet year. Next year is yours.” and "
           "all 365 days are ghost squares, the six stats read zero. There is no highlight cell, because no day is busiest, and the language bar is one empty ghost bar. "
           "Design assumption: design.md does not draw this case; the busiest day reads None, the year shown is 2021, and the studio draws no Template row, because with one template there is nothing to choose; only Calendar applies, because the other two would draw empty art. On phone the page scrolls above the sticky Share... and Save image bar: the top frame is scrollable, and a second frame shows the end of the page with the links and footer.")
    return section("recap-no-activity", "No activity", cap, body
                   + animline("with no active day there is nothing to rank, so the ghost cells appear together on a 330 ms colour cross-fade (design assumption) and the text rises 10 px and fades in over 420 ms with cubic-bezier(.16,1,.3,1)."))


def sec_share():
    img = ('<div class="shw"><div class="shimg">%s</div></div>' % preview_svg("sh"))
    frame = '<div class="frame d sc" tabindex="0" role="region" aria-label="Link preview image, 1200 by 630 pixels">%s</div>' % img
    cap = ("What a shared link would show: a 1200 by 630 image of the poster composition with the wordmark, name, persona and the 53 by 7 calendar, flat, every word 34 px or more, with no stars, drawn 1:1 in the stage. "
           "Design assumption: design.md lists server-rendered link previews as planned and not built, so this frame is a design for later and is not a claim that previews exist. "
           "It follows the Wide format (1200 by 630) with the stats left out.")
    return section("recap-share-preview", "Link preview", cap,
                   fig("Desktop stage, 1280 by 800, the image is 1200 by 630 at 1:1", frame)
                   + animline("nothing; it is an image."))


def pass3_sections():
    return [sec_summary(), sec_png(), sec_themes(), sec_card(), sec_actions(), sec_card_errors(), sec_no_activity(), sec_share()]


PASS3_NAV = [("recap-scene-11-summary", "Summary"), ("recap-poster-png", "Poster PNG"), ("recap-poster-themes", "Poster themes"),
             ("recap-card-page", "Card page"), ("recap-actions-states", "Actions"), ("recap-card-errors", "Card errors"),
             ("recap-no-activity", "No activity"), ("recap-share-preview", "Link preview")]


# ================================================================ pass 4: the share studio
FORMATS = [("post", "Post", 1080, 1350, "tall"), ("story", "Story", 1080, 1920, "tall"),
           ("wide", "Wide", 1200, 630, "wide")]
FMT = {f[0]: f for f in FORMATS}
TEMPLATES4 = [("calendar", "Calendar"), ("portrait", "Portrait"), ("sorted", "Sorted")]
ZS = {"tall": dict(M=72, av=112, name=84, ptitle=56, pline=36, stat=60, lab=34, hero=84),
      "wide": dict(M=48, av=64, ag=14, name=52, ptitle=44, pline=34, stat=46, lab=34, hero=56, sg=8)}
MINT = 34  # no poster text is smaller than this at the 1080 export
SHARE_TEXT = "My %d on GitHub: %s contributions, a %d-day streak, mostly %s." % (YEAR, num(TOTAL), STREAK_N, LANGS[0][0])
SF05 = {"light": "rgba(0,0,0,0.05)", "dark": "rgba(255,255,255,0.05)", "dim": "rgba(255,255,255,0.05)"}


def theme_css4():
    out = ":root,:root[data-theme=\"light\"]{--th-sf-05:%s}\n" % SF05["light"]
    out += "@media (prefers-color-scheme:dark){:root:not([data-theme]){--th-sf-05:%s}}\n" % SF05["dark"]
    out += ":root[data-theme=\"dark\"]{--th-sf-05:%s}\n:root[data-theme=\"dim\"]{--th-sf-05:%s}\n" % (SF05["dark"], SF05["dim"])
    for t in ("light", "dark", "dim"):
        out += ".th-%s{--th-sf-05:%s}\n" % (t, SF05[t])
    return out


CSS4 = r"""
/* ---- pass 4: the share studio ---- */
.thb .ic{display:none}
:root:not([data-theme]) .thb .i-light,:root[data-theme="light"] .thb .i-light,:root[data-theme="dark"] .thb .i-dark,:root[data-theme="dim"] .thb .i-dim{display:block}
.th-light .thb .ic{display:none!important}.th-dark .thb .ic{display:none!important}.th-dim .thb .ic{display:none!important}
.th-light .thb .i-light,.th-dark .thb .i-dark,.th-dim .thb .i-dim{display:block!important}
.ic path.f{fill:currentColor}
.ib.ind{cursor:default;pointer-events:none}
.avbg{fill:var(--th-sf-05)}
.stu{display:flex;gap:48px;justify-content:center;align-items:flex-start}
.pnl{width:320px;flex:none;display:flex;flex-direction:column;gap:16px}
.pnl h4{margin:0 0 6px;height:20px;font-size:13px;line-height:20px;font-weight:400;color:var(--th-text-muted)}
.tgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:0 10px}
.tb{width:100%;border:0;background:none;padding:0;display:flex;flex-direction:column;align-items:center;gap:8px;cursor:pointer;border-radius:8px;color:var(--th-text-muted)}
.tbb{display:flex;align-items:center;justify-content:center;width:100%;padding:3px 0}
.tbl{font-size:13px;line-height:18px;height:18px}
.tb.on .tbl{color:var(--th-text-title)}
.tbi{display:block;background:var(--th-card-bg);border-radius:6px;overflow:hidden;flex:none}
.tbi svg{display:block;width:100%;height:100%}
.tb.on .tbi{outline:2px solid var(--th-text-title);outline-offset:2px}
.tb:focus-visible{outline:2px solid var(--th-text-title);outline-offset:2px}
.chips{display:flex;gap:8px;flex-wrap:nowrap}
.chip{height:32px;padding:0 13px;border-radius:16px;border:1px solid var(--th-btn-ghost-bd);background:transparent;color:var(--th-btn-ghost-text);font-size:13px;cursor:pointer;flex:none}
.chip:hover{border-color:var(--th-btn-ghost-bd-hover);color:var(--th-btn-ghost-text-hover)}
.chip[aria-pressed="true"]{border-color:var(--th-text-title);color:var(--th-text-title)}
.chip:focus-visible{outline:2px solid var(--th-text-title);outline-offset:2px}
.pri.full{width:100%}
.shr{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px}
.shr.two{grid-template-columns:repeat(2,1fr)}
.shr.one{grid-template-columns:1fr}
.shr .ghost{width:100%;padding:0 6px;font-size:13.5px}
.pto{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.pto .ghost,.ptr .ghost{height:36px;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:0 6px;font-size:13.5px}
.pto .ic,.ptr .ic{width:14px;height:14px}
.tl{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center}
.tl .lnk{font-size:14px}
.tl .dot{color:var(--th-text-hint)}
.stp{flex:none}
.sbar{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:12px 16px;background:var(--th-bg-page);flex:none;height:64px}
.sbar button{width:100%}
.phw{display:flex;flex-direction:column;height:100%}
.phs{flex:1;overflow-y:auto;overflow-x:hidden;min-height:0;scrollbar-width:none}.phs::-webkit-scrollbar{display:none}
.phin{display:flex;flex-direction:column}
.tscr{display:grid;grid-template-columns:repeat(3,1fr);gap:0 10px;padding:0}
.ptr{display:flex;gap:6px}
.ptr .ghost{flex:1;padding:0 4px;font-size:13px;gap:5px}
.ptr .ic{width:13px;height:13px}
.frame.fullbleed{display:flex;align-items:center;justify-content:center}
.mx{display:flex;gap:28px;align-items:flex-start;padding:36px 40px}
.mxc{display:flex;flex-direction:column;gap:14px;flex:none}
.mxh{font-size:13px;color:var(--th-text-muted);font-family:var(--mono)}
.mxi{display:flex;flex-direction:column;gap:5px}
.mxi .tbi{border-radius:4px}
.mxn{font-size:12px;color:var(--th-text-muted)}
.tpg{display:grid;grid-template-columns:repeat(3,380px);gap:28px 30px;padding:36px 40px}
.tpn{font-size:14px;color:var(--th-text-title);margin-top:8px}
.tpd{font-size:12.5px;color:var(--th-text-muted)}
.sclw{display:flex;flex-wrap:wrap;gap:24px}
.mini{display:flex;flex-direction:column;gap:14px;align-items:flex-start}
.ava{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;background:var(--th-sf-05);color:var(--th-text-title);font-weight:500;flex:none}
.hrow{display:flex;align-items:center;gap:20px}
.hrow .t-disp{line-height:1}
.avsz{display:flex;gap:36px;align-items:flex-start;flex-wrap:wrap}
.pv{flex:none}
.ph4{margin:0 0 6px;height:20px;font-size:13px;line-height:20px;font-weight:400;color:var(--th-text-muted)}
"""


# ---- text and blocks
def wrap_txt(txt, size, width, k=0.54):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if len(t) * size * k <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


class Bk:
    def __init__(self, h, fn, flex=0, minh=0):
        self.h, self.fn, self.flex, self.minh = h, fn, flex, minh


def flow(blocks, x, y, w, h, gap, maxgap=None):
    fixed = sum(b.h for b in blocks if not b.flex)
    fl = [b for b in blocks if b.flex]
    n = len(blocks)
    if fl:
        room = h - fixed - gap * (n - 1)
        assert room >= sum(b.minh for b in fl) - 0.01, "flow overflow: %s room %.1f need %s" % ([b.h for b in blocks], room, sum(b.minh for b in fl))
        share = room / float(sum(b.flex for b in fl))
    else:
        assert fixed + gap * (n - 1) <= h + 0.01, "flow overflow: %s %.1f > %.1f" % ([b.h for b in blocks], fixed + gap * (n - 1), h)
        if maxgap and n > 1:
            gap = min(maxgap, (h - fixed) / float(n - 1))
    out, cy = [], y
    for b in blocks:
        bh = max(b.minh, share * b.flex) if b.flex else b.h
        out += b.fn(x, cy, w, bh)
        cy += bh + gap
    return out


def fit(dw, dh, x, y, w, h, align="center"):
    s = min(w / float(dw), h / float(dh))
    ox = x + (w - dw * s) / 2.0
    oy = y + (h - dh * s) / 2.0 if align == "center" else y
    return s, ox, oy


def tr(ox, oy, s):
    return 'transform="translate(%s %s) scale(%.4f)"' % (g2(ox), g2(oy), s)


def monogram_levels():
    import math as m
    pts = []
    for k in range(0, 121):  # top arc, right end over the top to the bottom of the upper bowl
        th = m.radians(-30 - 2.0 * k)
        pts.append((9.5 + 3.7 * m.cos(th), 5.6 + 3.7 * m.sin(th)))
    for k in range(0, 121):  # lower bowl from its top round the right to its left end
        th = m.radians(-90 + 2.0 * k)
        pts.append((9.5 + 3.7 * m.cos(th), 13.0 + 3.7 * m.sin(th)))
    lv = []
    for r in range(19):
        row = []
        for c in range(19):
            d = min(((c + 0.5 - px) ** 2 + (r + 0.5 - py) ** 2) ** 0.5 for px, py in pts)
            row.append("l4" if d < 1.05 else "l3" if d < 1.6 else "l2" if d < 2.15 else "l1" if d < 2.7 else "l0")
        lv.append(row)
    return lv


MONO = monogram_levels()


def merged(cells, p=10):
    """cells: (x, y, cls) in cell units; one path per class, squares of 0.84 pitch."""
    by, s = {}, p * 0.84
    for x, y, cl in cells:
        by.setdefault(cl, []).append("M%s %sh%sv%sh-%sz" % (g(x), g(y), g(s), g(s), g(s)))
    return "".join('<path class="%s" d="%s"/>' % (cl, "".join(d)) for cl, d in sorted(by.items()))


def bar_groups(items_list, cols, gapf, hl):
    """Bars of squares in unit space (pitch 10): returns (inner svg, width, height, centres)."""
    groups = [bar_cells(x) for x in items_list]
    rows = max(int(math.ceil(len(gp) / float(cols))) for gp in groups)
    pitch = cols * 10 + gapf * 10
    cells, centres = [], []
    for b, gp in enumerate(groups):
        bx = b * pitch
        centres.append(bx + (cols * 10 - 1.6) / 2.0)
        for j, lv in enumerate(gp):
            c, r = j % cols, j // cols
            cl = ("k4" if lv == "hl" else "k" + lv[1]) if b == hl else lv
            cells.append((bx + c * 10, (rows - 1 - r) * 10, cl))
    return merged(cells), (len(groups) - 1) * pitch + cols * 10 - 1.6, rows * 10 - 1.6, centres


def waffle_def(rows, cols):
    seq = []
    for (n, colr, _), k in zip(LANGS, LANG_CELLS):
        seq += [colr] * k
    seq += [None] * (NDAYS - len(seq))
    by = {}
    for i, colr in enumerate(seq):
        c, r = i // rows, i % rows
        by.setdefault(colr, []).append("M%d %dh8.4v8.4h-8.4z" % (c * 10, r * 10))
    return "".join('<path %s d="%s"/>' % ('class="l0"' if k is None else 'fill="%s"' % k, "".join(d)) for k, d in by.items())


def cal_two_cells():
    cells = []
    for i, lv in enumerate(LEVELS):
        col, row = (i + OFFSET) // 7, (i + OFFSET) % 7
        if i >= HALF:
            col -= 26
            row += 0
            y = row * 10 + 82.4
        else:
            y = row * 10
        cells.append('<rect class="%s" x="%d" y="%s" width="8.4" height="8.4" rx="1.2"/>' % (lv, col * 10, g(y)))
    return "".join(cells)


TWO_W, TWO_H = 268.4, 150.8
WD_SVG, WD_W, WD_H, WD_C = bar_groups(WD_IT, 4, 1.2, BUSY_WD)
MO_SVG, MO_W, MO_H, MO_C = bar_groups(MO_IT, 2, 1.0, BUSY_MO)
SORT_T = merged([((n % 19) * 10, (n // 19) * 10, levels2(COUNTS)[i]) for n, i in
                 enumerate(sorted(range(NDAYS), key=lambda i: (-COUNTS[i], i)))])
SORT_W = merged([((n % 37) * 10, (n // 37) * 10, levels2(COUNTS)[i]) for n, i in
                 enumerate(sorted(range(NDAYS), key=lambda i: (-COUNTS[i], i)))])
ISO_W, ISO_H = 1000, 430


def sprite4():
    por = merged([(c * 10, r * 10, MONO[r][c]) for r in range(19) for c in range(19)])
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
            '<g id="cal-two">%s</g><g id="sort-t">%s</g><g id="sort-w">%s</g><g id="por">%s</g></defs></svg>'
            % (cal_two_cells(), SORT_T, SORT_W, por))


# ---- poster blocks
def head_blk(Z):
    def fn(x, y, w, h):
        o = [_t(x, y + 37, 34, "Orbyn Recap", "pft", 500, ls="-0.01em"),
             '<rect class="pill" x="%s" y="%s" width="238" height="52" rx="26"/>' % (g(x + 224), g(y)),
             _t(x + 224 + 24, y + 37, 34, "Sample data", "pfb"),
             _t(x + w, y + 37, 34, str(Z["year"]), "pfm", anchor="end", mono=True)]
        return o
    return Bk(52, fn)


def identity_blk(Z):
    nh = int(round(Z["name"] * 0.78 + 48))
    h = max(Z["av"], nh)

    def fn(x, y, w, hh):
        av = Z["av"]
        cx, cy = x + av / 2.0, y + h / 2.0
        o = ['<circle class="avbg" cx="%s" cy="%s" r="%s"/>' % (g(cx), g(cy), g(av / 2.0)),
             _t(cx, cy + max(MINT, av * 0.46) * 0.35, max(MINT, av * 0.46), "S", "pft", 500, anchor="middle"),
             _t(x + av + Z.get("ag", 26), y + h / 2.0 - (Z["name"] * 0.78 + 48) / 2.0 + Z["name"] * 0.78, Z["name"], PERSON, "pfh", 500, ls="-0.035em"),
             _t(x + av + Z.get("ag", 26), y + h / 2.0 - (Z["name"] * 0.78 + 48) / 2.0 + Z["name"] * 0.78 + 48, MINT, "@" + HANDLE, "pfm")]
        return o
    return Bk(h, fn)


def persona_blk(Z, w, title, line, with_line=True):
    lines = wrap_txt(line, Z["pline"], w) if with_line else []
    h = int(Z["ptitle"] * 1.1 + (10 + len(lines) * Z["pline"] * 1.3 if lines else 0))

    def fn(x, y, ww, hh):
        o = [_t(x, y + Z["ptitle"] * 0.88, Z["ptitle"], title, "pfh", 500, ls="-0.03em")]
        for i, ln in enumerate(lines):
            o.append(_t(x, y + Z["ptitle"] * 1.1 + 10 + Z["pline"] * (1.0 + 1.3 * i) - 2, Z["pline"], ln, "pfb"))
        return o
    return Bk(h, fn)


def stats_blk(Z, stats, cols):
    vb = Z["stat"] * 0.86
    rh = vb + MINT * 1.3 + 10
    rows = int(math.ceil(len(stats) / float(cols)))
    sg = Z.get("sg", 22)
    h = int(rows * rh + (rows - 1) * sg)

    def fn(x, y, w, hh):
        o = []
        cw = w / float(cols)
        for i, (val, lab, hl) in enumerate(stats):
            cx, cy = x + (i % cols) * cw, y + (i // cols) * (rh + sg)
            o.append(_t(cx, cy + vb, Z["stat"], val, "pfhl" if hl else "pft", 500, ls="-0.03em"))
            o.append(_t(cx, cy + vb + MINT * 1.3, MINT, lab, "pfm"))
        return o
    return Bk(h, fn)


def cal_blk(w, two, quiet):
    if two:
        s = w / TWO_W
        h = int(math.ceil(TWO_H * s))
        ref = "cal-two"
    else:
        s = w / CAL_VB_W
        h = int(math.ceil(68.4 * s))
        ref = "cal-ghost" if quiet else "cal-cells"
    return Bk(h, lambda x, y, ww, hh: ['<use href="#%s" %s/>' % (ref, tr(x, y, s))])


def lang_blk(Z, w, cols, quiet, maxn=5, inline=False):
    items = list(zip(LANGS, LANG_SHARE))[:maxn]
    n = len(items)
    rows = int(math.ceil(n / float(cols)))
    if quiet:
        return Bk(26 + 12 + 40, lambda x, y, ww, hh: [
            '<rect class="l0" x="%s" y="%s" width="%s" height="26" rx="4"/>' % (g(x), g(y), g(ww)),
            _t(x, y + 26 + 12 + 30, MINT, "No languages this year", "pfm")])
    h = 26 + 12 + 34 + (rows - 1) * 50 + 8

    def fn(x, y, ww, hh):
        o, cx = [], x
        inner = ww - 4 * (len(LANGS) - 1)
        for (nm, colr, _), sh in zip(LANGS, LANG_SHARE):
            sw = inner * sh / 100.0
            o.append('<rect x="%s" y="%s" width="%s" height="26" rx="4" fill="%s"/>' % (g(cx), g(y), g(sw), colr))
            cx += sw + 4
        cw = ww / float(cols)
        for i, ((nm, colr, _), sh) in enumerate(items):
            lx, ly = x + (i % cols) * (ww * 0.58 if inline else cw), y + 26 + 12 + 30 + (i // cols) * 50
            o.append('<rect x="%s" y="%s" width="24" height="24" rx="5" fill="%s"/>' % (g(lx), g(ly - 23), colr))
            o.append(_t(lx + 36, ly, MINT, nm, "pft"))
            if inline:
                o.append(_t(lx + 36 + len(nm) * MINT * 0.52 + 14, ly, MINT, "%d%%" % sh, "pfm", mono=True))
            else:
                o.append(_t(lx + cw - 12, ly, MINT, "%d%%" % sh, "pfm", anchor="end", mono=True))
        return o
    return Bk(h, fn)


def legend_blk(Z, w, cols):
    items = list(zip(LANGS, LANG_SHARE))
    rows = int(math.ceil(len(items) / float(cols)))
    h = 34 + (rows - 1) * 50 + 8

    def fn(x, y, ww, hh):
        o, cw = [], ww / float(cols)
        for i, ((nm, colr, _), sh) in enumerate(items):
            lx, ly = x + (i % cols) * cw, y + 30 + (i // cols) * 50
            o.append('<rect x="%s" y="%s" width="24" height="24" rx="5" fill="%s"/>' % (g(lx), g(ly - 23), colr))
            o.append(_t(lx + 36, ly, MINT, nm, "pft"))
            o.append(_t(lx + cw - 12, ly, MINT, "%d%%" % sh, "pfm", anchor="end", mono=True))
        return o
    return Bk(h, fn)


def hero_blk(size, lines, color="pfh"):
    h = int(len(lines) * size * 1.06 + 8)
    return Bk(h, lambda x, y, w, hh: [_t(x, y + size * 0.86 + i * size * 1.06, size, ln, color, 500, ls="-0.03em") for i, ln in enumerate(lines)])


def note_blk(lines, cls="pfhl"):
    h = int(len(lines) * MINT * 1.35 + 4)
    return Bk(h, lambda x, y, w, hh: [_t(x, y + MINT * 0.95 + i * MINT * 1.35, MINT, ln, cls, mono=True) for i, ln in enumerate(lines)])


def art_blk(kind, flex=1, minh=200, wide=False):
    def fn(x, y, w, h):
        if kind == "sorted":
            if w / h > 2.2:
                s, ox, oy = fit(368.4, 98.4, x, y, w, h)
                return ['<g %s><use href="#sort-w"/></g>' % tr(ox, oy, s)]
            s, ox, oy = fit(188.4, 198.4, x, y, w, h)
            return ['<g %s><use href="#sort-t"/></g>' % tr(ox, oy, s)]
        if kind == "portrait":
            s, ox, oy = fit(188.4, 188.4, x, y, w, h)
            return ['<g %s><use href="#por"/></g>' % tr(ox, oy, s)]
        raise ValueError("unknown art %r: the poster art is Sorted or Portrait" % kind)
    return Bk(minh, fn, flex, minh)


def head_year(kind):
    return QUIET_YEAR if kind == "quiet" else YEAR


def template_blocks(tpl, shape, Z, kind, w_col):
    """Returns (lead, body) block lists for a single-column or two-column plan."""
    q = kind == "quiet"
    wide = shape == "wide"
    stats = QUIET_STATS if q else SAMPLE_STATS
    title, line = ("Quiet year", QUIET_LINE) if q else (PERSONA_TITLE, PERSONA_LINE)
    lw, rw = w_col
    idb = identity_blk(Z)
    if tpl == "calendar":
        if wide:
            # the left column holds the identity, the persona and the two half-year calendar (cells about 12 px at the export);
            # the handle is the widest line, so it must clear the 48 px gutter
            assert Z["av"] + Z["ag"] + len("@" + HANDLE) * MINT * 0.55 <= lw, "handle too wide for the left column"
            cal = cal_blk(lw, False, q) if q else cal_blk(330, True, q)
            return ([idb, persona_blk(Z, lw, title, line), cal],
                    [stats_blk(Z, stats, 2), lang_blk(Z, rw, 2, q, 3, inline=True)])
        two = False
        return ([idb, persona_blk(Z, lw, title, line), stats_blk(Z, stats, 3)],
                [cal_blk(lw, shape == "tall" and Z.get("two"), q), lang_blk(Z, lw, 3, q)])
    if tpl == "sorted":
        hs = Z["hero"] if not wide else 56
        note = ["Busiest day %s," % md(BUSY_I), "%d contributions" % COUNTS[BUSY_I]] if wide else ["Busiest day %s, %d contributions" % (md(BUSY_I), COUNTS[BUSY_I])]
        lead = [idb, hero_blk(hs, [title]), persona_blk(dict(Z, ptitle=0), lw, "", line)] if False else [idb, hero_blk(hs, [title]), _line_blk(Z, lw, line), note_blk(note)]
        return lead, [art_blk("sorted", 1, 200)]
    if tpl == "portrait":
        return [idb, stats_blk(Z, stats[:1], 1)], [art_blk("portrait", 1, 240)]
    raise ValueError("unknown template %r: the studio has Calendar, Portrait and Sorted" % tpl)


def _line_blk(Z, w, line):
    lines = wrap_txt(line, Z["pline"], w)
    h = int(len(lines) * Z["pline"] * 1.3 + 4)
    return Bk(h, lambda x, y, ww, hh: [_t(x, y + Z["pline"] + i * Z["pline"] * 1.3 - 2, Z["pline"], ln, "pfb") for i, ln in enumerate(lines)])


def tpl_alt(tpl, fid, kind):
    """The text alternative says only what the chosen template draws."""
    if kind == "quiet":
        return poster_alt(kind)
    head = "Orbyn Recap %d poster for %s, @%s. Sample data." % (YEAR, PERSON, HANDLE)
    if tpl == "portrait":
        return ("%s The monogram S drawn as a 19 by 19 grid of day squares in four ink levels, with %s contributions beside it. "
                "No calendar and no language shares." % (head, num(TOTAL)))
    if tpl == "sorted":
        return ("%s Persona: %s. %s Busiest day %s, %d contributions. All 365 days of the year sorted from busiest to quietest in one square grid, "
                "the busiest day in the highlight colour. No language shares." % (head, PERSONA_TITLE, PERSONA_LINE, md(BUSY_I), int(COUNTS[BUSY_I])))
    shown = list(zip(LANGS, LANG_SHARE))[:3] if fid == "wide" else list(zip(LANGS, LANG_SHARE))
    cal = "The year as two half-years of weekly squares" if fid in ("story", "wide") else "The year as 53 weeks of squares"
    return ("%s Persona: %s. %s %s contributions, %d active days, a %d-day longest streak, %d pull requests, %d reviews, busiest day %s. %s, "
            "the busiest day in the highlight colour. Languages%s: %s."
            % (head, PERSONA_TITLE, PERSONA_LINE, num(TOTAL), ACTIVE, STREAK_N, PR_N, REV_N, md(BUSY_I), cal,
               " (top three)" if fid == "wide" else "", ", ".join("%s %d%%" % (n, sh) for (n, _, _), sh in shown)))


def tpl_svg(uid, tpl, fid, kind="sample", thumb=False, labelled=False):
    _, fname, W, H, shape = FMT[fid]
    Z = dict(ZS[shape], year=head_year(kind), two=(fid == "story"))
    M = Z["M"]
    inner_w = W - 2 * M
    if shape == "wide":
        lw = 496
        rw = inner_w - lw - 48
        lead, body = template_blocks(tpl, shape, Z, kind, (lw, rw))
        hb = head_blk(Z)
        gy = M + hb.h + 24
        parts = flow([hb], M, M, inner_w, hb.h, 0) + flow(lead, M, gy, lw, H - M - gy, 18) + flow(body, M + lw + 48, gy, rw, H - M - gy, 16)
    else:
        lead, body = template_blocks(tpl, shape, Z, kind, (inner_w, inner_w))
        parts = flow([head_blk(Z)] + lead + body, M, M, inner_w, H - 2 * M, 30, 56 if shape != "tall" else 70)
    q = kind == "quiet"
    tname = dict(TEMPLATES4)[tpl]
    alt = tpl_alt(tpl, fid, kind) + " Template %s, format %s, %d by %d." % (tname, fname, W, H)
    if thumb and labelled:
        return '<svg class="ps" viewBox="0 0 %d %d" role="img" aria-label="%s" focusable="false">%s</svg>' % (W, H, alt.replace('"', '&quot;'), "".join(parts))
    if thumb:
        return '<svg class="ps" viewBox="0 0 %d %d" aria-hidden="true" focusable="false">%s</svg>' % (W, H, "".join(parts))
    return ('<svg class="ps" viewBox="0 0 %d %d" role="img" aria-labelledby="%s-t %s-d"><title id="%s-t">Orbyn Recap %d poster, %s, %s</title>'
            '<desc id="%s-d">%s</desc>%s</svg>' % (W, H, uid, uid, uid, head_year(kind), PERSON, tname, uid, alt, "".join(parts)))


SCRIPT4 = """
(function(){
  var order=['light','dark','dim'],names={light:'Light',dark:'Dark',dim:'Dim'};
  function cur(){var t=document.documentElement.dataset.theme;return order.indexOf(t)<0?'light':t}
  function own(b){var f=b.closest('.th-light,.th-dark,.th-dim');if(!f)return null;return f.classList.contains('th-dark')?'dark':f.classList.contains('th-dim')?'dim':'light'}
  function sync(){var t=cur();document.querySelectorAll('.thb').forEach(function(b){var o=own(b)||t;b.setAttribute('aria-label','Theme: '+names[o])})}
  document.addEventListener('click',function(e){var b=e.target.closest('.thb');if(!b)return;if(own(b)){e.preventDefault();return}
    var n=order[(order.indexOf(cur())+1)%3],t=document.querySelector('header .tsw button[data-v="'+n+'"]');if(t)t.click();sync()});
  new MutationObserver(sync).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});sync();
})();
"""

# ---- the studio panel, preview and frames
ICON_OUT = '<svg class="ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M6.5 3.5h-3v9h9v-3M9.5 3.5h3v3M12.5 3.5l-5 5"/></svg>'
POST_TO = ["X", "LinkedIn", "Bluesky"]


def fit_box(W, H, bw, bh):
    s = min(bw / float(W), bh / float(H))
    return int(round(W * s)), int(round(H * s))


def preview_el(uid, tpl, fid, kind, bw, bh):
    W, H = FMT[fid][2:4]
    w, h = fit_box(W, H, bw, bh)
    return ('<div class="pv" style="width:%dpx;height:%dpx"><div class="pst">%s</div></div>'
            % (w, h, tpl_svg(uid, tpl, fid, kind)))


def thumb_btn(tpl, fid, kind, on, bw, bh):
    W, H = FMT[fid][2:4]
    w, h = fit_box(W, H, bw, bh)
    n = dict(TEMPLATES4)[tpl]
    return ('<button type="button" class="tb%s" aria-pressed="%s" aria-label="%s template">'
            '<span class="tbb" style="height:%dpx"><span class="tbi" style="width:%dpx;height:%dpx">%s</span></span><span class="tbl">%s</span></button>'
            % (" on" if on else "", "true" if on else "false", n, bh + 6, w, h, tpl_svg("", tpl, fid, kind, thumb=True), n))


def chips_el(fid):
    return '<div class="chips" role="group" aria-label="Format">%s</div>' % "".join(
        '<button type="button" class="chip" aria-pressed="%s">%s</button>' % ("true" if f[0] == fid else "false", f[1]) for f in FORMATS)


def share_sec(variant="full", status=None):
    """variant: full, noshare (canShare files false), noclip (clipboard write unsupported), bare (neither)."""
    save_pri = variant in ("noshare", "bare")
    top = "" if save_pri else '<button type="button" class="pri full">Share...</button>'
    save = '<button type="button" class="%s">Save image</button>' % ("pri full" if save_pri else "ghost")
    copyimg = '' if variant in ("noclip", "bare") else '<button type="button" class="ghost">Copy image</button>'
    copylink = '<button type="button" class="ghost">Copy link</button>'
    if save_pri:
        row = [copyimg, copylink]
        row = [x for x in row if x]
        grid = '<div class="shr%s">%s</div>' % (" two" if len(row) == 2 else " one", "".join(row))
        body = save + grid
    else:
        row = [x for x in (save, copyimg, copylink) if x]
        body = top + '<div class="shr%s">%s</div>' % (" two" if len(row) == 2 else "", "".join(row))
    st = '<p class="stt" role="status" style="margin:8px 0 0">%s</p>' % status if status else ""
    return body + st


def links_el(person=False, watch="Watch again"):
    items = (["Compare with someone"] if person else []) + [watch, "Try another name"]
    out = ''.join('<button type="button" class="lnk">%s</button>' % x for x in items)
    return '<div class="tl">%s</div>' % out


def panel_el(fid, tpl="calendar", kind="sample", variant="full", watch="Watch again", person=False, status=None):
    tpls = TEMPLATES4 if kind != "quiet" else TEMPLATES4[:1]
    thumbs = "".join(thumb_btn(t, fid, kind, t == tpl, 98, 128) for t, _ in tpls)
    pto = "".join('<button type="button" class="ghost">%s%s</button>' % (n, ICON_OUT) for n in POST_TO)
    tsec = '' if kind == "quiet" else '<div><h4>Template</h4><div class="tgrid" role="group" aria-label="Template">%s</div></div>' % thumbs
    return ('<div class="pnl">%s'
            '<div><h4>Format</h4>%s</div>'
            '<div><h4>Share</h4>%s</div>'
            '<div><h4>Post to</h4><div class="pto">%s</div></div>%s</div>'
            % (tsec, chips_el(fid), share_sec(variant, status), pto, links_el(person, watch)))


def studio_d(uid, tpl="calendar", fid="post", kind="sample", ph=640, **kw):
    pw = 520 if fid != "wide" else 560
    return ('<div class="stu">%s%s</div>' % (preview_el(uid, tpl, fid, kind, pw, ph), panel_el(fid, tpl, kind, **kw)))


def story_chrome(v):
    P = VP[v]
    segs = "".join('<span class="sg"><i style="width:100%"></i></span>' for _ in range(nseg(v)))
    return ('<div class="sch" style="height:%dpx;padding-top:%dpx">'
            '<div class="seg" role="progressbar" aria-label="Story progress" aria-valuemin="1" aria-valuemax="%d" aria-valuenow="%d">%s</div>'
            '<div class="sbt" style="margin-top:%dpx"><span class="sp"></span>%s'
            '<button type="button" class="ib" aria-label="Pause">%s</button>'
            '<button type="button" class="ib" aria-label="Close">%s</button></div></div>'
            % (P["chrome"], P["bar_top"], nseg(v), nseg(v), segs, P["bar_btn"], theme_btn(), ico_pause(), ico_close()))


LINKS_H = {"h": 24}


def phone_studio(uid, mode, kind="sample", end=False, tpl="calendar", fid="post", watch="Watch again", person=False, variant="full"):
    """mode: story (summary scene), card (card page) or bare (the studio alone). end shows the end of the page."""
    pad = 19 if mode == "story" else 16
    wcol = 375 - 2 * pad
    W, H = FMT[fid][2:4]
    pw, ph = fit_box(W, H, wcol, 460)
    tpls = TEMPLATES4 if kind != "quiet" else TEMPLATES4[:1]
    thumbs = "".join(thumb_btn(t, fid, kind, t == tpl, 98, 122) for t, _ in tpls)
    pto = "".join('<button type="button" class="ghost">%s%s</button>' % (n, ICON_OUT) for n in POST_TO)
    blocks = [
        (ph, '<div class="pv" style="width:%dpx;height:%dpx;margin:0 auto"><div class="pst">%s</div></div>' % (pw, ph, tpl_svg(uid, tpl, fid, kind))),
        (182, '<h4 class="ph4">Template</h4><div class="tscr" role="group" aria-label="Template">%s</div>' % thumbs),
        (58, '<h4 class="ph4">Format</h4>%s' % chips_el(fid)),
        (62, '<h4 class="ph4">Post to</h4><div class="ptr">%s</div>' % pto),
        (LINKS_H["h"], links_el(person, watch)),
    ]
    gaps = [14, 14, 14, 18]
    if kind == "quiet":
        del blocks[1]
        gaps = [14, 14, 18]
    body, total = "", 0
    for i, (h, html) in enumerate(blocks):
        gp = gaps[i] if i < len(gaps) else 0
        body += '<div style="height:%dpx;margin-bottom:%dpx;flex:none">%s</div>' % (h, gp, html)
        total += h + gp
    foot_h = 0
    if mode == "card":
        body += '<div style="height:72px;flex:none;margin-top:16px">%s</div>' % foot().replace('class="col rfoot"', 'class="rfoot" style="padding:0"')
        total += 16 + 72
    head_h = 64 if mode == "story" else (60 if mode == "card" else 0)
    vp = 740 - head_h - 64
    shift = max(0, total - vp) if end else 0
    top = ""
    if mode == "story":
        top = '<div style="padding:0 %dpx;flex:none">%s</div>' % (pad, story_chrome("p"))
    elif mode == "card":
        top = '<div class="rh" style="padding:0 16px;height:60px;flex:none"><span class="wm">Orbyn Recap</span>%s</div>' % theme_btn()
    bar = '<div class="sbar"><button type="button" class="pri">Share...</button><button type="button" class="ghost">Save image</button></div>'
    if variant == "noshare":
        bar = '<div class="sbar" style="grid-template-columns:1fr"><button type="button" class="pri">Save image</button></div>'
    return ('<div class="frame p"><div class="phw">%s<div class="phs" style="padding:0 %dpx"><div class="phin" style="margin-top:-%dpx;padding-top:%dpx">%s</div></div>%s</div></div>'
            % (top, pad, shift, 0 if end else (12 if mode != "story" else 8), body, bar))


def desktop_studio_frame(mode, uid, kind="sample", **kw):
    if mode == "story":
        P = VP["d"]
        av = avail("d")
        pad = (av - 640) // 2
        return ('<div class="frame d story"><div class="st" style="padding:0 %dpx"><div class="sin">%s'
                '<div class="sb" style="height:%dpx;padding-top:%dpx">%s</div></div></div></div>'
                % (P["gut"], story_chrome("d"), av, pad, studio_d(uid, kind=kind, **kw)))
    if mode == "card":
        return ('<div class="frame d"><div class="rc">%s<div class="col rm mid" style="max-width:none;align-items:center">%s</div>%s</div></div>'
                % (head(), studio_d(uid, kind=kind, ph=620, watch="Watch the story", **kw), foot()))
    return '<div class="frame d fullbleed">%s</div>' % studio_d(uid, kind=kind, ph=720, **kw)


def summary_frame(v, uid, kind="sample"):
    return desktop_studio_frame("story", uid, kind) if v == "d" else phone_studio(uid, "story", kind)


def card_frame(v, uid, kind="sample"):
    return desktop_studio_frame("card", uid, kind) if v == "d" else phone_studio(uid, "card", kind, watch="Watch the story")


# ---- pass 4 sections
STUDIO_IN = ("The poster preview cross-fades in over 300 ms when the template or format changes, and its frame animates to the new aspect on the field spring "
             "(stiffness 140, damping 22) with no layout jump; the panel does not move. Reduced motion: both snap.")


def rec(text):
    return " Recommendation: " + text


def sec_studio():
    d = desktop_studio_frame("bare", "st-d")
    p1 = phone_studio("st-p1", "bare")
    p2 = phone_studio("st-p2", "bare", end=True)
    body = ('<div class="pair">%s</div><div class="pair">%s%s</div>'
            % (fig("Desktop, 1280 by 800", d), fig("Phone, 375 by 740, top of the page", p1), fig("Phone, 375 by 740, end of the page (scrolled)", p2)))
    body = body.replace('<div class="pair"><figure class="fr"><figcaption>Desktop', '<div class="pair"><figure class="fr"><figcaption>Desktop', 1)
    cap = ("The share studio on its own, Calendar template and Post format. The final lists are Templates: Calendar, Portrait and Sorted; Formats: Post, Story and Wide; Post to: X, LinkedIn and Bluesky. "
           "Desktop is two columns: the poster preview scaled to fit the height and a 320 px panel whose top lines up with the poster's top "
           "(Template as one row of three live thumbnails, each with its name under it and the selected one ringed, Format chips, Share with Share... as the primary, Post to, then text links). "
           "On phone the poster comes first, then the three thumbnails in one row (they fit, so nothing scrolls sideways), the chips and the Post to row, with a sticky bottom bar holding Share... and Save image and the text links at the page end. "
           "Compare with someone is not offered for the sample, so it is absent from the links. "
           "Design assumption: each thumbnail carries its template name as a visible 13 px label and as its accessible name, and Post to uses one neutral open-in-new-tab arrow because the design record draws no network marks.")
    return section("recap-studio", "Share studio", cap, sprite4() + body + animline(STUDIO_IN))


def sec_templates():
    cells = ""
    notes = {"calendar": "Name, persona, six stats, the year calendar and the language bar, at every format.",
             "sorted": "The busiest-first grid under the persona as the headline, the busiest day called out.",
             "portrait": "The avatar as 19 by 19 day-cells, large, with the name and contributions."}
    for t, n in TEMPLATES4:
        cells += ('<div><div class="pv" style="width:380px;height:475px"><div class="pst">%s</div></div><div class="tpn">%s</div><div class="tpd">%s</div></div>'
                  % (tpl_svg("tp-" + t, t, "post", "sample"), n, notes[t]))
    frame = '<div class="frame d board"><div class="tpg">%s</div></div>' % cells
    cap = ("The three templates at Post (1080 by 1350): Calendar, Portrait and Sorted, each drawn from the sample data with the monogram S as the avatar (a Geist 500 letter in --th-text-title on --th-sf-05 in the header; the Portrait grid is a procedural approximation of the S), so the sample never fetches a picture. "
           "The language bar is part of Calendar at every format (Wide lists the top three). Rhythm, Languages and Depth are not templates; Depth stays only in the story, and the avatar is the monogram or photo element inside a template, not a template of its own. "
           "Poster text is never smaller than 34 px at the export, and the busiest day stays in the highlight colour.")
    return section("recap-studio-templates", "Templates", cap, fig("Desktop, 1280 wide, three at Post", frame)
                   + animline("each template is drawn once with no motion of its own; the live thumbnail cross-fades over 300 ms when the data or the format changes."))


def sec_formats():
    SC = 0.16
    cols = ""
    for fid, fname, W, H, shape in FORMATS:
        items = ""
        for t, n in TEMPLATES4:
            items += ('<div class="mxi"><span class="tbi" style="width:%dpx;height:%dpx">%s</span><span class="mxn">%s</span></div>'
                      % (round(W * SC), round(H * SC), tpl_svg("", t, fid, "sample", thumb=True, labelled=True), n))
        cols += '<div class="mxc"><div class="mxh">%s %d by %d</div>%s</div>' % (fname, W, H, items)
    inset = ('<div class="mxc"><div class="mxh">Calendar in Story, larger</div><span class="tbi" style="width:324px;height:576px">%s</span></div>'
             % tpl_svg("fm-in", "calendar", "story", "sample", thumb=True, labelled=True))
    frame = '<div class="frame d board"><div class="mx">%s%s</div></div>' % (cols, inset)
    cap = ("The three templates in each of the three formats, Post 1080 by 1350, Story 1080 by 1920 and Wide 1200 by 630, at 16% scale with the size above each column; every cell is restacked for its shape, not scaled: Story spreads the calendar into two half-years and gives art more height, "
           "and Wide splits into a words column and an art column. The inset shows Calendar in Story at 30%. "
           "Design assumption: in Wide the Calendar template lists the top three languages only, with the share after each name, because the full list cannot be 34 px on 630 px, and draws the year as two half-years under the persona (cells about 12 px at the export) because a 53 by 7 strip in a column that clears the stats by 48 px is under 10 px.")
    return section("recap-studio-formats", "Formats", cap, fig("Desktop, 1280 wide (the matrix is taller than 800 and scrolls with the page)", frame)
                   + animline("switching format cross-fades the preview over 300 ms while its frame springs to the new aspect; the cells do not fly."))


def sec_states():
    def item(inner, name, note):
        return '<div class="st-item">%s<div class="st-name">%s</div><div class="st-note">%s</div></div>' % (inner, name, note)

    def share_only(variant, status=None):
        return '<div style="width:320px">%s</div>' % share_sec(variant, status)

    r1 = ([
        item(share_only("full"), "Share... shown", "Where navigator.canShare with files is true: Share... is the primary."),
        item(share_only("noshare"), "Share... hidden", "Where canShare files is false: Save image becomes the primary and Share... is gone."),
        item(share_only("noclip"), "Copy image hidden, sharing files works", "Where navigator.canShare with files is true but clipboard.write is unsupported: Share... stays the primary and Copy image is absent; Save image and Copy link remain."),
        item(share_only("bare"), "Copy image hidden too", "Where clipboard.write is unsupported, Copy image is also gone; Save image and Copy link remain."),
    ])
    r1a, r1b = "".join(r1[:2]) + '<div class="st-item"></div>', "".join(r1[2:]) + '<div class="st-item"></div>'
    cf = lambda b, t: '<div class="srow">%s<span class="stt" role="status">%s</span></div>' % (b, t)
    r2 = "".join([
        item(cf('<button type="button" class="ghost">Save image</button>', "Saved"), "Saved", "Beside the button in --th-text-muted for 2 s, then gone. No toast."),
        item(cf('<button type="button" class="ghost">Copy image</button>', "Image copied"), "Image copied", "Same place, same 2 s."),
        item(cf('<button type="button" class="ghost">Copy link</button>', "Link copied"), "Link copied", "Same place, same 2 s."),
    ])
    r3 = "".join([
        item('<div class="fb"><button type="button" class="ghost">Copy image</button><p class="err" role="alert">%s<span>Couldn\'t copy the image.</span></p></div>' % icon("x", "ic err-ic"),
             "Copy image failed", "Plain words in --st-danger-fg with an icon; the button stays enabled."),
        item('<div class="fb"><button type="button" class="ghost">Save image</button><p class="err" role="alert">%s<span>Couldn\'t save the image. Try again.</span></p></div>' % icon("x", "ic err-ic"),
             "Save image failed", "Same style as the pass 3 save failure."),
    ])
    pto = '<div style="width:320px"><div class="pto">%s</div></div>' % "".join('<button type="button" class="ghost">%s%s</button>' % (n, ICON_OUT) for n in POST_TO)
    r4 = "".join([
        item(pto, "Post to", "Each opens the network's own compose page in a new tab with the text and the card link filled in. Nothing is posted for the person; they post it themselves."),
        item('<p class="mono" style="margin:0;max-width:34ch;font-size:15px;line-height:1.5;color:var(--th-text-title)">%s</p>' % SHARE_TEXT,
             "Share text", "Built from the data in plain words. No hashtags, no emoji. Used by Share... and the Post to links."),
        item('<div style="width:320px">%s</div>' % links_el(True), "Links for a real person", "Compare with someone appears only for a person who is not the sample."),
    ])

    def mid(fid, a, lab):
        W, H = FMT[fid][2:4]
        w, h = fit_box(W, H, 130, 150)
        return ('<div class="mxi"><div class="pv" style="width:%dpx;height:%dpx;opacity:%s"><div class="pst">%s</div></div><span class="mxn">%s</span></div>'
                % (w, h, a, tpl_svg("", "calendar", fid, "sample", thumb=True), lab))
    r5 = ('<div class="st-item" style="flex-direction:row;gap:28px;align-items:flex-end">%s%s%s</div>'
          % (mid("post", "1", "Before: Calendar, Post"),
             '<div class="mxi"><div style="position:relative;width:110px;height:150px"><div class="pv" style="position:absolute;left:0;top:0;width:120px;height:150px;opacity:.5"><div class="pst">%s</div></div>'
             '<div class="pv" style="position:absolute;left:0;top:0;width:84px;height:150px;opacity:.5"><div class="pst">%s</div></div></div><span class="mxn">Mid: 300 ms cross-fade</span></div>'
             % (tpl_svg("", "calendar", "post", "sample", thumb=True), tpl_svg("", "calendar", "story", "sample", thumb=True)),
             mid("story", "1", "After: Calendar, Story")))
    board = ('<div class="frame d board"><div class="bd"><div class="st-h">Which buttons show</div><div class="st-row">%s</div><div class="st-row">%s</div>'
             '<div class="st-h">Confirmations</div><div class="st-row">%s</div>'
             '<div class="st-h">Failures</div><div class="st-row">%s<div class="st-item"></div></div>'
             '<div class="st-h">Post to, share text and links</div><div class="st-row">%s</div>'
             '<div class="st-h">Template and format switch</div><div class="st-row">%s</div></div></div>' % (r1a, r1b, r2, r3, r4, r5))
    cap = ("The share actions in every state: which buttons show, the three confirmations, the failures, the Post to row with the share text, and the template and format switch drawn at its start, middle and end. "
           "Confirmations sit beside the button in muted text with no toast, and the pass 3 action states still show hover, pressed and busy. "
           "Design assumption: failure lines say Couldn't, matching 'We couldn't find that GitHub user.' (the older pass 3 frame now says it the same way), and the cross-fade is drawn as two flat half-opacity posters, with no gradient.")
    return section("recap-studio-states", "Studio states", cap, fig("Desktop, 1280 wide", board)
                   + animline("the confirmation fades in over 150 ms and out over 200 ms after 2 s. " + STUDIO_IN))


def sec_studio_themes():
    figs = ""
    for t, lab in (("light", "Light"), ("dark", "Dark"), ("dim", "Dim")):
        fr = desktop_studio_frame("story", "tm-" + t)
        fr = re.sub(r'<button type="button" class="ib thb" aria-label="Theme: Light">(.*?)</button>',
                    lambda m: '<span class="ib thb ind" role="img" aria-label="Theme: %s">%s</span>' % (lab, m.group(1)), fr, flags=re.S)
        figs += fig("%s, shown at half size (640 by 400; the frame is 1280 by 800)" % lab,
                    '<div class="scl th-%s" style="width:640px;height:400px">%s</div>' % (t, fr))
    cap = ("The studio scene in Light, Dark and Dim at half size, each forced to its own theme so all three read at once; the 36 px theme icon button shows a sun, a moon or a half-disc for the theme it is in, "
           "and the page switch above still changes every other frame. The poster surface is --th-card-bg in each, the thumbnail ring and the selected chip use --th-text-title, and the highlight is that theme's --hl.")
    return section("recap-studio-themes", "Studio in three themes", cap, '<div class="sclw">%s</div>' % figs
                   + animline("a theme change recolours cells over about 330 ms; the icon swaps with no motion."))


def sec_avatar():
    S = '<span class="ava" style="width:%dpx;height:%dpx;font-size:%dpx">S</span>'
    P = {v: VP[v] for v in ("d", "p")}

    def hello(v):
        Pv = P[v]
        b = Body(v)
        av = 88 if v == "d" else 64
        if v == "d":
            row = '<div class="hrow">%s<h3 class="t-disp" style="font-size:%dpx;height:%dpx;margin:0">%s</h3></div>' % (S % (av, av, 40), Pv["disp"], Pv["disp"], PERSON)
            b.add("display", row, Pv["disp"], 8)
            html, h = lede_block("@%s &middot; %d on GitHub" % (HANDLE, YEAR), 1)
            b.add("lede", html, h, Pv["gap_w"])
            fs = 360
        else:
            row = ('<div class="hrow" style="align-items:flex-start;gap:14px">%s<h3 class="t-disp" style="font-size:%dpx;height:%dpx;margin:0;width:%dpx">%s</h3></div>'
                   % (S % (av, av, 30), Pv["disp"], Pv["disp"] * 2, 337 - av - 14, PERSON))
            b.add("display", row, Pv["disp"] * 2, 8)
            html, h = lede_block("@%s &middot; %d on GitHub" % (HANDLE, YEAR), 2)
            b.add("lede", html, h, Pv["gap_w"])
            fs = 280
        cap, ch = cap_block("Your face, made of days.")
        b.add("field", '<svg class="fld" width="%d" height="%d" viewBox="0 0 188.4 188.4" role="img" aria-label="The monogram S as a 19 by 19 grid of day squares, four ink levels" style="margin:0 auto"><use href="#por"/></svg>' % (fs, fs), fs, Pv["gap_c"])
        b.add("caption", cap, ch)
        html_, _, _ = frame_story(v, 1, b)
        return html_

    # the four sizes
    sizes = ('<div class="avsz">'
             '<figure class="fr"><figcaption>Hello, desktop: 88 px</figcaption><div class="hrow">%s<span style="font-size:15px">next to the display name</span></div></figure>'
             '<figure class="fr"><figcaption>Hello, phone: 64 px</figcaption><div class="hrow">%s<span style="font-size:15px">next to the display name</span></div></figure>'
             '<figure class="fr"><figcaption>Loader: 40 px</figcaption><div class="hrow" style="gap:12px">%s<span style="font-size:18px;color:var(--th-text-body)">Reading %d for @%s</span></div></figure>'
             '<figure class="fr"><figcaption>Poster header: 56 px</figcaption><div class="hrow" style="gap:12px">%s<span class="wm">Orbyn Recap</span></div></figure></div>'
             % (S % (88, 88, 40), S % (64, 64, 30), S % (40, 40, 18), YEAR, HANDLE, S % (56, 56, 26)))
    grid = ('<div class="avsz"><figure class="fr"><figcaption>The sample avatar: the monogram</figcaption><div class="hrow">%s</div></figure>'
            '<figure class="fr"><figcaption>Drawn on 19 by 19 (361 cells), a procedural approximation of the S, four ink levels</figcaption>'
            '<svg class="fld" width="190" height="190" viewBox="0 0 188.4 188.4" role="img" aria-label="Monogram S on a 19 by 19 grid"><use href="#por"/></svg></figure>'
            '<figure class="fr"><figcaption>Then the cells leave in day order into the twelve month grids</figcaption>%s</figure></div>'
            % (S % (88, 88, 40), month_grids("d", 400)[0]))
    cap = ("The Hello portrait-from-days: a 19 by 19 grid of 361 cells with luminance mapped to the four ink levels. For the sample a procedural approximation of the monogram S (two arcs, not the Geist glyph) is drawn on the same grid, because the sample never fetches a picture. "
           "The frames show the portrait at rest in the field slot with the DOM avatar beside the name at 88 px on desktop and 64 px on phone; the strips below show the other sizes (40 px in the loader, 56 px in the poster header) and the hand-over to the month grids. "
           "The avatar is an element, not a template: the Portrait template draws this same 19 by 19 grid large on the poster. "
           "Design assumption: the portrait uses the four ink levels only and never the highlight colour, and the 361 cells leave 4 of the year's 365 days as ghosts, as the design record says."
           + rec("the portrait stage adds about 900 ms before the story starts; skip it on repeat views, not only under reduced motion."))
    body = ('<div class="pair">%s%s</div>%s%s' % (fig(DESK, hello("d")), fig(PHON, hello("p")), grid, sizes))
    return section("recap-avatar", "Avatar and portrait", cap, body
                   + animline("the portrait holds 900 ms, then its cells leave in day order on the field spring (stiffness 140, damping 22), taking their real levels as they land, while the DOM avatar fades in beside the name over 420 ms. Reduced motion: the portrait is skipped."))


def pass4_sections():
    return [sec_studio(), sec_templates(), sec_formats(), sec_states(), sec_studio_themes(), sec_avatar()]


PASS4_NAV = [("recap-studio", "Studio"), ("recap-studio-templates", "Templates"), ("recap-studio-formats", "Formats"),
             ("recap-studio-states", "Studio states"), ("recap-studio-themes", "Studio themes"), ("recap-avatar", "Avatar")]


# ================================================================ pass 6: compare
HANDLE_B = "sample-friend-example"
PERSON_B = "Sample Friend"
N_SEG_C = {"d": 7, "p": 6}  # desktop: six scenes plus the final page; phone skips In depth, so six segments


class Per(object):
    pass


def make_per(name, handle, counts, prs, rev, langs):
    p = Per()
    p.name, p.handle, p.counts = name, handle, counts
    anyc = any(counts)
    lv = levels2(counts) if anyc else ["l0"] * len(counts)
    p.lv = ["l4" if x == "hl" else x for x in lv]  # in a comparison the busiest day is not the highlight
    p.total = sum(counts)
    p.active = sum(1 for c in counts if c)
    best = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    p.streak = best
    p.prs, p.rev = prs, rev
    p.langs = langs
    p.wd_it = [[] for _ in range(7)]
    p.wd_tot, p.wd_days = [0] * 7, [0] * 7
    for i, c in enumerate(counts):
        if c:
            w = dow(i)
            p.wd_it[w].append((c, p.lv[i]))
            p.wd_tot[w] += c
            p.wd_days[w] += 1
    p.busy_wd = p.wd_tot.index(max(p.wd_tot)) if anyc else 0
    return p


def sample_year_b():
    r = LCG(20260317)
    s0, s1 = datetime.date(YEAR, 8, 3), datetime.date(YEAR, 9, 6)  # a 35 day streak
    busy = datetime.date(YEAR, 10, 29)
    probs = [0.30, 0.46, 0.44, 0.58, 0.86, 0.80, 0.62]  # Sunday first: Thursday and Friday carry the year
    counts = []
    for i in range(NDAYS):
        d = START + datetime.timedelta(days=i)
        w = (d.weekday() + 1) % 7
        active = (s0 <= d <= s1) or r.next() < probs[w]
        v = r.next()
        c = 0
        if active:
            c = 1 + int(v * v * 14)
            if w in (4, 5):
                c += int(r.next() * 5)
            else:
                r.next()
        else:
            r.next()
        counts.append(c)
    counts[(busy - START).days] = 47
    a, b = (s0 - START).days, (s1 - START).days
    counts[a - 1] = 0
    counts[b + 1] = 0
    run = 0  # break any other long run so the longest streak stays the forced 35 days
    for i in range(NDAYS):
        if a <= i <= b:
            run = 0
            continue
        run = run + 1 if counts[i] else 0
        if run >= 18 and i != (busy - START).days:
            counts[i] = 0
            run = 0
    return counts


COUNTS_B = sample_year_b()
LANGS_B_SRC = [("TypeScript", "#3178c6", 4100), ("Swift", "#f05138", 3300), ("Rust", "#dea584", 2600)]
_ACT_B = sum(1 for c in COUNTS_B if c)


def _rgb(v, bg=None):
    """#rrggbb or rgba(r,g,b,a) as an RGB tuple, blended over bg when it has alpha."""
    v = v.strip()
    if v.startswith("#"):
        return tuple(int(v[i:i + 2], 16) for i in (1, 3, 5))
    r, g_, b_, a = [float(x) for x in v[v.index("(") + 1:v.index(")")].split(",")]
    return tuple(a * c + (1 - a) * k for c, k in zip((r, g_, b_), bg or (255, 255, 255)))


def _lum(c):
    f = [(x / 255.0) / 12.92 if x / 255.0 <= 0.03928 else (((x / 255.0) + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def lang_slug(n):
    return re.sub(r"[^a-z0-9]", "", n.lower())


LANG_OUTLINE = {}  # (theme, slug, "s" shared at full alpha | "o" own at --own-alpha) -> contrast of the fill, filled below


def add_outline_tokens():
    """A language cell keeps its real colour. Where the fill, at its alpha, is under 3:1 against the page, the cell takes a 1 px inner outline in the ink token; checked per theme and language at build time."""
    cols = {}
    for n, c, _ in LANGS + LANGS_B_SRC:
        cols[n] = c
    for th, tk in THEMES.items():
        bg = _rgb(tk["--th-bg-page"])
        ink = _rgb(tk["--th-text-heading"], bg)
        assert contrast(ink, bg) >= 3.0, (th, "ink token is under 3:1")
        own = float(tk["--own-alpha"])
        for n, c in cols.items():
            f = _rgb(c)
            for kind, al in (("s", 1.0), ("o", own)):
                fill = tuple(al * x + (1 - al) * y for x, y in zip(f, bg))
                cr = contrast(fill, bg)
                LANG_OUTLINE[(th, lang_slug(n), kind)] = cr
                tk["--ol-%s-%s" % (lang_slug(n), kind)] = "none" if cr >= 3.0 else "var(--cell-ink)"
                assert cr >= 3.0 or contrast(ink, bg) >= 3.0


add_outline_tokens()
PA = make_per(PERSON, HANDLE, COUNTS, 130, 200,
              [(n, c, d) for (n, c, _), d in zip(LANGS, LANG_CELLS)])
PB = make_per(PERSON_B, HANDLE_B, COUNTS_B, 88, 241,
              [(n, c, d) for (n, c, _), d in zip(LANGS_B_SRC, lr([w for _, _, w in LANGS_B_SRC], _ACT_B))])
PE = make_per(PERSON_B, HANDLE_B, [0] * NDAYS, 0, 0, [])  # a year with no public activity
PL = make_per("Alexandria Montgomery-Featherstone", "sample-alexandria-montgomery-feather-ex", COUNTS, 130, 200, PA.langs)
assert PA.busy_wd != PB.busy_wd and PB.streak == 35 and PB.total != PA.total, (PA.busy_wd, PB.busy_wd, PB.streak, PB.total)


def rows_of(pa, pb):
    return [("contributions", pa.total, pb.total, num(pa.total), num(pb.total)),
            ("active days", pa.active, pb.active, str(pa.active), str(pb.active)),
            ("longest streak", pa.streak, pb.streak, "%d days" % pa.streak, "%d days" % pb.streak),
            ("pull requests", pa.prs, pb.prs, str(pa.prs), str(pb.prs)),
            ("reviews", pa.rev, pb.rev, str(pa.rev), str(pb.rev))]


def cls_for(role, lv):
    if role == 0 or lv == "l0":
        return lv
    return {"l1": "k1", "l2": "k2", "l3": "k3", "l4": "k4"}[lv]


SWC = ["var(--cell-ink)", "var(--hl)"]
TXC = ["tt", "thl"]


def lgi(role, text):
    return '<span class="lg"><i style="background:%s"></i>%s</span>' % (SWC[role], text)


def key_html(pa, pb, a_extra="", b_extra=""):
    return '<div class="key">%s%s</div>' % (lgi(0, pa.name + a_extra), lgi(1, pb.name + b_extra))


def trunc(txt, size, maxw, k=0.52):
    n = int(maxw / (size * k))
    return txt if len(txt) <= n else txt[:max(1, n - 1)] + "…"


def set_label(x, y, role, text, fs):
    return ('<rect class="%s" x="%s" y="%s" width="12" height="12" rx="3"/><text class="mn %s" x="%s" y="%s" font-size="%d">%s</text>'
            % ("l4" if role == 0 else "k4", g(x), g(y - 11), TXC[role], g(x + 20), g(y), fs, text))


def lang_cells_n(days):
    return max(1, int(days / 5.0 + 0.5))


# ---------------------------------------------------------------- fields
def months_set(W, cols, rows, per, role):
    p = W / (cols * 7 + (cols - 1) * 2)
    mh = 6 * p
    out = []
    for m in range(12):
        c, r = m % cols, m // cols
        ox, oy = c * (7 * p + 2 * p), r * (mh + 2 * p)
        first = datetime.date(YEAR, m + 1, 1)
        fi = (first - START).days
        nd = (datetime.date(YEAR + (m == 11), (m + 1) % 12 + 1, 1) - first).days
        for d in range(nd):
            slot = (first.weekday() + 1) % 7 + d
            out.append(cell(ox + (slot % 7) * p, oy + (slot // 7) * p, p, cls_for(role, per.lv[fi + d])))
    return "".join(out), int(math.ceil(rows * mh + (rows - 1) * 2 * p))


def year_cal(v, W, per, role):
    out = []
    if v == "p":
        p = W / 26.84
        hg, gap = 6.84 * p, 16
        for i in range(NDAYS):
            x, y = half_pos(i, p, hg, gap)
            out.append(cell(x, y, p, cls_for(role, per.lv[i])))
        return "".join(out), int(math.ceil(2 * hg + gap))
    p = W / 52.84
    for i in range(NDAYS):
        out.append(cell(((i + OFFSET) // 7) * p, ((i + OFFSET) % 7) * p, p, cls_for(role, per.lv[i])))
    return "".join(out), int(math.ceil(6.84 * p))


def c_names_html(v, pa, pb):
    fs = 70 if v == "d" else 36
    h = int(fs * 1.06) if v == "d" else int(fs * 1.06) * 2
    return ('<div class="cnames %s" style="font-size:%dpx;height:%dpx"><span class="cn"><i class="sw s0"></i>%s</span><span class="cn"><i class="sw s1"></i>%s</span></div>'
            % (v, fs, h, pa.name, pb.name)), h


def scene_c1(v, pa=PA, pb=PB):
    P, b = VP[v], Body(v)
    html, h = c_names_html(v, pa, pb)
    b.add("names", html, h, 14 if v == "d" else 12)
    html, h = lede_block("%d on GitHub" % YEAR)
    b.add("lede", html, h, P["gap_w"])
    cols, rows = 4, 3
    if v == "d":
        W = (P["stage"] - 48) // 2
        ga, ha = months_set(W, cols, rows, pa, 0)
        gb, hb = months_set(W, cols, rows, pb, 1)
        inner = (set_label(0, 14, 0, "@" + pa.handle, 14) + set_label(W + 48, 14, 1, "@" + pb.handle, 14)
                 + '<g transform="translate(0 30)">%s</g><g transform="translate(%d 30)">%s</g>' % (ga, W + 48, gb))
        Hh = 30 + ha
    else:
        W = P["stage"]
        ga, ha = months_set(W, cols, rows, pa, 0)
        gb, hb = months_set(W, cols, rows, pb, 1)
        inner = (set_label(0, 14, 0, "@" + pa.handle, 13) + '<g transform="translate(0 26)">%s</g>' % ga
                 + set_label(0, 26 + ha + 14 + 14, 1, "@" + pb.handle, 13) + '<g transform="translate(0 %d)">%s</g>' % (26 + ha + 14 + 26, gb))
        Hh = 26 + ha + 14 + 26 + hb
    b.add("field", svg(P["stage"], Hh, inner, "Two sets of twelve month grids, one for each person, one square per day"), Hh)
    return b


def scene_c2(v, pa=PA, pb=PB):
    P, b = VP[v], Body(v)
    fs = 150 if v == "d" else 52
    nh, lh = (24, 26) if v == "d" else (20, 20)
    col = ('<div class="cf"><div class="cfn" style="height:%dpx;line-height:%dpx"><i class="sw s%d"></i>%s</div>'
           '<div class="cfv s%d" style="font-size:%dpx;height:%dpx">%s</div><div class="cfl" style="height:%dpx">contributions in %d</div></div>')
    h = nh + 6 + fs + lh
    html = ('<div class="cfs">%s%s</div>' % (col % (nh, nh, 0, pa.name, 0, fs, fs, num(pa.total), lh, YEAR),
                                          col % (nh, nh, 1, pb.name, 1, fs, fs, num(pb.total), lh, YEAR)))
    b.add("figures", html.replace('class="cfs"', 'class="cfs" style="height:%dpx"' % h), h, P["gap_w"])
    W = P["stage"]
    ga, ha = year_cal(v, W, pa, 0)
    gb, hb = year_cal(v, W, pb, 1)
    lab = 22
    inner = (set_label(0, 14, 0, "@" + pa.handle, 14 if v == "d" else 13) + '<g transform="translate(0 %d)">%s</g>' % (lab, ga)
             + set_label(0, lab + ha + 14 + 14, 1, "@" + pb.handle, 14 if v == "d" else 13) + '<g transform="translate(0 %d)">%s</g>' % (lab + ha + 14 + lab, gb))
    Hh = lab + ha + 14 + lab + hb
    b.add("field", svg(W, Hh, inner, "Two calendars on one scale, the first person above the second"), Hh, P["gap_c"])
    html, ch = cap_block("%d active days and %d active days" % (pa.active, pb.active))
    b.add("caption", html, ch)
    return b


def scene_c3(v, pa=PA, pb=PB):
    P, b = VP[v], Body(v)
    html, h = head_block(v, "Side by side, day by day.")
    b.add("headline", html, h, P["gap_w"])
    cap, ch = cap_block("Drag to turn both. Both years use one height scale.")
    H = rem(v, b) - P["gap_c"] - ch
    mx = max(max(pa.counts), max(pb.counts))
    out = ""
    if v == "d":
        pw = (P["stage"] - 24) // 2
        ph = H - 30
        ia = iso_view(pw, ph, -30, 45, hmax=9.0, counts=pa.counts, lvls=pa.lv, mx=mx, pre="d")
        ib = iso_view(pw, ph, -30, 45, hmax=9.0, counts=pb.counts, lvls=pb.lv, mx=mx, pre="e")
        out = (set_label(0, 14, 0, "@" + pa.handle, 14) + set_label(pw + 24, 14, 1, "@" + pb.handle, 14)
               + '<g transform="translate(0 30)">%s</g><g transform="translate(%d 30)">%s</g>' % (ia, pw + 24, ib))
    else:
        ph = (H - 2 * 26 - 8) // 2
        pw = P["stage"]
        ia = iso_view(pw, ph, PHONE_VIEW[0], PHONE_VIEW[1], hmax=PHONE_HMAX, counts=pa.counts, lvls=pa.lv, mx=mx, pre="d")
        ib = iso_view(pw, ph, PHONE_VIEW[0], PHONE_VIEW[1], hmax=PHONE_HMAX, counts=pb.counts, lvls=pb.lv, mx=mx, pre="e")
        out = (set_label(0, 14, 0, "@" + pa.handle, 13) + '<g transform="translate(0 26)">%s</g>' % ia
               + set_label(0, 26 + ph + 8 + 14, 1, "@" + pb.handle, 13) + '<g transform="translate(0 %d)">%s</g>' % (26 + ph + 8 + 26, ib))
        H = 26 + ph + 8 + 26 + ph
    b.add("field", svg(P["stage"], int(H), out, "Two isometric years on one shared height scale"), int(H), P["gap_c"])
    b.add("caption", cap, ch)
    return b


def lcell(x, y, p, colr, name, kind):
    """A language cell: its real colour, inset by half a pixel so the 1 px outline (token, none when the fill passes 3:1) stays inside."""
    s = round(p * 0.84, 2)
    return ('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" style="stroke:var(--ol-%s-%s)" stroke-width="1"/>'
            % (g(x + 0.5), g(y + 0.5), g2(s - 1), g2(s - 1), g2(p * 0.12), colr, lang_slug(name), kind))


def pair_bars(v, W, H, pa, pb):
    c = 2
    ga = [[x for x in bar_cells(pa.wd_it[w])] if pa.wd_it[w] else [] for w in range(7)]
    gb = [[x for x in bar_cells(pb.wd_it[w])] if pb.wd_it[w] else [] for w in range(7)]
    maxn = max(len(x) for x in ga + gb)
    rows_max = int(math.ceil(maxn / float(c)))
    top, axis = 22, 28
    ig, bg = 0.5, 1.6
    units = 7 * (2 * c + ig) + 6 * bg
    p = min(W / units, (H - top - axis) / float(rows_max))
    x0 = (W - units * p) / 2.0
    yb = top + rows_max * p
    fs = 14 if v == "d" else 12
    out = []
    for w in range(7):
        gx = x0 + w * ((2 * c + ig + bg) * p)
        for role, grp, bx in ((0, ga[w], gx), (1, gb[w], gx + (c + ig) * p)):
            for j, lv in enumerate(grp):
                out.append(cell(bx + (j % c) * p, yb - (j // c + 1) * p, p, cls_for(role, lv)))
            per = (pa, pb)[role]
            if w == per.busy_wd:
                top_y = yb - int(math.ceil(len(grp) / float(c))) * p
                out.append('<text class="mn %s" x="%s" y="%s" text-anchor="middle" font-size="%d">%d</text>'
                           % (TXC[role], g(bx + c * p / 2.0), g(top_y - 6), fs - 1, per.wd_tot[w]))
        out.append('<text class="mn tmu" x="%s" y="%s" text-anchor="middle" font-size="%d">%s</text>'
                   % (g(gx + (2 * c + ig) * p / 2.0), g(yb + 20), fs, WD[w]))
    return int(math.ceil(yb + axis)), "".join(out)


def scene_c4(v, pa=PA, pb=PB):
    P, b = VP[v], Body(v)
    b.add("eyebrow", text_block("t-eb", "By weekday", 20), 20, P["eb_gap"])
    html, h = head_block(v, "When you each work.")
    b.add("headline", html, h, P["gap_w"])
    b.add("key", key_html(pa, pb), 20, P["gap_c"])
    cap, ch = cap_block("Busiest: %s on %ss, %s on %ss. One square is %d contributions." % (pa.name, WDF[pa.busy_wd], pb.name, WDF[pb.busy_wd], BAR_UNIT),
                        1 if v == "d" else 2)
    H = rem(v, b) - P["gap_c"] - ch
    Hh, inner = pair_bars(v, P["stage"], H, pa, pb)
    b.add("field", svg(P["stage"], Hh, inner, "Paired weekday bars of squares, the first person then the second, for each day"), Hh, P["gap_c"])
    b.add("caption", cap, ch)
    return b


def lang_rows(pa, pb):
    da, db = dict((n, d) for n, _, d in pa.langs), dict((n, d) for n, _, d in pb.langs)
    col = dict((n, c) for n, c, _ in pa.langs + pb.langs)
    sa, sb = lr([d for _, _, d in pa.langs], 100), lr([d for _, _, d in pb.langs], 100)
    sha, shb = dict(zip([n for n, _, _ in pa.langs], sa)), dict(zip([n for n, _, _ in pb.langs], sb))
    shared = [n for n, _, _ in pa.langs if n in db]
    only_a = [n for n, _, _ in pa.langs if n not in db]
    only_b = [n for n, _, _ in pb.langs if n not in da]
    return [(n, col[n], da.get(n), db.get(n), sha.get(n), shb.get(n)) for n in shared + only_a + only_b]


def lang_field(v, W, pa, pb):
    rows = lang_rows(pa, pb)
    out = []
    ghostn = 10
    if v == "d":
        pitch, pitch_y = 15, 50
        xa, xb = 246, 678
        for r, (n, colr, ga_, gb_, sa_, sb_) in enumerate(rows):
            y = 22 + r * pitch_y
            out.append('<rect x="0.5" y="%s" width="13" height="13" rx="3" fill="%s" style="stroke:var(--ol-%s-s)" stroke-width="1"/><text class="tt" x="24" y="%s" font-size="17">%s</text>' % (g(y - 11.5), colr, lang_slug(n), g(y), n))
            tag = ""
            if ga_ is None:
                tag = "Only @" + pb.handle
            elif gb_ is None:
                tag = "Only @" + pa.handle
            if tag:
                out.append('<text class="tmu" x="24" y="%s" font-size="13">%s</text>' % (g(y + 19), tag))
            for role, days, share, bx in ((0, ga_, sa_, xa), (1, gb_, sb_, xb)):
                out.append('<rect class="%s" x="%d" y="%s" width="10" height="10" rx="2.5"/>' % ("l4" if role == 0 else "k4", bx - 16, g(y - 10)))
                shared = ga_ is not None and gb_ is not None
                if days is None:
                    for j in range(ghostn):
                        out.append(cell(bx + j * pitch, y - 12, pitch, "l0"))
                else:
                    n_ = lang_cells_n(days)
                    cells = "".join(lcell(bx + j * pitch, y - 12, pitch, colr, n, "s" if shared else "o") for j in range(n_))
                    out.append('<g%s>%s</g>' % ("" if shared else ' style="opacity:var(--own-alpha)"', cells))
                    out.append('<text class="mn tmu" x="%s" y="%s" font-size="13">%d%%</text>' % (g(bx + n_ * pitch + 8), g(y), share))
        Hh = 22 + len(rows) * pitch_y - 14
    else:
        pitch, pitch_y = 11.5, 60
        for r, (n, colr, ga_, gb_, sa_, sb_) in enumerate(rows):
            y = 16 + r * pitch_y
            out.append('<rect x="0.5" y="%s" width="11" height="11" rx="3" fill="%s" style="stroke:var(--ol-%s-s)" stroke-width="1"/><text class="tt" x="20" y="%s" font-size="15">%s</text>' % (g(y - 10.5), colr, lang_slug(n), g(y), n))
            tag = ""
            if ga_ is None:
                tag = "Only @" + pb.handle
            elif gb_ is None:
                tag = "Only @" + pa.handle
            if tag:
                out.append('<text class="tmu" x="%s" y="%s" font-size="12">%s</text>' % (g(24 + len(n) * 15 * 0.55 + 8), g(y), tag))
            for k, (role, days, share) in enumerate(((0, ga_, sa_), (1, gb_, sb_))):
                yy = y + 8 + k * 16
                out.append('<rect class="%s" x="0" y="%s" width="8" height="8" rx="2"/>' % ("l4" if role == 0 else "k4", g(yy)))
                shared = ga_ is not None and gb_ is not None
                if days is None:
                    for j in range(ghostn):
                        out.append(cell(14 + j * pitch, yy - 2, pitch, "l0"))
                else:
                    n_ = lang_cells_n(days)
                    cells = "".join(lcell(14 + j * pitch, yy - 2, pitch, colr, n, "s" if shared else "o") for j in range(n_))
                    out.append('<g%s>%s</g>' % ("" if shared else ' style="opacity:var(--own-alpha)"', cells))
                    out.append('<text class="mn tmu" x="%s" y="%s" font-size="12">%d%%</text>' % (g(14 + n_ * pitch + 6), g(yy + 8), share))
        Hh = 16 + len(rows) * pitch_y - 10
    return Hh, "".join(out)


def scene_c5(v, pa=PA, pb=PB):
    P, b = VP[v], Body(v)
    b.add("eyebrow", text_block("t-eb", "Languages", 20), 20, P["eb_gap"])
    html, h = head_block(v, "You both write TypeScript.")
    b.add("headline", html, h, P["gap_w"])
    b.add("key", key_html(pa, pb), 20, P["gap_c"])
    cap, ch = cap_block("Each square is 5 active days. Shared languages are in full colour; a language only one of you writes is a little fainter and tagged Only @login.", 1 if v == "d" else 3)
    Hh, inner = lang_field(v, P["stage"], pa, pb)
    b.add("field", svg(P["stage"], Hh, inner, "Language rows: shared languages first, then each person's own, as rows of squares for each person"), Hh, P["gap_c"])
    b.add("caption", cap, ch)
    return b


def score_field(v, W, pa, pb):
    rows = rows_of(pa, pb)
    d = v == "d"
    vw = 150 if d else 78
    N = 21 if d else 12
    pitch = (W / 2.0 - vw - 14) / N
    pitch_y = 66 if d else 70
    fv = 26 if d else 18
    fl = 15 if d else 13
    out = []
    cx = W / 2.0
    for r, (lab, a, bb, ta, tb) in enumerate(rows):
        y = r * pitch_y
        more = pa if a > bb else pb if bb > a else None
        role = 0 if a > bb else 1
        txt = '<tspan class="tmu">%s</tspan>' % lab
        if more is None:
            txt += '<tspan class="tmu" dx="10">Same</tspan>'
        else:
            txt += '<tspan class="%s" dx="10">More: @%s</tspan>' % (TXC[role], more.handle)
        out.append('<text x="%s" y="%s" text-anchor="middle" font-size="%d">%s</text>' % (g(cx), g(y + 14), fl, txt))
        yb = y + 24 if d else y + 30
        mx = max(a, bb) or 1
        na = N if a == mx else max(1, int(N * a / float(mx) + 0.5)) if a else 0
        nb = N if bb == mx else max(1, int(N * bb / float(mx) + 0.5)) if bb else 0
        for j in range(na):
            out.append(cell(cx - 6 - (j + 1) * pitch, yb, pitch, "l4"))
        for j in range(nb):
            out.append(cell(cx + 6 + j * pitch, yb, pitch, "k4"))
        out.append('<text class="tt" x="0" y="%s" font-size="%d" font-weight="500" letter-spacing="-0.02em">%s</text>' % (g(yb + pitch * 0.84 + (3 if d else 1)), fv, ta if a else "None"))
        out.append('<text class="thl" x="%s" y="%s" font-size="%d" font-weight="500" text-anchor="end" letter-spacing="-0.02em">%s</text>' % (g(W), g(yb + pitch * 0.84 + (3 if d else 1)), fv, tb if bb else "None"))
    return len(rows) * pitch_y - (10 if d else 8), "".join(out)


def scene_c6(v, pa=PA, pb=PB):
    P, b = VP[v], Body(v)
    b.add("eyebrow", text_block("t-eb", "Scorecard", 20), 20, P["eb_gap"])
    html, h = head_block(v, "The year, row by row.")
    b.add("headline", html, h, P["gap_w"])
    b.add("key", key_html(pa, pb), 20, P["gap_c"])
    cap, ch = cap_block("Each bar is scaled to the larger value in its row.")
    Hh, inner = score_field(v, P["stage"], pa, pb)
    b.add("field", svg(P["stage"], Hh, inner, "Five rows, each with a bar of squares extending left for the first person and right for the second"), Hh, P["gap_c"])
    b.add("caption", cap, ch)
    return b


CSCENES = [
    ("01-face-off", "Compare 1: Face-off", scene_c1, 1,
     "The Face-off scene at rest: both names in a row on desktop and stacked on phone, each beside its colour square (the first person in ink, the second in the highlight colour), the lede 2026 on GitHub, and two sets of twelve month grids, one per person, side by side on desktop and stacked on phone, each labelled with its colour square and handle. "
     "The progress bar has seven segments on desktop and six on phone (the phone story skips In depth), the first full to 60%. Both people carry Sample data. "
     "Design assumption: the phone sets use four columns by three rows (cells about 10 px) so both sets of twelve fit stacked on a 656 px body.",
     "Cells assemble month by month in both sets at once with a wave spread of 900 ms, the second set starting 120 ms after the first. The names rise 18px over 420 ms with cubic-bezier(.16,1,.3,1), then 60 ms apart. Scene exit: the old text fades out over 200 ms. Dwell 6000 ms."),
    ("02-totals", "Compare 2: Totals", scene_c2, 2,
     "The Totals scene at rest: two figures side by side, each over its own name and colour square, then two calendars on one scale, the first person above the second (53 by 7 on desktop, two stacked half-years on phone), each labelled, with the active days under both. "
     "Recommendation: keep it; it is the quickest read of who did more.",
     "Both odometers roll each digit column over 1200 to 1500 ms, the second starting 120 ms after the first. Cells recolour over about 330 ms. Scene exit: text fades out over 200 ms. Dwell 6000 ms."),
    ("03-in-depth", "Compare 3: In depth", scene_c3, 3,
     "The In depth scene at rest, desktop only: two isometric years side by side, at the default view, on one shared height scale (the busier day sets the scale, so the second year stands lower), each labelled. "
     "The same drag turns both. Desktop only: the phone story skips this scene because two 3D years do not read at 375 px (two years of 366 columns each fit in about 230 px of height, so the columns are two to three pixels wide and only the height difference reads). "
     "The comparison is therefore seven segments on desktop and six on phone. Scene numbering stays stable and names the scenes, not the phone position: the phone runs 1, 2, 4, 5, 6, 7 as segments 1 to 6.",
     "Columns rise on the field spring (stiffness 140, damping 22) in wave order with a spread of 520 ms in both years at once. It never rotates on its own; one drag turns both, and on release both spring to the nearest snap view (-30, 0, 30 degrees). Dwell 8000 ms."),
    ("04-rhythm", "Compare 4: Rhythm", scene_c4, 4,
     "The Rhythm scene at rest: paired weekday bars, the first person's bar then the second's, for each day, one square per 8 contributions on a shared scale, the busiest day of each person with its total above its bar, and a mono axis. "
     "A key names both people beside their colours and the caption names each person's busiest weekday. On phone this is segment 3 of 6 (scene 4).",
     "Cells regroup into bars on the field spring with a wave spread of 520 ms. Each person's busiest total counts up over 900 to 1100 ms. The old columns lower first, then the cells regroup. Dwell 8000 ms on phone (two-line caption)."),
    ("05-languages", "Compare 5: Languages", scene_c5, 5,
     "The Languages scene at rest: labelled rows (swatch, name, a row of squares per person, share), the shared languages (TypeScript and Rust) first on the same row index in full language colour, then each person's own at the token --own-alpha with the tag Only @login, the other person's column showing that row as ghost squares. The alpha is computed per theme as the lowest value at which the blended own-language colours (Python, Go, JavaScript, Swift) reach 3:1 against the page: Light 0.90, Dark 0.82, Dim 0.85 (0.4 gave 1.1 to 3.1:1). Colours that cannot reach 3:1 even at full alpha are the language's own limit, not the fade: on Light, Go is 2.5:1 and JavaScript 1.3:1, so they cannot pass by fill. Cells whose colour is under 3:1 against the page (Rust, Go and JavaScript on Light, shared or own; none on Dark or Dim) carry a 1 px ink inner outline so the shape still reads; the colour itself is not changed, and the build asserts every filled cell passes by fill or by outline. "
     "The headline names a shared language. Labelled rows keep every square above 10 px on phone, where two year-long grids side by side would not. On phone this is segment 4 of 6 (scene 5).",
     "Rows fill square by square with a wave spread of 700 ms, shared rows first. Shares count up over 900 to 1100 ms. Dwell 8000 ms on phone."),
    ("06-scorecard", "Compare 6: Scorecard", scene_c6, 6,
     "The Scorecard scene at rest: five rows, contributions, active days, longest streak, pull requests and reviews, each with its name over a bar of squares extending to each side from a centre line, the first person leftwards in ink and the second rightwards in the highlight colour, the values at the outer ends and More: @login in the row label (Same when equal). "
     "On phone this is segment 5 of 6 (scene 6).",
     "Bars grow square by square outwards from the centre with a wave spread of 520 ms, row by row 60 ms apart. Values count up over 900 to 1100 ms. Dwell 6000 ms."),
]


def csc_section(sid, title, fn, k, cap, anim):
    global SEGS
    saved, SEGS = SEGS, dict(N_SEG_C)
    try:
        figs = ""
        for v, lab in (("d", DESK), ("p", PHON)):
            if v == "p" and k == 3:
                continue  # In depth is desktop only
            kk = k - 1 if (v == "p" and k > 3) else k
            html, _, _ = frame_story(v, kk, fn(v))
            figs += '<figure class="fr"><figcaption>%s</figcaption>%s</figure>' % (lab + ("" if v == "d" or k < 3 else ", segment %d of 6" % kk), html)
    finally:
        SEGS = saved
    return section("recap-compare-" + sid, title, cap, '<div class="pair">%s</div>%s' % (figs, animline(anim)))


# ---------------------------------------------------------------- compare posters
ZC = {"tall": dict(M=72, nm=60), "wide": dict(M=48, nm=52)}
CVAL = 40  # value size in the scorecard rows; every poster word stays 34 px or more


def csprite_cells(per, role, two):
    cells = []
    for i in range(NDAYS):
        cls = cls_for(role, per.lv[i])
        if two:
            x, y = half_pos(i, 10, 68.4, 14)
        else:
            x, y = ((i + OFFSET) // 7) * 10, ((i + OFFSET) % 7) * 10
        cells.append((x, y, cls))
    return merged(cells)


def sprite6():
    defs = ""
    for key, per, role in (("a0", PA, 0), ("b1", PB, 1), ("b0", PB, 0), ("a1", PA, 1)):
        defs += '<g id="ccal-%s">%s</g>' % (key, csprite_cells(per, role, False))
    for key, per, role in (("a0", PA, 0), ("b1", PB, 1)):
        defs += '<g id="ctwo-%s">%s</g>' % (key, csprite_cells(per, role, True))
    defs += '<g id="ccal-g">%s</g><g id="ctwo-g">%s</g>' % (csprite_cells(PE, 0, False), csprite_cells(PE, 0, True))
    # one row of the loader for the second person, in the highlight colour
    rects = []
    for c in range(NCOLS):
        i = c * 7 + 2 - OFFSET
        lv = PB.lv[i] if 0 <= i < NDAYS else "l0"
        lv = cls_for(1, lv) if c < 33 else "l0"
        rects.append('<rect class="%s" x="%d" y="0" width="%s" height="%s" rx="1.2"/>' % (lv, c * PITCH, CELL, CELL))
    defs += '<g id="row-b">%s</g>' % "".join(rects)
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>%s</defs></svg>' % defs


def per_key(per):
    return "g" if per is PE else ("b" if per is PB else "a")


def ccal_blk(w, per, role, two=False):
    k = per_key(per)
    ref = ("ctwo-" if two else "ccal-") + (k if k == "g" else "%s%d" % (k, role))
    if two:
        s = w / TWO_W
        h = int(math.ceil(TWO_H * s))
    else:
        s = w / CAL_VB_W
        h = int(math.ceil(68.4 * s))
    return Bk(h, lambda x, y, ww, hh: ['<use href="#%s" %s/>' % (ref, tr(x, y, s))])


def c_name_parts(x, y, w, per, role, nm):
    sw = 38
    o = ['<rect class="%s" x="%s" y="%s" width="%d" height="%d" rx="8"/>' % ("l4" if role == 0 else "k4", g(x), g(y + (nm * 0.78 - sw) / 2.0 + 2), sw, sw),
         _t(x + sw + 18, y + nm * 0.78, nm, trunc(per.name, nm, w - sw - 18, 0.5), "pfh", 500, ls="-0.03em"),
         _t(x, y + nm * 0.78 + 46, MINT, "@" + trunc(per.handle, MINT, w, 0.55), "pfm")]
    return o


def c_name_h(nm):
    return int(nm * 0.78 + 46 + 10)


def cnames_blk(Z, w, pa, pb, stacked):
    nm = Z["nm"]
    nh = c_name_h(nm)
    if stacked:
        return Bk(nh * 2 + 8, lambda x, y, ww, hh: c_name_parts(x, y, ww, pa, 0, nm) + c_name_parts(x, y + nh + 8, ww, pb, 1, nm))
    cw = (w - 48) / 2.0
    return Bk(nh, lambda x, y, ww, hh: c_name_parts(x, y, cw, pa, 0, nm) + c_name_parts(x + cw + 48, y, cw, pb, 1, nm))


def flow3(top, mid, bot, x, y, w, h, gap):
    """Top / middle / bottom rhythm: the first group is packed at the top, the last group sits on the bottom edge and the middle group is centred in the space between."""
    def stack(g_):
        return sum(b.h for b in g_) + gap * (len(g_) - 1)
    ht, hm, hbot = stack(top), stack(mid), stack(bot)
    assert ht + hm + hbot + 2 * gap <= h + 0.01, "flow3 overflow: %s %s %s > %s" % (ht, hm, hbot, h)
    out = []
    for grp, y0 in ((top, y), (mid, y + ht + (h - ht - hbot - hm) / 2.0), (bot, y + h - hbot)):
        cy = y0
        for b in grp:
            out += b.fn(x, cy, w, b.h)
            cy += b.h + gap
    return out


def cscore_line(x, y, w, rows, pitch, N=12):
    """Wide: one column of rows on a single line each, the label between the two bars."""
    out = []
    vw, lw = 176, 290
    cx = x + w / 2.0
    pc = (w / 2.0 - lw / 2.0 - vw - 16) / N
    for r, (lab, a, bb, ta, tb) in enumerate(rows):
        yy = y + r * pitch
        mid = yy + pitch / 2.0
        mx = max(a, bb) or 1
        na = N if a == mx else (max(1, int(N * a / float(mx) + 0.5)) if a else 0)
        nb = N if bb == mx else (max(1, int(N * bb / float(mx) + 0.5)) if bb else 0)
        top = mid - pc * 0.84 / 2.0
        for j in range(na):
            out.append(cell(cx - lw / 2.0 - (j + 1) * pc, top, pc, "l4"))
        for j in range(nb):
            out.append(cell(cx + lw / 2.0 + j * pc, top, pc, "k4"))
        if a == 0:
            for j in range(3):
                out.append(cell(cx - lw / 2.0 - (j + 1) * pc, top, pc, "l0"))
        if bb == 0:
            for j in range(3):
                out.append(cell(cx + lw / 2.0 + j * pc, top, pc, "l0"))
        out.append(_t(cx, mid + 12, MINT, lab, "pfm", anchor="middle"))
        out.append(_t(x, mid + 14, CVAL, ta if a else "None", "pft" if a else "pfm", 500, ls="-0.02em"))
        out.append(_t(x + w, mid + 14, CVAL, tb if bb else "None", "pfhc" if bb else "pfm", 500, anchor="end", ls="-0.02em"))
    return out


def cscore_draw(x, y, w, rows, pitch, N, pa, pb):
    out = []
    vw = 170
    side = w / 2.0 - vw - 14
    pc = side / N
    cx = x + w / 2.0
    for r, (lab, a, bb, ta, tb) in enumerate(rows):
        yy = y + r * pitch
        out.append(_t(cx, yy + 32, MINT, lab, "pfm", anchor="middle"))
        y2 = yy + 46
        mx = max(a, bb) or 1
        na = N if a == mx else (max(1, int(N * a / float(mx) + 0.5)) if a else 0)
        nb = N if bb == mx else (max(1, int(N * bb / float(mx) + 0.5)) if bb else 0)
        top = y2 + (CVAL - pc * 0.84) / 2.0
        for j in range(na):
            out.append(cell(cx - 10 - (j + 1) * pc, top, pc, "l4"))
        if a == 0:
            for j in range(3):
                out.append(cell(cx - 10 - (j + 1) * pc, top, pc, "l0"))
        for j in range(nb):
            out.append(cell(cx + 10 + j * pc, top, pc, "k4"))
        if bb == 0:
            for j in range(3):
                out.append(cell(cx + 10 + j * pc, top, pc, "l0"))
        out.append(_t(x, y2 + 33, CVAL, ta if a else "None", "pft" if a else "pfm", 500, ls="-0.02em"))
        out.append(_t(x + w, y2 + 33, CVAL, tb if bb else "None", "pfhc" if bb else "pfm", 500, anchor="end", ls="-0.02em"))
    return out


def cscore_blk(Z, w, pa, pb, wide, story=False):
    rows = rows_of(pa, pb)
    if wide:
        mn = 5 * 60

        def fnw(x, y, ww, hh):
            pitch = min(72, hh / 5.0)
            return cscore_line(x, y + (hh - 5 * pitch) / 2.0, ww, rows, pitch)
        return Bk(mn, fnw, flex=1, minh=mn)
    if story:
        return Bk(5 * 132 - 10, lambda x, y, ww, hh: cscore_draw(x, y, ww, rows, 132, 16, pa, pb))
    mn = 5 * 82 - 10

    def fn(x, y, ww, hh):
        pitch = min(128, (hh + 10) / 5.0)
        return cscore_draw(x, y + (hh - (5 * pitch - 10)) / 2.0, ww, rows, pitch, 16, pa, pb)
    return Bk(mn, fn, flex=1, minh=mn)


def cside_blk(Z, w, pa, pb, wide, story=False):
    nm = 54 if not wide else Z["nm"]
    cw = (w - 48) / 2.0
    nh = c_name_h(nm)
    calh = 0 if wide else int(math.ceil(TWO_H * cw / TWO_W))
    mn = nh + 48 + 5 * (50 if wide else 76) + (0 if wide else 24 + calh)

    def fn(x, y, ww, hh):
        out = []
        top = y + nh
        bot = y + hh - (0 if wide else calh)
        band = bot - top
        pitch = min(150 if story else 130 if not wide else 76, (band - 48) / 5.0)
        ys = top + (band - 5 * pitch) / 2.0  # the figures sit in the middle band, between the names and the calendars
        for role, per in ((0, pa), (1, pb)):
            x0 = x + role * (cw + 48)
            out += c_name_parts(x0, y, cw, per, role, nm)
            vs = 44 if wide else 48
            for r, (lab, a, bb, ta, tb) in enumerate((rows_of(pa, pb))):
                val = (ta, tb)[role]
                zero = (a, bb)[role] == 0
                txt = "None" if zero else val
                out.append(_t(x0, ys + r * pitch + vs * 0.8, vs, txt, ("pfm" if zero else ("pft", "pfhc")[role]), 500, ls="-0.02em"))
                out.append(_t(x0 + len(txt) * vs * 0.58 + 16, ys + r * pitch + vs * 0.8, MINT, lab, "pfm"))
            if not wide:
                blk = ccal_blk(cw, per, role, True)
                out += blk.fn(x0, y + hh - calh, cw, calh)
        return out
    return Bk(mn, fn, flex=1, minh=mn)


def ccals_blk(w, pa, pb, wide):
    if wide:
        cw = (w - 24) / 2.0
        ba, bb_ = ccal_blk(cw, pa, 0), ccal_blk(cw, pb, 1)
        return Bk(ba.h, lambda x, y, ww, hh: ba.fn(x, y, cw, hh) + bb_.fn(x + cw + 24, y, cw, hh))
    ba, bb_ = ccal_blk(w, pa, 0), ccal_blk(w, pb, 1)
    return Bk(ba.h * 2 + 14, lambda x, y, ww, hh: ba.fn(x, y, ww, ba.h) + bb_.fn(x, y + ba.h + 14, ww, bb_.h))


def cpost_svg(uid, tpl, fid, kind="sample", thumb=False, swap=False):
    _, fname, W, H, shape = FMT[fid]
    pa, pb = PA, PB
    if kind == "empty":
        pb = PE
    if kind == "long":
        pa = PL
    if swap:
        pa, pb = pb, pa
    Z = dict(ZC[shape], year=YEAR)
    M = Z["M"]
    inner_w = W - 2 * M
    wide = shape == "wide"
    hb = head_blk(Z)
    story = fid == "story"
    if tpl == "scorecard":
        nb, rb, cb = cnames_blk(Z, inner_w, pa, pb, not wide), cscore_blk(Z, inner_w, pa, pb, wide, story), ccals_blk(inner_w, pa, pb, wide)
        if wide:
            parts = flow([hb, nb, rb], M, M, inner_w, H - 2 * M, 16)  # Wide drops the calendars: five single-line rows read better than a 3 and 2 split with a thin strip
        elif story:
            parts = flow3([hb, nb], [rb], [cb], M, M, inner_w, H - 2 * M, 30)
        else:
            parts = flow([hb, nb, rb, cb], M, M, inner_w, H - 2 * M, 16 if wide else 30, None if wide else 70)
    else:
        parts = flow([hb, cside_blk(Z, inner_w, pa, pb, wide, story)], M, M, inner_w, H - 2 * M, 16 if wide else 30, None if wide else 70)
    tname = dict(CTEMPLATES)[tpl]
    alt = ("Compare poster for %s and %s, %d. Template %s, format %s, %d by %d." % (pa.name, pb.name, YEAR, tname, fname, W, H))
    if thumb:
        return '<svg class="ps" viewBox="0 0 %d %d" aria-hidden="true" focusable="false">%s</svg>' % (W, H, "".join(parts))
    return ('<svg class="ps" viewBox="0 0 %d %d" role="img" aria-labelledby="%s-t %s-d"><title id="%s-t">Orbyn Recap %d compare poster, %s and %s</title>'
            '<desc id="%s-d">%s</desc>%s</svg>' % (W, H, uid, uid, uid, YEAR, pa.name, pb.name, uid, alt, "".join(parts)))


CTEMPLATES = [("scorecard", "Scorecard"), ("side", "Side by side")]


def clinks_el(person=False, watch="Watch again"):
    out = "".join('<button type="button" class="lnk">%s</button>' % x for x in ("Swap", "Compare others", "Back to @" + HANDLE))
    return '<div class="tl">%s</div>' % out


_UID = {"n": 0}


def cform_el(name2="", first=HANDLE):
    _UID["n"] += 1
    n = _UID["n"]
    ok = bool(name2)
    return ('<div class="cform"><div class="cfh">Compare with someone</div>%s%s<div class="crow"><button type="submit" class="launch"%s>Compare</button>'
            '<button type="button" class="lnk">Cancel</button></div></div>'
            % (user_field("cf%d-a" % n, "First GitHub username", first), user_field("cf%d-b" % n, "Second GitHub username", name2),
               "" if ok else " disabled"))


def with_compare(fn, *a, **kw):
    global TEMPLATES4, tpl_svg, links_el, SEGS
    saved = (TEMPLATES4, tpl_svg, links_el, SEGS)
    TEMPLATES4, tpl_svg, links_el, SEGS = CTEMPLATES, cpost_svg, clinks_el, dict(N_SEG_C)
    try:
        return fn(*a, **kw)
    finally:
        TEMPLATES4, tpl_svg, links_el, SEGS = saved


def with_entry(name2, fn, *a, **kw):
    """The Summary or card page with Compare with someone opened: the links line becomes the second username field."""
    global links_el, TEMPLATES4, tpl_svg
    saved = (links_el, TEMPLATES4, tpl_svg)
    links_el = lambda person=False, watch="Watch again": cform_el(name2)
    LINKS_H["h"] = 196
    try:
        return fn(*a, **kw)
    finally:
        links_el, TEMPLATES4, tpl_svg = saved
        LINKS_H["h"] = 24


def compare_studio(mode, uid, **kw):
    return with_compare(desktop_studio_frame, mode, uid, **kw)


def compare_phone(uid, mode, **kw):
    return with_compare(phone_studio, uid, mode, **kw)


# ---------------------------------------------------------------- compare css
def theme_css6():
    rules = []
    am = {"1": 0.30, "2": 0.52, "3": 0.76, "4": 1.0}
    fm = {"t": 1.0, "a": 0.72, "b": 0.5}
    for k, a in am.items():
        for f, m in fm.items():
            rules.append(".e%s%s{fill:color-mix(in srgb,var(--hl) %d%%,var(--th-bg-page))}" % (k, f, round(a * m * 100)))
    rules.append(".e0t{fill:color-mix(in srgb,var(--cell-ink) calc(var(--cell-ghost-alpha)*100%),var(--th-bg-page))}")
    return "\n".join(rules) + "\n"


CSS6 = r"""
/* ---- pass 6: compare ---- */
.thl{fill:var(--hl-tx)}.pfhc{fill:var(--hl-tx)}
.shb{fill:var(--hl)}
.cnames{display:flex;white-space:nowrap}
.cnames.d{gap:56px;align-items:center}
.cnames.p{flex-direction:column}
.cn{display:inline-flex;align-items:center;gap:.26em;font-weight:500;letter-spacing:-.03em;line-height:1.06;height:1.06em}
.sw{width:.4em;height:.4em;border-radius:.07em;flex:none;display:inline-block}
.sw.s0{background:var(--cell-ink)}
.sw.s1{background:var(--hl)}
.cfs{display:flex;gap:48px}
.p .cfs{gap:16px}
.cf{flex:1 1 0;min-width:0}
.cfn{display:flex;align-items:center;gap:8px;font-size:18px;color:var(--th-text-body);white-space:nowrap}
.p .cfn{font-size:14px}
.cfn .sw{width:12px;height:12px;border-radius:3px}
.cfv{font-weight:500;line-height:1;letter-spacing:-.05em;font-variant-numeric:tabular-nums;margin-top:6px}
.cfv.s0{color:var(--th-text-title)}
.cfv.s1{color:var(--hl-tx)}
.cfl{font-size:18px;line-height:26px;color:var(--th-text-body)}
.p .cfl{font-size:14px;line-height:20px}
.cform{display:flex;flex-direction:column;gap:8px;width:100%}
.cform .uf{flex:none;width:100%}
.cfh{font-size:13px;line-height:20px;color:var(--th-text-muted);margin-bottom:-2px}
.crow{display:flex;align-items:center;gap:16px}
.crow .launch{flex:none;min-width:112px}
.p .crow .launch{flex:none}
.cprow{display:flex;flex-direction:column;gap:12px}
.cpost{display:flex;flex-direction:column;gap:28px;padding:36px 40px}
.cpost .mx{padding:0}
.cfrm{display:flex;flex-direction:column;gap:8px;width:380px}
.cfrm .uf{flex:none;width:100%}
.cfrm .launch{align-self:flex-start}
"""


def _dframe(html, cls="frame d"):
    return '<div class="%s">%s</div>' % (cls, html)


def landing_c(p, v, **kw):
    return _dframe(landing(p, v, compare=True, **kw), "frame " + v)


def row_svg_b():
    return ('<svg class="cal" viewBox="0 0 %s %s" role="img" aria-label="Fifty-three squares in one row for the second person, a scan passing across">'
            '<use href="#row-b"/><g>%s</g></svg>'
            % (52 * PITCH + CELL, CELL, band(35, 1).replace('class="sh"', 'class="shb"')))


def loading_c(v):
    main = ('<div class="col rm mid"><div class="slot">%s</div><p class="ld" role="status">Reading %d for @%s</p>'
            '<div class="slot">%s</div><p class="ld" role="status">Reading %d for @%s</p>'
            '<button type="button" class="ghost">Cancel</button></div>' % (row_svg(), YEAR, HANDLE, row_svg_b(), YEAR, HANDLE_B))
    return _dframe('<div class="rc">%s%s%s</div>' % (head(), main, foot()), "frame " + v)


def cpair(items):
    return '<div class="pair">%s</div>' % "".join(fig(l, h) for l, h in items)


CE_ERR_B = ("not-found", "We couldn't find @sample-friend-exampl on GitHub. Both names are kept.", "x", None)
CE_ERR_A = ("not-found", "We couldn't find @sample-person-exampl on GitHub. Both names are kept.", "x", None)


def sec_compare_entry():
    rows = []
    rows.append(cpair([("Empty: both fields empty, Compare disabled. Desktop, 1280 by 800", landing_c("ce1-d", "d")),
                       ("Empty. Phone, 375 by 740", landing_c("ce1-p", "p"))]))
    rows.append(cpair([("One name typed, Compare still disabled. Desktop", landing_c("ce2-d", "d", name=HANDLE)),
                       ("One name typed. Phone", landing_c("ce2-p", "p", name=HANDLE))]))
    rows.append(cpair([("Both typed, Compare enabled. Desktop", landing_c("ce3-d", "d", name=HANDLE, name2=HANDLE_B)),
                       ("Both typed. Phone", landing_c("ce3-p", "p", name=HANDLE, name2=HANDLE_B))]))
    rows.append(cpair([("Loading: both recaps read in parallel, two rows. Desktop", loading_c("d")),
                       ("Loading. Phone", loading_c("p"))]))
    rows.append(cpair([("Error: the second login failed, the message names it, both names kept. Desktop",
                        landing_c("ce5-d", "d", name=HANDLE, name2="sample-friend-exampl", error=CE_ERR_B, invalid2=True)),
                       ("Error, second login. Phone",
                        landing_c("ce5-p", "p", name=HANDLE, name2="sample-friend-exampl", error=CE_ERR_B, invalid2=True))]))
    rows.append(cpair([("Error: the first login failed. Desktop",
                        landing_c("ce6-d", "d", name="sample-person-exampl", name2=HANDLE_B, error=CE_ERR_A, invalid=True)),
                       ("Error, first login. Phone",
                        landing_c("ce6-p", "p", name="sample-person-exampl", name2=HANDLE_B, error=CE_ERR_A, invalid=True))]))
    rows.append(cpair([("Card page for a person who is not the sample: Compare with someone is offered. Desktop",
                        desktop_studio_frame("card", "ce7-d", person=True))]))
    rows.append(cpair([("Card page after Compare with someone: the links line becomes the form, first name filled, second empty, Compare disabled. Desktop",
                        with_entry("", desktop_studio_frame, "card", "ce8-d")),
                       ("Same, end of the page (scrolled). Phone",
                        with_entry("", phone_studio, "ce8-p", "card", end=True, watch="Watch the story"))]))
    rows.append(cpair([("Summary after Compare with someone, both names typed, Compare enabled. Desktop",
                        with_entry(HANDLE_B, desktop_studio_frame, "story", "ce9-d")),
                       ("Same, end of the page (scrolled). Phone",
                        with_entry(HANDLE_B, phone_studio, "ce9-p", "story", end=True))]))
    cap = ("How a comparison starts. On the landing page Compare two people adds a second username field and the button reads Compare; it stays disabled until both names are typed (empty, one name, both). "
           "After Compare the two recaps load in parallel, drawn as two loader rows, the second in the highlight colour. An error names the login that failed (the second or the first), marks that field and keeps both names. "
           "On the final pages Compare with someone is a text link that is not offered for the sample, so it is drawn on a page for a person who is not the sample (design assumption: the same sample data stands in for a real login, so the poster still carries Sample data); "
           "pressing it turns the links line into an inline form with the current person's name filled and a second field. The route is /compare/{a}/{b}?year=. "
           "The comparison story that follows is seven segments on desktop and six on phone, which skips In depth.")
    return section("recap-compare-entry", "Compare: entry", cap, sprite6() + "".join(rows)
                   + animline("the second field slides in over 200 ms with a 150 ms opacity fade, no shake; the two loader scans run 4200 ms, the second offset by 700 ms, and a cell shows its level when the band's centre passes it with a 330 ms cross-fade. An error fades in over 150 ms, linear."))


def sec_compare_final():
    d1 = compare_studio("story", "c7-d", tpl="scorecard")
    p1 = compare_phone("c7-p", "story", tpl="scorecard")
    p2 = compare_phone("c7-p2", "story", tpl="scorecard", end=True)
    d2 = compare_studio("story", "c7-d2", tpl="side")
    p3 = compare_phone("c7-p3", "story", tpl="side")
    body = cpair([("Scorecard template, Post format. Desktop, 1280 by 800", d1), ("Phone, 375 by 740, top of the page", p1),
                  ("Phone, end of the page (scrolled)", p2)]) + cpair([("Side by side template. Desktop", d2), ("Side by side. Phone", p3)])
    cap = ("The compare final page: seven of seven segments on desktop and six of six on phone, the compare poster in the studio from the single-person pages (labelled thumbnails of the two templates, Format chips Post, Story and Wide, Share... as primary, Save image, Copy image, Copy link, Post to X, LinkedIn and Bluesky) "
           "and the text links Swap, Compare others and Back to @sample-person-example. The Scorecard poster is 1080 by 1350 with both names beside their colour squares, the five rows (contributions, active days, longest streak, pull requests, reviews) with bars of squares to each side and both mini calendars; Side by side puts the two people in two columns with the same five figures and a calendar each. Poster text is 34 px or more. "
           "Design assumption: Swap trades the two people and their colours (the first is always ink), so the names stay beside their colour and the URL becomes /compare/{b}/{a}. "
           "The links are the Sharing set plus Swap, Compare others and Back to @a. Scorecard is the default template.")
    return section("recap-compare-07-final", "Compare 7: Final", cap, body
                   + animline("the poster rises 10 px and fades in over 420 ms with cubic-bezier(.16,1,.3,1); both mini calendars' cells fly in from the Scorecard's positions on the field spring (stiffness 140, damping 22) with a wave spread of 520 ms. A template or format change cross-fades 300 ms. Swap cross-fades 330 ms and the colours trade places. Reduced motion: cells snap, text fades over 150 ms."))


def _pv(svg_, w, h):
    return '<div class="pv" style="width:%dpx;height:%dpx"><div class="pst">%s</div></div>' % (w, h, svg_)


def sec_compare_posters():
    SC = 0.22
    rows = ""
    for t, n in CTEMPLATES:
        cols = ""
        for fid, fname, W, H, shape in FORMATS:
            cols += ('<div class="mxc"><div class="mxh">%s %d by %d</div>%s</div>'
                     % (fname, W, H, _pv(cpost_svg("", t, fid, "sample", thumb=True), round(W * SC), round(H * SC))))
        rows += '<div class="cprow"><div class="tpn">%s</div><div class="mx" style="padding:0">%s</div></div>' % (n, cols)
    frame1 = '<div class="frame d board"><div class="cpost">%s</div></div>' % rows
    tiles = ""
    for t, n in CTEMPLATES:
        for th, lab in (("light", "Light"), ("dark", "Dark"), ("dim", "Dim")):
            tiles += ('<div class="tile th-%s"><div class="tn">%s, %s</div>%s</div>'
                      % (th, n, lab, _pv(cpost_svg("cp-%s-%s" % (t, th), t, "post"), 360, 450)))
    frame2 = '<div class="frame d board"><div class="tiles" style="flex-wrap:wrap;padding:24px 36px;height:auto">%s</div></div>' % tiles
    cap = ("Both compare templates in the three formats, Post 1080 by 1350, Story 1080 by 1920 and Wide 1200 by 630, at 22% scale with the size above each, then in Light, Dark and Dim at 1/3 scale. "
           "Each cell is restacked for its shape, not scaled; the Story posters are laid out on purpose in three bands, the header and names at the top, the five rows in the middle and the calendars on the bottom edge, rather than packed at the top. The first person is ink and the second is the theme's --hl in every theme, with the name beside its colour square. "
           "Design assumption: the Wide Scorecard drops the calendars and sets the five rows in one column, each on a single line with the label between the two bars of twelve squares, because five rows plus two calendars cannot be 34 px on 630 px; at full size the earlier three-and-two split with a thin calendar strip was cramped and uneven, and one column with longer bars reads better. The Wide Side by side also has no calendars, five stat lines per person at 44 px. "
           "Recommendation: the Wide formats are the first to cut for comparisons, since each shows less than Post. Cells whose colour is under 3:1 carry a 1 px ink inner outline so the shape still reads (the language rows only; the posters draw no language cells). A link preview is not built.")
    return section("recap-compare-posters", "Compare posters", cap,
                   fig("Formats, desktop width 1280 (taller than 800, scrolls with the page)", frame1) + fig("Themes, desktop width 1280", frame2)
                   + animline("nothing; the posters are stills. A theme change recolours cells over about 330 ms."))


def sec_compare_states():
    def item(inner, name, note):
        return '<div class="st-item">%s<div class="st-name">%s</div><div class="st-note">%s</div></div>' % (inner, name, note)

    share_c = ("My %d on GitHub next to Sample Friend: %s contributions to %s." % (YEAR, num(PA.total), num(PB.total)))
    url = "/compare/%s/%s?year=%d&amp;template=scorecard&amp;format=post" % (HANDLE, HANDLE_B, YEAR)
    r1 = "".join([
        item('<p class="mono" style="margin:0;max-width:34ch;font-size:15px;line-height:1.5;color:var(--th-text-title)">%s</p>' % share_c,
             "Share text", "Plain words from the data, neutral, no hashtags or emoji. Used by Share... and Post to."),
        item('<p class="mono" style="margin:0;max-width:40ch;font-size:13px;line-height:1.5;color:var(--th-text-body);word-break:break-all">%s</p>' % url,
             "Copy link", "Copies the compare URL with the template and format in it."),
        item('<div class="srow"><button type="button" class="ghost">Copy link</button><span class="stt" role="status">Link copied</span></div>',
             "Confirmation", "Image copied, Saved and Link copied work as on the single page: inline, muted, 2 s, no toast."),
    ])
    r2 = "".join([
        item(_pv(cpost_svg("", "scorecard", "post", "empty", thumb=True), 190, 238), "Second person with no public activity",
             "One side is zero: the bars show three ghost squares, the value reads None and the calendar is all ghost. The first person is unchanged."),
        item(_pv(cpost_svg("", "side", "post", "empty", thumb=True), 190, 238), "Side by side, same case", "None in muted text, a ghost calendar, no highlight cell."),
        item(_pv(cpost_svg("", "scorecard", "post", "long", thumb=True), 190, 238), "Long names",
             "Names truncate with an ellipsis at the poster width and handles at 39 characters; the full name stays in the image alt text."),
    ])
    same_a = ('<div class="cfrm">%s%s<p class="err" role="alert">%s<span>Enter two different usernames.</span></p><button type="submit" class="launch" disabled>Compare</button></div>'
              % (user_field("cs-a", "First GitHub username", HANDLE), user_field("cs-b", "Second GitHub username", HANDLE.upper(), invalid=True, describedby=None), icon("x", "ic err-ic")))
    same_b = ('<div class="cfrm">%s%s<p class="err" role="alert">%s<span>Those two usernames are the same GitHub account. Try two different people.</span></p><button type="submit" class="launch">Compare</button></div>'
              % (user_field("cs-c", "First GitHub username", HANDLE), user_field("cs-d", "Second GitHub username", "sample-person-old", invalid=True), icon("x", "ic err-ic")))
    r3 = "".join([
        item(same_a, "Identical handles (ignoring case)",
             "Blocked before any request: the second field takes the danger border, the message sits under the form and Compare stays disabled. Both names are kept."),
        item(same_b, "The same account under two names",
             "Decision: the server finds one account behind both logins (a renamed login) and the page blocks it with a message; nothing is compared, both names are kept and Compare stays available."),
    ])
    a_ = _pv(cpost_svg("", "scorecard", "post", "sample", thumb=True), 190, 238)
    b_ = _pv(cpost_svg("", "scorecard", "post", "sample", thumb=True, swap=True), 190, 238)
    mid = ('<div style="position:relative;width:190px;height:238px"><div class="pv" style="position:absolute;left:0;top:0;width:190px;height:238px;opacity:.5"><div class="pst">%s</div></div>'
           '<div class="pv" style="position:absolute;left:0;top:0;width:190px;height:238px;opacity:.5"><div class="pst">%s</div></div></div>'
           % (cpost_svg("", "scorecard", "post", "sample", thumb=True), cpost_svg("", "scorecard", "post", "sample", thumb=True, swap=True)))
    r4 = '<div class="st-item" style="flex-direction:row;gap:32px;align-items:flex-end">%s%s%s</div>' % (
        '<div class="mxi">%s<span class="mxn">Before: Sample Person ink</span></div>' % a_,
        '<div class="mxi">%s<span class="mxn">Mid: 330 ms cross-fade</span></div>' % mid,
        '<div class="mxi">%s<span class="mxn">After Swap: Sample Friend ink</span></div>' % b_)
    board = ('<div class="frame d board"><div class="bd"><div class="st-h">Copy</div><div class="st-row">%s</div>'
             '<div class="st-h">Empty year and long names</div><div class="st-row">%s</div>'
             '<div class="st-h">The same person twice</div><div class="st-row">%s<div class="st-item"></div></div>'
             '<div class="st-h">Swap</div><div class="st-row">%s</div></div></div>' % (r1, r2, r3, r4))
    cap = ("The compare states: the share text, link and confirmation, a second person with no public activity (zero side with ghost squares and None, on both templates), long names, the same person twice, and Swap drawn at its start, middle and end. "
           "Decision for the same person twice: identical handles, compared without case, are blocked before any request with a message and both names kept; two logins that resolve to one account are blocked after the lookup with a message, both names kept. "
           "Swap trades the people so the first is always ink; the colours follow the position, not the person (design assumption). "
           "Confirmations read Link copied, Image copied and Saved for 2 s. The comparison story is seven segments on desktop and six on phone.")
    return section("recap-compare-states", "Compare states", cap, fig("Desktop, 1280 wide", board)
                   + animline("a confirmation fades in over 150 ms and out over 200 ms after 2 s. Swap cross-fades the poster over 330 ms and the colour of each person recolours over about 330 ms; the URL changes with no reload. An error fades in over 150 ms, linear."))


def pass6_sections():
    secs = [sec_compare_entry()]
    for sid, title, fn, k, cap, anim in CSCENES:
        secs.append(csc_section(sid, title, fn, k, cap, anim))
    secs += [sec_compare_final(), sec_compare_posters(), sec_compare_states()]
    return secs


PASS6_NAV = [("recap-compare-entry", "Compare entry")] + [("recap-compare-" + x[0], x[1].split(": ")[1]) for x in CSCENES] + [
    ("recap-compare-07-final", "Compare final"), ("recap-compare-posters", "Compare posters"), ("recap-compare-states", "Compare states")]


def build():
    cal = COUNTS
    top = max(range(NDAYS), key=lambda i: cal[i])
    secs = []

    secs.append(section(
        "recap-landing", "Landing",
        "The first screen: wordmark and theme switch, the headline, the sample year as 53 columns by 7 rows of square cells with the idle shimmer drawn mid-sweep as flat alpha steps, the form (@ prefix, username, year, Launch), the sample and compare links, and the footer. "
        "The sample year is tagged as sample data. Launch is disabled while the username field is empty.",
        pair("recap-landing", lambda v: landing("l-" + v, v))))

    secs.append(section(
        "recap-landing-focus", "Landing, input focused",
        "The username input has keyboard focus, drawn as a 2px ring offset 2px, with sample-person-example typed in. The inset shows the same ring on the Launch button when it takes keyboard focus.",
        pair("recap-landing-focus", lambda v: landing("lf-" + v, v, name="sample-person-example", focus=True))
        + '<div class="inset"><span>Inset: Launch with keyboard focus</span><button type="button" class="launch f">Launch</button></div>'))

    secs.append(section(
        "recap-landing-compare", "Landing, compare two people",
        "Compare two people is open: a second username field appears beside the first, only the first name is typed, so Compare stays disabled until both names are typed (the other compare states are on the Compare entry frame). The year select is shared by both people.",
        pair("recap-landing-compare", lambda v: landing("lc-" + v, v, name="sample-person-example", compare=True))))

    secs.append(section(
        "recap-loading", "Loading",
        "After Launch, the cells line up in one row at mid-screen with a scan drawn mid-pass: cells behind it show their level, a band of flat alpha steps marks it, and cells ahead are still ghost; the line Reading 2026 for @sample-person-example, and a ghost Cancel button.",
        pair("recap-loading", loading)))

    for sid, title, key, text, ic, action, name, invalid, cap in ERRORS:
        secs.append(section(
            sid, title, cap,
            pair(sid, lambda v, key=key, text=text, ic=ic, action=action, name=name, invalid=invalid, sid=sid:
                 landing("e-%s-%s" % (key, v), v, name=name, invalid=invalid, error=(key, text, ic, action)))))

    secs.append(section(
        "recap-states", "States",
        "Control states for engineers: the Launch button, the username input and the ghost button, each labelled with the token it uses. "
        "Launch is 44px beside the 44px input; buttons elsewhere are 40px. The accent fill has no hover or pressed token, so hover and pressed are derived with opacity 0.88 and 0.72; the focus ring colour (--th-text-title) is also a choice made here.",
        states_board()))

    secs.append(chrome_section())
    for sid, title, fn, cap_, k in SCENES:
        secs.append(scene_section(sid, title, fn, cap_, k))
    secs.append(persona_set_section())
    secs.append(fit_section())
    secs.extend(pass3_sections())
    secs.extend(pass4_sections())
    secs.extend(pass6_sections())

    nav = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for s in
                  [("recap-landing", "Landing"), ("recap-landing-focus", "Focus"), ("recap-landing-compare", "Compare"),
                   ("recap-loading", "Loading")] + [(e[0], e[1]) for e in ERRORS] + [("recap-states", "States"), ("recap-chrome", "Chrome")]
                  + [("recap-scene-" + x[0], x[1].split(": ")[1]) for x in SCENES]
                  + [("recap-persona-set", "Persona set"), ("recap-scene-fit", "Scene fit")] + PASS3_NAV + PASS4_NAV + PASS6_NAV)

    html = ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<title>Orbyn Recap Designs</title>\n"
            "<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\"><link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>\n"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=JetBrains+Mono:wght@400&display=swap\">\n"
            "<style>\n" + token_css() + CSS + STORY_CSS + story_color_css() + theme_css3() + CSS3 + theme_css4() + CSS4 + theme_css6() + CSS6 + "</style>\n</head>\n<body>\n" + sprite() + "\n"
            "<div class=\"wrap\">\n<header><div><h1>Orbyn Recap Designs</h1>"
            "<p class=\"lede\">Design, passes 1 to 6: the landing page, the loader, the five error screens, the story chrome, the ten story scenes, the summary as a share studio with its poster, templates, formats, card page, states and avatar of a site being built. "
            "Each frame is drawn at desktop and phone size with the Recap tokens; the switch changes every frame.</p></div>"
            "<div class=\"pg\"><span>Theme</span>" + switch("tsw", "Page theme") + "</div></header>\n"
            "<nav class=\"idx\" aria-label=\"Frames\">" + nav + "</nav>\n"
            + "\n".join(secs) + "\n"
            "<p class=\"note\">Sample data: the year %d is drawn from a seeded generator (%d active days, busiest day %s with %d contributions, a %d-day streak from %s). "
            "The handle sample-person-example is a placeholder, not a GitHub account; every frame that shows the sample year carries a Sample data tag. Scene counts are computed from the same data as the headlines (busiest weekday and month by contributions). Desktop frames are 1280 by 800 and phone frames 375 by 740.</p>\n"
            % (YEAR, ACTIVE, (START + datetime.timedelta(days=top)).strftime("%b %-d"), cal[top],
               (STREAK[1] - STREAK[0]).days + 1, STREAK[0].strftime("%b %-d"))
            + "</div>\n<script>" + SCRIPT + "</script>\n<script>" + SCRIPT4 + "</script>\n</body>\n</html>\n")
    return html


if __name__ == "__main__":
    out = build()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote %s (%d bytes, %d active days)" % (os.path.relpath(OUT, ROOT), len(out.encode("utf-8")), ACTIVE))
