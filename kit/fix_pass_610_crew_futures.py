#!/usr/bin/env python3
"""Pass 610. Register the local Crew Futures walkthrough in Engineer Designs.

Run from any directory. Replace only this pass's three marked ranges so
later changes to other frames, grouping and styling remain independent.
"""
import argparse
import json
from hashlib import sha256
from html import escape
from pathlib import Path

from fix_pass_605_crew_bot_results import bot_face

PAGE = Path(__file__).resolve().parents[1] / "artifacts" / "engineer-designs.html"
PREFIX = "crew-futures-"

CSS = """
.app.ftr{display:flex;align-items:center;justify-content:center;gap:20px;flex-wrap:wrap;width:100%;height:auto;padding:30px 16px;min-height:440px;background:var(--bg);font-size:13px;line-height:1.5;color:var(--t3)}
.ftr .fx-dialog,.ftr .fx-compose{width:min(100%,610px);min-width:0;display:flex;flex-direction:column;gap:16px;padding:21px 22px;background:var(--main);border-radius:18px;border:1px solid var(--line2);box-shadow:0 8px 24px var(--line);overflow-wrap:anywhere}
.ftr .fx-compact{width:min(100%,452px)}
.ftr .fx-line,.ftr .fx-right{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
.ftr .fx-right{justify-content:flex-end}
.ftr .fx-scope{justify-content:flex-start;font-size:11.5px}
.ftr .fx-title{font-size:16px}
.ftr :is(strong,summary,.fx-lead){font-weight:500;color:var(--t1)}
.ftr .fx-lead{font-size:15px}
.ftr .fx-text{font-size:15px;color:var(--t1)}
.ftr .fx-tag{border-radius:99px;padding:3px 8px;background:var(--raise);font-size:11.5px;font-weight:500;color:var(--t2)}
.ftr .fx-stack,.ftr .fx-note,.ftr .fx-divider{display:grid;grid-template-columns:minmax(0,1fr);gap:8px}
.ftr .fx-note{background:var(--raise);border-radius:12px;padding:14px}
.ftr .fx-divider{border-top:1px solid var(--line);padding-top:12px}
.ftr .fx-fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(205px,100%),1fr));gap:12px}
.ftr label{display:grid;gap:5px;font-size:12px}
.ftr :is(button,select,input,textarea){font-family:inherit;font-size:13px;color:var(--t1);background:var(--main);border-radius:9px;border:1px solid var(--line2);accent-color:var(--btn)}
.ftr :is(select,input[type=text],textarea){width:100%;min-width:0;padding:8px 10px;min-height:37px}
.ftr button{padding:5px 10px;font-weight:500;background:var(--raise)}
.ftr .fx-primary{background:var(--btn);color:var(--btnt);min-height:32px;padding:6px 14px}
.ftr button:disabled{opacity:.5}
.ftr .fx-quiet{border-color:transparent;background:transparent;padding:4px 8px}
.ftr .fx-danger{color:var(--red)}
.ftr :is(input,select,button,textarea,summary):focus-visible{outline:2px solid var(--c1);outline-offset:2px}
.ftr .fx-table{border:1px solid var(--line2);border-radius:9px;overflow:hidden}
.ftr table{width:100%;table-layout:fixed;border-collapse:collapse;font-size:12.5px;color:var(--t1);margin:0}
.ftr :is(td,th){padding:9px;text-align:left;font-weight:400;white-space:normal;overflow-wrap:anywhere}
.ftr th{font-weight:500}
.ftr thead{background:var(--raise);color:var(--t2)}
.ftr tbody tr{border-top:1px solid var(--line)}
.ftr summary{cursor:pointer;padding:4px 0}
.ftr summary::marker{color:var(--t3)}
.ftr :is(code,pre){font:11.5px/1.5 var(--mono);color:var(--t2)}
.ftr pre{white-space:pre-wrap;padding:10px;border-radius:9px;background:var(--raise);margin:0}
.ftr small{display:block;font-size:11.5px}
.ftr .fx-properties{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:4px 12px;margin:0}
.ftr .fx-properties dd{margin:0;color:var(--t1)}
.ftr textarea{width:100%;min-width:0;resize:vertical;padding:8px 10px}
.ftr .fx-list{display:grid;gap:9px;margin:0;padding-left:20px}
.ftr .fx-item{padding:8px 0;border-bottom:1px solid var(--line)}
.ftr .fx-tick{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--t2);min-height:30px}
.ftr .fx-compare label{cursor:pointer}
.ftr .fx-toggle{position:absolute;opacity:0;width:1px;height:1px}
.ftr .fx-reset{padding:4px 10px;background:var(--raise);border:1px solid var(--line2);border-radius:9px;color:var(--t1)}
.ftr .fx-toggle:focus-visible~.fx-line .fx-reset{outline:2px solid var(--c1)}
.ftr .fx-toggle:checked~* .fx-before,.ftr .fx-toggle:not(:checked)~* .fx-after,.ftr .fx-toggle:checked~.fx-before,.ftr .fx-toggle:not(:checked)~.fx-after{display:none}
.ftr .fx-narrow{width:min(100%,360px);padding:18px 14px;max-height:812px;overflow-y:auto}
.ftr .fx-narrow>*{flex-shrink:0}
.ftr .fx-narrow :is(td,th){font-size:11.5px;padding:6px 4px}
.ftr .fx-compose{width:min(100%,420px);border-radius:16px;padding:14px}
.ftr .fx-seg{background:var(--raise);display:inline-flex;align-items:center;border-radius:8px;padding:2px;gap:5px}
.ftr .fx-seg strong{background:var(--main);border:1px solid var(--line);padding:2px 8px;border-radius:6px}
.ftr .fx-seg span{padding:0 7px;font-size:12px}
.ftr .fx-fork{display:flex;align-items:center;justify-content:center}
.ftr .fx-fork svg{height:16px;width:16px}
.ftr .fx-review{width:min(100%,740px);padding:16px;min-width:0;background:var(--main);border-radius:14px}
.ftr .fx-review .p605-racts{max-width:100%}
.ftr .fx-review .p605-rdisc summary{padding:6px 10px}
.ftr .fx-warning{display:flex;align-items:center;gap:10px;padding:10px 12px;margin-bottom:8px;border-radius:10px;background:var(--amber-bg);border:1px solid var(--amber-line);color:var(--t1)}
.ftr .fx-warning .ic{flex:none;color:var(--amber)}
.ftr .fx-warning small{margin-top:2px;font-size:12px;color:var(--t3)}
@media(max-width:560px){.app.ftr{padding:14px 6px}.ftr .fx-dialog{padding:18px 14px}.ftr :is(td,th){padding:6px 4px;font-size:11.5px}}
"""


