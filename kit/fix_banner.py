"""Engineer Designs: the 'can't reach the service' banner offers Check again (Restart service and Show log
cannot work from a banner that exists because the service is not answering), plus the backdrop-tap rule for
footerless dialogs that contain a text input. Orbyn Engineering 2 code review, 2026-11-08.
Runs after fix_delivery, on the final HTML. Idempotent: every step checks for its own marker first."""
import re

from fix_dialogs import _after, _sec, _toc
from fix_gaps import _count_screens

PLANNED = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
BTNS_SM = '<div class="end"><span class="ghost sm">Show log</span><span class="btn sm">Restart service</span></div>'
BTNS_MD = '<div class="end"><span class="ghost sm">Show log</span><span class="btn">Restart service</span></div>'
MENU = '<br><span class="t3" style="font-size:12px">To restart the service, use the app’s menu: Orbyn › Restart service.</span>'
NOTE = (" Restart service and Show log are in the desktop app’s menu. A button for them in this banner is "
        + PLANNED + ", once there is an approved desktop route.")
RULE_OLD = ("A footerless dialog also closes on Escape and on a tap on the backdrop; "
            "a destructive confirm never closes on a backdrop tap.")
RULE_NEW = ("A footerless dialog also closes on Escape and on a tap on the backdrop, except one that contains a text input "
            "(Switch branch), which ignores the backdrop tap so a stray click doesn’t lose what was typed and closes only on "
            "Escape or the X; a destructive confirm never closes on a backdrop tap.")
DOWN = ["conn-service-down", "conn-service-down-files", "conn-service-down-activity",
        "conn-service-down-side", "conn-service-down-browser"]


def _sub_sec(e, sid, fn):
    m = _sec(e, sid)
    return e[:m.start()] + fn(m.group(0)) + e[m.end():]


def _p_add(s, text):
    """Append text at the end of the first <p> after the <h2> (the frame note)."""
    k = s.index("</p>", s.index("<h2>"))
    return s[:k] + text + s[k:]


def fix(e):
    # 1. The banner: Check again + the menu line; no buttons that ask the unreachable service --------------
    def banner(s):
        if "Check again" in s:
            return s
        s = s.replace("again.</span></div>" + BTNS_SM,
                      "again.</span>" + MENU + "</div>" + '<div class="end"><span class="btn sm">Check again</span></div>', 1)
        s = s.replace("and the banner offers Restart service and Show log.", "and the banner offers Check again.", 1)
        return _p_add(s, NOTE)
    for sid in DOWN:
        e = _sub_sec(e, sid, banner)

    # 1b. One variant for a plain browser: no app menu, so Check again alone ------------------------------
    H2 = "Orbyn service unreachable, in a plain browser"
    PTXT = ("In an ordinary browser tab there is no app menu, so the banner offers Check again only and no menu line. "
            "The thread dims, the draft is kept and sending waits.")

    def set_head(sec):
        a = sec.index("<h2>")
        b = sec.index("</p>", a) + 4
        return sec[:a] + "<h2>%s</h2><p>%s</p>" % (H2, PTXT) + sec[b:]

    if 'id="conn-service-down-plain"' not in e:
        s = _sec(e, "conn-service-down").group(0)
        s = s.replace('<section id="conn-service-down">', '<section id="conn-service-down-plain">', 1)
        s = s.replace(MENU, "", 1)
        s = s.replace("Can’t reach the Orbyn service on this Mac.", "Can’t reach the Orbyn service.", 1)
        s = s.replace(" It restarted once and stopped again.", "", 1)
        e = _after(e, "conn-service-down", set_head(s))
        e = _toc(e, "conn-service-down", "conn-service-down-plain", "Service unreachable, plain browser")
    else:
        e = _sub_sec(e, "conn-service-down-plain", set_head)

    # 1c. The restart state: reached from the app's menu or the one automatic restart ----------------------
    def restart(s):
        if "desktop app’s menu" in s:
            return s
        s = s.replace("After Restart service, or the one automatic restart.",
                      "After Restart service in the desktop app’s menu, or the one automatic restart.", 1)
        return _p_add(s, " The restart button in the unreachable banner is " + PLANNED + " until there is an approved desktop route; the menu item replaces it.")
    e = _sub_sec(e, "conn-service-restart", restart)

    # 1d. conn-compare and conn-defs -------------------------------------------------------------------------
    def compare(s):
        if "Check again" in s:
            return s
        s = s.replace('<span class="btn sm">Restart</span>', '<span class="btn sm">Check again</span>', 1)
        s = s.replace("red · Restart service, Show log", "red · Check again", 1)
        return _p_add(s, " Restart service and Show log are in the desktop app’s menu.")
    e = _sub_sec(e, "conn-compare", compare)

    def defs(s):
        return s.replace("Restart service. Show log. Restarts happen by themselves once; after that, it needs you.",
                         "Check again. Restart service and Show log are in the desktop app’s menu. Restarts happen by themselves once; after that, it needs you.", 1)
    e = _sub_sec(e, "conn-defs", defs)

    # 1e. The diagnostics page that cannot ask the service ---------------------------------------------------
    def diag(s):
        if "Check again" in s:
            return s
        s = s.replace("It restarted once and stopped again.</div>" + BTNS_MD,
                      "It restarted once and stopped again." + MENU + "</div>" + '<div class="end"><span class="btn">Check again</span></div>', 1)
        return s.replace("the page says so and offers Restart;", "the page says so and offers Check again;", 1)
    e = _sub_sec(e, "s-x-maint-diag-states", diag)

    # 2. Backdrop tap: not for a footerless dialog with a text input ------------------------------------------
    e = e.replace(RULE_OLD, RULE_NEW)
    for sid in ("dialog-switch-branch", "dialog-switch-branch-create"):
        def sw(s):
            if "ignores the backdrop tap" in s.split("</p>", 1)[0]:
                return s
            return _p_add(s, " This dialog has a text input, so it ignores the backdrop tap and closes only on Escape or the X.")
        e = _sub_sec(e, sid, sw)

    return _count_screens(e)
