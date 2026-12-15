"""Orbyn Motion Designs: live, replayable motion specs for every component and transition.
Run from this folder: python3 motion.py  ->  ../out/motion.html
Markup uses kit.py; motion.css holds tokens and rules; motion.js drives replays."""
import json, os
from kit import *
from engineering.motion import example

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "motion.html")
MCSS = open(os.path.join(HERE, "motion.css")).read()
MJS = open(os.path.join(HERE, "motion.js")).read()

# ---- reduced-motion rules: written once in motion.css, emitted for the OS setting, the page toggle and a per-demo class
def build_css(src):
    head, rest = src.split("/*RM*/")
    rules, tail = rest.split("/*/RM*/")
    head += tail
    lines = [l.strip() for l in rules.strip().splitlines() if l.strip()]
    media, page, local = [], [], []
    for l in lines:
        sel, body = l.split("{", 1)
        sels = [s.strip() for s in sel.split(",")]
        media.append(",".join(".mdemo " + s for s in sels) + "{" + body)
        page.append(",".join("html.rm .mdemo " + s for s in sels) + "{" + body)
        local.append(",".join(".mdemo.rmd " + s for s in sels) + "{" + body)
    return (head + "\n@media (prefers-reduced-motion:reduce){\n" + "\n".join(media) + "\n}\n" +
            "\n".join(page) + "\n" + "\n".join(local) + "\n")

from fix_chrome import TABS_CSS  # kit.page() does not add the tab styles itself
CSS = TABS_CSS + build_css(MCSS)

# ---- spec line
EASE = {"out": "cubic-bezier(.2,.8,.2,1)", "io": "cubic-bezier(.4,0,.2,1)", "lin": "linear"}
DUR = {"fast": "fast 150ms", "base": "base 200ms", "slow": "slow 300ms", "page": "page 240ms",
       "fo": "exit 105ms", "bo": "exit 140ms", "so": "exit 210ms", "po": "exit 170ms", "wait": "wait 400ms"}

def dur(s):
    return ", ".join(DUR.get(p, p) for p in s.split("+"))

def ez(s):
    p = s.split("+")
    out = EASE.get(p[0], p[0])
    if len(p) > 1:
        out += ", exit " + EASE.get(p[1], p[1])
    return out

def sp(prop, d, ease, delay, rm):
    return ("<b>property</b> " + prop + " · <b>duration</b> " + dur(d) + " · <b>easing</b> " + ez(ease) +
            " · <b>delay</b> " + delay + " · <b>reduced motion</b> " + rm)

def demo(d, frame, spec, seq=None, label="", rm=False, total=None):
    sq = ""
    if seq is not None:
        sq = ' data-seq="' + e(json.dumps(seq, separators=(",", ":")), quote=True) + '"'
    if total:
        sq += ' data-total="%s"' % total
    cls = "mdemo rmd" if rm else "mdemo"
    lab = '<div class="mlabel">' + label + "</div>" if label else ""
    return ('<div class="' + cls + '" data-d="' + d + '"' + sq + ">" + lab + frame +
            '<div class="mbar"><button type="button" class="mrep">Replay</button></div>'
            '<div class="mspec">' + spec + "</div></div>")

# ---- frames
def W(body, w=560, h=280, app="Orbyn Notes", crumb="", cls="", side_html=None, side_w=190):
    st = "width:100%%;max-width:%dpx;height:%dpx" % (w, h)
    return win(crumb, '<div class="mst">' + body + "</div>", app=app, style=st, cls=cls, sidebar=side_html, side_w=side_w)

def P(title, sub, body, tab=None, cls="", back=None, head_acts=""):
    return phone(title, sub, body, tabbar=tab, cls="mph " + cls, back=back, head_acts=head_acts)

def G(*items, cls=""):
    return '<div class="mgrid ' + cls + '">' + "".join(items) + "</div>"

def ica(name, cls=""):
    return '<svg class="ic sm %s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, name)

def stk(*items, cls=""):
    return '<span class="stk %s">%s</span>' % (cls, "".join(items))

def mc(inner, cls=""):
    return '<div class="mc %s">%s</div>' % (cls, inner)

# ---- seq steps: [ms, op, selector, a, b]
def A(t, s, c): return [t, "a", s, c]
def R(t, s, c): return [t, "r", s, c]
def T(t, s, c): return [t, "t", s, c]
def X(t, s, x): return [t, "x", s, x]
def V(t, s, n, v): return [t, "v", s, n, v]
def S(t, s, p, v): return [t, "s", s, p, v]

def pick(t, grp, idx, cur="cur"):
    return [R(t, grp, cur), A(t, grp + '[data-x="%d"]' % idx, cur)]

def flat(*parts):
    out = []
    for p in parts:
        if p and isinstance(p[0], list):
            out.extend(p)
        else:
            out.append(p)
    return out

# =====================================================================================
# 1. Foundations
# =====================================================================================
def s_tokens():
    rows = ""
    for n, en, ex, use in [("fast", 150, 105, "colour"), ("base", 200, 140, "menus"), ("page", 240, 170, "panes"), ("slow", 300, 210, "dialogs")]:
        rows += ('<div class="tkr" style="--en:var(--m-%s);--ex:var(--m-%s-out)"><span class="mono">%s</span>'
                 '<span class="tkt"><i class="mfill"></i></span><span class="mono">%d in, %d out</span></div>' % (n, n, n, en, ex))
    curves = ('<div class="crv"><figure><svg viewBox="0 0 100 100"><path class="gl" d="M0 100H100M0 0H100"/><path d="M0 100C20 20 20 0 100 0"/></svg>ease-out</figure>'
              '<figure><svg viewBox="0 0 100 100"><path class="gl" d="M0 100H100M0 0H100"/><path d="M0 100C40 100 20 0 100 0"/></svg>ease-in-out</figure></div>')
    frame = W(mc('<div class="cap">Each bar fills at its enter token, then empties at its exit token.</div>' + rows + curves), 560, 330, "Orbyn", "Motion tokens")
    spec = sp("transform scaleX", "fast+base+page+slow", "out+io", "none", "bars fill and empty with a fade, no scaling")
    d = demo("tokens", frame, spec, [A(0, ".tkr", "go"), R(1700, ".tkr", "go")])
    tbl = ('<div class="mtok"><table><tr><th>Token</th><th>Value</th><th>Used for</th></tr>'
           '<tr><td>fast</td><td>150ms, exit 105ms</td><td>Colour, hover, press, focus ring, icon swaps</td></tr>'
           '<tr><td>base</td><td>200ms, exit 140ms</td><td>Menus, tooltips, list moves, cards arriving</td></tr>'
           '<tr><td>page</td><td>240ms, exit 170ms</td><td>Page, pane and screen changes</td></tr>'
           '<tr><td>slow</td><td>300ms, exit 210ms</td><td>Dialogs, drawers, sheets, side panels</td></tr>'
           '<tr><td>ease-out</td><td>cubic-bezier(.2,.8,.2,1)</td><td>Everything that enters or moves</td></tr>'
           '<tr><td>ease-in-out</td><td>cubic-bezier(.4,0,.2,1)</td><td>Everything that leaves, and colour</td></tr>'
           '<tr><td>exit</td><td>about 70% of enter</td><td>Leaving is quicker than arriving</td></tr>'
           '<tr><td>wait</td><td>400ms</td><td>Spinners and skeletons appear only after this</td></tr>'
           '<tr><td>hover delay</td><td>500ms</td><td>Tooltips, first one only</td></tr>'
           '<tr><td>stagger</td><td>60ms</td><td>Only for items that arrive as a group</td></tr>'
           '</table></div>')
    return G(d, tbl)

# =====================================================================================
# 2. Controls
# =====================================================================================
def s_button():
    body = mc('<span class="btn mb b1" tabindex="0">Save</span><span class="ghost mb b2" tabindex="0">Cancel</span>'
              '<span class="icb fill mb b3" tabindex="0" aria-label="More">' + ic("more") + '</span>'
              '<span class="danger mb b4" tabindex="0">Delete note</span>', "row") + mc('<div class="cap">Hover, press, release, then keyboard focus. Hover and focus also work live.</div>')
    seq = [A(0, ".b1", "hov"), A(500, ".b1", "act"), R(800, ".b1", "act"), R(1000, ".b1", "hov"),
           A(1100, ".b2", "hov"), R(1500, ".b2", "hov"), A(1600, ".b3", "hov"), R(2000, ".b3", "hov"),
           A(2100, ".b1", "foc"), R(3100, ".b1", "foc"), A(3200, ".b4", "hov"), A(3500, ".b4", "act"), R(3800, ".b4", "act"), R(3900, ".b4", "hov")]
    spec = sp("background-color, box-shadow (focus ring), transform scale(.97) on press", "fast", "io", "none",
              "colour and ring only, no scale")
    return demo("button", W(body, 460, 200, "Orbyn", "Buttons"), spec, seq)

def s_toggle():
    r = lambda t, s, on: srow(t, s, '<span class="mtg %s" role="switch" tabindex="0" data-tog="this"></span>' % on)
    body = mc(r("Sync on mobile data", "Uses cellular when Wi-Fi is off", "t1") + r("Show in launcher", "Pinned apps first", "t2 on") + r("Send crash reports", "No note text is ever sent", "t3"))
    seq = [T(0, ".t1", "on"), T(900, ".t2", "on"), T(1800, ".t3", "on"), T(2700, ".t1", "on")]
    spec = sp("knob transform translateX(14px), track background-color", "fast", "out", "none", "track colour changes; the knob jumps without sliding")
    return demo("toggle", W(body, 460, 250, "Orbyn", "Settings"), spec, seq)

def s_checkbox():
    r = lambda c, t: '<span class="chk"><span class="mck %s" data-tog="this"></span>%s</span>' % (c, t)
    body = mc(r("c1", "Remind me") + r("c2 on", "Include weekends") + r("c3", "Repeat every week"))
    seq = [T(0, ".c1", "on"), T(500, ".c3", "on"), T(1200, ".c2", "on"), T(2000, ".c1", "on"), T(2300, ".c3", "on")]
    spec = sp("background-color, border-color, tick opacity and scale .4 to 1", "fast", "out", "none", "box fills and the tick fades in at full size")
    return demo("checkbox", W(body, 460, 210, "Orbyn Planner", "New task"), spec, seq)

def s_segmented():
    seg = ('<span class="segx msg" style="--x:0"><i class="th"></i><span class="cur" data-x="0">List</span>'
           '<span data-x="1">Board</span><span data-x="2">Calendar</span></span>')
    body = mc(seg + '<div class="cap">The white thumb slides to the chosen segment.</div>')
    seq = flat(pick(0, ".msg span", 1), V(0, ".msg", "--x", "1"), pick(900, ".msg span", 2), V(900, ".msg", "--x", "2"),
               pick(1800, ".msg span", 0), V(1800, ".msg", "--x", "0"))
    spec = sp("thumb transform translateX, label color", "base+fast", "out", "none", "thumb jumps to the segment, label colour fades")
    return demo("segmented", W(body, 460, 170, "Orbyn Planner", "Views"), spec, seq)

