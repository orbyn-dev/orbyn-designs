"""orbyn.dev extras: general 404, full phone pricing, phone menu open, tablet width."""
from kit import *

PLANS = [("Free","$0","","Every app, on one device"),
         ("Plus","$4","/ month","Sync Planner and Notes on all your devices, with Advanced protection"),
         ("Pro","$12","/ month","Plus, with Engineering remote access and memory sync, and Studio storage and share links"),
         ("Family","$7","/ month","Plus for up to 6 people, with shared family lists and calendar")]

def snav_ph(menu_open=False):
    icon = ic("x") if menu_open else ic("list")
    lab = "Close menu" if menu_open else "Menu"
    return f'<div class="snav" style="padding:0 6px;height:48px"><b><span class="logo"></span>Orbyn</b><div class="end"><span class="icb" aria-label="{lab}" aria-expanded="{str(menu_open).lower()}">{icon}</span></div></div>'

def ph(inner, menu_open=False, cls=""):
    return phone(None, None, f'<div class="site2" style="background:transparent;position:relative">{snav_ph(menu_open)}{inner}</div>', cls=cls)

def notfound_general(site):
    return site("orbyn.dev/notes/whatever", f'''<div class="public" style="background:transparent"><span class="t3 mono">404</span><h4 style="font-size:26px">This page doesn’t exist</h4><p>The link may be wrong, or the page may have moved.</p><div style="display:flex;gap:8px">{btn("See the apps")}{ghost("Go home")}</div></div>''')

def pricing_phone(status, yearly=False):
    plans = PLANS if not yearly else [(n, {"$4":"$36","$12":"$108","$7":"$60"}.get(p, p), ("/ year" if u else u), d) for n, p, u, d in PLANS]
    seg = '<span class="segx" style="align-self:flex-start"><span%s>Monthly</span><span%s>Yearly</span></span>' % (('', ' class="on"') if yearly else (' class="on"', ''))
    cards = "".join(f'<div class="price{" on" if n=="Plus" else ""}" style="padding:12px 14px;gap:4px"><div style="display:flex;align-items:baseline;gap:8px"><h6>{n}</h6><span class="amt" style="font-size:18px;margin-left:auto">{p}<small>{u}</small></span></div><span class="t3" style="font-size:12px;line-height:1.45">{d}</span></div>' for n,p,u,d in plans)
    return ph(f'''<div style="padding:8px 6px;display:flex;flex-direction:column;gap:8px"><div style="display:flex;gap:8px;align-items:center"><b style="font-weight:500;font-size:22px;color:var(--t1)">Pricing</b>{status("Planned","planned")}</div><span class="t3" style="font-size:12.5px">Nothing is for sale yet. These are the plans we intend to launch with.</span>{seg}{cards}<div style="display:flex;gap:8px;align-items:center;font-size:12px" class="t3">{ic("users")}Teams {status("Planned","planned")}</div><span class="t3" style="font-size:12px;margin-top:-4px">$5, or $18 with Engineering, per person a month</span><span class="t4" style="font-size:11.5px">Planned prices in US dollars. They may change before launch.</span></div>''', cls="tallph")

def menu_phone(status, under):
    items = "".join(f'<div class="mrow{" on" if on else ""}"><span>{l}</span>{ic("right")}</div>' for l,on in [("Apps",False),("Pricing",False),("Security",False)])
    return ph(f'''<div style="position:relative;flex:1">{under}<div class="mscrim"></div><div class="msheet" role="dialog" aria-label="Menu">{items}<div class="mrow" style="border:0;color:var(--t3);font-size:12.5px;justify-content:flex-start;gap:8px">{status("Building","info")}Nothing is out yet</div></div></div>''', menu_open=True)

def tablet(site, home_inner, app_inner):
    a = site("orbyn.dev", home_inner, h=1180).replace('class="app ', 'class="app tab ', 1)
    b = site("orbyn.dev/planner", app_inner, "Apps", h=980).replace('class="app ', 'class="app tab ', 1)
    return a, b

