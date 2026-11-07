"""Cursor walkthroughs. Each is one standalone file: ONE app's CSS, only the icon
symbols its frames use, and the real window markup of each screen state, copied
unchanged from the published design. A visible cursor and step captions play over
them; nothing is redrawn."""
import os, re, json
from pvlib import get_page, native_size, FONTS, purge
import previews as P

HERE = os.path.dirname(os.path.abspath(__file__))
WALK_JS = open(os.path.join(HERE, "walk.js"), encoding="utf-8").read()
W, H = 1162, 702  # 1160 x 700 plus the 1px window border

CSS = """
:root{--e:cubic-bezier(.2,.8,.2,1)}
.pvroot{overflow:visible}
#frames{position:relative;width:%(w)spx;height:%(h)spx}
.wk-fr{position:absolute;left:0;top:0;width:%(w)spx;height:%(h)spx;opacity:0;transition:opacity 200ms var(--e)}
.wk-fr.on{opacity:1}
.wk-h{opacity:0!important}.wk-t{transition:opacity 150ms var(--e)}
.wk-in{animation:wkin 200ms var(--e)}@keyframes wkin{from{opacity:0}to{opacity:1}}
.wk-hl{outline:2px solid #3b82f6;outline-offset:3px;border-radius:8px;transition:outline-color 240ms var(--e)}
.wk-cur{position:absolute;left:0;top:0;z-index:30;pointer-events:none;transition:transform 300ms var(--e);will-change:transform;transform:translate(%(rx)spx,%(ry)spx)}
.wk-cur svg{display:block;width:20px;height:20px;margin:-2px 0 0 -3px;transform-origin:3px 2px;transform:scale(calc(1/var(--s,1)));transition:transform 120ms var(--e);filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))}
.wk-cur.press svg{transform:scale(calc(.86/var(--s,1)))}
.wk-rip{position:absolute;left:0;top:0;z-index:29;pointer-events:none;transform:translate(-100px,-100px)}
.wk-rip i{position:absolute;left:-19px;top:-19px;width:38px;height:38px;border-radius:50%%;border:2px solid #3b82f6;opacity:0;transform-origin:50%% 50%%}
.wk-rip{--k:calc(1/var(--s,1))}
.wk-rip i.go{animation:wkrip 240ms var(--e)}
@keyframes wkrip{from{opacity:.9;transform:scale(calc(.25*var(--k)))}to{opacity:0;transform:scale(calc(1*var(--k)))}}
.wk-cap{position:absolute;left:50%%;bottom:10px;transform:translateX(-50%%);z-index:40;display:flex;align-items:center;gap:10px;max-width:calc(100%% - 20px);padding:7px 14px 7px 8px;border-radius:999px;background:rgba(18,18,18,.88);color:#fff;font:500 12.5px/1.3 var(--sans,system-ui,sans-serif);transition:opacity 150ms var(--e);pointer-events:none;box-shadow:0 6px 20px rgba(0,0,0,.25)}
.wk-cap.o{opacity:0}
.wk-cap .n{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%%;background:#fff;color:#111;font-size:11px;flex:none}
.wk-cap .t{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wk-cap .d{display:flex;gap:4px;margin-left:4px}.wk-cap .d i{width:5px;height:5px;border-radius:50%%;background:rgba(255,255,255,.35);transition:background 150ms var(--e)}.wk-cap .d i.on{background:#fff}
#seq{display:none}
/* Reduced motion: the same states as a still sequence with captions, no cursor and no movement. */
@media (prefers-reduced-motion:reduce){
:root #frames,:root .wk-cur,:root .wk-rip,:root .wk-cap{display:none!important}
:root #seq{display:block}
:root .pvroot{height:auto!important}
:root,:root body{overflow:hidden;height:auto}
:root .wk-s{margin:0 0 calc(30px/var(--s,1));width:%(w)spx}
:root .wk-sw{position:relative}
:root .wk-s figcaption{display:flex;align-items:center;gap:calc(10px/var(--s,1));margin-top:calc(10px/var(--s,1));font:500 calc(14px/var(--s,1))/1.4 var(--sans,system-ui,sans-serif);color:var(--cp,#5a5a58)}
:root .wk-s figcaption b{display:inline-grid;place-items:center;width:calc(22px/var(--s,1));height:calc(22px/var(--s,1));border-radius:50%%;background:var(--cb,#121212);color:var(--cf,#fff);font-size:calc(12px/var(--s,1));flex:none}
}
:root.rm #frames,:root.rm .wk-cur,:root.rm .wk-rip,:root.rm .wk-cap{display:none!important}
:root.rm #seq{display:block}
:root.rm .pvroot{height:auto!important}
:root.rm,:root.rm body{overflow:hidden;height:auto}
:root.rm .wk-s{margin:0 0 calc(30px/var(--s,1));width:%(w)spx}
:root.rm .wk-sw{position:relative}
:root.rm .wk-s figcaption{display:flex;align-items:center;gap:calc(10px/var(--s,1));margin-top:calc(10px/var(--s,1));font:500 calc(14px/var(--s,1))/1.4 var(--sans,system-ui,sans-serif);color:var(--cp,#5a5a58)}
:root.rm .wk-s figcaption b{display:inline-grid;place-items:center;width:calc(22px/var(--s,1));height:calc(22px/var(--s,1));border-radius:50%%;background:var(--cb,#121212);color:var(--cf,#fff);font-size:calc(12px/var(--s,1));flex:none}
.pvl[data-th=dark]~.pvroot,.pvl[data-th=dim]~.pvroot{--cp:rgba(255,255,255,.7);--cb:#f1f1ef;--cf:#111}
"""