def button(label, kind="quiet", disabled=False):
    attr = ' class="fx-' + kind + '"' if kind else ""
    return f'<button type="button"{attr}{" disabled" if disabled else ""}>{label}</button>'


def line(*items, extra=""):
    return f'<div class="fx-line {extra}">{"".join(items)}</div>'


def box(*items, kind="stack"):
    return f'<div class="fx-{kind}">{"".join(items)}</div>'


def tag(label):
    return f'<span class="fx-tag">{label}</span>'


def field(label, *choices):
    options = "".join(f"<option>{escape(text)}</option>" for text in choices)
    return f"<label>{label}<select>{options}</select></label>"


def check(label, selected=False):
    return f'<label class="fx-tick"><input type="checkbox"{" checked" if selected else ""}>{label}</label>'


def table(head, *rows):
    header = "".join(f'<th scope="col">{title}</th>' for title in head)
    body = []
    for name, *values in rows:
        if len(values) != len(head) - 1:
            raise ValueError("Incomplete comparison")
        cells = "".join(f"<td>{value}</td>" for value in values)
        body.append(f'<tr><th scope="row">{name}</th>{cells}</tr>')
    return box(f'<table><thead><tr>{header}</tr></thead><tbody>{"".join(body)}</tbody></table>', kind="table")


def details(title, content, expanded=False):
    return f'<details{" open" if expanded else ""}><summary>{title}</summary>{content}</details>'


