#!/usr/bin/env python3
"""Pass 614. Register Next-Gen Harness Crew Surfaces in Engineer Designs.

Run from any directory. Replace only this pass's three marked ranges so
later changes to other frames, grouping and styling remain independent.
"""
import argparse
from html import escape
from pathlib import Path

PAGE = Path(__file__).resolve().parents[1] / "artifacts" / "engineer-designs.html"

CSS = """
.app.ng{display:flex;align-items:flex-start;justify-content:center;gap:20px;flex-wrap:wrap;width:100%;height:auto;padding:28px 16px;min-height:460px;background:var(--bg);font-size:13px;line-height:1.5;color:var(--t2)}
.ng .ng-shell{width:min(100%,820px);min-width:0;display:flex;flex-direction:column;gap:14px;padding:18px 20px;background:var(--main);border-radius:16px;border:1px solid var(--line2);box-shadow:0 8px 24px var(--line);overflow-wrap:anywhere}
.ng .ng-narrow{width:min(100%,390px);min-width:0;display:flex;flex-direction:column;gap:12px;padding:16px 14px;background:var(--main);border-radius:16px;border:1px solid var(--line2);box-shadow:0 8px 24px var(--line);overflow-wrap:anywhere}
.ng .ng-tabs{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;padding-bottom:10px;border-bottom:1px solid var(--line)}
.ng .ng-tablist{display:inline-flex;align-items:center;gap:2px;padding:3px;border-radius:10px;background:var(--raise);border:1px solid var(--line)}
.ng .ng-tab{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:7px;font-size:12.5px;font-weight:500;color:var(--t3);background:transparent;border:0;cursor:pointer}
.ng .ng-tab[aria-selected="true"]{background:var(--main);color:var(--t1);box-shadow:0 1px 2px var(--line)}
.ng .ng-tab-cnt{font-size:11px;padding:0 5px;border-radius:99px;background:var(--sel);color:var(--t2)}
.ng .ng-tab-cnt.amber{background:var(--amber-bg);color:var(--amber-text)}
.ng .ng-scope{font-size:11.5px;color:var(--t3)}
.ng .ng-line{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
.ng .ng-row{display:flex;align-items:center;flex-wrap:wrap;gap:6px}
.ng .ng-stack{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
.ng .ng-card{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;padding:14px 16px;border-radius:12px;background:var(--raise);border:1px solid var(--line2);min-width:0}
.ng .ng-card.amber{background:var(--amber-bg);border-color:var(--amber-line)}
.ng .ng-card.red{background:var(--red-bg);border-color:var(--red)}
.ng .ng-card.surface{background:var(--main);border-color:var(--line2)}
.ng .ng-title{font-size:15px;font-weight:500;color:var(--t1)}
.ng .ng-lead{font-size:13.5px;font-weight:500;color:var(--t1)}
.ng .ng-body{font-size:13px;color:var(--t2)}
.ng .ng-muted{font-size:12px;color:var(--t3)}
.ng .ng-tags{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ng .ng-tag{display:inline-flex;align-items:center;gap:5px;border-radius:99px;padding:2px 8px;font-size:11.5px;font-weight:500;background:var(--sel);color:var(--t1);border:1px solid var(--line2)}
.ng .ng-tag.muted{background:var(--raise);color:var(--t3);border-color:var(--line)}
.ng .ng-tag.amber{background:var(--amber-bg);color:var(--amber-text);border-color:var(--amber-line)}
.ng .ng-tag.red{background:var(--red-bg);color:var(--red);border-color:var(--red)}
.ng .ng-tag .ic{width:12px;height:12px}
.ng .ng-btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:32px;padding:5px 12px;border-radius:9px;font-family:inherit;font-size:12.5px;font-weight:500;color:var(--t1);background:var(--main);border:1px solid var(--line2);cursor:pointer}
.ng .ng-btn.primary{background:var(--btn);color:var(--btnt);border-color:var(--btn)}
.ng .ng-btn.danger{color:var(--red);background:var(--red-bg);border-color:var(--red)}
.ng .ng-btn.quiet{background:transparent;border-color:transparent;color:var(--t2)}
.ng .ng-btn:disabled{opacity:.5;cursor:not-allowed}
.ng :is(button,input,summary,[tabindex]):focus-visible{outline:2px solid var(--t1);outline-offset:2px}
.ng .ng-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.ng .ng-narrow .ng-actions{flex-direction:column;align-items:stretch}
.ng .ng-narrow .ng-actions .ng-btn{width:100%}
.ng .ng-grid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.ng .ng-narrow .ng-grid2{grid-template-columns:minmax(0,1fr)}
.ng .ng-opt{display:grid;gap:4px;padding:10px 12px;border-radius:10px;border:1px solid var(--line2);background:var(--main);cursor:pointer;min-width:0}
.ng .ng-opt.selected{border-color:var(--t1);background:var(--raise)}
.ng .ng-opt-head{display:flex;align-items:center;gap:8px;font-weight:500;color:var(--t1);font-size:13px}
.ng .ng-opt-head input{margin:0;accent-color:var(--btn)}
.ng .ng-list{display:grid;grid-template-columns:minmax(0,1fr);gap:6px;margin:0;padding:0;list-style:none}
.ng .ng-item{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;padding:9px 11px;border-radius:10px;background:var(--main);border:1px solid var(--line)}
.ng .ng-strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.ng .ng-narrow .ng-strip{grid-template-columns:minmax(0,1fr)}
.ng .ng-ws{display:grid;gap:4px;padding:10px 11px;border-radius:10px;background:var(--main);border:1px solid var(--line2);min-width:0}
.ng .ng-table-wrap{border:1px solid var(--line2);border-radius:10px;overflow:hidden;background:var(--main)}
.ng table{width:100%;table-layout:fixed;border-collapse:collapse;font-size:12.5px;color:var(--t1);margin:0}
.ng th,.ng td{padding:8px 10px;text-align:left;vertical-align:top;white-space:normal;overflow-wrap:anywhere}
.ng thead{background:var(--raise);color:var(--t2)}
.ng th{font-weight:500}
.ng tbody tr{border-top:1px solid var(--line)}
.ng .ng-narrow th,.ng .ng-narrow td{padding:6px 6px;font-size:11.5px}
.ng .ng-mono{font-family:var(--mono);font-size:11.5px;color:var(--t2)}
.ng .ng-amber-txt{color:var(--amber-text);font-weight:500}
.ng .ng-red-txt{color:var(--red);font-weight:500}
.ng .ng-bucket{display:grid;gap:4px;padding:10px 12px;border-radius:10px;background:var(--main);border:1px solid var(--line)}
.ng .ng-toggle-row{display:inline-flex;align-items:center;gap:8px;padding:4px 10px;border-radius:9px;background:var(--main);border:1px solid var(--line2);font-size:12.5px;font-weight:500;color:var(--t1);cursor:pointer}
.ng .ng-toggle-row input{margin:0;accent-color:var(--btn)}
@media(prefers-reduced-motion:reduce){.ng *{transition:none!important;animation:none!important}}
@media(max-width:560px){.app.ng{padding:14px 6px}.ng .ng-shell,.ng .ng-narrow{padding:14px 12px}}
"""


