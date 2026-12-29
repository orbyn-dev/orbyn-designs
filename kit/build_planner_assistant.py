"""Regenerate the Assistant and Progress sections in the current Planner gallery."""
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "artifacts/planner-designs.html"
BRIEF = ROOT / "briefs/planner-assistant-progress/BRIEF.md"

ENG, PLANNER, ENGINE = "Orbyn Engineering", "Orbyn Planner", "Orbyn Engine"
LEFT = [
    ("Review crew dashboard", ENG, "PR 4312 · Waiting for your review"),
    ("Reminder snooze bug", PLANNER, "Thread · In progress"),
    ("Update contract types", ENGINE, "Not started, due 18:00"),
]
DONE = [
    ("Call the accountant", "Personal", "Ticked 09:30"),
    ("Fix sync retry", ENG, "PR 4301 merged 10:12"),
    ("Clean up worktree report", ENG, "PR 4305 merged 11:40"),
    ("Trim settings copy", ENG, "PR 4308 merged 14:05"),
    ("Today project cards", PLANNER, "PR 251 merged 15:20"),
]
EXTRA = [("Fix flaky pairing test", ENG, "PR 4310 merged"), ("Bump Tauri", PLANNER, "PR 253 merged")]
PLAN = [("09:00", LEFT[0], "08:45"), ("10:00", LEFT[2], "09:45"), ("14:00", LEFT[1], "13:45")]
WEEK = [("Today so far", 8, 5), ("Mon 28", 8, 5), ("Sun 27", 1, 1), ("Sat 26", None, None),
        ("Fri 25", 0, 0), ("Thu 24", 4, 4), ("Wed 23", 7, 6)]
START = ["What should I finish before 6?", "Plan tomorrow and remind me", "How am I doing?", "Review my day"]
SUMMARY = "5 of 8 done · 3 left"
FOLLOWUP = "I only have half an hour. Which one matters most?"


def icon(name):
    shape = '<path d="M5 20v-6m7 6V4m7 16V9"/>' if name == "progress" else f'<use href="#i-{name}"/>'
    return f'<svg class="ic" aria-hidden="true" viewBox="0 0 24 24">{shape}</svg>'


def button(label, glyph="", selected=False, compact=False):
    return (f'<button class="{"ap-on" if selected else ""}" aria-label="{label}">'
            f'{icon(glyph) if glyph else ""}{"" if compact else label}</button>')


def line(title, end="", style=""):
    return f'<div class="ap-line {style}"><div>{title}</div>{end}</div>'


def heading(text, count=""):
    return line(text, f"<small>{count}</small>", "ap-heading")


def chrome(page, phone, narrow):
    if page == "Settings":
        return f'<div class="ap-bar">{icon("sidebar")}{icon("left")}{icon("right")}</div>'
    tabs = [("Today", "home"), ("Tasks", "check"), ("Calendar", "cal")]
    if phone:
        tabs += [("Lists", "list"), ("Search", "search")]
        return '<div class="ap-tabs">' + "".join(button(t, g, t == page) for t, g in tabs) + "</div>"
    tabs.insert(1, ("Assistant", "chat"))
    tabs += [("Projects", "folder"), ("Progress", "progress")]
    nav = "".join(button(t, g, t == page) for t, g in tabs)
    brand = "" if narrow else '<svg class="ap-mark"><use href="#m-planner-20"/></svg>Orbyn Planner'
    return (f'<div class="ap-bar">{icon("sidebar")}{icon("left")}{icon("right")}{nav}'
            f'<b>{brand}</b>{icon("search")}{icon("bell")}<small>Synced</small>'
            '<strong class="ap-user">A</strong>−　□　×</div>')


