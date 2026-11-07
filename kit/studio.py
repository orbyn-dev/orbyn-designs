"""Orbyn Studio designs: builds out/studio.html with the shared Orbyn kit."""
from kit import *
import math

OUTFILE = os.path.join(HERE, "..", "out", "studio.html")

# ---- the person's own palette (content inside frames only) -----------------
NAVY = "#0f1b2d"; INK = "#08101c"; DEEP = "#1c2c45"; CREAM = "#f3e9d2"
CORAL = "#e76f51"; TEAL = "#2a9d8f"; SAND = "#e9c46a"
PALETTE = [("Night", NAVY), ("Ink", INK), ("Cream", CREAM), ("Coral", CORAL), ("Teal", TEAL), ("Sand", SAND)]

EXTRA_CSS = """
.thumb{overflow:hidden;flex:none;position:relative}
.thumb svg,.frame>svg,.fi>svg,.sl>svg{display:block;width:100%;height:100%}
.frame{flex:none}
.frame .lyr{line-height:1.25;padding:0 6%}
.wv{position:absolute;inset:0;width:100%;height:100%;fill:var(--t3)}
.clip.wave{background:var(--raise)}
.clip.wave span{position:relative;z-index:1}
.clip.warn{background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)}
.stu .canvas{grid-column:1;grid-row:1}.stu .insp{grid-column:2;grid-row:1 / span 2}.stu>.tlx{grid-column:1;grid-row:2}
.ipsec{padding:12px 14px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:9px}
.ipsec h6{margin:0;font-size:11.5px;font-weight:500;color:var(--t4)}
.iph{display:flex;align-items:center;gap:8px;color:var(--t1)}.iph b{font-weight:500}
.mf{display:flex;justify-content:space-between;align-items:center;height:30px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t3);font-size:12px;gap:8px;min-width:0}
.mf b{font-weight:400;color:var(--t1);font-family:var(--mono);font-size:11.5px;white-space:nowrap}
.mf2{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.txa{border-radius:8px;background:var(--raise);padding:8px 10px;color:var(--t1);font-size:13px;line-height:1.4;min-height:54px}
.swatch{width:22px;height:22px;border-radius:6px;box-shadow:inset 0 0 0 1px var(--line2);display:inline-block;flex:none}
.swatch.on{outline:2px solid var(--t1);outline-offset:2px}
.swatch.lg{width:100%;height:56px;border-radius:10px}
.crv{border-radius:8px;background:var(--raise);height:44px;display:block;width:100%;color:var(--t1)}
.drop{border:1.5px dashed var(--line2);border-radius:14px;padding:16px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;text-align:center;min-height:128px;color:var(--t3);background:var(--main)}
.drop b{font-weight:500;color:var(--t1)}
.drop.over{border-color:var(--t1);background:var(--sel);border-style:solid}
.drop.err{border-color:var(--red);background:var(--red-bg)}
.drop.ok{border-style:solid;border-color:var(--line2);align-items:stretch;text-align:left}
.wvbox{position:relative;height:34px;border-radius:8px;background:var(--raise);overflow:hidden}
.sbs{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.sbs .side2{background:var(--raise);border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:8px;align-items:center}
.sbs .side2.after{box-shadow:inset 0 0 0 1px var(--line2)}
.sbs h6{margin:0;font-size:12px;font-weight:500;color:var(--t2);align-self:flex-start;display:flex;gap:8px;align-items:center}
.safe{position:absolute;border:1px dashed rgba(255,255,255,.75);pointer-events:none}
.unsafe{position:absolute;left:0;right:0;background:rgba(255,255,255,.16);color:#fff;font-size:10px;display:grid;place-items:center;letter-spacing:.02em}
.sl{width:84px;aspect-ratio:4/5;border-radius:6px;overflow:hidden;position:relative;box-shadow:0 0 0 1px var(--line2);flex:none;display:block}
.sl.on{outline:2px solid var(--t1);outline-offset:2px}
.sl i{position:absolute;left:5px;bottom:4px;font-style:normal;font-size:10px;color:#fff;font-family:var(--mono)}
.strip{display:flex;gap:12px;align-items:flex-end;padding:6px 4px}
.scn{display:grid;grid-template-columns:22px 72px minmax(0,1fr) auto;gap:10px;align-items:center;padding:7px 8px;border-radius:10px;color:var(--t2)}
.scn.on{background:var(--sel);color:var(--t1)}
.scn b{font-weight:500;color:var(--t1);display:block}.scn small{color:var(--t3);font-size:11.5px}
.scn .num2{font-family:var(--mono);font-size:11px;color:var(--t4);text-align:center}
.mini-ap{width:44px;height:44px;border-radius:12px;display:inline-grid;place-items:center;background:var(--btn);color:var(--btnt)}
.mini-ap .ic{width:22px;height:22px}
.opt{display:flex;gap:10px;align-items:center;padding:8px 10px;border-radius:9px;color:var(--t2)}
.opt.on{background:var(--sel);color:var(--t1)}
.lg-ok{color:var(--green)}
.bigstate{display:flex;flex-direction:column;gap:10px;justify-content:center;align-items:flex-start;min-height:210px}
.bigstate b{font-weight:500;font-size:15px;color:var(--t1)}
.bigstate p{margin:0;color:var(--t3);max-width:34ch}
.cpl{position:absolute;left:0;right:0;bottom:0}
.cmt{display:flex;gap:10px;padding:10px 0;border-top:1px solid var(--line)}
.cmt b{font-weight:500;color:var(--t1)}.cmt p{margin:2px 0 0;color:var(--t2);line-height:1.5}
.tcode{font-family:var(--mono);font-size:11px;color:var(--t1);background:var(--sel);border-radius:6px;padding:1px 6px;white-space:nowrap}
.scrub{position:relative;height:6px;border-radius:999px;background:var(--line2)}
.scrub i{display:block;height:100%;border-radius:999px;background:var(--t1)}
.scrub u{position:absolute;top:-3px;width:2px;height:12px;background:var(--t3);border-radius:1px;text-decoration:none}
.scrub s{position:absolute;top:-5px;width:12px;height:12px;border-radius:50%;background:var(--t1);box-shadow:0 0 0 3px var(--main);text-decoration:none}
.chipk{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 9px;border-radius:7px;background:var(--raise);color:var(--t2);font-size:12px;white-space:nowrap}
.xl{display:grid;gap:12px;align-items:center}
.cardx{background:var(--raise);border-radius:14px;padding:16px;display:flex;flex-direction:column;gap:10px;min-width:0}
.cardx h6{margin:0;font-size:14px;font-weight:500;color:var(--t1);display:flex;gap:8px;align-items:center}
.cardx p{margin:0;color:var(--t3);line-height:1.5}
.cardx.red{box-shadow:inset 0 0 0 1px var(--red-bg);background:var(--main)}
.cardx.amber{box-shadow:inset 0 0 0 1px var(--amber-line);background:var(--amber-bg)}
.pcard{background:var(--main);border-radius:14px;box-shadow:0 0 0 1px var(--line);overflow:hidden;display:flex;flex-direction:column}
.pcard .pb{padding:10px 12px;display:flex;flex-direction:column;gap:6px}
.pcard b{font-weight:500;color:var(--t1)}
.pcard small{color:var(--t3);font-size:12px}
.pcard.miss{box-shadow:0 0 0 1px var(--red-bg),0 0 0 1px var(--line2)}
.tile{display:flex;align-items:center;justify-content:center;border-radius:12px;background:var(--raise);height:96px}
.qline{display:flex;gap:6px;align-items:center;color:var(--t3);font-size:12px}
.lyl{display:grid;grid-template-columns:26px minmax(0,1fr) 84px 84px 70px 92px;gap:12px;align-items:center;min-height:40px;border-top:1px solid var(--line);padding:0 4px}
.lyl.h{color:var(--t4);font-size:11.5px;border-top:0;min-height:26px}
.lyl.warn{background:var(--amber-bg)}
.lyl .mono{color:var(--t2)}
.phsub{color:var(--t3);font-size:12.5px}
.pbtn{display:flex;gap:8px;padding:12px 16px 4px}
.pbtn .btn,.pbtn .ghost{flex:1;justify-content:center;height:44px;border-radius:12px;font-size:14px}
.prow{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:12px;align-items:center;padding:10px 0;border-top:1px solid var(--line)}
.prow b{font-weight:500;color:var(--t1);display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.prow small{color:var(--t3);font-size:12px;display:block}
.snb{height:52px;display:flex;align-items:center;gap:14px;padding:0 28px;border-bottom:1px solid var(--line);flex:none;color:var(--t2)}
.snb b{font-weight:500;color:var(--t1);display:inline-flex;gap:8px;align-items:center}
.snb .end{margin-left:auto;display:flex;gap:10px;align-items:center;color:var(--t3);font-size:12.5px}
"""

# ---- art: flat shapes only --------------------------------------------------
def art(kind):
    b = ""
    if kind == "platform":
        b = (f'<rect width="160" height="90" fill="{NAVY}"/><circle cx="128" cy="16" r="5" fill="{CREAM}" opacity=".9"/>'
             f'<rect y="64" width="160" height="26" fill="{INK}"/><rect x="14" y="40" width="100" height="24" rx="3" fill="{DEEP}"/>'
             + "".join(f'<rect x="{20+i*15}" y="45" width="9" height="7" rx="1" fill="{SAND}"/>' for i in range(6))
             + f'<rect x="134" y="26" width="1.6" height="38" fill="{DEEP}"/><circle cx="135" cy="25" r="4" fill="{SAND}"/>')
    elif kind == "window":
        b = (f'<rect width="160" height="90" fill="{INK}"/><rect x="38" y="8" width="84" height="74" rx="4" fill="{NAVY}" stroke="{CREAM}" stroke-width="1.2"/>'
             f'<rect x="79" y="8" width="2" height="74" fill="{CREAM}" opacity=".5"/><rect x="38" y="44" width="84" height="2" fill="{CREAM}" opacity=".5"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="{SAND}"/>' for x, y in [(52, 24), (96, 30), (66, 60), (108, 64), (90, 18)]))
    elif kind == "city":
        bl = [(6, 38, 18), (26, 26, 16), (44, 44, 14), (60, 20, 20), (82, 34, 14), (98, 28, 18), (118, 40, 16), (136, 24, 20)]
        b = f'<rect width="160" height="90" fill="{NAVY}"/>'
        for x, h, w in bl:
            b += f'<rect x="{x}" y="{90-h-8}" width="{w}" height="{h+8}" fill="{DEEP}"/>'
            for k in range(3):
                b += f'<rect x="{x+3+(k%2)*(w//2-1)}" y="{90-h-2+k*8}" width="3" height="3" fill="{SAND}"/>'
    elif kind == "tunnel":
        b = (f'<rect width="160" height="90" fill="{INK}"/><circle cx="80" cy="45" r="52" fill="{DEEP}"/><circle cx="80" cy="45" r="36" fill="{NAVY}"/>'
             f'<circle cx="80" cy="45" r="22" fill="{INK}"/><circle cx="80" cy="45" r="8" fill="{SAND}"/>')
    elif kind == "dawn":
        b = (f'<rect width="160" height="90" fill="#1f3a5f"/><rect y="46" width="160" height="44" fill="{CORAL}"/><circle cx="80" cy="48" r="15" fill="{CREAM}"/>'
             f'<path d="M0 90 L0 64 L30 54 L58 66 L92 52 L126 64 L160 56 L160 90 Z" fill="{NAVY}"/>')
    elif kind == "outro":
        b = f'<rect width="160" height="90" fill="{CORAL}"/><circle cx="80" cy="45" r="22" fill="{CREAM}"/><rect x="0" y="70" width="160" height="2" fill="{NAVY}" opacity=".5"/>'
    elif kind == "ui":
        b = ('<rect width="160" height="90" fill="#efeae0"/><rect x="14" y="10" width="132" height="70" rx="4" fill="#fff"/><rect x="14" y="10" width="34" height="70" rx="4" fill="#f3efe6"/>'
             + "".join(f'<rect x="54" y="{20+i*14}" width="{70-i*6}" height="5" rx="2.5" fill="#d9d4c7"/><circle cx="136" cy="{22+i*14}" r="3" fill="{TEAL if i!=2 else "#d9d4c7"}"/>' for i in range(4))
             + f'<rect x="20" y="18" width="22" height="4" rx="2" fill="{DEEP}"/><rect x="20" y="28" width="18" height="3" rx="1.5" fill="#cfc9ba"/><rect x="20" y="36" width="20" height="3" rx="1.5" fill="#cfc9ba"/>')
    elif kind == "title":
        b = f'<rect width="160" height="90" fill="{CREAM}"/><rect x="14" y="62" width="60" height="4" rx="2" fill="{NAVY}"/><circle cx="128" cy="36" r="20" fill="{CORAL}"/>'
    return f'<svg viewBox="0 0 160 90" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{b}</svg>'


def frame(kind, line=None, cls="", w=None, fs=22, bottom="11%", sel=None, extra="", style=""):
    st = (f"width:{w}px;" if w else "") + style
    t = f'<div class="lyr" style="bottom:{bottom};font-size:{fs}px">{line}</div>' if line else ""
    s = f'<div class="sel-box" style="{sel}"></div>' if sel else ""
    return f'<div class="frame {cls}" style="{st}">{art(kind)}{t}{s}{extra}</div>'


def thumb(kind, cls=""):
    return f'<span class="thumb {cls}">{art(kind)}</span>'


def wave(n=120, seed=1.0):
    bars = []
    for i in range(n):
        v = abs(math.sin(i * 0.37 + seed)) * 0.5 + abs(math.sin(i * 0.11 + seed * 2)) * 0.5
        h = 14 + 80 * v
        bars.append(f'<rect x="{i*2}" y="{50-h/2:.1f}" width="1.2" height="{h:.1f}"/>')
    return f'<svg class="wv" viewBox="0 0 {n*2} 100" preserveAspectRatio="none" aria-hidden="true">{"".join(bars)}</svg>'