def icon(name, cls="sm"):
    return f'<svg class="ic {cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def tag(label, tone="", ico=""):
    cls = f"ng-tag {tone}".strip()
    prefix = icon(ico, "sm") if ico else ""
    return f'<span class="{cls}">{prefix}{label}</span>'


def btn(label, kind="", disabled=False):
    cls = f"ng-btn {kind}".strip()
    return f'<button type="button" class="{cls}"{" disabled" if disabled else ""}>{label}</button>'


def crew_tabs(active="Activity", activity_count=2, inbox_count=1, scope="orbyn-engineering · 1440 px"):
    def tab_html(name, count=None, amber=False):
        sel = "true" if name == active else "false"
        badge = ""
        if count is not None:
            bcls = "ng-tab-cnt amber" if amber else "ng-tab-cnt"
            badge = f'<span class="{bcls}">{count}</span>'
        return f'<button type="button" class="ng-tab" role="tab" aria-selected="{sel}">{name}{badge}</button>'

    return (
        '<div class="ng-tabs">'
        '<div class="ng-tablist" role="tablist" aria-label="Crew home">'
        f'{tab_html("Team")}'
        f'{tab_html("Activity", activity_count)}'
        f'{tab_html("Inbox", inbox_count, amber=True)}'
        '</div>'
        f'<span class="ng-scope">{scope}</span>'
        '</div>'
    )


