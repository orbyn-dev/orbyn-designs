from kit import *
import site_security as SEC
import site_more as MORE
import site_previews as PV
CHK = ic("check2")

APPS = {
 "pl": dict(icon="calcheck", name="Orbyn Planner", line="Everyday", one="Tasks, lists, projects and calendar. Offline and encrypted end to end.", st=("Building","info"), plat="Web · Mac · Windows · iPhone · Android", plan="Free on one device, Plus to sync", slug="planner"),
 "no": dict(icon="note", name="Orbyn Notes", line="Everyday", one="Encrypted notes and pages that link to your tasks and events.", st=("Building","info"), plat="Web · Mac · Windows · iPhone · Android", plan="Free on one device, Plus to sync", slug="notes"),
 "st": dict(icon="film", name="Orbyn Studio", line="Makers", one="Films, lyric videos, demos and social posts, made from code with your own agent.", st=("Building","info"), plat="Mac · Windows", plan="Free locally, Pro for storage and sharing", slug="studio"),
 "en": dict(icon="term", name="Orbyn Engineering", line="Builders", one="A workspace for coding agents, with memory, review and the skills library built in.", st=("Building","info"), plat="Mac · Windows · Linux · Web", plan="Free locally, Pro for remote access and sync", slug="engineering"),
}
PRIN = [("lock","Private by design","Encrypted on your device before upload. Advanced protection on every paid plan."),
        ("cloudoff","Local first","Works offline. Your device keeps everything, and you can export at any time."),
        ("user","One account","Sign in once. Every app joins the same subscription."),
        ("agent","Agent ready","A CLI and an MCP server per app, behind grants you control and can audit.")]

def appi(k, sm=False):
    return f'<span class="appi{" sm" if sm else ""} ap-{k}" aria-hidden="true">{ic(APPS[k]["icon"])}</span>'

def snav(active=""):
    links = "".join(f'<span style="{"color:var(--t1)" if l==active else ""}">{l}</span>' for l in ["Apps","Pricing","Security"])
    return f'<div class="snav"><b><span class="logo"></span>Orbyn</b>{links}<div class="end">{status("Building","info")}{MORE.theme_button()}</div></div>'

def shot(k):
    # the real screen from the app's design, as a lazy preview iframe
    return PV.pv(PV.APPKEYS[k]["hero"])

def acard(k, with_shot=True):
    a = APPS[k]
    return f'''<div class="acard">{shot(k) if with_shot else ""}<h6>{appi(k, True)}{a["name"]}<span style="margin-left:auto">{status(*a["st"])}</span></h6><p>{a["one"]}</p><div class="plat">{ic("laptop")}{a["plat"]}</div></div>'''

def prin_row():
    return '<div class="prin">' + "".join(f'<div><b>{ic(i)}{t}</b><span>{d}</span></div>' for i,t,d in PRIN) + '</div>'

import json as _json, os as _os
_hp = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "heights.json")
HT = _json.load(open(_hp)) if _os.path.exists(_hp) else {}
def _h(k): return HT.get(k, 9000)
HOME_H, SEC_H = _h("home"), _h("security")
TAB_HOME_H, TAB_APP_H = _h("tab_home"), _h("tab_app")

def site(url, inner, active="", h=700):
    return win("", f'<div class="site2">{snav(active)}{inner}</div>', url=url, style=f"height:{h}px")

home = site("orbyn.dev", f'''<div class="hero"><span class="t3" style="font-size:12.5px">One account · four apps</span><h4>Private apps that work offline and that agents can work in safely.</h4><p>Orbyn is a family of local-first apps that sync end to end under one account. Plan your week, keep your notes, make films and build software.</p><div style="display:flex;gap:8px">{btn("See the apps", kind="btn lg")}{ghost("How we protect your data", kind="ghost lg")}</div><span class="t4" style="font-size:12px">Nothing is out yet. Every app is still being built.</span></div>
{PV.hero()}<p class="pvnote" style="padding-top:8px">A Planner task with the Notes note it links to, beside small Studio and Engineering screens. Early designs; they may change.</p>
<div style="height:22px"></div><div class="cards" style="grid-template-columns:repeat(4,minmax(0,1fr))">{"".join(acard(k) for k in APPS)}</div>
<div style="height:30px"></div><div class="pvblk">{PV.heading("A look at each app", "Early designs. Nothing is out yet.")}</div><div style="height:12px"></div>
<div style="display:flex;flex-direction:column;gap:26px">{"".join(PV.strip(k, dict(icon=appi(k, True), name=APPS[k]["name"], status=status(*APPS[k]["st"]))) for k in APPS)}</div>
<div style="height:34px"></div>{prin_row()}''', h=HOME_H)