def slide(n, text, bg, fg, w=84, shape=None, fs=None):
    fs = fs or max(9, int(w / 7.2))
    sh = shape or f'<div style="position:absolute;right:-12%;top:-8%;width:46%;aspect-ratio:1;border-radius:50%;background:{CORAL}"></div>'
    return (f'<span class="sl" style="width:{w}px;background:{bg}">{sh}'
            f'<span style="position:absolute;left:9%;right:9%;bottom:22%;color:{fg};font-weight:500;font-size:{fs}px;line-height:1.15;letter-spacing:-.01em">{text}</span>'
            f'<i style="font-size:{max(8,int(fs*.55))}px">{n}</i></span>')


def icb(icon, label, on=False, fill=False):
    return f'<span class="icb{" fill" if fill else ""}{" on" if on else ""}" role="button" aria-label="{label}">{ic(icon)}</span>'


def selv(text, w=160):
    return f'<span class="sel" style="min-width:{w}px;justify-content:space-between;height:30px">{text}{ic("down")}</span>'


def seg(opts, on=0):
    return '<span class="segx">' + "".join(f'<span class="{"on" if i == on else ""}">{o}</span>' for i, o in enumerate(opts)) + '</span>'


def spin_st(label):
    return f'<span class="st info"><i class="spin"></i>{label}</span>'


def mf(label, val):
    return f'<div class="mf"><span>{label}</span><b>{val}</b></div>'


def swatch(hexv, name, on=False):
    return f'<span class="swatch{" on" if on else ""}" style="background:{hexv}" role="img" aria-label="{name}{", selected" if on else ""}"></span>'


def avatar(init="SR", bg="#3f3f46", sz=24):
    return f'<span class="avatar" style="background:{bg};width:{sz}px;height:{sz}px">{init}</span>'


# ---- shell ------------------------------------------------------------------
def sbn(label, n="", on=False, amber=False):
    """Engineering thread row: .nav.sub with a name and a trailing state."""
    return f'<div class="nav sub{" on" if on else ""}"><span class="nm">{label}</span><span class="n">{n}</span></div>'


SPIN = '<i class="spin" aria-label="Working"></i>'
DOTA = '<span class="dot amber"></span>'


def sb(active="proj", sel="late-train-lyric", queue=None, agent=("Your Claude", "Connected"), projects=True, ask=False):
    """Orbyn Engineering sidebar markup: search, top nav, projects with threads, settings at the bottom."""
    items = [dict(label="New project", icon="edit", on=active == "proj" and sel is None),
             dict(label="Library", icon="folder", on=active == "lib"),
             dict(label="Export queue", icon="download", on=active == "queue", n=queue),
             dict(label="Social posts", icon="share", on=active == "social"),
             '<div class="grp">Projects</div>']
    if projects:
        items += [nav("Late Train", sw="#3b82f6"),
                  sbn("late-train-lyric", DOTA if ask else "1d", on=(sel == "late-train-lyric" and active == "proj")),
                  sbn("late-train-teaser", SPIN),
                  nav("Planner launch", sw="#16a34a"),
                  sbn("spring-launch-carousel", "3h", on=(sel == "spring-launch-carousel")),
                  sbn("planner-demo", '<span style="color:var(--red)">failed</span>')]
    else:
        items.append('<div class="nav"><span class="nm t4">No projects yet</span></div>')
    a_dot = {"Connected": "var(--green-solid)", "Signed out": "var(--amber-solid)", "Unavailable": "var(--amber-solid)"}.get(agent[1], "var(--t4)")
    bottom = (f'<div class="nav"><span class="sw" style="background:{a_dot};border-radius:50%"></span>{agent[0]}<span class="n{" amber" if agent[1] != "Connected" else ""}">{agent[1]}</span></div>'
              + nav("Settings", "gear", on=(active == "set")))
    return side(items, search="Search or ask", bottom=bottom)


# ---- Engineering agent surfaces: exact markup (.ecomp, .you, .say, .steps, .ask, plan card, .subag, .toast) ----
def pick_row(mode="Supervised"):
    return (f'<span class="pick">Your Claude · Opus 5.5{ic("down")}</span><span class="pick">{ic("sparkle")}High</span>'
            f'<span class="pick">{ic("shield")}{mode}</span>')


def ecomp(phd="Describe a change, @ to add an asset, / for commands", txt=None, state="idle", chips=None, mode="Supervised", banner=None, send_off=False, style=""):
    pre = ""
    if state == "run":
        pre += '<span class="t3" style="font-size:11.5px;position:absolute;right:56px;bottom:14px">Esc to stop</span>'
    if banner:
        pre += banner
    if chips:
        pre += f'<div class="chips">{chips}</div>'
    main = f'<span class="txt">{txt}</span>' if txt else f'<span class="phd">{phd}</span>'
    send = (f'<span class="send" role="button" aria-label="Stop">{ic("stop", sm=False)}</span>' if state == "run"
            else f'<span class="send" role="button" aria-label="Send message"{" style=" + chr(34) + "opacity:.35" + chr(34) if send_off else ""}>{ic("up", sm=False)}</span>')
    st = f' style="{style}"' if style else ""
    return (f'<div class="ecomp"{st}>{pre}{main}<div class="r"><span class="icb" role="button" aria-label="Attach files">{ic("clip", sm=False)}</span>'
            f'{pick_row(mode)}{send}</div></div>')


def fchip(icon, label, cancel=None):
    x = f'<span class="icb" role="button" aria-label="Remove {label}" style="width:16px;height:16px">{ic("x")}</span>'
    return f'<span class="fchip">{ic(icon)}{label}{x}</span>'


def estep(icon, text):
    return f'<div class="step">{ic(icon) if icon != "spin" else SPIN}{text}</div>'


def tl(*parts, gap=None):
    g = f' style="gap:{gap}px"' if gap else ""
    return f'<div class="tl"><div class="col"{g}>{"".join(parts)}</div></div>'


def thread_head(title, state_html, acts=""):
    a = f'<div class="acts">{acts}</div>' if acts else ""
    return f'<div class="ph"><h3>{title}</h3><span class="sub"><span class="status">{state_html}</span></span>{a}</div>'


def eng_win(crumb, col, panel="", sidebar=None, side_w=224, **kw):
    """Studio window whose main area is Engineering's .emain > .ecol (+ optional .panel)."""
    w = win(crumb, "@@BODY@@", app="Orbyn Studio", sidebar=sidebar, side_w=side_w, **kw)
    return w.replace('<main class="sheet">@@BODY@@</main>', f'<main class="emain"><div class="ecol">{col}</div>{panel}</main>')


def panel(tabs, body):
    t = "".join(f'<span class="ptab{" on" if i == 0 else ""}">{ic(x[0])}{x[1]}</span>' for i, x in enumerate(tabs))
    return (f'<aside class="panel"><div class="ptabs">{t}<span class="end" style="margin-left:auto;display:flex"><span class="icb" role="button" aria-label="Close side panel">{ic("x")}</span></span></div>'
            f'<div class="pbody" style="padding:6px 14px;gap:10px">{body}</div></aside>')


def studio(crumb, body, sidebar=None, **kw):
    return win(crumb, body, app="Orbyn Studio", sidebar=sidebar, **kw)


def with_scrim(w, dlg):
    return w[:-6] + f'<div class="scrim">{dlg}</div></div>'


def ehead(name="late-train-lyric", state=None, view=0, right=None):
    state = state if state is not None else status("Saved", "ok")
    views = seg(["Canvas", "Lyric sync", "Scenes", "Preview"], view)
    right = right if right is not None else (icb("share", "Share review link") + btn("Export", "download", kind="btn accent"))
    return (f'<div class="hdr"><span class="ttl">{name}</span>{state}{views}'
            f'<span style="margin-left:auto;display:flex;gap:6px;align-items:center">{right}</span></div>')


# ---- timeline ---------------------------------------------------------------
LINES = [(41.0, 45.5, "Streetlights count the minutes"), (46.0, 50.0, "I keep the window open"), (50.5, 56.0, "The last train leaves at midnight"),
         (57.0, 61.0, "Nobody says goodbye"), (62.0, 66.5, "Hold the platform light"), (68.0, 72.5, "Hold the door for me")]


def pct(t, t0=40, t1=80):
    return (t - t0) / (t1 - t0) * 100


def clip(a, b, label, on=False, cls="", t0=40, t1=80):
    l = max(pct(a, t0, t1), 0); r = min(pct(b, t0, t1), 100)
    return f'<div class="clip {cls}{" on" if on else ""}" style="left:{l:.2f}%;width:{r-l:.2f}%">{label}</div>'


def trk(name, icon, inner):
    return f'<div class="trk"><div class="tn">{ic(icon)}{name}</div><div class="lane2">{inner}</div></div>'


def transport(playing=False, t="00:52.4", total="03:42.0", fps="30 fps", loop=False):
    return ('<div class="bar">' + icb("left", "Previous line") + icb("pause" if playing else "play", "Pause" if playing else "Play", on=True) + icb("right", "Next line")
            + f'<span class="mono" style="color:var(--t1)">{t}</span><span class="mono t4">/ {total}</span>' + icb("refresh", "Loop", on=loop)
            + '<span style="margin-left:auto;display:flex;gap:8px;align-items:center">' + f'<span class="sel" aria-label="Frame rate">{fps}{ic("down")}</span>'
            + icb("scissors", "Split at playhead") + '</span></div>')


def timeline(sel=2, ph=52.4, drift=(), bar=None, playing=False):
    lyr = "".join(clip(a, b, t, on=(i == sel), cls="warn" if i in drift else "") for i, (a, b, t) in enumerate(LINES))
    scn = clip(32, 70, "Window") + clip(70, 118, "City lights")
    aud = f'<div class="clip wave" style="left:0;right:0;top:3px;bottom:3px">{wave(160, 2.0)}<span>late-train-master.wav</span></div>'
    cam = clip(44, 58, "Push in") + clip(58, 66, "Hold") + clip(66, 78, "Pull back")
    ruler = "".join(f"<span>{x}</span>" for x in ["0:40", "0:50", "1:00", "1:10", "1:20"])
    left = f"calc(120px + (100% - 120px) * {pct(ph)/100:.4f})"
    return (f'<div class="tlx" aria-label="Timeline">{bar or transport(playing=playing, t=f"00:{ph:04.1f}")}'
            f'<div style="position:relative;flex:1;min-height:0"><div class="ruler"><div></div><div>{ruler}</div></div>'
            + trk("Lyrics", "text", lyr) + trk("Scenes", "layers", scn) + trk("Audio", "wave", aud) + trk("Camera", "eye", cam)
            + f'<div class="playhead" style="left:{left}"></div></div></div>')


def insp_line():
    sw = "".join(swatch(h, n, on=(n == "Cream")) for n, h in PALETTE)
    return (f'<div class="ipsec"><div class="iph">{ic("text")}<b>Lyric line 3</b><span class="tcode" style="margin-left:auto">00:50.5</span></div></div>'
            f'<div class="ipsec"><h6>Text</h6><div class="txa">The last train leaves at midnight</div><div class="mf2">{mf("Font","Geist")}{mf("Size","44 pt")}</div></div>'
            f'<div class="ipsec"><h6>Timing</h6><div class="mf2">{mf("In","00:50.5")}{mf("Out","00:56.0")}</div><div class="mf2">{mf("Length","5.5 s")}{mf("Snap","Beat")}</div></div>'
            f'<div class="ipsec"><h6>Easing</h6><div class="mf">Ease out<b>0.4 s</b></div>{curve("out")}</div>'
            f'<div class="ipsec"><h6>Colour · Late Train palette</h6><div style="display:flex;gap:8px">{sw}</div><div class="qline">Cream on Night, contrast 14 to 1 {status("Readable","ok",False)}</div></div>')


def curve(kind="out", on=False):
    paths = {"lin": "M6 36 L114 6", "in": "M6 36 C 60 36, 90 20, 114 6", "out": "M6 36 C 30 8, 60 6, 114 6", "inout": "M6 36 C 50 36, 70 6, 114 6",
             "spring": "M6 36 C 30 -4, 46 14, 62 4 S 90 8, 114 6"}
    return f'<svg class="crv" viewBox="0 0 120 42" aria-hidden="true"><path d="{paths[kind]}" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'


def editor(canvas, insp, tl, head=None, cstyle=""):
    return (head or ehead()) + f'<div class="stu"><div class="canvas" style="{cstyle}">{canvas}</div><aside class="insp" aria-label="Inspector">{insp}</aside>{tl}</div>'


def main_frame(w=520, line="The last train leaves at midnight", sel=True, kind="window"):
    return frame(kind, line, w=w, fs=int(w * .042), sel=f"left:14%;right:14%;bottom:calc(11% - 7px);height:{int(w * .075)}px" if sel else None)

# =========================== 1. Getting started ==============================
def steps_row(on):
    names = ["Connect your agent", "Choose a starting kind", "Describe the film"]
    return '<div class="lbl" style="display:flex;gap:18px">' + "".join(
        f'<span style="color:{"var(--t1)" if i == on else "var(--t4)"}">{i+1}  {n}</span>' for i, n in enumerate(names)) + '</div>'


welcome = studio("Welcome", f"""<div class="empty" style="align-items:center;text-align:center;gap:14px">
<span class="mini-ap">{ic("film", sm=False)}</span>
<h4 style="font-size:26px;letter-spacing:-.02em">Make a film from a prompt</h4>
<p style="max-width:52ch;line-height:1.6">Describe it, drop in your audio, and Orbyn Studio builds the video on this Mac with your own Claude or Codex account. No terminal needed.</p>
<div style="display:flex;gap:8px;margin-top:6px">{btn("Connect your agent", "plug", kind="btn lg")}{ghost("Open a project file", kind="ghost lg")}</div>
<span class="t4" style="margin-top:6px">Free on this Mac. Pro adds cloud storage and review links.</span>
<div class="grid3" style="margin-top:26px;width:680px;text-align:left">
<div class="card"><b style="font-weight:500">1  Connect</b><span class="t3">Use the Claude or Codex account you already have.</span></div>
<div class="card"><b style="font-weight:500">2  Describe</b><span class="t3">A prompt, an audio file, your brand colours.</span></div>
<div class="card"><b style="font-weight:500">3  Export</b><span class="t3">MP4, PNG or SVG, rendered locally.</span></div></div>
</div>""")