def dialog(*items, size=""):
    title = line('<strong class="fx-title">Explore consequences</strong>',
                 '<button type="button" class="fx-quiet" aria-label="Close">&times;</button>')
    scope = line(tag("Local simulation"), "Synthetic data only. No project code runs or changes.", extra="fx-scope")
    return box(title, scope, *items, kind=f"dialog {size}")


FIND = "Find a missing decision"
COMBINE = "Combine behaviors"
REHEARSE = "Rehearse a policy change"
STRESS = "Test an offline restart"
THEME = "Workspace theme"
EVENT = "The company switches from Dark to Light."
INTENT = "One person chose the setting. Another accepted the default. See whether the app can still tell them apart."
READY = "Ready to replay"
QUESTION = "Decision needed"
COMPLETE = "Replay complete"
SAVED = "Decision recorded"
LEGACY = "Older records still contain only the saved value. The original choice cannot be recovered."
KEEP = "Keep personal choices"
FOLLOW = "Follow the organization default"
OFFLINE = "Allow offline access"
LOCK = "Enforce policy immediately"
ALERT = "Couldn&rsquo;t load this experiment. Refresh to check its status."


def heading(status, mode=FIND, name=THEME, event=EVENT, *, another_thread=False, busy=False):
    notice = "<small>Saved in a different thread. A new replay will use this thread&rsquo;s profile.</small>" if another_thread else ""
    return line(button("&larr; Experiments", disabled=busy), tag(status)) + (
        f'<div><strong class="fx-lead">{name} &middot; {mode}</strong>'
        f'<small>{event}</small>{notice}<small>Revision <code>a64ec80c172b</code></small></div>'
    )


def history(rows=()):
    title = line('<strong class="fx-lead">&#8634; Project history</strong>', button("Refresh"))
    records = [line(f"<span><strong>{name}</strong> &middot; {mode}<small>13 Dec 2026, {time}</small></span>",
                    f"<span>{status}</span>") for name, mode, time, status in rows]
    return box(title, *(records or ["No saved experiments yet."]), kind="divider")


def setup(mode=FIND):
    modes = [FIND, REHEARSE, COMBINE, STRESS]
    return box(field("Example", THEME, "Notifications", "Permissions"),
               field("Experiment", mode, *(item for item in modes if item != mode)), kind="fields")


def note(*items):
    return box(*(item if item.startswith("<") else f"<div>{item}</div>" for item in items), kind="note")


def disclosure(name, sample):
    return details(name, f"<pre>{escape(sample)}</pre>")


def guidance(expanded=False, *, limited=False, available=True):
    disclaimer = "Selection doesn&rsquo;t confirm that a worker read a skill."
    if not available:
        return details("Skills &middot; 0 selected", "Skill library unavailable. " + disclaimer, expanded)
    gaps = {
        "orbyn-ui-design": ("Explicit only", "Excluded by the active profile"),
        "orbyn-webapp-testing": ("Unavailable", "Missing from the active library"),
    } if limited else {}
    rows = []
    for name, check_text in [
        ("how", "Trace the saved state through restart"),
        ("language-best-practices", "Check the serialized setting"),
        ("orbyn-backend-design", "Compare persisted values"),
        ("orbyn-data-migration", "Check whether older records retain intent"),
        ("orbyn-plan", "Identify the policy decision"),
        ("orbyn-ui-design", "Compare the two visible outcomes"),
        ("orbyn-webapp-testing", "Check the changed default after reload"),
        ("tdd", "Replay the expected outcome"),
    ]:
        if name in gaps:
            state, reason = gaps[name]
            rows.append(box(line(f"<strong>{name}</strong>", f"{state} &middot; Unavailable"),
                            f"<div>{check_text}</div><div>{reason}</div>", kind="item"))
            continue
        rows.append(box(line(f"<strong>{name}</strong>", "Selected &middot; Tool"),
                        check_text, f"<code>{sha256(name.encode()).hexdigest()[:12]}</code>", kind="item"))
    return details(f"Skills &middot; {len(rows) - len(gaps)} selected", (
        "Profile &middot; default. " + disclaimer
        + "".join(rows) + details("Other skills &middot; 42", "architect &middot; Outside this experiment")
    ), expanded)