def s_tabs():
    tabs = '<div class="mtabs" style="--x:0"><span class="cur" data-x="0">Overview</span><span data-x="1">Activity</span><span data-x="2">Access</span><i class="ul"></i></div>'
    panes = ''.join('<div class="pg d-fast p%d%s" style="position:absolute;inset:0;padding:16px 22px;color:var(--t2)">%s</div>' % (i, " in" if i == 0 else "", t)
                    for i, t in enumerate(["Three devices are signed in.", "Last sign-in was today at 9:12.", "Two people can view this project."]))
    body = tabs + '<div style="position:relative;flex:1">' + panes + "</div>"
    seq = []
    for k, t in [(1, 900), (2, 1900), (0, 2900)]:
        seq += flat(pick(t, ".mtabs span", k), V(t, ".mtabs", "--x", str(k)), R(t, ".pg", "in"), A(t + 60, ".p%d" % k, "in"))
    spec = sp("underline transform translateX; pane opacity and translateY 6px", "base+fast", "out+io", "pane starts 60ms after the underline", "underline jumps; pane cross-fades only")
    return demo("tabs", W(body, 460, 200, "Orbyn Account", "Security"), spec, seq)

def s_pill():
    pills = ('<span class="pill mp on" data-pick tabindex="0">All</span><span class="pill mp" data-pick tabindex="0">Pinned</span>'
             '<span class="pill mp" data-pick tabindex="0">Shared</span><span class="pill mp" data-pick tabindex="0">Archived</span>')
    body = mc(pills, "row") + mc('<div class="cap">One filter is filled at a time. Pressing scales to .97.</div>')
    seq = [A(300, ".pill:nth-child(2)", "act"), R(450, ".pill", "on"), A(450, ".pill:nth-child(2)", "on"), R(450, ".pill", "act"),
           A(1500, ".pill:nth-child(3)", "act"), R(1650, ".pill", "on"), A(1650, ".pill:nth-child(3)", "on"), R(1650, ".pill", "act"),
           R(2700, ".pill", "on"), A(2700, ".pill:nth-child(1)", "on")]
    spec = sp("background-color, color, transform scale(.97) on press", "fast", "io", "none", "colour only, no scale")
    return demo("pill", W(body, 460, 170, "Orbyn Notes", "Filters"), spec, seq)

def s_input():
    f = ('<div class="fld mi i1"><label>Search notes</label><div class="inp">' + ic("search") + '<span class="v t"></span><span class="ph">Type a title or a word</span><i class="caretx"></i></div>'
         '<div class="hz"><small class="hint hh">Press Esc to clear.</small></div></div>')
    body = mc(f)
    seq = [A(300, ".i1", "f"), A(700, ".i1", "typed"), [900, "k", ".t", "Lisbon", 90], R(2400, ".i1", "f")]
    spec = sp("border-color, box-shadow (3px ring)", "fast", "io", "none", "same colour change, nothing else moves")
    return demo("input", W(body, 460, 190, "Orbyn Notes", "Search"), spec, seq)

def s_inputerr():
    f = ('<div class="fld mi i2"><label>Email</label><div class="inp"><span class="v t"></span><span class="ph">name@example.com</span></div>'
         '<div class="hz"><small class="hint hh">We send a code, never a password.</small><small class="err eh">Enter a full email address, like sam@example.com.</small></div></div>')
    seq = [A(200, ".i2", "f typed"), [300, "k", ".t", "sam@", 100], R(1000, ".i2", "f"), A(1100, ".i2", "e"),
           A(2300, ".i2", "f"), [2400, "k", ".t", "sam@example.com", 40], R(3200, ".i2", "e")]
    spec = sp("border-color; message opacity and translateY -4px to 0; no shake, no height change", "fast+base", "out+io", "message starts with the border", "message fades, no offset")
    return demo("inputerr", W(mc(f), 460, 200, "Orbyn Account", "Sign in"), spec, seq)

def s_select():
    sel = ('<div class="mselw" data-tog=".mselw|open"><span class="sel">Every day ' + ic("down", style="") .replace('class="ic sm"', 'class="ic sm chev"') + '</span>'
           '<div class="menu pop" style="--o:50% 0"><div class="mi on">' + ic("check2") + 'Every day</div><div class="mi"><span style="width:13px"></span>Weekdays</div>'
           '<div class="mi"><span style="width:13px"></span>Every week</div><div class="mi"><span style="width:13px"></span>Custom</div></div></div>')
    sel = sel.replace('<div class="menu pop"', '<div class="menu pop m1"')
    body = mc('<div class="fld"><label>Repeat</label></div>' + sel)
    seq = [A(300, ".mselw", "open"), A(300, ".m1", "in"), R(1200, ".m1 .mi", "on"),
           A(1200, ".m1 .mi:nth-child(2)", "on"), R(1700, ".m1", "in"), R(1700, ".mselw", "open")]
    spec = sp("menu opacity, translateY -4px, scale .98 from the trigger; chevron rotate 180deg", "base+fast", "out+io", "none", "menu fades; chevron flips without turning")
    return demo("select", W(body, 460, 270, "Orbyn Planner", "Repeat"), spec, seq)

# =====================================================================================
# 3. Floating layers
# =====================================================================================
def s_menu(rm=False, label=""):
    trg = '<span class="ghost mb trg" tabindex="0" data-tog=".m2">Actions ' + ic("down") + "</span>"
    menu = ('<div class="menu pop m2" style="left:22px;top:60px;width:210px;--o:12px 0"><div class="mi r1">' + ic("edit") + 'Rename<kbd>⏎</kbd></div>'
            '<div class="mi r2">' + ic("copy") + 'Duplicate<kbd>⌘D</kbd></div><div class="mi">' + ic("link") + 'Copy link</div><div class="msep"></div>'
            '<div class="mi red">' + ic("trash") + 'Move to Trash</div></div>')
    body = mc(trg + '<div class="cap">Opens from the trigger and closes back to it.</div>') + menu
    seq = [A(300, ".trg", "act"), R(450, ".trg", "act"), A(460, ".m2", "in"), A(1200, ".r2", "on"), R(1700, ".r2", "on"), A(1700, ".r1", "on"),
           R(2400, ".m2", "in"), R(2600, ".r1", "on")]
    spec = sp("opacity, transform translateY -4px and scale .98 from the trigger corner", "base+bo", "out+io", "none", "opacity only, 150ms")
    return demo("menu", W(body, 460, 300, "Orbyn Notes", "Note"), spec, seq, label=label, rm=rm)

def s_palette():
    items = [("Open Orbyn Notes", "note"), ("Open Orbyn Studio", "film"), ("New note", "plus"), ("Go to Today", "sun"), ("Settings", "gear")]
    rows = "".join('<div class="sr mi%s" data-k="%s" style="--i:%d">%s%s</div>' % (" on" if i == 0 else "", t.lower(), i, ic(ico), t) for i, (t, ico) in enumerate(items))
    bgc = mc('<div class="skel" style="width:50%"></div><div class="skel" style="width:70%"></div><div class="skel" style="width:40%"></div>')
    pal = ('<div class="scr sc1"></div><div class="pal sy p1"><div class="qf">' + ic("search") + '<span class="qt"><span class="q"></span></span></div><div class="sl">' + rows + "</div></div>")
    seq = [A(200, ".sc1", "in"), A(200, ".p1", "in"), [700, "x", ".q", "n"], [700, "f", ".pal .sr", "n"], [1100, "x", ".q", "no"], [1100, "f", ".pal .sr", "no"],
           [1500, "x", ".q", "new"], [1500, "f", ".pal .sr", "new"], R(1500, ".pal .sr", "on"), A(1520, ".pal .sr:nth-child(3)", "on"),
           R(2700, ".p1", "in"), R(2700, ".sc1", "in")]
    spec = sp("scrim opacity; panel opacity and translateY -8px; results opacity, translateY to the next slot", "base+bo+fast", "out+io", "none; results filter on every keystroke", "panel and scrim fade; rows fade out and close up")
    return demo("palette", W(bgc + pal, 560, 320, "Orbyn", "Launcher"), spec, seq)

def s_tooltip():
    btns = ''.join('<span class="tipw w%d"><span class="icb fill mb" tabindex="0" aria-label="%s">%s</span><span class="tip">%s</span></span>' % (i + 1, t, ic(ico), t)
                   for i, (t, ico) in enumerate([("Pin note", "pin"), ("Share", "share"), ("More", "more")]))
    body = mc('<div class="rw" style="display:flex;gap:10px">' + btns + '</div><div class="cap">The first tooltip waits 500ms. Moving to a neighbour shows it at once.</div>')
    seq = [A(200, ".w1", "hov"), R(1500, ".w1", "hov"), A(1600, ".mc", "warm"), A(1600, ".w2", "hov"), R(2800, ".w2", "hov"), R(2800, ".mc", "warm")]
    spec = sp("opacity, translateY -2px to 0", "fast+fo", "out+io", "hover delay 500ms for the first tooltip, 0 when one is already showing", "opacity only, same delay")
    return demo("tooltip", W(body, 460, 190, "Orbyn Notes", "Toolbar"), spec, seq)

def s_context():
    rows = ''.join('<div class="srow" style="min-height:40px;padding:4px 0"><div class="lab2"><b>%s</b></div></div>' % t for t in ["Trip ideas", "Study plan for the exam", "Studio launch checklist"])
    cur = '<span class="ptr tr0 c1" style="--px:260px;--py:150px">' + ic("cursor", sm=False) + "</span>"
    menu = ('<div class="menu pop m3" style="left:150px;top:60px;width:190px;--o:0 0"><div class="mi r1">' + ic("pin") + 'Pin</div>'
            '<div class="mi r2">' + ic("edit") + 'Rename</div><div class="mi">' + ic("copy") + 'Duplicate</div><div class="msep"></div><div class="mi red">' + ic("trash") + 'Move to Trash</div></div>')
    body = '<div class="mc" style="padding-top:8px">' + rows + "</div>" + cur + menu
    seq = [[100, "r", ".c1", "tr0"], V(100, ".c1", "--px", "150px"), V(100, ".c1", "--py", "60px"), A(900, ".m3", "in"), A(1500, ".r2", "on"), R(2100, ".m3", "in"), R(2200, ".r2", "on")]
    spec = sp("opacity, translateY -4px and scale .98 from the pointer position", "base+bo", "out+io", "none; the pointer here is illustrative", "opacity only")
    return demo("context", W(body, 460, 270, "Orbyn Notes", "All notes"), spec, seq)

# =====================================================================================
# 4. Dialogs and sheets
# =====================================================================================
def skels():
    return mc('<div class="skel" style="width:46%"></div><div class="skel" style="width:72%"></div><div class="skel" style="width:58%"></div><div class="skel" style="width:34%"></div>')