def agent_choice(name, line, on=False, state="Ready"):
    return (f'<div class="choice{" on" if on else ""}"><span class="radio{" on" if on else ""}" style="margin-top:3px"></span>'
            f'<div style="flex:1"><b>{name}</b><small>{line}</small></div>{status(state, "ok")}</div>')


connect = studio("Connect your agent", f"""{ph("Connect your agent", "Step 1 of 3")}
<div class="pad" style="max-width:640px;gap:14px">{steps_row(0)}
<p class="t3" style="margin:0;line-height:1.6">Orbyn Studio asks your agent to plan and edit the film. It uses your own account, so Orbyn never resells model access and never sees your sign-in.</p>
{agent_choice("Your Claude", "Found on this Mac, signed in as sam@samrivera.dev", True)}
{agent_choice("Your Codex", "Found on this Mac, signed in as sam@samrivera.dev")}
<div class="banner">{ic("info")}You can switch agents later in Settings. Projects stay the same.</div>
<div style="display:flex;gap:8px;justify-content:flex-end">{ghost("Back")}{btn("Continue", kind="btn lg")}</div></div>""")

agent_states = studio("Connect your agent", f"""{ph("Connect your agent", "Step 1 of 3")}
<div class="pad"><div class="grid3" style="gap:16px">
<div class="cardx"><h6><i class="spin"></i>Looking for agents</h6><p>Checking this Mac for Claude and Codex. This takes a few seconds.</p><span class="skel" style="width:80%"></span><span class="skel" style="width:55%"></span></div>
<div class="cardx red"><h6>{ic("alert", style="color:var(--red)")}Claude not found</h6><p>Orbyn Studio couldn’t find Claude on this Mac. Choose where it is installed, or install it first.</p>
<div style="display:flex;gap:6px;flex-wrap:wrap">{btn("Choose location", "folder")}{ghost("Use Codex instead")}</div><span class="mono t4">Looked in /usr/local/bin and ~/.local/bin</span></div>
<div class="cardx amber"><h6><span class="dot amber"></span>Codex is signed out</h6><p>Sign in to Codex, then come back. Studio waits and checks again by itself.</p>
<div style="display:flex;gap:6px;flex-wrap:wrap">{btn("Sign in to Codex", "lock")}{ghost("Use Claude instead")}</div>{status("Needs you", "warn")}</div>
</div>
<div class="banner">{ic("lock")}Orbyn Studio never stores your agent password. Sign-in happens in your agent’s own window.</div></div>""", style="height:460px")


def kind_card(kind, title, desc, needs, on=False):
    return (f'<div class="choice{" on" if on else ""}" style="flex-direction:column;gap:10px;padding:12px">{frame(kind, w=None, style="width:100%")}'
            f'<div><b>{title}</b><small>{desc}</small></div><span class="chipk">{needs}</span></div>')


start_kind = studio("New project", f"""{ph("What do you want to make?", "Step 2 of 3")}
<div class="pad" style="gap:16px">{steps_row(1)}
<div class="grid4">
{kind_card("platform", "Lyric video", "Words timed to a song, scene by scene.", "Needs an audio file", True)}
{kind_card("dawn", "Motion film", "A short animated film from a prompt.", "Audio is optional")}
{kind_card("ui", "Product demo", "A walkthrough of an interface, with a cursor.", "Needs a screen or a prompt")}
{kind_card("title", "Social post", "Posts in your voice and a slide carousel.", "No audio needed")}
</div>
<div style="display:flex;gap:8px;align-items:center"><span class="link t3">Start with an empty project</span><span style="margin-left:auto;display:flex;gap:8px">{ghost("Back")}{btn("Continue", kind="btn lg")}</span></div></div>""", sidebar=sb(), side_w=224)

empty_projects = studio("Projects", f"""{ph("Projects", "0 projects", btn("New project", "plus"))}
<div class="empty"><span class="mini-ap" style="background:var(--raise);color:var(--t2)">{ic("film", sm=False)}</span>
<h4>No projects yet</h4><p>Start from a prompt and an audio file. Projects stay on this Mac until you share one.</p>
<div style="display:flex;gap:8px">{btn("New project", "plus")}{ghost("Open a project file")}</div></div>""", sidebar=sb(projects=False, agent=("Your Claude", "Connected")))

# =========================== 2. New project from a prompt ===================
prompt_text = ("A lyric video for “Late Train”. A night platform and a train that never quite arrives. Slow and quiet in the verses, "
               "brighter at the chorus. Navy and coral. Lines enter one at a time, on the beat.")

new_prompt = eng_win("New project", (
 '<div class="tl"><div class="col empty" style="padding:0;max-width:640px;align-self:center;justify-content:center;flex:1">'
 '<h4 style="font-size:22px">What should we make?</h4><p>Describe the film and add your audio. Your Claude plans the scenes and asks if something is unclear.</p>'
 f'<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="sel">{ic("film")}Lyric video{ic("down")}</span><span class="sel">{ic("scan")}16:9 and 9:16{ic("down")}</span><span class="sel">{ic("brief")}Brand kit: Late Train{ic("down")}</span></div>'
 f'<div class="card" style="background:var(--main);box-shadow:0 0 0 1px var(--line2);gap:8px;width:100%"><div style="display:flex;gap:10px;align-items:center">{ic("music")}<b style="font-weight:500">late-train-master.wav</b><span class="t3">3:42 · 96 BPM · 44.1 kHz</span><span style="margin-left:auto" class="icb" role="button" aria-label="Remove late-train-master.wav">{ic("x")}</span></div><div class="wvbox">{wave(150, 3.0)}</div></div>'
 f'<div class="sugg"><span>{ic("music")}Lyric video from a song</span><span>{ic("layers")}Product demo of a screen</span><span>{ic("image")}Launch carousel</span><span>{ic("sparkle")}Use a skill</span></div></div></div>'
 + ecomp(txt=prompt_text, chips=fchip("doc", "late-train-lyrics.txt · 38 lines") + fchip("image", "logo-sam.svg"), state="idle")),
 sidebar=sb(sel=None))

drops = bare(f"""<div class="sgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
<div class="cmp"><h5>Empty</h5><div class="drop">{ic("music", sm=False)}<b>Drop an audio file</b><span>WAV, MP3, M4A or FLAC, up to 200 MB</span>{ghost("Choose file", kind="ghost sm")}</div></div>
<div class="cmp"><h5>Dragging over</h5><div class="drop over">{ic("download", sm=False)}<b>Release to add late-train-master.wav</b><span>3:42 · 38 MB</span></div></div>
<div class="cmp"><h5>Reading the file</h5><div class="drop ok"><div style="display:flex;gap:8px;align-items:center"><i class="spin"></i><b>Reading late-train-master.wav</b></div><div class="prog blue"><i style="width:58%"></i></div><span class="t3">Finding the tempo and the quiet parts</span></div></div>
<div class="cmp"><h5>Added</h5><div class="drop ok"><div style="display:flex;gap:8px;align-items:center">{ic("check2")}<b>late-train-master.wav</b>{status("Ready", "ok")}</div><div class="wvbox">{wave(90, 5.0)}</div><span class="t3">3:42 · 96 BPM · 4 sections found</span></div></div>
<div class="cmp"><h5>Can’t read the file</h5><div class="drop err"><div style="display:flex;gap:8px;align-items:center">{ic("alert", style="color:var(--red)")}<b>Can’t read voice-memo.aiff</b></div><span>Studio reads WAV, MP3, M4A and FLAC. Convert the file and drop it again.</span>{ghost("Choose another file", kind="ghost sm")}</div></div>
<div class="cmp"><h5>Images and brand</h5><div class="drop ok" style="gap:10px"><div style="display:flex;gap:10px;align-items:center">{thumb("title")}<div><b>cover-sketch.png</b><div class="t3">1600 × 900 · used as a style guide</div></div></div>{ghost("Add another image", "plus", kind="ghost sm")}</div></div>
</div>""")


def scene_rows():
    return "".join(f'<div class="scn" style="grid-template-columns:72px minmax(0,1fr)">{thumb(k)}<div><b>{n}</b><small>{d}</small></div></div>' for k, n, d in [("platform", "Platform", "0:00 to 0:32"), ("window", "Window", "0:32 to 1:10"), ("city", "City lights", "1:10 to 1:58")])


YOU = f'<div class="you">{prompt_text}</div>'
STEPS_DONE = (estep("eye", "Read the prompt and the Late Train brand kit") + estep("wave", "Listened to <span class='t2'>late-train-master.wav</span> · 96 BPM, 4 sections")
              + estep("text", "Matched 38 lyric lines to the audio"))

STEP_PLAN = estep("spin", "Planning six scenes <span class='t3'>3 of 6</span>")

planning = eng_win("late-train-lyric",
    thread_head("late-train-lyric", f'{SPIN}Planning · 40 s')
    + tl(YOU, '<div class="say">Reading your prompt and audio. I’ll plan the scenes and show you a storyboard before I build anything.</div>',
         f'<div class="steps">{STEPS_DONE}{STEP_PLAN}</div>', gap=16)
    + f'<div class="subbar"><span class="subag">{SPIN}Storyboard · scenes 4 to 6</span><span class="subag">{ic("check")}Lyrics · 38 matched</span></div>'
    + ecomp(state="run"),
    panel([("layers", "Storyboard"), ("image", "Assets")], '<div class="lbl">Scenes so far</div>' + scene_rows() + '<span class="skel" style="width:88%"></span><span class="skel" style="width:60%"></span>'),
    sidebar=sb())

agent_asks = eng_win("late-train-lyric",
    thread_head("late-train-lyric", f'{DOTA}Needs you')
    + tl(YOU, '<div class="say">I matched every lyric line to the audio. One choice before I plan the scenes.</div>', f'<div class="steps">{STEPS_DONE}</div>',
         '<div class="ask" style="flex-direction:column;align-items:stretch;gap:10px"><span class="lab"><span class="dot amber"></span>The agent asks</span>'
         '<span class="q">The chorus repeats four times. How should the repeats appear?</span>'
         '<div style="display:flex;flex-direction:column;gap:6px">'
         '<div class="card" style="flex-direction:row;align-items:center;gap:10px;background:var(--main);box-shadow:inset 0 0 0 2px var(--t1)"><span class="mono t4">1</span><span>Fade the repeats down to a single line</span><span class="t3" style="margin-left:auto;font-size:12px">Recommended</span></div>'
         '<div class="card" style="flex-direction:row;align-items:center;gap:10px;background:var(--main)"><span class="mono t4">2</span><span>Show every repeat on screen, 24 seconds longer</span></div>'
         '<div class="card" style="flex-direction:row;align-items:center;gap:10px;background:var(--main)"><span class="mono t3">3</span><span class="t3">Something else…</span></div></div>'
         '<div style="display:flex;gap:6px;justify-content:flex-end"><span class="ghost">Skip</span><span class="btn">Answer</span></div></div>', gap=16)
    + ecomp(),
    panel([("layers", "Storyboard"), ("image", "Assets")], '<div class="lbl">Scenes so far</div>' + scene_rows()),
    sidebar=sb(ask=True))

SCENES = [("platform", "Platform", "0:00 to 0:32", "Verse 1. A quiet platform, one lamp, the train waits.", 9),
          ("window", "Window", "0:32 to 1:10", "Verse 2. Lines sit in a lit window, slow push in.", 8),
          ("city", "City lights", "1:10 to 1:58", "Chorus. Skyline brightens, lines enter on the beat.", 10),
          ("tunnel", "Tunnel", "1:58 to 2:30", "Bridge. The frame narrows, words drift toward the centre.", 4),
          ("dawn", "Dawn", "2:30 to 3:22", "Final chorus. Coral sun rises behind the hills.", 5),
          ("outro", "Outro", "3:22 to 3:42", "Title card and credits, fade to cream.", 2)]

storyboard = eng_win("late-train-lyric",
    thread_head("late-train-lyric", f'{DOTA}Needs you')
    + tl(YOU, '<div class="say">Here is the storyboard I would build. Nothing is rendered until you approve it.</div>',
         '<div class="card" style="background:var(--main);box-shadow:0 0 0 1px var(--line2);gap:10px;padding:14px 16px"><div style="display:flex;align-items:center;gap:8px"><b style="font-weight:500">Storyboard · Late Train</b><span class="t3" style="font-size:12px;margin-left:auto">6 scenes · 3:42 · proposed</span></div>'
         '<ol style="margin:0;padding-left:18px;color:var(--t2);line-height:1.9">' + "".join(f"<li>{n} <span class='t3'>{t} · {ln} lines</span></li>" for k, n, t, d, ln in SCENES)
         + '</ol><div style="display:flex;gap:6px;justify-content:flex-end"><span class="ghost">Suggest changes</span><span class="btn">Approve storyboard</span></div></div>', gap=16)
    + ecomp(phd="Suggest a change to the storyboard", mode="Plan"),
    panel([("layers", "Storyboard"), ("image", "Assets")], '<div class="grid3" style="grid-template-columns:1fr 1fr;gap:10px">' + "".join(
        f'<div style="display:flex;flex-direction:column;gap:4px">{frame(k, w=None, style="width:100%")}<span class="t2" style="font-size:12px">{i+1}  {n}</span></div>' for i, (k, n, t, d, ln) in enumerate(SCENES)) + '</div>'),
    sidebar=sb(ask=True))


# =========================== 3. Editor ======================================
editor_main = studio("late-train-lyric", editor(main_frame(), insp_line(), timeline()), sidebar=sb(), side_w=200)