def manual_copy():
    sample = (
        "Futures &middot; Workspace theme &middot; Find a missing decision\n"
        "Synthetic replay only. Verify these assumptions against the project before relying on them.\n"
        f"{EVENT}\nRevision: a64ec80c172b\nInput digest: {sha256(b'example').hexdigest()}\n"
        "Status: Inconclusive\nDecision: No decision recorded\nReplay input\n"
        '{"operation":{"kind":"paradox","fixture":"theme"}}\nObserved evidence\n'
        '{"outcome":"inconclusive","reason":"Service restarted during replay."}'
    )
    return box(line(button("Copy Crew brief"), "Copy the brief manually below."),
               f'<textarea aria-label="Crew brief" rows="5" readonly>{sample}</textarea>')


def footer(pending=False, copied=False):
    status = "Copied. Paste it into Crew when ready." if copied else "Includes the model, evidence and decision. Nothing is sent."
    return guidance() + line(button("Copy Crew brief"), status) + line(
        button("Delete"), button("Cancel experiment") if pending else "", button("New replay", ""))


def decision(custom=False, selected=False):
    selection = field("Your decision", "Describe another rule", "Decide later", "Dismiss this question") if custom else field(
        "Your decision", "Choose a rule or defer", KEEP, "Enforce the default", "Describe another rule", "Decide later", "Dismiss this question")
    if selected:
        selection = selection.replace(f"<option>{KEEP}", f"<option selected>{KEEP}")
    rule = ('<label>Your rule<input type="text" value="Wait for the policy when offline.">'
            '<small>Use one line without secrets. Custom rules are recorded without replay.</small></label>') if custom else ""
    return box(selection, rule, line("Records intent on this device. No code changes.",
               button("Save and replay" if selected else "Save decision", "primary", not (custom or selected))), kind="divider")


def comparison(key, changed):
    after = table(("History", "Model result", "Keep choices", "Enforce default"),
                  ("Inherited", "Dark", "Light", "Light"), ("Chose explicitly", "Dark", "Dark", "Light"))
    before = table(("History", "Visible", "Saved value"),
                   ("Inherited", "Dark", "Dark"), ("Chose explicitly", "Dark", "Dark"))
    toggle = f'fx-default-{key}'
    return box(
        f'<input class="fx-toggle" type="checkbox" aria-label="Change company default" id="{toggle}"{" checked" if changed else ""}>',
        line('<strong><span class="fx-after">After restart</span><span class="fx-before">Before the change</span></strong>',
             f'<label for="{toggle}" class="fx-reset"><span class="fx-before">Change default to Light</span><span class="fx-after">Reset default</span></label>'),
        box(after, kind="after"), box(before, kind="before"), kind="compare fx-stack")


def paradox(key, recorded=False, narrow=False):
    replay = note("<strong>Replay with your rule</strong>", "All replayed histories satisfy the agreed rule.",
                  table(("History", "Result"), ("Inherited", "Light"), ("Chose explicitly", "Dark"))) if recorded else ""
    return dialog(heading(SAVED if recorded else QUESTION),
                  line("<strong>The original replay found a policy choice</strong>", "13 histories examined"),
                  '<div class="fx-text">Saving only the resolved value erases whether the person chose it. Should an explicit choice survive a change to the default?</div>',
                  comparison(key, True), replay, LEGACY,
                  disclosure("Replay evidence", '{"outcome":"decision","historiesExamined":13,"legacyAmbiguous":true}'),
                  "<strong>Saved choice &middot; Keep personal choices</strong>" if recorded else decision(selected=narrow),
                  footer(not recorded, recorded), size="fx-narrow" if narrow else "")