def s_modal(rm=False, label=""):
    dlg = ('<div class="scr sc1"></div><div style="position:absolute;inset:0;display:grid;place-items:center;pointer-events:none;z-index:5">'
           '<div class="dlg pop cen d1" style="width:330px"><h4>Invite to Trip ideas</h4><p>They can view and comment. You can remove access any time.</p>'
           + field("Email", placeholder="name@example.com") + '<div class="acts"><span class="ghost mb c1">Cancel</span><span class="btn mb s1">Send invite</span></div></div></div>')
    seq = [A(250, ".sc1", "in"), A(250, ".d1", "in"), A(1900, ".s1", "act"), R(2050, ".s1", "act"), R(2100, ".d1", "in"), R(2100, ".sc1", "in")]
    spec = sp("scrim opacity; dialog opacity, translateY 8px to 0, scale .98 to 1", "base+bo", "out+io", "none; scrim and dialog start together", "scrim and dialog fade only")
    return demo("modal", W(skels() + dlg, 460, 300, "Orbyn Notes", "Trip ideas"), spec, seq, label=label, rm=rm)

def s_confirm():
    rows = "".join('<div class="sr srb r%d" style="--i:%d"><span class="tt" style="color:var(--t1)">%s</span><span class="trs">%s</span></div>' % (i, i, t, ic("trash"))
                   for i, t in enumerate(["Trip ideas", "Study plan for the exam", "Studio launch checklist"]))
    lst = mc('<div class="sl" style="--h:40px;height:130px">' + rows + "</div>")
    dlg = ('<div class="scr sc1"></div><div style="position:absolute;inset:0;display:grid;place-items:center;pointer-events:none;z-index:5">'
           '<div class="dlg pop cen d1" style="width:340px"><h4>Delete “Trip ideas”?</h4><p>It moves to Trash with its 4 linked tasks unlinked. You can restore it for 30 days.</p>'
           '<div class="acts"><span class="ghost mb c1">Cancel</span><span class="danger mb k1">Move to Trash</span></div></div></div>')
    toast = '<div class="toast ts t1">' + ic("check2") + 'Moved to Trash<div class="ta"><span class="ghost sm mb">Undo</span></div></div>'
    seq = [A(250, ".r0", "hv"), A(600, ".sc1", "in"), A(600, ".d1", "in"), A(1900, ".k1", "act"), R(2050, ".k1", "act"), R(2100, ".d1", "in"), R(2100, ".sc1", "in"),
           A(2150, ".r0", "out"), V(2150, ".r1", "--i", "0"), V(2150, ".r2", "--i", "1"), A(2400, ".t1", "in"), R(4300, ".t1", "in")]
    spec = sp("dialog and scrim as the modal; row opacity, siblings translateY one slot; toast translateY 12px", "base+bo", "out+io", "row and toast follow the dialog by 50 to 300ms", "dialog fades; row fades out and the list closes up at once")
    return demo("confirm", W(lst + dlg + toast, 460, 280, "Orbyn Notes", "All notes"), spec, seq)

def s_sheet(rm=False, label=""):
    body = ''.join('<div class="noteli"><b>%s</b><small>%s</small></div>' % (a, b) for a, b in [("Trip ideas", "Lisbon in May, three nights"), ("Study plan", "Chapters 4 to 6 before Friday"), ("Packing list", "Passport, charger, adapter")])
    sheet = ('<div class="scr sc1"></div><div class="shx in0 sh1" data-drag="y"><div class="grab"></div><b style="font-size:16px;font-weight:500">Share note</b>'
             '<div class="opt">' + ic("link") + 'Copy link</div><div class="opt">' + ic("users") + 'Invite people</div><div class="opt">' + ic("download") + 'Export as PDF</div></div>')
    sheet = sheet.replace(" in0", "")
    seq = [A(300, ".sc1", "in"), A(300, ".sh1", "in"), A(1500, ".sh1", "drag")]
    for i, dy in enumerate([8, 20, 36, 56, 78, 100]):
        seq.append(S(1550 + i * 60, ".sh1", "transform", "translateY(%dpx)" % dy))
    seq += [R(1950, ".sh1", "drag"), S(1950, ".sh1", "transform", ""), R(1950, ".sh1", "in"), R(1950, ".sc1", "in")]
    spec = sp("sheet translateY 100% to 0; scrim opacity; drag follows the pointer 1:1", "slow+so", "out+io", "none; release past 25% of height dismisses, otherwise returns in base 200ms", "sheet and scrim fade; drag still works")
    tab = [("note", "Notes", True), ("sun", "Today", False), ("cards", "Study", False), ("search", "Search", False)]
    return demo("sheet", P("Notes", "12 notes", body + sheet, tab=tab), spec, seq, label=label, rm=rm)

def s_settings():
    items = [("General", "gear"), ("Appearance", "sun"), ("Sync", "refresh"), ("Privacy", "shield")]
    nv = ''.join('<div class="nav n%d%s" data-x="%d">%s%s</div>' % (i, " cur" if i == 0 else "", i, ic(ico, sm=False), t) for i, (t, ico) in enumerate(items))
    side_html = '<aside class="side"><div class="sidehl" style="--y:0"><i class="hlt"></i>' + nv + "</div></aside>"
    panes = [("Language", "English"), ("Theme", "Dim"), ("Sync", "Every 5 minutes"), ("Recovery key", "Stored on this device")]
    pn = '<div class="stkp">' + "".join('<div class="pg d-page%s p%d" style="padding:18px 22px"><b style="font-size:16px;font-weight:500">%s</b>%s%s</div>' % (
        " in" if i == 0 else "", i, items[i][0], srow(a, "", '<span class="t3">' + b + "</span>"), srow("Reset to defaults", "", '<span class="ghost sm">Reset</span>')) for i, (a, b) in enumerate(panes)) + "</div>"
    seq = []
    for k, t in [(2, 700), (3, 1700), (1, 2700), (0, 3600)]:
        seq += [R(t, ".sidehl .nav", "cur"), A(t, ".n%d" % k, "cur"), V(t, ".sidehl", "--y", str(k)), R(t, ".pg", "in"), A(t + 60, ".p%d" % k, "in")]
    spec = sp("highlight transform translateY; pane opacity and translateY 6px to 0", "base+page+po", "out+io", "pane starts 60ms after the highlight", "highlight jumps; pane cross-fades")
    return demo("settings", W(pn, 560, 270, "Orbyn", "Settings", side_html=side_html, side_w=170), spec, seq)

# =====================================================================================
# 5. Feedback
# =====================================================================================
def s_toast(rm=False, label=""):
    t1 = '<div class="toast ts t1">' + ic("check2") + 'Note moved to Trash<div class="ta"><span class="ghost sm mb undo">Undo</span></div></div>'
    t2 = '<div class="toast ts t2">' + ic("check2") + 'Exported lyric-video.mp4<div class="ta"><span class="ghost sm">Show</span></div></div>'
    seq = [A(250, ".t1", "in"), V(1500, ".t1", "--i", "1"), A(1500, ".t2", "in"), A(2800, ".undo", "act"), R(2950, ".undo", "act"), R(2950, ".t1", "in"), R(4400, ".t2", "in")]
    spec = sp("opacity, translateY 12px to 0; older toasts translateY up one slot", "base+bo", "out+io", "none; auto-dismiss after 5s, paused on hover", "toasts fade and stack without moving")
    return demo("toast", W(skels() + t1 + t2, 460, 270, "Orbyn Notes", "All notes"), spec, seq, label=label, rm=rm)

def s_banner():
    b = ('<div class="bslot" style="margin-top:14px"><div class="banner warn sy d-base b1"><span style="display:inline-flex;align-items:center;gap:7px;color:var(--amber);font-weight:500"><span class="dot amber"></span>Needs you</span>'
         'Save your recovery key before you continue.<div class="end"><span class="ghost sm mb l1">Later</span><span class="btn sm">Save key</span></div></div></div>')
    seq = [A(300, ".b1", "in"), A(2700, ".l1", "act"), R(2850, ".l1", "act"), R(2850, ".b1", "in")]
    spec = sp("opacity, translateY -8px to 0 in a reserved slot, nothing below shifts", "base+bo", "out+io", "none", "banner fades in place")
    return demo("banner", W(b + skels(), 560, 260, "Orbyn Account", "Security"), spec, seq)

def s_spinner():
    def btn_(c, t):
        return '<span class="btn mb sv %s"><span class="lb">%s</span><i class="spin" style="border-color:rgba(127,127,127,.45);border-top-color:var(--btnt)"></i></span>' % (c, t)
    body = mc('<div class="cap">Loads in 250ms: the spinner never shows.</div>' + btn_("bf", "Save note") + '<div class="cap" style="margin-top:8px">Loads in 1.8s: the spinner shows after 400ms.</div>' + btn_("bs", "Export video"))
    seq = [A(300, ".bf", "act"), R(450, ".bf", "act"), A(450, ".bf", "busy"), X(450, ".bf .lb", "Saving"), R(700, ".bf", "busy"), X(700, ".bf .lb", "Saved"),
           A(1500, ".bs", "act"), R(1650, ".bs", "act"), A(1650, ".bs", "busy"), X(1650, ".bs .lb", "Exporting"), R(3450, ".bs", "busy"), X(3450, ".bs .lb", "Exported")]
    spec = sp("spinner opacity; rotate 360deg loop, linear 900ms", "fast+wait", "io", "spinner appears only after 400ms of waiting", "static ring, no rotation")
    return demo("spinner", W(body, 460, 250, "Orbyn Studio", "Export"), spec, seq)

def s_skeleton():
    def card(cls, ttl, ms):
        return ('<div><div class="cap" style="margin-bottom:6px">%s</div><div class="skbox %s"><div class="sk fd d-fast">%s</div><div class="ct fd"><b>Weekly review</b><span>3 tasks due, 2 events, 1 note shared with you.</span></div></div></div>'
                % (ttl, cls, '<span class="skel" style="width:48%"></span><span class="skel" style="width:80%"></span><span class="skel" style="width:62%"></span>'))
    body = mc(card("f", "Ready in 250ms: content only, no skeleton", 250) + card("s", "Ready in 1.6s: skeleton after 400ms, then cross-fade", 1600))
    seq = [A(250, ".f .ct", "in"), A(400, ".s .sk", "in"), A(1600, ".s .ct", "in"), R(1600, ".s .sk", "in")]
    spec = sp("skeleton opacity; content opacity", "fast+base+fo+wait", "out+io", "skeleton waits 400ms; content cross-fades the moment it is ready", "same fades")
    return demo("skeleton", W(body, 460, 330, "Orbyn Planner", "Today"), spec, seq)

def s_progress():
    body = mc('<div class="mono">' '<span class="pt">Importing 0 of 12 notes</span> <span class="t4 pc">0%</span></div><div class="prog blue pr1"><i class="mfill"></i></div>'
              + '<div class="stk"><span class="st info fd d-fast in sa"><i class="spin"></i>Importing</span><span class="st ok fd d-fast sb">Done</span></div>')
    seq = []
    for t, f, n in [(300, .2, 2), (900, .45, 5), (1500, .7, 8), (2000, .88, 10), (2600, 1, 12)]:
        seq += [S(t, ".mfill", "transform", "scaleX(%s)" % f), X(t, ".pt", "Importing %d of 12 notes" % n), X(t, ".pc", "%d%%" % round(f * 100))]
    seq += [A(3000, ".pr1", "done"), X(3000, ".pt", "Imported 12 notes"), R(3000, ".sa", "in"), A(3000, ".sb", "in")]
    spec = sp("fill transform scaleX from the left; colour blue while running, green when done", "base+fast", "out", "none; fill follows real progress, not a timer", "fill jumps to each value")
    return demo("progress", W(body, 460, 210, "Orbyn Notes", "Import"), spec, seq)

