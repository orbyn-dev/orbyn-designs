"""Icon-led navigation for the Notes board: rail and list (option B).

Every Notes sidebar becomes two columns inside the same width:
- a 48px icon rail with one icon per navigation contract (Notes, Journal,
  Study, Clips, Search) and Settings at the bottom; names are tooltips and
  accessible labels;
- a list column that changes with the open contract (All notes, Pinned, tags
  and Trash for Notes; its own short list for Journal, Study and Clips; the
  sections for Settings), with the sync status at the bottom.

The phone tab bar keeps its five icons and labels only the open tab.

apply(html) is idempotent. kit/notes.py calls it before writing; running this
file patches artifacts/notes-designs.html in place, because the board carries
in-place sync passes that a rebuild from notes.py would lose.

Run:  python3 kit/notes_icon_nav.py
"""
import os
import re

MARK = "/* notes-icon-nav: rail and list */"

CSS = MARK + """
.side.rl{flex-direction:row;padding:0 !important;gap:0 !important;align-items:stretch}
.side.rl>.rail{flex:none;width:48px;display:flex;flex-direction:column;align-items:center;gap:4px;padding:10px 0;border-right:1px solid var(--line)}
.side.rl>.lst{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px;padding:10px 8px}
.app.uni.has-side .side.rl>.rail,.app.uni.has-side .side.rl>.lst{padding-top:46px}
.stnav .side.rl{padding:0 !important}
.rail .avatar{margin-bottom:8px}
.rb{position:relative;display:grid;place-items:center;width:34px;height:34px;border-radius:9px;color:var(--t3);flex:none}
.rb.on{background:var(--sel);color:var(--t1)}
.rb .ic{width:18px;height:18px}
.rb .rbd{position:absolute;top:-1px;right:-4px;min-width:16px;height:16px;padding:0 4px;border-radius:8px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line2),0 0 0 2px var(--bg);color:var(--t1);font-style:normal;font-size:9.5px;font-weight:600;line-height:16px;text-align:center;box-sizing:border-box}
.rail .rsp{flex:1}
.lst .lhd{display:flex;align-items:center;justify-content:space-between;gap:6px;height:30px;padding:0 2px 0 8px;margin-bottom:4px;color:var(--t1);font-weight:600;font-size:13px}
.lst .lhd .icb{width:26px;height:26px}
.lst .lbot{margin-top:auto;padding-top:8px;min-width:0}
.side.rl .lst .st{white-space:normal;width:auto;max-width:100%;height:auto;min-height:22px;padding-top:3px;padding-bottom:3px;line-height:1.35}
.phone .tabbar.il span{justify-content:center;gap:3px}
.phone .tabbar.il span>.ic{width:20px;height:20px}
.phone .tabbar.il span.on>.ic{background:var(--sel);border-radius:999px;padding:4px 16px;box-sizing:content-box}
.phone .tabbar.il span.on .tl{font-weight:500}
.phone .tabbar.il span:not(.on) .tl{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.phone .tabbar.il span.on .tbadge{left:calc(50% + 14px)}
.phone .tabbar.il span:not(.on) .tbadge{top:calc(50% - 20px)}
"""

CONTRACTS = [("note", "Notes"), ("sun", "Journal"), ("cards", "Study"), ("clip", "Clips")]
# Frames where the open page is not the area's first list item. "" lights no
# list item: the page (a past day, search results) is not in the list.
OPEN_ITEM = {
    "st-progress": "Progress",
    "clip-highlights": "Highlights",
    "journal-history": "Month",
    "journal-habits-any": "Month",
    "journal-day": "",
}
SEARCH_FRAMES = {"search", "search-empty"}
CONTRACT_LABEL = {"All notes": "note", "Journal": "sun", "Study": "cards", "Clips": "clip"}

TAG = re.compile(r"<(/?)([a-zA-Z][\w-]*)\b[^>]*?(/?)>")
VOID = {"br", "img", "input", "hr", "meta", "link", "wbr"}


def ic(name, sm=False):
    return f'<svg class="ic{" sm" if sm else ""}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def children(html):
    """Split an element's inner HTML into its top-level children."""
    out, depth, start, pos = [], 0, None, 0
    for m in TAG.finditer(html):
        closing, name, selfclose = m.group(1), m.group(2).lower(), m.group(3)
        if depth == 0 and start is None:
            if m.start() > pos and html[pos:m.start()].strip():
                out.append(html[pos:m.start()])
            start = m.start()
        if closing:
            depth -= 1
        elif not selfclose and name not in VOID:
            depth += 1
        if depth == 0:
            out.append(html[start:m.end()])
            start, pos = None, m.end()
    if html[pos:].strip():
        out.append(html[pos:])
    return out