def compose():
    icon = ('<button type="button" title="Explore consequences" aria-label="Explore consequences" class="fx-fork">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
            '<circle cx="6" cy="5" r="3"/><circle cx="18" cy="5" r="3"/><circle cx="12" cy="19" r="3"/>'
            '<path d="M6 8v1q0 3 3 3h6q3 0 3-3V8M12 12v4"/></svg></button>')
    return box("<strong>Workspace defaults</strong>", "Ask Crew about this project&hellip;",
               line('<div class="fx-seg"><strong>Team</strong><span>Solo</span></div>', icon, extra="fx-scope"),
               kind="compose")


def opt_in():
    return note("<strong>Try a future change before you build it.</strong>",
                "Compare how two people experience the same setting after a policy change. This project&rsquo;s replays and decisions stay on this device.",
                "<div>" + button("Enable for this project", "primary") + "</div>")


def model(expanded=True):
    return details("Model a project setting", box(
        "Use the example&rsquo;s values with your own storage and restart rules. Closing this section restores the built-in example.",
        "<strong>Setting assumptions</strong>",
        '<label>Setting name<input type="text" value="Project appearance"><small>Use a short name without secrets. This description stays in local history.</small></label>',
        box(field("Saved state", "Resolved value only", "Value and personal override", "Value and explicit-choice flag", "A source is unavailable"),
            field("After restart", "Keep the saved value", "Follow the new default", "Read the personal override"), kind="fields"),
        field("Agreed rule", "No rule yet", KEEP, "Enforce the current default"),
        "<small>If a rule is settled, Crew checks for a regression.</small>",
        check("Older records contain only the resolved value", True)), expanded)


def model_summary():
    return note("<strong>Assumptions for Project appearance</strong>",
                '<dl class="fx-properties"><dt>Saved state</dt><dd>Resolved value only</dd>'
                '<dt>After restart</dt><dd>Keep the saved value</dd>'
                '<dt>Agreed rule</dt><dd>No rule yet</dd>'
                '<dt>Older value-only rows</dt><dd>Included</dd></dl>')


def requirements():
    return dialog(setup(COMBINE), note(f"<strong>{EVENT}</strong>",
        "Select at least two requirements. See which can coexist when the device goes offline.",
        "<strong>Requirements</strong>", check(KEEP, True), check(FOLLOW), check(OFFLINE, True), check(LOCK)),
        box(button("Preview experiment &rarr;", "primary"), kind="right"),
        history(), "<div>" + button("Disable for this project") + "</div>", size="fx-compact")


def combinations(conflict):
    rows = [("Model 1", "Dark", "Unavailable"), ("Model 2", "Light", "Dark")]
    if not conflict:
        rows.append(("Combined", "Dark", "Dark"))
    result = table(("Model", "After change", "Offline"), *rows)
    if conflict:
        return dialog(heading(QUESTION, COMBINE),
            '<div class="fx-text">The client is offline when the policy changes. Serve cached data or wait for the new policy?</div>',
            result, '<ol class="fx-list"><li>Save an explicit choice</li><li>Disconnect</li><li>Change the organization default</li><li>Read the setting</li></ol>',
            f"<div>{OFFLINE} &middot; Failed</div>", f"<div>{LOCK} &middot; Passed</div>",
            table(("Requirement", "Needs", "Model 1"), (OFFLINE, "Dark", "Unavailable"), (LOCK, "Unavailable", "Unavailable")),
            disclosure("Replay evidence", '{"outcome":"decision","patch":null}'),
            "<div>" + button("Revise requirements", "") + "</div>", decision(True), footer(True))
    return dialog(heading(COMPLETE, COMBINE),
                  '<div class="fx-text">The combined model satisfied all selected examples.</div>',
                  result, f"<div>{KEEP} &middot; Passed</div>", f"<div>{OFFLINE} &middot; Passed</div>",
                  disclosure("Replay evidence", '{"outcome":"completed","checks":[{"passed":true},{"passed":true}]}'), footer())