def s_syncline():
    labs = [("ok", "Synced", ""), ("info", "Syncing", '<i class="spin"></i>'), ("neutral", "Offline", ""), ("err", "Couldn’t sync", "")]
    st_ = ''.join('<span class="st %s fd d-fast sy%d%s">%s%s</span>' % (k, i, " in" if i == 0 else "", sp_ or '<i class="sd"></i>', t) for i, (k, t, sp_) in enumerate(labs))
    body = mc('<div style="display:flex;align-items:center;gap:12px"><span class="stk">' + st_ + '</span><span class="cap hi">Last synced 2 minutes ago</span><span class="ghost sm mb fd d-fast rt1">Retry</span></div>')
    seq = []
    for k, t in [(1, 800), (2, 2000), (3, 3200), (1, 4400), (0, 5600)]:
        seq += [R(t, ".st", "in"), A(t, ".sy%d" % k, "in")]
    seq += [A(3200, ".rt1", "in"), R(4400, ".rt1", "in")]
    spec = sp("label opacity cross-fade; colour from the label's own state", "fast+fo", "out+io", "none; a state shows for at least 1s", "same cross-fade")
    return demo("syncline", W(body, 460, 170, "Orbyn Planner", "Sync"), spec, seq)

def s_status():
    def pair(name, sub, *sts):
        inner = "".join('<span class="st %s fd d-fast s%d%s">%s%s</span>' % (k, i, " in" if i == 0 else "", sp_ or '<i class="sd"></i>', t) for i, (k, t, sp_) in enumerate(sts))
        return srow(name, sub, '<span class="stk">' + inner + "</span>")
    rows = (pair("Orbyn Studio 1.4", "Build on this device", ("info", "Building", '<i class="spin"></i>'), ("ok", "Available", ""))
            .replace("s0", "a0").replace("s1", "a1") +
            pair("Agent run", "Fix sync retry", ("info", "Running", '<i class="spin"></i>'), ("warn", "Needs you", ""))
            .replace("s0", "b0").replace("s1", "b1") +
            pair("Deploy preview", "orbyn.dev/apps", ("info", "Building", '<i class="spin"></i>'), ("err", "Couldn’t build", ""))
            .replace("s0", "c0").replace("s1", "c1"))
    seq = [R(1000, ".a0", "in"), A(1000, ".a1", "in"), R(1900, ".b0", "in"), A(1900, ".b1", "in"), R(2800, ".c0", "in"), A(2800, ".c1", "in")]
    spec = sp("label opacity cross-fade; background and text colour per state", "fast+fo", "out+io", "none; amber only for needs you, red only for failed", "same cross-fade")
    return demo("status", W(mc(rows), 460, 250, "Orbyn", "Status"), spec, seq)

# =====================================================================================
# 6. Lists and content
# =====================================================================================
def trow(i, cls, text, ck=False, extra="", meta=""):
    m = '<span class="mt">%s</span>' % meta if meta else ""
    return ('<div class="sr srb %s" style="--i:%d"><span class="mck%s"></span><span class="tt">%s</span>%s%s</div>' % (cls, i, " on" if ck else "", text, extra, m))

def s_checkoff(rm=False, label=""):
    rows = trow(0, "r0", "Book flights to Lisbon", meta="Today") + trow(1, "r1", "Send invoice to Mara", meta="Today") + trow(2, "r2", "Call the dentist", meta="Today")
    lst = ('<div class="sl" style="--h:36px;height:216px">' + rows + "</div>")
    toast = '<div class="toast ts t1">' + ic("check2") + '<span class="tx">Marked done</span><div class="ta"><span class="ghost sm mb undo">Undo</span></div></div>'
    seq = [A(250, ".r0 .mck", "on"), A(250, ".r0", "done"), A(250, ".t1", "in"), A(400, ".r0", "dim"),
           A(3200, ".undo", "act"), R(3350, ".undo", "act"), R(3350, ".t1", "in"), R(3350, ".r0", "dim"), R(3350, ".r0 .mck", "on"), R(3350, ".r0", "done")]
    spec = sp("tick opacity and scale (the check draws); strike transform scaleX; title colour fades to the quiet colour in place; nothing moves; the open counter updates", "fast+base", "out", "none; the Undo toast (“Marked done. Undo”) stays for 5s", "check and strike appear without the draw; crossfade at the fast token")
    return demo("checkoff", W(mc(lst) + toast, 460, 330, "Orbyn Planner", "Today"), spec, seq, label=label, rm=rm)

def s_additem():
    fld = '<div class="field af" style="margin-bottom:10px">' + ic("plus") + '<span class="t" style="color:var(--t1);margin-left:8px"></span><span class="ph2" style="margin-left:8px">Add a task</span></div>'
    rows = trow(0, "n0 pre", "Pack passport") + "".join(trow(i, "a%d" % i, t) for i, t in enumerate(["Book flights", "Send invoice", "Call the dentist"]))
    body = mc(fld + '<div class="sl" style="--h:38px;height:156px">' + rows + "</div>")
    seq = [A(200, ".af", "typed"), [250, "k", ".af .t", "Pack passport", 55],
           X(1150, ".af .t", ""), R(1150, ".af", "typed"), V(1150, ".a0", "--i", "1"), V(1150, ".a1", "--i", "2"), V(1150, ".a2", "--i", "3"), R(1150, ".n0", "pre")]
    spec = sp("new row opacity and translateY -6px to 0; rows below translateY one slot", "base", "out", "rows move with the arrival, no stagger", "new row fades in; rows jump one slot")
    return demo("additem", W(body, 460, 300, "Orbyn Planner", "Today"), spec, seq)

def s_delete():
    rows = ''.join('<div class="sr srb r%d" style="--i:%d"><span class="mck"></span><span class="tt">%s</span><span class="trs">%s</span></div>' % (i, i, t, ic("trash"))
                   for i, t in enumerate(["Book flights", "Send invoice", "Call the dentist", "Renew passport"]))
    toast = '<div class="toast ts t1">Task deleted<div class="ta"><span class="ghost sm mb undo">Undo</span></div></div>'
    body = mc('<div class="sl" style="--h:38px;height:152px">' + rows + "</div>") + toast
    seq = [A(300, ".r1", "hv"), A(800, ".r1", "out"), V(800, ".r2", "--i", "1"), V(800, ".r3", "--i", "2"), A(850, ".t1", "in"),
           A(2400, ".undo", "act"), R(2550, ".undo", "act"), R(2550, ".t1", "in"), R(2550, ".r1", "out"), R(2550, ".r1", "hv"), V(2550, ".r2", "--i", "2"), V(2550, ".r3", "--i", "3")]
    spec = sp("row opacity; siblings translateY one slot up at the same moment", "base+bo", "out+io", "none; the row stops taking space immediately", "row fades; list closes up at once")
    return demo("delete", W(body, 460, 300, "Orbyn Planner", "Today"), spec, seq)

def s_reorder():
    rows = ''.join('<div class="sr srb r%d" style="--i:%d"><span class="mck"></span><span class="tt">%s</span><span class="gr">%s</span></div>' % (i, i, t, ic("list"))
                   for i, t in enumerate(["Book flights", "Send invoice", "Call the dentist", "Renew passport"]))
    body = mc('<div class="sl" style="--h:38px;height:152px">' + rows + "</div>")
    seq = [A(300, ".r1", "lift"), A(500, ".r1", "drg")]
    for i in range(1, 6):
        seq.append(V(500 + i * 60, ".r1", "--dy", "%dpx" % (i * 8)))
    seq += [V(760, ".r2", "--i", "1"), V(1050, ".r1", "--dy", "0px"), V(1050, ".r1", "--i", "2"), R(1050, ".r1", "drg"), R(1100, ".r1", "lift")]
    spec = sp("lifted row scale 1.02 with shadow; row follows the pointer 1:1; neighbours translateY one slot; settles into place", "fast+base", "out", "none; neighbours move the moment the dragged row crosses halfway", "no scale; row snaps into its slot")
    return demo("reorder", W(body, 460, 300, "Orbyn Planner", "Today"), spec, seq)

def s_board():
    lanes = ''.join('<div class="lane" style="--c:%d"><h5>%s<span class="t4">%d</span></h5></div>' % (c, n, k) for c, (n, k) in enumerate([("To do", 3), ("In progress", 1), ("Done", 1)]))
    def card(c, i, cls, t, m):
        return '<div class="bc %s" style="--c:%d;--i:%d"><div class="tcard"><span class="tt">%s</span><span class="m">%s</span></div></div>' % (cls, c, i, t, m)
    cards = (card(0, 0, "ca", "Draft the brief", "Mara") + card(0, 1, "cb", "Book flights", "Today") + card(0, 2, "cc", "Call the dentist", "Fri") +
             card(1, 0, "cd", "Send invoice", "Today") + card(2, 0, "ce", "Renew passport", "Done"))
    body = '<div class="bd" style="margin-top:12px">' + lanes + cards + "</div>"
    seq = [A(300, ".cb", "lift up"), A(450, ".cb", "mv"), V(450, ".cb", "--c", "1"), V(450, ".cb", "--i", "0"),
           V(600, ".cd", "--i", "1"), V(600, ".cc", "--i", "1"), R(1300, ".cb", "up"), R(1450, ".cb", "lift")]
    spec = sp("card translate between lanes; lift scale 1.03 and shadow; cards below move one slot", "slow+fast+base", "out", "neighbours shift 150ms after the card leaves", "card appears in its new lane without travel")
    return demo("board", W(body, 560, 300, "Orbyn Planner", "Board"), spec, seq)

def s_calcreate():
    hrs = ''.join('<div class="h" style="top:%dpx">%d:00</div>' % (i * 40, 8 + i) for i in range(6))
    ev = '<div class="evx e1" style="top:80px;height:80px;--sy:0"><i class="bg"></i><span class="lb">Design review<small class="tm">10:00 to 11:00</small></span></div>'
    cur = '<span class="ptr tr0 c1" style="--px:240px;--py:80px">' + ic("cursor", sm=False) + "</span>"
    body = '<div style="padding:8px 22px 0;font-size:12px;color:var(--t3);height:30px">Tuesday 12 May</div><div class="cw" style="height:240px"><div class="hrs">' + hrs + "</div>" + ev + "</div>" + cur
    seq = [R(100, ".c1", "tr0"), V(100, ".c1", "--px", "150px"), V(100, ".c1", "--py", "116px"), A(550, ".c1", "tr0")]
    for i, (sy, py) in enumerate([(.125, 126), (.25, 136), (.375, 146), (.5, 156)]):
        seq += [V(650 + i * 80, ".e1", "--sy", str(sy)), V(650 + i * 80, ".c1", "--py", "%dpx" % py)]
    seq += [A(1050, ".e1", "in"), X(1050, ".tm", "10:00 to 11:00")]
    for i, (sy, py) in enumerate([(.625, 166), (.75, 176), (.875, 186), (1, 196)]):
        seq += [V(1500 + i * 80, ".e1", "--sy", str(sy)), V(1500 + i * 80, ".c1", "--py", "%dpx" % py)]
    seq += [X(1850, ".tm", "10:00 to 12:00"), R(2200, ".c1", "tr0")]
    spec = sp("event block transform scaleY from the top edge (label does not scale); label opacity", "fast", "out", "snaps every 15 minutes; label appears when the drag ends", "block steps to its size, label fades in")
    return demo("calcreate", W(body, 460, 320, "Orbyn Planner", "Week"), spec, seq)

