#!/usr/bin/env python3
"""Generate artifacts/recap-designs.html: Orbyn Recap website designs, pass 1.

Landing, loading and error screens, plus a states board. Stdlib only and
deterministic: rerun it and the output is byte-identical.
Tokens are copied from the Recap app's web/src/tokens.css and style.css
(the --th-* and --st-* values for Light, Dark and Dim, and --hl / --cell-*).
"""
import datetime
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
        "--hl": "oklch(62.3% 0.214 259.815)", "--cell-ghost-alpha": "0.07",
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
        "--hl": "oklch(70.5% 0.213 47.604)", "--cell-ghost-alpha": "0.1",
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
        "--hl": "hsl(82 64% 72%)", "--cell-ghost-alpha": "0.1",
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
def switch(cls="tsw", label="Theme"):
    return ('<div class="%s" role="group" aria-label="%s">%s</div>' % (
        cls, label,
        "".join('<button type="button" data-v="%s" aria-pressed="false">%s</button>' % (v, t)
                for v, t in (("light", "Light"), ("dark", "Dark"), ("dim", "Dim")))))


def head():
    return ('<div class="col rh"><span class="wm">Orbyn Recap</span>%s</div>' % switch("tsw rsw", "Theme"))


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


def landing(p, v, name="", focus=False, compare=False, invalid=False, error=None, launch_focus=False):
    """One landing-page scene. p is a unique id prefix, v is 'd' or 'p'."""
    errid = "%s-err" % p
    fields = user_field("%s-u1" % p, "GitHub username" if not compare else "First GitHub username",
                        name, invalid=invalid, focus=focus, describedby=errid if error else None)
    if compare:
        fields += user_field("%s-u2" % p, "Second GitHub username", "", ph="username")
    fields += year_select("%s-y" % p)
    fields += '<button type="submit" class="launch%s">%s</button>' % (
        " f" if launch_focus else "", "Compare" if compare else "Launch")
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
            '<div class="slot">%s</div>%s%s%s</div>' % (cal_svg(), form, msg, sub))
    return '<div class="rc">%s%s%s</div>' % (head(), main, foot())