def review_card(number, role, summary, warning=None, decision=None, failed=False):
    name = "Builder" if role == "build" else "Reviewer"
    status = "Failed" if failed else "Done"
    badge = ('<span class="p597-fpill err"><i class="p597-sdot red p605-static"></i>Failed</span>' if failed else
             '<span class="p597-fpill p605-ok"><svg class="ic xs" aria-hidden="true"><use href="#i-check"/></svg>Done</span>')
    branch = '<span class="p605-wt">wt/appearance</span>' if role == "build" else ""
    head = (
        '<div class="p605-rhd"><div class="p605-rwho">'
        f'<div class="p597-halo {"err" if failed else role} sz-28">{bot_face(role, "sz-24")}</div>'
        f'<b class="p605-rname">{name}</b>{branch}<span class="p605-rtask">task-0a4e{number}</span></div>'
        f'<div class="p605-racts">{badge}<span class="p605-open">&#8617; Reply</span>'
        '<span class="p605-open">Open session<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg></span></div></div>'
    )
    body = ""
    if warning:
        title, message = warning
        body += (f'<div class="fx-warning" role="status" aria-label="{escape(title)}"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
                 f'<div><b>{escape(title)}</b><small>{escape(message)}</small></div></div>')
    if decision:
        body += f'<div class="p605-rlead">{escape(decision)}</div>'
    if role == "review":
        body += ('<details class="p605-rdisc"><summary><svg class="ic xs p605-chv" aria-hidden="true"><use href="#i-right"/></svg>'
                 f'Original summary</summary><div class="p605-rdisc-body">{escape(summary)}</div></details>')
    else:
        body += f'<div class="p605-rlead">{escape(summary)}</div>'
    return (f'<article class="p605-rcard{" is-err" if failed else ""}" aria-label="{name} result: {status}">'
            f'{head}<div class="p605-rbody">{body}</div></article>')


def reviews():
    task = "sha256:" + sha256(b"example appearance checks").hexdigest()
    commit = sha256(b"example appearance revision").hexdigest()[:40]
    findings = "Add a restart test for inherited settings."
    outcome = "Both histories restore the expected theme after restart."
    change = dict(verdict="request_changes", reviewId="review-1", summary=findings)
    approved = dict(verdict="approve", reviewId="review-2", task=task, commit=commit, summary=outcome)
    return box(
        review_card(1, "build", "Stored personal appearance choices separately from the company default.",
                    ("Review required", "Independent review by @review before closing.")),
        review_card(2, "review", json.dumps(change), decision=f"Changes requested. {findings}"),
        review_card(3, "review", json.dumps(approved),
                    decision=f"Independent review approved. Crew task {task} passed all keyed checks at {commit}. {outcome}"),
        review_card(4, "build", "Updated the settings migration.",
                    ("Unverified", "No independent reviewer available. Work remains unverified.")),
        review_card(5, "review", json.dumps(dict(verdict="approve", reviewId="review-3")),
                    ("Unverified", "IndependentReviewGate: unverified. The checkout verification timed out."), failed=True),
        review_card(6, "review", json.dumps(dict(verdict="approve")),
                    ("Unverified", "No verified review decision was recorded.")),
        review_card(7, "build", "Added the appearance selector.",
                    ("Review required", "Independent review is required before closing.")),
        kind="review p605-rstack")