def s_calview():
    seg = '<span class="segx msg" style="--x:0"><i class="th"></i><span class="cur" data-x="0">Week</span><span data-x="1">Month</span></span>'
    wk = '<div class="wk">' + ''.join('<div>%s%s</div>' % (d, ev) for d, ev in [
        ("Mon", '<i style="top:50px;height:44px"></i>'), ("Tue", '<i style="top:96px;height:60px"></i>'), ("Wed", ""), ("Thu", '<i style="top:60px;height:36px"></i><i style="top:150px;height:40px"></i>'), ("Fri", '<i style="top:120px;height:50px"></i>')]) + "</div>"
    days = ''.join('<span>%d%s</span>' % (d, "<i></i>" if d in (3, 8, 12, 14, 20, 21, 27) else "") for d in range(1, 29))
    body = (mc(seg) + '<div class="stkp" style="margin:0 22px 16px"><div class="pg d-page in vw0">' + wk + '</div><div class="pg d-page vw1"><div class="mon">' + days + "</div></div></div>")
    seq = flat(pick(900, ".msg span", 1), V(900, ".msg", "--x", "1"), R(900, ".vw0", "in"), A(960, ".vw1", "in"),
               pick(2400, ".msg span", 0), V(2400, ".msg", "--x", "0"), R(2400, ".vw1", "in"), A(2460, ".vw0", "in"))
    spec = sp("thumb transform translateX; view opacity and translateY 6px to 0", "base+page+po", "out+io", "view follows 60ms after the thumb", "views cross-fade only")
    return demo("calview", W(body, 560, 330, "Orbyn Planner", "Calendar"), spec, seq)

def s_notelist():
    nl = ''.join('<div class="noteli%s n%d"><b>%s</b><small>%s</small></div>' % (" on" if i == 0 else "", i, a, b) for i, (a, b) in enumerate(
        [("Trip ideas", "Lisbon in May, three nights"), ("Study plan", "Chapters 4 to 6 before Friday"), ("Studio checklist", "Captions, export, preview")]))
    eds = ''.join('<div class="pg d-fast%s e%d" style="padding:16px 22px"><b style="font-size:20px;font-weight:500;color:var(--t1)">%s</b><p style="color:var(--t2);margin:8px 0 0">%s</p></div>' % (
        " in" if i == 0 else "", i, a, b) for i, (a, b) in enumerate([("Trip ideas", "Lisbon in May, three nights. Tram 28 and the Alfama walk."), ("Study plan", "Chapters 4 to 6 before Friday, then a practice exam."), ("Studio checklist", "Check captions, export at 1080p, preview the feed card.")]))
    body = '<div style="display:grid;grid-template-columns:200px 1fr;flex:1;min-height:0"><div style="padding:10px;border-right:1px solid var(--line)">' + nl + '</div><div class="stkp">' + eds + "</div></div>"
    seq = []
    for k, t in [(1, 800), (2, 1800), (0, 2800)]:
        seq += [R(t, ".noteli", "on"), A(t, ".n%d" % k, "on"), R(t, ".pg", "in"), A(t + 30, ".e%d" % k, "in")]
    spec = sp("selection background-color; editor opacity", "fast+fo", "out+io", "editor follows 30ms after the selection", "same fades")
    return demo("notelist", W(body, 560, 250, "Orbyn Notes", "All notes"), spec, seq)

def s_search():
    items = ["Study plan for the exam", "Studio launch checklist", "Spring trip budget", "Standup notes", "Lisbon itinerary"]
    rows = ''.join('<div class="sr srb" data-k="%s" style="--i:%d">%s<span class="tt" style="color:var(--t1)">%s</span></div>' % (t.lower(), i, ic("note"), t) for i, t in enumerate(items))
    fld = '<div class="field af" style="margin-bottom:6px">' + ic("search") + '<span class="t q" style="color:var(--t1);margin-left:8px"></span><span class="ph2" style="margin-left:8px">Search notes</span></div>'
    body = mc(fld + '<div class="cap cnt">5 results</div><div class="sl" style="--h:36px;height:180px">' + rows + "</div>")
    seq = [A(200, ".af", "typed")]
    for t, q in [(500, "s"), (900, "st"), (1300, "stu"), (1700, "study")]:
        seq += [X(t, ".q", q), [t, "f", ".sl .sr", q]]
    seq += [X(3000, ".q", ""), R(3000, ".af", "typed"), [3000, "f", ".sl .sr", ""]]
    spec = sp("non-matching rows opacity; matching rows translateY into the freed slots", "base+bo", "out+io", "on every keystroke, no stagger", "rows fade; matches jump up")
    return demo("search", W(body, 460, 330, "Orbyn Notes", "Search"), spec, seq)

# =====================================================================================
# 7. Chat and agent
# =====================================================================================
# 8. App specific
# =====================================================================================
def s_slash():
    items = [("Heading", "text"), ("To-do", "check2"), ("Bulleted list", "list"), ("Divider", "layers"), ("Link to note", "link")]
    rows = ''.join('<div class="sr mi%s" data-k="%s" style="--i:%d">%s%s</div>' % (" on" if i == 0 else "", t.lower(), i, ic(ico), t) for i, (t, ico) in enumerate(items))
    menu = '<div class="slash pop sm1" style="left:34px;top:150px;--o:0 0"><div class="sl" style="--h:30px;height:150px">' + rows + "</div></div>"
    doc = ('<div class="ed" style="padding:16px 34px"><h5 style="margin:0">Packing list</h5><p>Passport and charger</p>'
           '<div style="position:relative;min-height:26px"><span class="lt"></span><i class="caret"></i><div class="todo fd d-fast td1" style="position:absolute;left:0;top:0">'
           '<span class="mck"></span>Adapter for Lisbon</div></div></div>')
    seq = [X(400, ".lt", "/"), A(450, ".sm1", "in"), X(900, ".lt", "/t"), [900, "f", ".slash .sr", "t"], X(1250, ".lt", "/to"), [1250, "f", ".slash .sr", "to"],
           X(1600, ".lt", "/to-"), [1600, "f", ".slash .sr", "to-"], R(1600, ".slash .sr", "on"), A(1620, ".slash .sr:nth-child(2)", "on"),
           R(2400, ".sm1", "in"), X(2400, ".lt", ""), A(2400, ".td1", "in"), A(2500, ".td1 .mck", "on")]
    spec = sp("menu opacity, translateY -4px and scale .98 from the caret; items fade as the query narrows; inserted block opacity", "base+bo+fast", "out+io", "none; opens on the slash keystroke", "menu and block fade only")
    return demo("slash", W(doc + menu, 560, 330, "Orbyn Notes", "Packing list"), spec, seq)

def s_linkchip():
    p = ('<div class="ed" style="padding:22px 34px"><p>See <span class="stk inl"><span class="raw mono fd d-fast">orbyn.dev/apps/notes</span>'
         '<span class="lchip fd d-fast">' + ic("link") + 'Orbyn Notes</span></span> for the full list of apps.</p></div>')
    seq = [A(300, ".raw", "in"), R(1300, ".raw", "in"), A(1300, ".lchip", "in")]
    spec = sp("pasted text opacity out; chip opacity and scale .96 to 1 in the same spot", "fast+fo", "out+io", "chip starts as the text leaves; nothing reflows", "cross-fade without scale")
    return demo("linkchip", W(p, 560, 180, "Orbyn Notes", "Trip ideas"), spec, seq)

def s_saveind():
    hdr = ('<div class="hdr" style="border-bottom:1px solid var(--line)"><span class="ttl">Trip ideas</span><span class="stk" style="margin-left:auto">'
           '<span class="status fd d-fast in v0">Saved 14:02</span><span class="status fd d-fast v1" style="color:var(--blue)"><i class="spin"></i>Saving</span>'
           '<span class="status fd d-fast v2" style="color:var(--green)">' + ic("check2") + 'Saved</span></span></div>')
    doc = '<div class="ed" style="padding:18px 30px"><h5 style="margin:0">Lisbon</h5><p><span class="t">Three nights</span><i class="caret"></i></p></div>'
    seq = [[300, "k", ".t", "Three nights in May, tram 28 on day one", 40], R(2000, ".v0", "in"), A(2000, ".v1", "in"), R(2800, ".v1", "in"), A(2800, ".v2", "in"), R(4200, ".v2", "in"), A(4200, ".v0", "in"), X(4200, ".v0", "Saved 14:03")]
    spec = sp("label opacity cross-fade; spinner rotates while saving", "fast+fo", "out+io", "saving shows 1s after the last keystroke", "same cross-fade, static ring")
    return demo("saveind", W(hdr + doc, 560, 200, "Orbyn Notes", "Trip ideas"), spec, seq)

def s_flip():
    q = ('<div class="flash2 fd d-fast in fq" style="width:100%"><div class="q">What does idempotent mean?</div><span class="btn mb shw">Show answer</span></div>')
    a = ('<div class="flash2 fd d-fast fa" style="width:100%"><div class="q">What does idempotent mean?</div><div class="a">Doing it twice has the same result as doing it once.</div>'
         '<div class="rate"><span>Again<small>1m</small></span><span class="gd">Good<small>1d</small></span><span>Hard<small>2d</small></span><span>Easy<small>4d</small></span></div></div>')
    body = '<div class="mc"><div class="flc">' + q + a + "</div></div>"
    seq = [A(500, ".shw", "act"), R(650, ".shw", "act"), R(650, ".fq", "in"), A(650, ".fa", "in"), A(2000, ".gd", "act"), R(2150, ".fa", "in"), X(2150, ".fq .q", "What is a race condition?"), A(2150, ".fq", "in")]
    spec = sp("card face opacity and scale .98 to 1 (2D swap, no rotation)", "fast+fo", "out+io", "none", "plain cross-fade, no scale")
    return demo("flip", W(body, 560, 290, "Orbyn Notes", "Study"), spec, seq)

def s_habit():
    days = ''.join('<span class="hc%s c%d" title="%s">%s</span>' % (" on" if i < 5 else "", i, d, ic("check2")) for i, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]))
    row = srow("Walk 20 minutes", "", "") .replace("</div></div>", '</div></div>')
    r1 = ('<div class="srow"><div class="lab2"><b>Walk 20 minutes</b><small class="stk"><span class="fd d-fast in s5">5 day streak</span><span class="fd d-fast s6">6 day streak</span></small></div>'
          '<div style="display:flex;gap:8px">' + days + "</div></div>")
    r2 = srow("Read 10 pages", "2 day streak", '<span class="t4">Not today</span>')
    seq = [A(400, ".c5", "pop2"), R(550, ".c5", "pop2"), A(550, ".c5", "on"), R(550, ".s5", "in"), A(550, ".s6", "in"),
           R(2800, ".c5", "on"), R(2800, ".s6", "in"), A(2800, ".s5", "in")]
    spec = sp("fill background-color; tick opacity; press scale .92 to 1; streak text cross-fade", "fast", "out+io", "none", "fill and tick fade, no scale")
    return demo("habit", W(mc(r1 + r2), 560, 230, "Orbyn Journal", "Habits"), spec, seq)