catalog = site("orbyn.dev/apps", f'''<div class="hero" style="padding-bottom:14px"><h4 style="font-size:32px">Apps</h4><p>Four apps on one account. We list only what works today and mark the rest honestly.</p>
<div style="display:flex;gap:6px"><span class="pill on">All</span><span class="pill">Everyday</span><span class="pill">Makers</span><span class="pill">Builders</span></div></div>
<div class="cards" style="grid-template-columns:repeat(2,minmax(0,1fr))">{"".join(acard(k) for k in APPS)}</div>
<div style="padding:16px 40px;display:flex;gap:16px;flex-wrap:wrap;align-items:center" class="t3">{status("Building","info")}Being built, not out yet{status("Planned","planned")}On the roadmap, not started</div>''', "Apps", h=_h("catalog"))

def apppage(k):
    a = APPS[k]
    feats = {
     "pl": [("Today","Events and tasks for the day, in order."),("Calendar","Week, day, agenda and month, with your other calendars."),("Projects","Boards and lists for anything from a trip to a launch."),("Booking","Pages that read only your busy times. Planned.")],
     "no": [("Notes and pages","A plain, fast editor that works offline."),("Links to tasks","A task links to a note, and a note to an event."),("Study","Flashcards from your notes, reviewed on a schedule."),("Clip and Journal","Save pages to read later; keep a private daily page.")],
     "st": [("Lyric videos","From a prompt and an audio file to a finished video."),("Motion films and demos","Made from code, rendered on your computer."),("Social posts","Written in your voice and previewed in a feed. You publish."),("Your own agent","Uses your Claude or Codex. We never resell models.")],
     "en": [("Threads and review","Agents work in worktrees; a review gate checks each change."),("Memory","One memory for Claude, Codex and other agents, synced."),("Skills library","39 skills and the harness, built in."),("Diagrams, audit and inspect","From the code: diagrams, a security review, binaries.")],
    }[k]
    fhtml = '<div class="cards" style="grid-template-columns:repeat(4,minmax(0,1fr))">' + "".join(f'<div class="acard" style="background:var(--raise)"><h6 style="font-size:13.5px">{t}</h6><p>{d}</p></div>' for t,d in feats) + '</div>'
    others = '<div class="cards" style="grid-template-columns:repeat(3,minmax(0,1fr))">' + "".join(f'<div class="acard" style="padding:12px"><h6 style="font-size:13px">{appi(o, True)}{APPS[o]["name"]}<span style="margin-left:auto">{status(*APPS[o]["st"])}</span></h6></div>' for o in APPS if o != k) + '</div>'
    cta = '<span class="t2" style="font-size:13px">Being built. There is nothing to install yet.</span>'
    return site(f"orbyn.dev/{a['slug']}", f'''<div class="pvhdr">
<div style="display:flex;flex-direction:column;gap:12px"><span style="display:flex;gap:8px;align-items:center">{appi(k)}{status(*a["st"])}<span class="t3" style="font-size:12px">{a["line"]}</span></span><h4 style="margin:0;font-size:36px;font-weight:500;letter-spacing:-.03em;color:var(--t1)">{a["name"]}</h4><p class="t3" style="margin:0;font-size:15px">{a["one"]}</p><div style="display:flex;gap:8px;align-items:center">{cta}</div><span class="t3" style="font-size:12px">Planned plan: {a["plan"]}</span><span class="t4" style="font-size:12px">Planned for {a["plat"]}</span></div>
<div>{PV.pv(PV.APPKEYS[k]["hero"], eager=False, style="filter:drop-shadow(0 14px 26px rgba(0,0,0,.16))")}</div></div>
{fhtml}<div style="height:26px"></div>
<div class="pvblk">{PV.heading("See it work", "Real screens from the design, played as a short walkthrough.")}{PV.walk(k)}</div>
<div style="height:28px"></div>
<div class="pvblk">{PV.heading("Key screens", "Early designs. They may change.")}{PV.gallery(k)}</div>
<div style="height:28px"></div>{prin_row()}<div style="padding:22px 40px 6px" class="t3">The rest of the family</div>{others}''', "Apps", h=_h("app_"+k))