ctrl_cards = bare(f"""<div class="sgrid" style="grid-template-columns:repeat(4,minmax(0,1fr))">
<div class="cmp"><h5>Text</h5><div class="spec">edits the selected line; type in the canvas too</div><div class="cardx"><div class="txa">The last train leaves at midnight</div><div class="mf2">{mf("Font","Geist")}{mf("Weight","Medium")}</div><div class="mf2">{mf("Size","44 pt")}{mf("Align","Centre")}</div><div class="mf">Split into two lines<b>Auto</b></div></div></div>
<div class="cmp"><h5>Timing</h5><div class="spec">drag on the timeline or type here</div><div class="cardx"><div class="mf2">{mf("In","00:50.5")}{mf("Out","00:56.0")}</div><div class="mf2">{mf("Length","5.5 s")}{mf("Audio","00:50.7")}</div><div class="chk">{tgl(True)}Snap to beat</div><div class="qline">{status("Aligned", "ok")} 0.2 s after the audio</div></div></div>
<div class="cmp"><h5>Easing</h5><div class="spec">how the line enters and leaves</div><div class="cardx" style="gap:4px">
<div class="opt">{ic("check2", style="opacity:0")}Linear</div><div class="opt">{ic("check2", style="opacity:0")}Ease in</div><div class="opt on">{ic("check2")}Ease out</div><div class="opt">{ic("check2", style="opacity:0")}Ease in and out</div><div class="opt">{ic("check2", style="opacity:0")}Spring</div>{curve("out")}</div></div>
<div class="cmp"><h5>Colour</h5><div class="spec">only colours from the project palette</div><div class="cardx"><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">{"".join(f'<div style="display:flex;flex-direction:column;gap:4px">{swatch(h, n, on=(n=="Cream")).replace("swatch", "swatch lg")}<small class="t3">{n}</small></div>' for n, h in PALETTE)}</div>{ghost("Add to palette", "plus", kind="ghost sm")}</div></div>
</div>""")

DRIFT = [(1, "Streetlights count the minutes", "00:41.0", "00:41.1", "+0.1 s", "Aligned"),
         (2, "I keep the window open", "00:46.0", "00:46.2", "+0.2 s", "Aligned"),
         (3, "The last train leaves at midnight", "00:50.5", "00:50.7", "+0.2 s", "Aligned"),
         (4, "Nobody says goodbye", "00:57.0", "00:57.8", "+0.8 s", "Drift"),
         (5, "Hold the platform light", "01:02.0", "01:02.1", "+0.1 s", "Aligned"),
         (6, "Hold the door for me", "01:08.0", "01:07.2", "-0.8 s", "Drift"),
         (7, "Late train, late train", "01:14.0", "01:14.0", "0.0 s", "Aligned"),
         (8, "Carry me past the river", "01:19.5", "01:20.4", "+0.9 s", "Drift"),
         (9, "Where the signal turns to gold", "01:25.0", "not found", "none", "Review")]


def tsec(s):
    m, x = s.split(":")
    return float(m) * 60 + float(x)


def lyl_row(r):
    n, t, a, p, d, s = r
    warn = s in ("Drift", "Review")
    st = {"Aligned": status("Aligned", "ok"), "Drift": status("Drift", "warn"), "Review": status("Review", "warn")}[s]
    return (f'<div class="lyl{" warn" if warn else ""}"><span class="mono t4">{n}</span><span style="color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{t}</span>'
            f'<span class="mono">{a}</span><span class="mono">{p}</span><span class="mono" style="color:{"var(--amber)" if warn else "var(--t3)"}">{d}</span>{st}</div>')


def sync_wave():
    ticks = ""
    for n, t, a, p, d, s in DRIFT:
        x = (tsec(a) - 40) / 50 * 100
        col = "var(--amber)" if s != "Aligned" else "var(--t2)"
        ticks += f'<i style="position:absolute;left:{x:.1f}%;top:0;bottom:0;width:2px;background:{col}"></i>'
    return f'<div class="wvbox" style="height:56px">{wave(180, 4.0)}{ticks}</div>'


lyric_sync = studio("late-train-lyric", f"""{ehead("late-train-lyric", status("Needs you", "warn"), view=1)}
<div class="pad" style="gap:10px"><div class="pin" style="margin:0;max-width:none"><span class="lab"><span class="dot amber"></span>Needs you</span>3 lines sit more than 0.5 s from the audio, and 1 line was not found.
<span style="margin-left:auto;display:flex;gap:6px">{ghost("Review one by one", kind="ghost sm")}{btn("Ask Your Claude to re-align", "sparkle", kind="btn sm")}</span></div>
<div class="bh"><b>Audio, 00:40 to 01:30</b><span class="mono">96 BPM</span></div>{sync_wave()}
<div class="lyl h"><span>#</span><span>Line</span><span>In audio</span><span>On screen</span><span>Drift</span><span>Status</span></div>
{"".join(lyl_row(r) for r in DRIFT)}</div>""", sidebar=sb(ask=True), side_w=200)

scene_list = studio("late-train-lyric", f"""{ehead("late-train-lyric", view=2)}
<div class="split" style="grid-template-columns:380px minmax(0,1fr)"><div class="l" style="gap:2px">""" + "".join(
    f'<div class="scn{" on" if i == 2 else ""}"><span class="num2">{i+1}</span>{thumb(k)}<div><b>{n}</b><small>{t}</small></div>{icb("more", f"More actions for {n}")}</div>'
    for i, (k, n, t, d, ln) in enumerate(SCENES)) + f"""<div style="margin-top:8px">{ghost("Add scene", "plus", kind="ghost sm")}</div></div>
<div class="r" style="padding:14px 22px;gap:14px">{frame("city", "Late train, late train", w=460, fs=19)}
<div class="mf2" style="max-width:460px">{mf("Name","City lights")}{mf("Length","0:48")}{mf("Starts","1:10")}{mf("Transition","Cut on beat")}</div>
<div class="t3" style="max-width:460px">Chorus. Skyline brightens and lines enter on the beat. 10 lines.</div>
<div style="display:flex;gap:6px">{ghost("Duplicate", "copy", kind="ghost sm")}{ghost("Ask Your Claude to rework this scene", "sparkle", kind="ghost sm")}</div></div></div>""", sidebar=sb(), side_w=200)

REQ = "Make the chorus lines enter a little earlier and use coral for the accent line"
ASK_KEEP = ('<div class="ask"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>Needs you</span>'
            '<span class="q">Keep Your Claude’s change to 6 lines?</span><span class="why">Lines enter 0.4 s earlier, with a coral underline on the chorus.</span></div>'
            '<div class="acts"><span class="ghost">Undo</span><span class="btn">Keep</span></div></div>')
ASK_CHOICE = ('<div class="ask" style="flex-direction:column;align-items:stretch;gap:10px"><span class="lab"><span class="dot amber"></span>The agent asks</span>'
              '<span class="q">Two lines are named “goodbye”. Change both, or only line 4?</span>'
              '<div style="display:flex;gap:6px;justify-content:flex-end"><span class="ghost">Line 4 only</span><span class="btn">Change both</span></div></div>')
CANVAS_FLEX = "display:flex;flex-direction:column;justify-content:flex-end;align-items:stretch;padding:10px 0 0"
ask_agent_win = studio("late-train-lyric", editor(
    f'<div style="flex:1;display:grid;place-items:center;min-height:0">{main_frame(w=400, sel=False, line="Late train, late train", kind="city")}</div>'
    f'<div class="subbar"><span class="subag">{SPIN}Chorus lines · changing 3 of 6</span></div>' + ecomp(txt=REQ, state="run"),
    insp_line(), timeline(), head=ehead("late-train-lyric", spin_st("Changing")), cstyle=CANVAS_FLEX), sidebar=sb(), side_w=200)
ask_agent = f'<div style="display:flex;flex-direction:column;gap:20px">{ask_agent_win}' + bare(f"""<div class="sgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
<div class="cmp"><h5>Ready</h5><div class="spec">same composer as Orbyn Engineering</div>{ecomp(style="margin:0")}</div>
<div class="cmp"><h5>Working</h5><div class="spec">stop keeps the version you had</div>{ecomp(txt=REQ, state="run", style="margin:0")}</div>
<div class="cmp"><h5>Needs a choice</h5><div class="spec">the agent asks before it guesses</div>{ASK_CHOICE}</div></div>""") + '</div>'

ba = studio("late-train-lyric", editor(
    f"""<div style="flex:1;display:flex;align-items:center;min-height:0;padding:0 22px"><div class="sbs" style="width:100%">
<div class="side2"><h6>Before {status("Current", "neutral", False)}</h6>{frame("city", "Late train, late train", w=250, fs=11, sel=None)}<span class="mono t3">Lines enter at 1:14.0</span></div>
<div class="side2 after"><h6>After {status("Proposed", "info", False)}</h6>{frame("city", "Late train, late train", w=250, fs=11, sel=None, extra=f'<div style="position:absolute;left:0;right:0;bottom:calc(11% - 4px);margin:auto;width:56%;height:3px;background:{CORAL}"></div>')}<span class="mono t3">Lines enter at 1:13.6, coral underline</span></div></div></div>
<div style="padding:0 22px 12px">{ASK_KEEP}</div>""",
    insp_line(), timeline(drift=()), head=ehead("late-train-lyric", status("Proposed", "info")), cstyle=CANVAS_FLEX), sidebar=sb(), side_w=200)

# =========================== 4. Preview =====================================
preview_win = studio("late-train-lyric", f"""{ehead("late-train-lyric", view=3)}
<div style="flex:1;min-height:0;background:var(--bg);display:grid;place-items:center;position:relative">{frame("city", "Late train, late train", w=720, fs=30)}
<span class="chipk" style="position:absolute;left:18px;top:14px">{ic("info")}Preview at half resolution</span></div>
<div style="padding:12px 28px 16px;display:flex;flex-direction:column;gap:10px;border-top:1px solid var(--line)">
<div class="scrub"><i style="width:34%"></i><u style="left:22%"></u><u style="left:48%"></u><u style="left:71%"></u><s style="left:calc(34% - 6px)"></s></div>
<div style="display:flex;gap:8px;align-items:center">{icb("left", "Previous scene")}{icb("pause", "Pause", on=True)}{icb("right", "Next scene")}<span class="mono" style="color:var(--t1)">01:15.4</span><span class="mono t4">/ 03:42.0</span>
{icb("refresh", "Loop", on=True)}{icb("music", "Mute audio")}<span style="margin-left:auto;display:flex;gap:8px;align-items:center"><span class="sel">Half resolution{ic("down")}</span><span class="sel">30 fps{ic("down")}</span>{icb("scan", "Full screen")}</span></div></div>""", sidebar=sb(), side_w=200)

ratios_win = studio("late-train-lyric", f"""{ehead("late-train-lyric", view=3)}
<div style="padding:10px 28px 0;display:flex;gap:8px;align-items:center">{seg(["All sizes", "16:9", "4:5", "9:16"], 0)}<span class="t3" style="margin-left:10px">Edits apply to every size. Lines reflow to fit each one.</span></div>
<div style="flex:1;min-height:0;display:flex;gap:34px;align-items:flex-end;justify-content:center;padding:10px 28px 26px;background:var(--bg);margin:10px 0 0">
<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">{frame("city", "Late train, late train", w=380, fs=16)}<b style="font-weight:500">16:9</b><span class="t3 mono">1920 × 1080 · YouTube, web</span></div>
<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">{frame("city", "Late train,<br>late train", cls="sq", w=250, fs=17)}<b style="font-weight:500">4:5</b><span class="t3 mono">1080 × 1350 · Instagram, LinkedIn</span></div>
<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">{frame("city", "Late train,<br>late train", cls="v", w=170, fs=14)}<b style="font-weight:500">9:16</b><span class="t3 mono">1080 × 1920 · Reels, Shorts</span></div>
</div>""", sidebar=sb(), side_w=200)


def safe_frame(cls, w, kind, line, top, bot, side_, label_top="Top bar", label_bot="Caption and buttons"):
    return frame(kind, line, cls=cls, w=w, fs=int(w * .075) if cls else int(w * .045), bottom=f"{bot+3}%",
                 extra=(f'<div class="unsafe" style="top:0;height:{top}%">{label_top}</div><div class="unsafe" style="bottom:0;height:{bot}%">{label_bot}</div>'
                        f'<div class="safe" style="left:{side_}%;right:{side_}%;top:{top}%;bottom:{bot}%"></div>'))


safe_win = bare(f"""<div style="display:flex;gap:34px;align-items:flex-start;flex-wrap:wrap">
<div class="cmp"><h5>9:16 · Reels and Shorts</h5><div class="spec">keep text inside the dashed box</div>{safe_frame("v", 200, "city", "Hold the door<br>for me", 14, 22, 6)}</div>
<div class="cmp"><h5>4:5 · Instagram feed</h5><div class="spec">edges crop to 1:1 in the grid</div>{safe_frame("sq", 270, "city", "Hold the door<br>for me", 6, 12, 6, "Grid crop", "Grid crop")}</div>
<div class="cmp"><h5>16:9 · TV title safe</h5><div class="spec">90 percent of the frame</div>{safe_frame("", 400, "city", "Hold the door for me", 5, 5, 5, "", "")}</div>
<div style="flex:1;min-width:240px;display:flex;flex-direction:column;gap:12px">
<div class="srow"><div class="lab2"><b>Show safe areas</b><small>Not included in exports</small></div>{tgl(True)}</div>
<div class="srow"><div class="lab2"><b>Platform: Instagram Reels</b><small>Top 14 percent, bottom 22 percent</small></div>{selv("Reels", 100)}</div>
<div class="pin" style="margin:0;max-width:none"><span class="lab"><span class="dot amber"></span>Needs you</span>Line 9 sits inside the bottom bar area in 9:16.<span class="go">{btn("Move it up", kind="btn sm")}</span></div></div>
</div>""")

# =========================== 5. Export queue ================================
def qrow(th, name, sub, prog, st, act, thcls=""):
    p = f'<div class="prog blue"><i style="width:{prog}%"></i></div><small class="t3">{prog}%</small>' if isinstance(prog, int) else f'<span class="t3">{prog}</span>'
    return (f'<div class="qrow"><div>{th}</div><div style="min-width:0"><div style="color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{name}</div><small class="t3">{sub}</small></div>'
            f'<div style="display:flex;flex-direction:column;gap:3px">{p}</div><div>{st}</div><div style="display:flex;gap:4px;justify-content:flex-end">{act}</div></div>')


