"""Engineer: connection states. Defines offline vs service unreachable vs one service vs paired machine."""
from kit import *
import json, re
_src = open("eng_ext.py").read()
exec(_src[_src.index("def eside"):_src.index("# ---------- Memory")])

S = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad"

ROWS = [
 ("Offline", "This device has no network.", "Threads, files, diff, terminal and localhost pages. Messages queue.", "Agent replies, GitHub, outside web pages, sync.", "“You’re offline”, neutral grey", "None needed: everything resumes when the network returns. Queued messages send then."),
 ("Orbyn service unreachable", "The app can’t reach orbynd, the local service on this Mac, or the engine it runs.", "Nothing that needs threads or files. The window, drafts and settings stay.", "Threads, agents, files, terminal, sync. Messages are not queued.", "“Can’t reach the Orbyn service”, red", "Restart service. Show log. Restarts happen by themselves once; after that, it needs you."),
 ("One service unreachable", "The network is fine, but one outside service doesn’t answer: GitHub, or a model provider.", "Everything except that service.", "Only that service’s features.", "Named: “Can’t reach GitHub”, “Claude didn’t answer”, red", "Retry. For a provider, switch to another connected agent."),
 ("Paired machine offline", "With remote access, the Mac that runs your threads is asleep or offline.", "Reading the last synced threads on this device.", "Running or replying on that machine.", "“MacBook Pro is offline”, neutral grey, with last seen", "Wake or open that Mac. Threads resume there."),
]

def defs():
    head = '<div class="cdef h"><span>State</span><span>What it means</span><span>Still works</span><span>Stops</span><span>Copy and colour</span><span>Recovery</span></div>'
    rows = "".join(f'<div class="cdef"><b>{a}</b><span>{b}</span><span>{c}</span><span>{d}</span><span>{e}</span><span>{f}</span></div>' for a, b, c, d, e, f in ROWS)
    return bare(f'<div class="cdefs">{head}{rows}</div><p class="t3" style="margin:0;font-size:12.5px">One rule: “offline” always means no network on this device. Every other failure names what can’t be reached.</p>')

thread = '''<div class="hdr"><span class="ttl">Fix login redirect</span><span class="hm">{b}fix/login</span><span class="status" style="margin-left:auto">{st}</span></div>
<div class="tl" style="opacity:{op}"><div class="col"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div><div class="say">The redirect ignores the <span class="code">next</span> parameter, so everyone lands on /home.</div></div></div>'''

def down(restarting=False):
    if restarting:
        ban = f'<div class="banner info" style="margin:0 28px 10px">{ic("refresh", style="color:var(--blue)")}<i class="spin"></i>Restarting the Orbyn service. Your drafts are kept.</div>'
        st = status("Restarting", "info")
    else:
        ban = (f'<div class="banner err" style="margin:0 28px 10px">{ic("alert", style="color:var(--red)")}<div><b style="font-weight:500">Can’t reach the Orbyn service on this Mac.</b> '
               f'<span class="t2">Threads, files and the terminal are paused. It restarted once and stopped again.</span></div><div class="end">{ghost("Show log", kind="ghost sm")}{btn("Restart service", kind="btn sm")}</div></div>')
        st = status("Paused", "err")
    comp = ('<div class="ecomp" style="opacity:.6"><span class="phd">Your draft is kept. Sending waits for the Orbyn service.</span>'
            f'<div class="r">{ic("clip")}<span>Opus 5.5</span><span style="margin-left:auto" class="send" aria-label="Send, unavailable">{ic("up")}</span></div></div>')
    body = thread.format(b=ic("branch"), st=st, op=".55") + ban + comp
    panel = (f'<div class="ptabs"><span class="ptab on">Diff</span><span class="ptab">Files</span><span class="ptab">Browser</span><span class="ptab">Activity</span><span class="ptab">Side chat</span></div>'
             f'<div class="pbody" style="padding:20px 16px;gap:8px"><div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">Waiting for the Orbyn service</b><span class="t3" style="font-size:12.5px">The diff comes back when the service does.</span></div></div>')
    return ew("Fix login redirect", body, None, panel)