def frame_continuity_fallback():
    def body(narrow=False, key="wide"):
        scope = "390 px · Narrow" if narrow else "orbyn-engineering · 1440 px"
        return (
            crew_tabs("Inbox", 2, 1, scope)
            + '<div class="ng-card amber" role="status" aria-label="Continuity pause">'
            + '<div class="ng-line">'
            + f'<span class="ng-title">{icon("pause")} Continuity paused &middot; PauseForOwner</span>'
            + '<div class="ng-tags">'
            + tag("Persisted hold reset", "amber", "refresh")
            + tag("After external action", "muted", "shield")
            + '</div></div>'
            + '<div class="ng-body">Provider quota reached after pushing <code>feat/invoice-export</code>. '
            + 'Crew paused at checkpoint <span class="ng-mono">ckpt-4f91a2</span> instead of silently swapping models. '
            + 'One stale hold was cleared on restart.</div>'
            + '<div class="ng-actions">'
            + btn("Resume", "primary")
            + btn("Abandon", "danger")
            + btn("Inspect checkpoint", "")
            + '</div></div>'
            + '<div class="ng-card surface">'
            + '<div class="ng-line">'
            + '<strong class="ng-lead">Authorized fallback policy</strong>'
            + tag("Default: Strict (NoSilentModelSwap)", "", "lock")
            + '</div>'
            + '<div class="ng-grid2">'
            + f'<label class="ng-opt selected"><span class="ng-opt-head"><input type="radio" name="ng-fb-{key}" checked>Strict (NoSilentModelSwap)</span>'
            + '<span class="ng-muted">Default. Never swap models silently; pause and ask the owner.</span></label>'
            + f'<label class="ng-opt"><span class="ng-opt-head"><input type="radio" name="ng-fb-{key}">Authorized fallback</span>'
            + '<span class="ng-muted">Opt-in ordered targets before external actions. Still enforces PauseForOwner after external side effects.</span></label>'
            + '</div>'
            + '<ul class="ng-list">'
            + '<li class="ng-item"><span><strong>1. Primary</strong> &middot; <span class="ng-mono">claude-sonnet-4</span></span>'
            + tag("Quota exhausted", "red", "alert") + '</li>'
            + '<li class="ng-item"><span><strong>2. Fallback target</strong> &middot; <span class="ng-mono">gpt-5-codex</span></span>'
            + tag("Opt-in only", "muted") + '</li>'
            + '<li class="ng-item"><span><strong>3. Post-external action</strong> &middot; <span class="ng-mono">PauseForOwner</span></span>'
            + tag("Always pauses", "amber", "pause") + '</li>'
            + '</ul></div>'
        )

    return (
        f'<div class="ng-shell">{body(False, "wide")}</div>'
        f'<div class="ng-narrow">{body(True, "narrow")}</div>'
    )


