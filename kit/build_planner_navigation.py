"""Regenerate only the Navigation blocks in the Planner gallery."""
import re

from build_planner_assistant import PAGE, ROOT, icon

PAGES = {"Today": "home", "Assistant": "chat", "Tasks": "check", "Calendar": "cal",
         "Projects": "folder", "Progress": "progress"}
DEFAULT = ("Assistant", "Projects")
FRAMES = {
    "sidebar": "1280 px, sidebar open, Assistant selected",
    "collapsed": "The 48 px strip with Assistant, Projects and Lists as icons",
    "compact": "900 px with four named tabs",
    "tasks-side": "Tasks moved to the sidebar with its amber due count",
    "settings": "Settings, Planning with the Navigation section",
}


def item(name, glyph, selected=False, collapsed=False, count=""):
    label = "Tasks, 3 due" if name == "Tasks" else name
    attrs = ' aria-current="page"' if selected else ""
    if collapsed:
        attrs += f' title="{label}"'
    # The gallery sprite has no tag symbol.
    tag = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24">'
           '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414'
           'l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/>'
           '<circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/></svg>')
    content = (tag if glyph == "tag" else icon(glyph)) + ("" if collapsed else name)
    if name == "Tasks":
        content += '<span class="n amber">3</span>'
    elif count:
        content += f'<span class="n">{count}</span>'
    return f'<button class="nav" aria-label="{label}"{attrs}>{content}</button>'


def bar(side, compact):
    tabs = "".join(item(name, glyph) for name, glyph in PAGES.items() if name not in side)
    brand = "" if compact else '<b><svg><use href="#m-planner-20"/></svg>Orbyn Planner</b>'
    profile = '<span class="pn-avatar">SL</span>' + ("" if compact else "Sam Lee")
    return (f'<div class="pn-bar"><div>{icon("sidebar")}{icon("left")}{icon("right")}'
            f'<nav aria-label="Primary">{tabs}</nav></div>{brand}'
            f'<div>{icon("search")}<span class="pn-bell">{icon("bell")}</span>{profile}{icon("down")}'
            '<span class="pn-controls">−　□　×</span></div></div>')


def month_and_lists():
    dates = [28, 29, 30, 31, *range(1, 32)]
    cells = "".join(f"<small>{d}</small>" for d in "MTWTFSS")
    for i, day in enumerate(dates):
        style = "pn-today" if i == 8 else "t3" if i < 4 else ""
        dot = "<i></i>" if i in (5, 8, 11, 15, 20, 25) else ""
        cells += f'<span class="{style}">{day}{dot}</span>'
    lists = item("Inbox", "inbox", count=4)
    for name, colour, count in [("Home", 2, 2), ("Work", 1, 5), ("Reading", 3, "")]:
        number = f'<span class="n">{count}</span>' if count else ""
        lists += (f'<div class="nav"><i class="sw" style="background:var(--c{colour})"></i>'
                  f'{name}{number}</div>')
    calendars = "".join(f'<div class="nav"><span style="background:var(--c{c})">{icon("check2")}</span>{name}</div>'
                        for name, c in [("Personal", 2), ("Work", 1)])
    return (f'<div class="pn-scroll"><div class="nav">January 2027<span class="n">{icon("left")}{icon("right")}</span></div>'
            f'<div class="pn-month">{cells}</div><div class="grp">Lists</div>{lists}{item("All lists", "list")}'
            f'<div class="grp">Calendars</div>{calendars}</div>')


def sidebar(side, collapsed):
    new = "" if collapsed else "New task<kbd>Ctrl N</kbd>"
    pages = "".join(item(name, glyph, name == "Assistant", collapsed)
                    for name, glyph in PAGES.items() if name in side)
    rest = item("Lists", "list", collapsed=True) if collapsed else month_and_lists()
    return (f'<aside><button class="nav pn-new" aria-label="New task">{icon("plus")}{new}</button>'
            f'<nav aria-label="Pages">{pages}</nav>{rest}'
            f'<footer>{item("Settings", "gear", collapsed=collapsed)}</footer></aside>')


def categories():
    rows = [("Account", "user"), ("Planning", "clock"), ("Assistant", "chat"), ("Notifications", "bell"),
            ("Connected apps", "link"), ("Calendars", "cal"), ("Tags", "tag"), ("Privacy", "shield")]
    return (f'<aside><nav aria-label="Settings">{item("Settings", "left")}'
            f'<div class="search">{icon("search")}Find a setting</div>' +
            "".join(item(name, glyph, name == "Planning") for name, glyph in rows) + "</nav></aside>")