def rail(settings, narrow):
    if settings:
        categories = ["Account", "Planning", "Assistant", "Notifications", "Connected apps", "Calendars", "Tags", "Privacy"]
        return (f'<div class="ap-rail"><b>{icon("left")} Settings</b><small>{icon("search")} Find a setting</small>' +
                "".join(button(t, selected=t == "Assistant") for t in categories) + "</div>")
    if narrow:
        return f'<div class="ap-rail">{icon("plus")}{icon("list")}<footer>{icon("gear")}</footer></div>'
    days = ["M", "T", "W", "T", "F", "S", "S", ""] + list(range(1, 32))
    month = "".join(f'<span class="{"ap-user" if d == 29 else ""}">{d}</span>' for d in days)
    return (f'<div class="ap-rail"><button class="ap-primary">{icon("plus")}New task</button>'
            f'{heading("December 2026", icon("left") + icon("right"))}<div class="ap-month">{month}</div>'
            f'{heading("Lists", icon("plus"))}{button("Personal","list")}{button("Work","list")}{button("Home","list")}'
            f'{heading("Calendars", icon("plus"))}{button("Work","cal")}{button("Family","cal")}'
            f'<footer>{button("Settings","gear")}</footer></div>')


def window(page, body, phone=False, narrow=False, settings=False):
    size = "mobile" if phone else "settings" if settings else "compact" if narrow else "wide"
    top = "" if phone else chrome(page, False, narrow or settings)
    side = "" if phone else rail(settings, narrow)
    bottom = chrome(page, True, False) if phone else ""
    return (f'<div class="stage"><div class="app ap ap-{size}">{top}<div class="ap-body">{side}'
            f'<div class="ap-sheet">{body}</div></div>{bottom}</div></div>')


def counts(week=False, offline=False):
    planned, done = (sum(row[i] or 0 for row in WEEK) for i in (1, 2)) if week else WEEK[0][1:]
    nums = [(planned, "Planned"), (done, "Done"), (planned - done, "Left")]
    tiles = "".join(f'<div><strong>{n}</strong>{label}{" as of 16:05" if offline and i else ""}</div>'
                    for i, (n, label) in enumerate(nums))
    marks = "".join(f'<i class="{"ap-filled" if i < done else ""}"></i>' for i in range(planned))
    return f'<div class="ap-counts">{tiles}</div><div class="ap-marks">{marks}</div>'


def week_table():
    rows = ""
    for day, planned, done in WEEK:
        cells = (f"<td>{planned}</td><td>{done}</td><td>{planned - done}</td>" if planned else
                 f'<td colspan="3">{"No record" if planned is None else "Nothing planned"}</td>')
        rows += f"<tr><td>{day}</td>{cells}</tr>"
    return ('<table><thead><tr><th>Day</th><th>Planned</th><th>Done</th><th>Left</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>')


def task(item, actions="", status="", compact=False):
    name, project, proof = item
    mark = ""
    if item not in EXTRA and status != "Dropped":
        attrs = " checked disabled" if item == DONE[0] else " checked" if item in DONE else ""
        mark = f'<input type="checkbox" aria-label="{name}"{attrs}>'
    detail = status or proof
    tone = ' class="ap-wait"' if "Waiting" in detail else ""
    if compact:
        title = f'{name}<small>{project} · <span{tone}>{detail}</span></small>'
        return line(mark + title, actions, "ap-task")
    return line(f'{mark}{name}<small>{project}</small>', f'<small{tone}>{detail}</small>{actions}', "ap-task")


def ledger(review=False, phone=False, offline=False):
    actions = "".join(button(t) for t in ("Tomorrow", "Pick a date", "Drop")) if review else ""
    states = ["", "Dropped", "Moved to Wed 30"] if phone else ["", "", ""]
    if offline:
        states[0] = "PR 4312 · In review at 16:05"
    rows = heading("Left", 3)
    for item, status in zip(LEFT, states):
        if phone and not status:
            status = "Any"
        rows += task(item, actions, status, phone)
    rows += heading("Done", 5)
    for item in DONE:
        rows += task(item, status="Ticked " + item[2][-5:] if phone else "", compact=phone)
    rows += heading("Finished, not planned", 2)
    for item in EXTRA:
        rows += task(item, "" if review or phone else button("Link to task"), "Ticked" if phone else "", phone)
    if not (phone or review or offline):
        rows += heading("Not planned") + line("Thread · In progress", button("Link to task") + button("Add to plan"))
    return rows