def frame_workspaces_takeover():
    def body(narrow=False):
        scope = "390 px · Narrow" if narrow else "orbyn-engineering · 1440 px"
        grants_table = (
            '<div class="ng-table-wrap"><table><thead><tr>'
            '<th scope="col">Role &amp; workspace</th><th scope="col">Grant</th><th scope="col">Expiry TTL</th><th scope="col">Action</th>'
            '</tr></thead><tbody>'
            '<tr><th scope="row">Reviewer &middot; <span class="ng-mono">wt/invoice-ro</span></th>'
            f'<td>{tag("Read", "", "eye")}</td><td>42m left</td><td>{btn("Revoke", "danger")}</td></tr>'
            '<tr><th scope="row">Builder &middot; <span class="ng-mono">wt/invoice-export</span></th>'
            f'<td>{tag("Write", "", "edit")}</td><td>18m left</td><td>{btn("Revoke", "danger")}</td></tr>'
            '<tr><th scope="row">Previewer &middot; <span class="ng-mono">staging-pr-412</span></th>'
            f'<td>{tag("Deploy preview", "amber", "globe")}</td><td><span class="ng-amber-txt">9m left</span></td><td>{btn("Revoke", "danger")}</td></tr>'
            '</tbody></table></div>'
        )
        return (
            crew_tabs("Activity", 3, 1, scope)
            + '<div class="ng-card surface">'
            + '<div class="ng-line"><strong class="ng-lead">Role-scoped workspaces</strong>'
            + tag("3 isolated grants", "muted", "branch") + '</div>'
            + '<div class="ng-strip">'
            + f'<div class="ng-ws"><strong>Builder</strong><span class="ng-mono">wt/invoice-export</span>{tag("Write · 18m", "")}</div>'
            + f'<div class="ng-ws"><strong>Reviewer</strong><span class="ng-mono">wt/invoice-ro</span>{tag("Read · 42m", "muted")}</div>'
            + f'<div class="ng-ws"><strong>Previewer</strong><span class="ng-mono">staging-pr-412</span>{tag("Deploy preview · 9m", "amber")}</div>'
            + '</div>'
            + grants_table
            + '</div>'
            + '<div class="ng-card surface">'
            + '<div class="ng-line">'
            + f'<strong class="ng-lead">{icon("globe")} Live browser &middot; Epoch 7</strong>'
            + tag("SecretGuard active", "", "shield")
            + '</div>'
            + '<div class="ng-muted">SecretGuard active: session cookies, bearer tokens and .env values are redacted before stream frames render.</div>'
            + '<div class="ng-grid2">'
            + '<div class="ng-card">'
            + '<div class="ng-line"><strong>Agent driving</strong>' + tag("Epoch 7", "muted") + '</div>'
            + '<div class="ng-muted">Previewer running checkout smoke test on staging-pr-412.</div>'
            + f'<div class="ng-actions">{btn("Take control", "primary")}</div>'
            + '</div>'
            + '<div class="ng-card amber">'
            + '<div class="ng-line"><strong>Owner in control</strong>' + tag("Epoch 8 · Paused", "amber", "pause") + '</div>'
            + '<div class="ng-muted">Agent browser actions are epoch-gated while you inspect the form.</div>'
            + f'<div class="ng-actions">{btn("Release control", "")}</div>'
            + '</div>'
            + '</div></div>'
        )

    return (
        f'<div class="ng-shell">{body(False)}</div>'
        f'<div class="ng-narrow">{body(True)}</div>'
    )