def text(el):
    return re.sub(r"<[^>]+>", "", el).strip()


def icon_of(el):
    m = re.search(r'#i-([a-z0-9-]+)"', el)
    return m.group(1) if m else None


def label_of(el):
    """Text of a nav item without its trailing count."""
    el = re.sub(r'<span class="n[^"]*">.*?</span>', "", el, flags=re.S)
    return text(el)


def count_of(el):
    m = re.search(r'<span class="n[^"]*">(.*?)</span>', el, re.S)
    return text(m.group(1)) if m else None


def is_nav(el):
    return bool(re.match(r'<(div|button)\b[^>]*class="nav[ "]', el))


def is_on(el):
    return bool(re.match(r'<[^>]*class="nav on', el))


def nav(icon, label, on=False, n=None):
    cnt = f'<span class="n">{n}</span>' if n else ""
    return f'<div class="nav{" on" if on else ""}">{ic(icon)}{label}{cnt}</div>'


def rb(icon, label, on=False, badge=None, tip=None):
    cur = ' aria-current="page"' if on else ""
    bd = f'<i class="rbd" aria-hidden="true">{badge}</i>' if badge else ""
    name = f"{label}, {badge} due" if badge else label
    return (f'<span class="rb{" on" if on else ""}" role="button" aria-label="{name}" '
            f'title="{tip or label}"{cur}>{ic(icon)}{bd}</span>')


def rail_list(aside, frame=""):
    """Rewrite one Notes or Settings <aside class="side"> as rail and list."""
    m = re.match(r'(<aside class="side)([^"]*)("[^>]*>)(.*)(</aside>)$', aside, re.S)
    if not m or "rl" in m.group(2).split():
        return aside
    kids = children(m.group(4))
    if not kids:
        return aside
    settings_mode = "#i-left" in kids[0] and "Settings" in text(kids[0])
    labels = {label_of(k) for k in kids if is_nav(k)}
    if not settings_mode and not ("All notes" in labels and "Journal" in labels):
        return aside  # Planner or another app's sidebar

    head = None
    contract = {}
    rest, bottom = [], []
    for k in kids:
        if head is None and 'class="avatar"' in k and not contract:
            head = k
        elif 'class="search"' in k[:40]:
            continue  # Search moves to the rail
        elif 'margin-top:auto' in k[:60]:
            bottom.append(k)
        elif not settings_mode and is_nav(k) and label_of(k) in CONTRACT_LABEL and icon_of(k) == CONTRACT_LABEL[label_of(k)]:
            contract[label_of(k)] = k
        else:
            rest.append(k)

    # The bottom block holds the sync status and Settings; Settings moves to the rail.
    status = []
    for b in bottom:
        inner = re.sub(r'^<div style="margin-top:auto">|</div>$', "", b)
        for c in children(inner):
            cc = re.sub(r'^<div style="display:flex;flex-direction:column;gap:6px">|</div>$', "", c) \
                if c.startswith('<div style="display:flex;flex-direction:column;gap:6px">') else c
            for x in children(cc):
                if not (is_nav(x) and label_of(x) == "Settings"):
                    status.append(x)

    searching = frame in SEARCH_FRAMES
    if settings_mode:
        area = "Settings"
    else:
        area = "Notes"
        for lab, k in contract.items():
            if is_on(k):
                area = {"All notes": "Notes"}.get(lab, lab)

    # Rail
    avatar, new_btn = "", ""
    if head:
        a = re.search(r'<span class="avatar"[^>]*>.*?</span>', head, re.S)
        who = re.search(r'</span><span>(.*?)</span>', head, re.S)
        if a:
            avatar = a.group(0)
            if who:
                avatar = avatar.replace('<span class="avatar"', f'<span class="avatar" title="{text(who.group(1))}" aria-label="{text(who.group(1))}"', 1)
        b = re.search(r'<span class="icb"[^>]*>.*?</svg></span>', head, re.S)
        if b:
            new_btn = b.group(0)
    due = count_of(contract.get("Study", "")) or ""
    due_n = re.match(r"(\d+\+?)", due)  # neutral count: being behind is not an error
    rail = ['<div class="rail" role="navigation" aria-label="Notes areas">', avatar]
    for icon, lab in CONTRACTS:
        badge = due_n.group(1) if lab == "Study" and due_n else None
        rail.append(rb(icon, lab, on=(area == lab and not searching), badge=badge))
    rail.append(rb("search", "Search", on=searching, tip="Search (⌘K)"))
    rail.append('<span class="rsp"></span>')
    rail.append(rb("gear", "Settings", on=settings_mode))
    rail.append("</div>")

    # List column
    lst = ['<div class="lst">']
    if settings_mode:
        lst += kids
    else:
        lst.append(f'<div class="lhd"><span>{area}</span>{new_btn}</div>')
        tags = []
        for k in rest:
            if is_nav(k) and label_of(k) in ("Trash", "Manage tags"):
                continue
            tags.append(re.sub(r'^(<(?:div|button)\b[^>]*class="nav) on', r"\1", k))
        while tags and tags[-1] == '<div class="grp"></div>':
            tags.pop()
        if area == "Notes":
            allnotes = contract.get("All notes") or nav("note", "All notes")
            lst += [allnotes, nav("pin", "Pinned")] + rest
        else:
            items = {
                "Journal": [("sun", "Today", None), ("cal", "Month", None)],
                "Study": [("cards", "Decks", due), ("chart", "Progress", None)],
                "Clips": [("clip", "All clips", count_of(contract.get("Clips", ""))),
                          ("quote", "Highlights", None)],
            }[area]
            current = OPEN_ITEM.get(frame, items[0][1])
            lst += [nav(i, l, on=(l == current), n=n) for i, l, n in items] + tags
    if status:
        lst.append('<div class="lbot">' + "".join(status) + "</div>")
    lst.append("</div>")
    return m.group(1) + m.group(2) + " rl" + m.group(3) + "".join(rail) + "".join(lst) + m.group(5)