def tl_rows(extra=""):
    def trk(name, ico, clips):
        return '<div class="trk"><div class="tn">%s%s</div><div class="lane2">%s</div></div>' % (ic(ico), name, clips)
    return (trk("Video", "film", '<span class="clip" style="left:2%;width:40%">Verse</span><span class="clip" style="left:44%;width:34%">Chorus</span>') +
            trk("Lyrics", "text", '<span class="clip" style="left:6%;width:30%">Line 1 to 4</span><span class="clip" style="left:50%;width:26%">Line 5 to 8</span>') +
            trk("Audio", "wave", '<span class="clip wave" style="left:0;width:96%">spring-demo.wav</span>'))

def s_scrub():
    bar = '<div class="bar">' + ic("play") + '<span class="mono tc" style="color:var(--t1)">0:00.0</span><span class="mono">/ 0:24.0</span></div>'
    ruler = '<div class="ruler"><div></div><div><span>0:00</span><span>0:08</span><span>0:16</span><span>0:24</span></div></div>'
    body = '<div class="tlx" style="flex:1">' + bar + ruler + '<div class="tlv">' + tl_rows() + '<div class="phw"><i class="playhead" data-drag="x"></i></div></div></div>'
    seq = [A(300, ".playhead", "drag")]
    for i in range(1, 9):
        seq.append([300 + i * 90, "p", ".playhead", round(i * 0.0625, 4)])
    seq += [R(1100, ".playhead", "drag"), [1700, "p", ".playhead", 0.8], [2900, "p", ".playhead", 0.2]]
    spec = sp("playhead transform translateX; follows the pointer 1:1 while dragging, eases on a click or key step", "fast", "out", "none", "playhead jumps; time label updates")
    return demo("scrub", W(body, 560, 230, "Orbyn Studio", "Timeline"), spec, seq, total=24)

def s_clip():
    bar = '<div class="bar">' + ic("scissors") + '<span class="mono t3">Trim</span><span class="mono" style="margin-left:auto;color:var(--t1)">Duration <span class="du">6.0 s</span></span></div>'
    lane = ('<div class="trk" style="height:44px"><div class="tn">' + ic("film") + 'Video</div><div class="lane2"><div class="clx cx1" style="left:20px;--sx:1"><i class="bg"></i><span class="lb">Chorus</span><i class="hd"></i></div></div></div>'
            '<div class="trk" style="height:30px"><div class="tn">' + ic("wave") + 'Audio</div><div class="lane2"><span class="clip wave" style="left:20px;width:290px">spring-demo.wav</span></div></div>')
    cur = '<span class="ptr tr0 c1" style="--px:120px;--py:140px">' + ic("cursor", sm=False) + "</span>"
    body = '<div class="tlx" style="flex:1">' + bar + lane + "</div>" + cur
    seq = [R(100, ".c1", "tr0"), V(100, ".c1", "--px", "200px"), V(100, ".c1", "--py", "70px"), A(500, ".cx1", "sel"), V(900, ".c1", "--px", "424px"), V(900, ".c1", "--py", "62px"), A(1250, ".c1", "tr0")]
    for i, (sx, du) in enumerate([(.93, "5.6"), (.86, "5.2"), (.79, "4.7"), (.72, "4.3"), (.68, "4.1")]):
        seq += [V(1300 + i * 90, ".cx1", "--sx", str(sx)), V(1300 + i * 90, ".c1", "--px", "%dpx" % (424 - round((1 - sx) * 280))), X(1300 + i * 90, ".du", du + " s")]
    seq += [R(2000, ".c1", "tr0"), R(2800, ".cx1", "sel")]
    spec = sp("selection box-shadow; handle opacity; clip body transform scaleX from the left (label does not scale)", "fast", "out+io", "none; trim follows the pointer", "outline and handle fade; body steps")
    return demo("clip", W(body, 560, 190, "Orbyn Studio", "Timeline"), spec, seq)

def s_exportq():
    def row(i, name, sts):
        chips = "".join('<span class="st %s fd d-fast q%d%d%s">%s%s</span>' % (k, i, j, " in" if j == 0 else "", sp_ or '<i class="sd"></i>', t) for j, (k, t, sp_) in enumerate(sts))
        return ('<div style="display:grid;grid-template-columns:64px minmax(0,1fr) 110px;gap:14px;align-items:center;min-height:58px;border-top:1px solid var(--line)"><span class="thumb"></span>'
                '<div><div style="color:var(--t1)">%s</div><div class="prog blue pg%d" style="margin-top:8px"><i class="mfill"></i></div></div><span class="stk" style="justify-self:end">%s</span></div>' % (name, i, chips))
    rows = (row(0, "lyric-video.mp4", [("neutral", "Queued", ""), ("info", "Rendering", '<i class="spin"></i>'), ("ok", "Done", "")]) +
            row(1, "square-cut.mp4", [("neutral", "Queued", ""), ("info", "Rendering", '<i class="spin"></i>'), ("ok", "Done", "")]) +
            row(2, "teaser-9x16.mp4", [("neutral", "Queued", ""), ("info", "Rendering", '<i class="spin"></i>'), ("ok", "Done", "")]))
    seq = [R(300, ".q00", "in"), A(300, ".q01", "in")]
    for t, f in [(400, .25), (1000, .55), (1500, .8), (2000, .95), (2400, 1)]:
        seq.append(S(t, ".pg0 .mfill", "transform", "scaleX(%s)" % f))
    seq += [A(2600, ".pg0", "done"), R(2600, ".q01", "in"), A(2600, ".q02", "in"), R(2700, ".q10", "in"), A(2700, ".q11", "in")]
    for t, f in [(2800, .2), (3400, .45)]:
        seq.append(S(t, ".pg1 .mfill", "transform", "scaleX(%s)" % f))
    spec = sp("progress transform scaleX; status label opacity cross-fade; blue while rendering, green when done", "base+fast", "out", "next item starts 100ms after the previous finishes", "fill jumps; labels cross-fade")
    return demo("exportq", W(mc(rows), 560, 270, "Orbyn Studio", "Export queue"), spec, seq)

def s_feedprev():
    fld = '<div class="fld"><label>Caption</label><div class="inp"><span class="v t" style="white-space:normal">Spring tour</span></div></div>'
    feed = ('<div class="feed" style="width:240px"><div class="fh">' + '<span class="avatar" style="background:var(--c3)">S</span><b style="font-weight:500">sam.studio</b></div>'
            '<div class="fi" style="aspect-ratio:1/1;display:grid;place-items:center"><span class="stk"><span class="lyr1 fd d-base in" style="color:#fff;font-weight:500">Under a spring sky</span><span class="lyr2 fd d-base" style="color:#fff;font-weight:500">Dates added for June</span></span></div>'
            '<div class="fb stk"><span class="cp0 fd d-base in">Spring tour</span><span class="cp1 fd d-base">Spring tour, new dates in June</span></div></div>')
    pu = '<span class="st ok fd d-fast pu1">' + '<i class="sd"></i>Preview updated</span>'
    body = '<div style="display:grid;grid-template-columns:minmax(0,1fr) 250px;gap:20px;padding:18px 22px">' + '<div style="display:flex;flex-direction:column;gap:12px">' + fld + pu + "</div>" + feed + "</div>"
    seq = [A(250, ".fld", "typed"), [300, "k", ".t", "Spring tour, new dates in June", 40], R(1800, ".cp0", "in"), A(1800, ".cp1", "in"), R(1800, ".lyr1", "in"), A(1800, ".lyr2", "in"), A(1800, ".pu1", "in"), R(3200, ".pu1", "in")]
    spec = sp("caption and overlay opacity cross-fade; confirmation chip opacity", "base+fast", "out+io", "preview updates 300ms after the last keystroke", "same cross-fades")
    return demo("feedprev", W(body, 600, 330, "Orbyn Studio", "Feed preview"), spec, seq)

def s_booking():
    sl = ''.join('<span class="slot s%d" data-pick>%s</span>' % (i, t) for i, t in enumerate(["9:00", "9:30", "10:30", "11:00", "13:00", "13:30"]))
    sm = ('<div style="display:flex;align-items:center;gap:12px" class="sum sup d-base"><span class="stk"><span class="bk0 fd d-fast in">Tuesday 12 May at 10:30</span><span class="bk1 fd d-fast st ok">Booked</span></span>'
          '<span class="btn mb sv cf" style="margin-left:auto"><span class="lb">Confirm</span><i class="spin" style="border-color:rgba(127,127,127,.45);border-top-color:var(--btnt)"></i></span></div>')
    body = mc('<b style="font-weight:500;color:var(--t1)">Tuesday 12 May</b><div class="slots">' + sl + "</div>" + sm)
    seq = [A(400, ".s2", "act"), R(550, ".slot", "on"), A(550, ".s2", "on"), R(550, ".s2", "act"), A(700, ".sum", "in"),
           A(2000, ".cf", "act"), R(2150, ".cf", "act"), A(2150, ".cf", "busy"), X(2150, ".cf .lb", "Booking"),
           R(3000, ".cf", "busy"), X(3000, ".cf .lb", "Done"), R(3000, ".bk0", "in"), A(3000, ".bk1", "in")]
    spec = sp("slot background-color, press scale .97; summary opacity and translateY 8px to 0; button spinner after 400ms", "fast+base+wait", "out+io", "summary follows the pick by 150ms", "colour and fades only")
    return demo("booking", W(body, 460, 280, "Orbyn Planner", "Book a time"), spec, seq)

def s_signin():
    code = ''.join('<span class="dgt">%s</span>' % c for c in "482917")
    q1 = ('<div class="q1 fd d-fast in" style="display:flex;flex-direction:column;gap:12px"><b style="font-size:16px;font-weight:500">Approve this sign-in?</b>'
          '<span class="t3">MacBook Pro, Lisbon. Check that the code matches.</span><div style="display:flex;gap:6px">' + code + '</div>'
          '<div style="display:flex;gap:6px;justify-content:flex-end"><span class="ghost">Deny</span><span class="btn mb sv ap2"><span class="lb">Approve</span><i class="spin" style="border-color:rgba(127,127,127,.45);border-top-color:var(--btnt)"></i></span></div></div>')
    q2 = '<div class="q2 fd d-fast" style="display:flex;flex-direction:column;gap:8px;align-items:flex-start"><span class="st ok">' + '<i class="sd"></i>Approved</span><b style="font-size:16px;font-weight:500">You are signed in</b><span class="t3">You can close this window.</span></div>'
    body = '<div class="mc" style="align-items:center"><div class="authcard cd" style="width:360px">' + q1 + q2 + "</div></div>"
    seq = [A(500, ".ap2", "act"), R(650, ".ap2", "act"), A(650, ".ap2", "busy"), X(650, ".ap2 .lb", "Approving"), R(1700, ".q1", "in"), A(1700, ".q2", "in")]
    spec = sp("button spinner opacity after 400ms; card content cross-fade", "fast+wait", "out+io", "none", "same cross-fade, static ring")
    return demo("signin", W(body, 460, 300, "Orbyn account", "Sign-in request"), spec, seq)