def phone_menu():
    head = line("<strong>Today</strong>", '<strong class="ap-user">A</strong>', "ap-head")
    items = [("Notifications", "bell"), ("Projects", "folder"), ("Assistant", "chat"),
             ("Progress", "progress"), ("Settings", "gear")]
    menu = "".join(line(icon(glyph) + name) for name, glyph in items)
    menu += line('<strong class="ap-user">A</strong>sam@example.com', "Synced")
    sheet = f'<div class="ap-overlay"><div>{menu}</div></div>'
    return window("Today", head + day("ask") + sheet, phone=True)


def progress(state):
    phone, offline, week = state == "phone", state == "offline", state == "week"
    date = "Last 7 days, all projects" if week else "Tuesday 29 December"
    if not offline and state != "unlinked":
        date += ", updated 16:40"
    tabs = "".join(button(t, selected=state == t.lower() or (offline or phone) and t == "Today")
                   for t in ("Today", "Week", "Links"))
    title = "Linked projects" if state == "links" else "Progress"
    head = line(f'<strong>{title}</strong>' +
                ("" if state == "links" else f'<small>{date}</small>'),
                "" if phone or state == "unlinked" else tabs, "ap-head")
    if state == "links":
        content = "A merged pull request ticks its planned task. Other work shows as not planned." + heading("Linked", 3)
        for project in (ENG, PLANNER, ENGINE):
            content += line(project.lower().replace(" ", "-"), button(project, "down") + button("Unlink"))
        content += heading("Not linked", 2)
        for repo in ("orbyn-designs", "orbyn-notes"):
            content += line(repo, button("Link to project", "down"))
    elif state == "unlinked":
        content = '<div class="ap-center">Engineering is not connected<button class="ap-primary">Connect Engineering</button></div>'
    elif week:
        content = counts(week=True) + week_table()
    else:
        content = line("Engineering is closed. Last known 16:05.", button("Try again")) if offline else ""
        projects = ("All", ENG, PLANNER, ENGINE, "Personal")
        if phone:
            content += '<div class="segx"><span class="on">Today</span><span>Week</span><span>Links</span></div>'
            pills = "".join(f'<span class="pill{" on" if t == "All" else ""}">{t}</span>' for t in projects)
            content += f'<div class="filters">{pills}</div>'
        else:
            filters = "".join(button(t, selected=t == "All") for t in projects)
            content += f'<div class="ap-tools">{filters}</div>'
        content += counts(offline=offline) + ledger(phone=phone, offline=offline)
    frame = window("Progress", head + f'<div class="ap-content">{content}</div>', phone, offline)
    return f'<div class="phones">{frame}{phone_menu()}</div>' if phone else frame


def day(state):
    saved = state == "saved"
    rows = heading("Today", SUMMARY) + heading("Still to come")
    rows += line("17:30　Release check", "<small>30 min</small>")
    for time, item in [("18:00", LEFT[2]), ("Any", LEFT[0]), ("Any", LEFT[1])]:
        rows += line(item[0], "<small>Moved to Wed 30</small>") if saved else line(f"{time}　{item[0]}")
    if state in ("plan", "saved"):
        rows += heading("Tomorrow", "Saved" if saved else "Not saved")
        for time, item, reminder in PLAN:
            rows += line(f"{time}　{item[0]}", f"<small>{icon('bell')}{reminder}</small>")
    rows += heading("Done", 5)
    for title, _, detail in DONE:
        rows += line(f'{detail[-5:]}　{title}', '<input type="checkbox" checked disabled>' if title == DONE[0][0] else icon("check2"))
    rows += heading("Finished, not planned", 2)
    for title, _, detail in EXTRA:
        rows += line(title, f"<small>{detail.split(' merged')[0]}</small>")
    return f'<aside class="ap-day">{rows}</aside>'