pricing = site("orbyn.dev/pricing", f'''<div class="hero" style="padding-bottom:16px;align-items:center;text-align:center;margin:0 auto"><span style="display:flex;gap:8px;justify-content:center">{status("Planned","planned")}</span><h4 style="font-size:32px">One plan for every app</h4><p>Nothing is for sale yet. These are the plans we intend to launch with: every app free on one device, and one subscription to sync.</p><span class="segx"><span class="on">Monthly</span><span>Yearly</span></span></div>
<div class="cards" style="grid-template-columns:repeat(4,minmax(0,1fr))">{"".join(f'<div class="price{" on" if on else ""}"><h6>{n}</h6><div class="amt">{p}<small>{u}</small></div><span class="t3" style="font-size:12px">{d}</span><ul>{"".join(f"<li>{CHK}{x}</li>" for x in li)}</ul><div style="margin-top:auto">{b}</div></div>' for n,p,u,d,li,b,on in [
 ("Free","$0","","For one device",["Every app, on one device","Engineering and Studio run locally","Export any time"],"",False),
 ("Plus","$4","/ month","For your own devices",["Sync Planner and Notes everywhere","Advanced protection","Web access"],"",True),
 ("Pro","$12","/ month","For makers and builders",["Everything in Plus","Engineering remote access and memory sync","Studio storage and share links"],"",False),
 ("Family","$7","/ month","For up to 6 people",["Plus for everyone","Shared family lists and calendar","Each person’s own data stays private"],"",False)])}</div>
<div style="padding:16px 40px;display:flex;gap:10px;align-items:center" class="t3">{ic("users")}Teams {status("Planned","planned")}<span>$5, or $18 with Engineering, per person a month</span><span style="margin-left:auto">Planned prices in US dollars. They may change before launch.</span></div>''', "Pricing")

download = site("orbyn.dev/download", f'''<div class="hero" style="padding-bottom:16px"><h4 style="font-size:32px">Nothing to download yet</h4><p>Every Orbyn app is still being built. When one is ready, its download appears here, together with the launcher that installs, updates and signs in the rest.</p></div>
<div class="cards" style="grid-template-columns:repeat(4,minmax(0,1fr))">{"".join(f'<div class="acard" style="padding:12px"><h6 style="font-size:13px">{appi(k, True)}{APPS[k]["name"]}</h6><span class="t3" style="font-size:12px">Planned for {APPS[k]["plat"]}</span><div>{status(*APPS[k]["st"])}</div></div>' for k in APPS)}</div>
<div style="padding:18px 40px" class="t3">Phone and web versions are planned for Planner and Notes.</div>''')


_sec_pv = (f'<div class="sec-sec"><h5>What it looks like in your account</h5><p>Your protection level lives in your Orbyn account, and you can change it there. Early designs; they may change.</p>'
    f'<div class="pvgrid g2">{PV.fig("account-protection", "Protection level: Standard or Advanced, and what each app encrypts.", "Protection")}{PV.fig("account-advanced-flow", "Turning on Advanced: save your recovery key first.", "Advanced, step 2 of 3")}</div></div>')
_sec_marker = '<div class="sec-sec"><h5>Recovery key and recovery contacts'
def _sec_body(phone=False):
    b = SEC.body(phone=phone)
    assert _sec_marker in b
    pv = _sec_pv if not phone else '<div class="sec-sec"><h5>What it looks like in your account</h5><p>Early design; it may change.</p>' + PV.fig("account-protection", "Protection level: Standard or Advanced.", "Protection") + "</div>"
    return b.replace(_sec_marker, pv + _sec_marker, 1)