CSS = """
.mscrim{position:absolute;inset:0;background:var(--th-overlay,rgba(0,0,0,.3));opacity:.5}
.msheet{position:absolute;left:0;right:0;top:0;background:var(--main);border-radius:0 0 16px 16px;padding:4px 12px 8px;box-shadow:0 12px 30px rgba(0,0,0,.14);display:flex;flex-direction:column}
.mrow{display:flex;align-items:center;justify-content:space-between;height:52px;border-bottom:1px solid var(--line);font-size:16px;color:var(--t1)}
.app.tab{width:820px!important}
.app.tab .cards[style*="repeat(4"]{grid-template-columns:repeat(2,minmax(0,1fr))!important}
.app.tab .prin{grid-template-columns:repeat(2,minmax(0,1fr))}
.app.tab .apphero{grid-template-columns:minmax(0,1fr)!important}
.app.tab .cards[style*="repeat(3"]{grid-template-columns:repeat(2,minmax(0,1fr))!important}
.app.tab .hero h4{font-size:36px}
"""

# ---- Theme switch (System, Light, Dark, Dim) ----
THEMES = [("System", "laptop", "Follows this device"), ("Light", "sun", ""), ("Dark", "moon", ""), ("Dim", "moon", "Softer dark")]
TICON = {"System": "laptop", "Light": "sun", "Dark": "moon", "Dim": "moon"}

def theme_button(sel="System", open_=False):
    return (f'<span class="icb thbtn{" on" if open_ else ""}" role="button" aria-haspopup="menu" aria-expanded="{str(open_).lower()}" '
            f'aria-label="Theme: {sel}">{ic(TICON[sel])}</span>')

def theme_menu(sel="System", style=""):
    rows = "".join(
        f'<div class="mi{" on" if n == sel else ""}" role="menuitemradio" aria-checked="{str(n == sel).lower()}">{ic(i)}<span style="flex:1">{n}</span>'
        f'{("<small class=t4 style=font-size:11px>" + d + "</small>") if d else ""}<span style="width:14px;display:inline-grid">{ic("check2") if n == sel else ""}</span></div>'
        for n, i, d in THEMES)
    return f'<div class="menu thmenu" role="menu" aria-label="Theme" style="{style}"><div class="mh2">Theme</div>{rows}</div>'

def theme_seg(sel="System"):
    return '<span class="segx thseg" role="radiogroup" aria-label="Theme">' + "".join(
        f'<span role="radio" aria-checked="{str(n == sel).lower()}" class="{"on" if n == sel else ""}">{n}</span>' for n, _, _ in THEMES) + '</span>'

def menu_phone_theme(status, under, sel="System"):
    items = "".join(f'<div class="mrow"><span>{l}</span>{ic("right")}</div>' for l in ["Apps", "Pricing", "Security"])
    theme = f'<div class="mrow" style="height:auto;padding:12px 0;flex-direction:column;align-items:stretch;gap:8px"><span style="font-size:13px;color:var(--t3)">Theme</span>{theme_seg(sel)}</div>'
    return ph(f'''<div style="position:relative;flex:1">{under}<div class="mscrim"></div><div class="msheet" role="dialog" aria-label="Menu">{items}{theme}<div class="mrow" style="border:0;color:var(--t3);font-size:12.5px;justify-content:flex-start;gap:8px">{status("Building","info")}Nothing is out yet</div></div></div>''', menu_open=True)

THEME_CSS = """
.site2{position:relative}
.thbtn{width:32px;height:32px;border-radius:9px;color:var(--t2);cursor:default}
.thbtn.on{background:var(--sel);color:var(--t1)}
.thmenu{position:absolute;width:220px;z-index:8}
.thmenu .mi .ic{flex:none}
.thseg{display:flex}.thseg span{flex:1;justify-content:center;height:32px;font-size:12.5px}
.thpanel{display:flex;gap:18px;align-items:flex-start;flex-wrap:wrap;padding:6px 0}
.thcap{font-size:11.5px;color:var(--t3);margin-top:6px;font-family:var(--mono)}
.thnav{display:flex;align-items:center;gap:8px;padding:10px 14px;background:var(--bg);border-radius:12px}
"""