def loading(v):
    main = ('<div class="col rm mid"><div class="slot">%s</div>'
            '<p class="ld" role="status">Reading %d for @maya-chen</p>'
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
     "We couldn't find that GitHub user.", "x", None, "maya-chenn", False,
     "The landing page after a lookup finds no such account. The typed name stays in the field and the message sits under the form in the danger colour with an icon. Nothing shakes."),
    ("recap-error-rate-limited", "Error: rate limited", "rate-limited",
     "GitHub is asking us to slow down. Try again in a few minutes.", "clock", "Try again", "maya-chen", False,
     "The landing page when GitHub's rate limit is hit. The name is kept, the message sits under the form, and a ghost Try again button repeats the same request."),
    ("recap-error-no-token", "Error: no token", "no-token",
     "This server can't reach GitHub right now. Try the sample.", "lock", "Watch the sample", "maya-chen", False,
     "The landing page when the server has no usable GitHub token. A ghost Watch the sample button replaces the Or watch a sample line so the sample is offered once."),
    ("recap-error-invalid-name", "Error: invalid name", "invalid-name",
     "Use a GitHub username: letters, numbers and single hyphens.", "x", None, "maya--chen", True,
     "The landing page when the typed name cannot be a GitHub username. The input takes the danger border and is marked invalid for assistive tech. Launch stays enabled, so the person can submit again after fixing it."),
    ("recap-error-network", "Error: network", "network",
     "We couldn't reach the server. Check your connection.", "ban", "Try again", "maya-chen", False,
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
        item(field("st-i3", "", "maya-chen"), "Filled", "Text in --th-input-text. Launch becomes enabled."),
        item(field("st-i4", "inv", "maya--chen", extra=' aria-invalid="true"'), "Invalid",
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


def build():
    cal = COUNTS
    top = max(range(NDAYS), key=lambda i: cal[i])
    secs = []

    secs.append(section(
        "recap-landing", "Landing",
        "The first screen: wordmark and theme switch, the headline, the sample year as 53 columns by 7 rows of square cells with the idle shimmer drawn mid-sweep as flat alpha steps, the form (@ prefix, username, year, Launch), the sample and compare links, and the footer. "
        "Launch is drawn in its default state to show the accent; it is disabled until a name is typed (see the states frame).",
        pair("recap-landing", lambda v: landing("l-" + v, v))))

    secs.append(section(
        "recap-landing-focus", "Landing, input focused",
        "The username input has keyboard focus, drawn as a 2px ring offset 2px, with maya-chen typed in. The inset shows the same ring on the Launch button when it takes keyboard focus.",
        pair("recap-landing-focus", lambda v: landing("lf-" + v, v, name="maya-chen", focus=True))
        + '<div class="inset"><span>Inset: Launch with keyboard focus</span><button type="button" class="launch f">Launch</button></div>'))

    secs.append(section(
        "recap-landing-compare", "Landing, compare two people",
        "Compare two people is open: a second username field appears beside the first and the Launch button reads Compare. The year select is shared by both people.",
        pair("recap-landing-compare", lambda v: landing("lc-" + v, v, name="maya-chen", compare=True))))

    secs.append(section(
        "recap-loading", "Loading",
        "After Launch, the cells line up in one row at mid-screen with a scan drawn mid-pass: cells behind it show their level, a band of flat alpha steps marks it, and cells ahead are still ghost; the line Reading 2026 for @maya-chen, and a ghost Cancel button.",
        pair("recap-loading", loading)))

    for sid, title, key, text, ic, action, name, invalid, cap in ERRORS:
        secs.append(section(
            sid, title, cap,
            pair(sid, lambda v, key=key, text=text, ic=ic, action=action, name=name, invalid=invalid, sid=sid:
                 landing("e-%s-%s" % (key, v), v, name=name, invalid=invalid, error=(key, text, ic, action)))))

    secs.append(section(
        "recap-states", "States",
        "Control states for engineers: the Launch button, the username input and the ghost button, each labelled with the token it uses. "
        "The accent fill has no hover or pressed token, so hover and pressed are derived with opacity 0.88 and 0.72; the focus ring colour (--th-text-title) is also a choice made here.",
        states_board()))

    nav = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for s in
                  [("recap-landing", "Landing"), ("recap-landing-focus", "Focus"), ("recap-landing-compare", "Compare"),
                   ("recap-loading", "Loading")] + [(e[0], e[1]) for e in ERRORS] + [("recap-states", "States")])

    html = ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<title>Orbyn Recap Designs</title>\n"
            "<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\"><link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>\n"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=JetBrains+Mono:wght@400&display=swap\">\n"
            "<style>\n" + token_css() + CSS + "</style>\n</head>\n<body>\n" + sprite() + "\n"
            "<div class=\"wrap\">\n<header><div><h1>Orbyn Recap Designs</h1>"
            "<p class=\"lede\">Design, pass 1: the landing page, the loader and the five error screens of a site being built. "
            "Each frame is drawn at desktop and phone size with the Recap tokens; the switch changes every frame.</p></div>"
            "<div class=\"pg\"><span>Theme</span>" + switch("tsw", "Page theme") + "</div></header>\n"
            "<nav class=\"idx\" aria-label=\"Frames\">" + nav + "</nav>\n"
            + "\n".join(secs) + "\n"
            "<p class=\"note\">Sample data: the year %d is drawn from a seeded generator (%d active days, busiest day %s with %d contributions, a %d-day streak from %s). "
            "The name maya-chen is invented. Numbers in the cells are not shown on these screens.</p>\n"
            % (YEAR, ACTIVE, (START + datetime.timedelta(days=top)).strftime("%b %-d"), cal[top],
               (STREAK[1] - STREAK[0]).days + 1, STREAK[0].strftime("%b %-d"))
            + "</div>\n<script>" + SCRIPT + "</script>\n</body>\n</html>\n")
    return html


if __name__ == "__main__":
    out = build()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote %s (%d bytes, %d active days)" % (os.path.relpath(OUT, ROOT), len(out.encode("utf-8")), ACTIVE))