Q_ROWS = [
    qrow(thumb("city"), "late-train-lyric.mp4", "MP4 · 1920 × 1080 · 30 fps · about 186 MB", 64, spin_st("Rendering"), icb("stop", "Cancel late-train-lyric.mp4")),
    qrow(thumb("city", "sq"), "late-train-lyric-4x5.mp4", "MP4 · 1080 × 1350 · 30 fps · waits for the first export", "Waiting, 1st in line", status("Queued", "info"), icb("x", "Remove late-train-lyric-4x5.mp4 from the queue")),
    qrow(thumb("city"), "late-train-lyric-9x16.mp4", "MP4 · 1080 × 1920 · 30 fps · 2nd in line", "Waiting, 2nd in line", status("Queued", "info"), icb("x", "Remove late-train-lyric-9x16.mp4 from the queue")),
    qrow(thumb("title", "sq"), "spring-launch-carousel", "6 PNG images · 1080 × 1350 · 12.4 MB", "Finished 11:42", status("Done", "ok"), icb("folder", "Show spring-launch-carousel in Finder")),
    qrow(thumb("ui"), "planner-demo.mp4", "Scene 3 needs the font Geist, which is missing on this Mac", "Stopped at 38%", status("Failed", "err"), ghost("Retry", kind="ghost sm")),
    qrow(thumb("dawn"), "late-train-teaser.gif", "GIF · 960 × 540 · 15 fps", "Stopped at 12%", status("Cancelled", "neutral"), ghost("Restart", kind="ghost sm")),
]
queue_win = studio("Export queue", f"""{ph("Export queue", "1 rendering · 2 queued", ghost("Clear finished", "trash") + ghost("Pause queue", "pause"))}
<div class="pad queue" style="gap:0"><div class="qline" style="padding:6px 4px">{ic("cpu")}Rendering on this Mac. You can keep editing while it runs.</div>{"".join(Q_ROWS)}</div>""",
                  sidebar=sb("queue", queue=3), side_w=224)

dlg_fields = f"""<div class="fld"><label>Format</label>{seg(["MP4", "PNG sequence", "SVG", "GIF"], 0)}</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px"><div class="fld"><label>Resolution</label><div class="inp"><span class="v">1920 × 1080 (16:9)</span>{ic("down")}</div></div>
<div class="fld"><label>Frame rate</label><div class="inp"><span class="v">30 fps</span>{ic("down")}</div></div></div>
<div class="fld"><label>Quality</label>{seg(["Draft", "Standard", "High"], 1)}<small class="hint">Standard: H.264, about 6 Mbps.</small></div>
<div class="fld"><label>Save to</label><div class="inp">{ic("folder")}<span class="v mono">~/Movies/Late Train/late-train-lyric.mp4</span><span class="link t3">Choose</span></div></div>
<div class="kv"><span>Estimated size</span><b>186 MB</b></div><div class="kv"><span>Estimated time on this Mac</span><b>About 6 minutes</b></div><div class="kv"><span>Free space</span><b>212 GB</b></div>"""
export_dlg = f'<div class="dlg" style="width:500px"><h4>Export late-train-lyric</h4>{dlg_fields}<div class="acts">{ghost("Cancel")}{ghost("Add to queue")}{btn("Export", "download", kind="btn accent")}</div></div>'
export_win = with_scrim(studio("late-train-lyric", editor(main_frame(), insp_line(), timeline(), head=ehead("late-train-lyric", right=icb("share", "Share review link") + btn("Export", "download", kind="btn dis"))), sidebar=sb(), side_w=200), export_dlg)

export_formats = bare(f"""<div class="sgrid" style="grid-template-columns:repeat(4,minmax(0,1fr))">
<div class="cmp"><h5>MP4</h5><div class="spec">video with sound</div><div class="cardx"><div class="mf2">{mf("Codec","H.264")}{mf("Audio","AAC 256")}</div><div class="mf2">{mf("Sizes","3 sizes")}{mf("Fps","24 to 60")}</div><small class="t3">Best for YouTube, LinkedIn and Instagram.</small></div></div>
<div class="cmp"><h5>PNG sequence</h5><div class="spec">one image per frame or slide</div><div class="cardx"><div class="mf2">{mf("Range","All")}{mf("Every","1 frame")}</div><div class="chk">{tgl()}Transparent background</div><small class="t3">Carousels export one PNG per slide.</small></div></div>
<div class="cmp"><h5>SVG</h5><div class="spec">one still, as vector shapes</div><div class="cardx"><div class="mf2">{mf("Frame","01:15.4")}{mf("Size","Full HD")}</div><div class="chk">{tgl(True)}Turn text into outlines</div><small class="t3">Animation is not kept. Use for posters and figures.</small></div></div>
<div class="cmp"><h5>GIF</h5><div class="spec">short loops, no sound</div><div class="cardx"><div class="mf2">{mf("Width","960 px")}{mf("Fps","15")}</div><div class="chk">{tgl(True)}Loop forever</div><div class="banner warn" style="padding:8px 10px">Over 15 seconds. The file may pass 40 MB.</div></div></div>
</div>""")

failed_win = studio("Export queue", f"""{ph("Export queue", "1 failed")}
<div style="display:flex;flex:1;min-height:0"><div class="pad queue" style="flex:1;gap:0;min-width:0">{Q_ROWS[0]}{Q_ROWS[4].replace('class="qrow"', 'class="qrow" style="background:var(--red-bg);border-radius:10px"')}{Q_ROWS[5]}</div>
<aside class="panel" style="width:400px"><div class="ptabs"><span class="ptab on">{ic("info")}Details</span><span class="ptab">{ic("term")}Log</span><span class="end">{icb("x", "Close details")}</span></div>
<div class="pbody" style="padding:6px 16px;gap:12px"><div class="fail">{ic("alert")}Couldn’t render planner-demo.mp4</div>
<p class="t2" style="margin:0;line-height:1.6">Scene 3 uses the font Geist, which is not installed on this Mac. The render stopped at 38 percent, after 4 minutes.</p>
<div class="term" style="background:var(--raise);border-radius:10px;padding:10px 12px"><span class="p">00:04:12</span> scene 3 · text layer “Plan your week”
<span class="er">error  font “Geist” not found</span>
<span class="p">00:04:12</span> render stopped, 0 files written</div>
<div style="display:flex;gap:6px">{btn("Retry", "refresh")}{ghost("Install the font", "download")}{ghost("Copy log", "copy")}</div>
<small class="t3">Retry starts again from scene 3. Finished scenes are kept in the cache.</small></div></aside></div>""", sidebar=sb("queue", queue=3), side_w=224)

disk_dlg = f"""<div class="dlg" style="width:460px"><h4 style="display:flex;gap:8px;align-items:center">{ic("alert", style="color:var(--red)")}Not enough disk space</h4>
<p>late-train-lyric.mp4 needs about 4.2 GB while it renders. “Macintosh HD” has 1.1 GB free. Nothing was written.</p>
<div class="fld"><div class="meter"><i style="width:92%;background:var(--red)"></i></div><small class="err" style="color:var(--t3)">Disk 92 percent full · 1.1 GB free of 460 GB</small></div>
<div class="kv"><span>Render cache you can clear</span><b>3.1 GB</b></div>
<div class="acts">{ghost("Cancel export")}{ghost("Clear render cache")}{btn("Choose another folder", "folder")}</div></div>"""
disk_win = with_scrim(studio("Export queue", f"""{ph("Export queue", "1 failed")}<div class="pad queue" style="gap:0">{Q_ROWS[0].replace(spin_st("Rendering"), status("Failed", "err")).replace('<div class="prog blue"><i style="width:64%"></i></div><small class="t3">64%</small>', '<span class="t3">Stopped at 64%</span>').replace(icb("stop", "Cancel late-train-lyric.mp4"), ghost("Retry", kind="ghost sm"))}{Q_ROWS[1]}{Q_ROWS[2]}</div>""", sidebar=sb("queue", queue=3), side_w=224, style="height:520px"), disk_dlg)

done_dlg = f"""<div class="dlg" style="width:460px"><h4 style="display:flex;gap:8px;align-items:center">{ic("check2")}late-train-lyric.mp4 is ready</h4>
<div style="display:flex;gap:12px">{thumb("city")}<div style="flex:1"><div class="kv"><span>Length</span><b>3:42</b></div><div class="kv"><span>Size</span><b>184 MB</b></div></div></div>
<div class="kv"><span>Saved to</span><b class="mono">~/Movies/Late Train</b></div><div class="kv"><span>Took</span><b>5 min 48 s</b></div>
<div class="acts">{ghost("Copy path", "copy")}{ghost("Create review link", "link")}{btn("Show in Finder", "folder")}</div></div>"""
done_win = with_scrim(studio("Export queue", f"""{ph("Export queue", "1 done")}<div class="pad queue" style="gap:0">{Q_ROWS[0].replace(spin_st("Rendering"), status("Done", "ok")).replace('<div class="prog blue"><i style="width:64%"></i></div><small class="t3">64%</small>', '<span class="t3">Finished 12:09</span>').replace(icb("stop", "Cancel late-train-lyric.mp4"), icb("folder", "Show late-train-lyric.mp4 in Finder"))}{Q_ROWS[3]}</div>""", sidebar=sb("queue"), side_w=224, style="height:480px"), done_dlg)

# =========================== 6. Social posts ================================
POST = ("Planner 1.0 is out today.\n\nIt started as a to-do list I kept on a train. Eight months later it is a calendar, a task list "
        "and a quiet agent that moves things when plans change.\n\nSix slides on what is in it, and what I left out on purpose.")


def feed_card(platform, text, img, cls="sq", w=300, clamp=True):
    names = {"LinkedIn": ("Sam Rivera", "Founder, Orbyn Planner · now", ["Like", "Comment", "Repost", "Send"]),
             "X": ("Sam Rivera", "@samrivera · now", ["Reply", "Repost", "Like", "Share"]),
             "Instagram": ("samrivera", "Orbyn Planner", ["Like", "Comment", "Send", "Save"]),
             "Threads": ("samrivera", "now", ["Like", "Reply", "Repost", "Share"])}[platform]
    body = text.replace("\n\n", "<br><br>")
    mh = "max-height:6.4em;overflow:hidden;" if clamp else ""
    more = '<div style="padding:0 14px 8px;color:var(--t3);font-size:12.5px">…more</div>' if clamp and platform == "LinkedIn" else ""
    return (f'<div class="feed" style="width:{w}px"><div class="fh">{avatar("SR", "#3f3f46", 34)}<div><b style="font-weight:500;color:var(--t1)">{names[0]}</b><div class="t3" style="font-size:12px">{names[1]}</div></div></div>'
            f'<div class="fb" style="{mh}">{body}</div>{more}<div class="fi" style="aspect-ratio:{"4/5" if cls=="sq" else "16/9"}">{img}</div>'
            f'<div class="ff">' + "".join(f"<span>{x}</span>" for x in names[2]) + '</div></div>')


cover = slide("1", "Planner 1.0", NAVY, CREAM, w=300, fs=34).replace('class="sl"', 'class="sl" ').replace("aspect-ratio:4/5;", "")
cover = f'<span class="sl" style="width:100%;aspect-ratio:4/5;border-radius:0;box-shadow:none;background:{NAVY}"><div style="position:absolute;right:-10%;top:-6%;width:50%;aspect-ratio:1;border-radius:50%;background:{CORAL}"></div><span style="position:absolute;left:9%;right:9%;bottom:20%;color:{CREAM};font-weight:500;font-size:34px;line-height:1.1;letter-spacing:-.02em">Planner 1.0<br>is out today</span></span>'


def plat_pills(on=0):
    return '<span style="display:flex;gap:6px">' + "".join(f'<span class="pill{" on" if i == on else ""}">{n}</span>' for i, n in enumerate(["LinkedIn", "X", "Instagram", "Threads"])) + '</span>'


social_composer = studio("Social posts", f"""{ph("Launch post", "Draft", ghost("Save draft") )}
<div style="display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:26px;padding:6px 28px 18px;min-height:0">
<div style="display:flex;flex-direction:column;gap:12px;min-width:0">
<div style="display:flex;align-items:center;gap:10px">{plat_pills(0)}<span class="chipk" style="margin-left:auto">{ic("user")}In Sam’s voice</span></div>
<div class="inp tarea" style="min-height:230px;line-height:1.65;display:block;border:1px solid var(--line2);border-radius:12px;padding:12px 14px;color:var(--t1)">{POST.replace(chr(10)+chr(10), "<br><br>")}<span class="caret"></span></div>
<div style="display:flex;align-items:center;gap:10px"><span class="mono t3">Characters 233 of 3,000</span><div class="meter" style="flex:1;max-width:160px"><i style="width:8%"></i></div>{status("Fits", "ok")}</div>
<div style="display:flex;gap:6px">{ghost("Make it shorter", "sparkle", kind="ghost sm")}{ghost("Try another opening", "refresh", kind="ghost sm")}{ghost("Add the carousel", "image", kind="ghost sm")}</div>
<div class="banner">{ic("info")}<span><b style="font-weight:500">You publish this yourself.</b> Studio copies the text and exports the images. It never posts for you.</span></div>
<div style="display:flex;gap:8px">{btn("Copy text", "copy")}{ghost("Export images", "download")}</div></div>
<div style="display:flex;flex-direction:column;gap:8px;align-items:center"><div class="lbl" style="align-self:flex-start">Preview in a LinkedIn feed</div>{feed_card("LinkedIn", POST, cover, w=262)}</div></div>""", sidebar=sb("social"), side_w=224)