CURSOR = ('<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 2v14l3.6-3.2 2.5 5.4 2.4-1.1-2.5-5.3H14z" fill="#111" '
          'stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>')


def force(win, w, h):
    m = re.match(r'<div class="([^"]*)"(?: style="([^"]*)")?>', win)
    cls, st = m.group(1), (m.group(2) or "")
    st = (st.rstrip(";") + ";" if st else "") + f"width:{w}px;height:{h}px"
    return f'<div class="{cls}" style="{st}">' + win[m.end():]


# Steps use these ops (see walk.js): go, click, show, wait, type, hide, reveal, hl, clone, rest.
WALKS = {
    "walk-planner-quick-add": dict(
        app="planner", title="Orbyn Planner, quick add: dentist friday 3pm to the calendar",
        frames=[("today", 0), ("search", 0), ("new-event", 0)],
        rest=[640, 612],
        init=[dict(op="hide", t="text=Dentist 15:00 ^.kv", f=0),
              dict(op="hide", t="css=.authcard>*:not(.field)", f=1),
              dict(op="clear", t="css=.authcard .field>span:first-of-type", f=1)],
        undo=["text=Dentist 15:00 ^.kv"],
        steps=[
            dict(cap="Press search, or ⌘K, from anywhere.", hold=150, ops=[
                dict(op="wait", ms=900), dict(op="go", t="text=Search or add", ax=.35), dict(op="click"), dict(op="show", f=1)]),
            dict(cap="Type it the way you would say it.", hold=300, ops=[
                dict(op="type", jobs=[dict(t="css=.authcard .field>span:first-of-type", text="dentist friday 3pm")], cps=16),
                dict(op="reveal", t="css=.authcard>*:not(.field)", f=1, ms=200)]),
            dict(cap="Planner reads the day, the time and the title.", hold=200, ops=[
                dict(op="wait", ms=700), dict(op="go", t="text=Add event", ax=.7), dict(op="click"), dict(op="show", f=2)]),
            dict(cap="Check the event and add it.", hold=200, ops=[
                dict(op="wait", ms=700), dict(op="go", t="text==Add event", f=2), dict(op="click"), dict(op="show", f=0),
                dict(op="reveal", t="text=Dentist 15:00 ^.kv", f=0, ms=200), dict(op="hl", t="text=Dentist 15:00 ^.kv", f=0)]),
            dict(cap="It is on your week: Fri 14, 15:00.", hold=0, ops=[dict(op="rest", ms=300)]),
        ],
        end=1700,
        seq=[dict(f=0, cap="Press search, or ⌘K, from anywhere.", h=["text=Dentist 15:00 ^.kv"]),
             dict(f=1, cap="Type it the way you would say it. Planner reads the day, the time and the title."),
             dict(f=2, cap="Check the event and add it."),
             dict(f=0, cap="It is on your week: Fri 14, 15:00.")]),
    "walk-notes-link-task": dict(
        app="notes", title="Orbyn Notes, link a note to a Planner task",
        frames=[("editor", 0), ("link-picker", 0), ("planner-task", 0)],
        rest=[860, 600],
        init=[dict(op="hide", t="css=.slash", f=1),
              dict(op="clear", t="css=p>span.t4", f=1),
              dict(op="clear", t="css=.slash .field>span:first-of-type", f=1)],
        undo=[],
        steps=[
            dict(cap="Write [[ in any note.", hold=150, ops=[
                dict(op="wait", ms=900), dict(op="go", t="text=Dinner with Priya ^p", ax=.9), dict(op="click"), dict(op="show", f=1)]),
            dict(cap="Type a few letters of a task, an event or a note.", hold=450, ops=[
                dict(op="reveal", t="css=.slash", f=1, ms=120),
                dict(op="type", jobs=[dict(t="css=p>span.t4", text="[[lis"), dict(t="css=.slash .field>span:first-of-type", text="lis", delay=110)], cps=11)]),
            dict(cap="Pick the Planner task.", hold=350, ops=[
                dict(op="go", t="text=Book hostel in Alfama ^.mi", ax=.45), dict(op="click"),
                dict(op="clone", **{"from": "text=Book hostel in Alfama ^.lchip", "into": "css=p>span.t4"}),
                dict(op="hide", t="css=.slash", f=1, ms=250)]),
            dict(cap="The task now lists the note. Only the link is stored in Planner.", hold=0, ops=[
                dict(op="show", f=2), dict(op="wait", ms=500), dict(op="go", t="text=Lisbon trip, May ^.card", ax=.55, ay=.7)]),
        ],
        end=2200,
        seq=[dict(f=0, cap="Write [[ in any note."),
             dict(f=1, cap="Type a few letters of a task, an event or a note, then pick one."),
             dict(f=2, cap="The task now lists the note. Only the link is stored in Planner.")]),
    "walk-studio-lyric-video": dict(
        app="studio", title="Orbyn Studio, from a prompt to an exported lyric video",
        frames=[("new-prompt", 0), ("planning", 0), ("storyboard", 0), ("editor", 0), ("export-queue", 0), ("export-done", 0)],
        rest=[860, 640],
        init=[], undo=[],
        steps=[
            dict(cap="Describe the film and add your song.", hold=150, ops=[
                dict(op="wait", ms=1100), dict(op="go", t="css=.send", ax=.5), dict(op="click"), dict(op="show", f=1)]),
            dict(cap="Your Claude reads the song and plans the scenes.", hold=200, ops=[dict(op="rest", ms=300), dict(op="wait", ms=1700)]),
            dict(cap="Approve the storyboard. Nothing renders before you do.", hold=150, ops=[
                dict(op="show", f=2), dict(op="wait", ms=800), dict(op="go", t="text=Approve storyboard", ax=.5), dict(op="click"), dict(op="show", f=3)]),
            dict(cap="Fine-tune lines and timing on the canvas and the timeline.", hold=150, ops=[
                dict(op="wait", ms=1300), dict(op="go", t="text==Export", ax=.5), dict(op="click"), dict(op="show", f=4)]),
            dict(cap="It renders on this Mac. You can keep editing.", hold=150, ops=[dict(op="rest", ms=300), dict(op="wait", ms=1600), dict(op="show", f=5)]),
            dict(cap="Done. The file is saved to your Movies folder.", hold=0, ops=[
                dict(op="wait", ms=500), dict(op="go", t="text=Show in Finder", ax=.6)]),
        ],
        end=1900,
        seq=[dict(f=0, cap="Describe the film and add your song."), dict(f=1, cap="Your Claude reads the song and plans the scenes."),
             dict(f=2, cap="Approve the storyboard. Nothing renders before you do."), dict(f=3, cap="Fine-tune lines and timing on the canvas and the timeline."),
             dict(f=4, cap="It renders on this Mac. You can keep editing."), dict(f=5, cap="Done. The file is saved to your Movies folder.")]),
    "walk-eng-approve-gate": dict(
        app="eng", title="Orbyn Engineering, approve a command, then the review gate findings",
        frames=[("approval", 0), ("x-gate-running", 0), ("t-gate", 0)],
        rest=[640, 580],
        init=[], undo=[],
        steps=[
            dict(cap="The agent asks before a command reaches the network.", hold=150, ops=[
                dict(op="wait", ms=1300), dict(op="go", t="text==Allow", ax=.5), dict(op="click"), dict(op="show", f=1)]),
            dict(cap="The review gate checks the change before any commit.", hold=200, ops=[
                dict(op="rest", ms=300), dict(op="wait", ms=1700)]),
            dict(cap="Findings come back ranked. One is high.", hold=150, ops=[
                dict(op="show", f=2), dict(op="wait", ms=700), dict(op="go", t="text=Redirect target is not checked ^.card", ax=.5, ay=.8), dict(op="hl", t="text=Redirect target is not checked ^.card", f=2)]),
            dict(cap="Ask the agent to fix it, or commit anyway.", hold=0, ops=[
                dict(op="wait", ms=500), dict(op="go", t="text=Ask the agent to fix", ax=.5), dict(op="click"), dict(op="wait", ms=600)]),
        ],
        end=1600,
        seq=[dict(f=0, cap="The agent asks before a command reaches the network."), dict(f=1, cap="After you allow it, the review gate checks the change before any commit."),
             dict(f=2, cap="Findings come back ranked. One is high. Ask the agent to fix it, or commit anyway.")]),
}