security = site("orbyn.dev/security", _sec_body(), "Security", h=SEC_H)

YEARLY = [("$4<small>/ month</small>","$36<small>/ year</small>"),("$12<small>/ month</small>","$108<small>/ year</small>"),("$7<small>/ month</small>","$60<small>/ year</small>")]
def to_yearly(h):
    h = h.replace('<span class="segx"><span class="on">Monthly</span><span>Yearly</span></span>', '<span class="segx"><span>Monthly</span><span class="on">Yearly</span></span>')
    for a, b in YEARLY:
        assert a in h, a
        h = h.replace(a, b)
    return h
pricing_yearly = to_yearly(pricing)

# theme switch screens
_th_open = site("orbyn.dev", f'''<div class="hero"><span class="t3" style="font-size:12.5px">One account · four apps</span><h4>Private apps that work offline and that agents can work in safely.</h4></div>{MORE.theme_menu("System", "top:50px;right:28px")}''').replace('aria-expanded="false" aria-label="Theme: System"', 'aria-expanded="true" aria-label="Theme: System"').replace('class="icb thbtn"', 'class="icb thbtn on"', 1)
_states = '<div class="thpanel">' + "".join(f'<div><div class="thnav"><b style="font-weight:500;color:var(--t1);font-size:13px">Orbyn</b><span style="flex:1"></span>{MORE.theme_button(t)}</div><div style="position:relative;height:214px">{MORE.theme_menu(t, "top:6px;left:0")}</div><div class="thcap">{t} selected · button shows {MORE.TICON[t]}</div></div>' for t in ["System","Light","Dark","Dim"]) + '</div>'
theme_states = bare(_states)
theme_tab = home.replace('class="app ', 'class="app tab ', 1).replace(f'height:{HOME_H}px', 'height:520px', 1)
theme_phones = phones(MORE.menu_phone_theme(status, '<div class="hero" style="padding:16px 6px"><h4 style="font-size:28px">Private apps that work offline.</h4></div>', "System"), MORE.menu_phone_theme(status, '<div class="hero" style="padding:16px 6px"><h4 style="font-size:28px">Private apps that work offline.</h4></div>', "Dim"))

notfound = site("orbyn.dev/booking", f'''<div class="public" style="background:transparent"><span class="t3 mono">404</span><h4 style="font-size:26px">This page doesn’t exist</h4><p>Booking lives inside Orbyn Planner. It’s planned, not built yet.</p><div style="display:flex;gap:8px">{btn("See all apps")}{ghost("Go home")}</div></div>''')

def ph_site(title, inner):
    return phone(None, None, f'<div class="site2" style="background:transparent"><div class="snav" style="padding:0 6px;height:48px"><b><span class="logo"></span>Orbyn</b><div class="end"><span class="icb" aria-label="Menu">{ic("list")}</span></div></div>{inner}</div>')

notfound_any = MORE.notfound_general(site)
tab_home = home.replace('class="app ', 'class="app tab ', 1).replace(f'height:{HOME_H}px', f'height:{TAB_HOME_H}px', 1)
tab_app = apppage("pl").replace('class="app ', 'class="app tab ', 1).replace(f'height:{_h("app_pl")}px', f'height:{TAB_APP_H}px', 1)
mob_more = phones(MORE.pricing_phone(status), MORE.pricing_phone(status, yearly=True), MORE.menu_phone(status, '<div class="hero" style="padding:16px 6px"><h4 style="font-size:28px">Private apps that work offline and that agents can work in safely.</h4></div>'))

def footer_html(phone_=False):
    links = "".join(f'<span class="flink">{l}</span>' for l in ["Apps", "Pricing", "Security", "Privacy", "Terms"])
    gh = f'<span class="flink">{ic("git")}Source on GitHub</span>'
    if phone_:
        return (f'<div class="sfoot ph"><b class="fbrand"><span class="logo"></span>Orbyn</b><span class="t3">Private apps that work offline.</span>'
                f'<div class="fcol">{links}{gh}</div><div class="frow">{status("Building","info")}<span class="t4">© 2026 Anh Dang</span></div></div>')
    return (f'<div class="sfoot"><div style="display:flex;flex-direction:column;gap:6px"><b class="fbrand"><span class="logo"></span>Orbyn</b><span class="t3">Private apps that work offline.</span></div>'
            f'<div class="frow">{links}{gh}</div><div class="frow" style="margin-left:auto">{status("Building","info")}<span class="t4">© 2026 Anh Dang</span></div></div>')