def frame_reality_compare():
    def body(narrow=False):
        scope = "390 px · Narrow" if narrow else "orbyn-engineering · 1440 px"
        matrix = (
            '<div class="ng-table-wrap"><table><thead><tr>'
            '<th scope="col">Check / Metric</th><th scope="col">Candidate A · Override col</th><th scope="col">Candidate B · Source flag</th>'
            '</tr></thead><tbody>'
            '<tr><th scope="row">Hard gates</th>'
            f'<td>{tag("Pass · 6/6", "", "check")}</td>'
            f'<td>{tag("Fail · 5/6", "red", "x")}</td></tr>'
            '<tr><th scope="row">p95 latency</th><td>42 ms</td><td>28 ms</td></tr>'
            '<tr><th scope="row">Peak memory</th><td>148 MB</td><td>112 MB</td></tr>'
            '<tr><th scope="row">Migration</th><td>Pass &middot; Reversible</td><td>Pass &middot; Backfill needed</td></tr>'
            '<tr><th scope="row">Offline</th><td>Pass &middot; Keeps choice</td><td><span class="ng-red-txt">Fail &middot; Stale default</span></td></tr>'
            '<tr><th scope="row">Accessibility</th><td>Pass &middot; 0 issues</td><td>Pass &middot; 0 issues</td></tr>'
            '<tr><th scope="row">Security</th><td>Pass &middot; Scoped read</td><td>Pass &middot; Scoped read</td></tr>'
            '</tbody></table></div>'
        )
        return (
            crew_tabs("Activity", 2, 1, scope)
            + '<div class="ng-card amber" role="status" aria-label="Comparison outcome">'
            + '<div class="ng-line">'
            + f'<span class="ng-title">{icon("alert")} No winner &middot; Inconclusive</span>'
            + '<div class="ng-tags">'
            + tag("Base rev a64ec80c", "muted", "git")
            + tag("Fixture sha256:9d4f2c1b", "muted", "lock")
            + '</div></div>'
            + '<div class="ng-body">Both candidates ran against the same base revision and fixture digest. '
            + 'Candidate B failed the offline hard gate; Candidate A adds +14 ms p95 latency and +36 MB memory. '
            + 'Owner decision required.</div></div>'
            + '<div class="ng-card surface">'
            + '<div class="ng-line"><strong class="ng-lead">Parallel Reality Testing &middot; Candidate matrix</strong>'
            + tag("2 candidates", "muted") + '</div>'
            + matrix
            + '<div class="ng-card">'
            + '<strong class="ng-lead">Trade-off summary</strong>'
            + '<div class="ng-body">Candidate A satisfies all 6 hard gates and preserves offline choices at higher latency (+14 ms) and memory (+36 MB). '
            + 'Candidate B is faster and lighter but resets inherited choices after an offline restart.</div>'
            + '</div>'
            + '<div class="ng-actions">'
            + btn("Inspect Candidate A", "")
            + btn("Inspect Candidate B", "")
            + btn("Keep undecided", "quiet")
            + '</div></div>'
        )

    return (
        f'<div class="ng-shell">{body(False)}</div>'
        f'<div class="ng-narrow">{body(True)}</div>'
    )


