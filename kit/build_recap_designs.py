#!/usr/bin/env python3
"""Generate artifacts/recap-designs.html: Orbyn Recap website designs, passes 1 to 3.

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
    fields += '<button type="submit" class="launch%s"%s>%s</button>' % (
        " f" if launch_focus else "", "" if name else " disabled", "Compare" if compare else "Launch")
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
                   for n in range(1, N_SEG + 1))
    items, y = "", P["chrome"] + pad
    boxes = []
    for idx, (name, html, h, gp) in enumerate(body.items):
        last = idx == len(body.items) - 1
        items += '<div class="bk" style="height:%dpx;margin-bottom:%dpx">%s</div>' % (h, 0 if last else gp, html)
        boxes.append((name, y, h))
        y += h + gp
    chrome = ('<div class="sch" style="height:%dpx;padding-top:%dpx">'
              '<div class="seg" role="progressbar" aria-label="Story progress" aria-valuemin="1" aria-valuemax="%d" aria-valuenow="%d">%s</div>'
              '<div class="sbt" style="margin-top:%dpx"><span class="tag">Sample data</span><span class="sp"></span>'
              '<button type="button" class="ib" aria-label="Pause">%s</button>'
              '<button type="button" class="ib" aria-label="Close">%s</button></div></div>'
              % (P["chrome"], P["bar_top"], N_SEG, k, segs, P["bar_btn"], ico_pause(), ico_close()))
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


def iso_view(W, H, yaw, pitch, hmax=9.0, top=0, leader=False):
    psi, el = math.radians(yaw), math.radians(pitch)
    sp, cp = math.sin(el), math.cos(el)
    sy_, cy_ = math.sin(psi), math.cos(psi)
    mx = max(COUNTS)

    def pr(x, y, z):
        dx, dy = x - 26.5, y - 3.5
        return (dx * cy_ - dy * sy_, (dx * sy_ + dy * cy_) * sp - z * cp)

    items = []
    ins = 0.06
    for i, c in enumerate(COUNTS):
        col, row = (i + OFFSET) // 7, (i + OFFSET) % 7
        depth = (col + 0.5 - 26.5) * sy_ + (row + 0.5 - 3.5) * cy_
        items.append((depth, i, col, row, hmax * math.sqrt(c / mx) if c else 0.0))
    items.sort(key=lambda t: (t[0], t[1]))
    faces = []  # (cls, pts)
    pts_all = []
    topc = None
    for depth, i, col, row, h in items:
        x0, x1, y0, y1 = col + ins, col + 1 - ins, row + ins, row + 1 - ins
        lv = LEVELS[i]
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
                faces.append(("d%s%s" % (k, "ab"[n]), poly))
                pts_all += poly
        tp = [pr(x, y, h) for x, y in quad]
        faces.append(("d%st" % k, tp))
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
           "a pause button, a close button, a Sample data tag, and the desktop-only hint row. Insets show pause and play, the tap zones, and the press-and-hold state (the held segment dims to 40%; a scene dwells 6000 ms, or 8000 ms when its phone text runs over two lines).")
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
    q = kind == "quiet"
    year = QUIET_YEAR if q else YEAR
    stats = QUIET_STATS if q else SAMPLE_STATS
    title, line = ("Quiet year", QUIET_LINE) if q else (PERSONA_TITLE, PERSONA_LINE)
    M, W = 72, 1080
    CW = W - 2 * M
    p = [_t(M, 106, 34, "Orbyn Recap", "pft", 500, ls="-0.01em"),
         _t(W - M, 106, 30, str(year), "pfm", anchor="end", mono=True),
         '<rect class="pill" x="%d" y="146" width="196" height="40" rx="20"/>' % M,
         _t(M + 24, 173, 24, "Sample data", "pfb"),
         _t(M, 330, 96, PERSON, "pfh", 500, ls="-0.035em"),
         _t(M, 384, 32, "@" + HANDLE, "pfm"),
         _t(M, 500, 60, title, "pfh", 500, ls="-0.03em"),
         _t(M, 552, 34, line, "pfb")]
    colw = CW / 3.0
    for i, (val, lab, hl) in enumerate(stats):
        x, y = M + (i % 3) * colw, 700 + (i // 3) * 140
        p.append(_t(x, y, 64, val, "pfhl" if hl else "pft", 500, ls="-0.03em"))
        p.append(_t(x, y + 44, 28, lab, "pfm"))
    s = CW / CAL_VB_W
    p.append('<use href="#%s" transform="translate(%d 960) scale(%.4f)"/>' % ("cal-ghost" if q else "cal-cells", M, s))
    # language bar: flat segments, then the labels on the data
    by, bh = 1150, 28
    if q:
        p.append('<rect class="l0" x="%d" y="%d" width="%d" height="%d" rx="4"/>' % (M, by, CW, bh))
        p.append(_t(M, by + 76, 28, "No languages this year", "pfm"))
    else:
        x, inner = M, CW - 4 * (len(LANGS) - 1)
        for (n, colr, _), sh in zip(LANGS, LANG_SHARE):
            w = inner * sh / 100.0
            p.append('<rect x="%s" y="%d" width="%s" height="%d" rx="4" fill="%s"/>' % (g(x), by, g(w), bh, colr))
            x += w + 4
        for i, ((n, colr, _), sh) in enumerate(zip(LANGS, LANG_SHARE)):
            cx, cy = M + (i % 3) * colw, by + 76 + (i // 3) * 50
            p.append('<rect x="%s" y="%s" width="22" height="22" rx="5" fill="%s"/>' % (g(cx), g(cy - 19), colr))
            p.append(_t(cx + 36, cy, 28, n, "pft"))
            p.append(_t(cx + colw - 28, cy, 26, "%d%%" % sh, "pfm", anchor="end", mono=True))
    return ('<svg class="ps" viewBox="0 0 1080 1350" role="img" aria-labelledby="%s-t %s-d">'
            '<title id="%s-t">Orbyn Recap %d poster, %s</title><desc id="%s-d">%s</desc>%s</svg>'
            % (uid, uid, uid, year, PERSON, uid, poster_alt(kind), "".join(p)))


def preview_svg(uid):
    """The 1200 by 630 link-preview image: wordmark, name, persona and the calendar."""
    M, W = 52, 1200
    s = (W - 2 * M) / CAL_VB_W
    alt = ("Link preview, 1200 by 630: Orbyn Recap %d for %s, @%s, persona %s, with the year as 53 weeks of squares. Sample data."
           % (YEAR, PERSON, HANDLE, PERSONA_TITLE))
    p = [_t(M, 80, 28, "Orbyn Recap", "pft", 500, ls="-0.01em"),
         _t(W - M, 80, 26, str(YEAR), "pfm", anchor="end", mono=True),
         '<rect class="pill" x="%d" y="104" width="170" height="34" rx="17"/>' % M,
         _t(M + 20, 128, 20, "Sample data", "pfb"),
         _t(M, 232, 76, PERSON, "pfh", 500, ls="-0.035em"),
         _t(M, 276, 28, "@" + HANDLE, "pfm"),
         _t(M, 342, 44, PERSONA_TITLE, "pfh", 500, ls="-0.03em"),
         _t(M, 384, 28, PERSONA_LINE, "pfb"),
         '<use href="#cal-cells" transform="translate(%d 440) scale(%.4f)"/>' % (M, s)]
    return ('<svg class="ps" viewBox="0 0 1200 630" role="img" aria-labelledby="%s-t %s-d">'
            '<title id="%s-t">Link preview image for the card of %s</title><desc id="%s-d">%s</desc>%s</svg>'
            % (uid, uid, uid, PERSON, uid, alt, "".join(p)))


def poster_el(uid, kind="sample", style=""):
    return '<div class="pstw" style="%s"><div class="pst">%s</div></div>' % (style, poster_svg(uid, kind))


# ---- actions and page pieces
def actions3(page):
    watch = "Watch again" if page == "summary" else "Watch the story"
    return ('<div class="acts" role="group" aria-label="Poster actions">'
            '<button type="button" class="pri">Save image</button>'
            '<button type="button" class="ghost">Copy link</button>'
            '<button type="button" class="ghost w2">Compare with someone</button>'
            '<button type="button" class="ghost">%s</button>'
            '<button type="button" class="ghost">Try another name</button></div>' % watch)


def summary_frame(v, uid, kind="sample"):
    P = VP[v]
    av = avail(v)
    if v == "d":
        pw, ph, gap, ah = 480, 600, 20, 40
    else:
        pw, ph, gap, ah = P["stage"], 422, 16, 136
    tot = ph + gap + ah
    assert tot <= av
    pad = (av - tot) // 2
    segs = "".join('<span class="sg"><i style="width:100%"></i></span>' for _ in range(N_SEG))
    chrome = ('<div class="sch" style="height:%dpx;padding-top:%dpx">'
              '<div class="seg" role="progressbar" aria-label="Story progress" aria-valuemin="1" aria-valuemax="%d" aria-valuenow="%d">%s</div>'
              '<div class="sbt" style="margin-top:%dpx"><span class="sp"></span>%s'
              '<button type="button" class="ib" aria-label="Pause">%s</button>'
              '<button type="button" class="ib" aria-label="Close">%s</button></div></div>'
              % (P["chrome"], P["bar_top"], N_SEG, N_SEG, segs, P["bar_btn"], switch("tsw rsw", "Theme"), ico_pause(), ico_close()))
    items = ('<div class="bk" style="height:%dpx;margin-bottom:%dpx">%s</div><div class="bk" style="height:%dpx">%s</div>'
             % (ph, gap, poster_el(uid, kind, "width:%dpx;height:%dpx;margin:0 auto" % (pw, ph)), ah, actions3("summary")))
    return ('<div class="frame %s story"><div class="st" style="padding:0 %dpx"><div class="sin">%s'
            '<div class="sb" style="height:%dpx;padding-top:%dpx">%s</div></div></div></div>' % (v, P["gut"], chrome, av, pad, items))


def card_frame(v, uid, kind="sample"):
    pw = "width:448px;margin:0 auto 20px" if v == "d" else "width:100%;margin:0 0 16px"
    main = '<div class="col rm mid">%s%s</div>' % (poster_el(uid, kind, pw), actions3("card"))
    return '<div class="frame %s"><div class="rc">%s%s%s</div></div>' % (v, head(), main, foot())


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
    cap = ("The Summary story scene at rest: 11 of 11 progress segments full, the theme switch in the header row beside Pause and Close, "
           "and the poster in the field slot with Save image as the primary button and Copy link, Compare with someone, Watch again and Try another name as ghosts. "
           "The poster holds the wordmark and year, the name and handle, the persona and its line, six stats, the 53 by 7 calendar with the busiest day in the highlight colour, and a flat language bar labelled on the data. "
           "Design assumption: the Sample data tag sits on the poster, so the story chrome drops its own tag here to make room for the switch; the phone wraps the actions into a two-up grid with Compare with someone on its own row.")
    return section("recap-scene-11-summary", "Scene 11: Summary", cap, sprite3() + body + animline(POSTER_IN))


def sec_png():
    img = ('<div class="pngpad"><div class="pngimg"><div class="pst img">%s</div></div></div>' % poster_svg("png", "sample"))
    frame = ('<div class="frame d sc" tabindex="0" role="region" aria-label="Poster PNG, 1080 by 1350 pixels, scrollable">%s</div>' % img)
    notes = ('<ul class="note" style="margin:0;padding-left:18px"><li>The current theme\'s page colour and ink: the PNG is the poster drawn on the plain page, with no card surface and no rounded corners.</li>'
             '<li>Geist for words, JetBrains Mono for the year and the shares.</li>'
             '<li>The calendar as 53 by 7 square cells, ink by quartile, the busiest day in the highlight colour.</li>'
             '<li>A flat language bar in language colours with the labels on the data.</li>'
             '<li>No stars, no gradients, no shadow. The dashed line marks the image edge and is not part of the PNG.</li></ul>')
    cap = ("The saved PNG at exactly 1080 by 1350 pixels, drawn 1:1 inside a scrollable 1280 by 800 stage; the page switch changes it to Light, Dark or Dim. "
           "It is the same composition as the on-screen poster, so the card page and the PNG match.")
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
    body = '<div class="pair">%s%s</div>' % (fig(DESK, card_frame("d", "cd-d")), fig(PHON, card_frame("p", "cd-p")))
    cap = ("The card page at /{login}/card?year=: the poster on its own with no story chrome, a header with the wordmark and the theme switch, "
           "and the actions Save image, Copy link, Compare with someone, Watch the story (in place of Watch again) and Try another name. "
           "The footer reads Public GitHub data only. Nothing is stored.")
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
        item('<p class="err" id="as-copy-err" role="alert">%s<span>Could not copy</span></p>%s' % (icon("x", "ic err-ic"), fb),
             "Failed", "Could not copy in --st-danger-fg, and a read-only input holds the link, ready to select."),
    ])
    r3 = "".join([
        item('<div class="fb"><button type="button" class="pri">Save image</button>'
             '<p class="err" role="alert">%s<span>Could not save the image. Try again.</span></p></div>' % icon("x", "ic err-ic"),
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
    body = ('<div class="pair">%s%s</div><div class="pair">%s%s</div>'
            % (fig("Summary, " + DESK, summary_frame("d", "na-sd", "quiet")), fig("Summary, " + PHON, summary_frame("p", "na-sp", "quiet")),
               fig("Card page, " + DESK, card_frame("d", "na-cd", "quiet")), fig("Card page, " + PHON, card_frame("p", "na-cp", "quiet"))))
    cap = ("A person with no public activity in the year, on the Summary and on the card page: the persona is Quiet year with the line “A quiet year. Next year is yours.” and "
           "all 365 days are ghost squares, the six stats read zero. There is no highlight cell, because no day is busiest, and the language bar is one empty ghost bar. "
           "Design assumption: design.md does not draw this case; the busiest day reads None, the year shown is 2021, and the same actions are offered.")
    return section("recap-no-activity", "No activity", cap, body
                   + animline("with no active day there is nothing to rank, so the ghost cells appear together on a 330 ms colour cross-fade (design assumption) and the text rises 10 px and fades in over 420 ms with cubic-bezier(.16,1,.3,1)."))


def sec_share():
    img = ('<div class="shw"><div class="shimg">%s</div></div>' % preview_svg("sh"))
    frame = '<div class="frame d sc" tabindex="0" role="region" aria-label="Link preview image, 1200 by 630 pixels">%s</div>' % img
    cap = ("What a shared link would show: a 1200 by 630 image of the poster composition with the wordmark, name, persona and the 53 by 7 calendar, flat, with no stars, drawn 1:1 in the stage. "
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
        "Compare two people is open: a second username field appears beside the first, the first name is typed so the button is enabled, and it reads Compare. The year select is shared by both people.",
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

    nav = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for s in
                  [("recap-landing", "Landing"), ("recap-landing-focus", "Focus"), ("recap-landing-compare", "Compare"),
                   ("recap-loading", "Loading")] + [(e[0], e[1]) for e in ERRORS] + [("recap-states", "States"), ("recap-chrome", "Chrome")]
                  + [("recap-scene-" + x[0], x[1].split(": ")[1]) for x in SCENES]
                  + [("recap-persona-set", "Persona set"), ("recap-scene-fit", "Scene fit")] + PASS3_NAV)

    html = ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<title>Orbyn Recap Designs</title>\n"
            "<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\"><link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>\n"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=JetBrains+Mono:wght@400&display=swap\">\n"
            "<style>\n" + token_css() + CSS + STORY_CSS + story_color_css() + theme_css3() + CSS3 + "</style>\n</head>\n<body>\n" + sprite() + "\n"
            "<div class=\"wrap\">\n<header><div><h1>Orbyn Recap Designs</h1>"
            "<p class=\"lede\">Design, passes 1 to 3: the landing page, the loader, the five error screens, the story chrome, the ten story scenes, and the summary with its poster, card page and share states of a site being built. "
            "Each frame is drawn at desktop and phone size with the Recap tokens; the switch changes every frame.</p></div>"
            "<div class=\"pg\"><span>Theme</span>" + switch("tsw", "Page theme") + "</div></header>\n"
            "<nav class=\"idx\" aria-label=\"Frames\">" + nav + "</nav>\n"
            + "\n".join(secs) + "\n"
            "<p class=\"note\">Sample data: the year %d is drawn from a seeded generator (%d active days, busiest day %s with %d contributions, a %d-day streak from %s). "
            "The handle sample-person-example is a placeholder, not a GitHub account; every frame that shows the sample year carries a Sample data tag. Scene counts are computed from the same data as the headlines (busiest weekday and month by contributions). Desktop frames are 1280 by 800 and phone frames 375 by 740.</p>\n"
            % (YEAR, ACTIVE, (START + datetime.timedelta(days=top)).strftime("%b %-d"), cal[top],
               (STREAK[1] - STREAK[0]).days + 1, STREAK[0].strftime("%b %-d"))
            + "</div>\n<script>" + SCRIPT + "</script>\n</body>\n</html>\n")
    return html


if __name__ == "__main__":
    out = build()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote %s (%d bytes, %d active days)" % (os.path.relpath(OUT, ROOT), len(out.encode("utf-8")), ACTIVE))
