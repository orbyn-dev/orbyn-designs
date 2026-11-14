# RETIRED (2026-11-15): do not run or import this file to rebuild artifacts/crew-motion.html.
# What happened: PR #270 fixed 22 Crew Motion demos directly in the published HTML with kit/fix_crew_motion_pass.py, and
# the Engineer head that kit/crew_motion.py reads has moved on, so a rebuild from these sources would lose those fixes.
# artifacts/crew-motion.html is now the source of truth. Edit the HTML, using an idempotent fix script in kit/ that
# replaces exact strings in the published file (see kit/fix_crew_motion_pass.py and kit/fix_crew_motion_cleanup.py).
# The helper files (crew_motion_lib.py, crew_motion_d1..d4.py, crew_motion_demos.py, crew_motion*.css and *.js) are kept
# only as history of how the first version was written; crew_motion.py is the only one that writes the page.
"""Orbyn Crew Motion: builds artifacts/crew-motion.html.

Live, replayable motion specs for Orbyn Crew and the new Engineering workspace shell.
Reuses the head (tokens, CSS, icons, theme switch) and the unified window title row of the
published Engineer Designs, the motion tokens and the replay engine of Motion Designs
(kit/motion.css, kit/motion.js), and adds only what Crew and the shell need, under the cm- prefix.
Idempotent: re-running rewrites the same file. Run from the repo root: python3 kit/crew_motion.py
"""
import sys
sys.exit("kit/crew_motion.py is RETIRED: it would overwrite artifacts/crew-motion.html and lose the fixes of #270 and later. Edit the HTML with a fix script in kit/ instead.")
import os, re, json, html as _html

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "..", "artifacts")
OUT = os.path.join(ART, "crew-motion.html")
ENG = open(os.path.join(ART, "engineer-designs.html"), encoding="utf-8").read()
HEAD = ENG[:ENG.find('<div class="wrap">')]
THEME_JS = ENG[ENG.rfind("<script>"):]
MCSS = open(os.path.join(HERE, "motion.css"), encoding="utf-8").read()
MJS = open(os.path.join(HERE, "motion.js"), encoding="utf-8").read()
import glob
CMJS = "\n".join(open(p, encoding="utf-8").read() for p in sorted(glob.glob(os.path.join(HERE, "crew_motion*.js"))))
CMCSS_FILES = [open(p, encoding="utf-8").read() for p in sorted(glob.glob(os.path.join(HERE, "crew_motion*.css")))]
e = _html.escape

# ------------------------------------------------------------------ css: motion.css furniture + reduced-motion scoping
FURN = MCSS[:MCSS.index("/* frame furniture, app tokens */")]
RM_RULES = MCSS[MCSS.index("/*RM*/") + 6:MCSS.index("/*/RM*/")]


def scope_rm(rules):
    lines = [l.strip() for l in rules.strip().splitlines() if l.strip()]
    media, page, local = [], [], []
    for l in lines:
        sel, body = l.split("{", 1)
        sels = [s.strip() for s in sel.split(",")]
        media.append(",".join(".mdemo " + s for s in sels) + "{" + body)
        page.append(",".join("html.rm .mdemo " + s for s in sels) + "{" + body)
        local.append(",".join(".mdemo.rmd " + s for s in sels) + "{" + body)
    return ("@media (prefers-reduced-motion:reduce){\n" + "\n".join(media) + "\n}\n" + "\n".join(page) + "\n" + "\n".join(local) + "\n")


# only the generic reduced-motion rules (the first line: every transition becomes a short fade) plus the Crew ones
GENERIC_RM = "\n".join(l for l in RM_RULES.splitlines() if l.strip().startswith(("*,", ".spin", ".w{")))
CMRM = ""
CMCSS_MAIN = ""
for _c in CMCSS_FILES:
    if "/*RM*/" in _c:
        CMRM += _c[_c.index("/*RM*/") + 6:_c.index("/*/RM*/")] + "\n"
        CMCSS_MAIN += _c[:_c.index("/*RM*/")] + _c[_c.index("/*/RM*/") + 7:] + "\n"
    else:
        CMCSS_MAIN += _c + "\n"
CSS = FURN + "\n" + CMCSS_MAIN + "\n" + scope_rm(GENERIC_RM + "\n" + CMRM)

from crew_motion_demos import GROUPS, LEDE, NOTE  # noqa: E402


def build():
    html = HEAD
    html = re.sub(r"<title>.*?</title>", "<title>Orbyn Crew Motion</title>", html, flags=re.S)
    html = html.replace("</style>", CSS + "</style>", 1)
    toc = "".join('<a href="#%s">%s</a>' % (i, t) for g, secs in GROUPS for (i, t, d, s) in secs)
    head_tail = ('<div class="wrap">\n  <header>\n    <div>\n      <h1>Orbyn Crew Motion</h1>\n      <p class="lede">%s</p>\n'
                 '      <nav class="toc" aria-label="Demos">%s</nav>\n    </div>\n'
                 '    <div class="seg"><span>Theme</span><div role="group" aria-label="Theme" id="th">\n'
                 '      <button type="button" data-v="light">Light</button><button type="button" data-v="dark">Dark</button><button type="button" data-v="dim">Dim</button></div></div>\n  </header>\n' % (LEDE, toc))
    body = ""
    for g, secs in GROUPS:
        body += '  <p class="group-h">%s</p>' % g
        for i, t, d, s in secs:
            body += '<section id="%s"><h2>%s</h2><p>%s</p>%s</section>\n' % (i, t, d, s)
    n = sum(len(secs) for g, secs in GROUPS)
    note = '  <p class="note">%s</p>\n</div>\n' % NOTE.replace("{n}", str(n))
    ctl = ('<div class="mctl" role="group" aria-label="Motion controls"><button type="button" id="mslow" aria-pressed="false">Slow ×4</button>'
           '<button type="button" id="mrm" aria-pressed="false">Reduced motion</button><button type="button" id="mall">Replay visible</button></div>')
    js = MJS.replace("else if(op==='f')filter(d,s[2],a);", "else if(op==='f')filter(d,s[2],a);else if(op==='cm'){var f=(window.CMOPS||{})[a];if(f)f(d,els,b)}")
    assert "CMOPS" in js
    out = html + head_tail + body + note + ctl + "\n" + THEME_JS + "\n<script>\n" + js + "\n</script>\n<script>\n" + CMJS + "\n</script>\n"
    open(OUT, "w", encoding="utf-8").write(out)
    print("wrote", OUT, len(out), "bytes,", n, "demos")


if __name__ == "__main__":
    build()