def frames():
    yield "entry", "Team entry and opt-in", "The branch icon beside Team opens a local dialog. Solo, scratch, archived and remote threads have no action.", (
        compose() + dialog('<span role="status">Loading experiments&hellip;</span>', size="fx-compact") + dialog(opt_in(), history()))
    yield "setup", "Setting assumptions", "Choose a built-in example or expand Model a project setting. Closing the disclosure restores the example.", dialog(
        setup(), note(f"<strong>{EVENT}</strong>", INTENT), model(),
        box(button("Preview experiment &rarr;", "primary"), kind="right"), history(),
        "<div>" + button("Disable for this project") + "</div>")
    yield "preview", "Preview, stop and recover", "Running experiments can be stopped. Refresh a failed read. Changed inputs need a fresh preview.", (
        dialog(heading(READY, name="Project appearance", another_thread=True), model_summary(), note(INTENT, "Up to 60 seconds. You can stop the replay."), guidance(),
               box(button("Run replay", "primary"), kind="right"),
               line(button("Delete"), button("Cancel experiment")), size="fx-compact") +
        dialog(heading("Starting replay&hellip;", busy=True), guidance(),
               box(button("Check status", "", True), button("Stop replay", ""), kind="right"), size="fx-compact") +
        dialog(heading("Replaying"), guidance(), box(button("Check status", ""), button("Stop replay", ""), kind="right"), size="fx-compact") +
        dialog(line(f'<span class="fx-danger">{ALERT}</span>', button("Refresh", "")),
               heading("Inputs changed"), "The original inputs changed. Create a new preview to continue.",
               guidance(), line(button("Delete"), button("New replay", "")), size="fx-compact") +
        dialog(heading("Inconclusive"), '<div class="fx-text">Service restarted during replay.</div>',
               disclosure("Replay evidence", '{"outcome":"inconclusive"}'), guidance(), manual_copy(),
               line(button("Delete"), button("New replay", "")), size="fx-compact"))
    yield "paradox", "Two histories, one saved value", "Use Reset default and Change default to Light to compare the histories. A choice is required before saving.", paradox("wide")
    yield "recorded", "Saved decision and replay", "The owner kept personal choices. The second replay uses a separate override and retains the original comparison.", paradox("recorded", True)
    rows = [(THEME, FIND, "10:18 am", SAVED), ("Notifications", REHEARSE, "10:14 am", "Cancelled"),
            ("Permissions", COMBINE, "10:12 am", "Deferred"), (THEME, STRESS, "10:08 am", "Inconclusive")]
    yield "history", "Project history and recovery", "Turn off new replays without clearing saved results. Deleting a saved record requires a second action.", (
        dialog(setup(), note(f"<strong>{EVENT}</strong>", INTENT), model(False),
               box(button("Preview experiment &rarr;", "primary"), kind="right"), history(rows),
               "Disable Futures and cancel pending previews and running experiments? Saved results stay here.",
               box(button("Keep enabled", ""), button("Disable Futures", "danger"), kind="right"), size="fx-compact") +
        dialog(opt_in(), history(rows), size="fx-compact") +
        dialog(heading("Cancelled", REHEARSE, "Notifications", "The team mutes notifications that used to be enabled."),
               guidance(), "Delete this experiment and its saved decision?",
               box(button("Keep", ""), button("Delete permanently", "danger"), kind="right"), size="fx-compact"))
    yield "skills", "Skill selection and evidence", (
        "Selected skills show the delivery route and content digest. Excluded and missing skills retain their checks. "
        "A separate example shows the unavailable library."
    ), "".join(dialog(
        heading(READY), note(INTENT, "Up to 60 seconds. You can stop the replay."),
        guidance(True, limited=limited, available=available),
        box(button("Run replay", "primary"), kind="right"), line(button("Delete"), button("Cancel experiment")),
        size="fx-compact") for limited, available in [(False, True), (True, True), (False, False)])
    yield "rehearse", "Rehearse a future policy", "The same lock and unlock run against both storage designs. Disagreement leaves the result unknown.", dialog(
        heading(COMPLETE, REHEARSE),
        '<div class="fx-text">Both local replays agreed for each candidate. Inspect the restored value after removing the lock.</div>',
        "Enforce the new default, restart and remove the lock.",
        table(("Design", "Typed replay", "Patch replay", "Restored choice"),
              ("Separate override", "Dark", "Dark", "Yes"), ("Source flag", "Light", "Light", "No")),
        disclosure("Separate override &middot; model patch", '{"target":"synthetic settings row","storage":"resolvedAndOverride"}'),
        disclosure("Source flag &middot; model patch", '{"target":"synthetic settings row","storage":"resolvedAndSource"}'),
        disclosure("Replay evidence", '{"outcome":"completed","consistent":true}'), footer()) + dialog(
        heading("Inconclusive", REHEARSE),
        '<div class="fx-text">A candidate failed the baseline or the two local replays disagreed.</div>',
        "Enforce the new default, restart and remove the lock.",
        table(("Design", "Typed replay", "Patch replay", "Restored choice"),
              ("Separate override", "Dark", "Light", "Unknown"), ("Source flag", "Excluded", "Excluded", "Unknown")),
        disclosure("Separate override &middot; model patch", '{"target":"synthetic settings row","storage":"resolvedAndOverride"}'),
        disclosure("Source flag &middot; model patch", '{"outcome":"inconclusive"}'),
        disclosure("Replay evidence", '{"outcome":"inconclusive","consistent":false}'), footer())
    yield "combine", "Select and combine behaviors", "Compare the original two models with the combined candidate. The patch stays in the simulation.", requirements() + combinations(False)
    yield "conflict", "Incompatible requirements", "The offline example shows the conflicting requirements. Revising returns focus to the first selection. A custom rule is recorded without replay.", combinations(True)
    yield "stress", "Offline restart boundary", "Repeat each observation from fresh saved state. The first missed update exposes the stale value.", dialog(
        heading(COMPLETE, STRESS), '<div class="fx-text">Two fresh trials returned the same stale value after restart.</div>',
        "A restarted offline client immediately sees a changed organization default.",
        table(("Missed updates", "First restart", "Second restart", "Expected"),
              ("0", "Light", "Light", "Light"), ("1", "Dark", "Dark", "Light")),
        "First failure after 1 missed update.",
        '<ol class="fx-list"><li>Reset local data</li><li>Disconnect before the update</li><li>Change the policy</li><li>Restart from cache</li><li>Read the setting</li></ol>',
        disclosure("Replay evidence", '{"testedRange":[0,1],"firstFailure":1,"classification":"reproduced"}'), footer())
    yield "review", "Independent review on bot results", (
        "A completed task may still need review. These separate examples show a required review, requested changes, "
        "approval, an unavailable reviewer, failed verification and missing review evidence. Expand Original summary to inspect the reviewer reply."
    ), reviews()
    yield "narrow", "Narrow decision and replay", "Two 390 px viewport examples. The dialog body scrolls vertically and each comparison remains within its panel.", (
        paradox("narrow", narrow=True) + paradox("narrow-recorded", recorded=True, narrow=True))