def tabbar(tb):
    """Phone tab bar: icons for every tab, a label for the open one only."""
    if 'class="tabbar il"' in tb or "#i-note" not in tb:
        return tb
    tb = tb.replace('<div class="tabbar"', '<div class="tabbar il"', 1)

    def cell(m):
        cls, inner = m.group(1), m.group(2)
        lab = text(re.sub(r'<i class="tbadge".*?</i>', "", inner, flags=re.S))
        due = re.search(r'<i class="tbadge" aria-label="([^"]+)"', inner)
        if due:
            lab += ", " + due.group(1)
        inner = re.sub(r"(</svg>(?:<i class=\"tbadge\".*?</i>)?)([^<]+)$", r'\1<span class="tl">\2</span>', inner, flags=re.S)
        cur = ' aria-current="page"' if cls == "on" else ""
        return f'<span class="{cls}" aria-label="{lab}"{cur}>{inner}</span>'
    return re.sub(r'<span class="(on|)">(.*?)</span>(?=<span class="(?:on|)">|</div>)', cell, tb, flags=re.S)


COPY = [
    ("Sidebar, list and note in one window.", "Icon rail, list and note in one window."),
    ("A large title, four places and Search in the tab bar;",
     "A large title, five icons in the tab bar with only the open one labelled;"),
]


def apply(html):
    frame = ""

    def step(m):
        nonlocal frame
        if m.group(1):
            frame = m.group(1)
            return m.group(0)
        return rail_list(m.group(0), frame)
    html = re.sub(r'<section\b[^>]*\bid="([^"]+)"|<aside class="side[^"]*"[^>]*>.*?</aside>', step, html, flags=re.S)
    html = re.sub(r'<div class="tabbar"[^>]*>.*?</div>', lambda m: tabbar(m.group(0)), html, flags=re.S)
    for a, b in COPY:
        html = html.replace(a, b)
    if MARK not in html:
        i = html.rfind("</style>")
        html = html[:i] + CSS + html[i:]
    return html


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "artifacts", "notes-designs.html")
    src = open(path, encoding="utf-8").read()
    out = apply(src)
    open(path, "w", encoding="utf-8", newline="").write(out)
    print("rail-and-list asides:", len(re.findall(r'<aside class="side[^"]* rl"', out)),
          "icon tab bars:", out.count('class="tabbar il"'))