FOOT_CSS = """
.sfoot{display:flex;align-items:flex-start;gap:40px;padding:28px 40px;border-top:1px solid var(--line);margin-top:28px;font-size:13px}
.sfoot.ph{flex-direction:column;gap:14px;padding:22px 6px;margin-top:20px}
.fbrand{display:flex;align-items:center;gap:8px;font-weight:500;color:var(--t1)}
.frow{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.fcol{display:flex;flex-direction:column;gap:12px}
.flink{display:inline-flex;gap:6px;align-items:center;color:var(--t2)}
"""
foot_desk = site("orbyn.dev", f'''<div style="height:24px"></div>{prin_row()}{footer_html()}''', h=360)
foot_phone = phones(phone(None, None, f'<div class="site2" style="background:transparent"><div style="padding:16px 6px;display:flex;flex-direction:column;gap:14px">' + "".join(f'<div style="display:flex;flex-direction:column;gap:4px"><b style="font-weight:500;color:var(--t1);display:flex;gap:8px;align-items:center">{ic(i)}{t}</b><span class="t3" style="font-size:12.5px">{d}</span></div>' for i,t,d in PRIN) + f'</div>{footer_html(True)}</div>'))

def legal_page(title, url):
    toc = "".join(f'<span class="ltoc{" on" if i==0 else ""}">{i+1}. Section heading</span>' for i in range(6))
    secs = "".join(f'<div class="lsec"><h5>{i+1}. Section heading</h5><span class="skel" style="width:96%"></span><span class="skel" style="width:88%"></span><span class="skel" style="width:62%"></span></div>' for i in range(3))
    body = f'''<div class="lpage"><div class="lhead"><h4>{title}</h4><span class="t3">Last updated: date of the reviewed text</span>
<div class="lsum"><b>In short</b><span class="skel" style="width:92%"></span><span class="skel" style="width:70%"></span></div></div>
<div class="lgrid"><nav class="ltocs" aria-label="On this page">{toc}</nav><div class="lbody">{secs}<div class="lsec"><h5>Contact</h5><span class="t3">Questions about this page: hello@orbyn.dev</span></div></div></div></div>'''
    return site(url, body + footer_html(), h=980)

LEGAL_CSS = """
.lpage{padding:32px 40px 0;display:flex;flex-direction:column;gap:24px;max-width:960px}
.lhead{display:flex;flex-direction:column;gap:8px;max-width:680px}
.lhead h4{margin:0;font-size:32px;font-weight:500;letter-spacing:-.02em;color:var(--t1)}
.lsum{display:flex;flex-direction:column;gap:8px;background:var(--main);border-radius:12px;padding:14px 16px;margin-top:8px}
.lsum b{font-weight:500;color:var(--t1)}
.lgrid{display:grid;grid-template-columns:200px minmax(0,680px);gap:40px}
.ltocs{display:flex;flex-direction:column;gap:2px;position:sticky;top:0;align-self:start;font-size:12.5px}
.ltoc{padding:5px 10px;border-radius:7px;color:var(--t3)}.ltoc.on{background:var(--sel);color:var(--t1)}
.lbody{display:flex;flex-direction:column;gap:22px}
.lsec{display:flex;flex-direction:column;gap:8px}.lsec h5{margin:0;font-size:17px;font-weight:500;color:var(--t1)}
"""
privacy = legal_page("Privacy", "orbyn.dev/privacy")
terms = legal_page("Terms of use", "orbyn.dev/terms")

mob_sec = phones(phone(None, None, f'<div class="site2" style="background:transparent"><div class="snav" style="padding:0 6px;height:48px"><b><span class="logo"></span>Orbyn</b><div class="end"><span class="icb" aria-label="Menu">{ic("list")}</span></div></div>{_sec_body(phone=True)}</div>', cls="tallph"))