post_X = "Planner 1.0 is out today. It started as a to-do list I kept on a train, and it is now a calendar, a task list and a quiet agent that moves things when plans change. Six slides on what is in it, and what I left out on purpose. Free on one device, Plus to sync across your Mac, phone and web, with the agent running on your own Claude or Codex."
counts = bare(f"""<div class="sgrid" style="grid-template-columns:repeat(4,minmax(0,1fr))">
<div class="cmp"><h5><span class="pv"><span class="pl" style="background:var(--sel)">in</span>LinkedIn</span></h5><div class="cardx"><span class="mono" style="color:var(--t1)">233 / 3,000</span><div class="meter"><i style="width:8%"></i></div>{status("Fits", "ok")}<small class="t3">First 210 characters show before “more”.</small></div></div>
<div class="cmp"><h5><span class="pv"><span class="pl" style="background:var(--sel)">X</span>X</span></h5><div class="cardx cardx red"><span class="mono" style="color:var(--red)">{len(post_X)} / 280</span><div class="meter"><i style="width:100%;background:var(--red)"></i></div>{status("Too long", "err")}<small class="t3">{len(post_X)-280} characters over. Shorten, or split into a thread of two.</small><div style="display:flex;gap:6px">{ghost("Shorten", "sparkle", kind="ghost sm")}{ghost("Split into thread", kind="ghost sm")}</div></div></div>
<div class="cmp"><h5><span class="pv"><span class="pl" style="background:var(--sel)">Ig</span>Instagram</span></h5><div class="cardx"><span class="mono" style="color:var(--t1)">233 / 2,200</span><div class="meter"><i style="width:11%"></i></div>{status("Fits", "ok")}<small class="t3">Up to 10 slides. 4:5 works best.</small></div></div>
<div class="cmp"><h5><span class="pv"><span class="pl" style="background:var(--sel)">Th</span>Threads</span></h5><div class="cardx"><span class="mono" style="color:var(--t1)">233 / 500</span><div class="meter"><i style="width:47%"></i></div>{status("Fits", "ok")}<small class="t3">Up to 20 images or videos.</small></div></div>
</div>""")

carousel_slides = [("1", "Planner 1.0", NAVY, CREAM), ("2", "One list for the whole day", CREAM, NAVY), ("3", "Plans that move with you", CORAL, NAVY),
                   ("4", "Calm by default", TEAL, CREAM), ("5", "Your data stays yours", NAVY, SAND), ("6", "Get it today", CREAM, NAVY)]


def big_slide(w=270):
    return f'<span class="sl" style="width:{w}px;background:{CREAM}"><div style="position:absolute;right:-10%;top:-6%;width:46%;aspect-ratio:1;border-radius:50%;background:{CORAL}"></div><span style="position:absolute;left:9%;right:9%;bottom:20%;color:{NAVY};font-weight:500;font-size:{int(w*.115)}px;line-height:1.12;letter-spacing:-.01em">One list for<br>the whole day</span><i>2</i></span>'


carousel_win = studio("Social posts", f"""{ph("Launch carousel", "6 slides", ghost("Add slide", "plus") + btn("Export 6 images", "download", kind="btn accent"))}
<div style="display:grid;grid-template-columns:minmax(0,1fr) 270px;min-height:0;flex:1"><div style="display:flex;flex-direction:column;gap:16px;align-items:center;padding:8px 28px;background:var(--bg);margin:6px 0 0">
{big_slide(250)}
<div class="strip">""" + "".join(f'<span style="display:flex;flex-direction:column;gap:6px;align-items:center">{slide(n, t, bg, fg, w=82).replace("class=" + chr(34) + "sl" + chr(34), "class=" + chr(34) + "sl" + (" on" if n == "2" else "") + chr(34))}</span>' for n, t, bg, fg in carousel_slides) + f"""</div></div>
<aside class="panel" style="width:270px"><div class="ptabs"><span class="ptab on">{ic("image")}Slide 2</span><span class="end">{icb("copy", "Duplicate slide")}{icb("trash", "Delete slide")}</span></div>
<div class="pbody" style="padding:6px 14px;gap:10px"><div class="fld"><label>Headline</label><div class="inp"><span class="v">One list for the whole day</span></div></div>
<div class="fld"><label>Body</label><div class="inp tarea" style="min-height:70px"><span class="ph">Optional line under the headline</span></div></div>
<div class="fld"><label>Background</label><div style="display:flex;gap:8px">{"".join(swatch(h, n, on=(n=="Cream")) for n, h in PALETTE)}</div></div>
<div class="banner">{ic("info")}Slides keep the same layout across sizes.</div></div></aside></div>""", sidebar=sb("social"), side_w=200)

feeds = bare(f"""<div class="sgrid" style="grid-template-columns:repeat(2,minmax(0,380px));justify-content:start">
<div class="cmp"><h5>LinkedIn</h5>{feed_card("LinkedIn", POST, cover.replace("34px", "30px"), w=380)}</div>
<div class="cmp"><h5>X</h5>{feed_card("X", "Planner 1.0 is out today. It started as a to-do list I kept on a train. Six slides on what is in it.", art("title"), cls="wide", w=380, clamp=False)}</div>
<div class="cmp"><h5>Instagram</h5>{feed_card("Instagram", "Planner 1.0 is out today. Six slides on what is in it, and what I left out on purpose.", cover.replace("34px", "30px"), w=380, clamp=False)}</div>
<div class="cmp"><h5>Threads</h5>{feed_card("Threads", "Planner 1.0 is out today. It started as a to-do list I kept on a train.", cover.replace("34px", "30px"), w=380, clamp=False)}</div>
</div>""")


def pbadge(n):
    return f'<span class="pv"><span class="pl" style="background:var(--sel)">{n[:2] if n != "X" else "X"}</span>{ {"in": "LinkedIn", "X": "X", "Ig": "Instagram", "Th": "Threads"}[n] }</span>'


def draft_row(title, sub, pl, st, when):
    return (f'<div class="tr" style="grid-template-columns:minmax(0,1fr) 140px 110px 120px 40px"><div style="min-width:0"><div style="color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{title}</div><small class="t3">{sub}</small></div>'
            f'{pbadge(pl)}<span>{st}</span><span class="t3">{when}</span>{icb("more", f"More actions for {title}")}</div>')


drafts_win = studio("Social posts", f"""{ph("Social posts", "5 drafts", btn("New post", "plus"))}
<div class="filters"><span class="pill on">All</span><span class="pill">Draft</span><span class="pill">Ready</span><span class="pill">Copied</span></div>
<div class="pad"><div class="tbl"><div class="tr h" style="grid-template-columns:minmax(0,1fr) 140px 110px 120px 40px"><span>Post</span><span>Platform</span><span>Status</span><span>Edited</span><span></span></div>
{draft_row("Launch post: Planner 1.0", "233 characters · carousel of 6 slides", "in", status("Draft", "neutral"), "Today 11:20")}
{draft_row("Launch post, short", "312 characters · over the limit by 32", "X", status("Draft", "neutral"), "Today 11:24")}
{draft_row("Behind the lyric video", "Late Train · 9:16 clip", "Ig", status("Ready", "ok"), "Yesterday")}
{draft_row("Why I built a planner on a train", "412 characters", "Th", status("Copied", "info", False), "Mon")}
{draft_row("Late Train is out", "Link and cover image", "in", status("Exported", "ok"), "3 Nov")}
</div></div>""", sidebar=sb("social"), side_w=224)

# =========================== 7. Library and assets ==========================
def lib_tabs(on):
    return '<div class="tabs2">' + "".join(f'<span class="tab2{" on" if i == on else ""}">{n}</span>' for i, n in enumerate(["Projects", "Brand kit", "Audio", "Templates"])) + '</div>'


def pcard(kind, name, sub, st, cls="", extra=""):
    return (f'<div class="pcard {cls}">{frame(kind, w=None, style="width:100%;border-radius:0;box-shadow:none")}'
            f'<div class="pb"><b>{name}</b><small>{sub}</small><div>{st}</div></div></div>')


projects_grid = studio("Library", f"""{ph("Library", "8 projects", btn("New project", "plus"))}{lib_tabs(0)}
<div class="filters" style="padding-top:12px"><span class="pill on">All</span><span class="pill">Lyric videos</span><span class="pill">Motion films</span><span class="pill">Product demos</span><span class="pill">Social</span>
<span class="search" style="margin-left:auto;width:220px;margin-bottom:0">{ic("search")}Search library</span></div>
<div class="pad"><div class="grid4">
{pcard("city", "late-train-lyric", "Lyric video · 3:42 · edited today", status("Editing", "neutral"))}
{pcard("title", "spring-launch-carousel", "Social post · 6 slides · edited today", status("Draft", "neutral"))}
{pcard("ui", "planner-demo", "Product demo · 1:20 · edited yesterday", status("Needs you", "warn"))}
{pcard("dawn", "city-lines-motion", "Motion film · 0:45 · 5 Nov", status("Shared", "info", False))}
{pcard("tunnel", "late-train-teaser", "Lyric video · 0:15 · 4 Nov", spin_st("Rendering"))}
{pcard("platform", "tour-dates-post", "Social post · 3 slides · 2 Nov", status("Exported", "ok"))}
{pcard("window", "release-countdown", "Motion film · 0:30 · 30 Oct", status("Exported", "ok"))}
{pcard("outro", "year-in-review", "Motion film · 1:05 · 21 Oct", status("Failed", "err"))}
</div></div>""", sidebar=sb("lib"), side_w=224)

brand_win = studio("Library", f"""{ph("Library", "Brand kit: Late Train", ghost("Duplicate kit", "copy"))}{lib_tabs(1)}
<div class="pad" style="gap:18px;padding-top:16px"><div class="sgrid" style="grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:28px">
<div><div class="bh"><b>Palette</b><span>6 colours</span></div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px">{"".join(f'<div style="display:flex;flex-direction:column;gap:6px">{swatch(h, n).replace("swatch", "swatch lg")}<b style="font-weight:500;color:var(--t1)">{n}</b><span class="mono t3">{h.upper()}</span></div>' for n, h in PALETTE)}</div>
<div style="margin-top:12px">{ghost("Add colour", "plus", kind="ghost sm")}{ghost("Read from logo", "image", kind="ghost sm")}</div></div>
<div style="display:flex;flex-direction:column;gap:18px"><div><div class="bh"><b>Fonts</b></div>
<div class="srow"><div class="lab2"><b style="font-size:22px;letter-spacing:-.01em">Geist</b><small>Headlines and lyrics · Medium</small></div>{selv("Replace", 90)}</div>
<div class="srow"><div class="lab2"><b style="font-family:var(--mono)">JetBrains Mono</b><small>Credits and time codes · Regular</small></div>{selv("Replace", 90)}</div></div>
<div><div class="bh"><b>Logo</b></div><div style="display:flex;gap:12px"><div class="tile" style="width:150px;background:{NAVY}"><svg viewBox="0 0 80 40" width="80" aria-hidden="true"><circle cx="20" cy="20" r="14" fill="none" stroke="{CREAM}" stroke-width="3"/><circle cx="20" cy="20" r="5" fill="{CORAL}"/><rect x="42" y="16" width="30" height="8" rx="4" fill="{CREAM}"/></svg></div>
<div class="tile" style="width:150px;background:{CREAM}"><svg viewBox="0 0 80 40" width="80" aria-hidden="true"><circle cx="20" cy="20" r="14" fill="none" stroke="{NAVY}" stroke-width="3"/><circle cx="20" cy="20" r="5" fill="{CORAL}"/><rect x="42" y="16" width="30" height="8" rx="4" fill="{NAVY}"/></svg></div></div>
<div style="margin-top:10px;display:flex;gap:6px">{ghost("Replace logo", "image", kind="ghost sm")}<span class="t3" style="align-self:center">logo-sam.svg · used in 4 projects</span></div></div></div></div></div>""", sidebar=sb("lib"), side_w=224)


def audio_row(name, dur, bpm, used, seed, lyr=None):
    ly = status("Lyrics", "ok") if lyr else '<span class="t4">No lyrics</span>'
    return (f'<div class="tr" style="grid-template-columns:34px minmax(0,1fr) 200px 70px 70px 90px 34px"><span>{icb("play", f"Play {name}", fill=True)}</span><span style="color:var(--t1)">{name}</span>'
            f'<div class="wvbox" style="height:26px">{wave(60, seed)}</div><span class="mono t3">{dur}</span><span class="mono t3">{bpm}</span><span class="t3">{used}</span>{icb("more", f"More actions for {name}")}</div>')


audio_win = studio("Library", f"""{ph("Library", "5 audio files", btn("Add audio", "plus"))}{lib_tabs(2)}
<div class="pad" style="padding-top:12px"><div class="drop" style="min-height:70px;flex-direction:row;gap:10px">{ic("download")}<span>Drop audio here. Studio finds the tempo and the quiet parts.</span></div>
<div class="tbl"><div class="tr h" style="grid-template-columns:34px minmax(0,1fr) 200px 70px 70px 90px 34px"><span></span><span>Name</span><span>Waveform</span><span>Length</span><span>Tempo</span><span>Used in</span><span></span></div>
{audio_row("late-train-master.wav", "3:42", "96 BPM", "2 projects", 1.0)}
{audio_row("late-train-instrumental.wav", "3:42", "96 BPM", "1 project", 1.7)}
{audio_row("planner-demo-bed.mp3", "1:20", "110 BPM", "1 project", 2.4)}
{audio_row("city-ambience.wav", "2:10", "none", "1 project", 3.3)}
{audio_row("tour-dates-sting.m4a", "0:08", "128 BPM", "1 project", 4.1)}
</div></div>""", sidebar=sb("lib"), side_w=224)