def settings():
    def value(label, text):
        return f'<div>{label}<span>{text}{icon("down")}</span></div>'

    rows = ""
    for name, glyph in PAGES.items():
        options = "".join(f'<span role="radio" aria-checked="{str(active).lower()}">{label}</span>'
                          for label, active in [("Top bar", name not in DEFAULT), ("Sidebar", name in DEFAULT)])
        rows += (f'<div>{icon(glyph)}{name}<div class="segx" role="radiogroup" '
                 f'aria-label="Where {name} appears">{options}</div></div>')
    return ('<div class="pn-set"><h3>Planning</h3><b>Your week</b><div class="pn-card">'
            + value("Week starts on", "Monday") + value("Days in the week view", "7 days")
            + '</div><b>Appearance</b><div class="pn-card">'
            + value("Theme", '<span class="pn-theme"></span>') + value("Dark theme", "Dark · Dim")
            + f'</div><b>Navigation<button disabled>Reset to default</button></b><div class="pn-card">{rows}</div>'
            '<div class="t3">Pages in the sidebar show when you leave Settings.</div></div>')


def draw(state):
    side = (*DEFAULT, "Tasks") if state == "tasks-side" else DEFAULT
    if state == "settings":
        rail, body = categories(), settings()
    else:
        rail = sidebar(side, state == "collapsed")
        body = ('<div class="ph"><h3>Assistant</h3></div><div class="pn-chat">'
                '<div>Good morning. You have 3 tasks due and one meeting at 10:00.</div>'
                '<div>Move the design review to Thursday</div><div>Done. It is now Thursday at 10:00.</div></div>')
    return (f'<div class="stage"><div class="app pn pn-{state}">{bar(side, state == "compact")}'
            f'{rail}<div class="sheet">{body}</div></div></div>')


