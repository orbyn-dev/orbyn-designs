#!/usr/bin/env python3
"""Generate artifacts/recap-motion.html: Orbyn Recap website designs, pass 2b (motion).

A replayable motion spec for every Recap transition. Every demo drives the same square
cells in inline SVG with a small vanilla JS engine (a spring integrator per cell, wave rank x
spread, colour crossfade, text rise). Only the values in the Recap design record's Motion
section are used; every other number is labelled INVENTION in the page and listed at the end.
Stdlib only and deterministic: rerun it and the output is byte-identical.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_recap_designs as B  # noqa: E402  (pass 1 and 2 data and tokens; importing writes nothing)

ROOT = B.ROOT
OUT = os.path.join(ROOT, "artifacts", "recap-motion.html")

# ---------------------------------------------------------------- spring, the same integrator the page runs
K, C, DT = 140.0, 22.0, 1.0 / 240.0


def settle_ms():
    x = v = 0.0
    last = 0
    for n in range(960):
        a = K * (1 - x) - C * v
        v += a * DT
        x += v * DT
        if abs(1 - x) > 0.005:
            last = n + 1
    return int(round(last / 240.0 * 1000))


SETTLE = settle_ms()

# ---------------------------------------------------------------- data for the page
LV = {"l0": 0, "l1": 1, "l2": 2, "l3": 3, "l4": 4, "hl": 5}


def bar_data(items, labels, hl, tots, days, cols, gapf):
    groups = [[LV[x] for x in B.bar_cells(it)] for it in items]
    return dict(groups=groups, labels=labels, hl=hl, cols=cols, gapf=gapf,
                info=["%d contributions" % tots[hl], "%d active days" % days[hl]])


def day_lists(key):
    """Day indices of the active days of each group, in date order (same order as the bar items)."""
    n = 7 if key == "wd" else 12
    out = [[] for _ in range(n)]
    for i, c in enumerate(B.COUNTS):
        if c:
            g = B.dow(i) if key == "wd" else B.date_of(i).month - 1
            out[g].append(i)
    return out


def data():
    wd = bar_data(B.WD_IT, B.WD, B.BUSY_WD, B.WD_TOT, B.WD_DAYS, 4, 1.2)
    wd["idx"] = day_lists("wd")
    mo = bar_data(B.MO_IT, [m[0] for m in B.MON], B.BUSY_MO, B.MO_TOT, B.MO_DAYS, 2, 1.0)
    mo["idx"] = day_lists("mo")
    streak_end = B.STREAK_I + B.STREAK_N - 1
    return dict(
        counts=B.COUNTS, levels=[LV[x] for x in B.LEVELS], offset=B.OFFSET, busy=B.BUSY_I,
        streakI=B.STREAK_I, streakN=B.STREAK_N, active=B.ACTIVE, total=B.TOTAL, commits=B.COMMITS,
        handle=B.HANDLE, person=B.PERSON, year=B.YEAR,
        monthStart=[(__import__("datetime").date(B.YEAR, m + 1, 1) - B.START).days for m in range(12)],
        langs=[dict(name=n, color=c) for n, c, _ in B.LANGS], langCells=B.LANG_CELLS, langShare=B.LANG_SHARE,
        repos=[dict(name=n, lang=l, color=c, n=k) for n, l, c, k in B.REPOS],
        together=[dict(name=n, n=k) for n, k in B.TOGETHER],
        persona=B.PERSONA_TITLE, personaLine=B.PERSONA_LINE,
        wd=wd, mo=mo,
        copy=dict(
            helloLede="@%s · 2026 on GitHub" % B.HANDLE,
            helloCap="Every square is one day of your year.",
            totalLede="contributions in %d" % B.YEAR,
            totalCap="%d active days · %s commits" % (B.ACTIVE, B.num(B.COMMITS)),
            depthHead="Your year in depth.", depthCap="Drag to turn it. Each column is one day.",
            wdHead="%ss were your busiest day." % B.WDF[B.BUSY_WD],
            moHead="%s was your busiest month." % B.MONF[B.BUSY_MO],
            streakLede="days in a row, %s to %s" % (B.md(B.STREAK_I), B.md(streak_end)),
            streakA=B.md(B.STREAK_I), streakB=B.md(streak_end),
            langHead="Mostly %s." % B.LANGS[0][0],
            togHead="The work you shared.",
            togCap="Each square is 10 pull requests, reviews or issues.",
            repoHead="Where your commits went.", repoCap="Each square is 10 commits.",
            personaCap="Your 365 days, busiest first.",
            landHead="Your year on GitHub, one day at a time.",
            loadLine="Reading %d for @%s" % (B.YEAR, B.HANDLE),
            errText="We couldn't find that GitHub user.",
            errName="sample-person-exampl",
        ),
    )


# ---------------------------------------------------------------- page text
def tbl(rows):
    out = ['<table class="nt"><thead><tr><th scope="col">Number</th><th scope="col">Value</th>'
           '<th scope="col">Source</th></tr></thead><tbody>']
    for k, v, s in rows:
        cls = ' class="inv"' if s.startswith("INVENTION") else ""
        out.append('<tr><th scope="row">%s</th><td>%s</td><td%s>%s</td></tr>' % (k, v, cls, s))
    out.append("</tbody></table>")
    return "".join(out)


DM = "design.md"
SP = ("Field spring", "stiffness 140, damping 22, mass 1", DM + " (mass 1 is INVENTION I1)")
X330 = ("Colour crossfade", "330 ms, linear, from the cell's own start", DM + " (330 ms); linear easing INVENTION I3")


def rank(spread, note="day order, normalised 0 to 1, spare cells last"):
    return [("Wave spread", "%d ms" % spread, DM),
            ("Rank order", note, DM + " (day order); normalising to 0..1 INVENTION I2")]


TEXT_ROWS = [("Text rise", "10px, 420 ms, cubic-bezier(.16, 1, .3, 1)", DM),
             ("Text start", "200 ms after the old text starts to leave, 90 ms stagger", "INVENTION I4, I5")]
EXIT_ROW = ("Old text exit", "200 ms fade, no movement", DM)
RETARGET = ("Retarget", "a cell that moves again continues from its present position and speed; cells that have not started go straight to the new target",
            DM + " (continues from where the cell is); unstarted cells INVENTION I27")


def ctl(did, extra=""):
    return ('<div class="dctl"><button type="button" class="btn rp" data-demo="%s">Replay</button>'
            '<label class="sc"><span class="vh">Scrub %s</span><input type="range" min="0" max="100" step="0.1" value="100" class="rng" aria-label="Scrub, 0 to 100 percent"></label>'
            '<output class="ot" aria-live="off">100%%</output>'
            '<label class="rm"><input type="checkbox" class="rmc"> Reduced motion</label>%s</div>' % (did, did, extra))


DEMOS = []  # (id, title, intro, rows, opts)


def demo(did, title, intro, rows, h=450, notes="", forced=False):
    DEMOS.append(dict(id=did, title=title, intro=intro, rows=rows, h=h, notes=notes, forced=forced))


rm_row = ("Reduced motion", "cells snap to their targets at once, text fades over 150 ms with no stagger and no rise, no shimmer, the story waits for input",
          DM + " (150 ms); no stagger or rise INVENTION I23")
dyn_rows = [("Total length", '<span data-dyn="dur">0 ms</span> (reduced: <span data-dyn="durrm">0 ms</span>)', "INVENTION I24 (400 ms hold at the end)"),
            ("Cells animated", '<span data-dyn="cells">0</span>', "computed from the sample year")]

demo("idle", "Landing: idle shimmer (loop)",
     "The landing calendar rests as the sample year, and a band of flat alpha steps sweeps across it forever. No gradient: the band is seven columns of fixed alpha, stepping one column at a time. Reduced motion turns it off.",
     [("Loop period", "4200 ms, one linear sweep, then again", "INVENTION I11 (the design record gives no period)"),
      ("Band", "7 columns, alpha 0.16 0.28 0.42 0.56 0.42 0.28 0.16, steps of one column", "pass 1 still; INVENTION I11"),
      ("Where", "landing and loader only", DM),
      ("Reduced motion", "no shimmer; the calendar stays still", DM)], h=250)
demo("land-load", "Landing to loading",
     "Launch is pressed. The headline and form fade out in 200 ms while the calendar's cells carry the screen: 53 of them (the third row of each week) run to one line, the rest fade out where they are. The loader line rises once the old text is gone.",
     [SP, *rank(520), X330, EXIT_ROW, *TEXT_ROWS, RETARGET,
      ("Cells that leave", "312 cells fade out in place over 330 ms, starting at once", "INVENTION I9"),
      ("Spread", "520 ms is the default spread", DM + " (default); use here INVENTION I9"), rm_row, *dyn_rows], h=330)
demo("scan", "Loading: scan (loop)",
     "While the server works, one row of 53 cells shows a scan pass: cells behind the band take their level, cells ahead stay ghost. When the pass ends the row fades back to ghost and starts again.",
     [("Loop period", "4200 ms, one pass left to right", "INVENTION I12"),
      ("Band", "same 7 flat alpha steps as the landing shimmer", "INVENTION I11"),
      ("Reveal", "330 ms crossfade ghost to level as the band's centre passes", DM + " (330 ms); trigger INVENTION I12"),
      ("Wrap", "all cells fade back to ghost over the last 330 ms of the loop", "INVENTION I12"),
      ("Reduced motion", "no scan; the row shows the levels and stays still", DM + " (no shimmer)")], h=210)
demo("error", "Error appears",
     "An error message appears under the form. It is a 150 ms fade and nothing else: no shake, no movement, no colour pulse. The field and the typed name do not change.",
     [("Fade", "150 ms, linear, opacity only", "lead brief (150 ms); linear easing INVENTION I13"),
      ("Movement", "none", "lead brief"),
      ("Reduced motion", "identical: it is already a 150 ms fade", DM)], h=250)
demo("hello", "Loading to story, scene 01 Hello",
     "The report is ready. The loader line leaves in 200 ms and the story chrome appears. The 53 row cells keep their days and spread out to 12 month grids; the other 312 days appear in their month grids, last. The display title rises 18px.",
     [SP, ("Wave spread", "900 ms (Hello)", DM), ("Rank order", "day order, so month by month", DM), X330, EXIT_ROW,
      ("Display title", "rises 18px, 420 ms, cubic-bezier(.16, 1, .3, 1)", DM), ("Lede and caption", "rise 10px, same curve, 90 ms apart", DM + "; 90 ms INVENTION I5"),
      ("Cells that appear", "312 cells fade in at their month-grid places, starting last", "INVENTION I10"),
      ("Chrome", "segments fade in over 330 ms with the first text", "INVENTION I20"), RETARGET, rm_row, *dyn_rows], h=450)
demo("total", "Scene 02: Total",
     "Month grids regroup into the 53 by 7 calendar, so a day keeps its cell. The total rolls like an odometer. The month grids' text leaves in 200 ms.",
     [SP, *rank(520), X330, EXIT_ROW,
      ("Odometer", "each digit column rolls from 0, columns settle from 1200 ms (left) to 1500 ms (right)", DM + " (1200 to 1500); left to right INVENTION I7"),
      ("Odometer curve", "the field spring scaled in time to settle at the column's duration", DM + " (soft spring); scaling INVENTION I7"),
      ("Lede and caption", "rise 10px, 420 ms, 90 ms apart", DM + "; 90 ms INVENTION I5"), rm_row, *dyn_rows], h=370)
demo("depth", "Scene 03: In depth",
     "The calendar tilts from flat to the isometric view while each day's column rises from its square. The tilt is one move on the field spring; the columns follow the wave in day order.",
     [SP, *rank(520), ("View", "flat (pitch 90, yaw 0) to pitch 45, yaw -30 on the field spring, no delay", "pass 2 stills; the spring is " + DM + "; no-delay tilt INVENTION I14"),
      ("Column height", "9 cell units times the square root of the day's share of the busiest day, 0 at the start", "pass 2 stills"),
      EXIT_ROW, *TEXT_ROWS, rm_row, *dyn_rows], h=470)
demo("snap", "Scene 03: drag and snap",
     "The view never turns on its own. A scripted drag turns it, and on release it springs to the nearest snap view. A second grab mid-flight carries the present position and speed. Desktop snaps are yaw -30, 0 and 30; the phone set (-55, -30, 0) works the same way.",
     [SP, ("Snap views, desktop", "yaw -30, 0, 30 at pitch 45", "pass 2 stills"),
      ("Snap views, phone", "yaw -55, -30, 0 at pitch 50 (default -55)", "pass 2 stills"),
      ("Snap target", "the snap nearest to the released yaw, no momentum projection", "INVENTION I15"),
      ("Release", "the spring starts from the present yaw and its speed at release", "INVENTION I21 (same spring, speed carried)"),
      ("Scripted drag", "50 degrees over 900 ms, linear; second grab 400 ms into the first spring; 30 degrees back over 900 ms", "INVENTION I15 (a script for the demo, not a product value)"),
      RETARGET, ("Reduced motion", "the view snaps to the target at release, no spring", DM + " (snap); INVENTION I23")], h=470)
demo("weekdays", "Scene 04: Weekdays",
     "The columns lower to the flat calendar (the reverse of the scene 03 rise), then the days run into seven bars. A day keeps its cell where the bar has a square for it; spare squares appear last.",
     [SP, *rank(520), X330, EXIT_ROW, *TEXT_ROWS,
      ("Columns lower first", "the scene 03 move reversed, then the regroup starts after the spread and spring settle (%d ms)" % (520 + SETTLE), "INVENTION I16"),
      ("Bar labels", "fade in over 330 ms once the wave has started its last cell", "INVENTION I17"),
      ("Busiest total", "counts up over 1000 ms, ease-out cubic", DM + " (900 to 1100 ms); 1000 and the curve INVENTION I8"),
      ("Spare squares and unmatched days", "spare squares fade in last; unmatched day cells fade out first", "INVENTION I19"), rm_row, *dyn_rows], h=470)
demo("months", "Scene 05: Months",
     "Seven weekday bars become twelve month bars. The same squares carry the move on the field spring; the bar labels and totals change.",
     [SP, *rank(520), X330, EXIT_ROW, *TEXT_ROWS,
      ("Bar labels", "old labels fade out in 200 ms, new labels fade in over 330 ms after the wave", "INVENTION I17"),
      ("Busiest total", "counts up over 1000 ms, ease-out cubic", DM + " (900 to 1100 ms); 1000 INVENTION I8"), rm_row, *dyn_rows], h=470)
demo("streak", "Scene 06: Streak",
     "The bars fall back into the calendar. The days of the longest streak take full ink; the rest are ghost. The busiest day lifts to 1.7 times its size on the spring and takes the highlight colour. The streak figure rolls.",
     [SP, *rank(520), X330, EXIT_ROW, *TEXT_ROWS,
      ("Streak ink", "streak days take full ink (level 4), others ghost, in day order", "pass 2 stills; order is " + DM),
      ("Busiest day", "1.7 times its size, on the spring", "lead brief (1.7); spring is " + DM),
      ("Odometer", "columns settle from 1200 ms (left) to 1500 ms (right)", DM + "; left to right INVENTION I7"),
      ("Date labels", "fade in over 330 ms after the wave", "INVENTION I18"), rm_row, *dyn_rows], h=400)
demo("languages", "Scene 07: Languages",
     "Days regroup into a waffle of language blocks: active days in date order take their language's colour, the rest stay ghost. The shares in the legend count up.",
     [SP, ("Wave spread", "700 ms (Languages)", DM), ("Rank order", "day order", DM), X330, EXIT_ROW, *TEXT_ROWS,
      ("Shares", "count up over 1000 ms, ease-out cubic", DM + " (900 to 1100 ms); 1000 INVENTION I8"),
      ("Colour", "crossfades from ink or highlight to the language colour over 330 ms", DM + " (330 ms)"), rm_row, *dyn_rows], h=470)
demo("together", "Scene 08: Together",
     "Three unit grids appear: pull requests, reviews and issues, one square per 10. The squares come from the busiest days; the spare squares in each grid fade in last. The counts rise.",
     [SP, *rank(520), X330, EXIT_ROW, *TEXT_ROWS,
      ("Counts", "count up over 1000 ms, ease-out cubic", DM + " (900 to 1100 ms); 1000 INVENTION I8"),
      ("Cell identity", "the busiest days stand in for the squares; they are not tied to those days' meaning", "INVENTION I19"), rm_row, *dyn_rows], h=470)
demo("repos", "Scene 09: Repositories",
     "Five bars run square by square, one square per 10 commits on desktop. The commit counts at the right count up.",
     [SP, *rank(520), X330, EXIT_ROW, *TEXT_ROWS,
      ("Counts", "count up over 1000 ms, ease-out cubic", DM + " (900 to 1100 ms); 1000 INVENTION I8"),
      ("Cell identity", "the busiest days stand in for the squares; spare squares fade in last", "INVENTION I19"), rm_row, *dyn_rows], h=470)
demo("persona", "Scene 10: Persona",
     "The 365 days sort into one square grid, busiest first, on the field spring. The persona word rises 18px. This is the longest wave in the story.",
     [SP, ("Wave spread", "1100 ms (Persona)", DM), ("Rank order", "day order, not sorted order, so a day starts when its date comes", DM + " (day order); INVENTION I25 notes the choice"),
      X330, EXIT_ROW, ("Display title", "rises 18px, 420 ms, cubic-bezier(.16, 1, .3, 1)", DM), ("Lede and caption", "rise 10px, 90 ms apart", DM + "; 90 ms INVENTION I5"),
      rm_row, *dyn_rows], h=450)
demo("retarget", "Retarget mid-flight",
     "Twenty-four cells run towards target A on the field spring, each starting after rank times 520 ms. At 700 ms the target changes to B. Cells in flight keep their position and speed, so the path bends; cells that have not started go straight to B.",
     [SP, ("Wave spread", "520 ms, rank by cell order", DM), ("Retarget time", "700 ms (a demo choice)", "INVENTION I27"),
      RETARGET, ("Integration", "semi-implicit Euler, 1/240 s steps, every cell its own state", "implementation of " + DM),
      ("Reduced motion", "cells snap to B", DM)], h=380)
demo("exit", "Scene exit: the timeline",
     "What every scene change is made of, drawn as a timeline: the old text fades out in 200 ms with no movement, the cells move on the spring from their own start, and the new text rises once the old text is gone.",
     [EXIT_ROW, ("Text movement on exit", "0px", DM), SP, ("Field", "starts at 0 ms and carries the transition", DM),
      ("New text", "starts at 200 ms, rises 10px (18px for the display title) over 420 ms, 90 ms stagger", DM + "; 200 ms and 90 ms INVENTION I4, I5"),
      ("Total length", "up to %d ms plus the 400 ms hold" % (520 + SETTLE + 400), "INVENTION I24"), ("Reduced motion", "old and new text each fade over 150 ms, cells already at their targets", DM)], h=330)
demo("chrome", "Story chrome",
     "The progress segments fill in order while a scene plays. Pause stops the fill; tap forward fills the segment and moves on; tap back moves to the previous scene and empties its segment. Press and hold pauses the fill (the held segment dims to 40% while the finger is down) and releasing resumes it. The timeline is a script of one pause, one forward, one back and one press and hold.",
     [("Dwell per scene", "6000 ms, filled linearly; 8000 ms for a scene whose text runs over two lines on a phone", "INVENTION I20, accepted by the Lead with the 8000 ms rule"),
      ("Pause and resume", "the fill stops and continues from where it stopped", "INVENTION I20"),
      ("Press and hold", "pauses the fill while held, the segment dims to 40%, release resumes", "Lead ruling"),
      ("Tap forward", "the segment is filled at once and the next scene starts", "INVENTION I20"),
      ("Tap back", "the previous scene starts, its segment emptied", "INVENTION I20"),
      ("Tap zones", "back is the left 30%, forward the rest", "pass 2 stills"),
      ("Reduced motion", "no automatic fill; the story waits for input, and each tap snaps its segment", DM)], h=300)
demo("twin", "Reduced motion beside full motion",
     "The Languages regroup twice from one clock: full motion on the left, reduced motion on the right. Reduced motion snaps every cell to its target at once and fades the text over 150 ms.",
     [("Left", "full motion, as scene 07", DM), ("Right", "reduced motion: cells at the target from the start, text fades over 150 ms", DM),
      ("Story", "waits for input instead of advancing on its own", DM)], h=470, forced=True)

INVENTIONS = [
    ("I1", "Spring mass is 1. The record gives stiffness and damping only."),
    ("I2", "Rank is normalised: rank = day index / 364, so the last day starts at the full spread; spare squares take rank 1."),
    ("I3", "The 330 ms colour crossfade is linear and starts when the cell's own wave delay is reached."),
    ("I4", "New text starts 200 ms after the old text starts to leave, so the two never overlap."),
    ("I5", "Text stagger is 90 ms, the middle of 60 to 120."),
    ("I6", "Text opacity follows the same curve as the rise, cubic-bezier(.16, 1, .3, 1)."),
    ("I7", "Odometer: columns settle from 1200 ms (left) to 1500 ms (right); each column rolls monotonically from 0 to its digit with the field spring scaled in time to settle at that duration."),
    ("I8", "Count-ups last 1000 ms with an ease-out cubic curve; the record gives only 900 to 1100 ms."),
    ("I9", "Landing to loading uses the default 520 ms spread; the 312 cells not in the loader row fade out in place over 330 ms."),
    ("I10", "Loading to story: the 53 row cells keep their days; the other 312 appear in their month-grid places, last, over 330 ms."),
    ("I11", "Idle shimmer: 4200 ms linear sweep, 7-column band with flat alpha steps 0.16 to 0.56 (from the pass 1 stills). The record gives no period."),
    ("I12", "Loader scan: same 4200 ms loop, reveal triggered by the band centre, fade back to ghost over the last 330 ms of the loop."),
    ("I13", "Error fade is linear; the 150 ms comes from the lead's brief."),
    ("I14", "In depth: the tilt (pitch 90 to 45, yaw 0 to -30) is a single spring move with no wave delay."),
    ("I15", "Drag and snap: scripted gestures, snap to the nearest snap view of the released yaw, no momentum projection."),
    ("I16", "Weekdays: the columns lower first, and the regroup starts after the spread plus the spring settle time (%d ms). The product may overlap the two." % (520 + SETTLE)),
    ("I17", "Bar labels and info lines fade in over 330 ms once the wave has started its last cell; they do not rise."),
    ("I18", "Streak date labels fade like bar labels; non-streak days are ghost."),
    ("I19", "Scenes 04 to 09: squares keep a day's identity where a day exists; elsewhere the busiest days stand in, spare squares fade in last (rank 1), unmatched cells fade out first (rank 0)."),
    ("I20", "Story chrome: 6000 ms dwell, linear fill, pause, forward and back behaviour, and the 330 ms fade-in of the segments."),
    ("I21", "Release in the snap demo starts the spring from the present yaw and its speed."),
    ("I22", "The demo stage is 960 wide with smaller type than the 1120 stage of the stills; only desktop is drawn. The phone uses the same numbers."),
    ("I23", "Reduced motion: 150 ms fade for all text with no stagger and no rise; cells, odometers and count-ups show their final state at once."),
    ("I24", "Each demo holds 400 ms after its last event before it ends."),
    ("I25", "Persona uses day-order rank (the record's default), not sorted-position rank."),
    ("I27", "Retarget demo: switch at 700 ms; a cell that has not started its wave delay goes straight to the new target."),
]


# ---------------------------------------------------------------- CSS
CSS = r"""
*,*::before,*::after{box-sizing:border-box}
html{font-synthesis:none}
:root{--sans:"Geist",system-ui,-apple-system,"Segoe UI",sans-serif;--mono:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace}
body{margin:0;background:var(--th-bg-page);color:var(--th-text-title);font-family:var(--sans);font-size:14px;line-height:1.5;-webkit-font-smoothing:antialiased;padding:32px max(16px,env(safe-area-inset-right,0px)) 72px max(16px,env(safe-area-inset-left,0px))}
button,input{font:inherit;color:inherit}
.wrap{max-width:1100px;margin:0 auto;display:flex;flex-direction:column;gap:56px}
.wrap>header{display:flex;flex-wrap:wrap;gap:20px 40px;align-items:flex-end;justify-content:space-between}
h1{font-size:28px;font-weight:500;margin:0;letter-spacing:-.02em;text-wrap:balance}
.lede{color:var(--th-text-body);margin:8px 0 0;max-width:68ch}
.pg{display:flex;flex-direction:column;gap:6px}.pg>span{font-size:13px;color:var(--th-text-muted)}
.tsw{display:inline-flex;gap:2px;padding:3px;border-radius:10px;border:1px solid var(--th-bd-default);background:var(--th-on-04)}
.tsw button{border:0;background:transparent;color:var(--th-text-body);font-size:13px;line-height:1;padding:7px 13px;border-radius:7px;cursor:pointer}
.tsw button[aria-pressed="true"]{background:var(--th-btn-bg);color:var(--th-btn-text)}
.tsw button:focus-visible,.btn:focus-visible,.rng:focus-visible,.rmc:focus-visible{outline:2px solid var(--th-text-title);outline-offset:2px}
.idx{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px}
.idx a{color:var(--th-text-body);text-decoration:none}.idx a:hover{color:var(--th-text-title);text-decoration:underline}
section{display:flex;flex-direction:column;gap:14px;scroll-margin-top:24px}
section h2{font-size:20px;font-weight:500;margin:0;letter-spacing:-.01em}
section>p{margin:0;color:var(--th-text-body);max-width:76ch}
.demo{display:flex;flex-direction:column;gap:10px}
.dpanes{display:flex;flex-direction:column;gap:12px}
.dstage{overflow-x:auto;border-radius:12px;outline:1px solid var(--th-bd-default);outline-offset:-1px;background:var(--th-bg-page)}
.dstage figure{margin:0;position:relative}
.dstage figcaption{font-size:12.5px;color:var(--th-text-muted);padding:8px 12px 0}
.dstage svg{display:block;width:100%;height:auto;min-width:640px;overflow:visible}
.dctl{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px}
.btn{height:36px;padding:0 16px;border-radius:12px;border:1px solid var(--th-btn-ghost-bd);background:transparent;color:var(--th-text-title);font-size:14px;cursor:pointer}
.btn:hover{border-color:var(--th-btn-ghost-bd-hover);background:var(--th-btn-ghost-bg-hover)}
.sc{flex:1 1 220px;min-width:160px;display:flex}
.rng{width:100%;accent-color:var(--th-text-title);margin:0}
.ot{font-family:var(--mono);font-size:12.5px;color:var(--th-text-muted);min-width:128px}
.rm{display:inline-flex;align-items:center;gap:8px;font-size:13.5px;color:var(--th-text-body);cursor:pointer}
.rmc{width:16px;height:16px;margin:0;accent-color:var(--th-text-title)}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.nt{width:100%;border-collapse:collapse;font-size:13px}
.nt th,.nt td{text-align:left;vertical-align:top;padding:6px 12px 6px 0;border-top:1px solid var(--th-bd-default);font-weight:400}
.nt thead th{color:var(--th-text-muted);border-top:0;font-size:12.5px}
.nt tbody th{color:var(--th-text-title);white-space:nowrap;width:1%;padding-right:20px}
.nt td{color:var(--th-text-body)}
.nt td.inv{color:var(--th-text-title)}
.nt td.inv::before{content:"";display:inline-block;width:6px;height:6px;border-radius:2px;background:var(--hl);margin-right:6px;vertical-align:1px}
.nt-wrap{overflow-x:auto}
.note{font-size:12.5px;color:var(--th-text-muted);margin:0;max-width:80ch}
.inv-list{display:flex;flex-direction:column;gap:0;font-size:13.5px;margin:0;padding:0;list-style:none}
.inv-list li{display:flex;gap:16px;padding:7px 0;border-top:1px solid var(--th-bd-default);color:var(--th-text-body)}
.inv-list b{font-weight:500;color:var(--th-text-title);min-width:32px}
.tt{fill:var(--th-text-title)}.tbd{fill:var(--th-text-body)}.tmu{fill:var(--th-text-muted)}
.dstage text{font-family:var(--sans)}
.dstage .mn{font-family:var(--mono)}
.iso path{stroke:var(--th-bg-page);stroke-width:.5;stroke-linejoin:round}
.gl{stroke:var(--th-bd-strong);stroke-width:1}
.gb{fill:var(--th-text-muted);fill-opacity:.35}
.gp{fill:var(--th-text-title)}
.fm{fill:none;stroke:var(--th-text-muted);stroke-width:1;stroke-dasharray:3 3}
.fi{fill:var(--th-input-bg);stroke:var(--th-input-bd);stroke-width:1}
.fbtn{fill:var(--th-on-10)}
.dstage .errc{fill:var(--st-danger-fg)}
.sgm{fill:var(--th-on-12)}.sgf{fill:var(--th-text-title)}
@media (max-width:640px){.rm{width:100%}}
"""

# ---------------------------------------------------------------- JS engine (vanilla, no dependencies)
JS = r"""
(function(){
'use strict';
var D=__DATA__;
var NS='http://www.w3.org/2000/svg';
var K=140,C=22,SPREAD=520,XF=330,RISE_MS=420,EXIT=200,RMF=150,STAG=90,HOLD=400,PERIOD=4200,CNT=1000;
var W=960,N=D.counts.length,OFF=D.offset;
function clamp(x,a,b){return x<a?a:x>b?b:x}
function lerp(a,b,u){return a+(b-a)*u}
function el(tag,at,par){var e=document.createElementNS(NS,tag);if(at)for(var k in at)e.setAttribute(k,at[k]);if(par)par.appendChild(e);return e}
function fmt(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,',')}
function bez(x1,y1,x2,y2){return function(x){if(x<=0)return 0;if(x>=1)return 1;var lo=0,hi=1,t=x;for(var i=0;i<32;i++){var cx=3*x1*t*(1-t)*(1-t)+3*x2*t*t*(1-t)+t*t*t;if(cx<x)lo=t;else hi=t;t=(lo+hi)/2}return 3*y1*t*(1-t)*(1-t)+3*y2*t*t*(1-t)+t*t*t}}
var RISE=bez(.16,1,.3,1);
function eoc(p){return 1-Math.pow(1-p,3)}
/* spring step response, integrated once at 240 Hz (semi-implicit Euler, mass 1) */
var SR=[0],SET=0;
(function(){var x=0,v=0,dt=1/240;for(var n=0;n<960;n++){var a=K*(1-x)-C*v;v+=a*dt;x+=v*dt;SR.push(x);if(Math.abs(1-x)>0.005)SET=n+1}SET=Math.round(SET/240*1000)})();
function sr(ms){if(ms<=0)return 0;var i=ms/1000*240;if(i>=SR.length-1)return 1;var a=Math.floor(i),f=i-a;return SR[a]+(SR[a+1]-SR[a])*f}
/* colours: resolved from the page tokens at draw time, so the theme switch applies */
var cvs=document.createElement('canvas');cvs.width=cvs.height=1;var cx=cvs.getContext('2d',{willReadFrequently:true});
function rgb(c){cx.clearRect(0,0,1,1);cx.fillStyle='#000';cx.fillStyle=c;cx.fillRect(0,0,1,1);var d=cx.getImageData(0,0,1,1).data;return[d[0],d[1],d[2]]}
var BASE=null;
function base(){var cs=getComputedStyle(document.documentElement);return{i:rgb(cs.getPropertyValue('--cell-ink')),h:rgb(cs.getPropertyValue('--hl')),g:parseFloat(cs.getPropertyValue('--cell-ghost-alpha'))||.07}}
function hex(s){return[parseInt(s.slice(1,3),16),parseInt(s.slice(3,5),16),parseInt(s.slice(5,7),16)]}
function col(c,b){var k=c[0],a=c[1],r=k==='i'?b.i:k==='h'?b.h:hex(k);return[r[0],r[1],r[2],a==='g'?b.g:a]}
var LV=[['i','g'],['i',.30],['i',.52],['i',.76],['i',1],['h',1]];
var KA=[0,.30,.52,.76,1];
/* ---------- layouts: arrays of {id,x,y,s,c}; id is the day index or -1 for a spare square */
function sq(id,x,y,p,c){return{id:id,x:x,y:y,s:p*.84,c:c}}
function cal(y0){var p=W/52.84,o=[];for(var i=0;i<N;i++){var c=Math.floor((i+OFF)/7),r=(i+OFF)%7;o.push(sq(i,c*p,y0+r*p,p,LV[D.levels[i]]))}return{cells:o,txt:[],p:p}}
function months(y0){var p=W/52,gx=2*p,mh=6*p,o=[];for(var m=0;m<12;m++){var cc=m%6,rr=Math.floor(m/6),ox=cc*(7*p+gx),oy=y0+rr*(mh+2*p),fi=D.monthStart[m],nd=(m<11?D.monthStart[m+1]:N)-fi,f0=(fi+OFF)%7;for(var d=0;d<nd;d++){var s=f0+d;o.push(sq(fi+d,ox+(s%7)*p,oy+Math.floor(s/7)*p,p,LV[D.levels[fi+d]]))}}return{cells:o,txt:[],p:p}}
function loader(y){var p=W/52.84,o=[];for(var c=0;c<53;c++){var i=c*7+2-OFF,ok=i>=0&&i<N;o.push(sq(ok?i:-1,c*p,y,p,ok?LV[D.levels[i]===5?4:D.levels[i]]:LV[0]))}return{cells:o,txt:[],p:p}}
function bars(B,y0,H,mode){var n=B.groups.length,cols=B.cols,gf=B.gapf,top=52,axis=28,mx=0;B.groups.forEach(function(g){mx=Math.max(mx,g.length)});var rm=Math.ceil(mx/cols),p=Math.min(W/(n*cols+(n-1)*gf),(H-top-axis)/rm),bw=cols*p,gap=gf*p,x0=(W-(n*bw+(n-1)*gap))/2,yb=y0+top+rm*p,o=[],tx=[];
 B.groups.forEach(function(g,b){var bx=x0+b*(bw+gap);g.forEach(function(lv,j){var c=j%cols,r=Math.floor(j/cols),k=b===B.hl?['h',KA[lv===5?4:lv]]:LV[lv];o.push(sq(j<B.idx[b].length?B.idx[b][j]:-1,bx+c*p,yb-(r+1)*p,p,k))});
  var on=b===B.hl;tx.push(T(B.labels[b],bx+bw/2,yb+20,14,on?'tt':'tmu',{anchor:'middle',kind:'fade',mono:1}));
  if(on){var ty=yb-Math.ceil(g.length/cols)*p;tx.push(T(B.info[0],bx+bw/2,ty-28,14,'tt',{anchor:'middle',kind:'fade',mono:1,id:'bi0'}));tx.push(T(B.info[1],bx+bw/2,ty-8,13,'tmu',{anchor:'middle',kind:'fade',mono:1}))}});
 return{cells:o,txt:tx,p:p}}
function streak(y0){var L=cal(y0),p=L.p;L.cells.forEach(function(c){var i=c.id;c.c=i===D.busy?LV[5]:(i>=D.streakI&&i<D.streakI+D.streakN)?LV[4]:LV[0]});
 var b=L.cells[D.busy],cxx=b.x+p*.42,cyy=b.y+p*.42,s=p*.84*1.7;b.x=cxx-s/2;b.y=cyy-s/2;b.s=s;
 var hgt=y0+6.84*p;[[D.streakI,D.copy.streakA],[D.streakI+D.streakN-1,D.copy.streakB]].forEach(function(e){var cc=Math.floor((e[0]+OFF)/7);L.txt.push(T(e[1],cc*p+p*.42,hgt+26,13,'tt',{anchor:'middle',kind:'fade',mono:1}))});return L}
function waffle(y0,H){var cols=37,rows=10,p=Math.min(W/cols,H/rows),ox=(W-cols*p)/2,o=[],seq=[];D.langs.forEach(function(l,k){for(var j=0;j<D.langCells[k];j++)seq.push(l.color)});
 var act=[],ina=[];for(var i=0;i<N;i++)(D.counts[i]?act:ina).push(i);var ids=act.concat(ina);
 for(var n=0;n<N;n++){var c=Math.floor(n/rows),r=n%rows;o.push(sq(ids[n],ox+c*p,y0+r*p,p,n<seq.length?[seq[n],1]:LV[0]))}return{cells:o,txt:[],p:p}}
function topDays(){var a=[];for(var i=0;i<N;i++)if(D.counts[i])a.push(i);a.sort(function(x,y){return D.counts[y]-D.counts[x]||x-y});return a}
function together(y0){var gx=48,cw=(W-2*gx)/3,p=cw/7,o=[],tx=[],pool=topDays(),pi=0,fs=56;
 D.together.forEach(function(t,b){var x0=b*(cw+gx),full=Math.floor(t.n/10);
  tx.push(T('',x0,y0+fs*.85,fs,'tt',{wt:500,kind:'count',val:t.n,f:fmt}));tx.push(T(t.name,x0,y0+fs+22,15,'tmu',{}));
  var gy=y0+fs+50;for(var j=0;j<21;j++){var c=j%7,r=Math.floor(j/7);o.push(sq(j<full?pool[pi++]:-1,x0+c*p,gy+r*p,p,j<full?LV[4]:LV[0]))}});return{cells:o,txt:tx,p:p}}
function repos(y0,H){var left=300,right=90,cap=42,p=(W-left-right)/cap,rh=Math.min(56,H/5),o=[],tx=[],pool=topDays(),pi=0;
 D.repos.forEach(function(r,i){var y=y0+i*rh,full=Math.min(cap,Math.round(r.n/10));
  tx.push(T(r.name,0,y+20,15,'tt',{wt:500,kind:'fade'}));tx.push(T(r.lang,0,y+40,14,'tmu',{kind:'fade'}));tx.push(T('',W,y+27,15,'tt',{anchor:'end',kind:'count',val:r.n,f:fmt,mono:1,rise:0}));
  for(var j=0;j<cap;j++)o.push(sq(j<full?pool[pi++]:-1,left+j*p,y+22-p*.42,p,j<full?[r.color,1]:LV[0]))});return{cells:o,txt:tx,p:p}}
function persona(x0,y0,p){var ord=[];for(var i=0;i<N;i++)ord.push(i);ord.sort(function(a,b){return D.counts[b]-D.counts[a]||a-b});var o=[];ord.forEach(function(i,n){o.push(sq(i,x0+(n%19)*p,y0+Math.floor(n/19)*p,p,LV[D.levels[i]]))});return{cells:o,txt:[],p:p}}
/* ---------- text items */
function T(txt,x,y,size,cls,o){o=o||{};return{txt:txt,x:x,y:y,size:size,cls:cls||'tt',wt:o.wt||400,anchor:o.anchor||'start',kind:o.kind||'rise',t0:o.t0||0,rise:o.rise===undefined?10:o.rise,mono:o.mono,val:o.val,f:o.f,id:o.id,ls:o.ls,pre:o.pre||'',post:o.post||''}}
function seq(items,from){items.forEach(function(it,k){it.t0=from+k*STAG});return items}
function out(items){items.forEach(function(it){it.kind='out';it.t0=0;if(it.val!==undefined)it.txt=it.f(it.val)});return items}
function textsLayer(svg,items){var g=el('g',null,svg),es=items.map(function(it){var e=el('text',{x:it.x,y:it.y,'font-size':it.size,'font-weight':it.wt,'text-anchor':it.anchor,'class':it.cls+(it.mono?' mn':'')},g);if(it.ls)e.setAttribute('letter-spacing',it.ls);e.textContent=it.txt;return e});
 var end=0,endrm=RMF;items.forEach(function(it){var e=it.t0+(it.kind==='out'?EXIT:it.kind==='fade'?XF:it.kind==='count'?Math.max(CNT,RISE_MS):RISE_MS);if(e>end)end=e});
 return{end:end,endrm:endrm,draw:function(t,rm){items.forEach(function(it,k){var e=es[k],o=1,dy=0,tt=t-it.t0;
  if(rm){var p=clamp(t/RMF,0,1);o=it.kind==='out'?1-p:p}
  else if(it.kind==='rise'||it.kind==='count'){var q=RISE(clamp(tt/RISE_MS,0,1));o=q;dy=(1-q)*it.rise}
  else if(it.kind==='out'){o=1-clamp(tt/EXIT,0,1)}
  else if(it.kind==='fade'){o=clamp(tt/XF,0,1)}
  e.setAttribute('opacity',o.toFixed(3));e.setAttribute('transform',dy?'translate(0 '+dy.toFixed(2)+')':'');
  if(it.kind==='count'){var v=it.val*(rm?1:eoc(clamp(tt/CNT,0,1)));var s=it.pre+it.f(Math.round(v))+it.post;if(e.textContent!==s)e.textContent=s}})}}}
/* odometer: one clipped strip of digits per column */
var ouid=0;
function odo(svg,o){var s=String(o.val),n=0;for(var i=0;i<s.length;i++)if(/\d/.test(s[i]))n++;var size=o.size,adv=size*.6,lh=size*1.1,g=el('g',null,svg),cols=[],x=o.x,c=0,uid='oc'+(++ouid);
 for(var i=0;i<s.length;i++){var ch=s[i];if(/\d/.test(ch)){var cp=el('clipPath',{id:uid+'-'+c},g);el('rect',{x:x,y:o.y-size*.88,width:adv,height:lh},cp);var cg=el('g',{'clip-path':'url(#'+uid+'-'+c+')'},g),sg=el('g',null,cg);for(var k=0;k<=10;k++){var tx=el('text',{x:x+adv/2,y:o.y+k*lh,'font-size':size,'font-weight':500,'text-anchor':'middle','class':'tt'},sg);tx.textContent=String(k%10)}
  cols.push({g:sg,d:+ch,dur:1200+(n>1?300*c/(n-1):0)});c++;x+=adv}else{var tx2=el('text',{x:x+size*.15,y:o.y,'font-size':size,'font-weight':500,'text-anchor':'middle','class':'tt'},g);tx2.textContent=ch;x+=size*.3}}
 var endt=o.t0+1500;
 return{end:endt,endrm:RMF,draw:function(t,rm){var tt=t-o.t0,op=rm?clamp(t/RMF,0,1):RISE(clamp(tt/RISE_MS,0,1));g.setAttribute('opacity',op.toFixed(3));g.setAttribute('transform',rm?'':'translate(0 '+((1-op)*o.rise).toFixed(2)+')');
  cols.forEach(function(cl){var u=rm?1:sr(Math.max(0,tt)*SET/cl.dur);cl.g.setAttribute('transform','translate(0 '+(-cl.d*u*lh).toFixed(2)+')')})}}}
/* ---------- morph: two layouts to cell tracks */
function morph(src,tgt,spread){var by={},used={},o=[];src.forEach(function(s){if(s.id>=0)by[s.id]=s});
 tgt.forEach(function(t){var s=t.id>=0?by[t.id]:null;if(s){used[t.id]=1;o.push({f:s,t:t,d:t.id/(N-1)*spread,fo:1,to:1})}else o.push({f:t,t:t,d:spread,fo:0,to:1})});
 src.forEach(function(s){if(!(s.id>=0&&used[s.id]))o.push({f:s,t:s,d:0,fo:1,to:0})});return o}
function cellsLayer(svg,tracks,o){o=o||{};var t0=o.t0||0,g=el('g',null,svg),rs=tracks.map(function(){return el('rect',null,g)}),end=0;
 tracks.forEach(function(k){var e=k.d+Math.max(SET,XF);if(e>end)end=e});
 var layer={end:t0+end,endrm:RMF,count:tracks.length,draw:function(t,rm){var b=base(),tt=t-t0;g.setAttribute('display',(o.vis&&!o.vis(t,rm))||(tt<0&&!rm&&o.hideBefore)?'none':'');
  tracks.forEach(function(k,i){var u,v;if(rm){u=v=1}else{u=sr(tt-k.d);v=clamp((tt-k.d)/XF,0,1)}
   var f=k.f,q=k.t,e=rs[i],s=lerp(f.s,q.s,u),a=col(f.c,b),z=col(q.c,b);
   e.setAttribute('x',lerp(f.x,q.x,u).toFixed(2));e.setAttribute('y',lerp(f.y,q.y,u).toFixed(2));e.setAttribute('width',s.toFixed(2));e.setAttribute('height',s.toFixed(2));e.setAttribute('rx',(s*.143).toFixed(2));
   e.setAttribute('fill','rgb('+Math.round(lerp(a[0],z[0],v))+','+Math.round(lerp(a[1],z[1],v))+','+Math.round(lerp(a[2],z[2],v))+')');
   e.setAttribute('fill-opacity',(lerp(a[3],z[3],v)*lerp(k.fo,k.to,v)).toFixed(3))})}};return layer}
/* ---------- isometric field, ported from the pass 2 stills */
function isoLayer(svg,o){var g=el('g',{'class':'iso',transform:'translate(0 '+o.y0+')'},svg),mx=Math.max.apply(null,D.counts),HI=D.counts.map(function(c){return c?o.hmax*Math.sqrt(c/mx):0}),KS=D.levels.map(function(l){return l===5?'h':String(l)});
 function faces(yaw,pitch,rise){var psi=yaw*Math.PI/180,e=pitch*Math.PI/180,sp=Math.sin(e),cp=Math.cos(e),sy=Math.sin(psi),cy=Math.cos(psi),its=[],fs=[];
  function pr(x,y,z){var dx=x-26.5,dy=y-3.5;return[dx*cy-dy*sy,(dx*sy+dy*cy)*sp-z*cp]}
  for(var i=0;i<N;i++){var c=Math.floor((i+OFF)/7),r=(i+OFF)%7;its.push([(c+.5-26.5)*sy+(r+.5-3.5)*cy,i,c,r])}
  its.sort(function(a,b){return a[0]-b[0]||a[1]-b[1]});
  its.forEach(function(it){var i=it[1],c=it[2],r=it[3],h=HI[i]*rise(i),k=KS[i],x0=c,x1=c+.84,y0=r,y1=r+.84;
   if(h*cp>0.01){var sd=[];[[1,0,[x1,y0],[x1,y1]],[-1,0,[x0,y0],[x0,y1]],[0,1,[x0,y1],[x1,y1]],[0,-1,[x0,y0],[x1,y0]]].forEach(function(q){var yr=q[0]*sy+q[1]*cy;if(yr>1e-6)sd.push([yr,q[2],q[3]])});
    sd.sort(function(a,b){return b[0]-a[0]});sd.slice(0,2).forEach(function(q,n){var p0=q[1],p1=q[2];fs.push(['d'+k+'ab'[n],[pr(p0[0],p0[1],0),pr(p1[0],p1[1],0),pr(p1[0],p1[1],h),pr(p0[0],p0[1],h)]])})}
   fs.push(['d'+k+'t',[pr(x0,y0,h),pr(x1,y0,h),pr(x1,y1,h),pr(x0,y1,h)]])});return fs}
 var mnx=1e9,mxx=-1e9,mny=1e9,mxy=-1e9;o.fit.forEach(function(s){faces(s[0],s[1],function(){return s[2]}).forEach(function(f){f[1].forEach(function(p){mnx=Math.min(mnx,p[0]);mxx=Math.max(mxx,p[0]);mny=Math.min(mny,p[1]);mxy=Math.max(mxy,p[1])})})});
 var m=4,s=Math.min((W-2*m)/(mxx-mnx),(o.h-2*m)/(mxy-mny)),ox=(W-(mxx-mnx)*s)/2-mnx*s,oy=(o.h-(mxy-mny)*s)/2-mny*s;
 var pf=W/52.84,fs0=pf,fox=26.5*pf,foy=(o.flatY-o.y0)+3.5*pf;
 return{end:o.end,endrm:RMF,draw:function(t,rm){var v=o.state(t,rm);if(o.vis&&!o.vis(t,rm)){g.setAttribute('display','none');return}g.setAttribute('display','');
  var k=v.k===undefined?1:v.k,S2=lerp(fs0,s,k),OX=lerp(fox,ox,k),OY=lerp(foy,oy,k);
  var h=[];faces(v.yaw,v.pitch,v.rise).forEach(function(f){h.push('<path class="'+f[0]+'" d="M'+f[1].map(function(p){return(p[0]*S2+OX).toFixed(1)+' '+(p[1]*S2+OY).toFixed(1)}).join('L')+'Z"/>')});g.innerHTML=h.join('')}}}
/* ---------- helpers for demos */
function stdText(prev,next,from){return seq(next,from===undefined?EXIT:from).concat(out(prev))}
function simple(svg,S,tracks,texts,o){o=o||{};S.layers.push(cellsLayer(svg,tracks,o));S.layers.push(textsLayer(svg,texts))}
function chromeSegs(svg,from){var g=el('g',null,svg),rs=[];for(var i=0;i<11;i++)rs.push(el('rect',{x:i*(W/11)+2,y:6,width:W/11-4,height:2,rx:1,'class':'sgm'},g));
 return{end:from+XF,endrm:RMF,draw:function(t,rm){g.setAttribute('opacity',(rm?clamp(t/RMF,0,1):clamp((t-from)/XF,0,1)).toFixed(3))}}}
/* ---------- the demos */
var BUILD={};
BUILD.idle=function(svg,S){S.h=250;var L=cal(60),b=BASE;S.layers.push(cellsLayer(svg,morph(L.cells,L.cells,0)));
 var ov=el('g',null,svg),rs=L.cells.map(function(c){return el('rect',{x:c.x.toFixed(2),y:c.y.toFixed(2),width:c.s.toFixed(2),height:c.s.toFixed(2),rx:(c.s*.143).toFixed(2),'class':'bl'},ov)}),BAND=[.16,.28,.42,.56,.42,.28,.16];
 S.layers.push(textsLayer(svg,[T(D.copy.landHead,0,30,26,'tt',{wt:500,kind:'static',ls:'-0.02em'})]));
 S.layers.push({end:0,endrm:0,loop:PERIOD,draw:function(t,rm){var b=base(),cc=Math.floor(-3+(t%PERIOD)/PERIOD*59);rs.forEach(function(e,i){var c=Math.floor((i+OFF)/7),k=c-(cc-3),a=0;if(!rm&&i!==D.busy&&k>=0&&k<7)a=BAND[k];e.setAttribute('fill','rgb('+b.i.join(',')+')');e.setAttribute('fill-opacity',a)})}})};
BUILD['land-load']=function(svg,S){S.h=330;var A=cal(90),Bq=loader(200),tr=morph(A.cells,Bq.cells,SPREAD);
 var prev=[T(D.copy.landHead,0,30,26,'tt',{wt:500,ls:'-0.02em'}),T('@'+D.handle+'   2026   Launch',0,66,15,'tmu',{})];
 simple(svg,S,tr,stdText(prev,[T(D.copy.loadLine,0,270,18,'tbd',{})]))};
BUILD.scan=function(svg,S){S.h=210;var L=loader(80),tx=T(D.copy.loadLine,0,150,18,'tbd',{kind:'static'}),BAND=[.16,.28,.42,.56,.42,.28,.16];
 var g=el('g',null,svg),rs=L.cells.map(function(c){return el('rect',{x:c.x.toFixed(2),y:c.y.toFixed(2),width:c.s.toFixed(2),height:c.s.toFixed(2),rx:(c.s*.143).toFixed(2)},g)}),ov=el('g',null,svg),os=L.cells.map(function(c){return el('rect',{x:c.x.toFixed(2),y:c.y.toFixed(2),width:c.s.toFixed(2),height:c.s.toFixed(2),rx:(c.s*.143).toFixed(2)},ov)});
 S.layers.push(textsLayer(svg,[tx]));
 S.layers.push({end:0,endrm:0,loop:PERIOD,draw:function(t,rm){var b=base(),ph=t%PERIOD,cen=-3+ph/PERIOD*59,wrap=clamp((PERIOD-ph)/XF,0,1);
  L.cells.forEach(function(c,i){var tc=((i+3)/59)*PERIOD,v=rm?1:clamp((ph-tc)/XF,0,1)*wrap,a=col(c.c,b),z=col(LV[0],b),f=rm?a:[lerp(z[0],a[0],v),lerp(z[1],a[1],v),lerp(z[2],a[2],v),lerp(z[3],a[3],v)];
   rs[i].setAttribute('fill','rgb('+b.i.join(',')+')');rs[i].setAttribute('fill-opacity',f[3].toFixed(3));
   var k=i-(Math.floor(cen)-3),al=0;if(!rm&&k>=0&&k<7)al=BAND[k];os[i].setAttribute('fill','rgb('+b.i.join(',')+')');os[i].setAttribute('fill-opacity',al)})}})};
BUILD.error=function(svg,S){S.h=250;
 el('text',{x:0,y:22,'font-size':13,'class':'tmu'},svg).textContent='Landing, after a lookup finds no such account';
 el('rect',{x:.5,y:40.5,width:560,height:44,rx:12,'class':'fi'},svg);var a=el('text',{x:18,y:68,'font-size':16,'class':'tmu'},svg);a.textContent='@';var b=el('text',{x:36,y:68,'font-size':16,'class':'tt'},svg);b.textContent=D.copy.errName;
 el('rect',{x:576,y:40,width:112,height:44,rx:12,'class':'fbtn'},svg);var c=el('text',{x:632,y:68,'font-size':15,'text-anchor':'middle','class':'tt'},svg);c.textContent='Launch';
 var ic=el('g',{transform:'translate(0 110)'},svg);el('circle',{cx:8,cy:9,r:6.2,fill:'none','stroke-width':1.5,style:'stroke:var(--st-danger-fg)'},ic);
 el('path',{d:'M5.8 6.8l4.4 4.4M10.2 6.8l-4.4 4.4',fill:'none',style:'stroke:var(--st-danger-fg)','stroke-width':1.5,'stroke-linecap':'round'},ic);
 var m=el('text',{x:24,y:15,'font-size':15,'class':'errc'},ic);m.textContent=D.copy.errText;
 S.layers.push({end:150,endrm:150,draw:function(t,rm){ic.setAttribute('opacity',clamp(t/150,0,1).toFixed(3))}})};
BUILD.hello=function(svg,S){S.h=450;var A=loader(250),Bq=months(128),tr=morph(A.cells,Bq.cells,900);
 var prev=[T(D.copy.loadLine,0,244,18,'tbd',{})],
  next=seq([T(D.person,0,70,72,'tt',{wt:500,rise:18,ls:'-0.035em'}),T(D.copy.helloLede,0,104,18,'tbd',{}),T(D.copy.helloCap,0,420,14,'tmu',{})],EXIT);
 S.layers.push(chromeSegs(svg,EXIT));simple(svg,S,tr,next.concat(out(prev)))};
BUILD.total=function(svg,S){S.h=350;var A=months(168),Bq=cal(168),tr=morph(A.cells,Bq.cells,SPREAD);
 var prev=[T(D.person,0,110,72,'tt',{wt:500,ls:'-0.035em'}),T(D.copy.helloLede,0,144,18,'tbd',{})];
 simple(svg,S,tr,stdText(prev,[T(D.copy.totalLede,0,148,18,'tbd',{}),T(D.copy.totalCap,0,330,14,'tmu',{})]));
 S.layers.push(odo(svg,{x:0,y:110,size:104,val:fmt(D.total),t0:EXIT,rise:10}));S.layers[S.layers.length-1].end=EXIT+1500};
function isoStates(S,svg,o){var hm=9,fit=[[0,90,0],[-30,45,1],[0,45,1],[30,45,1]];return isoLayer(svg,{y0:o.y0,h:o.h,hmax:hm,fit:fit,end:o.end,state:o.state,vis:o.vis,flatY:o.flatY||168})}
BUILD.depth=function(svg,S){S.h=470;
 var rise=function(t){return function(i){var d=i/(N-1)*SPREAD;return sr(t-d)}};
 S.layers.push(isoStates(S,svg,{y0:90,h:340,end:SPREAD+SET,state:function(t,rm){if(rm)return{yaw:-30,pitch:45,rise:function(){return 1}};var u=sr(t);return{yaw:-30*u,pitch:lerp(90,45,u),rise:rise(t),k:u}}}));
 var head=seq([T(D.copy.depthHead,0,60,54,'tt',{wt:500,ls:'-0.03em'}),T(D.copy.depthCap,0,450,14,'tmu',{})],EXIT);
 S.layers.push(textsLayer(svg,head.concat(out([T(D.copy.totalLede,0,60,18,'tbd',{}),T(fmt(D.total),0,30,22,'tt',{wt:500})]))))};
BUILD.snap=function(svg,S){S.h=470;var SN=[-30,0,30];
 function nearest(x){return SN.reduce(function(b,s){return Math.abs(s-x)<Math.abs(b-x)?s:b})}
 function sim(t){var x=-30,v=0,tg=-30,dt=1/240,rel1=0,rel2=0,xs=0,ph='hold',tgt=null;for(var ms=0;ms<t;ms+=1000/240){
   if(ms>=400&&ms<1300){var nx=-30+50*((ms-400)/900);v=(nx-x)/dt;x=nx;ph='drag';tgt=null}
   else if(ms>=1300&&ms<1700){if(!rel1){rel1=1;tg=nearest(x)}tgt=tg;ph='snap';v+=(K*(tg-x)-C*v)*dt;x+=v*dt}
   else if(ms>=1700&&ms<2600){if(!xs){xs=x}var nx2=xs+(-10-xs)*((ms-1700)/900);v=(nx2-x)/dt;x=nx2;ph='drag';tgt=null}
   else if(ms>=2600){if(!rel2){rel2=1;tg=nearest(x)}tgt=tg;ph='snap';v+=(K*(tg-x)-C*v)*dt;x+=v*dt}}
  return{x:x,v:v,ph:ph,tg:tgt}}
 S.layers.push(isoStates(S,svg,{y0:70,h:340,end:3450,state:function(t,rm){var s=rm?{x:0}:sim(t);if(rm&&t<0)s.x=-30;return{yaw:s.x,pitch:45,rise:function(){return 1}}}}));
 var tr=el('g',{transform:'translate(0 440)'},svg);el('line',{x1:300,x2:660,y1:0,y2:0,'class':'gl'},tr);
 SN.forEach(function(s){el('line',{x1:480+s*6,x2:480+s*6,y1:-5,y2:5,'class':'gl'},tr);var t=el('text',{x:480+s*6,y:20,'font-size':12,'text-anchor':'middle','class':'tmu mn'},tr);t.textContent=s+'°'});
 var dot=el('circle',{cy:0,r:6,'class':'gp'},tr),rd=el('text',{x:0,y:-440+30,'font-size':14,'class':'tt mn'},svg),rt=el('text',{x:0,y:-440+50,'font-size':13,'class':'tmu mn'},svg);rd.setAttribute('y',30);rt.setAttribute('y',50);
 S.layers.push({end:3450,endrm:RMF,draw:function(t,rm){var s=rm?{x:t>=1300?0:-30,ph:'snap',tg:0}:sim(t);dot.setAttribute('cx',480+s.x*6);rd.textContent='yaw '+s.x.toFixed(1)+'°';rt.textContent=s.ph==='drag'?'dragging':s.ph==='snap'?'released, target '+s.tg+'°':'resting'}})};
BUILD.weekdays=function(svg,S){S.h=470;var tA=SPREAD+SET,y0=96;
 var rise=function(t){return function(i){return 1-sr(t-i/(N-1)*SPREAD)}};
 S.layers.push(isoStates(S,svg,{y0:y0,h:340,end:tA,vis:function(t,rm){return !rm&&t<tA},state:function(t){var u=sr(t);return{yaw:-30*(1-u),pitch:lerp(45,90,u),rise:rise(t),k:1-u}}}));
 var A=cal(168),Bq=bars(D.wd,y0,340),tr=morph(A.cells,Bq.cells,SPREAD),L=Bq;
 S.layers.push(cellsLayer(svg,tr,{t0:tA,vis:function(t,rm){return rm||t>=tA}}));
 var fl=L.txt;fl.forEach(function(x){x.t0=tA+SPREAD});
 var head=seq([T('By weekday',0,20,15,'tmu',{}),T(D.copy.wdHead,0,66,44,'tt',{wt:500,ls:'-0.03em'})],EXIT);
 S.layers.push(textsLayer(svg,head.concat(fl).concat(out([T(D.copy.depthHead,0,66,54,'tt',{wt:500,ls:'-0.03em'})]))))};
BUILD.months=function(svg,S){S.h=470;var y0=96,A=bars(D.wd,y0,340),Bq=bars(D.mo,y0,340),tr=morph(A.cells,Bq.cells,SPREAD);
 Bq.txt.forEach(function(x){x.t0=SPREAD});out(A.txt);
 var head=seq([T('By month',0,20,15,'tmu',{}),T(D.copy.moHead,0,66,44,'tt',{wt:500,ls:'-0.03em'})],EXIT);
 simple(svg,S,tr,head.concat(Bq.txt).concat(A.txt).concat(out([T('By weekday',0,20,15,'tmu',{}),T(D.copy.wdHead,0,66,44,'tt',{wt:500,ls:'-0.03em'})])))};
BUILD.streak=function(svg,S){S.h=400;var A=bars(D.mo,96,340),Bq=streak(190),tr=morph(A.cells,Bq.cells,SPREAD);
 Bq.txt.forEach(function(x){x.t0=SPREAD});out(A.txt);
 var head=seq([T('Longest streak',0,20,15,'tmu',{}),T(D.copy.streakLede,0,158,18,'tbd',{})],EXIT);
 simple(svg,S,tr,head.concat(Bq.txt).concat(A.txt).concat(out([T('By month',0,20,15,'tmu',{}),T(D.copy.moHead,0,66,44,'tt',{wt:500,ls:'-0.03em'})])));
 var o=odo(svg,{x:0,y:130,size:96,val:String(D.streakN),t0:EXIT,rise:10});S.layers.push(o)};
BUILD.languages=function(svg,S){S.h=470;var A=streak(190),Bq=waffle(120,260),tr=morph(A.cells,Bq.cells,700);
 var share=[];D.langs.forEach(function(l,k){var x=k*190;share.push(T('',x+18,448,14,'tbd',{kind:'count',val:D.langShare[k],f:function(v){return l.name+'  '+v+'%'},rise:0}))});
 var head=seq([T('Languages',0,20,15,'tmu',{}),T(D.copy.langHead,0,66,44,'tt',{wt:500,ls:'-0.03em'})],EXIT);share.forEach(function(x,k){x.t0=700+k*STAG});
 var g=el('g',null,svg);D.langs.forEach(function(l,k){el('rect',{x:k*190,y:437,width:12,height:12,rx:3,fill:l.color},g)});
 S.layers.push({end:0,endrm:0,draw:function(t,rm){g.setAttribute('opacity',(rm?clamp(t/RMF,0,1):clamp((t-700)/XF,0,1)).toFixed(3))}});
 simple(svg,S,tr,head.concat(share).concat(out(streakOut())))};
function streakOut(){return[T('Longest streak',0,20,15,'tmu',{}),T(D.copy.streakLede,0,158,18,'tbd',{})]}
BUILD.together=function(svg,S){S.h=470;var A=waffle(120,260),Bq=together(120),tr=morph(A.cells,Bq.cells,SPREAD);
 Bq.txt.forEach(function(x,k){x.t0=EXIT+STAG*2});
 var head=seq([T('With others',0,20,15,'tmu',{}),T(D.copy.togHead,0,66,44,'tt',{wt:500,ls:'-0.03em'}),T(D.copy.togCap,0,440,14,'tmu',{})],EXIT);
 simple(svg,S,tr,head.concat(Bq.txt).concat(out([T('Languages',0,20,15,'tmu',{}),T(D.copy.langHead,0,66,44,'tt',{wt:500,ls:'-0.03em'})])))};
BUILD.repos=function(svg,S){S.h=470;var A=together(120),Bq=repos(130,280),tr=morph(A.cells,Bq.cells,SPREAD);
 Bq.txt.forEach(function(x){x.t0=EXIT+STAG*2});
 var head=seq([T('Repositories',0,20,15,'tmu',{}),T(D.copy.repoHead,0,66,44,'tt',{wt:500,ls:'-0.03em'}),T(D.copy.repoCap,0,440,14,'tmu',{})],EXIT);
 var old=out(A.txt);
 simple(svg,S,tr,head.concat(Bq.txt).concat(old).concat(out([T('With others',0,20,15,'tmu',{}),T(D.copy.togHead,0,66,44,'tt',{wt:500,ls:'-0.03em'})])))};
BUILD.persona=function(svg,S){S.h=450;var A=repos(130,280),Bq=persona(599,20,19),tr=morph(A.cells,Bq.cells,1100);
 var words=D.persona.split(' '),next=[T('2026 in one word',0,150,15,'tmu',{})];words.forEach(function(w,k){next.push(T(w,0,226+k*80,80,'tt',{wt:500,rise:18,ls:'-0.035em'}))});
 next.push(T(D.personaLine,0,226+words.length*80+20,18,'tbd',{}));next.push(T(D.copy.personaCap,599,436,14,'tmu',{}));seq(next,EXIT);
 var old=out(A.txt);
 simple(svg,S,tr,next.concat(old).concat(out([T('Repositories',0,20,15,'tmu',{}),T(D.copy.repoHead,0,66,44,'tt',{wt:500,ls:'-0.03em'})])))};
BUILD.retarget=function(svg,S){S.h=380;var n=24,sz=16,TS=700;
 function pos(i,k){return k==='s'?[60+i*22,60]:k==='a'?[330+i*22,190]:[60+i*22,310]}
 var g=el('g',null,svg),gh=el('g',null,svg);
 ['a','b'].forEach(function(k){for(var i=0;i<n;i++){var p=pos(i,k);el('rect',{x:p[0],y:p[1],width:sz,height:sz,rx:2.3,'class':'fm'},gh)}});
 el('text',{x:0,y:200,'font-size':13,'class':'tmu'},svg).textContent='A';el('text',{x:0,y:320,'font-size':13,'class':'tmu'},svg).textContent='B';el('text',{x:0,y:70,'font-size':13,'class':'tmu'},svg).textContent='start';
 var rs=[];for(var i=0;i<n;i++)rs.push(el('rect',{width:sz,height:sz,rx:2.3,'class':'gp'},g));
 var tm=el('text',{x:W,y:22,'font-size':13,'text-anchor':'end','class':'tmu mn'},svg);
 function sim(t){var o=[];for(var i=0;i<n;i++){var d=i/(n-1)*SPREAD,s=pos(i,'s'),x=s[0],y=s[1],vx=0,vy=0,dt=1/240;for(var ms=0;ms<t;ms+=1000/240){if(ms<d)continue;var tg=pos(i,ms<TS?'a':'b');vx+=(K*(tg[0]-x)-C*vx)*dt;vy+=(K*(tg[1]-y)-C*vy)*dt;x+=vx*dt;y+=vy*dt}o.push([x,y])}return o}
 S.layers.push({end:TS+SPREAD+SET,endrm:RMF,draw:function(t,rm){var p=rm?null:sim(t);rs.forEach(function(e,i){var q=rm?pos(i,'b'):p[i];e.setAttribute('x',q[0].toFixed(2));e.setAttribute('y',q[1].toFixed(2));var b=base();e.setAttribute('fill','rgb('+b.i.join(',')+')');e.setAttribute('fill-opacity',1)});tm.textContent=rm?'snapped to B':(t<TS?'moving to A':'retargeted to B')+' · '+Math.round(t)+' ms'}})};
BUILD.exit=function(svg,S){S.h=330;var X0=230,SC=.62,rows=[['Old text: fade 200 ms, no movement',0,EXIT,0],['Field: cells start at rank x 520 ms',0,SPREAD,1],['Field: last cell settles on the spring',SPREAD,SPREAD+SET,1],['Colour crossfade: 330 ms per cell',0,SPREAD+XF,2],['New text: rise 10px over 420 ms',EXIT,EXIT+RISE_MS,3],['Next line, 90 ms later',EXIT+STAG,EXIT+STAG+RISE_MS,3],['Display title: rise 18px',EXIT+2*STAG,EXIT+2*STAG+RISE_MS,3]],gs=[];
 var g=el('g',null,svg);rows.forEach(function(r,i){var y=30+i*38;el('text',{x:0,y:y+13,'font-size':13,'class':'tbd'},g).textContent=r[0];el('rect',{x:X0+r[1]*SC,y:y,width:(r[2]-r[1])*SC,height:16,rx:3,'class':'gb'},g);gs.push(el('rect',{x:X0+r[1]*SC,y:y,width:0,height:16,rx:3,'class':'gp'},g))});
 for(var m=0;m<=1500;m+=250){el('line',{x1:X0+m*SC,x2:X0+m*SC,y1:20,y2:300,'class':'gl','stroke-dasharray':'2 4'},g);el('text',{x:X0+m*SC,y:318,'font-size':11,'text-anchor':'middle','class':'tmu mn'},g).textContent=m}
 var ph=el('line',{y1:20,y2:300,'class':'gl','stroke-width':2,style:'stroke:var(--hl)'},g);
 S.layers.push({end:1500,endrm:RMF,draw:function(t,rm){rows.forEach(function(r,i){var w=rm?((i===0||i>=4)?clamp(t/RMF,0,1)*(r[2]-r[1])*SC:0):clamp((t-r[1])/(r[2]-r[1]),0,1)*(r[2]-r[1])*SC;gs[i].setAttribute('width',Math.max(0,w).toFixed(1))});ph.setAttribute('x1',X0+t*SC);ph.setAttribute('x2',X0+t*SC)}})};
BUILD.chrome=function(svg,S){S.h=300;var DW=6000,g=el('g',null,svg),sg=[],ev=[];
 for(var i=0;i<11;i++){el('rect',{x:i*(W/11)+2,y:20,width:W/11-4,height:3,rx:1.5,'class':'sgm'},g);sg.push(el('rect',{x:i*(W/11)+2,y:20,width:0,height:3,rx:1.5,'class':'sgf'},g))}
 var bp=el('g',{transform:'translate(900 44)'},svg);el('rect',{x:0,y:0,width:36,height:36,rx:12,fill:'none',style:'stroke:var(--th-btn-ghost-bd)'},bp);var pa=el('g',null,bp),pl=el('path',{d:'M15 11l11 7-11 7z',fill:'none',style:'stroke:var(--th-text-body)','stroke-width':1.5,'stroke-linejoin':'round'},bp);
 el('rect',{x:12,y:11,width:4,height:14,rx:1,style:'fill:var(--th-text-body)'},pa);el('rect',{x:20,y:11,width:4,height:14,rx:1,style:'fill:var(--th-text-body)'},pa);
 var zb=el('rect',{x:0,y:100,width:W*.3,height:150,'class':'fm'},svg),zf=el('rect',{x:W*.3,y:100,width:W*.7,height:150,'class':'fm'},svg);
 el('text',{x:W*.15,y:180,'font-size':14,'text-anchor':'middle','class':'tmu'},svg).textContent='Tap back';el('text',{x:W*.65,y:180,'font-size':14,'text-anchor':'middle','class':'tmu'},svg).textContent='Tap forward';
 var lb=el('text',{x:0,y:62,'font-size':15,'class':'tt'},svg),ac=el('text',{x:0,y:84,'font-size':13,'class':'tmu mn'},svg);
 /* script: play 0-2000, pause 2000-3000, play, forward at 4500, back at 6500, press and hold 7500-8500, end 10000 (auto); reduced: taps only */
 function st(t,rm){var f=[0,0,0,0,0,0,0,0,0,0,0],idx=0,paused=false,act='playing',z=0;
  if(rm){var steps=[[1000,'fwd'],[2000,'fwd'],[3000,'back']];steps.forEach(function(s){if(t>=s[0]){if(s[1]==='fwd'){f[idx]=1;idx++;act='tap forward';z=1}else{idx=Math.max(0,idx-1);f[idx]=0;act='tap back';z=-1}}});return{f:f,idx:idx,paused:true,act:act,z:z}}
  var run=function(a,b){return Math.max(0,Math.min(t,b)-a)};
  var p0=run(0,2000)+run(3000,4500);f[0]=p0/DW;paused=t>=2000&&t<3000;if(paused)act='pause';
  if(t>=4500){f[0]=1;idx=1;f[1]=run(4500,6500)/DW;act=t<4800?'tap forward':'playing';z=t<4800?1:0}
  var hold=false;if(t>=6500){f[1]=0;f[0]=(run(6500,7500)+run(8500,10000))/DW;idx=0;act=t<6800?'tap back':'playing';z=t<6800?-1:0;hold=t>=7500&&t<8500;if(hold)act='press and hold: paused'}
  if(paused)act='paused';return{f:f,idx:idx,paused:paused,hold:hold,act:act,z:z}}
 S.layers.push({end:10000,endrm:3300,draw:function(t,rm){var s=st(t,rm);sg.forEach(function(e,i){e.setAttribute('width',(clamp(s.f[i],0,1)*(W/11-4)).toFixed(2));e.style.opacity=(s.hold&&i===s.idx)?'.4':''});pa.setAttribute('display',s.paused?'none':'');pl.setAttribute('display',s.paused?'':'none');
  lb.textContent='Scene '+(s.idx+1)+' of 11';ac.textContent=s.act;zb.setAttribute('stroke-width',s.z<0?2:1);zf.setAttribute('stroke-width',s.z>0?2:1)}})};
BUILD.twin=function(svg,S){BUILD.languages(svg,S)};
/* ---------- controllers */
var mqRM=window.matchMedia('(prefers-reduced-motion: reduce)');
var ALL=[];
function endOf(S,rm){var e=0;S.layers.forEach(function(l){if(l.loop)return;e=Math.max(e,rm?(l.endrm===undefined?RMF:l.endrm):l.end)});return e}
function Demo(root){var id=root.dataset.demo,self=this;this.root=root;this.id=id;this.panes=[];this.forced=root.dataset.forced==='1';
 var holder=root.querySelector('.dpanes');var labels=this.forced?['Full motion','Reduced motion']:[''];
 labels.forEach(function(lb,k){var fig=document.createElement('figure');if(lb){var c=document.createElement('figcaption');c.textContent=lb;fig.appendChild(c)}
  var svg=el('svg',{viewBox:'-24 -16 '+(W+48)+' 482',role:'img','aria-label':root.dataset.label+(lb?(' ('+lb.toLowerCase()+')'):'')});fig.appendChild(svg);holder.appendChild(fig);
  var S={layers:[],h:450};BUILD[id](svg,S);svg.setAttribute('viewBox','-24 -16 '+(W+48)+' '+(S.h+32));self.panes.push({S:S,svg:svg,rm:self.forced?k===1:null})});
 this.loop=this.panes[0].S.layers.some(function(l){return l.loop});
 this.rp=root.querySelector('.rp');this.rng=root.querySelector('.rng');this.ot=root.querySelector('.ot');this.rmc=root.querySelector('.rmc');
 if(this.forced){this.rmc.parentNode.style.display='none'}
 this.rmc.checked=mqRM.matches;this.t=null;this.playing=false;
 this.rp.addEventListener('click',function(){self.replay()});
 this.rng.addEventListener('input',function(){self.playing=false;self.seek(this.value/100)});
 this.rmc.addEventListener('change',function(){self.replay()});
 this.seek(this.loop?0:1);
 var dyn=function(k,v){var e=(root.closest('section')||root).querySelector('[data-dyn="'+k+'"]');if(e)e.textContent=v};
 dyn('dur',Math.round(this.dur(false))+' ms');dyn('durrm',Math.round(this.dur(true))+' ms');
 var cc=0;this.panes[0].S.layers.forEach(function(l){if(l.count)cc+=l.count});dyn('cells',String(cc))}
Demo.prototype.rm=function(p){return p.rm===null?this.rmc.checked:p.rm};
Demo.prototype.dur=function(rm){if(this.loop)return PERIOD;var d=0,self=this;this.panes.forEach(function(p){var r=p.rm===null?rm:p.rm;d=Math.max(d,endOf(p.S,r))});return d+(this.forced?HOLD:HOLD)};
Demo.prototype.draw=function(t){var self=this;this.panes.forEach(function(p){var rm=self.rm(p);p.S.layers.forEach(function(l){l.draw(Math.max(-1,t),rm)})})};
Demo.prototype.seek=function(f){var d=this.dur(this.rmc.checked);this.t=f*d;this.draw(this.t);this.rng.value=(f*100).toFixed(1);this.ot.textContent=Math.round(this.t)+' ms · '+Math.round(f*100)+'%'};
Demo.prototype.replay=function(){var self=this;this.playing=true;this.t0=performance.now();ALLPLAY(this)};
var raf=null;
function ALLPLAY(d){if(raf==null)raf=requestAnimationFrame(tick)}
function tick(now){raf=null;var any=false;ALL.forEach(function(d){if(!d.playing||(d.loop&&d.vis===false))return;var dur=d.dur(d.rmc.checked),el_=now-d.t0;if(d.loop){el_=el_%dur;d.seek(el_/dur);any=true;return}
  if(el_>=dur){d.seek(1);d.playing=false}else{d.seek(el_/dur);any=true}});if(any)raf=requestAnimationFrame(tick)}
function redraw(){ALL.forEach(function(d){if(!d.playing)d.draw(d.t)})}
function boot(){document.querySelectorAll('.demo').forEach(function(r){ALL.push(new Demo(r))});
 var io=('IntersectionObserver' in window)?new IntersectionObserver(function(es){es.forEach(function(e){var d0=ALL.filter(function(x){return x.root===e.target})[0];if(d0){d0.vis=e.isIntersecting;if(d0.vis&&d0.loop&&d0.playing)ALLPLAY(d0)}if(e.isIntersecting){var d=d0;if(d&&!d.seen){d.seen=true;if(!mqRM.matches||d.forced)d.replay()}}})},{threshold:.5}):null;
 ALL.forEach(function(d){if(io)io.observe(d.root)});
 document.addEventListener('click',function(e){if(e.target.closest('.tsw button'))requestAnimationFrame(redraw)});
 if(mqRM.addEventListener)mqRM.addEventListener('change',function(){});
 var dm=matchMedia('(prefers-color-scheme: dark)');if(dm.addEventListener)dm.addEventListener('change',function(){requestAnimationFrame(redraw)});
 window.__motion={demos:ALL,seek:function(id,f){ALL.forEach(function(d){if(d.id===id){d.playing=false;d.seek(f)}})},replay:function(id){ALL.forEach(function(d){if(d.id===id)d.replay()})},set:function(id,rm){ALL.forEach(function(d){if(d.id===id){d.rmc.checked=rm;d.playing=false;d.seek(1)}})},SET:SET}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
"""

THEME_JS = """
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


def demo_section(d):
    stage = ('<div class="demo" data-demo="%s" data-label="%s" data-forced="%d">'
             '<div class="dstage"><div class="dpanes"></div></div>%s</div>'
             % (d["id"], d["title"].replace('"', ""), 1 if d["forced"] else 0, ctl(d["id"])))
    return ('<section id="m-%s"><h2>%s</h2><p>%s</p>%s<div class="nt-wrap">%s</div></section>'
            % (d["id"], d["title"], d["intro"], stage, tbl(d["rows"])))


def build():
    d = data()
    secs = [demo_section(x) for x in DEMOS]
    nav = "".join('<a href="#m-%s">%s</a>' % (x["id"], x["title"].split(": ")[-1] if x["title"].startswith("Scene ") and ": " in x["title"] and not x["title"].startswith("Scene 03") and not x["title"].startswith("Scene exit") else x["title"]) for x in DEMOS)
    inv = "".join("<li><b>%s</b><span>%s</span></li>" % kv for kv in INVENTIONS)
    css = B.token_css() + CSS + B.story_color_css()
    js = JS.replace("__DATA__", json.dumps(d, separators=(",", ":"), ensure_ascii=False))
    return (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
        "<title>Orbyn Recap Motion</title>\n"
        "<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\"><link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>\n"
        "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=JetBrains+Mono:wght@400&display=swap\">\n"
        "<style>\n" + css + "</style>\n</head>\n<body>\n"
        "<div class=\"wrap\">\n<header><div><h1>Orbyn Recap Motion</h1>"
        "<p class=\"lede\">Design, pass 2b: a replayable spec for every Recap transition, drawn with the same square cells as the stills. "
        "Each demo has Replay, a scrub slider from 0 to 100 percent, a reduced-motion switch and a table of its numbers. "
        "A mark in the Source column flags a number that is not in the design record's Motion section; all of them are listed at the end.</p></div>"
        "<div class=\"pg\"><span>Theme</span>" + B.switch("tsw", "Page theme") + "</div></header>\n"
        "<nav class=\"idx\" aria-label=\"Demos\">" + nav + "<a href=\"#m-inventions\">Inventions</a></nav>\n"
        + "\n".join(secs) + "\n"
        "<section id=\"m-inventions\"><h2>Inventions</h2><p>Numbers and behaviours this page uses that the design record's Motion section does not give. "
        "Each is a proposal for review, not a fact about the product. The spring settles to within 0.5 percent in %d ms with stiffness 140 and damping 22 (mass 1).</p>"
        "<ul class=\"inv-list\">%s</ul></section>\n"
        "<p class=\"note\">Sample data: the cells are the sample year %d from passes 1 and 2 (%d active days, busiest day %s, a %d-day streak). "
        "The handle %s is a placeholder, not a GitHub account. No third-party motion is copied. "
        "Reduced motion starts on when the system asks for it. Demos play once as they scroll into view.</p>\n"
        % (SETTLE, inv, B.YEAR, B.ACTIVE, B.BUSIEST.strftime("%b %-d"), B.STREAK_N, B.HANDLE)
        + "</div>\n<script>" + THEME_JS + "</script>\n<script>" + js + "</script>\n</body>\n</html>\n")


if __name__ == "__main__":
    out = build()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote %s (%d bytes, settle %d ms)" % (os.path.relpath(OUT, ROOT), len(out.encode("utf-8")), SETTLE))