def build_walk(stem, spec):
    pg = get_page(spec["app"])
    wins = [force(pg.windows(sid)[i], W - 2, H - 2) for sid, i in spec["frames"]]
    sprite, missing = pg.sprite("".join(wins))
    if missing:
        print("  missing symbols", stem, missing)
    n = len(spec["steps"])
    cfgjson = None
    cfg = dict(w=W, h=H, rest=spec["rest"], init=spec["init"], undo=spec["undo"], steps=spec["steps"], end=spec["end"], seq=spec["seq"])
    cfgjson = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
    frames = "".join(f'<div class="wk-fr{" on" if k == 0 else ""}">{w}</div>' for k, w in enumerate(wins))
    dots = "".join("<i></i>" for _ in range(n))
    body = (f'{P.LABEL}<div class="pvroot" id="root" style="width:{W}px;height:{H}px">'
            f'<div id="frames">{frames}</div><div id="seq"></div>'
            f'<span class="wk-rip" id="rip"><i></i></span><span class="wk-cur" id="cur">{CURSOR}</span></div>'
            f'<div class="wk-cap" id="wcap"><b class="n">1</b><span class="t">{spec["steps"][0]["cap"]}</span><span class="d">{dots}</span></div>'
            f'<script type="application/json" id="cfg">{cfgjson}</script>')
    css = CSS % dict(w=W, h=H, rx=spec["rest"][0], ry=spec["rest"][1])
    html = P.doc(spec["title"], W, H, purge(pg.css, "".join(wins)), sprite, body, extra_css=css, extra_js=WALK_JS)
    meta = dict(app=spec["app"], w=W, h=H, gut=P.GUT, phone=False, walk=True, steps=n, title=spec["title"],
                frames=[f"{a}/{b}" for a, b in spec["frames"]])
    return html, meta


def build_all(outd):
    meta = {}
    for stem, spec in WALKS.items():
        html, m = build_walk(stem, spec)
        open(os.path.join(outd, stem + ".html"), "w", encoding="utf-8").write(html)
        meta[stem] = m
    return meta
