"""Build the final Orbyn Engineer Designs page from the last published source (pub/orbyn-engineer-designs.html,
pre-chrome) plus new section groups, then apply fix_chrome (unified title bar, browser-style tabs, no PR tab)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from fix_chrome import fix
from fix_panel import fix as fix_panel

S = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad"
src = S + "/pub/orbyn-engineer-designs.src.html"
if not os.path.exists(src):
    os.rename(S + "/pub/orbyn-engineer-designs.html", src)
e = open(src).read()

def splice(e, jpath, before_group, after_toc_id):
    if not os.path.exists(jpath):
        print("skip", jpath); return e, 0
    x = json.load(open(jpath))
    ids = re.findall(r'<section id="([^"]+)">', x["body"])
    clash = [i for i in ids if f'<section id="{i}">' in e]
    assert not clash, clash
    style_end = e.rfind("</style>")
    e = e[:style_end] + "\n" + x.get("css", "") + "\n" + e[style_end:]
    g = f'<p class="group-h">{before_group}</p>'
    assert e.count(g) == 1, before_group
    e = e.replace(g, x["body"] + g)
    a = f'<a href="#{after_toc_id}">'
    k = e.index(a); k = e.index("</a>", k) + 4
    e = e[:k] + x["toc"] + e[k:]
    return e, len(ids)

e, n_prs = splice(e, S + "/out/eng_prs.json", "Settings", "task-new")
e, n_tb = splice(e, S + "/out/eng_prtb.json", "Settings", "pr-phone-detail")
e, n_tc = splice(e, S + "/out/eng_tools.json", "Side panel and terminal", "thread-empty")
e, n_det = splice(e, S + "/out/eng_details.json", "Side panel and terminal", "tc-phone-needs-you")
e, n_chip = splice(e, S + "/out/eng_chip.json", "Side panel and terminal", "thread-details-reading")
e, n_lay = splice(e, S + "/out/eng_layouts.json", "Settings", "pr-tb-phone")
e, n_set = splice(e, S + "/out/eng_settings.json", "Tools", "s-search")
_sj = json.load(open(S + "/out/eng_settings.json"))
for _id, _html in _sj["replace"].items():
    e, _k = re.subn(r'<section id="%s">.*?</section>' % _id, lambda m: _html, e, count=1, flags=re.S)
    assert _k == 1, _id
_AP = "Accent colour has no app setting yet, so it stays hidden until it does, then appears in its drawn place."
e, _k = re.subn(r'(<section id="s-appearance"><h2>[^<]*</h2><p>[^<]*)(</p>)', lambda m: m.group(1) + " Build note: " + _AP + m.group(2), e, count=1)
assert _k == 1
e, n_conn = splice(e, S + "/out/eng_conn.json", "Updates, dialogs and toasts", "x-phone-panel")
# Panel and connection answers (2026-11-07): redrawn panel frames come from eng_more_a, notes get the data-gated line
import eng_more_a as _MA
from eng_more_lib import section as _section
_redo = {"x-panel-collapsed", "x-panel-resized", "x-panel-maximised", "x-panel-tabs-more", "x-panel-offline"}
for _s in _MA.S:
    if _s[0] in _redo:
        e, _k = re.subn(r'<section id="%s">.*?</section>' % _s[0], lambda m, h=_section(*_s): h, e, count=1, flags=re.S)
        assert _k == 1, _s[0]
# Settings decisions (2026-11-07): the phone panel has no PRs tab; its section is redrawn from eng_more_b
import eng_more_b as _MB
for _s in _MB.P:
    if _s[0] == "x-phone-panel":
        e, _k = re.subn(r'<section id="x-phone-panel">.*?</section>', lambda m, h=_section(*_s): h, e, count=1, flags=re.S)
        assert _k == 1
_PN = " The thread header’s Terminal button toggles the bottom terminal drawer; the terminal is not a panel tab. Show side panel is pressed while the panel is open, and Maximise panel ends the tab row."
e, _k = re.subn(r'(<section id="panel-diff"><h2>[^<]*</h2><p>[^<]*)(</p>)', lambda m: m.group(1) + _PN + m.group(2), e, count=1)
assert _k == 1
_HID = " Hidden in the app until the service reports it (data-gated)."
for _sid in ["conn-service-down", "conn-service-restart", "conn-compare", "pr-list-offline", "pr-detail-offline", "x-chat-offline"]:
    e, _k = re.subn(r'(<section id="%s"><h2>[^<]*</h2><p>[^<]*)(</p>)' % _sid, lambda m: m.group(1) + _HID + m.group(2), e, count=1)
    assert _k == 1, _sid
OFF = "“Offline” here means this device has no network; see Connection states for the other failures. "
for sid in ["x-browser-offline", "x-panel-offline", "x-chat-offline", "pr-list-offline", "pr-detail-offline"]:
    e, k = re.subn(r'(<section id="%s"><h2>[^<]*</h2><p>)' % sid, r'\1' + OFF, e)
    assert k == 1, sid

DATA_RULE = "The toolbar shows the target set of options. Build note: an option whose data hasn’t landed yet is hidden until it does, then appears in its drawn place. Today that is Most comments, Needs my review, Me, and Created and Oldest when the list spans several repositories. "
e, k = re.subn(r'(<section id="pr-tb-default"><h2>[^<]*</h2><p>)', r'\1' + DATA_RULE, e)
assert k == 1
# copy that described the old six-tab panel
e = e.replace("the side panel on the right with six tabs: Browser, Diff, Files, Activity, Pull requests and Side chat.",
              "the side panel on the right with browser-style tabs you can close, reopen from + and reorder: Browser, Diff, Files, Activity and Side chat. Pull requests has its own page in the sidebar.")
e = e.replace("all 15 settings sections,", "all 15 settings sections with every option,")
e = e.replace("all six side-panel tabs and the terminal", "the side-panel tabs and the terminal")
e = e.replace("every state of each side-panel tab, the thread and the terminal,",
              "every state of each side-panel tab, the thread, tool calls, the terminal and the Pull requests pages, in a unified title bar,")

j = e.rfind("</style>"); e = e[:j] + "\n.app .pill{white-space:nowrap;flex:none}\n" + e[j:]
e = e.replace("kinqsradio.com", "orbyn-engine").replace("kinqsradio/", "orbyn-dev/")
e, info = fix(e, tabs=True, drop_pr=True)
e, info_p = fix_panel(e)
from fix_scope import fix as fix_scope
e, info_s = fix_scope(e)
from fix_shell import fix as fix_shell
e, info_sh = fix_shell(e)
from fix_welcome import fix as fix_welcome
e, info_w = fix_welcome(e)
from fix_naming import fix as fix_naming
e, info_n = fix_naming(e)
from fix_gated import fix as fix_gated
e = fix_gated(e)
from fix_details import fix as fix_details
e = fix_details(e)
from fix_dialogs import fix as fix_dialogs
e, info_dlg = fix_dialogs(e)
from fix_dialogs2 import fix as fix_dialogs2
e = fix_dialogs2(e)
from fix_gaps import fix as fix_gaps
e = fix_gaps(e)
from fix_delivery import fix as fix_delivery
e = fix_delivery(e)
from fix_banner import fix as fix_banner
e = fix_banner(e)
from fix_term import fix as fix_term
e = fix_term(e)
from fix_toolcalls import fix as fix_toolcalls
e = fix_toolcalls(e)
from fix_prpages import fix as fix_prpages
e = fix_prpages(e)
from fix_prreview import fix as fix_prreview
e = fix_prreview(e)
count = e.count("<section id=")
e = re.sub(r"\b\d+ screens, each drawn", f"{count} screens, each drawn", e)
open(S + "/pub/orbyn-engineer-designs.html", "w").write(e)
open(S + "/out/eng.html", "w").write(e)
print(info_p, info_sh, {"settings": n_set, "prs": n_prs, "pr_toolbar": n_tb, "tool_calls": n_tc, "details": n_det, "chip": n_chip, "layouts": n_lay, "conn": n_conn, "sections": count, **{k: v for k, v in info.items() if k != "sections_dropped"}})