def insert(source, name, anchor, block):
    start, end = (f"/* Futures {name} {edge} */" if name == "style" else
                  f"<!-- Futures {name} {edge} -->" for edge in ("begin", "end"))
    if source.count(start) != source.count(end) or source.count(start) > 1:
        raise ValueError(f"Unexpected {name} markers")
    if start in source:
        left, old = source.split(start)
        _, right = old.split(end)
        return left + start + block + end + right
    if source.count(anchor) != 1:
        raise ValueError(f"Expected one anchor for {name}")
    return source.replace(anchor, start + block + end + anchor, 1)


def generate(source):
    entries, sections = [], []
    for suffix, name, description, content in frames():
        sid = PREFIX + suffix
        title = "Crew Futures &middot; " + escape(name)
        entries.append(f'<a href="#{sid}">{title}</a>')
        sections.append(f'<section id="{sid}"><h2>{title} <span class="sbb-label">Planned</span></h2>'
                        f'<p>Pass 610 &middot; {escape(description)}</p><div class="stage"><div class="app ftr">{content}</div></div></section>')
    updated = insert(source, "style", '</style>\n<svg width=', CSS)
    updated = insert(updated, "navigation", '<a href="#crew-project-setup">', "".join(entries))
    updated = insert(updated, "frames", '<section id="crew-project-setup">', "".join(sections))
    if len(updated.encode()) > 16_600_000:
        raise ValueError("Engineer Designs exceeds the artifact size budget")
    for suffix, *_ in frames():
        for attr in [f'id="{PREFIX}{suffix}"', f'href="#{PREFIX}{suffix}"']:
            if updated.count(attr) != 1:
                raise ValueError(f"Expected exactly one {attr}")
    return updated


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    options = parser.parse_args()
    current = PAGE.read_text(encoding="utf-8")
    candidate = generate(current)
    if not options.dry_run and current != candidate:
        PAGE.write_text(candidate, encoding="utf-8")
    print(f"Futures: {len(list(frames()))} frames, {len(candidate.encode())} bytes, changed={candidate != current}")
