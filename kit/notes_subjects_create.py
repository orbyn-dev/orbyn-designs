"""Item details and the new subject dialog for artifacts/notes-subjects.html."""
from notes_subjects_graph import ALL, ITEMS, canvas, chips, counts, desk_graph, graph_svg, header, mark, pairs, phone_graph, phone_head
from notes_subjects_lib import TYPES, app, icon, phone, side, sw

def dialog(error, small):
    name = "Biology" if error else ""
    cls = "fld focus error" if error else "fld focus"
    message = '<small class="err" id="ne" role="alert">You already have a subject called Biology.</small>' if error else ""
    value = f'<span class="v">{name}</span><span class="caret"></span>' if name else '<span class="caret"></span>'
    colours = "".join(f'<span class="colour s-{sid}{" on" if sid == "bio" else ""}" role="radio" tabindex="0" aria-checked="{str(sid == "bio").lower()}">'
                      f'{sw(sid)}{label}</span>' for sid, label in (("bio", "Green"), ("mat", "Blue"), ("his", "Purple")))
    form = (f'<h4 id="ds">New subject</h4><div class="{cls}"><label>Name</label><div class="inp" aria-invalid="{str(error).lower()}">{value}</div>{message}</div>'
            f'<div class="fld"><label>Colour</label><div class="colours" role="radiogroup" aria-label="Colour">{colours}</div></div>'
            '<div class="fld"><label>Exam date <span class="t3">(optional)</span></label><div class="inp"><span class="ph">dd/mm/yyyy</span></div></div>'
            '<div class="acts"><button class="ghost">Cancel</button><button class="btn">Create subject</button></div>')
    if small:
        return f'<div class="scrim"></div><div class="sheetb dlgs" role="dialog" aria-labelledby="ds">{form}</div>'
    return f'<div class="scrim"><div class="dlg" role="dialog" aria-labelledby="ds" style="width:400px">{form}</div></div>'


def details(small):
    rows = "".join(f'<div class="kv"><span>{k}</span><b>{v}</b></div>' for k, v in (("Subject", sw("bio") + "Biology"), ("Topic", "Respiration")))
    links = "".join(f'<div class="nav" role="button">{mark(ITEMS["bio"][i][0], "bio")}{ITEMS["bio"][i][1]}<span class="n">{TYPES[ITEMS["bio"][i][0]]}</span></div>'
                    for i in (1, 2, 3, 4))
    body = (f'<div class="ptop">{mark("note", "bio")}Note<span class="icb" role="button" aria-label="Close details">{icon("x")}</span></div>'
            f'<h4>Cell respiration</h4><div>{rows}</div><button class="btn">Open in Biology</button><button class="ghost">Write a note about this</button>')
    if small:
        return f'<div class="sheetb gdet s-bio" aria-label="Details">{body}</div>'
    return (f'<aside class="panel gdet s-bio" style="width:300px" aria-label="Details">{body}<p class="t3">4 connections in Biology</p><div>{links}</div>'
            '<p class="t3">Items only connect inside their subject.</p></aside>')


def create_frames(error):
    return (app(side("graph"), header("Graph", counts(["bio", "mat", "his"])) + chips(["bio", "mat", "his"]) + canvas(933, 554, ["bio", "mat", "his"]),
                over=dialog(error, False)),
            phone(phone_head("Graph", counts(["bio", "mat", "his"])) + chips(["bio", "mat", "his"])
                  + f'<div class="gcv">{graph_svg(388, 440, ["bio", "mat", "his"], small=True)}</div>', over=dialog(error, True)))


CSS = """
.colours{display:flex;gap:6px}.colour{display:inline-flex;align-items:center;gap:7px;height:30px;padding:0 11px;border-radius:999px;box-shadow:inset 0 0 0 1px var(--line2);color:var(--t2)}
.colour.on{box-shadow:inset 0 0 0 1.5px var(--t1);color:var(--t1);background:var(--raise)}
.colour .sw{width:10px;height:10px}
.phone .colour{height:44px;padding:0 14px}.dlgs{gap:14px;z-index:6}.dlgs h4{margin:0;font-size:16px;font-weight:500}
.dlgs .acts{display:flex;gap:6px}.phone .dlgs .acts>*{flex:1;height:44px;justify-content:center;text-align:center;border-radius:12px}
.phone .dlgs .inp{height:44px;font-size:16px}
.gwrap{flex:1;min-height:0;display:flex}.gwrap>.gcv{flex:1}
.panel.gdet,.sheetb.gdet{gap:10px}.panel.gdet{padding:14px 18px;border-top:1px solid var(--line)}
.gdet h4{margin:0;font-size:16px;font-weight:500}.gdet p{margin:0;font-size:12px}
.gdet .ptop{display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12px}.gdet .ptop .icb{margin-left:auto}
.gdet .kv{border-top:1px solid var(--line)}.gdet .kv b{display:inline-flex;align-items:center;gap:7px}
.gdet .btn,.gdet .ghost{justify-content:center;flex:none}
.phone .gdet .btn,.phone .gdet .ghost{height:44px}
.app.has-side .body{position:relative}
.app>.scrim{z-index:6}.phone .scrim{position:absolute}
"""


def frames():
    create, create_phone = create_frames(False)
    error, error_phone = create_frames(True)
    return pairs([
        ("subjects-graph-item", "Graph: an item picked", "Planned. Its links stay lit and everything else fades. Details list the "
         "connections, all inside the same subject. On phone they open as a bottom sheet.",
         desk_graph(ALL, selected=("bio", 0), panel=details(False)), phone_graph(ALL, selected=("bio", 0), sheet=details(True))),
        ("subjects-create", "New subject", "Planned. Name, colour and an optional exam date. The first unused colour is picked. "
         "The subject is created inside the current workspace; it is not a workspace.", create, create_phone),
        ("subjects-create-error", "New subject: name problem", "Planned. The message sits under the field and what was typed stays. "
         "An empty name says “Enter a name.” A past date says “Choose today or a later date.”", error, error_phone),
    ])