def s_consent():
    sc = ''.join('<div class="scope2"><span class="mtg%s %s" data-tog="this"></span><div><b>%s</b><small>%s</small></div></div>' % (" on" if on else "", c, t, s) for c, on, t, s in [
        ("k0", True, "Read your calendar", "See events and free times"), ("k1", True, "Create events", "Add bookings to your calendar"), ("k2", False, "Read your notes", "Not requested by this app")])
    q1 = ('<div class="q1 fd d-fast in" style="display:flex;flex-direction:column;gap:6px"><b style="font-size:16px;font-weight:500">Orbyn Planner wants to connect</b>' + sc +
          '<div style="display:flex;gap:6px;justify-content:flex-end;margin-top:6px"><span class="ghost">Cancel</span><span class="btn mb sv al2"><span class="lb">Allow</span><i class="spin" style="border-color:rgba(127,127,127,.45);border-top-color:var(--btnt)"></i></span></div></div>')
    q2 = '<div class="q2 fd d-fast" style="display:flex;flex-direction:column;gap:8px;align-items:flex-start"><span class="st ok"><i class="sd"></i>Connected</span><b style="font-size:16px;font-weight:500">Orbyn Planner can read and add events</b></div>'
    body = '<div class="mc" style="align-items:center"><div class="consent cd" style="width:400px">' + q1 + q2 + "</div></div>"
    seq = [T(500, ".k1", "on"), A(1300, ".al2", "act"), R(1450, ".al2", "act"), A(1450, ".al2", "busy"), X(1450, ".al2 .lb", "Allowing"), R(2500, ".q1", "in"), A(2500, ".q2", "in")]
    spec = sp("toggle knob translateX; button spinner after 400ms; card content cross-fade", "fast+wait", "out+io", "none", "same cross-fade, static ring")
    return demo("consent", W(body, 460, 360, "Orbyn account", "Connect an app"), spec, seq)

def s_update():
    rt = ('<span class="rt"><span class="ghost sm mb fd d-fast in u0">Update</span><span class="fd d-fast u1" style="display:flex;align-items:center;gap:8px"><span class="prog blue" style="width:70px"><i class="mfill"></i></span><span class="mono pcu">0%</span></span>'
          '<span class="btn sm mb fd d-fast u2">Restart</span></span>')
    row = ('<div class="lrow">' + '<span class="appi ap-no">' + ic("note") + '</span><div class="nm2"><b>Orbyn Notes</b><small class="stk" style="display:inline-grid"><span class="fd d-fast in us0">Version 1.4 is available</span><span class="fd d-fast us1">Downloading 1.4</span><span class="fd d-fast us2">Ready to install</span></small></div>' + rt + "</div>")
    rows = row + '<div class="lrow"><span class="appi ap-st">' + ic("film") + '</span><div class="nm2"><b>Orbyn Studio</b><small>Up to date</small></div><span class="st ok"><i class="sd"></i>Available</span></div>'
    body = '<div style="padding:22px;display:grid;place-items:center"><div class="launch" style="width:100%;max-width:440px">' + rows + "</div></div>"
    seq = [A(500, ".u0", "act"), R(650, ".u0", "act"), R(650, ".u0", "in"), A(650, ".u1", "in"), R(650, ".us0", "in"), A(650, ".us1", "in")]
    for t, f in [(800, .2), (1400, .5), (2000, .8), (2500, 1)]:
        seq += [S(t, ".u1 .mfill", "transform", "scaleX(%s)" % f), X(t, ".pcu", "%d%%" % round(f * 100))]
    seq += [R(2900, ".u1", "in"), A(2900, ".u2", "in"), R(2900, ".us1", "in"), A(2900, ".us2", "in")]
    spec = sp("progress transform scaleX; button, bar and caption opacity cross-fade; blue while downloading", "base+fast", "out+io", "none; fill follows the real download", "fill jumps; labels cross-fade")
    return demo("update", W(body, 560, 220, "Orbyn", "Launcher"), spec, seq)

# =====================================================================================
# 9. Navigation
# =====================================================================================
def s_sidenav():
    items = [("Today", "sun"), ("Calendar", "cal"), ("Tasks", "check"), ("Notes", "note"), ("Settings", "gear")]
    nv = ''.join('<div class="nav n%d%s">%s%s</div>' % (i, " cur" if i == 0 else "", ic(ico, sm=False), t) for i, (t, ico) in enumerate(items))
    side_html = '<aside class="side"><div class="sidehl" style="--y:0"><i class="hlt"></i>' + nv + "</div></aside>"
    ttl = '<div class="stkp" style="padding:0">' + ''.join('<div class="pg d-fast%s p%d" style="padding:20px 24px"><b style="font-size:22px;font-weight:500;color:var(--t1)">%s</b><div class="skel" style="width:60%%;margin-top:14px"></div></div>' % (" in" if i == 0 else "", i, t) for i, (t, _) in enumerate(items)) + "</div>"
    seq = []
    for k, t in [(2, 700), (3, 1400), (1, 2100), (0, 2800)]:
        seq += [R(t, ".sidehl .nav", "cur"), A(t, ".n%d" % k, "cur"), V(t, ".sidehl", "--y", str(k)), R(t, ".pg", "in"), A(t, ".p%d" % k, "in")]
    spec = sp("highlight transform translateY; label color; title opacity", "base+fast", "out+io", "none", "highlight jumps; colour and title fade")
    return demo("sidenav", W(ttl, 560, 260, "Orbyn Planner", "", side_html=side_html, side_w=170), spec, seq)

def s_pagechange():
    items = [("Today", "sun"), ("Calendar", "cal")]
    nv = ''.join('<div class="nav n%d%s">%s%s</div>' % (i, " cur" if i == 0 else "", ic(ico, sm=False), t) for i, (t, ico) in enumerate(items))
    side_html = '<aside class="side"><div class="sidehl" style="--y:0"><i class="hlt"></i>' + nv + "</div></aside>"
    p0 = ('<div class="pg d-page in p0" style="padding:18px 24px"><b style="font-size:22px;font-weight:500;color:var(--t1)">Today</b>'
          '<div class="row" style="grid-template-columns:48px 16px 1fr;margin-top:12px"><span class="time">9:00</span><span class="sw" style="background:var(--c1)"></span><span class="what">Standup</span></div>'
          '<div class="row" style="grid-template-columns:48px 16px 1fr"><span class="time">11:30</span><span class="sw" style="background:var(--c2)"></span><span class="what">Design review</span></div></div>')
    p1 = ('<div class="pg d-page p1" style="padding:18px 24px"><b style="font-size:22px;font-weight:500;color:var(--t1)">Calendar</b><div class="mon" style="margin-top:12px">' +
          ''.join('<span>%d</span>' % d for d in range(1, 15)) + "</div></div>")
    seq = []
    for k, t in [(1, 800), (0, 2600)]:
        seq += [R(t, ".sidehl .nav", "cur"), A(t, ".n%d" % k, "cur"), V(t, ".sidehl", "--y", str(k)), R(t, ".pg", "in"), A(t + 100, ".p%d" % k, "in")]
    spec = sp("outgoing opacity; incoming opacity and translateY 6px to 0", "po+page", "io+out", "incoming starts 100ms after the outgoing begins to leave", "plain cross-fade")
    return demo("pagechange", W('<div class="stkp">' + p0 + p1 + "</div>", 560, 250, "Orbyn Planner", "", side_html=side_html, side_w=170), spec, seq)

def s_pushpop():
    body = ''.join('<div class="noteli n%d"><b>%s</b><small>%s</small></div>' % (i, a, b) for i, (a, b) in enumerate([("Trip ideas", "Lisbon in May, three nights"), ("Study plan", "Chapters 4 to 6"), ("Packing list", "Passport, charger")]))
    push = ('<div class="pshx ps1"><div class="top"><span>9:41</span><span>●●●</span></div><div class="pback bk1">' + ic("left") + 'Notes</div><div class="ttl">Trip ideas</div>'
            '<div class="sub">Edited today</div><div class="list" style="padding:8px 20px;gap:10px"><div class="skel" style="width:90%"></div><div class="skel" style="width:70%"></div><div class="skel" style="width:80%"></div></div></div>')
    tab = [("note", "Notes", True), ("sun", "Today", False), ("cards", "Study", False), ("search", "Search", False)]
    seq = [A(600, ".n0", "on"), A(750, ".ps1", "in"), A(2800, ".bk1", "act"), R(2950, ".ps1", "in"), R(3000, ".n0", "on")]
    spec = sp("pushed screen transform translateX 100% to 0; the screen below stays still", "page+po", "out+io", "none; pop mirrors push, 170ms", "screen fades in place")
    return demo("pushpop", P("Notes", "12 notes", body + push, tab=tab), spec, seq)

def s_tabbar():
    tab = [("sun", "Today", True), ("note", "Notes", False), ("cards", "Study", False), ("search", "Search", False)]
    pg = ''.join('<div class="pg d-fast%s p%d"><div class="ttl" style="padding:8px 8px 4px">%s</div><div class="skel" style="margin:10px 8px;width:70%%"></div><div class="skel" style="margin:10px 8px;width:50%%"></div></div>' % (" in" if i == 0 else "", i, t) for i, (_, t, _) in enumerate(tab))
    h = P(None, None, '<div class="pstack">' + pg + "</div>", tab=tab)
    h = h.replace('<div class="tabbar" style="grid-template-columns:repeat(4,1fr)">', '<div class="tabbar mtbar" style="grid-template-columns:repeat(4,1fr);--x:0"><i class="tbind"></i>', 1)
    seq = []
    for k, t in [(1, 700), (2, 1500), (3, 2300), (0, 3100)]:
        seq += [R(t, ".tabbar span", "on"), A(t, ".tabbar span:nth-of-type(%d)" % (k + 1), "on"), V(t, ".mtbar", "--x", str(k)), R(t, ".pg", "in"), A(t, ".p%d" % k, "in")]
    spec = sp("indicator transform translateX; label colour; screen opacity (frequent, no travel)", "base+fast", "out+io", "none", "indicator jumps; colour and screen fade")
    return demo("tabbar", h, spec, seq)

def s_collapse():
    hdr = '<div class="hdr" style="border-bottom:1px solid var(--line)"><span class="icb mb mn1" tabindex="0" data-tog=".drx, .sc1" aria-label="Sidebar">' + ic("sidebar", sm=False) + '</span><span class="ttl">Today</span></div>'
    drawer = ('<div class="scr sc1"></div><div class="drx dr1">' + ''.join('<div class="nav%s">%s%s</div>' % (c, ic(i, sm=False), t) for c, i, t in [(" on", "sun", "Today"), ("", "cal", "Calendar"), ("", "check", "Tasks"), ("", "note", "Notes")]) + "</div>")
    seq = [A(300, ".mn1", "act"), R(450, ".mn1", "act"), A(460, ".sc1", "in"), A(460, ".dr1", "in"), A(1700, ".dr1 .nav:nth-child(3)", "on"), R(2300, ".dr1", "in"), R(2300, ".sc1", "in")]
    spec = sp("drawer transform translateX -100% to 0; scrim opacity", "slow+so", "out+io", "none; under 900px the pinned sidebar becomes this drawer", "drawer and scrim fade in place")
    return demo("collapse", W(hdr + skels() + drawer, 420, 280, "Orbyn Planner", "Narrow window"), spec, seq)

