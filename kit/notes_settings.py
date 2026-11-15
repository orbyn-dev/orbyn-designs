"""Orbyn Notes board: Settings, account and sync sections.

Brief: briefs/notes-settings-sync.md. Patches artifacts/notes-designs.html in place,
like the Journal web change: kit/notes.py does not generate these sections yet.
Touches only Settings sections, sync-states and their TOC links. Safe to re-run.
Run:  python kit/notes_settings.py
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kit import ic, btn, ghost, status, tgl, srow, nav  # noqa: E402

BOARD = os.path.join(ROOT, "artifacts", "notes-designs.html")
MARK = "/* notes-settings-sync */"

NS_CSS = MARK + """
.ns-pop{position:absolute;z-index:7;background:var(--main);border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.16),0 0 0 1px var(--line2);padding:6px;display:flex;flex-direction:column;gap:1px;font-size:12.5px}
.app[data-th=dark] .ns-pop,.app[data-th=dim] .ns-pop{box-shadow:0 14px 40px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.ns-pop.static{position:static;width:290px}
.ns-pop .hd{display:flex;flex-direction:column;gap:6px;padding:8px 10px 10px}
.ns-pop .hd small{color:var(--t3);font-size:12px;line-height:1.45}
.ns-pop .div{height:1px;background:var(--line);margin:4px 2px}
.ns-pop .mi .end{margin-left:auto;color:var(--t4);font-size:11.5px}
.ns-pop .acct{display:flex;align-items:center;gap:10px;padding:7px 9px;border-radius:9px;color:var(--t2)}
.ns-pop .acct.on{background:var(--sel);color:var(--t1)}
.ns-pop .acct span{display:flex;flex-direction:column;line-height:1.3;min-width:0}
.ns-pop .acct small{color:var(--t3);font-size:11.5px}
.ns-pop .acct .end{margin-left:auto}
.ns-dev{display:flex;align-items:center;gap:10px;padding:6px 10px;color:var(--t2)}
.ns-dev small{margin-left:auto;color:var(--t4);font-size:11.5px}
.ns-scrim{position:absolute;inset:0;z-index:8;background:rgba(0,0,0,.22);display:grid;place-items:center}
.app[data-th=dark] .ns-scrim,.app[data-th=dim] .ns-scrim{background:rgba(0,0,0,.55)}
.ns-anchor{box-shadow:0 0 0 2px var(--t1);border-radius:999px;display:inline-flex}
.ns-sec{font-size:12px;color:var(--t3);margin:10px 0 2px}
.ns-row{display:grid;align-items:center;gap:12px;min-height:46px;border-top:1px solid var(--line);padding:6px 4px;color:var(--t2)}
.ns-row.h{min-height:26px;border-top:0;color:var(--t3);font-size:11.5px}
.ns-row b{font-weight:400;color:var(--t1)}
.ns-row small{display:block;color:var(--t3);font-size:11.5px}
.ns-lvl{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ns-lvl .choice{flex-direction:column;gap:6px}
.ns-lvl .choice b{font-weight:500;color:var(--t1)}
.ns-lvl .choice small{color:var(--t3);font-size:12px;line-height:1.45}
.ns-key{font-family:var(--mono);font-size:14px;letter-spacing:.06em;color:var(--t1);background:var(--raise);border-radius:10px;padding:14px;display:grid;grid-template-columns:repeat(4,auto);justify-content:space-between;gap:8px}
.ns-col{display:flex;flex-direction:column;gap:14px;align-items:flex-start}
.ns-row2{display:flex;gap:24px;flex-wrap:wrap;align-items:flex-start}
.ns-lst{display:flex;flex-direction:column;padding:4px 18px 20px;gap:1px}
.ns-lst .nav{height:40px}
.phone .ns-list{display:flex;flex-direction:column;background:var(--main);border-radius:14px;overflow:hidden;margin-bottom:14px;flex:none}
.phone .ns-li{display:flex;align-items:center;gap:12px;min-height:46px;padding:0 14px;border-top:1px solid var(--line);color:var(--t1);font-size:14px}
.phone .ns-li:first-child{border-top:0}
.phone .ns-li .end{margin-left:auto;display:flex;align-items:center;gap:6px;color:var(--t3);font-size:13px}
.phone .ns-cap{font-size:12px;color:var(--t3);padding:0 4px 6px}
.phone .ns-sheet{position:absolute;left:0;right:0;bottom:0;z-index:9;background:var(--main);border-radius:22px 22px 0 0;padding:10px 18px 30px;display:flex;flex-direction:column;gap:12px;box-shadow:0 -10px 40px rgba(0,0,0,.18)}
.phone .ns-sheet .grab{width:36px;height:5px;border-radius:3px;background:var(--line2);margin:0 auto 4px}
.phone .ns-sheet h4{margin:0;font-size:18px;font-weight:500;color:var(--t1)}
.phone .ns-sheet p{margin:0;color:var(--t3);font-size:13px;line-height:1.5}
.phone .ns-sheet .btn,.phone .ns-sheet .ghost{height:42px;justify-content:center;border-radius:12px;font-size:14px}
.phone .ns-conf{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:12px;background:var(--raise)}
.phone .ns-conf span{display:flex;flex-direction:column;gap:2px;min-width:0}
.phone .ns-conf b{font-weight:500;font-size:13.5px;color:var(--t1)}
.phone .ns-conf small{color:var(--t3);font-size:12px}
.phone .ns-conf .ghost{margin-left:auto;height:28px;font-size:12px}
.phones>.phone{position:relative}
"""


def av(t, c="#3b82f6", size=24):
    return f'<span class="avatar" style="background:{c};width:{size}px;height:{size}px">{t}</span>'


def ib(icon, label):
    return f'<span class="icb" role="button" aria-label="{label}">{ic(icon)}</span>'


SY = {
    "ok": status("Synced", "ok"), "ing": status("Syncing", "info"), "off": status("Offline · 3 changes waiting", "neutral"),
    "pause": status("Paused", "neutral"), "review": status("Needs review", "warn"), "err": status("Couldn’t sync", "err"),
    "local": status("Local", "neutral"), "limit": status("Local · limit reached", "warn"),
}
TABS = "".join(f'<span class="{"on" if l == "Notes" else ""}">{ic(i, sm=False)}{l}</span>'
               for i, l in [("note", "Notes"), ("sun", "Journal"), ("cards", "Study"), ("clip", "Clips"), ("search", "Search")])
TABBAR = f'<div class="tabbar" style="grid-template-columns:repeat(5,1fr)">{TABS}</div>'


def footer(sync="ok", anchor=False, settings_on=False):
    badge = SY[sync]
    if anchor:
        badge = f'<span class="ns-anchor">{badge}</span>'
    return (f'<div style="display:flex;flex-direction:column;gap:6px"><div style="padding:0 8px" role="button" aria-haspopup="dialog" aria-label="Sync status">{badge}</div>'
            f'{nav("Settings", "gear", on=settings_on)}</div>')


def lib_side(sync="ok", anchor=False, head_open=False):
    hs = ' style="margin-bottom:4px;background:var(--sel);color:var(--t1)"' if head_open else ' style="margin-bottom:4px"'
    head = (f'<div class="nav"{hs} role="button" aria-haspopup="menu" aria-expanded="{str(head_open).lower()}">{av("SA")}<span>Sam</span>{ic("down", style="color:var(--t4)")}'
            f'<span class="n">{ib("plus", "New note")}</span></div>')
    rows = [nav("All notes", "note", on=True, n=48), nav("Journal", "sun"), nav("Study", "cards", n="12 due"), nav("Clips", "clip", n=7),
            '<div class="grp">Tags</div>', nav("trip", sw="#3b82f6", n=6), nav("study", sw="#16a34a", n=14), nav("launch", sw="#f97316", n=9),
            nav("home", sw="#a855f7", n=5), '<div class="grp"></div>', nav("Trash", "trash", n=3)]
    return (f'<aside class="side">{head}<div class="search">{ic("search")}Search notes<kbd>⌘K</kbd></div>{"".join(rows)}'
            f'<div style="margin-top:auto">{footer(sync, anchor)}</div></aside>')


SETN = [("General", "gear"), ("Editor", "edit"), ("Sync and devices", "refresh"), ("Encryption and recovery", "shield"), ("Study", "cards"),
        ("Journal", "sun"), ("Connected apps", "plug"), ("Agents", "term"), ("Data and export", "download")]


def set_side(active):
    items = "".join(nav(n, i, on=(n == active)) for n, i in SETN)
    return f'<aside class="side"><div class="nav" style="color:var(--t1);font-weight:500;margin-bottom:6px">{ic("left")}Settings</div>{items}</aside>'


TB = ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
      f'<span class="tbi" aria-label="Hide sidebar">{ic("sidebar", sm=False)}</span><span class="tbi" aria-label="Back">{ic("left", sm=False)}</span>'
      f'<span class="tbi dim" aria-label="Forward">{ic("right", sm=False)}</span></div>')


def uwin(side, main, overlay="", h=700, side_w=224, w=None):
    st = f"height:{h}px" + (f";width:{w}px" if w else "")
    return (f'<div class="app  uni has-side" style="{st}">{TB}<div class="body" style="grid-template-columns:{side_w}px minmax(0,1fr)">{side}'
            f'<main class="sheet">{main}</main></div>{overlay}</div>')


def setwin(active, content, overlay="", h=560):
    main = f'<div class="ph"><h3>{active}</h3></div><div class="pad" style="padding-top:8px;max-width:760px">{content}</div>'
    return uwin(set_side(active), main, overlay, h=h, side_w=210)


def webwin(url, main, h=620):
    return (f'<div class="app " style="width:760px;height:{h}px"><div class="tb web"><div class="lights"><i></i><i></i><i></i></div>'
            f'<span class="urlb mono" style="max-width:520px;margin:0 auto">{ic("lock")}<span class="mono">{url}</span></span></div>'
            f'<div class="body" style="grid-template-columns:minmax(0,1fr)"><main class="sheet flat"><div class="rel">{main}</div></main></div></div>')


def section(sid, title, desc, stage):
    return f'<section id="{sid}"><h2>{title}</h2><p>{desc}</p><div class="stage">{stage}</div></section>'


NOTE = ('<div class="ws"><div class="ecol" style="min-width:0"><div class="hdr"><span class="hm">' + ic("note") + 'All notes<span class="t4">/</span><span style="color:var(--t1)">Lisbon trip, May</span></span>'
        '<span style="margin-left:auto;display:flex;align-items:center;gap:6px"><span class="status">' + ic("check2") + 'Saved</span>' + ib("more", "Note menu") + '</span></div>'
        '<div class="scroll"><div class="ed"><h4>Lisbon trip, May</h4><div class="meta"><span class="pv"><span class="sw" style="background:#3b82f6"></span>trip</span><span>·</span><span>Edited today, 09:41</span></div>'
        '<p>Three nights in Alfama with Maya. Flights are booked; the rest is below.</p><h5>Before we go</h5>'
        '<div class="todo"><span class="check done"></span><span class="t3">Book flights</span></div><div class="todo"><span class="check"></span><span>Book a hostel in Alfama</span></div>'
        '<div class="todo"><span class="check"></span><span>Download offline maps</span></div><h5>Plan</h5>'
        '<ul><li>Day 1: Alfama, then the viewpoint at Senhora do Monte</li><li>Day 2: Belém by tram, pastéis de nata</li><li>Day 3: LX Factory, then the airport at 17:10</li></ul></div></div></div></div>')

# ---------- Account menu ----------
acct_menu = (f'<div class="ns-pop" role="menu" aria-label="Account" style="left:12px;top:78px;width:290px">'
             f'<div class="acct on">{av("SA")}<span><b style="font-weight:500">Sam</b><small>sam@example.com · Plus</small></span><span class="end">{ic("check2")}</span></div>'
             f'<div class="acct">{av("SW", "#16a34a")}<span>Sam · Work<small>sam@studio.example · Free</small></span><span class="end t4" style="font-size:11.5px">⌃2</span></div>'
             f'<div class="mi">{ic("plus")}Add an account</div><div class="div"></div>'
             f'<div class="hd" style="padding:4px 10px 6px"><small>One account for Notes, Planner, Studio and Engineering. Notes from two accounts never mix.</small></div>'
             f'<div class="mi">{ic("user")}Account and plan<span class="end">orbyn.dev</span></div>'
             f'<div class="mi">{ic("gear")}Settings<span class="end">⌘,</span></div><div class="div"></div>'
             f'<div class="mi">{ic("x")}Sign out of Sam</div></div>')
switching = (f'<div class="app  uni no-side" style="width:560px;height:300px"><div class="tb"><div class="lights"><i></i><i></i><i></i></div><span class="tt"><b>Orbyn Notes</b> · Sam · Work</span></div>'
             f'<div class="body" style="grid-template-columns:minmax(0,1fr)"><main class="sheet flat"><div style="flex:1;display:grid;place-items:center;height:100%">'
             f'<div class="ns-col" style="align-items:center;text-align:center">{av("SW", "#16a34a", 40)}<b style="font-weight:500;color:var(--t1);font-size:15px">Opening Sam · Work</b>'
             f'<span class="t3" style="max-width:340px">Sam’s notes are closed and locked. Only this account’s notes load here.</span><i class="spin"></i></div></div></main></div></div>')
s_account = section("settings-account", "Account menu and switching",
                    "The avatar at the top of the sidebar opens the account menu. Several accounts can be signed in; one is open at a time, and switching closes the other’s notes.",
                    f'<div class="ns-col">{uwin(lib_side(head_open=True), NOTE, acct_menu, h=620)}{switching}</div>')

# ---------- Sync popover ----------
def pop(state, text, devices, actions, style="", static=False):
    devs = "".join(f'<div class="ns-dev">{ic(i)}{n}<small>{w}</small></div>' for i, n, w in devices)
    acts = "".join(f'<div class="mi">{ic(i)}{l}</div>' for i, l in actions)
    cls = "ns-pop static" if static else "ns-pop"
    return (f'<div class="{cls}" role="dialog" aria-label="Sync status" style="{style}"><div class="hd"><span>{SY[state]}</span><small>{text}</small></div>'
            f'{devs}{"<div class=div></div>" if devs else ""}{acts}</div>').replace("<div class=div></div>", '<div class="div"></div>')


DEVS = [("laptop", "This Mac", "now"), ("phone", "Sam’s iPhone", "2 min ago"), ("globe", "Web · Safari", "yesterday")]
review_pop = (f'<div class="ns-pop" role="dialog" aria-label="Sync status" style="left:12px;bottom:84px;width:310px"><div class="hd"><span>{SY["review"]}</span>'
              f'<small>2 notes changed on two devices while one was offline. Both versions are kept until you choose.</small></div>'
              f'<div class="mi">{ic("note")}Lisbon trip, May<span class="end">Mac · iPhone</span></div><div class="mi">{ic("note")}Spring launch checklist<span class="end">Mac · iPhone</span></div>'
              f'<div class="div"></div><div class="mi">{ic("pause")}Pause sync</div><div class="mi">{ic("gear")}Sync settings</div></div>')
small_pops = (pop("ok", "Up to date on 3 devices. Last synced 09:41.", DEVS, [("pause", "Pause sync"), ("gear", "Sync settings")], static=True)
              + pop("pause", "You paused sync at 09:10. Changes stay on this Mac until you resume.", [], [("play", "Resume sync"), ("gear", "Sync settings")], static=True)
              + pop("err", "The server can’t be reached. Your notes are safe on this Mac. Trying again in 2 minutes.", [], [("refresh", "Try again now"), ("gear", "Sync settings")], static=True))
s_pop = section("settings-sync-popover", "Sync status from the sidebar",
                "The badge in the sidebar footer opens a small popover: the state in words, what is waiting, and Pause. A conflict lists the notes; each opens the Edited on two devices view.",
                f'<div class="ns-col">{uwin(lib_side("review", anchor=True), NOTE, review_pop, h=620)}<div class="app sheetonly"><div class="sheetpad"><div class="ns-row2">{small_pops}</div></div></div></div>')

# ---------- Sync and devices (revised) ----------
dev = lambda i, n, w, s, a="": (f'<div class="tr" style="grid-template-columns:minmax(0,1fr) 140px 120px 80px"><span style="color:var(--t1)">{ic(i)}&nbsp; {n}</span>'
                                f'<span class="t3">{w}</span><span>{s}</span><span>{a}</span></div>')
dev_tbl = (f'<div class="tbl" style="margin:6px 0"><div class="tr h" style="grid-template-columns:minmax(0,1fr) 140px 120px 80px"><span>Device</span><span>Last seen</span><span>Status</span><span></span></div>'
           + dev("laptop", "This Mac", "Active now", status("Synced", "ok", False))
           + dev("phone", "Sam’s iPhone", "2 minutes ago", status("Synced", "ok", False), ghost("Remove", kind="ghost sm"))
           + dev("globe", "Web · Safari", "Yesterday", status("Offline", "neutral", False), ghost("Remove", kind="ghost sm")) + '</div>')
s_sync = section("settings-sync", "Settings: Sync and devices",
                 "Devices, Pause, notes waiting for review and the protection level. Protection opens Encryption and recovery.",
                 setwin("Sync and devices",
                        f'<div class="banner warn">{ic("alert", style="color:var(--amber-text)")}<span>2 notes need review. Both versions are kept until you choose.</span><div class="end">{ghost("Review", kind="ghost sm")}</div></div>'
                        + srow("Sync", "Plus · end to end encrypted, 3 devices. Last synced 09:41.", SY["review"] + "&nbsp;" + ghost("Pause sync", "pause"))
                        + dev_tbl
                        + srow("Sync on mobile data", "Phones and tablets only", tgl(False))
                        + srow("Protection", "Standard: you can recover with your email and a trusted device", ghost("Change")), h=600))

# ---------- Free: one device ----------
limit_dlg = (f'<div class="dlg" role="dialog" aria-label="Free works on one device" style="width:440px">'
             f'<h4>Free works on one device</h4><p>Sam’s iPhone tried to sign in at 09:12. Your notes stay on this Mac either way, and you can export them at any time.</p>'
             f'<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b style="font-weight:500;color:var(--t1)">Keep using this Mac</b><br><small class="t3">The iPhone stays signed out of Notes.</small></div></div>'
             f'<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b style="font-weight:500;color:var(--t1)">Use Sam’s iPhone instead</b><br><small class="t3">Notes move to the iPhone, encrypted. This Mac keeps a read-only copy.</small></div></div>'
             f'<div class="choice" style="background:var(--raise);border-color:transparent">{ic("refresh")}<div><b style="font-weight:500;color:var(--t1)">Plus syncs every device</b><br><small class="t3">End to end encrypted, with Advanced protection as an option.</small></div></div>'
             f'<div class="acts">{ghost("Not now")}{ghost("Continue")}{btn("Upgrade to Plus", kind="btn accent")}</div></div>')
limit_main = (f'<div class="ws"><div class="ecol" style="min-width:0"><div style="padding:12px 22px 0"><div class="banner warn">{ic("alert", style="color:var(--amber-text)")}'
              f'<span>Another device tried to use your notes. Free works on one device.</span><div class="end">{ghost("Choose", kind="ghost sm")}</div></div></div>'
              + NOTE.split('<div class="ecol" style="min-width:0">', 1)[1])
ph_limit = (f'<div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div><div class="ttl">Notes</div><div class="sub">Signed in as Sam · Free</div>'
            f'<div class="list pbody2" style="justify-content:center;gap:14px;padding-bottom:40px"><span class="icb fill" style="width:44px;height:44px;border-radius:14px">{ic("laptop", sm=False)}</span>'
            f'<b style="font-weight:500;font-size:18px">Your notes are on This Mac</b><span class="t3" style="font-size:14px;line-height:1.5">Free works on one device. Use this iPhone instead, or get Plus to sync both.</span>'
            f'{btn("Upgrade to Plus", kind="btn accent", style="height:44px;justify-content:center;border-radius:12px")}{ghost("Use this iPhone instead", style="height:44px;justify-content:center;border-radius:12px")}'
            f'<span class="link" style="text-align:center;font-size:13px">Not now</span></div></div>')
s_limit = section("settings-free-limit", "Free: one device",
                  "When a second device signs in on Free, the first keeps working and shows a banner. Both sides offer the same choice: keep this device, move to the other, or get Plus.",
                  f'<div class="ns-col">{uwin(lib_side("limit"), limit_main, '<div class="ns-scrim">' + limit_dlg + '</div>', h=620)}<div class="phones">{ph_limit}</div></div>')

# ---------- Encryption and recovery ----------
enc = setwin("Encryption and recovery",
             f'<div class="banner">{ic("lock")}<span>Notes are encrypted on this device before they upload. Orbyn can’t read them.</span></div>'
             f'<div class="ns-sec">Protection level</div><div class="ns-lvl">'
             f'<div class="choice on"><b>Standard {status("On", "ok", False)}</b><small>Recover with your email and a trusted device. Read-only share links work.</small></div>'
             f'<div class="choice"><b>Advanced {status("Plus", "neutral", False)}</b><small>Only your devices and your recovery key can unlock notes. Share links are off.</small><span style="margin-top:4px">{ghost("Turn on", kind="ghost sm")}</span></div></div>'
             + srow("Recovery key", "Saved 3 Oct. Shown once; Orbyn keeps no copy.", ghost("Make a new key", "key"))
             + srow("Trusted devices", "This Mac, Sam’s iPhone", ghost("Manage"))
             + srow("Lock notes with", "Each note is locked from its own menu", f'<span class="sel">Touch ID{ic("down")}</span>'), h=600)
key_dlg = (f'<div class="dlg" role="dialog" aria-label="Your new recovery key" style="width:440px"><h4>Your new recovery key</h4>'
           f'<p>It unlocks your notes if you lose every device. Orbyn can’t show it again or reset it. The old key stops working now.</p>'
           f'<div class="ns-key"><span>K7QM</span><span>4XT9</span><span>VR2P</span><span>HD8L</span><span>3NWC</span><span>J6FA</span><span>Y5SE</span><span>B2UZ</span></div>'
           f'<div style="display:flex;gap:6px">{ghost("Copy", "copy")}{ghost("Download", "download")}</div>'
           f'<div class="fld"><label>Type the last four characters to confirm</label><div class="inp"><span class="v mono">B2U</span></div></div>'
           f'<div class="acts">{ghost("Cancel")}{btn("I saved it")}</div></div>')
key_win = (f'<div class="app  uni no-side" style="width:620px;height:520px"><div class="tb"><div class="lights"><i></i><i></i><i></i></div><span class="tt"><b>Orbyn Notes</b> · Settings</span></div>'
           f'<div class="body" style="grid-template-columns:minmax(0,1fr)"><main class="sheet flat"></main></div><div class="ns-scrim">{key_dlg}</div></div>')
s_enc = section("settings-protection", "Settings: Encryption and recovery",
                "What Protection › Change opens. Standard or Advanced, the recovery key and trusted devices. Turning on Advanced uses the Orbyn account flow; a new recovery key is shown once.",
                f'<div class="ns-col">{enc}{key_win}</div>')

# ---------- Agents ----------
grant = lambda who, where, scope, used: (f'<div class="ns-row" style="grid-template-columns:minmax(0,1fr) 190px 100px 76px"><span><b>{who}</b><small>{where}</small></span>'
                                         f'<span>{scope}</span><span class="t3">{used}</span><span>{ghost("Revoke", kind="ghost sm")}</span></div>')
agents = setwin("Agents",
                f'<p class="t3" style="margin:0">Agents reach your notes only through a grant you approve. Every read and write is logged.</p>'
                f'<div><div class="ns-row h" style="grid-template-columns:minmax(0,1fr) 190px 100px 76px"><span>Agent</span><span>Can</span><span>Last used</span><span></span></div>'
                + grant("Claude Code", "MCP server · This Mac", "Read and write · trip, launch", "2 min ago")
                + grant("orbyn CLI", "Terminal · This Mac", "Read · all notes", "Yesterday") + '</div>'
                + srow("Activity", "38 reads and 4 writes this week", ghost("Open log"))
                + srow("Install the CLI", '<span class="code">brew install orbyn</span> then <span class="code">orbyn notes login</span>', ghost("Copy", "copy"))
                + srow("Grants in other apps", "Planner, Studio and Engineering, on your Orbyn account", ghost("orbyn.dev")), h=600)
grant_dlg = (f'<div class="dlg" role="dialog" aria-label="Codex wants access" style="width:420px"><h4>Codex wants access to your notes</h4>'
             f'<p>Asked by the MCP server on this Mac at 09:44. It sees only what you allow, and you can revoke it in Settings, Agents.</p><div class="ns-col" style="gap:8px">'
             f'<span class="chk"><span class="check done"></span>Read notes</span><span class="chk"><span class="check"></span>Create and edit notes</span>'
             f'<span class="chk"><span class="check"></span>Delete notes</span></div>'
             f'<div style="display:flex;gap:10px;align-items:center"><span class="t3" style="width:70px">Notes</span><span class="sel">Tag: launch{ic("down")}</span></div>'
             f'<div style="display:flex;gap:10px;align-items:center"><span class="t3" style="width:70px">Expires</span><span class="sel">In 7 days{ic("down")}</span></div>'
             f'<p class="cap">Locked notes and the Journal are never shared with agents.</p>'
             f'<div class="acts">{ghost("Deny")}{btn("Allow")}</div></div>')
s_agents = section("settings-agents", "Settings: Agents",
                   "The CLI and the MCP server act only through grants: what they can do, which notes, until when. The request appears in Notes when an agent asks; revoking takes effect at once.",
                   f'<div class="ns-col">{agents}<div class="app sheetonly" style="width:auto"><div class="sheetpad">{grant_dlg}</div></div></div>')

# ---------- Sync states (revised) ----------
srow_ = lambda s, where, txt, act="": (f'<div class="tr" style="grid-template-columns:230px minmax(0,1fr) 150px"><span>{s}</span><span class="t2">{txt}<br><span class="cap">{where}</span></span><span>{act}</span></div>')
s_states = section("sync-states", "Sync states",
                   "Eight states, each with a word and one next action. Amber means you choose, red means it failed, blue means it is working.",
                   f'<div class="app sheetonly "><div class="sheetpad"><div class="tbl"><div class="tr h" style="grid-template-columns:230px minmax(0,1fr) 150px"><span>Status</span><span>What it means</span><span>Next action</span></div>'
                   + srow_(SY["ok"], "Sidebar footer, Settings", "Up to date on all 3 devices.")
                   + srow_(SY["ing"], "Sidebar footer", "Sending 4 changes. You can keep writing.")
                   + srow_(SY["off"], "Sidebar footer, note header", "Changes are saved on this device and send when you’re back online.", ghost("See changes", kind="ghost sm"))
                   + srow_(SY["pause"], "Sidebar footer, Sync and devices", "You paused sync. Nothing sends or arrives until you resume.", ghost("Resume", kind="ghost sm"))
                   + srow_(SY["review"], "Sidebar footer, banner", "2 notes changed on two devices. Both versions are kept until you choose.", ghost("Review", kind="ghost sm"))
                   + srow_(SY["err"], "Sidebar footer, banner", "The server refused 2 changes because the note was deleted on another device.", ghost("Review", kind="ghost sm"))
                   + srow_(SY["local"], "Free plan", "Notes stay on this device. Sync is part of Plus.", btn("Upgrade to Plus", kind="btn accent sm"))
                   + srow_(SY["limit"], "Free plan, banner", "Another device tried to sign in. This one keeps working.", ghost("Choose", kind="ghost sm"))
                   + '</div><div class="sgrid" style="grid-template-columns:repeat(2,minmax(0,1fr))">'
                   f'<div class="banner err">{ic("alert", style="color:var(--red)")}Couldn’t sync 2 changes. “Old packing list” was deleted on Sam’s iPhone.<div class="end">{ghost("Review", kind="ghost sm")}</div></div>'
                   f'<div class="banner">{ic("cloudoff")}Offline · 3 changes waiting. They send as soon as you’re back online.<div class="end">{ghost("See changes", kind="ghost sm")}</div></div>'
                   f'<div class="banner warn">{ic("alert", style="color:var(--amber-text)")}2 notes need review. Both versions are kept until you choose.<div class="end">{ghost("Review", kind="ghost sm")}</div></div>'
                   f'<div class="banner">{ic("pause")}Sync is paused. Changes stay on this device.<div class="end">{ghost("Resume", kind="ghost sm")}</div></div></div></div></div>')

# ---------- Narrow web ----------
nhdr = lambda title, back=False: (f'<div class="hdr">{ib("sidebar", "Open sidebar") if not back else ""}'
                                  f'{("<span class=\"hm\">" + ic("left") + "Settings</span><span class=\"t4\">/</span>") if back else ""}'
                                  f'<span class="hm" style="color:var(--t1)">{title}</span></div>')
nl_items = "".join(nav(n, i) for n, i in SETN)
narrow_list = webwin("notes.orbyn.dev/settings",
                     nhdr("Settings") + f'<div class="ns-lst"><div class="nav" style="height:56px;margin-bottom:6px;background:var(--raise)">{av("SA", size=30)}'
                     f'<span style="display:flex;flex-direction:column;line-height:1.3">Sam<small class="t3" style="font-size:12px">sam@example.com · Plus</small></span><span class="n">{SY["ok"]}</span></div>{nl_items}</div>')
narrow_sync = webwin("notes.orbyn.dev/settings/sync",
                     nhdr("Sync and devices", back=True) + '<div class="pad" style="padding-top:8px">'
                     + srow("Sync", "Plus · 3 devices. Last synced 09:41.", ghost("Pause sync", "pause"))
                     + "".join(srow(f'{ic(i)}&nbsp; {n}', w, a) for i, n, w, a in [("laptop", "This Mac", "Active now · Synced", ""), ("phone", "Sam’s iPhone", "2 minutes ago · Synced", ghost("Remove", kind="ghost sm")),
                                                                                   ("globe", "Web · Safari", "This browser · Synced", "")])
                     + srow("Protection", "Standard", ghost("Change")) + '</div>')
s_narrow = section("settings-narrow", "Settings: narrow web, under 900px",
                   "One column. The section list comes first, with the account and the sync state at the top; a section opens full width with a way back.",
                   f'<div style="display:flex;gap:24px;flex-wrap:wrap">{narrow_list}{narrow_sync}</div>')

# ---------- Phone ----------
def li(icon, label, end=""):
    return f'<div class="ns-li">{ic(icon)}{label}<span class="end">{end}{ic("right")}</span></div>'


notes_rows = "".join(f'<div class="noteli"><b>{t}</b><small>{s}</small></div>' for t, s in [
    ("Lisbon trip, May", "Three nights in Alfama with Maya."), ("Spring launch checklist", "Announcement draft, pricing page, press list."),
    ("Exam study plan", "Week 1: chapters 1 to 3."), ("Meeting with Priya", "Review the onboarding flow."), ("Reading list", "Three books for the flight.")])
lib_head = lambda sub: (f'<div class="top"><span>9:41</span><span>●●●</span></div><div class="pback" style="justify-content:flex-end">{ib("more", "Notes menu")}</div>'
                        f'<div class="ttl" style="padding-top:0">Notes</div><div class="sub">{sub}</div>')
menu_sheet = (f'<div class="ns-sheet" role="menu" aria-label="Notes menu"><span class="grab"></span>'
              f'<div class="ns-list" style="background:var(--raise);margin:0"><div class="ns-li" style="min-height:58px">{av("SA", size=32)}<span style="display:flex;flex-direction:column;line-height:1.3">Sam'
              f'<small class="t3" style="font-size:12px">sam@example.com · Plus</small></span><span class="end">Switch{ic("right")}</span></div>'
              f'<div class="ns-li">{ic("refresh")}Synced · 3 devices<span class="end">09:41</span></div><div class="ns-li">{ic("gear")}Settings<span class="end">{ic("right")}</span></div>'
              f'<div class="ns-li">{ic("trash")}Trash<span class="end">3</span></div></div></div>')
ph_menu = f'<div class="phone app">{lib_head("48 notes · Synced")}<div class="list pbody2">{notes_rows}</div><div class="ns-scrim"></div>{menu_sheet}</div>'
set_body = (f'<div class="ns-list"><div class="ns-li" style="min-height:62px">{av("SA", size=34)}<span style="display:flex;flex-direction:column;line-height:1.3">Sam'
            f'<small class="t3" style="font-size:12px">sam@example.com</small></span><span class="end">Plus{ic("right")}</span></div></div>'
            f'<div class="ns-list">{li("refresh", "Sync and devices", SY["ok"])}{li("shield", "Encryption", "Standard")}{li("term", "Agents", "2")}'
            f'{li("download", "Data and export")}{li("gear", "General")}</div>'
            f'<div class="ns-cap">In Notes</div><div class="ns-list">{li("edit", "Editor")}{li("sun", "Journal")}{li("cards", "Study")}{li("plug", "Connected apps")}</div>')
ph_set = (f'<div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div><div class="pback">{ic("left")}Notes</div>'
          f'<div class="ttl">Settings</div><div class="list pbody2" style="padding-top:8px">{set_body}</div></div>')
dev_body = (f'<div class="ns-list">{li("refresh", "Sync", SY["ok"])}<div class="ns-li">{ic("pause")}Pause sync<span class="end">{tgl(False)}</span></div>'
            f'<div class="ns-li">{ic("phone")}Sync on mobile data<span class="end">{tgl(False)}</span></div></div><div class="ns-cap">Devices</div>'
            f'<div class="ns-list">{li("phone", "This iPhone", "Now")}{li("laptop", "Sam’s Mac", "2 min")}{li("globe", "Web · Safari", "Yesterday")}</div>'
            f'<div class="ns-cap">Agents on this account</div><div class="ns-list">{li("term", "Claude Code", "Revoke")}</div>')
ph_dev = (f'<div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div><div class="pback">{ic("left")}Settings</div>'
          f'<div class="ttl">Sync and devices</div><div class="list pbody2" style="padding-top:8px">{dev_body}</div></div>')
review_sheet = (f'<div class="ns-sheet" role="dialog" aria-label="Sync status"><span class="grab"></span><span>{SY["review"]}</span><h4>2 notes need review</h4>'
                f'<p>They changed on this iPhone and on Sam’s Mac while one was offline. Both versions are kept.</p>'
                f'<div class="ns-conf"><span><b>Lisbon trip, May</b><small>iPhone 09:20 · Mac 09:31</small></span>{ghost("Review", kind="ghost sm")}</div>'
                f'<div class="ns-conf"><span><b>Spring launch checklist</b><small>iPhone 08:55 · Mac 09:02</small></span>{ghost("Review", kind="ghost sm")}</div>'
                f'<div style="display:flex;gap:8px">{ghost("Pause sync", "pause", style="flex:1")}{ghost("Sync settings", "gear", style="flex:1")}</div></div>')
ph_review = (f'<div class="phone app">{lib_head("48 notes · <span style=\"color:var(--amber-text)\">Needs review</span>")}<div class="list pbody2">{notes_rows}</div>'
             f'<div class="ns-scrim"></div>{review_sheet}</div>')
s_phone = section("settings-phone", "Phone: menu, settings and sync",
                  "The ••• menu holds the account, the sync line and Settings. Settings is a list; each section opens as a page. Tapping the sync word under the title opens a sheet; here, two notes need review. Agents can be revoked here, not granted.",
                  f'<div class="phones">{ph_menu}{ph_set}{ph_dev}{ph_review}</div>')

# ---------- Patch the board ----------
NEW_NAV = {"settings-general": "General", "settings-editor": "Editor", "settings-apps": "Connected apps", "settings-data": "Data and export"}
AFTER = [("settings-general", [("settings-account", "Account menu and switching", s_account)]),
         ("settings-sync", [("settings-sync-popover", "Sync status from the sidebar", s_pop), ("settings-free-limit", "Free: one device", s_limit),
                            ("settings-protection", "Settings: Encryption and recovery", s_enc)]),
         ("settings-apps", [("settings-agents", "Settings: Agents", s_agents)]),
         ("settings-data", [("settings-narrow", "Settings: narrow web, under 900px", s_narrow), ("settings-phone", "Phone: menu, settings and sync", s_phone)])]


def sec_re(sid):
    return re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)


def main():
    s = open(BOARD, encoding="utf-8").read()
    if MARK not in s:
        i = s.index("</style>")
        s = s[:i] + NS_CSS + s[i:]
    else:
        s = re.sub(re.escape(MARK) + r".*?(?=</style>)", lambda m: NS_CSS, s, count=1, flags=re.S)
    # replace revised sections
    for sid, new in [("settings-sync", s_sync), ("sync-states", s_states)]:
        s, n = sec_re(sid).subn(lambda m: new, s, count=1)
        assert n == 1, sid
    # new settings nav in the sections this contract owns
    for sid, active in NEW_NAV.items():
        m = sec_re(sid).search(s)
        sec = re.sub(r'<aside class="side">.*?</aside>', lambda _: set_side(active), m.group(0), count=1, flags=re.S)
        s = s[:m.start()] + sec + s[m.end():]
    # insert new sections and TOC links after their anchors
    for anchor, adds in AFTER:
        for sid, _, _ in adds:  # drop a previous run's copy
            s = sec_re(sid).sub("", s)
            s = re.sub(r'<a href="#%s">[^<]*</a>' % re.escape(sid), "", s)
        m = sec_re(anchor).search(s)
        s = s[:m.end()] + "".join(h for _, _, h in adds) + s[m.end():]
        link = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(anchor), s)
        s = s[:link.end()] + "".join(f'<a href="#{sid}">{t}</a>' for sid, t, _ in adds) + s[link.end():]
    open(BOARD, "w", encoding="utf-8", newline="").write(s)
    print("ok", len(s) // 1024, "KB")


if __name__ == "__main__":
    main()