def styles():
    css = """
.pn{width:1280px;height:760px;zoom:.9;box-sizing:border-box;grid-template-columns:var(--sp-260) 1fr;
  font-size:var(--fs-14);font-variant-numeric:tabular-nums;--edge:var(--sp-1) solid var(--line)}
.pn-compact{width:900px;height:640px;zoom:1}
.pn-collapsed{grid-template-columns:var(--sp-48) 1fr}
.pn .sheet{border-radius:0;border-top:0}
.pn .ic{width:var(--sp-18);height:var(--sp-18)}
.pn button{font:inherit;background:none;border:0;text-align:left}
.pn .nav{font-weight:500;width:100%;gap:var(--sp-9)}
.pn .nav .n,.pn .grp,.pn .pn-set>.t3{font-size:var(--fs-13)}
.pn .nav[aria-current]{background:var(--sel);color:var(--t1)}
.pn-bar,.pn-bar>div,.pn-bar nav,.pn-bar b,.pn-card>div,.pn-card>div>span,.pn-set b{display:flex;align-items:center}
.pn-bar{grid-column:1/-1;justify-content:space-between;border-bottom:var(--edge);padding-left:var(--sp-15);
  color:var(--t2);white-space:nowrap;position:relative}
.pn-bar>div{gap:var(--sp-14)}
.pn-bar b svg{width:var(--sp-20);height:var(--sp-20)}
.pn-bar nav{gap:var(--sp-2)}
.pn-bar .nav{width:auto;height:var(--sp-30);padding:0 var(--sp-12);gap:var(--sp-8);font-weight:400;color:var(--t3)}
.pn-bar b{position:absolute;left:50%;transform:translateX(-50%);gap:var(--sp-9);font-size:var(--fs-16);color:var(--t1)}
.pn-controls{letter-spacing:var(--sp-10);margin-right:var(--sp-6)}
.pn-bell{position:relative;display:flex}
.pn-bell:after{content:"";position:absolute;right:0;top:0;width:var(--sp-7);height:var(--sp-7);border-radius:50%;background:var(--amber-solid)}
.pn .pn-new,.pn-avatar,.pn-today,.pn-chat>div:nth-child(2){background:var(--btn);color:var(--btnt)}
.pn-avatar{border-radius:50%;font-size:var(--fs-10);font-weight:600;line-height:var(--sp-22);width:var(--sp-22);text-align:center}
.pn aside,.pn aside nav,.pn-chat{display:flex;flex-direction:column;gap:var(--sp-2)}
.pn aside{min-height:0;padding:var(--sp-8) var(--sp-10) var(--sp-10)}
.pn aside>.nav,.pn aside nav{flex:none}
.pn .pn-new{margin-bottom:var(--sp-6)}
.pn kbd{margin-left:auto;font:var(--fs-12) var(--mono)}
.pn footer{margin-top:auto;border-top:var(--edge);padding-top:var(--sp-8)}
.pn-collapsed aside{padding-inline:var(--sp-6)}
.pn-collapsed aside .nav{height:var(--sp-36);justify-content:center}
.pn-scroll{overflow:auto;padding-top:var(--sp-12);scrollbar-width:thin}
.pn-scroll .sw{margin:0 var(--sp-5);border-radius:50%}
.pn-scroll span[style]{display:grid;place-items:center;width:var(--sp-16);height:var(--sp-16);border-radius:var(--r-5)}
.pn-scroll span[style] .ic{width:var(--sp-11);height:var(--sp-11);color:var(--btnt);stroke-width:3}
.pn-month{display:grid;grid-template-columns:repeat(7,1fr);text-align:center;color:var(--t2);font-size:var(--fs-13)}
.pn-month small{font-size:var(--fs-12);line-height:var(--sp-22)}
.pn-month span{position:relative;line-height:var(--sp-26);border-radius:var(--r-7)}
.pn-month i{position:absolute;bottom:var(--sp-3);left:50%;width:var(--sp-3);height:var(--sp-3);border-radius:50%;background:currentColor}
.pn-chat{width:100%;max-width:var(--sp-640);margin:0 auto;padding:var(--sp-12) var(--sp-24);gap:var(--sp-8)}
.pn-chat>div{align-self:flex-start;max-width:84%;padding:var(--sp-9) var(--sp-13);border-radius:var(--r-16);background:var(--raise)}
.pn-chat>div:nth-child(2){align-self:flex-end}
.pn-settings aside .nav{height:var(--sp-29)}
.pn-settings aside .ic{width:var(--sp-15)}
.pn-set{max-width:760px;padding:var(--sp-14) var(--sp-24) var(--sp-24) var(--sp-14)}
.pn-set h3{margin:0;font-size:var(--fs-20);font-weight:500}
.pn-set b{justify-content:space-between;padding:var(--sp-12) 0 var(--sp-6);font-weight:500}
.pn-set button{font-size:var(--fs-13);font-weight:400;height:var(--sp-28);color:var(--t3)}
.pn-card{padding:0 var(--sp-14);background:var(--raise);border-radius:var(--r-12);color:var(--t2)}
.pn-card>div{height:var(--sp-44);gap:var(--sp-10)}
.pn-card>div+div{border-top:var(--edge)}
.pn-card>div>:last-child{margin-left:auto;color:var(--t1)}
.pn-card>div>span{gap:var(--sp-5)}
.pn-card>div>span .ic{width:var(--sp-13)}
.pn-theme:after{content:"Light"}
.pn:is([data-th="dark"],[data-th="dim"]) .pn-theme:after{content:"Dark"}
.pn .segx span{height:var(--sp-26);font-size:var(--fs-13);color:var(--t2)}
.pn .segx [aria-checked="true"]{background:var(--sel);color:var(--t1);font-weight:500;box-shadow:inset 0 0 0 var(--sp-1) var(--line2)}
.pn-set>.t3{padding-top:var(--sp-8)}
"""
    source = (ROOT / "artifacts/planner-title-bar-tabs.html").read_text(encoding="utf-8")
    names = sorted(set(re.findall(r"var\((--(?:sp|r|fs)-\d+)\)", css)))
    tokens = [re.search(re.escape(name) + r":\s*[^;]+;", source)[0] for name in names]
    return ".pn{" + "".join(tokens) + "}\n" + css


def update_block(page, name, target, content):
    marker = "/* {} */" if name == "styles" else "<!-- {} -->"
    start = marker.format(f"Navigation {name}")
    end = marker.format(f"End Navigation {name}")
    block = f"{start}\n{content}\n{end}\n"
    if start in page:
        first = page.index(start)
        last = page.index(end + "\n", first) + len(end) + 1
        return page[:first] + block + page[last:]
    pos = page.index(target)
    return page[:pos] + block + page[pos:]


def main():
    links, sections = [], []
    for state, caption in FRAMES.items():
        title = "Navigation · " + state.replace("-", " ").capitalize()
        links.append(f'<a href="#p-nav-{state}">{title}</a>')
        sections.append(f'<section id="p-nav-{state}"><h2>{title}</h2><p>{caption}</p>{draw(state)}</section>')
    page = PAGE.read_text(encoding="utf-8")
    page = update_block(page, "styles", "</style>", styles())
    page = update_block(page, "links", "</nav>", "".join(links))
    group = '<p class="group-h">Navigation</p>\n' + "\n".join(sections)
    page = update_block(page, "frames", '<section id="logo-mark">', group)
    PAGE.write_text(page, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
