"""Graph frames for artifacts/notes-subjects.html: one cluster per subject, the list view and the new subject dialog."""
import math

from notes_subjects_lib import SUBJECTS, TYPES, app, back, esc, frame, icon, phone, side, sw

# (type, title, topic, x, y) with x and y relative to the cluster centre; links are item indexes inside one subject only.
ITEMS = {
    "bio": [("note", "Cell respiration", "Respiration", 0, -8), ("note", "Cell structure", "Cells", -66, -62),
            ("pdf", "Chapter 5 - Respiration.pdf", "Respiration", -28, 74), ("link", "Krebs cycle explained", "Respiration", 58, -72),
            ("homework", "Respiration worksheet", "Respiration", 68, 34)],
    "mat": [("note", "Quadratic equations", "Algebra", -30, 4), ("note", "Differentiation rules", "Calculus", 46, -46),
            ("pdf", "Algebra formula sheet.pdf", "Algebra", -52, -74), ("link", "Chain rule, step by step", "Calculus", 66, 26),
            ("homework", "Quadratics problem set", "Algebra", -22, 78)],
    "his": [("note", "Cold War timeline", "Cold War", -14, -16), ("note", "Cuban Missile Crisis", "Cold War", 56, -66),
            ("pdf", "Unit 3 - Cold War.pdf", "Cold War", -52, 54), ("link", "Berlin Wall archive", "Cold War", 62, 24)],
}
LINKS = {"bio": [(0, 1), (0, 2), (0, 3), (0, 4), (4, 2)], "mat": [(0, 2), (0, 4), (1, 3)], "his": [(0, 1), (0, 2)]}
NAMES = {sid: name for sid, name, _ in SUBJECTS}
DUE = {sid: due for sid, _, due in SUBJECTS}
R, CELL_W, CELL_H = 130, 300, 308


def degree(sid, i):
    return sum(i in pair for pair in LINKS[sid])