def frame_return_briefing():
    def body(narrow=False):
        scope = "390 px · Narrow" if narrow else "orbyn-engineering · 1440 px"
        return (
            crew_tabs("Inbox", 2, 2, scope)
            + '<div class="ng-card surface">'
            + '<div class="ng-line">'
            + f'<span class="ng-title">{icon("brief")} Return Briefing</span>'
            + '<div class="ng-tags">'
            + tag("LLM-free · Ledger only", "", "check")
            + tag("Away 2h 14m", "muted", "clock")
            + '</div></div>'
            + '<div class="ng-muted">Deterministic summary compiled directly from verified ledger events. Zero generative text.</div>'
            + '<div class="ng-stack">'
            + '<div class="ng-bucket"><div class="ng-line"><strong>Verified outcomes</strong>' + tag("3 verified", "", "check") + '</div>'
            + '<div class="ng-muted">invoice-export unit suite (48/48) &middot; auth-redirect typecheck &middot; staging-pr-412 smoke</div></div>'
            + '<div class="ng-bucket"><div class="ng-line"><strong>Unresolved blockers</strong>' + tag("1 blocker", "amber", "alert") + '</div>'
            + '<div class="ng-muted">Provider quota exhausted on feat/invoice-export (PauseForOwner)</div></div>'
            + '<div class="ng-bucket"><div class="ng-line"><strong>Challenged decisions</strong>' + tag("1 challenged", "amber", "fork") + '</div>'
            + '<div class="ng-muted">Workspace theme rule v1 challenged by offline restart replay</div></div>'
            + '<div class="ng-bucket"><div class="ng-line"><strong>Paused checkpoints</strong>' + tag("1 paused", "amber", "pause") + '</div>'
            + '<div class="ng-muted">Checkpoint ckpt-4f91a2 waiting for owner Resume or Abandon</div></div>'
            + '<div class="ng-bucket"><div class="ng-line"><strong>Discovered regressions</strong>' + tag("1 regression", "red", "bug") + '</div>'
            + '<div class="ng-muted">Offline cold restart resets explicit theme choice at rev a64ec80c</div></div>'
            + '</div></div>'
            + '<div class="ng-card amber" role="status" aria-label="Conditional routine chain pause">'
            + '<div class="ng-line">'
            + f'<strong class="ng-lead">{icon("pause")} Routine chain paused &middot; Approval needed</strong>'
            + tag("Step 2 of 3", "amber")
            + '</div>'
            + '<div class="ng-body">Conditional guard paused <strong>Deploy staging preview</strong> because Step 1 recorded 1 regression. '
            + 'No further routine steps will run until you approve.</div>'
            + '<div class="ng-actions">'
            + btn("Approve next step", "primary")
            + btn("Keep paused", "")
            + btn("Stop routine", "danger")
            + '</div></div>'
        )

    return (
        f'<div class="ng-shell">{body(False)}</div>'
        f'<div class="ng-narrow">{body(True)}</div>'
    )


def frame_feature_health():
    def body(narrow=False, key="wide"):
        scope = "390 px · Narrow" if narrow else "orbyn-engineering · 1440 px"
        return (
            crew_tabs("Activity", 4, 1, scope)
            + '<div class="ng-card surface">'
            + '<div class="ng-line">'
            + f'<span class="ng-title">{icon("shield")} Continuous Feature Maintenance</span>'
            + f'<label class="ng-toggle-row"><input type="checkbox" name="ng-pause-{key}">Pause watcher</label>'
            + '</div>'
            + '<div class="ng-muted">Reversible pause stops scheduled checks while preserving all bound decisions and recorded evidence.</div>'
            + '<ul class="ng-list">'
            + '<li class="ng-item"><div><strong>Workspace theme persistence</strong>'
            + '<div class="ng-muted">Bound decision: Keep personal choices (v2) &middot; 3/3 checks &middot; rev d41f92b0</div></div>'
            + tag("Verified", "", "check") + '</li>'
            + '<li class="ng-item"><div><strong>Offline restart recovery</strong>'
            + '<div class="ng-muted">Bound decision: Allow offline access (v1) &middot; Schema changed 18m ago</div></div>'
            + '<div class="ng-row">' + tag("At risk", "amber", "alert") + btn("Propose bounded repair", "") + '</div></li>'
            + '<li class="ng-item"><div><strong>Invoice CSV date export</strong>'
            + '<div class="ng-muted">Bound decision: ISO-8601 UTC export (v1) &middot; 1/4 checks failing</div></div>'
            + '<div class="ng-row">' + tag("Invalidated", "red", "x") + btn("Propose bounded repair", "primary") + '</div></li>'
            + '<li class="ng-item"><div><strong>Login redirect next param</strong>'
            + '<div class="ng-muted">Bound decision: Preserve in-app next path (v1) &middot; Restored via pr-418</div></div>'
            + tag("Restored", "", "restore") + '</li>'
            + '</ul></div>'
            + '<div class="ng-card surface">'
            + '<div class="ng-line"><strong class="ng-lead">Bounded repair proposal &middot; Invoice CSV date export</strong>'
            + tag("Max 2 files · Review required", "amber", "wrench") + '</div>'
            + '<div class="ng-body">Touches only <code>export/csv.ts</code> and <code>export/csv.test.ts</code>. '
            + 'No new dependencies. Re-runs bound UTC check before marking Restored.</div>'
            + f'<div class="ng-actions">{btn("Start bounded repair", "primary")}{btn("View bound decision", "")}</div>'
            + '</div>'
            + '<div class="ng-card">'
            + '<div class="ng-line"><strong>Watcher paused &middot; Evidence preserved</strong>'
            + btn("Resume watcher", "") + '</div>'
            + '<div class="ng-muted">4 bound decisions and 14 check records remain intact on this device while paused.</div>'
            + '</div>'
        )

    return (
        f'<div class="ng-shell">{body(False, "wide")}</div>'
        f'<div class="ng-narrow">{body(True, "narrow")}</div>'
    )


