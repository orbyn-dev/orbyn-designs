"""Usage and four-reading frames (Pass 618)."""

USAGE_TABS = (("Tokens", "usage-overview"), ("Cost", "usage-cost"), ("Limits", "usage-limits"), ("Account billing", "usage-billing"))


def usage_tabs(active):
    out = ["""<div class="usage-tabs" role="tablist" aria-label="Usage readings">"""]
    for label, target in USAGE_TABS:
        chosen = target == active
        cls = "active" if chosen else ""
        out.append(f"""<a role="tab" aria-selected="{str(chosen).lower()}" href="#{target}" class="{cls}">{label}</a>""")
    out.append("</div>")
    return "".join(out)


def stat(label, value, note):
    return f"""<div class="stat"><small>{label}</small><b>{value}</b><span>{note}</span></div>"""


def tag(text, kind="unknown"):
    return f"""<span class="tag {kind}">{text}</span>"""


def usage_frames(add, panel, link, glyph, face, line, box, controls, chat, icon):
    def page(key, title, note, content, narrow=False, active=None):
        tabs_html = usage_tabs(active or key)
        add("Usage", key, title, note, panel(key, title, tabs_html + content, "usage"), narrow=narrow)

    # ---------------------------------------------------------------- Tokens overview
    overview = (
        """<div class="summary-strip"><span>Scope <b>All projects · all accounts</b></span><span>Window <b>8–14 Dec 2026</b></span><span>Last refresh <b>11:58</b></span><span>Coverage <b>2 of 2 sources</b></span></div>"""
        + """<h3 class="provider-h">Measured tokens</h3>"""
        + """<p class="provider-sub">Measured from provider-reported request-level usage. This is not an estimate and it is never converted into spend.</p>"""
        + """<div class="stat-grid">"""
        + stat("Total tokens", """1,200""", """Measured · 1 request · input + output""")
        + stat("Input", """1,000""", """Uncached 400 · cache read 600""")
        + stat("Output", """200""", """Includes 50 reasoning tokens""")
        + stat("Cache hit", """60%""", """Cache reads ÷ (uncached input + cache reads + cache writes)""")
        + """</div>"""
        + """<table class="data-table"><thead><tr><th scope="col">Layer</th><th scope="col">Tokens</th><th scope="col">Evidence</th></tr></thead><tbody>"""
        + """<tr><td><b>Input total</b></td><td>1,000</td><td>""" + tag("Measured", "measured") + """ provider usage</td></tr>"""
        + """<tr><td><b>Uncached input</b></td><td>400</td><td>""" + tag("Measured", "measured") + """ prompt tokens minus cache hits</td></tr>"""
        + """<tr><td><b>Cache read</b></td><td>600</td><td>""" + tag("Measured", "measured") + """ explicit cache field</td></tr>"""
        + """<tr><td><b>Cache write</b></td><td>Unavailable</td><td>""" + tag("Unavailable", "unavailable") + """ not reported by this provider, not zero</td></tr>"""
        + """<tr><td><b>Output total</b></td><td>200</td><td>""" + tag("Measured", "measured") + """ completion tokens</td></tr>"""
        + """<tr><td><b>Reasoning</b></td><td>50</td><td>Included in output; do not add again</td></tr>"""
        + """<tr><td><b>Total</b></td><td><b>1,200</b></td><td>Input + output. A repeated final frame did not increase the total.</td></tr>"""
        + """</tbody></table>"""
        + """<div class="callout"><b>Unknown is not zero</b><p>Cache write is absent from this provider’s usage, so it reads Unavailable rather than 0. A request with no usage at all stays Unknown. A reported zero charge would be a real measured zero, not missing data.</p></div>"""
        + """<h3 class="provider-h">Session activity</h3>"""
        + """<div class="reading"><div class="reading-main"><b>6 turns · 141 completed steps</b><small>Distinct turns and completed steps, not tool calls or user messages. Context occupancy for the current prompt is separate and appears in the composer meter.</small></div><div class="reading-value">65 tok/s<small>timed output ÷ decode seconds</small></div></div>"""
        + controls(("Open composer context meter", "chat-context-usage", "primary"), ("Session breakdown", "usage-session"), ("Coverage & partial history", "usage-coverage"))
        + """<div class="callout"><b>Four readings stay separate</b><p>Session tokens and estimated cost are here. Limits are quota remaining and reset time. Account billing is the provider’s own statement over its own window. The composer meter is current context occupancy. None is derived from another.</p><div class="controls">""" + link("Cost", "usage-cost") + link("Limits", "usage-limits") + link("Account billing", "usage-billing") + """</div></div>"""
    )
    page("usage-overview", "Usage",
        """Measured tokens from request-level evidence, with cache reads, reasoning and unknown splits shown honestly. Separate from cost, limits, account billing and the composer context meter.""", overview)

    # ---------------------------------------------------------------- Session usage: per agent and per session
    session = (
        """<div class="summary-strip"><span>Session <b>Remember notifications</b> · Atlas / main</span><span>Scope <b>This session</b></span><span>Last refresh <b>11:58</b></span></div>"""
        + """<div class="stat-grid">"""
        + stat("Context occupancy · current", """51%""", """65,536 of 128,000 tokens in the current prompt and conversation. Current, not cumulative.""")
        + stat("Cumulative usage · session", """5,800,000""", """Tokens across every model call in this session, including cache reads and output.""")
        + """</div>"""
        + """<p class="provider-sub">The same session has two readings. Context occupancy is what the next request carries. Cumulative usage is every request so far. Neither is spending and neither predicts a subscription allowance.</p>"""
        + """<table class="data-table"><thead><tr><th scope="col">Agent</th><th scope="col">Session</th><th scope="col">Turns · steps</th><th scope="col">Cumulative tokens</th><th scope="col">Cache hit</th><th scope="col">Speed</th><th scope="col">Context</th></tr></thead><tbody>"""
        + """<tr><td><b>Chief of Staff</b></td><td>Chief thread<small>6 turns</small></td><td>6 · 141</td><td>8,049,685</td><td>85.87%</td><td>~65 tok/s</td><td>34%</td></tr>"""
        + """<tr><td><b>U2 · Builder</b></td><td>Worker attempt 2<small>1 turn</small></td><td>1 · 97</td><td>5,800,000</td><td>80%</td><td>74 tok/s</td><td>51%</td></tr>"""
        + """<tr><td><b>U3 · Reviewer</b></td><td>Worker attempt 1<small>not started</small></td><td>0 · 0</td><td>0</td><td>—</td><td>—</td><td>—</td></tr>"""
        + """<tr><td><b>U4 · Researcher</b></td><td>Worker attempt 1<small>provider reported no usage</small></td><td>Unknown</td><td>Unknown</td><td>Unknown</td><td>Unknown</td><td>Unknown</td></tr>"""
        + """</tbody></table>"""
        + """<div class="callout warn"><b>Do not add these rows</b><p>Chief’s 8,049,685 may already include work counted under U2. Crew totals count each request once by request ID. Where overlap is unspecified it stays Unreconciled and is shown as a note, not a made-up sum. A parent total that explicitly includes a worker’s 300 shows 300 once.</p></div>"""
        + """<div class="callout"><b>Definitions</b><ul class="key-list"><li>Cache hit: cache reads ÷ (uncached input + cache reads + cache writes).</li><li>Speed: timed output tokens ÷ matching decode seconds.</li><li>Turns and steps: distinct turns and completed steps, not tool calls or user messages.</li><li>Context: current occupancy, separate from cumulative usage; an absent reading stays Unknown.</li><li>U4 shows Unknown because the provider reported no usage. U3 shows a measured zero because it has not started. They are different states.</li></ul></div>"""
        + controls(("Open the two-pane session", "crew-direct-empty", "primary"), ("Usage overview", "usage-overview"), ("Cost", "usage-cost"))
        + """<p class="provider-sub">Screenshot snapshot: Chief 6 turns / 141 steps, U2 1 turn / 97 steps. Counters continued after the screenshot; these values are historical, not live.</p>"""
    )
    page("usage-session", "Usage · Session",
        """Per-agent and per-session readings with context occupancy separated from cumulative usage. Unknown and measured zero stay distinct; Crew usage is never double-billed. Session cumulative usage is not the cost of one attempt.""", session)

    # ---------------------------------------------------------------- Cost: estimated, reported and unpriced
    cost = (
        """<div class="summary-strip"><span>Currency <b>USD</b> · other currencies kept separate</span><span>Rate card <b>v2 · effective 1 Dec 2026</b></span><span>Last refresh <b>11:58</b></span></div>"""
        + """<div class="stat-grid">"""
        + stat("Estimated", """$0.0022""", """Rate card applied to measured tokens · 1 request""")
        + stat("Reported", """$0.0020""", """Provider charge replaces the estimate for the same request""")
        + stat("Unpriced", """0""", """Requests with neither a rate nor a reported charge in this window""")
        + stat("Other currencies", """None""", """A second currency would appear in its own card, never converted or combined""")
        + """</div>"""
        + """<table class="data-table"><thead><tr><th scope="col">Request</th><th scope="col">Tokens</th><th scope="col">Reported</th><th scope="col">Estimated</th><th scope="col">Pricing evidence</th></tr></thead><tbody>"""
        + """<tr><td><b>req_01J…A7</b><small>OpenAI-compatible</small></td><td>1,000 in (400 uncached, 600 cache read)<br>200 out (50 reasoning)</td><td><b>$0.0020</b></td><td>$0.0022 <small>superseded for this request</small></td><td>""" + tag("Reported", "reported") + """ provider charge</td></tr>"""
        + """</tbody></table>"""
        + """<div class="rate-card"><b>Rate provenance · rate card v2</b>Uncached input $2 / M · cache read $1 / M · output $4 / M · cache write not charged.<br>Effective 1 Dec 2026 · source: Orbyn built-in rate card · estimate 400 × $2/M + 600 × $1/M + 200 × $4/M = $0.0022.<br>Credits and taxes: not supplied, so Orbyn does not infer them.</div>"""
        + """<div class="callout warn"><b>Unpriced is not zero</b><p>A separate example: one request on atlas-custom-1 has no rate card and no reported charge. Its cost reads Unavailable and counts under Unpriced; it is never shown as $0. A changed price sheet creates a new rate card version and does not rewrite earlier requests.</p></div>"""
        + """<div class="callout"><b>A reported charge replaces an estimate, never adds to it</b><p>The provider’s $0.0020 replaces the $0.0022 estimate for req_01J…A7. A separate organization statement on Account billing is never added to local estimates, and subscription traffic is not charged at API rates.</p></div>"""
        + controls(("Account billing", "usage-billing", "primary"), ("Coverage & partial history", "usage-coverage"), ("Usage overview", "usage-overview"))
        + """<p class="provider-sub">Currencies are preserved separately and shown with their own totals. Where a rate is unknown, the value is Unavailable rather than estimated from another model.</p>"""
    )
    page("usage-cost", "Usage · Cost",
        """Measured tokens and estimated cost are separate readings. Prefer the request-reported charge; otherwise apply a versioned rate card and show provenance. Zero charge is different from missing pricing; currencies stay separate.""", cost)

    # ---------------------------------------------------------------- Limits: subscription and model quota
    def window(name, pct, state, reset, source, tone=""):
        meter_cls = "meter " + tone if tone else "meter"
        pill_cls = {"wait": "wait", "bad": "bad"}.get(tone, "good")
        return (f"""<div class="reading"><div class="reading-main"><b>{name}</b>"""
                f"""<div class="meter-row"><span class="{meter_cls}"><i style="width:{pct}%"></i></span><span><b>{pct}% used</b> · {100 - pct}% remaining</span></div>"""
                f"""<small>Reporting window: {reset} · source: {source} · last refresh 11:58</small></div>"""
                f"""<div class="reading-value"><span class="pill {pill_cls}">{state}</span></div></div>""")
    limits = (
        """<p class="provider-sub">Limits show subscription or model quota remaining and the reset time. They are never derived from token totals and are never converted into spend.</p>"""
        + """<div class="summary-strip"><span>Last refresh <b>11:58</b></span><span>Coverage <b>2 of 2 limit routes answered</b></span><span>Windows vary by provider</span></div>"""
        + window("Claude Code · Personal · 5-hour window", 93, "Near the limit", "rolling 5 hours · resets in 38 min at 15:10", "Claude Code CLI", "wait")
        + window("Claude Code · Personal · Weekly window", 38, "Reported", "resets Mon 9 Nov at 09:00", "Claude Code CLI")
        + window("Codex · Work · Weekly limit", 100, "Limit reached", "resets Mon 09:00", "Codex app server", "bad")
        + """<div class="callout"><b>A passive limit is not a decision</b><p>A near cap is amber because the person may need to change what runs. At 100% the provider reports its own refusal in the conversation; Orbyn does not block the thread. A reset makes next use available again.</p><div class="controls">""" + link("See a limit reached in chat", "crew-quota") + link("Other providers’ limits", "usage-limits-providers") + """</div></div>"""
        + """<div class="callout"><b>Not reported is not zero</b><p>A provider with no supported route says Not reported and why. Zero would imply a known allowance. A limit appears only when the provider’s own CLI or session protocol reports it.</p></div>"""
        + controls(("Refresh limits", "usage-loading"), ("Other providers’ limits", "usage-limits-providers", "primary"), ("Usage overview", "usage-overview"))
    )
    page("usage-limits", "Usage · Limits",
        """Subscription and model quota windows with remaining amount, reset time, reporting window and source. Reuse the existing limits row pattern; never derive limits from token totals, never convert them into spend, and never show zero for a route that did not report.""", limits, active="usage-limits")

    # ---------------------------------------------------------------- Other providers and absent routes
    providers_limits = (
        """<p class="provider-sub">Each provider reports a limit only through its own CLI or session protocol. Units such as requests or credits stay in their own units. A provider with no route says Not reported and why.</p>"""
        + """<div class="summary-strip"><span>Last refresh <b>11:58</b></span><span>Coverage <b>2 of 5 providers answered</b></span><span>Unavailable routes are explicit</span></div>"""
        + """<div class="reading"><div class="reading-main"><b>OpenCode · Work · Monthly allowance</b><div class="meter-row"><span class="meter"><i style="width:24%"></i></span><span><b>24% used</b> · 76% remaining</span></div><small>Reporting window: calendar month · resets 1 Jan at 09:00 · source: OpenCode · last refresh 11:58</small></div><div class="reading-value">""" + tag("Reported", "reported") + """</div></div>"""
        + """<div class="reading"><div class="reading-main"><b>Antigravity · Personal</b><small>Sign in required. Quota and reset times appear only where the provider reports them; the model quota is separate from token metadata.</small></div><div class="reading-value">""" + tag("Unavailable", "unavailable") + """<small>Sign in</small></div></div>"""
        + """<div class="reading"><div class="reading-main"><b>Pi · example compatible endpoint</b><small>No subscription limit. Billed per request by the endpoint; see Cost. A per-model limit appears only if the provider reports one.</small></div><div class="reading-value">""" + tag("Not reported", "unavailable") + """</div></div>"""
        + """<div class="reading"><div class="reading-main"><b>DeepSeek API · direct</b><small>No subscription window on API keys. API traffic is billed per request; see Cost and Account billing.</small></div><div class="reading-value">""" + tag("Not reported", "unavailable") + """</div></div>"""
        + """<div class="reading"><div class="reading-main"><b>Custom adapter · acme-agent</b><small>This adapter declares no limit source. Billing mode is unknown, so no window, allowance or reset time is claimed.</small></div><div class="reading-value">""" + tag("Unknown", "unknown") + """</div></div>"""
        + controls(("Sign in to Antigravity", "provider-antigravity", "primary"), ("OpenCode connections", "provider-opencode"), ("Limits overview", "usage-limits"))
        + """<div class="callout"><b>Provider-specific units</b><p>Requests, credits and tokens are not interchangeable. Antigravity quota is not converted into API tokens, and Gemini API token metadata is separate from native model quota. Compatible endpoints may omit usage or implement different fields; absence is declared explicitly.</p></div>"""
    )
    page("usage-limits-providers", "Usage · Limits · Other providers",
        """Limits for providers beyond Claude and Codex: OpenCode’s reported allowance, Antigravity quota where reported, and explicit Not reported, Unavailable or Unknown states for Pi, DeepSeek direct API and limited adapters.""", providers_limits, active="usage-limits")

    # ---------------------------------------------------------------- Account billing and organization reconciliation
    org_table = (
        """<table class="data-table"><thead><tr><th scope="col">Row</th><th scope="col">Requests</th><th scope="col">Amount</th><th scope="col">Handling</th></tr></thead><tbody>"""
        + """<tr><td><b>Local measured requests</b></td><td>1,184</td><td>$38.90 estimated</td><td>From this device and imported history</td></tr>"""
        + """<tr><td><b>Provider statement</b></td><td>1,188</td><td><b>$42.18 reported</b></td><td>Organization window 1–31 Dec 2026 (UTC)</td></tr>"""
        + """<tr><td><b>Unmatched external use</b></td><td>4</td><td>$3.28</td><td>""" + tag("Separate", "reported") + """ used outside Orbyn; not allocated to a bot</td></tr>"""
        + """<tr><td><b>Delayed data</b></td><td>Last 24 h</td><td>May change</td><td>""" + tag("Provisional", "estimated") + """ provider data may settle late</td></tr>"""
        + """<tr><td><b>Overlapping source</b></td><td>1</td><td>—</td><td>""" + tag("Coverage warning", "unknown") + """ shown separately; not merged</td></tr>"""
        + """</tbody></table>"""
    )
    billing = (
        """<p class="provider-sub">Account billing is the provider’s own reported charges over its own window. It is separate from local estimates and is never added to them.</p>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Example Org · Work account</h3>""" + tag("Connected", "measured") + """<span class="grow"></span><button>Sync now</button></div>"""
        + """<div class="summary-strip"><span>Provider window <b>1–31 Dec 2026 (UTC)</b></span><span>Last synced <b>11:58</b></span><span>Data may be delayed up to <b>24 h</b></span></div>"""
        + org_table
        + """<div class="callout warn"><b>Unmatched external use is shown, not assigned</b><p>4 requests and $3.28 were used outside Orbyn. They stay in their own row and are never allocated to a bot or added to local estimates. Pagination and time-zone alignment use the provider’s window; a day-boundary shift appears as delayed data.</p></div></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Personal account</h3>""" + tag("Not connected", "unavailable") + """</div>"""
        + """<p>Organization reporting is optional and separately authorized. Ordinary chat never needs admin credentials, and this account keeps its local token and cost readings without organization reconciliation.</p>"""
        + """<div class="controls"><button>Connect organization reporting</button>""" + link("Not now", "usage-billing") + """</div></div>"""
        + """<div class="callout"><b>Never add a provider statement to local estimates</b><p>A reported charge replaces the estimate for that request only. A separate organization total is never added. Where aggregation prevents exact reconciliation, both sources are shown with a coverage warning instead of one made-up number.</p></div>"""
        + """<div class="callout"><b>What is authorized</b><p>Reporting is read-only and can be revoked here without affecting chat. Orbyn never stores admin credentials for ordinary use and never allocates team-wide spend to a single bot.</p></div>"""
        + controls(("Cost", "usage-cost", "primary"), ("Usage overview", "usage-overview"), ("Coverage", "usage-coverage"))
    )
    page("usage-billing", "Usage · Account billing",
        """Provider-reported charges over the provider’s own window, reconciled against local records. Unmatched external use, delayed data and overlapping sources are shown separately; never added to local estimates or allocated to a bot.""", billing, active="usage-billing")
    # ---------------------------------------------------------------- Coverage, partial history and unknown vs zero
    coverage = (
        """<p class="provider-sub">Coverage explains how complete the numbers are before anyone reads them as a total. Older records keep their original attribution; missing values stay Unknown or Unavailable.</p>"""
        + """<div class="stat-grid">"""
        + stat("Sources answered", """2 of 2""", """Measured tokens and provider usage; limits route reported separately""")
        + stat("Attribution", """Complete from 14 Nov""", """Older records keep Unavailable attribution rather than today’s model""")
        + stat("Unknown splits", """1 request""", """No cache fields reported; cache stays Unknown, not 0""")
        + stat("Duplicate imports skipped", """1,200 tokens""", """Matched by request ID across 2 device imports""")
        + """</div>"""
        + """<table class="data-table"><thead><tr><th scope="col">Case</th><th scope="col">Behaviour</th><th scope="col">Label</th></tr></thead><tbody>"""
        + """<tr><td><b>Before 14 Nov 2026</b></td><td>Historical totals remain as stored. They are not rewritten under today’s model or account, and rows without a captured connection show Unavailable attribution.</td><td>""" + tag("Unavailable attribution", "unavailable") + """</td></tr>"""
        + """<tr><td><b>1 compatible-endpoint request</b></td><td>The endpoint returned no cache fields. Cache read and write stay Unknown; the total is not adjusted to invent a split.</td><td>""" + tag("Unknown split", "unknown") + """</td></tr>"""
        + """<tr><td><b>2 device imports</b></td><td>One request appeared in both imports. It was merged by evidence of the same request; the duplicate 1,200 tokens were not added.</td><td>""" + tag("Measured", "measured") + """</td></tr>"""
        + """<tr><td><b>History scan overlap</b></td><td>One engine-day overlaps stored records. Both sources stay visible with a coverage warning; an entire day is not dropped or merged by guess.</td><td>""" + tag("Coverage warning", "unknown") + """</td></tr>"""
        + """<tr><td><b>Changed price sheet</b></td><td>Rate card v2 applies from 1 Dec. Earlier requests keep the rate card version they were priced with; totals are not repriced retroactively.</td><td>""" + tag("Versioned", "estimated") + """</td></tr>"""
        + """<tr><td><b>Interrupted or failed call</b></td><td>Usage supplied by the provider is kept; otherwise the request is marked Unknown. An estimate is never invented for a missing usage.</td><td>""" + tag("Unknown", "unknown") + """</td></tr>"""
        + """</tbody></table>"""
        + """<div class="callout"><b>Unknown, Unavailable and zero</b><ul class="key-list"><li>Measured zero: the provider reported 0 for a field, for example no cache writes.</li><li>Unknown: the value was not supplied and cannot be recovered from this request.</li><li>Unavailable: this provider, route or stored record does not carry the value at all.</li><li>Estimated: derived from measured tokens and a versioned rate card, labelled Estimated.</li></ul></div>"""
        + """<div class="callout warn"><b>Partial history is labelled, not hidden</b><p>An older import may have totals without model identity. The total remains usable and the coverage note says which fields are missing. A coverage warning appears above totals whenever sources overlap or a refresh only partly answered.</p></div>"""
        + controls(("Usage overview", "usage-overview", "primary"), ("Cost", "usage-cost"), ("Account billing", "usage-billing"), ("Refreshing state", "usage-loading"))
    )
    page("usage-coverage", "Usage · Coverage",
        """Coverage and partial history: what is measured, what is an estimate, what is unknown or unavailable, and how imports, overlapping sources, changed rates and interrupted calls are handled without rewriting history.""", coverage, active="usage-overview")

    # ---------------------------------------------------------------- Loading and refresh
    loading = (
        """<p class="provider-sub">App alignment: a callout restyle of the existing page, not a page replacement. The scan line, tiles and legacy chart stay in place and keep their last-good values; the design below shows those kept values as tiles and readings.</p>"""
        + """<div class="callout" role="status"><b>Refreshing usage…</b><p>One request is in flight per source. Last good values stay visible with their timestamp; nothing is replaced by zeros. A source that has not answered keeps its last read.</p></div>"""
        + """<div class="summary-strip"><span>Last good read <b>11:58</b></span><span>Refresh started <b>12:01</b></span><span>Coverage <b>1 of 2 answered</b></span></div>"""
        + """<div class="stat-grid">"""
        + stat("Total tokens", """1,200""", """Last good value · 11:58 · Measured""")
        + stat("Cache hit", """60%""", """Last good value · 11:58""")
        + stat("Limits", """Asking""", """Claude Code and Codex are being asked · last good 11:42""")
        + stat("Account cost", """$0.0020""", """Last good value · 11:58""")
        + """</div>"""
        + """<div class="reading"><div class="reading-main"><b>Claude Code · Personal · 5-hour window</b><div class="meter-row"><span class="meter"><i style="width:0"></i></span><span>Asking Claude Code…</span></div><small>The call is the provider CLI’s own and never prompts. Placeholder rows appear after 400 ms; labels stay in place.</small></div><div class="reading-value">""" + tag("Loading", "unknown") + """</div></div>"""
        + """<div class="reading"><div class="reading-main"><b>Codex · Work · Weekly limit</b><div class="meter-row"><span class="meter"><i style="width:0"></i></span><span>Asking Codex…</span></div><small>One in-flight probe shared with provider settings; late responses for a previous account are discarded.</small></div><div class="reading-value">""" + tag("Loading", "unknown") + """</div></div>"""
        + """<div class="callout"><b>No zero inference</b><p>While a source is loading, an unknown value is never rendered as 0% or $0. Coverage states how many sources answered. If a refresh only partly answers, the partial state is shown with Retry.</p></div>"""
        + controls(("See partial failure", "usage-error"), ("Provider readiness", "provider-readiness-states"))
    )
    page("usage-loading", "Usage · Refreshing",
        """One in-flight request per source; last good values and timestamps stay visible; limits placeholder rows appear after 400 ms; nothing is inferred as zero while loading. App alignment: the pending state is a callout above the kept scan line, tiles and legacy chart, not a replacement page; the design keeps the same values as tiles and readings.""", loading, active="usage-overview")

    # ---------------------------------------------------------------- Error and partial refresh
    error = (
        """<p class="provider-sub">App alignment: a callout restyle of the existing page, not a page replacement. The scan line, tiles and legacy chart stay in place; Retry is inline in the alert. The design below shows the kept last-good values as tiles and readings.</p>"""
        + """<div class="callout alert" role="alert"><b>Some sources didn’t answer</b><p>Measured tokens below are from the last good read at 11:42. Codex limits could not be refreshed: the connection timed out. No value is replaced by zero. <button type="button" class="usage-inline-link">Retry</button></p></div>"""
        + """<div class="summary-strip"><span>Last good read <b>11:42</b></span><span>Attempt <b>12:01</b></span><span>Coverage <b>1 of 2 sources</b></span></div>"""
        + """<div class="stat-grid">"""
        + stat("Total tokens", """1,200""", """Last good · 11:42 · Measured""")
        + stat("Cost", """$0.0020""", """Reported · last good 11:42""")
        + stat("Claude limits", """93% used""", """Reported 11:58 · current""")
        + stat("Codex limits", """62% used""", """Last good 11:42 · could not refresh""")
        + """</div>"""
        + """<div class="reading"><div class="reading-main"><b>Codex · Work · Weekly limit</b><small>Couldn’t refresh at 12:01: the connection timed out. Showing the value from 11:42 (62% used, resets Mon 09:00).</small></div><div class="reading-value">""" + tag("Stale", "estimated") + """</div></div>"""
        + """<div class="reading"><div class="reading-main"><b>Claude Code · Personal · 5-hour window</b><small>Reported by Claude Code at 11:58. 93% used, resets in 38 min at 15:10.</small></div><div class="reading-value">""" + tag("Reported", "reported") + """</div></div>"""
        + """<div class="callout"><b>What to do next</b><ul class="key-list"><li>Retry once. Keep the last good values and their timestamps while the request runs.</li><li>Stale credentials: sign in on the provider page, then Recheck; a reinstall is not offered for an auth failure.</li><li>Offline: keep last known values and say they may have changed. Do not blank the page or show zeros.</li><li>A partial refresh keeps the answered sources and marks the coverage as partial.</li></ul></div>"""
        + controls(("Retry", "usage-loading", "primary"), ("Provider readiness states", "provider-readiness-states"), ("Back to overview", "usage-overview"))
    )
    page("usage-error", "Usage · Partial refresh failed",
        """Keep last good values, timestamps and the answered sources when one source fails. Show stale state and a specific recovery, never zeros or a blank page. App alignment: the alert is a callout above the kept scan line, tiles and legacy chart, with an inline Retry; the design keeps the same kept values as tiles and readings.""", error, active="usage-overview")

    # ---------------------------------------------------------------- Narrow usage overview
    narrow = (
        """<div class="summary-strip"><span>Window <b>8–14 Dec 2026</b></span><span>Last refresh <b>11:58</b></span></div>"""
        + """<div class="stat-grid">"""
        + stat("Total tokens", """1,200""", """Measured · 1 request""")
        + stat("Cache hit", """60%""", """Reads ÷ (uncached + reads + writes)""")
        + """</div>"""
        + """<div class="reading"><div class="reading-main"><b>Input</b><small>Uncached 400 · cache read 600 · cache write Unavailable (not reported)</small></div><div class="reading-value">1,000</div></div>"""
        + """<div class="reading"><div class="reading-main"><b>Output</b><small>Includes 50 reasoning tokens; do not add again</small></div><div class="reading-value">200</div></div>"""
        + line("Provider · Extended-context reasoning model (atlas-coder-2-long)", "1,284 processed tokens", "Details", "usage-cost")
        + """<div class="callout"><b>Long labels wrap before the value</b><p>Model names and provider labels wrap inside their own column; values stay aligned and nothing scrolls sideways. Tabs scroll in one row; tiles stack two across.</p></div>"""
        + controls(("Cost", "usage-cost", "primary"), ("Limits", "usage-limits"), ("Composer meter", "chat-context-usage"))
    )
    page("usage-overview-narrow", "Usage · Narrow",
        """Narrow layout: tiles stack two across, long model labels wrap before the value, tabs scroll in one row, and no content clips or scrolls sideways.""", narrow, narrow=True, active="usage-overview")

    # ---------------------------------------------------------------- Composer context meter versus cumulative usage
    chat_live = chat("chat-live")
    assert """<div class="composer ">""" in chat_live
    ring = ("""<button type="button" class="context-meter" aria-label="Context 34% used, 43,520 of 128,000 tokens. Compact the conversation" """
            """title="Context 34% used, 43,520 of 128,000 tokens. Compact the conversation"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">"""
            """<circle cx="12" cy="12" r="9.75" pathLength="100"></circle><circle cx="12" cy="12" r="9.75" pathLength="100" stroke-dasharray="34 100"></circle></svg>"""
            """<span aria-hidden="true">34%</span></button>""")
    tools_head, tools_sep, tools_tail = chat_live.partition("""<div class="tools">""")
    assert tools_sep
    tools_tail = tools_tail.replace("""<span class="grow"></span>""", """<span class="grow"></span>""" + ring, 1)
    chat_live = tools_head + tools_sep + tools_tail
    strip = (
        """<div class="context-strip">"""
        """<button type="button" class="context-strip-meter" aria-expanded="true" aria-controls="context-usage-pop" aria-label="Two readings: context 34% used, session 8,049,685 tokens">Context <b>34%</b><span class="context-strip-bar" aria-hidden="true"><i style="width:34%"></i></span></button>"""
        """<span class="context-strip-stats">Session <b>8,049,685 tokens</b> · <b>85.87%</b> cache hit · <b>~65</b> tok/s · <b>6</b> turns · <b>141</b> steps</span>"""
        + link("Usage", "usage-session")
        + """<div class="context-pop" id="context-usage-pop" role="note">"""
          """<b>Two different readings</b>"""
          """<div class="context-row"><span>Context occupancy — current prompt and conversation: 43,520 of 128,000 tokens. Not cumulative and not spending.</span><strong>34%</strong></div>"""
          """<div class="context-row"><span>Session usage — cumulative across every model call in this session, including cache reads and output. It never estimates a remaining allowance.</span><strong>8,049,685</strong></div>"""
          """<small>Cumulative across every model call in this session, including cache reads and output. It never estimates a remaining allowance.</small>"""
          """<small>Opens on hover or keyboard focus; Escape closes. The compact ring stays in the composer toolbar and compacts the conversation; the full breakdown is in Usage.</small>"""
        + """</div></div>"""
    )
    add("Usage", "chat-context-usage", "Session stats and context meter",
        """The composer carries two different readings above the box: current context occupancy for the next request and cumulative session usage, with the full two-reading popover. The existing compact ring/compact action stays in the composer toolbar in addition to the strip: the ring opens the compact action, the strip opens the readings; both show the same context share. The session stats follow the selected session. Neither is spend, and neither replaces the Usage page.""",
        chat_live.replace("""<div class="composer ">""", strip + """<div class="composer ">"""))