def chats(phone):
    groups = [
        ("Today", [("Before the release check", "16:40"), ("Morning plan", "08:52")]),
        ("Yesterday", [("Why Monday slipped", "18:10")]),
        ("Last 7 days", [("Week before the holidays", "Wed 23"), ("Dentist and school pick-up", "Wed 23")]),
        ("Earlier", [("Spreading out the tax papers", "12 Dec")]),
    ]
    content = line(icon("search") + "Find a chat", button("Chats", "x", compact=True) if phone else "", "ap-field")
    for group, entries in groups:
        content += heading(group)
        for name, time in entries:
            actions = button("Rename", "edit", compact=True) + button("Delete", "trash", compact=True)
            content += line(name, f"<small>{time}</small>{actions}", "ap-on" if time == "16:40" else "")
    return f'<div class="ap-chats">{content}<small>Chats are kept on this device.</small></div>'


def commands():
    items = [("new", "Start a new chat. This one stays in your chats"), ("clear", "Clear the messages in this chat"),
             ("chats", "Find an earlier chat"), ("plan", "Plan tomorrow from what is left"), ("review", "Review today")]
    return '<div class="ap-card">' + "".join(
        line(f"<code>/{cmd}</code>{help_text}", style="ap-on" if cmd == "new" else "") for cmd, help_text in items
    ) + "</div>"


def ask(text):
    return f'<div class="ap-ask">{text}</div>'


def proposal(saved):
    answer = "Saved. Tomorrow is planned." if saved else "Here is tomorrow, from what is still open today. Nothing is saved yet."
    card = heading("Wednesday 30 December", "Saved" if saved else "Not saved")
    for time, item, reminder in PLAN:
        detail = item[1] + (" · was due today 18:00" if item == LEFT[2] else "")
        card += line(f"{time}　{item[0]}<small>{detail}</small>", f'{icon("bell")}{reminder}' +
                     ("" if saved else button("Edit", "edit", compact=True)))
    actions = button("Undo") if saved else button("Discard") + '<button class="ap-primary">Apply</button>'
    card += line("3 tasks, 3 reminders" + (" saved" if saved else ""), actions)
    result = ask(START[1]) + answer + f'<div class="ap-card">{card}</div>'
    if saved:
        return result + line("Reminders are off", button("Settings", "gear"), "ap-wait")
    return result + ask("Remind me to call Sam") + '<div class="ap-card">' + heading("call Sam", "Not saved") + line(
        "Add a time to get a reminder.", actions) + "</div>"


def conversation(state, mode):
    if state in ("empty", "cleared"):
        note = {
            "desktop": "Connect a model to ask anything. These four work without one." + button("Open settings"),
            "browser": "To ask anything, use Planner on your computer. These four work here.",
            "connected": "",
        }[mode]
        prompts = "".join(button(t) for t in START)
        toast = line("Chat cleared", button("Undo"), "ap-toast") if state == "cleared" else ""
        return f'<div class="ap-center"><strong>Ask about your day</strong>{prompts}<small>{note}</small></div>{toast}'
    if state in ("plan", "saved"):
        return proposal(state == "saved")
    if state == "review":
        return (ask(START[3]) + "Today so far, at 16:40: 5 of 8 planned tasks done, 3 left. "
                "2 more finished that were not planned." + ledger(review=True) + heading("Last 7 days") + week_table())
    if state == "progress":
        split = [(ENG, "3 of 4"), (PLANNER, "1 of 2"), (ENGINE, "0 of 1"), ("Personal", "1 of 1")]
        return (ask(START[2]) + "One thing is waiting for you: the crew dashboard review." + task(LEFT[0]) +
                counts() + "".join(line(*pair) for pair in split) + heading("2 more finished that were not planned."))
    if state == "error":
        errors = [
            "Anthropic refused the key. Check the key, then try again.",
            "Anthropic says you have reached a limit. Try again later.",
            "Couldn't reach Anthropic.",
            "This model is not available. Choose another in Settings.",
            "Couldn't read the key on this computer.",
            "Anthropic couldn't answer.",
        ]
        return ask(FOLLOWUP) + "".join(line(message, (button("Open settings") if i in (0, 3, 4) else "") +
                                            button("Try again"), "ap-failure") for i, message in enumerate(errors))
    text = ask(START[0])
    if state != "phone":
        text += heading("Read today's tasks and calendar")
    text += "Two things. Release check starts at 17:30, so you have about 50 minutes."
    text += task(LEFT[2], status="due 18:00", compact=True) + task(LEFT[0], status="no time set", compact=True)
    text += "The reminder snooze bug has no time set, so it can wait."
    if state == "answering":
        text += ask(FOLLOWUP) + ('<div>Contract types. It is the only one due '
                                '<span class="ap-last">today<span class="ap-caret"></span></span></div>')
    return text