templates_win = studio("Library", f"""{ph("Library", "Templates and built-in skills")}{lib_tabs(3)}
<div class="pad" style="gap:16px;padding-top:14px"><div class="grid4">
<div class="pcard">{frame("platform", w=None, style="width:100%;border-radius:0;box-shadow:none")}<div class="pb"><b>Lyric video</b><small>Line by line, on the beat</small>{btn("Use", kind="btn sm")}</div></div>
<div class="pcard">{frame("dawn", w=None, style="width:100%;border-radius:0;box-shadow:none")}<div class="pb"><b>Motion film</b><small>Short story in flat shapes</small>{btn("Use", kind="btn sm")}</div></div>
<div class="pcard">{frame("ui", w=None, style="width:100%;border-radius:0;box-shadow:none")}<div class="pb"><b>Product demo</b><small>Cursor walkthrough</small>{btn("Use", kind="btn sm")}</div></div>
<div class="pcard">{frame("title", w=None, style="width:100%;border-radius:0;box-shadow:none")}<div class="pb"><b>Carousel</b><small>6 slides, 4:5</small>{btn("Use", kind="btn sm")}</div></div></div>
<div class="bh"><b>Built-in skills</b><span>Your agent uses these. You never have to name them.</span></div>
<div class="skl" style="grid-template-columns:repeat(2,minmax(0,1fr))">
<div class="skc"><b>technical-illustration</b><span>Motion films, lyric videos and figures drawn from code.</span></div>
<div class="skc"><b>motion-match</b><span>Measures how something moves and matches it.</span></div>
<div class="skc"><b>product-illustration</b><span>Interface mock-ups and cursor demos.</span></div>
<div class="skc"><b>social-preview</b><span>Feed previews and carousels. Nothing is posted for you.</span></div></div></div>""", sidebar=sb("lib"), side_w=224)

# =========================== 8. Settings ====================================
def set_side(on):
    names = [("General", "gear"), ("Agent", "agent"), ("Rendering", "cpu"), ("Storage and sharing", "globe"), ("Account and plan", "user"), ("Connected apps", "plug")]
    items = [dict(label="Back to projects", icon="left"), '<div class="grp">Settings</div>'] + [dict(label=n, icon=i, on=(n == on)) for n, i in names]
    return side(items, search="Search settings")


def set_win(on, sub, body, **kw):
    return studio("Settings", f'{ph(on, sub)}<div class="pad" style="max-width:720px;gap:6px">{body}</div>', sidebar=set_side(on), side_w=224, **kw)


set_general = set_win("General", "Applies to this Mac", f"""
{srow("Theme", "Follows your Mac unless you choose", seg(["System", "Light", "Dark", "Dim"], 0))}
{srow("Project folder", "Where new projects and exports are saved", selv("~/Movies/Orbyn Studio", 210))}
{srow("Default starting kind", "What New project opens with", selv("Lyric video", 150))}
{srow("Reopen the last project", "When Studio starts", tgl(True))}
{srow("Tell me when an export finishes", "A notification, only while Studio is closed or in the background", tgl(True))}
{srow("Reduce motion", "Stops spinners and previews from animating in the interface", tgl())}
{srow("Language", "", selv("English", 150))}""")

set_agent = set_win("Agent", "Studio uses your own account", f"""
<div class="cardx" style="flex-direction:row;align-items:center;gap:14px"><span class="mini-ap" style="width:36px;height:36px">{ic("agent", sm=False)}</span><div style="flex:1"><b style="font-weight:500;color:var(--t1)">Your Claude</b><div class="t3">Signed in as sam@samrivera.dev · found at /usr/local/bin/claude</div></div>{status("Connected", "ok")}{ghost("Switch to Codex")}{ghost("Disconnect")}</div>
{srow("Model", "You choose. Studio asks your agent for this model and never swaps it", selv("Claude Sonnet 5.5", 190))}
{srow("Effort", "Higher effort plans better and uses more of your allowance", selv("Medium", 150))}
{srow("Ask before big changes", "Show a before and after for edits that touch more than 5 lines", tgl(True))}
<div class="banner" style="margin-top:14px">{ic("info")}<span><b style="font-weight:500">Usage.</b> Studio counted 42 requests on this Mac this month. Your Claude plan’s own limits apply, and Orbyn does not resell or meter model access.</span></div>""")

set_render = set_win("Rendering", "Runs on this Mac, online or offline", f"""
{srow("Graphics", "Used for previews and for encoding", selv("Apple M3 Pro (recommended)", 230))}
{srow("Use the GPU to encode video", "Faster. Turn off if exports show glitches", tgl(True))}
{srow("Parallel renders", "More than one slows the Mac while you edit", selv("1", 80))}
{srow("Preview quality", "Full quality is used for export either way", seg(["Quarter", "Half", "Full"], 1))}
<div class="srow"><div class="lab2"><b>Render cache</b><small>Finished scenes kept so a retry starts fast · ~/Library/Caches/Orbyn Studio</small><div class="meter" style="margin-top:6px;max-width:260px"><i style="width:42%"></i></div><small>8.4 GB of 20 GB</small></div>{ghost("Clear cache", "trash")}</div>""")

set_storage = set_win("Storage and sharing", "Pro", f"""
<div class="cardx" style="gap:8px"><div style="display:flex;align-items:center;gap:10px"><b style="font-weight:500;color:var(--t1)">Cloud storage</b>{status("Pro", "beta", False)}<span class="t3" style="margin-left:auto">18.2 GB of 100 GB</span></div><div class="meter"><i style="width:18%"></i></div><small class="t3">Projects stay on this Mac. Cloud copies are encrypted before upload.</small></div>
<div class="bh" style="margin-top:12px"><b>Review links</b><span>2 active</span></div>
<div class="srow"><div class="lab2"><b>late-train-lyric.mp4</b><small class="mono">studio.orbyn.dev/r/k7p2-late-train</small></div>{status("Active", "ok")}<span class="t3">Expires in 6 days</span>{icb("copy", "Copy link for late-train-lyric")}{icb("trash", "Revoke link for late-train-lyric")}</div>
<div class="srow"><div class="lab2"><b>planner-demo.mp4</b><small class="mono">studio.orbyn.dev/r/m3x9-planner</small></div>{status("Active", "ok")}<span class="t3">Expires in 1 day</span>{icb("copy", "Copy link for planner-demo")}{icb("trash", "Revoke link for planner-demo")}</div>
<div class="bh" style="margin-top:12px"><b>New review link</b></div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px"><div class="fld"><label>File</label><div class="inp"><span class="v">spring-launch-carousel</span>{ic("down")}</div></div><div class="fld"><label>Link expires</label><div class="inp"><span class="v">In 7 days</span>{ic("down")}</div></div></div>
<div class="srow" style="border-top:0"><div class="lab2"><b>Let viewers comment</b><small>Comments are stamped with the time in the film</small></div>{tgl(True)}</div>
<div style="display:flex;gap:8px">{btn("Create review link", "link")}</div>""")

set_account = set_win("Account and plan", "sam@samrivera.dev", f"""
<div class="grid3" style="margin-bottom:8px"><div class="price"><h6>Free</h6><div class="amt">$0</div><ul><li>{ic("check2")}Everything, rendered on this Mac</li><li>{ic("check2")}MP4, PNG and SVG export</li></ul></div>
<div class="price on"><h6 style="display:flex;gap:8px;align-items:center">Pro {status("Current", "ok", False)}</h6><div class="amt">$12 <small>a month</small></div><ul><li>{ic("check2")}100 GB cloud storage</li><li>{ic("check2")}Review links with comments</li><li>{ic("check2")}Shared with all Orbyn apps</li></ul></div>
<div class="price"><h6>Plus</h6><div class="amt">$4 <small>a month</small></div><ul><li>{ic("check2")}Planner and Notes sync</li><li>{ic("check2")}Studio stays on this Mac</li></ul></div></div>
{srow("Renews", "Billed to the card ending 4242", "<span class='t2'>3 December 2026</span>")}
{srow("Devices", "MacBook Pro (this Mac), iPhone", ghost("Manage devices"))}
{srow("Sign out", "Projects stay on this Mac", ghost("Sign out"))}""")

set_apps = set_win("Connected apps", "One account across Orbyn", f"""
{srow("Orbyn Planner", "Can see: task titles and due dates, so a project can link to a task", status("Connected", "ok") + ghost("Revoke"))}
{srow("Orbyn Engineering", "Can see: your skills library, so Studio and Engineering share built-in skills", status("Connected", "ok") + ghost("Revoke"))}
{srow("Orbyn Notes", "Not installed. Link a note to a film once Notes is on this Mac", status("Planned", "planned") + ghost("Learn more"))}
<div class="banner" style="margin-top:14px">{ic("shield")}<span>Each app sees only what you allow. Every access is written to the activity log in your account.</span><div class="end">{ghost("Open activity log", kind="ghost sm")}</div></div>""")

# =========================== 9. States ======================================
def state_card(icon, title, text, action, kind=""):
    return f'<div class="cardx {kind} bigstate">{icon}<b>{title}</b><p>{text}</p>{action}</div>'


states_basic = bare(f"""<div class="sgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
{state_card(ic("film", sm=False), "No projects yet", "Start from a prompt and an audio file.", btn("New project", "plus"))}
{state_card('<i class="spin"></i>', "Loading your library", "Reading 8 projects from this Mac.", '<span class="skel" style="width:90%"></span><span class="skel" style="width:60%"></span>')}
{state_card(ic("alert", style="color:var(--red)", sm=False), "Couldn’t open planner-demo", "The project file has a scene that Studio can’t read. Your original is untouched.", ghost("Open a backup"), "red")}
{state_card(ic("cloudoff", sm=False), "You’re offline", "Editing and rendering keep working. Review links and cloud copies wait until you’re back.", ghost("See what is waiting"))}
{state_card(ic("agent", sm=False, style="color:var(--amber)"), "Your Claude isn’t available", "Studio can’t reach it. Edit by hand and render as usual, or reconnect.", btn("Reconnect"), "amber")}
{state_card(ic("files", sm=False, style="color:var(--red)"), "Can’t find late-train-lyric", "The file was moved or is on a drive that is not connected.", btn("Locate file", "folder"), "red")}
</div>""")

offline_win = studio("Export queue", f"""{ph("Export queue", "Offline", ghost("Pause queue", "pause"))}
<div class="pad queue" style="gap:8px"><div class="banner">{ic("cloudoff")}<span><b style="font-weight:500">You’re offline.</b> Rendering and editing keep working. Syncing and review links wait until you’re back.</span></div>
<div>{Q_ROWS[0]}{Q_ROWS[1]}</div>
<div class="bh" style="margin-top:8px"><b>Waiting for a connection</b><span>3 items</span></div>
<div class="srow"><div class="lab2"><b>Sync 3 changes to cloud storage</b><small>late-train-lyric, spring-launch-carousel</small></div>{status("Waiting", "neutral")}</div>
<div class="srow"><div class="lab2"><b>Create review link for late-train-lyric.mp4</b><small>Needs a connection to publish the link</small></div>{status("Waiting", "neutral")}{btn("Create review link", kind="btn dis sm")}</div>
<div class="srow"><div class="lab2"><b>Plan scenes with Your Claude</b><small>Your agent needs a connection to answer</small></div>{status("Waiting", "neutral")}</div></div>""",
                  sidebar=sb("queue", queue=3, agent=("Your Claude", "Offline")), side_w=224)

agent_down_win = studio("late-train-lyric", editor(
    f'<div style="flex:1;display:grid;place-items:center;min-height:0">{main_frame(w=400, sel=False, line="Late train, late train", kind="city")}</div>'
    + ecomp(phd="Write a message", send_off=True, banner=f'<div class="banner warn" style="margin:-4px 0 0">{ic("agent")}<span>Your Claude is signed out. You can still edit and export.</span><div class="end">{btn("Sign in", kind="btn sm")}</div></div>'),
    insp_line(), timeline(), head=ehead("late-train-lyric", status("Saved", "ok")), cstyle=CANVAS_FLEX), sidebar=sb(agent=("Your Claude", "Signed out")), side_w=200)

missing_dlg = f"""<div class="dlg" style="width:470px"><h4 style="display:flex;gap:8px;align-items:center">{ic("alert", style="color:var(--red)")}Can’t find late-train-lyric</h4>
<p>The project file was moved, renamed or is on a drive that is not connected. Your exports are not affected.</p>
<div class="mono t3" style="background:var(--raise);border-radius:8px;padding:8px 10px">~/Movies/Late Train/late-train-lyric.orbyn</div>
<div class="acts">{ghost("Remove from library", style="color:var(--red)")}{btn("Locate file", "folder")}</div></div>"""
missing_win = with_scrim(studio("Library", f"""{ph("Library", "8 projects")}{lib_tabs(0)}<div class="pad" style="padding-top:12px"><div class="grid4">
{pcard("city", "late-train-lyric", "File missing", status("Missing", "err"), cls="miss")}{pcard("title", "spring-launch-carousel", "Social post · 6 slides", status("Draft", "neutral"))}{pcard("ui", "planner-demo", "Product demo · 1:20", status("Needs you", "warn"))}{pcard("dawn", "city-lines-motion", "Motion film · 0:45", status("Shared", "info", False))}</div></div>""", sidebar=sb("lib"), side_w=224, style="height:520px"), missing_dlg)

# =========================== 10. Layouts ====================================
def web_comment(init, name, t, text, bg):
    return f'<div class="cmt">{avatar(init, bg, 26)}<div><b>{name}</b> <span class="tcode">{t}</span><p>{text}</p></div></div>'