def n_of(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def shape(kind, x, y, r):
    f = lambda v: f"{v:.1f}"
    if kind == "note":
        return f"M{f(x - r)} {f(y)}a{f(r)} {f(r)} 0 1 0 {f(2 * r)} 0a{f(r)} {f(r)} 0 1 0 {f(-2 * r)} 0z"
    if kind == "pdf":
        w, h, c = r * .82, r * 1.05, r * .65
        return f"M{f(x - w)} {f(y - h)}H{f(x + w - c)}L{f(x + w)} {f(y - h + c)}V{f(y + h)}H{f(x - w)}z"
    if kind == "link":
        d = r * 1.25
        return f"M{f(x)} {f(y - d)}L{f(x + d)} {f(y)}L{f(x)} {f(y + d)}L{f(x - d)} {f(y)}z"
    t = r * 1.25
    return f"M{f(x)} {f(y - t)}L{f(x + t)} {f(y + t * .8)}H{f(x - t)}z"


def mark(kind, sid=""):
    cls = f"shape s-{sid}" if sid else "shape"
    return f'<svg class="{cls}" viewBox="0 0 16 16" role="img" aria-label="{TYPES[kind]}"><path d="{shape(kind, 8, 8.3, 5.6)}"/></svg>'


def columns(w, h, n):
    best, cols = 0, 1
    for c in range(1, n + 1):
        k = min(w / (c * CELL_W), h / (math.ceil(n / c) * CELL_H))
        if k > best + 1e-6:
            best, cols = k, c
    return cols


def graph_svg(w, h, shown, small=False, selected=None):
    """The same layout and fit rules as the approved mock, drawn once as SVG."""
    ids = [s[0] for s in SUBJECTS]
    cols = columns(w if small else 933 - 300, h, len(ids))
    centres = {}
    for i, sid in enumerate(ids):
        row = i // cols
        in_row = min(cols, len(ids) - row * cols)
        centres[sid] = ((i % cols - (in_row - 1) / 2) * CELL_W, row * CELL_H)
    xs, ys = [centres[s][0] for s in shown], [centres[s][1] for s in shown]
    x0, x1, y0, y1 = min(xs) - R, max(xs) + R, min(ys) - R, max(ys) + R
    left, top, bottom = (14, 38, 62) if small else (28, 44, 60)
    k = min(1.7, (w - 2 * left) / (x1 - x0), (h - top - bottom) / (y1 - y0))
    ox, oy = left + (w - 2 * left) / 2 - k * (x0 + x1) / 2, top + (h - top - bottom) / 2 - k * (y0 + y1) / 2
    rings = {s: (centres[s][0] * k + ox, centres[s][1] * k + oy, R * k) for s in shown}
    placed = []
    for sid in shown:
        cx, cy, _ = rings[sid]
        for i, (kind, title, _topic, x, y) in enumerate(ITEMS[sid]):
            r = max(7, (9 + min(4, degree(sid, i))) * (k if k < 1 else math.sqrt(k)))
            placed.append(dict(sid=sid, i=i, kind=kind, title=title, n=degree(sid, i), x=cx + x * k, y=cy + y * k, r=r))
    lit = None
    if selected:
        s, i = selected
        lit = {(s, i)} | {(s, b if a == i else a) for a, b in LINKS[s] if i in (a, b)}
    dim = lambda key: " g-dim" if lit and key not in lit else ""
    hulls, lines, dots, text, taken = [], [], [], [], []
    for sid in shown:
        cx, cy, r = rings[sid]
        faded = " g-dim" if lit and not any(s == sid for s, _ in lit) else ""
        hulls.append(f'<circle class="hull s-{sid}{faded}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/>')
        name, count = NAMES[sid], n_of(len(ITEMS[sid]), "item")
        tw = 16 + len(name) * 7.4 + 8 + len(count) * 6
        lx, ly = cx - tw / 2, cy - r - 10
        taken.append((lx - 4, ly - 16, lx + tw + 4, ly + 6))
        text.append(f'<rect class="sq s-{sid}" x="{lx:.1f}" y="{ly - 9:.1f}" width="8" height="8" rx="3"/>'
                    f'<text class="g-t hi cl" x="{lx + 15:.1f}" y="{ly:.1f}">{name}<tspan class="cn" dx="8">{count}</tspan></text>')
    at = {(p["sid"], p["i"]): p for p in placed}
    for sid in shown:
        for a, b in LINKS[sid]:
            p, q = at[sid, a], at[sid, b]
            hi = selected and selected[0] == sid and selected[1] in (a, b)
            lines.append(f'<line class="g-l{" hi" if hi else " g-dim" if lit else ""}" x1="{p["x"]:.1f}" y1="{p["y"]:.1f}" x2="{q["x"]:.1f}" y2="{q["y"]:.1f}"/>')
    hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for p in placed:
        key = (p["sid"], p["i"])
        dots.append(f'<path class="nd s-{p["sid"]}{"" if p["n"] else " un"}{dim(key)}" d="{shape(p["kind"], p["x"], p["y"], p["r"])}"/>')
        if key == selected:
            dots.append(f'<circle class="g-ring" cx="{p["x"]:.1f}" cy="{p["y"]:.1f}" r="{p["r"] * 1.3 + 4:.1f}"/>')
    for p in sorted(placed, key=lambda p: -p["n"]):
        r = p["r"] * 1.25
        spots = ((p["x"], p["y"] + r + 14, "middle"), (p["x"] + r + 6, p["y"] + 4, "start"),
                 (p["x"] - r - 6, p["y"] + 4, "end"), (p["x"], p["y"] - r - 7, "middle"))
        # A phone shortens a name until it fits, so no item is left unnamed.
        sizes = (28, 20, 15, 11, 8) if small else (99,)
        for (size, (x, y, anchor)) in ((n, spot) for n in sizes for spot in spots):
            title = p["title"][:size - 1].rstrip() + "…" if len(p["title"]) > size else p["title"]
            tw = len(title) * 5.9
            lx = x - tw / 2 if anchor == "middle" else x if anchor == "start" else x - tw
            box = (lx, y - 11, lx + tw, y + 4)
            foreign = any(s != p["sid"] and math.hypot(cx - max(box[0], min(box[2], cx)), cy - max(box[1], min(box[3], cy))) < rr + 2
                          for s, (cx, cy, rr) in rings.items())
            if (foreign or box[0] < 4 or box[2] > w - 4 or box[1] < 2 or box[3] > h - 4 or any(hit(box, t) for t in taken)
                    or any(o is not p and hit(box, (o["x"] - o["r"], o["y"] - o["r"], o["x"] + o["r"], o["y"] + o["r"])) for o in placed)):
                continue
            taken.append(box)
            key = (p["sid"], p["i"])
            cls = " hi" if lit and key in lit else dim(key)
            text.append(f'<text class="g-t{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}">{esc(title)}</text>')
            break
    return f'<svg viewBox="0 0 {w} {h}" aria-hidden="true">{"".join(hulls + lines + dots + text)}</svg>'


def counts(shown):
    head = f"{len(shown)} of {len(SUBJECTS)} subjects" if len(shown) < len(SUBJECTS) else n_of(len(shown), "subject")
    return f"{head} · {n_of(sum(len(ITEMS[s]) for s in shown), 'item')} · {n_of(sum(len(LINKS[s]) for s in shown), 'connection')}"


def chips(shown, current="bio"):
    out = [f'<span class="pill{"" if len(shown) == 3 else " off"}" role="button" aria-pressed="{str(len(shown) == 3).lower()}">All</span>']
    for sid, name, _ in SUBJECTS:
        on = sid in shown
        out.append(f'<span class="pill s-{sid}{"" if on else " off"}" role="button" aria-pressed="{str(on).lower()}">{sw(sid)}{name}</span>')
    only = shown == [current]
    out.append(f'<i class="vr"></i><span class="pill{"" if only else " off"}" role="button" aria-pressed="{str(only).lower()}">Only {NAMES[current]}</span>')
    return f'<div class="filters" role="group" aria-label="Subjects shown">{"".join(out)}</div>'


def segx(view):
    spans = "".join(f'<span class="{"on" if v == view else ""}" role="button" tabindex="0" aria-pressed="{str(v == view).lower()}">{v}</span>'
                    for v in ("Graph", "List"))
    return f'<span class="segx" role="group" aria-label="View">{spans}</span>'


def header(view, sub):
    find = f'<div class="field gfind" role="searchbox" aria-label="Find an item">{icon("search")}<span>Find an item</span></div>'
    acts = f'<div class="acts">{find}{segx(view)}</div>' if sub else ""
    return f'<div class="ph"><h3>Graph</h3><span class="sub">{sub}</span>{acts}</div>'


KEY = "".join(f"<span>{mark(k)}{v}</span>" for k, v in TYPES.items())


def zoom():
    return ('<div class="gzoom" role="group" aria-label="Zoom">' + "".join(
        f'<span class="icb" role="button" aria-label="{label}">{icon(i)}</span>'
        for i, label in (("plus", "Zoom in"), ("minus", "Zoom out"), ("fit", "Fit graph"))) + "</div>")


def canvas(w, h, shown, **kw):
    return (f'<div class="gcv" role="application" tabindex="0" aria-label="Subjects graph, {counts(shown)}">{graph_svg(w, h, shown, **kw)}'
            f'<div class="gkey" role="note" aria-label="Shapes">{KEY}</div>{zoom()}</div>')


def desk_graph(shown, current="bio", selected=None, panel=""):
    w = 633 if panel else 933
    body = canvas(w, 554, shown, selected=selected)
    if panel:
        body = f'<div class="gwrap">{body}{panel}</div>'
    return app(side("graph"), header("Graph", counts(shown)) + chips(shown, current) + body)


def phone_head(view, sub):
    seg = segx(view) if sub else ""
    text = f'<div class="sub">{sub}</div>' if sub else ""
    return back("Notes", "search" if sub else "") + f'<div class="ttl">Graph</div>{text}{seg}'


def phone_graph(shown, current="bio", selected=None, sheet=""):
    body = phone_head("Graph", counts(shown)) + chips(shown, current)
    body += f'<div class="gkey" role="note" aria-label="Shapes">{KEY}</div>' + (
        f'<div class="gcv" role="application" tabindex="0" aria-label="Subjects graph, {counts(shown)}">'
        f'{graph_svg(388, 440, shown, small=True, selected=selected)}{zoom()}</div>')
    return phone(body, over=sheet)


def table(sid, small):
    rows = "" if small else '<div class="tr h"><span>Item</span><span>Type</span><span>Topic</span><span class="gnum">Connections</span></div>'
    for i, (kind, title, topic, _x, _y) in enumerate(ITEMS[sid]):
        n = degree(sid, i)
        focus = " focusring" if (sid, i) == ("bio", 0) and not small else ""
        if small:
            rows += (f'<div class="tr{focus}" role="button" tabindex="0">{mark(kind, sid)}<b>{esc(title)}<small>{TYPES[kind]}</small></b>'
                     f'<span class="gnum">{n_of(n, "connection")}</span></div>')
        else:
            rows += (f'<div class="tr{focus}" role="button" tabindex="0"><b>{mark(kind, sid)}{esc(title)}</b><span>{TYPES[kind]}</span>'
                     f'<span>{topic}</span><span class="gnum">{n}</span></div>')
    head = f'<div class="lh">{sw(sid)}<b>{NAMES[sid]}</b><span class="t3">{n_of(len(ITEMS[sid]), "item")} · {DUE[sid]} due</span></div>'
    return f'<div class="tbl sec s-{sid}">{head}{rows}</div>'


def desk_list():
    body = f'<div class="glist slist">{"".join(table(s, False) for s, _, _ in SUBJECTS)}</div>'
    return app(side("graph"), header("List", counts(["bio", "mat", "his"])) + chips(["bio", "mat", "his"]) + body, height=1040)


def phone_list():
    ids = ["bio", "mat", "his"]
    body = phone_head("List", counts(ids)) + chips(ids) + f'<div class="pscroll"><div class="glist slist small">{"".join(table(s, True) for s in ids)}</div></div>'
    return phone(body)


EMPTY = ('<div class="gmsg"><b>No subjects yet</b><p>A subject keeps its notes, PDFs, links and homework together, apart from your other subjects.</p>'
         f'<div class="r"><button class="btn focusring">{icon("plus")}New subject</button></div></div>')


def empty_frames():
    return app(side("graph", subjects=False), header("Graph", "") + EMPTY), phone(phone_head("Graph", "") + EMPTY)


ALL = ["bio", "mat", "his"]
CSS = """
.hull{fill:color-mix(in srgb,var(--s) 6%,transparent);stroke:color-mix(in srgb,var(--s) 45%,transparent)}
.nd{fill:var(--s);stroke:var(--main);stroke-width:1.5}.nd.un{fill:var(--main);stroke:var(--s);stroke-width:1.8}
.sq{fill:var(--s)}.g-t.cl{font-size:13px}.g-t .cn{font-size:11.5px;font-weight:400;fill:var(--t3)}
.phone .g-t,.phone .nd{stroke:var(--bg)}.phone .nd.un{fill:var(--bg);stroke:var(--s)}
.vr{width:1px;height:16px;align-self:center;background:var(--line2);margin:0 4px;flex:none}
.gkey .shape{fill:var(--t3)}.gkey span{display:inline-flex;align-items:center;gap:5px}
.phone .gkey{position:static;box-shadow:none;background:none;padding:2px 20px 4px;flex:none}
.phone .gcv{flex:1}.phone .gzoom{flex-direction:row}.phone .gzoom .icb{width:44px;height:44px}
.slist{overflow-y:auto;scrollbar-width:none;padding-bottom:20px}
.slist .sec{margin-top:8px}.slist .sec+.sec{margin-top:22px}
.slist .lh{display:flex;align-items:center;gap:8px;min-height:32px}.slist .lh b{font-weight:500}
.app .slist .tr{min-height:40px}.slist .tr>b{display:flex;align-items:center;gap:9px}.slist .tr.focusring{outline-offset:-2px;border-radius:8px}
.phone .slist{padding:0 20px 16px;flex:none;overflow:visible}
.phone .slist .tr{grid-template-columns:14px minmax(0,1fr) auto;min-height:56px}
.phone .slist .tr>b{display:block}.slist small{display:block;font-weight:400;color:var(--t3);font-size:12px}
"""


def pairs(specs):
    out = []
    for fid, title, note, desk, small in specs:
        out.append(frame(fid, title, note, desk))
        out.append(frame(fid + "-phone", "Phone: " + title[0].lower() + title[1:], "The same state at 390px.", small))
    return out


def frames():
    empty, empty_phone = empty_frames()
    return pairs([
        ("subjects-graph", "Graph: every subject", "Planned. One cluster per subject. Links stay inside their cluster and never cross. "
         "A note is a circle, a PDF a folded page, a link a diamond and homework a triangle, so type never depends on colour. "
         "Arrow keys move between items, Enter shows details and Escape clears. The List view holds the same items as text.",
         desk_graph(ALL), phone_graph(ALL)),
        ("subjects-graph-one", "Graph: one subject only", "Planned. Only Maths hides the other subjects and fits the one left. "
         "Choosing it again, or All, brings them back.", desk_graph(["mat"], current="mat"), phone_graph(["mat"], current="mat")),
        ("subjects-graph-list", "Graph: list view", "Planned. Every item without a mouse, grouped by subject. Phone starts here.",
         desk_list(), phone_list()),
        ("subjects-graph-empty", "Graph: no subjects yet", "Planned. The view controls and filters wait until there is a subject.",
         empty, empty_phone),
    ])