def settings(mode):
    content = ""
    if mode != "browser":
        provider = {"none": "Choose", "saved": "Anthropic", "local": "A server on this computer"}[mode]
        card = line("Provider", button(provider, "down"))
        note = "The Assistant's four starter questions work without a model."
        if mode == "saved":
            card += line("API key", "Saved on this computer" + button("Change") + button("Remove"))
            card += line("Model", button("Claude Sonnet 5.6", "down"))
            note = ("When you send a message, Anthropic receives it with the tasks and events needed to answer. "
                    "Anthropic may charge you for use.")
        if mode == "local":
            card += line("Address", "Connected" + button("Change")) + line("Model", "The list comes from your server")
            note = "Your messages stay on this computer."
        content = heading("Model") + f'<div class="ap-card">{card}</div><small>{note}</small>'
    content += heading("Chats") + '<div class="ap-card">' + line("Saved chats<small>Kept on this device</small>", "6")
    return content + line("Delete all chats", button("Delete")) + "</div>"


def assistant(state, mode="connected"):
    phone = state.endswith("phone")
    menu = state.startswith("chats")
    title = "<strong>Assistant</strong>"
    if state == "settings":
        head = line(title, style="ap-head")
        return window("Settings", head + f'<div class="ap-content">{settings(mode)}</div>', settings=True)
    if state in ("ask", "commands", "cleared", "answering", "error", "chats"):
        title += "<small>Before the release check</small>"
    actions = button("Chats", "chat", menu, phone) + button("New chat", "plus", compact=phone)
    head = line(title, actions, "ap-head")
    if phone and menu:
        return window("Assistant", head + chats(True), phone=True)
    hint = "Ask about your day, or type /" if phone or mode != "connected" else "Ask anything, or type / for commands"
    send = button("Stop") if state == "answering" else button("Send", "up", compact=True)
    composer = commands() if state == "commands" else ""
    composer += line("/" if state == "commands" else hint, send, "ap-field")
    main = f'<div class="ap-chat"><div class="ap-thread">{conversation(state, mode)}</div>{composer}</div>'
    if phone:
        head += line(SUMMARY, icon("down"))
    else:
        main += day(state)
    if menu:
        main += chats(False)
    return window("Assistant", head + f'<div class="ap-body">{main}</div>', phone)


def draw(frame):
    if frame == "p-assistant-empty":
        return "".join(assistant("empty", mode) for mode in ("connected", "desktop", "browser"))
    if frame == "p-assistant-settings":
        return "".join(assistant("settings", mode) for mode in ("none", "saved", "local", "browser"))
    if frame.startswith("p-assistant-"):
        return assistant(frame.removeprefix("p-assistant-"))
    return progress(frame.removeprefix("p-progress-"))


