#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 549: reconcile 5 Page 1 frames in artifacts/engineer-designs.html
(device-agent-panel-waiting-several, engine-new-opencode-serve-stopped,
engine-new-opencode-serve, enginehost-thread-send-disabled,
enginehost-thread-send-disabled-narrow) with shipped app PR #2986
(merge d5fa223a53802f1d463ff743f08d84f11e8f2487, Pass 515).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 549 (app #2986, merge d5fa223a5)."

OLD_SBB_PLANNED = '<span class="sbb-label">Planned</span>'
NEW_SBB_BETA = '<span class="sbb-label">Beta</span>'

SPECS = {
    "device-agent-panel-waiting-several": {
        "old_h2": "<h2>Device: several requests in the Devices panel<span class=\"sbb-label\">Planned</span></h2>",
        "new_h2": "<h2>Device: several requests in the Devices panel<span class=\"sbb-label\">Beta</span></h2>",
        "old_p": (
            "<p>Waits on an app PR (the service’s GET /api/devices/agent-access carries one request, "
            "the newest, so the Devices tab count is at most 1 until a service change; the stacked cards "
            "and the count “2” are not built): Step 1 of #2753 built the card for that one request in "
            "the Devices panel (app #2837, merge 2eb22d81f); the thread header status, Device chip and "
            "sidebar dot stay Planned (step 2). Two requests wait: the cards stack at the top of the "
            "Devices panel, oldest first, and the Devices tab shows the count “2”. The thread beside it "
            "(muted) shows the same two cards in the same order; each card resolves its own request in "
            "both places. Drawn from device-agent-permission (same stage: thread beside the built Devices "
            "panel; same card, same words: Deny, Allow once, Allow for this thread). Sample data: the "
            "device, the agent and the thread text are examples. Not asserted: the second request’s "
            "device (iPad Pro) is a sample. Designer spec (Pass 515): Devices tab counter pill uses the "
            "18 px / 11 px 600-weight warning-tinted badge (--accent-amber fill/ink) matching sibling "
            "panel request counters, and the &ldquo;Same request · mirrored in thread&rdquo; 11 px "
            "muted sub-line sits directly under the card title. Pass 456 (the agent-device request card "
            "also sits in the Devices panel; H27 step 1, app issue #2753). Pass 457 (app origin/main "
            "2eb22d81f; waits on a service change).</p>"
        ),
        "new_p": (
            "<p>Beta (app #2986, merge d5fa223a5, Pass 515; #2753): the service’s "
            "GET /api/devices/agent-access returns AgentAccessState.requests as an oldest-first queue "
            "(while keeping request as the newest item for legacy callers; crates/orbyn-contracts/src/devices.rs, "
            "crates/orbyn-core/src/devices/agent_requests.rs, pending_device_requests in "
            "crates/orbyn-core/src/store/approvals.rs, web/src/generated/AgentAccessState.ts). Two or "
            "more waiting requests stack at the top of the Devices panel oldest-first via pendingRequests "
            "in web/src/features/devices/agent/AgentRequests.tsx, each answered individually by request id "
            "(keeping the remaining cards until all are answered), with the 11 px muted sub-line "
            "“Same request · mirrored in thread” (.ag-mirror in AgentDevice.tsx and agent.css) directly "
            "under each panel card’s title and omitted in the thread. The Devices tab counter pill "
            "(.ctx-count in web/src/styles/panelStrip.css: 18 px warning-tinted amber pill, 11 px "
            "600-weight, driven by useAgentWaiting) shows the waiting count and decrements as each "
            "request is answered until clearing. The thread header status, Device chip, and sidebar dot "
            "stay Planned (step 2 of #2753). Verified in Rust "
            "(agent_access_state_serializes_waiting_requests_and_defaults_missing_requests, "
            "agent_access_state_lists_pending_requests_oldest_first_and_keeps_request_newest, "
            "multiple_pending_device_requests_return_oldest_first_and_answer_individually in "
            "crates/orbynd/tests/agent_device.rs) and jsdom "
            "(web/src/features/devices/DevicesToolsPreview.test.tsx: ‘stacks multiple mirrored waiting "
            "requests oldest-first in device-agent-panel-waiting-several and resolves one at a time’; "
            "web/src/features/devices/agent/AgentRequests.test.tsx: ‘stacks multiple waiting requests "
            "oldest-first with the mirrored sub-line, and answering one keeps the rest’, ‘counts "
            "multiple waiting requests on the tab and decrements as each is answered’; "
            "web/src/features/panels/PanelHost.devices.test.tsx: ‘shows the waiting count for several "
            "pending requests on the Devices tab and drops it as each is answered’). Sample data: the "
            "device, the agent and the thread text are examples; the second request’s device (iPad Pro) "
            "is a sample. Pass 456 (the agent-device request card also sits in the Devices panel; H27 "
            "step 1, app issue #2753). Pass 457 (app origin/main 2eb22d81f). "
            f"{PIN}</p>"
        ),
        "stage_reps": [
            (
                '<span aria-hidden="true" style="position:absolute;top:1px;right:1px;min-width:14px;'
                'height:14px;padding:0 3px;box-sizing:border-box;border-radius:7px;'
                'background:var(--amber-text);color:var(--main);font-size:10px;font-weight:600;'
                'line-height:14px;text-align:center">2</span>',
                '<span aria-hidden="true" style="position:absolute;top:-2px;right:-2px;min-width:18px;'
                'height:18px;padding:0 5px;box-sizing:border-box;border:1px solid var(--amber-line);'
                'border-radius:999px;background:linear-gradient(var(--amber-bg),var(--amber-bg)),var(--main);'
                'color:var(--amber-text);font-size:11px;font-weight:600;line-height:16px;'
                'text-align:center">2</span>',
            ),
            (
                '<div class="ask" role="group" aria-label="Agent device request" '
                'style="flex-direction:column;align-items:stretch;gap:10px;min-width:0">'
                '<div style="display:flex;flex-direction:column;gap:3px">'
                '<span class="lab"><span class="dot amber"></span>Needs you</span>'
                '<span class="q">Let <b>Claude Code</b> use the <b>iPhone 16</b> simulator?</span>'
                '<span class="why">It can open the device, tap, type and take screenshots. '
                'It cannot install apps without asking again.</span></div>',
                '<div class="ask" role="group" aria-label="Agent device request" '
                'style="flex-direction:column;align-items:stretch;gap:10px;min-width:0">'
                '<div style="display:flex;flex-direction:column;gap:3px">'
                '<span class="lab"><span class="dot amber"></span>Needs you</span>'
                '<span class="q">Let <b>Claude Code</b> use the <b>iPhone 16</b> simulator?</span>'
                '<span class="t3" style="font-size:11px;line-height:1.4">Same request · mirrored in thread</span>'
                '<span class="why">It can open the device, tap, type and take screenshots. '
                'It cannot install apps without asking again.</span></div>',
            ),
            (
                '<div class="ask" role="group" aria-label="Agent device request" '
                'style="flex-direction:column;align-items:stretch;gap:10px;min-width:0">'
                '<div style="display:flex;flex-direction:column;gap:3px">'
                '<span class="lab"><span class="dot amber"></span>Needs you</span>'
                '<span class="q">Let <b>Claude Code</b> use the <b>iPad Pro 11-inch</b> simulator?</span>'
                '<span class="why">It can open the device, tap, type and take screenshots. '
                'It cannot install apps without asking again.</span></div>',
                '<div class="ask" role="group" aria-label="Agent device request" '
                'style="flex-direction:column;align-items:stretch;gap:10px;min-width:0">'
                '<div style="display:flex;flex-direction:column;gap:3px">'
                '<span class="lab"><span class="dot amber"></span>Needs you</span>'
                '<span class="q">Let <b>Claude Code</b> use the <b>iPad Pro 11-inch</b> simulator?</span>'
                '<span class="t3" style="font-size:11px;line-height:1.4">Same request · mirrored in thread</span>'
                '<span class="why">It can open the device, tap, type and take screenshots. '
                'It cannot install apps without asking again.</span></div>',
            ),
        ],
    },
    "engine-new-opencode-serve-stopped": {
        "old_h2": "<h2>Settings · Providers: OpenCode serve, stopped (Planned)</h2>",
        "new_h2": '<h2>Settings · Providers: OpenCode serve, stopped<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: Planned. The managed server is not running: Orbyn starts it when a "
            "thread needs it, and Start does it now. The address and the password are never shown. "
            "Attaching to a server you run yourself is not supported yet (Planned). Designer ruling "
            "(Pass 515): button reads &ldquo;Start&rdquo; while stopped, reserving &ldquo;Restart&rdquo; "
            "strictly for a running or faulted instance in engine-new-opencode-serve. Pass 352 (app "
            "origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Beta (app #2986, merge d5fa223a5, Pass 515): "
            "web/src/features/settings/providers/ProviderDetail.tsx, "
            "web/src/features/settings/engineHost/HostGroup.tsx, HostCard.tsx, and HostParts.tsx "
            "(hostActionLabel) route opencode and opencode_serve (including named instances via family "
            "resolution) to offer Start when stopped or not_started and Restart when running, crashed, "
            "cant_start, or restarting, posting to /api/engine-host/{id}/restart (/restart). The "
            "managed server is not running: Orbyn starts it when a thread needs it, and Start does it "
            "now. The address and the password are never shown. Attaching to a server you run yourself "
            "(Use a server you run) remains Planned. Verified in jsdom "
            "(web/src/features/settings/engineHost/EngineHostProviders.test.tsx: ‘resolves a named "
            "engine instance to its family host card and banner, and lets stopped OpenCode serve Start’; "
            "web/src/features/settings/engineHost/EngineHostSurfaces.test.tsx: "
            "‘engine-new-opencode-serve-stopped: OpenCode serve offers Start when stopped or not "
            "started, Restart when running or failed, and posts to /restart’). Pass 352 (app origin/main "
            f"e306c7492). {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "engine-new-opencode-serve": {
        "old_h2": "<h2>Settings · Providers: OpenCode serve, running (Planned)</h2>",
        "new_h2": "<h2>Settings · Providers: OpenCode serve, running (Planned)</h2>",
        "old_p": (
            "<p>Not for the beta: Planned. OpenCode serve is a server mode of OpenCode, not a second "
            "engine to install: it needs the OpenCode program and shares its models and sign-in. Orbyn "
            "starts and owns the server itself, on a random local port with a password it generates and "
            "does not show, so the row says Managed by Orbyn and offers Restart: there is no address, "
            "no password and no Stop. Attaching to a server you run yourself is not supported yet and "
            "is a Planned row. Not verified on a real install. Pass 352 (app origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Planned for attaching to an already-running external server (Use a server you run); "
            "managed OpenCode serve Start (when stopped or not started) and Restart (when running or "
            "failed) on POST /api/engine-host/{id}/restart (POST /restart) shipped Beta in "
            "orbyn-engineering#2986 (merge d5fa223a5, Pass 515; ProviderDetail.tsx, HostGroup.tsx, "
            "HostCard.tsx, HostParts.tsx; verified in EngineHostProviders.test.tsx and "
            "EngineHostSurfaces.test.tsx). OpenCode serve is a server mode of OpenCode, not a second "
            "engine to install: it needs the OpenCode program and shares its models and sign-in. Orbyn "
            "starts and owns the server itself, on a random local port with a password it generates and "
            "does not show, so the row says Managed by Orbyn and offers Restart: there is no address, "
            "no password and no Stop. Not verified on a real install. Pass 352 (app origin/main "
            f"e306c7492). {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "enginehost-thread-send-disabled": {
        "old_h2": "<h2>Thread: sending while the engine host is unavailable, no driver (Planned)</h2>",
        "new_h2": '<h2>Thread: sending while the engine host is unavailable, no driver<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: Planned. The family is unavailable and the engine has no Rust driver, "
            "so there is nothing to fall back to: Send is off and the red line above the composer says "
            "why. It carries Restart engine host, which starts the host by hand (same "
            "POST /api/engine-host/{family}/restart endpoint as Try again on the Providers row; "
            "Designer ruling, Pass 515: keep &ldquo;Try again&rdquo; on the Providers status row and "
            "&ldquo;Restart engine host&rdquo; in the thread composer banner so the recovery target is "
            "explicit outside Settings). The message the person typed stays in the box. Pass 352 (app "
            "origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Beta (app #2986, merge d5fa223a5, Pass 515): web/src/features/enginehost/HostUi.tsx "
            "(EngineComposerHostLine) and web/src/features/settings/engineHost/HostParts.tsx "
            "(TryAgain / TryAgainButton) keep “Try again” on the Providers status row and "
            "“Restart engine host” on the thread composer banner, both posting to "
            "POST /api/engine-host/{family}/restart (/restart) so the recovery target is explicit "
            "outside Settings. When the family is unavailable and the engine has no fallback driver, "
            "Send is disabled and the message the person typed stays in the box. Verified in jsdom "
            "(web/src/features/thread/composer/ComposerHost.test.tsx: "
            "‘enginehost-thread-send-disabled: keeps Restart engine host on the thread composer banner "
            "and posts to /restart’ and ‘with a wrapped driver, Send is still off, the message stays "
            "and the line offers Restart engine host’). Pass 352 (app origin/main e306c7492). "
            f"{PIN}</p>"
        ),
        "stage_reps": [],
    },
    "enginehost-thread-send-disabled-narrow": {
        "old_h2": "<h2>Thread: sending while the engine host is unavailable, no driver in a narrow window (Planned)</h2>",
        "new_h2": "<h2>Thread: sending while the engine host is unavailable, no driver in a narrow window (Planned)</h2>",
        "old_p": (
            "<p>Not for the beta: Planned. The same state in an 800 px window: the reason wraps to four "
            "lines and Restart engine host stays at its right; Send is dimmed and not pressable. "
            "Pass 352 (app origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Not for the beta: Planned (the 800 px narrow viewport layout is not separately tested or "
            "changed in orbyn-engineering#2986, merge d5fa223a5; the desktop frame "
            "enginehost-thread-send-disabled shipped Beta in #2986, Pass 515, ComposerHost.test.tsx: "
            "‘enginehost-thread-send-disabled: keeps Restart engine host on the thread composer banner "
            "and posts to /restart’). The same state in an 800 px window: the reason wraps to four "
            "lines and Restart engine host stays at its right; Send is dimmed and not pressable. "
            f"Pass 352 (app origin/main e306c7492). {PIN}</p>"
        ),
        "stage_reps": [],
    },
}

TARGET_IDS = list(SPECS.keys())


class Bal(HTMLParser):
    V = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
    return s.replace(a, b)


def sec(t, i):
    open_re = re.compile(r'<section\b[^>]*\bid="%s"[^>]*>' % re.escape(i))
    matches = list(open_re.finditer(t))
    assert len(matches) == 1, (i, len(matches))
    start = matches[0].start()
    depth = 0
    end = -1
    for tag in re.finditer(r"<(/?)section\b[^>]*>", t[start:]):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            end = start + tag.end()
            break
    assert end > start, (i, "unclosed section")
    return t[start:end]


def edit_doc(t, i, spec):
    old_h2 = spec["old_h2"]
    new_h2 = spec["new_h2"]
    old_p = spec["old_p"]
    new_p = spec["new_p"]
    stage_reps = spec["stage_reps"]

    assert new_p.startswith("<p>") and new_p.endswith("</p>"), i
    inner = new_p[3:-4]
    assert "<" not in inner and ">" not in inner, (i, "raw angle bracket in prose")
    assert "&amp;lt;" not in inner and "&amp;gt;" not in inner and "&amp;amp;" not in inner, (
        i,
        "double-escaped entity",
    )

    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert h2_before == old_h2, (i, "unexpected h2_before", h2_before)
    stage_before = o.split('<div class="stage">', 1)[1]

    s = o
    if old_h2 != new_h2:
        s = rep(s, old_h2, new_h2)
    s = rep(s, old_p, new_p)
    for a, b in stage_reps:
        s = rep(s, a, b)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == new_h2, (i, "unexpected h2_after", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    if not stage_reps:
        assert stage_before == stage_after, (i, "stage changed unexpectedly")
    else:
        assert stage_before != stage_after, (i, "stage should have changed")
    assert PIN in s, (i, "missing PIN")
    assert bal(s) == 0, (i, "section tag imbalance", bal(s))
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 549: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        t1 = edit_doc(t1, sec_id, SPECS[sec_id])

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))
    assert "&amp;lt;" not in t1 and "&amp;gt;" not in t1 and "&amp;amp;" not in t1, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t1)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert len(ids) == 1761 and len(all_ids) == 1761, (len(ids), len(all_ids))
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 549 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