def ph_tall(inner):
    return phones(phone(None, None, f'<div class="site2" style="background:transparent"><div class="snav" style="padding:0 6px;height:48px"><b><span class="logo"></span>Orbyn</b><div class="end"><span class="icb" aria-label="Menu">{ic("list")}</span></div></div>{inner}</div>', cls="tallph"))

_ph_strips = "".join(f'<div class="pvstack"><span class="pvsh">{appi(k, True)}<b>{APPS[k]["name"]}</b></span>{PV.fig(PV.APPKEYS[k]["phones"][0][0], PV.APPKEYS[k]["phones"][0][1] + " on a phone. Early design.")}</div>' for k in APPS)
mob_prev = ph_tall(f'<div class="hero" style="padding:14px 6px 8px"><h4 style="font-size:28px">Private apps that work offline and that agents can work in safely.</h4><p style="font-size:14px">A family of local-first apps under one account.</p>{btn("See the apps", kind="btn lg")}<span class="t4" style="font-size:12px">Nothing is out yet. Every app is still being built.</span></div>'
    f'<div class="pvstack">{PV.fig("planner-phone-task", "A task with its linked notes. Early design.")}</div>'
    f'<div style="display:flex;flex-direction:column;gap:10px;padding:6px">{"".join(acard(k, False) for k in APPS)}</div>{_ph_strips}')

def mob_app_page(k):
    a, pk = APPS[k], PV.APPKEYS[k]
    hero_stem = pk["phones"][0][0]
    gal = "".join(PV.fig(s, c, h) for s, h, c in pk["gal"])
    tail = PV.fig("planner-phone-task", "A task with its linked notes.", "Phone") if k == "pl" else ""
    sheet = '<div class="pvopen"><span>Tap a screen to open it full size</span></div>'
    return ph_tall(f'<div class="hero" style="padding:14px 6px 8px;gap:10px"><span style="display:flex;gap:8px;align-items:center">{appi(k)}{status(*a["st"])}</span><h4 style="font-size:28px">{a["name"]}</h4><p style="font-size:14px">{a["one"]}</p></div>'
        f'<div class="pvstack">{PV.fig(hero_stem, pk["phones"][0][1] + " on a phone. Early design.")}{PV.walk(k)}{sheet}{gal}{tail}</div>')

mob_apps = {k: mob_app_page(k) for k in APPS}

_sheet = ph_tall('<div class="pvdimwrap"><div class="pvstack" style="opacity:.35;filter:blur(1px)">' + PV.fig("planner-phone-week", "") + '</div><div class="pvsheet" role="dialog" aria-label="Calendar week, full size"><div class="pvsh2"><span class="pvgrab"></span><b>Calendar week</b><span class="icb" aria-label="Close">' + ic("x") + '</span></div><div class="pvscroll">' + PV.pv("planner-week", style="width:1162px;max-width:none") + '</div><span class="t4" style="font-size:11.5px;padding:6px 10px">Full size. Scroll sideways to see all of it.</span></div></div>')

mob = phones(
 ph_site("home", f'<div class="hero" style="padding:16px 6px"><h4 style="font-size:28px">Private apps that work offline and that agents can work in safely.</h4><p style="font-size:14px">A family of local-first apps under one account.</p>{btn("See the apps", kind="btn lg")}<span class="t4" style="font-size:12px">Nothing is out yet. Every app is still being built.</span></div><div style="display:flex;flex-direction:column;gap:10px;padding:0 6px">{acard("pl", False)}{acard("no", False)}</div>'),
 ph_site("apps", f'<div style="padding:10px 6px;display:flex;flex-direction:column;gap:10px"><b style="font-weight:500;font-size:22px;color:var(--t1)">Apps</b><div style="position:relative;margin-right:-6px"><div style="display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;white-space:nowrap;padding-right:40px"><span class="pill on" style="flex:none">All</span><span class="pill" style="flex:none">Everyday</span><span class="pill" style="flex:none">Makers</span><span class="pill" style="flex:none">Builders</span></div><i style="position:absolute;right:0;top:0;bottom:0;width:36px;pointer-events:none;background:linear-gradient(90deg,transparent,var(--bg))"></i></div>{acard("st", False)}{acard("en", False)}</div>'),
 ph_site("pricing", f'<div style="padding:10px 6px;display:flex;flex-direction:column;gap:10px"><b style="font-weight:500;font-size:22px;color:var(--t1)">Pricing</b><span class="t3" style="font-size:12.5px">Planned. Nothing is for sale yet.</span><div class="price on"><h6>Plus</h6><div class="amt">$4<small>/ month</small></div><span class="t3" style="font-size:12px">Sync Planner and Notes everywhere. Advanced protection.</span></div><div class="price"><h6>Pro</h6><div class="amt">$12<small>/ month</small></div><span class="t3" style="font-size:12px">Engineering remote access and memory sync, Studio storage.</span></div></div>'),
)