def styles():
    # Gallery viewport sizes and the subset of Planner title-bar tokens used here.
    css = """
.ap{--wide:1280px;--desktop:800px;--compact:900px;--short:700px;--phone:390px;--tall:844px;
  --line-ap:var(--sp-1) solid var(--line);--edge:var(--sp-1) solid var(--line2);
  display:flex;flex-direction:column;text-align:left;font-variant-numeric:tabular-nums}
.ap-wide{width:var(--wide);height:var(--desktop);zoom:.9}
.ap-compact{width:var(--compact);height:var(--short)}
.ap-settings{width:var(--compact);height:var(--sp-540)}
.ap-mobile{width:var(--phone);height:var(--tall);position:relative}
.ap-mobile>.ap-body{position:static}
.ap :is(button,small,code){font:inherit;color:inherit}
.ap small{font-size:var(--fs-12);color:var(--t2)}
.ap strong{font-size:var(--fs-18);font-weight:500}
.ap button,.ap-bar,.ap-tabs,.ap-tools,.ap-line,.ap-line>div,.ap-bar b,.ap-user{display:flex;align-items:center;gap:var(--sp-8)}
.ap button{flex:none;display:inline-flex;justify-content:center;min-height:var(--sp-28);background:none;
  border:0;border-radius:var(--r-6);padding:0 var(--sp-8);white-space:nowrap}
.ap :is(.ap-on,button:hover){background:var(--sel)}
.ap .ap-primary,.ap .ap-user,.ap .ap-toast{background:var(--btn);color:var(--btnt)}
.ap .ap-user{border-radius:50%;justify-content:center;width:var(--sp-24);height:var(--sp-24);font-size:var(--fs-12)}
.ap-bar{height:var(--sp-44);padding:0 var(--sp-12);gap:var(--sp-6);white-space:nowrap}
.ap-bar b{flex:1;justify-content:center;font-weight:500}
.ap-mark{width:var(--sp-20);height:var(--sp-20)}
.ap-body{display:flex;flex:1;min-height:0;position:relative}
.ap-sheet,.ap-chat,.ap-rail,.ap-center{display:flex;flex-direction:column;min-width:0}
.ap-sheet,.ap-chat{flex:1;background:var(--main)}
.ap-sheet{border-radius:var(--r-12) 0 0 0;border:var(--line-ap)}
.ap-rail{width:var(--sp-224);padding:var(--sp-12);gap:var(--sp-4)}
.ap-rail button{justify-content:flex-start}
.ap-rail footer{margin-top:auto;border-top:var(--line-ap);padding-top:var(--sp-8)}
.ap-compact .ap-rail{width:var(--sp-48);align-items:center;gap:var(--sp-24)}
.ap-month{display:grid;grid-template-columns:repeat(7,1fr);justify-items:center;font-size:var(--fs-12)}
.ap-month span{line-height:var(--sp-24)}
.ap-line{min-height:var(--sp-32);gap:var(--sp-6)}
.ap-line>div{flex:1;flex-wrap:wrap;row-gap:0}
.ap-line small{display:inline-flex;align-items:center;gap:var(--sp-4)}
.ap-heading{margin-top:var(--sp-10);font-weight:600;font-size:var(--fs-12)}
.ap-head{min-height:var(--sp-52);border-bottom:var(--line-ap);padding:0 var(--sp-20)}
.ap-head button,.ap-card button,.ap-task button,.ap-failure button,.ap-center button,.ap-wait button{border:var(--edge)}
.ap-content,.ap-chat{padding:var(--sp-16) var(--sp-24)}
.ap-content>.ap-line:not(.ap-heading),.ap-card>.ap-line+.ap-line,.ap-task+.ap-task{border-top:var(--line-ap)}
.ap-task input,.ap-day input{margin:0;accent-color:var(--btn);width:var(--sp-15);height:var(--sp-15)}
.ap input:not(:checked){appearance:none;box-sizing:border-box;border:1px solid var(--t2);border-radius:var(--r-3)}
.ap input:checked:disabled{appearance:none;background:var(--t2);border-radius:var(--r-3);display:grid;place-items:center}
.ap input:checked:disabled:after{content:"✓";color:var(--main);font-size:var(--fs-12);line-height:1}
.ap-compact .ap-content{padding-block:var(--sp-8)}
.ap .ap-wait{color:var(--amber-text)}
.ap .ap-failure{color:var(--red);background:var(--red-bg);padding:var(--sp-10);margin:var(--sp-8) 0;border-radius:var(--r-8)}
.ap-failure button{color:var(--t1);background:var(--main)}
.ap-tools{flex-wrap:wrap}
.ap-counts{display:flex;gap:var(--sp-36);margin:var(--sp-16) 0 var(--sp-8)}
.ap-counts strong{font-size:var(--fs-24);margin-right:var(--sp-8)}
.ap-marks{display:flex;gap:var(--sp-4);margin-bottom:var(--sp-12)}
.ap-marks i{flex:1;height:var(--sp-6);border-radius:var(--r-3);background:var(--sel)}
.ap-marks .ap-filled,.ap-caret{background:var(--t1)}
.ap table{width:100%;border-collapse:collapse;text-align:right;font:inherit;color:inherit}
.ap :is(td,th){border-bottom:var(--line-ap);height:var(--sp-44);font-weight:400}
.ap :is(th,td):first-child{text-align:left}
.ap :is(th,td[colspan]){color:var(--t2)}
.ap-day{width:var(--sp-320);padding:0 var(--sp-16);border-left:var(--line-ap)}
.ap-day .ap-line{min-height:var(--sp-30)}
.ap-day .ap-heading:first-child{font-size:var(--fs-15)}
.ap-chat{gap:var(--sp-12)}
.ap-thread{display:flex;flex-direction:column;flex:1;min-height:0;line-height:1.5}
.ap-thread>.ap-task{min-height:var(--sp-40)}
.ap-ask{align-self:flex-end;background:var(--raise);padding:var(--sp-10) var(--sp-16);border-radius:var(--r-14);margin:var(--sp-12) 0}
.ap-field,.ap-card,.ap-chats{border:var(--edge);border-radius:var(--r-12);padding:var(--sp-8) var(--sp-12);background:var(--main)}
.ap-field{color:var(--t2)}
.ap-field button{background:var(--sel)}
.ap-card{margin:var(--sp-12) 0}
.ap-card .ap-line,.ap-chats .ap-line{min-height:var(--sp-40)}
.ap-card .ap-heading{margin:0}
.ap code{font-family:var(--mono);width:var(--sp-76)}
.ap-chats{position:absolute;top:var(--sp-4);right:var(--sp-110);width:var(--sp-420);
  box-shadow:0 var(--sp-12) var(--sp-36) var(--line2);padding:var(--sp-16)}
.ap-chats>small{display:block;margin-top:var(--sp-16)}
.ap-center{flex:1;align-items:center;justify-content:center;gap:var(--sp-12)}
.ap-content .ap-center{height:var(--sp-440)}
.ap-center button{min-height:var(--sp-36);padding:0 var(--sp-16)}
.ap-center small button{margin-left:var(--sp-8)}
.ap-toast{align-self:flex-end;padding:var(--sp-6) var(--sp-12);border-radius:var(--r-8)}
.ap-last{white-space:nowrap}
.ap-caret{display:inline-block;vertical-align:middle;width:var(--sp-6);height:var(--sp-15)}
#p-assistant-review .ap-wide{height:calc(var(--desktop) + var(--sp-340))}
#p-assistant-review .ap-thread :is(td,th){height:var(--sp-32)}
#p-assistant-review .ap-task{font-size:var(--fs-12)}
.ap-mobile .ap-sheet{border:0;border-radius:0}
.ap-mobile .ap-day{width:100%;border:0}
.ap-overlay{position:absolute;inset:0;background:var(--line2);display:flex;align-items:end}
.ap-overlay>div{width:100%;border-radius:var(--r-22) var(--r-22) 0 0;background:var(--main);padding:var(--sp-16)}
.ap-overlay .ap-line{min-height:var(--sp-48);border-bottom:var(--line-ap)}
.ap-mobile .ap-line{padding:0 var(--sp-12)}
.ap-mobile .ap-head{min-height:var(--sp-52)}
.ap-mobile .ap-head small{width:100%}
.ap-mobile .ap-content,.ap-mobile .ap-chat{padding:var(--sp-8) var(--sp-12)}
.ap-mobile .ap-content .ap-line,.ap-mobile .ap-thread .ap-line{padding:0}
.ap-mobile button{min-height:var(--sp-44);min-width:var(--sp-44)}
.ap-mobile .ap-chats{position:static;width:100%;border:0;box-shadow:none;padding:var(--sp-8)}
.ap-mobile .ap-chats .ap-line{padding:0;gap:var(--sp-4)}
.ap-mobile .ap-chats .ap-field{padding-left:var(--sp-12)}
.ap-mobile .filters{flex-wrap:wrap;padding:var(--sp-8) 0}
.ap-mobile .ap-counts{gap:var(--sp-24);margin-top:var(--sp-6)}
.ap-mobile .ap-task{min-height:var(--sp-44)}
.ap-mobile .ap-task small{margin-left:auto}
.ap-mobile .ap-heading{margin-top:0;min-height:var(--sp-24)}
.ap-tabs{justify-content:space-around;padding:var(--sp-6);border-top:var(--line-ap)}
.ap-tabs button{flex-direction:column;gap:var(--sp-4);font-size:var(--fs-11)}
.ap-tabs .ic{width:var(--sp-20);height:var(--sp-20)}
"""
    source = (ROOT / "artifacts/planner-title-bar-tabs.html").read_text(encoding="utf-8")
    names = sorted(set(re.findall(r"var\((--(?:sp|r|fs)-\d+)\)", css)))
    tokens = [re.search(re.escape(name) + r":\s*[^;]+;", source)[0] for name in names]
    return ".ap{" + "".join(tokens) + "}\n" + css