def offline_vs():
    a = bare(f'''<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px">
<div class="cmp"><h5>Offline</h5><div class="banner">{ic("cloudoff")}You’re offline. Messages queue and send when you’re back.</div><span class="spec">neutral · no action needed</span></div>
<div class="cmp"><h5>Orbyn service unreachable</h5><div class="banner err">{ic("alert", style="color:var(--red)")}Can’t reach the Orbyn service.<div class="end">{btn("Restart", kind="btn sm")}</div></div><span class="spec">red · Restart service, Show log</span></div>
<div class="cmp"><h5>One service</h5><div class="banner err">{ic("alert", style="color:var(--red)")}Can’t reach GitHub.<div class="end">{ghost("Retry", kind="ghost sm")}</div></div><span class="spec">red · names the service · Retry</span></div>
<div class="cmp"><h5>Paired machine</h5><div class="banner">{ic("laptop")}MacBook Pro is offline · last seen 09:12</div><span class="spec">neutral · names the machine</span></div></div>''')
    return a

def phone_remote():
    return phones(
      phone("Threads", "MacBook Pro is offline", f'<div class="banner" style="margin-bottom:8px">{ic("laptop")}MacBook Pro is offline · last seen 09:12. Threads resume when it’s back.</div>' + "".join(f'<div class="thr" style="height:44px;opacity:.7">{ic("chat")}<span class="nm">{n}</span><span class="m">{m}</span></div>' for n, m in [("Fix login redirect","paused"),("Project icon picker","2h"),("Usage cost filters","1d")]), tabbar=[("chat","Threads",True),("pr","Pull requests",False),("gear","Settings",False)]),
      phone("Fix login redirect", "MacBook Pro is offline", f'<div class="say" style="font-size:14px;opacity:.7">The redirect ignores the next parameter, so everyone lands on /home.</div><div style="flex:1"></div><div class="ecomp" style="margin:0 0 12px"><span class="phd">Message queued for MacBook Pro</span></div>'),
    )

CSS = """
.cdefs{display:flex;flex-direction:column;font-size:12.5px}
.cdef{display:grid;grid-template-columns:150px repeat(5,minmax(0,1fr));gap:14px;padding:10px 0;border-top:1px solid var(--line);color:var(--t2);line-height:1.5}
.cdef b{font-weight:500;color:var(--t1)}.cdef.h{color:var(--t4);font-size:11.5px;border-top:0}
"""

groups = [("Connection states", [
 ("conn-defs", "What “offline” means", "Four different failures, four different messages. Offline means this device has no network; every other failure names what can’t be reached and offers its own recovery.", defs()),
 ("conn-compare", "The four messages side by side", "Offline and a sleeping paired machine are neutral because nothing is broken. A stopped service or an unreachable service is red, with a recovery action.", offline_vs()),
 ("conn-service-down", "Orbyn service unreachable", "orbynd or the engine stopped answering. The thread dims, the draft is kept, sending waits, and the banner offers Restart service and Show log. Messages are not queued here, because the service is what queues them.", down()),
 ("conn-service-restart", "Restarting the service", "After Restart service, or the one automatic restart. Blue while it runs; the thread comes back by itself.", down(True)),
 ("conn-remote", "Paired machine offline, on a phone", "With remote access, the phone names the Mac and when it was last seen. Threads read from sync; a reply queues for that Mac.", phone_remote()),
])]

body = "".join(f'<p class="group-h">{g}</p>' + "".join(section(*s) for s in secs) for g, secs in groups)
toc = "".join(f'<a href="#{s[0]}">{s[1]}</a>' for g, secs in groups for s in secs)
json.dump({"body": body, "toc": toc, "css": CSS, "count": sum(len(s) for _, s in groups)}, open(S + "/out/eng_conn.json", "w"))
print("ok")