groups = [
 ("orbyn.dev", [
  ("home", "Home", "What Orbyn is in one line, the four apps with their status, and the four promises.", home, PV.HERO_NOTE),
  ("apps", "Apps catalog", "orbyn.dev/apps: a card per app with its screen, one line, status and platforms. A legend explains each status.", catalog, PV.LAZY_NOTE),
  ("download", "Download", "Says plainly that nothing can be installed yet, and what will appear here when an app is ready. No waitlist and no dates.", download),
  ("pricing", "Pricing · Monthly", "The planned plans and prices, marked Planned, with no buy buttons. Teams shows as Planned with its per-person price.", pricing),
  ("pricing-yearly", "Pricing · Yearly", "The same plans billed yearly: Plus $36, Pro $108 and Family $60 a year. Teams has no yearly price, so its line is unchanged.", pricing_yearly),
  ("security", "Security", "orbyn.dev/security: how Orbyn protects data, framed as how it is being built. The nav’s Security link and the home button “How we protect your data” open it.", security, PV.LAZY_NOTE),
  ("security-report", "Report a security issue", "Every contact goes to hello@orbyn.dev: the address in mono with Copy address (no mailto link). For problems in the code, a secondary link opens GitHub private vulnerability reporting for orbyn-engine.", bare(SEC.report())),
  ("not-found-any", "Not found", "Any missing path: what happened and two ways on.", notfound_any),
  ("not-found", "Not found: a planned feature", "Says what happened and where the thing actually lives.", notfound),
 ]),
 ("App pages", [
  ("page-planner", "Orbyn Planner", "Every app page has the same layout: name, status, one line, plan, platforms; four features; the four promises; the rest of the family.", apppage("pl"), PV.LAZY_NOTE),
  ("page-notes", "Orbyn Notes", "Every app page shows Building and says there is nothing to install yet. No download or sign-up button.", apppage("no"), PV.LAZY_NOTE),
  ("page-studio", "Orbyn Studio", "Makers line. Says plainly that it uses your own agent.", apppage("st"), PV.LAZY_NOTE),
  ("page-engineering", "Orbyn Engineering", "Builders line, with memory, review and the skills library.", apppage("en"), PV.LAZY_NOTE),
 ]),
 ("Theme switch", [
  ("theme-closed", "Theme switch in the nav", "Desktop: an icon button at the right end of the nav, after the Building label. The icon shows the current choice: a laptop for System, a sun for Light, a moon for Dark and Dim. Its label reads “Theme: System”.", home),
  ("theme-open", "Theme menu open", "Click or Enter opens a menu of System, Light, Dark and Dim with a check on the current one; arrow keys move, Enter picks, Escape closes and returns focus to the button. Choosing applies at once with the 150ms colour change from Motion Designs and closes the menu.", _th_open),
  ("theme-selected", "Each option selected", "The four selected states of the button and menu. System follows the device setting and changes with it; a chosen theme is remembered in this browser and wins over the device.", theme_states),
  ("theme-tablet", "Theme switch at tablet width", "The same button in the same place; the menu opens under it, right-aligned.", theme_tab),
  ("theme-phone", "Theme in the phone menu", "Phone: the menu sheet gets a Theme row with a four-part switch, shown with System and with Dim selected. The sheet stays open after a choice so the change can be seen.", theme_phones),
 ]),
 ("Footer", [
  ("footer", "Footer", "Every orbyn.dev page ends with this footer, after the promises or the rest of the family. Brand line; Apps, Pricing, Security, Privacy, Terms; the source on GitHub (github.com/orbyn-dev); the Building label and © 2026 Anh Dang. Privacy and Terms are hidden until Anh provides lawyer-reviewed text; until then the row ends at Security.", foot_desk),
  ("privacy", "Privacy page template", "Layout only, no legal text: title, last-updated date, an In short summary, a sticky table of contents, numbered sections and a contact line. The page and its footer link stay hidden until lawyer-reviewed text exists.", privacy),
  ("terms", "Terms page template", "The same template as Privacy. Hidden until lawyer-reviewed text exists.", terms),
  ("footer-phone", "Footer on a phone", "The promises in one column, then the footer stacked: brand, links one per row, then Building and the year.", foot_phone),
 ]),
 ("Tablet", [
  ("tablet-home", "Home at tablet width", "Between 640 and 1160px: four-card rows become two columns at 900px and below, and the promises go two by two.", tab_home, PV.LAZY_NOTE),
  ("tablet-app", "App page at tablet width", "The hero stacks its miniature under the text; the family row goes two across.", tab_app, PV.LAZY_NOTE),
 ]),
 ("Phone", [
  ("security-phone", "Security on a phone", "One column: the comparison table becomes labelled pairs per row.", mob_sec, PV.LAZY_NOTE),
  ("phone-previews", "Home with previews on a phone", "One column of single previews: the Planner task with its notes, then each app\u2019s phone screen where it has one.", mob_prev, PV.LAZY_NOTE),
  ("phone-app-planner", "Planner page on a phone", "The phone screen as the hero, the walkthrough at full width, every key screen one per row with its caption, then the task sheet.", mob_apps["pl"], PV.LAZY_NOTE),
  ("phone-app-notes", "Notes page on a phone", "Same order: phone hero, walkthrough, key screens one per row.", mob_apps["no"], PV.LAZY_NOTE),
  ("phone-app-studio", "Studio page on a phone", "Same order: phone hero, walkthrough, key screens one per row.", mob_apps["st"], PV.LAZY_NOTE),
  ("phone-app-engineering", "Engineering page on a phone", "Same order: phone hero, walkthrough, key screens one per row.", mob_apps["en"], PV.LAZY_NOTE),
  ("phone-tap-open", "Tap to open a screen full size", "Tapping a key screen opens a sheet with that desktop screen at its full size. The sheet scrolls sideways so nothing is shrunk past reading.", _sheet, PV.LAZY_NOTE),
  ("phone-more", "Phone pricing and menu", "Full pricing in the desktop order, Monthly and Yearly, with Teams and the footnote; and the menu open: Apps, Pricing and Security, opening and closing with the menu motion.", mob_more),
  ("phone", "Home, apps and pricing on a phone", "Cards stack in one column; the plan you’re most likely to want comes first.", mob),
 ]),
]

_html = (page(
 "orbyn.dev Designs",
 "The public site: home, the apps catalog, download, pricing and one page per app, with the four promises on each. Same tokens and components as the apps. App screens on the site are flat miniatures, not 3D renders.",
 groups,
 "Sample copy. No Orbyn product is out yet: every app shows Building and Teams shows Planned. Nothing on the site can be installed or bought. Windows drawn at 1160 by 700, phones at 390 by 780.", SEC.CSS + MORE.CSS + MORE.THEME_CSS + FOOT_CSS + LEGAL_CSS + PV.CSS))

_seg = '<button type="button" data-v="dim">Dim</button></div></div>'
assert _seg in _html
_html = _html.replace(_seg, _seg + PV.MOTION_SEG, 1)
_html = '<meta charset="utf-8">\n' + _html + PV.JS
open("/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/site.html", "w", encoding="utf-8").write(_html)
print("ok")

# Review-page only: the home window repeats in several sections; keep the first hero eager, the rest lazy.
_p = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/site.html"
_h = open(_p).read()
_i = _h.find('loading="eager"') + len('loading="eager"')
_h = _h[:_i] + _h[_i:].replace('loading="eager"', 'loading="lazy"')
open(_p, "w").write(_h)