# =====================================================================================
# 10. Theme and reduced motion
# =====================================================================================
def s_themes():
    thb = '<span class="thb"><span class="cur" data-th-set="light">Light</span><span data-th-set="dark">Dark</span><span data-th-set="dim">Dim</span></span>'
    body = mc('<div style="display:flex;align-items:center;gap:10px"><b style="font-size:16px;font-weight:500">Appearance</b><span style="margin-left:auto">' + thb + "</span></div>" +
              srow("Sync on mobile data", "Uses cellular when Wi-Fi is off", '<span class="mtg on"></span>') +
              '<div style="display:flex;gap:8px;align-items:center"><span class="btn">Save</span><span class="ghost">Cancel</span><span class="st ok"><i class="sd"></i>Synced</span><span class="st warn"><i class="sd"></i>Needs you</span><span class="st err"><i class="sd"></i>Failed</span></div>' +
              '<div class="toast static" style="min-width:0">' + ic("check2") + 'Settings saved</div>')
    seq = [[300, "th", "", "light"], [1500, "th", "", "dark"], [2700, "th", "", "dim"], [3900, "th", "", "light"]]
    spec = sp("background-color, color, border-color, box-shadow on every surface", "fast", "io", "none; all surfaces change together", "same colour change (it is not movement)")
    return demo("themes", W(body, 560, 330, "Orbyn", "Appearance", cls="mtheme"), spec, seq)

def s_reduced():
    a = G(s_menu(label="Full motion"), s_menu(rm=True, label="Reduced motion"), s_modal(label="Full motion"), s_modal(rm=True, label="Reduced motion"),
          s_toast(label="Full motion"), s_toast(rm=True, label="Reduced motion"),
          s_checkoff(label="Full motion"), s_checkoff(rm=True, label="Reduced motion"))
    b = G(s_sheet(label="Full motion"), s_sheet(rm=True, label="Reduced motion"), cls="ph")
    return a + '<div style="height:26px"></div>' + b

# =====================================================================================
# assembly
# =====================================================================================
groups = [
 ("Foundations", [
  ("tokens", "Motion tokens", "Four durations, two easings and an exit rule. Every demo below uses only these.", s_tokens()),
 ]),
 ("Controls", [
  ("button", "Button states", "Colour changes in 150ms. Press shrinks slightly; focus draws a ring.", G(s_button())),
  ("toggle", "Toggle switch", "The knob slides and the track changes colour together.", G(s_toggle())),
  ("checkbox", "Checkbox tick", "The box fills and the tick fades in at full size.", G(s_checkbox())),
  ("segmented", "Segmented control", "One thumb slides to the chosen segment. " + status("Planned","planned") + " After the first beta. " + "Until then the control switches instantly, with a fade at the fast token.", G(s_segmented())),
  ("tabs", "Tabs and underline", "The underline slides; the pane cross-fades. " + status("Planned","planned") + " After the first beta. " + "Until then the active tab switches instantly, with a fade at the fast token.", G(s_tabs())),
  ("pill", "Pill filters", "One filter is filled at a time, with colour only.", G(s_pill())),
  ("input", "Input focus", "The border darkens and a soft ring fades in.", G(s_input())),
  ("inputerr", "Error reveal", "The message fades in beneath the field. Nothing shakes and nothing shifts.", G(s_inputerr())),
  ("select", "Select open", "The list opens from the trigger and the chevron flips.", G(s_select())),
 ]),
 ("Floating layers", [
  ("menu", "Menu open and close", "A menu grows from its trigger and returns to it, a little faster.", G(s_menu())),
  ("palette", "Launcher search", "The launcher fades in. Results fade out and close up as you type.", G(s_palette())),
  ("tooltip", "Tooltip delay", "The first tooltip waits half a second. The next one shows at once.", G(s_tooltip())),
  ("context", "Context menu", "A context menu opens from the pointer position.", G(s_context())),
 ]),
 ("Dialogs and sheets", [
  ("modal", "Modal and scrim", "The scrim fades while the dialog rises a few pixels into place.", G(s_modal())),
  ("confirm", "Confirm a destructive action", "Red appears only on the confirm button. The item leaves right after.", G(s_confirm())),
  ("sheet", "Phone bottom sheet", "The sheet slides up and follows your finger down. Drag it to try.", G(s_sheet(), cls="ph")),
  example("sidepanel"),
  example("sidetabs"),
  example("termdrawer"),
  ("settings", "Settings navigation", "The highlight slides; the pane fades in a little late.", G(s_settings())),
 ]),
 ("Feedback", [
  ("toast", "Toasts", "Toasts arrive from below, stack upward, and leave when undone or after a pause.", G(s_toast())),
  ("banner", "Banner", "A banner appears in a reserved slot, so nothing below it moves. " + status("Planned","planned") + " After the first beta. " + "Until then the banner appears in place.", G(s_banner())),
  ("spinner", "Spinner", "A spinner appears only if the wait passes 400ms.", G(s_spinner())),
  ("skeleton", "Skeleton to content", "Fast loads skip the skeleton. Slow ones cross-fade to content.", G(s_skeleton())),
  ("progress", "Progress bar", "The fill grows from the left. Blue while running, green when done.", G(s_progress())),
  ("syncline", "Sync line", "Synced, Syncing, Offline and Couldn’t sync cross-fade in place.", G(s_syncline())),
  ("status", "Status labels", "A label changes word and tint together. Amber means you must act; red means failed.", G(s_status())),
 ]),
 ("Lists and content", [
  ("checkoff", "Task check-off", "Tick, strike, fade, all in place: a finished task stays where it is, struck through and quiet. Undo brings it back.", G(s_checkoff())),
  ("additem", "Add an item", "The new row arrives at the top and the rest make room.", G(s_additem())),
  ("delete", "Delete with collapse", "The row fades and the list closes up at once.", G(s_delete())),
  ("reorder", "Drag reorder", "The lifted row follows the pointer; neighbours step aside.", G(s_reorder())),
  ("board", "Board card between lanes", "The card lifts, crosses to the next lane and settles. Cards make room.", G(s_board())),
  ("calcreate", "Calendar drag and resize", "Drag to make an event, then pull its edge to resize it.", G(s_calcreate())),
  ("calview", "Month and week views", "The segment thumb slides and the view cross-fades.", G(s_calview())),
  ("notelist", "Note list to editor", "Selecting a note swaps the editor with a quick fade.", G(s_notelist())),
  ("search", "Search filtering", "Rows that do not match fade out and the rest move up.", G(s_search())),
 ]),
 ("Chat and agent", [
  example("send"),
  example("stream"),
  example("steps"),
  example("approval"),
  example("question"),
  example("plan"),
  example("subagents"),
  example("composer"),
  example("threadswitch"),
  example("toolcalls"),
  example("hunk"),
  example("review"),
 ]),
 ("App specifics", [
  ("slash", "Notes slash menu", "Type a slash and a menu opens at the caret. Keep typing to narrow it.", G(s_slash())),
  ("linkchip", "Link chip insert", "A pasted link turns into a chip in the same spot.", G(s_linkchip())),
  ("saveind", "Save indicator", "Saved, Saving and Saved again swap in the header.", G(s_saveind())),
  ("flip", "Study card flip", "A quick 2D swap between question and answer, with no rotation.", G(s_flip())),
  ("habit", "Habit check", "A day fills in and the streak count changes.", G(s_habit())),
  ("scrub", "Timeline scrub", "The playhead follows your pointer exactly. Drag it to try.", G(s_scrub())),
  ("clip", "Clip select and trim", "Selecting shows handles; trimming shortens the clip body.", G(s_clip())),
  ("exportq", "Export queue", "Each export fills in turn, then reads Done.", G(s_exportq())),
  ("feedprev", "Feed preview update", "The preview follows your edits after a short pause.", G(s_feedprev())),
  ("booking", "Booking slot pick", "Pick a time and a summary slides up with Confirm.", G(s_booking())),
  ("signin", "Approve a sign-in", "Approve, wait, then the card settles into a confirmation.", G(s_signin())),
  ("consent", "Consent allow", "Toggle what the app may do, then allow it.", G(s_consent())),
  ("update", "Launcher update progress", "Update becomes a progress bar, then Restart.", G(s_update())),
 ]),
 ("Navigation", [
  ("sidenav", "Sidebar select", "One highlight slides between items.", G(s_sidenav())),
  ("pagechange", "Page change", "The old page leaves quickly and the new one arrives just before.", G(s_pagechange())),
  ("pushpop", "Phone push and pop", "A pushed screen slides over the list and slides back out.", G(s_pushpop(), cls="ph")),
  ("tabbar", "Tab bar switch", "An indicator slides along the tab bar and the screen fades.", G(s_tabbar(), cls="ph")),
  ("collapse", "Sidebar to drawer", "At narrow widths the sidebar becomes a drawer.", G(s_collapse())),
 ]),
 ("Theme and reduced motion", [
  ("themes", "Theme switch", "Light, Dark and Dim change colour in 150ms. Nothing moves.", G(s_themes())),
  ("reduced", "Reduced motion", "With the system setting on, movement becomes a short fade or nothing. Each pair shows full motion beside the fallback.", s_reduced()),
 ]),
]

LEDE = ("Live, replayable motion specs for every component and transition across the Orbyn apps. Everything uses one small token set, animates only transform, opacity and colour, and has a reduced-motion fallback.")
NOTE = ("Everything here is sample content: notes, tasks, files, people, codes and times are made up. The pointer in some demos is illustrative, scripted demos are shortened to play in a few seconds, "
        "and real hover, focus, click and drag also work where a demo offers them. Demos are drawn at up to 560px wide; phones are 320 by 600.")

html_ = page("Orbyn Motion Designs", LEDE, groups, NOTE, extra_css=CSS)
CTL = ('<div class="mctl" role="group" aria-label="Motion controls"><button type="button" id="mslow" aria-pressed="false">Slow ×4</button>'
       '<button type="button" id="mrm" aria-pressed="false">Reduced motion</button><button type="button" id="mall">Replay visible</button></div>')
EXTRA = CTL + "\n<script>\n" + MJS + "\n</script>\n"
if "</body>" in html_:
    html_ = html_.replace("</body>", EXTRA + "</body>")
else:  # the kit output may arrive without a closing body tag
    html_ += "\n" + EXTRA
assert MJS.isascii() and CSS.isascii()
html_ = html_.encode("ascii", "xmlcharrefreplace").decode("ascii")  # safe whatever charset the host serves
open(OUT, "w").write(html_)
print("ok", len(html_), "bytes", sum(len(g[1]) for g in groups), "sections")