def frames():
    yield (
        "crew-continuity-fallback",
        "Continuity pause & authorized fallback",
        "Continuity pause and explicit Authorized fallback policy card inside Crew Activity/Inbox: "
        "Strict (NoSilentModelSwap) default vs opt-in ordered fallback targets, PauseForOwner after external action, "
        "persisted hold reset badge, and Resume / Abandon actions across wide (1440 px) and narrow (390 px) viewports.",
        frame_continuity_fallback(),
    )
    yield (
        "crew-workspaces-takeover",
        "Role-scoped workspaces & live browser takeover",
        "Role-scoped workspace strip, expiring role grants (Read, Write, Deploy preview with expiry TTL and Revoke), "
        "and epoch-gated live browser Take control / Release control bar with SecretGuard active redaction notice "
        "inside Crew Activity across wide and 390 px narrow viewports.",
        frame_workspaces_takeover(),
    )
    yield (
        "crew-reality-compare",
        "Parallel reality testing comparison",
        "Side-by-side Parallel Reality Testing candidate comparison inside Crew Activity with shared base revision, "
        "shared fixture digest, hard-gate pass/fail results, p95 latency, memory, migration/offline/accessibility/security matrix, "
        "trade-off summary, and explicit No winner / Inconclusive state with zero AI-preference badges.",
        frame_reality_compare(),
    )
    yield (
        "crew-return-briefing",
        "Deterministic return briefing",
        "LLM-free Return Briefing card at the top of Crew Activity/Inbox summarizing verified outcomes, unresolved blockers, "
        "challenged decisions, paused checkpoints, discovered regressions, and a conditional routine chain approval pause.",
        frame_return_briefing(),
    )
    yield (
        "crew-feature-health",
        "Continuous feature maintenance",
        "Continuous Feature Maintenance status badges (Verified, At risk, Invalidated, Restored) inside Crew Activity "
        "with bound decisions and checks, bounded repair proposal action, and reversible Pause watcher toggle preserving evidence.",
        frame_feature_health(),
    )


def insert(source, name, anchor, block):
    start, end = (
        f"/* NextGen {name} {edge} */" if name == "style" else f"<!-- NextGen {name} {edge} -->"
        for edge in ("begin", "end")
    )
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
    for sid, name, description, content in frames():
        title = "Crew Next-Gen &middot; " + escape(name)
        entries.append(f'<a href="#{sid}">{title}</a>')
        sections.append(
            f'<section id="{sid}"><h2>{title} <span class="sbb-label">Planned</span></h2>'
            f'<p>Pass 614 &middot; {escape(description)}</p>'
            f'<div class="stage"><div class="app ng">{content}</div></div></section>'
        )
    updated = insert(source, "style", "</style>\n<svg width=", CSS)
    updated = insert(updated, "navigation", '<a href="#crew-project-setup">', "".join(entries))
    updated = insert(updated, "frames", '<section id="crew-project-setup">', "".join(sections))
    if len(updated.encode()) > 16_600_000:
        raise ValueError("Engineer Designs exceeds the artifact size budget")
    for sid, *_ in frames():
        for attr in [f'id="{sid}"', f'href="#{sid}"']:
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
    print(f"NextGen: {len(list(frames()))} frames, {len(candidate.encode())} bytes, changed={candidate != current}")