web_review = win("", f"""<div class="snb"><b><span class="mini-ap" style="width:22px;height:22px;border-radius:6px">{ic("film")}</span>Orbyn Studio</b><span class="t3">late-train-lyric.mp4 · shared by Sam</span>
<span class="end">{status("Expires in 6 days", "neutral", False)}{ghost("Download", "download", kind="ghost sm")}</span></div>
<div style="display:grid;grid-template-columns:minmax(0,1fr) 360px;min-height:0;flex:1"><div style="padding:20px 28px;display:flex;flex-direction:column;gap:12px;background:var(--bg);align-items:center">{frame("city", "Hold the door for me", w=620, fs=26)}
<div style="width:620px;display:flex;flex-direction:column;gap:8px"><div class="scrub"><i style="width:23%"></i><u style="left:23%;background:var(--t1)"></u><u style="left:41%"></u><u style="left:78%"></u><s style="left:calc(23% - 6px)"></s></div>
<div style="display:flex;gap:8px;align-items:center">{icb("pause", "Pause", on=True)}<span class="mono" style="color:var(--t1)">00:52</span><span class="mono t4">/ 03:42</span><span style="margin-left:auto">{icb("scan", "Full screen")}</span></div></div></div>
<aside style="border-left:1px solid var(--line);padding:16px 18px;display:flex;flex-direction:column;gap:6px;min-height:0"><div class="bh" style="padding-top:0"><b>Comments</b><span>3 so far</span></div>
{web_comment("MK", "Maya", "00:52", "The lamp flicker here is lovely. Could the line land a beat later?", "#16a34a")}
{web_comment("DO", "Dev", "01:23", "Chorus feels bright. Keep it.", "#a855f7")}
{web_comment("MK", "Maya", "02:54", "The sun is a little hot against the cream title.", "#16a34a")}
<div style="margin-top:auto;display:flex;flex-direction:column;gap:8px"><div class="fld"><label>Your name</label><div class="inp"><span class="v">Maya</span></div></div>
<div class="fld focus"><label>Comment at <span class="tcode">00:52</span></label><div class="inp tarea" style="min-height:60px"><span class="ph">Say what you see</span></div></div>
<div style="display:flex;gap:8px;align-items:center"><span class="t4" style="font-size:11.5px">No account needed</span><span style="margin-left:auto">{btn("Post comment")}</span></div></div></aside></div>""",
                url="studio.orbyn.dev/r/k7p2-late-train", style="height:640px")

expired = win("", f"""<div class="public" style="gap:12px"><span class="mini-ap" style="background:var(--raise);color:var(--t2)">{ic("clock", sm=False)}</span><h4 style="font-size:22px">This review link has expired</h4><p>Links to late-train-lyric.mp4 stop working after 7 days. Ask Sam for a new link.</p>{ghost("Email Sam")}</div>""", url="studio.orbyn.dev/r/k7p2-late-train", style="width:560px;height:360px")
processing = win("", f"""<div class="public" style="gap:12px"><i class="spin"></i><h4 style="font-size:22px">Sam is still uploading this film</h4><p>The video is not ready to watch yet. This page updates by itself.</p></div>""", url="studio.orbyn.dev/r/m3x9-planner", style="width:560px;height:360px")
web_states = f'<div style="display:flex;gap:24px;flex-wrap:wrap">{expired}{processing}</div>'

p_queue = phone("Export queue", "1 rendering · 2 queued", f"""<div class="prow">{thumb("city")}<div style="min-width:0"><b>late-train-lyric.mp4</b><small>1920 × 1080 · 2 min left</small><div class="prog blue" style="margin-top:6px"><i style="width:64%"></i></div></div>{spin_st("Rendering")}</div>
<div class="prow">{thumb("city", "sq")}<div style="min-width:0"><b>late-train-lyric-4x5.mp4</b><small>1080 × 1350 · 1st in line</small></div>{status("Queued", "info")}</div>
<div class="prow">{thumb("title", "sq")}<div style="min-width:0"><b>spring-launch-carousel</b><small>6 PNG · 12.4 MB</small></div>{status("Done", "ok")}</div>
<div class="prow">{thumb("ui")}<div style="min-width:0"><b>planner-demo.mp4</b><small>Font Geist is missing on your Mac</small></div>{status("Failed", "err")}</div>
<div class="banner" style="margin-top:10px">{ic("laptop")}Renders run on your Mac. Keep it awake and plugged in.</div>""",
                tabbar=[("film", "Projects", False), ("download", "Queue", True), ("share", "Social", False), ("gear", "Settings", False)])
p_story = phone("Approve storyboard", "late-train-lyric · 6 scenes · 3:42", f"""<div class="pin" style="margin:0 0 8px;max-width:none"><span class="lab"><span class="dot amber"></span>Needs you</span>Your Mac is waiting.</div>"""
                + "".join(f'<div class="prow">{thumb(k)}<div style="min-width:0"><b>{i+1}  {n}</b><small>{t} · {ln} lines</small></div>{icb("right", f"Open scene {n}")}</div>' for i, (k, n, t, d, ln) in enumerate(SCENES[:5]))
                + f'<div class="pbtn" style="padding:12px 0 0">{ghost("Ask for changes")}{btn("Approve storyboard")}</div>', back="Projects",
                tabbar=[("film", "Projects", True), ("download", "Queue", False), ("share", "Social", False), ("gear", "Settings", False)])
phones_a = phones(p_queue, p_story)

p_review = phone("late-train-lyric", "Shared by Sam · expires in 6 days", f"""{frame("city", "Hold the door for me", style="width:100%", fs=14)}
<div class="scrub" style="margin:14px 0 8px"><i style="width:23%"></i><u style="left:23%;background:var(--t1)"></u><s style="left:calc(23% - 6px)"></s></div>
<div style="display:flex;gap:8px;align-items:center;margin-bottom:6px">{icb("pause", "Pause", on=True)}<span class="mono" style="color:var(--t1)">00:52</span><span class="mono t4">/ 03:42</span></div>
{web_comment("MK", "Maya", "00:52", "The lamp flicker here is lovely.", "#16a34a")}{web_comment("DO", "Dev", "01:23", "Chorus feels bright. Keep it.", "#a855f7")}
<div class="comp" style="margin:8px 0 0;width:100%"><span class="phd">Comment at 00:52</span><div class="r"><span style="margin-left:auto" class="send" role="button" aria-label="Post comment">{ic("up", sm=False)}</span></div></div>""")
p_post = phone("Launch post", "LinkedIn · draft", f"""<div style="display:flex;gap:6px;padding-bottom:8px">{plat_pills(0)}</div>
<div style="color:var(--t1);line-height:1.6;font-size:14px">Planner 1.0 is out today.<br><br>It started as a to-do list I kept on a train. Eight months later it is a calendar, a task list and a quiet agent that moves things when plans change.<br><br>Six slides on what is in it, and what I left out on purpose.</div>
<div class="mono t3" style="margin-top:10px">233 of 3,000 characters</div>
<div class="toast static" style="margin-top:12px">{ic("check2")}Text copied</div>
<div class="banner" style="margin-top:10px">{ic("info")}You publish this yourself. Paste it into LinkedIn.</div>
<div class="pbtn" style="padding:12px 0 0">{btn("Copy text", "copy")}</div>""", back="Social posts",
               tabbar=[("film", "Projects", False), ("download", "Queue", False), ("share", "Social", True), ("gear", "Settings", False)])
phones_b = phones(p_review, p_post)

groups = [
 ("1. Getting started", [
  ("welcome", "Welcome", "The first screen. It says what Studio makes, that it uses the person’s own agent, and what is free.", welcome),
  ("connect-agent", "Connect your agent", "The person picks the Claude or Codex account they already have. Studio never asks for a password.", connect),
  ("agent-not-found", "Agent not found or signed out", "Three states of the same step: still looking, not found (red, it failed), and signed out (amber, the person must act).", agent_states),
  ("start-kind", "Choose a starting kind", "Four kinds of project, each with what it needs. Social post needs no audio.", start_kind),
  ("empty-projects", "Empty projects", "No projects yet. One next action: start one.", empty_projects),
 ]),
 ("2. New project from a prompt", [
  ("new-prompt", "Prompt, audio and brand assets", "A prompt, an audio file, lyrics, images and the sizes to make. This is the whole brief for the film.", new_prompt),
  ("drop-states", "Audio and image drop zone", "Every state of the drop zone: empty, dragging, reading, added, unreadable file, and an added image.", drops),
  ("planning", "Agent planning the scenes", "Your Claude shows a short step trail while it plans. Scenes appear in the side panel as they are decided.", planning),
  ("agent-asks", "The agent asks a question", "When the agent needs a decision it stops and asks (amber), instead of guessing.", agent_asks),
  ("storyboard", "Proposed storyboard", "Six scenes with times and line counts. Nothing renders until the person approves.", storyboard),
 ]),
 ("3. Editor", [
  ("editor", "Editor", "Canvas with a selected lyric line, inspector, and a timeline with Lyrics, Scenes, Audio and Camera tracks, a playhead and the transport bar.", editor_main),
  ("inspector", "Inspector: text, timing, easing, colour", "The four groups in the inspector. Colour offers only the project palette, so the film stays on brand.", ctrl_cards),
  ("lyric-sync", "Lyric sync", "Lines aligned to the audio. Drift over 0.5 s is flagged in amber, with one action to re-align.", lyric_sync),
  ("scene-list", "Scene list", "Scenes in order with a thumbnail and time. The selected scene opens on the right.", scene_list),
  ("ask-agent", "Ask the agent to change something", "The composer sits under the canvas. While the agent works, the person can stop it and keep the earlier version.", ask_agent),
  ("before-after", "Before and after: Keep or Undo", "The change is shown beside the original, with Orbyn Engineering’s needs-you card. Keep accepts it; Undo restores the earlier version.", ba),
 ]),
 ("4. Preview", [
  ("preview", "Preview playback", "Full-frame preview with scrub bar, scene markers, loop and a note when it runs below export quality.", preview_win),
  ("sizes", "Sizes side by side", "16:9, 4:5 and 9:16 together. Edits apply to every size and lines reflow to fit.", ratios_win),
  ("safe-areas", "Safe areas", "Platform bars and crop zones are drawn on the frame. A line inside a zone is flagged in amber.", safe_win),
 ]),
 ("5. Export queue", [
  ("export-queue", "Export queue", "Every status in one list: Rendering, Queued, Done, Failed and Cancelled. Each row has one action.", queue_win),
  ("export-dialog", "Export dialog", "Format, resolution, frame rate, quality and destination. The one accent button on the screen is Export.", export_win),
  ("export-formats", "Format options", "What changes for each format: MP4, PNG sequence, SVG and GIF.", export_formats),
  ("render-failed", "Render failed", "The reason in plain words, the log line, and Retry. Finished scenes are kept so a retry is quick.", failed_win),
  ("disk-full", "Disk full", "Says how much space is needed and free, and offers to choose another folder first.", disk_win),
  ("export-done", "Export done", "Show in Finder is the main action. Create review link is a Pro option.", done_win),
 ]),
 ("6. Social posts", [
  ("post-composer", "Post composer", "Write in the person’s voice, pick a platform, and preview in a feed. Studio copies text and exports images; the person publishes.", social_composer),
  ("char-counts", "Character counts by platform", "Each platform has its own limit. Over the limit is red, with two ways to fix it.", counts),
  ("carousel", "Carousel slides", "A strip of slides, one selected, with text and background. Export makes one PNG per slide.", carousel_win),
  ("feed-preview", "Feed previews", "How the same post looks on LinkedIn, X, Instagram and Threads.", feeds),
  ("drafts", "Drafts", "Posts by platform and status: Draft, Ready, Copied and Exported. Nothing says Posted, because Studio never posts.", drafts_win),
 ]),
 ("7. Library and assets", [
  ("projects", "Projects", "A grid of projects with a status label on each.", projects_grid),
  ("brand-kit", "Brand kit", "Palette, fonts and logo. Every project can start from a kit.", brand_win),
  ("audio-library", "Audio library", "Audio the person has added, with tempo, length and where it is used.", audio_win),
  ("templates", "Templates and built-in skills", "Starting points, and the four skills the agent uses. The person never has to name them.", templates_win),
 ]),
 ("8. Settings", [
  ("settings-general", "General", "Theme, folder, defaults and notifications.", set_general),
  ("settings-agent", "Agent", "The connected agent, the model the person chooses, and a plain note about usage.", set_agent),
  ("settings-rendering", "Rendering", "Graphics, encoding, parallel renders and the render cache with a Clear cache action.", set_render),
  ("settings-storage", "Storage and sharing", "Pro. Cloud storage, active review links with expiry, and a form to make a new one.", set_storage),
  ("settings-account", "Account and plan", "Plan comparison, renewal, devices and sign out.", set_account),
  ("settings-apps", "Connected apps", "Which Orbyn apps are linked, what each can see, and a way to revoke.", set_apps),
 ]),
 ("9. States", [
  ("states", "Empty, loading, error, offline, agent unavailable, file missing", "Each state says what happened and offers one next action.", states_basic),
  ("state-offline", "Offline", "Rendering and editing keep working. Syncing, review links and agent requests wait, and the screen lists what is waiting.", offline_win),
  ("state-agent", "Agent unavailable", "Signed out: the composer is disabled, but editing and export still work.", agent_down_win),
  ("state-missing", "Project file missing", "The card shows Missing; the dialog offers Locate file first.", missing_win),
 ]),
 ("10. Layouts", [
  ("web-review", "Web: shared review link", "studio.orbyn.dev is for review and sharing only. A viewer watches the film and leaves comments stamped with the time. No account is needed.", web_review),
  ("web-states", "Web: expired and not ready", "A link that has expired, and a film that is still uploading.", web_states),
  ("phone-queue", "Phone: export queue and storyboard approval", "Check on renders and approve a storyboard from the phone. Rendering stays on the Mac.", phones_a),
  ("phone-review", "Phone: review link and copy a post", "Watch a review link and comment, or copy a social post. The person pastes it where they publish.", phones_b),
 ]),
]

html_out = page(
 "Orbyn Studio Designs",
 "Every screen of Orbyn Studio, the Makers app that turns a prompt and an audio file into a lyric video, a film, a demo or a social post. Drawn in the shared Orbyn shell with every state, on desktop, web and phone.",
 groups,
 "Sample data: a lyric video for “Late Train” by Sam, a demo of Orbyn Planner and a launch carousel. Desktop windows are drawn at 1160 by 700, the web review page at 1160 wide, phones at 390 by 780. Content inside a video frame is the person’s own work and uses its own colours; the interface uses only monochrome ink, with amber when the person must act, red for failure and blue while work runs.",
 extra_css=EXTRA_CSS)
import fix_chrome
html_out, _info = fix_chrome.fix(html_out, tabs=True, drop_pr=False)
open(OUTFILE, "w", encoding="ascii").write(html_out.encode("ascii", "xmlcharrefreplace").decode("ascii"))
print("wrote", OUTFILE, len(html_out), "bytes,", sum(len(g[1]) for g in groups), "sections")