def update_block(page, name, target, content):
    # Only replace our own block, even if later passes add more frames or styles.
    marker = "/* {} */" if name == "styles" else "<!-- {} -->"
    start = marker.format(f"Assistant and Progress {name}")
    end = marker.format(f"End Assistant and Progress {name}")
    block = f"{start}\n{content}\n{end}\n"
    if start in page:
        first = page.index(start)
        last = page.index(end + "\n", first) + len(end) + 1
        return page[:first] + block + page[last:]
    pos = page.index(target)
    return page[:pos] + block + page[pos:]


def main():
    brief = BRIEF.read_text(encoding="utf-8")
    frames = re.findall(r"^\| `(p-[\w-]+)` \| (.*?) \|$", brief, re.M)
    if len(frames) != 20 or len(dict(frames)) != 20:
        raise ValueError("Expected 20 distinct Assistant and Progress frames")
    links, sections = [], []
    for frame, caption in frames:
        title = frame[2:].replace("-", " · ", 1).replace("-", " ").title()
        links.append(f'<a href="#{frame}">{title}</a>')
        sections.append(f'<section id="{frame}"><h2>{title}</h2><p>{escape(caption)}</p>{draw(frame)}</section>')
    page = PAGE.read_text(encoding="utf-8")
    page = update_block(page, "styles", "</style>", styles())
    page = update_block(page, "links", "</nav>", "".join(links))
    group = '<p class="group-h">Assistant and Progress</p>\n' + "\n".join(sections)
    page = update_block(page, "frames", '<section id="logo-mark">', group)
    page = page.replace("there is no assistant and no documents in this version",
                        "Assistant and Progress are planned")
    page = page.replace("246 screens, each drawn at 1160 by 700 (phones at 390 by 780)", "Planner screens")
    PAGE.write_text(page, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
