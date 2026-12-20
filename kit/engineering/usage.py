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


def usage_frames(add, panel, link, glyph, face, line, box, controls, chat, icon, chat_nav):
    def page(key, title, note, content, narrow=False, active=None):
        tabs_html = usage_tabs(active or key)
        add("Usage", key, title, note, panel(key, title, tabs_html + content, "usage"), narrow=narrow)

    # ---------------------------------------------------------------- Tokens overview
    accounts_overview = (
        """<h3 class="provider-h">Accounts</h3>"""
        + """<p class="provider-sub">Tokens and cost by provider account. Each engine family keeps its accounts apart; accounts are never combined across providers or currencies.</p>"""
        + """<div class="summary-strip"><span>Families <b>6</b></span><span>Accounts <b>8</b></span><span>Currencies <b>USD</b></span><span>Coverage notes <b>0</b></span></div>"""
        + """<table class="data-table"><thead><tr><th scope="col">Engine family</th><th scope="col">Accounts</th><th scope="col">Processed tokens</th><th scope="col">Cost</th><th scope="col">Coverage</th></tr></thead><tbody>"""
        + """<tr><td><b>Claude</b></td><td>2 accounts · 2 models</td><td>5,750,000</td><td>USD Estimated $9.50</td><td>No caveat</td></tr>"""
        + """<tr><td><b>Codex</b></td><td>2 accounts · 1 model</td><td>4,200,000</td><td>USD Estimated $4.90</td><td>No caveat</td></tr>"""
        + """<tr><td><b>OpenCode</b></td><td>1 account · 1 model</td><td>1,100,000</td><td>USD Estimated $0.90</td><td>No caveat</td></tr>"""
        + """<tr><td><b>Grok</b></td><td>1 account · 1 model</td><td>900,000</td><td>USD Estimated $1.35</td><td>No caveat</td></tr>"""
        + """<tr><td><b>Grok Build (Cursor)</b></td><td>1 account · 1 model</td><td>650,000</td><td>Unpriced 650,000 tokens · <b>$12.40 billed</b></td><td>No caveat</td></tr>"""
        + """<tr><td><b>Pi</b></td><td>1 account · 1 model</td><td>450,000</td><td>Unpriced 450,000 tokens</td><td>No caveat</td></tr>"""
        + """</tbody></table>"""
        + """<p class="provider-sub">App default mock (6 families · 8 accounts · USD · 0 coverage notes; every row No caveat; no fold). Estimated and Reported stay separate and are never added; Unpriced is never $0.00; currencies are never combined. Accounts are rendered only on Tokens (not Cost); top 4 accounts per family fold behind <b>Show all N accounts</b>. Rich states (EUR, reported, unknown, $0.00, Unavailable, Show all 5 accounts) are in usage-accounts; full section copy/DOM in W3 landed UI.</p>"""
    )
    # ---------------------------------------------------------------- By agent (Pass 632 Round-23; W3 proposal, landing now)
    AGENTS_SUB = "Effective local request rows grouped by Crew agent. Unattributed requests stay in their own row and are never folded into a bot; parent, history and account-billing overlaps are not added."
    agents_overview = (
        """<h3 class="provider-h">By agent</h3>"""
        + """<p class="provider-sub">""" + AGENTS_SUB + """</p>"""
        + """<div class="summary-strip usage-summary-strip"><span>Agents <b>3</b></span><span>Unattributed <b>2 requests</b></span><span>Currencies <b>USD</b></span><span>Coverage notes <b>3</b></span></div>"""
        + """<div class="usage-reading-controls"><button type="button" class="usage-tab-link" aria-controls="usage-agents">By agent</button><span class="provider-sub">Compact preview; open By agent for the full table.</span></div>"""
        + """<table class="data-table usage-agent-table" aria-label="Usage by agent"><thead><tr><th scope="col">Agent</th><th scope="col">Processed tokens</th><th scope="col">Cache</th><th scope="col">Cost</th><th scope="col">Activity</th><th scope="col">Models</th><th scope="col">Coverage</th></tr></thead><tbody>"""
        + """<tr data-agent="Chief of Staff"><td><b>Chief of Staff</b><small>Claude · 1 account</small></td><td><b>5,750,000</b><small>Input 420,000 · Output 290,000</small></td><td><b>5,000,000 read</b><small>92.59% hit · 40,000 write</small></td><td><b>$9.50 USD</b><small>Estimated · USD</small></td><td><b>2 steps</b><small>2 turns · 1 thread</small></td><td><b>2 models</b><small>claude-sonnet, claude-opus</small></td><td><span class="tag measured">No caveat</span></td></tr>"""
        + """<tr data-agent="U2 · Builder"><td><b>U2 · Builder</b><small>Codex · 1 account</small></td><td><b>4,200,000</b><small>Input 800,000 · Output 400,000</small></td><td><b>3,000,000 read</b><small>71.43% hit</small></td><td><b>$4.90 USD</b><small>Estimated · USD</small></td><td><b>2 steps</b><small>2 turns · 1 thread</small></td><td><b>1 model</b><small>gpt-5.2-codex</small></td><td><span class="tag measured">No caveat</span></td></tr>"""
        + """<tr data-agent="U4 · Researcher"><td><b>U4 · Researcher</b><small>Pi · 1 account</small></td><td><b>1,550,000</b><small>Input 900,000 · Output 450,000</small></td><td><b>200,000 read</b><small>18.18% hit</small></td><td><b>$0.90 USD</b><small>Estimated · USD</small><br><b>Unpriced</b><small>450,000 tokens with no rate or reported charge</small></td><td><b>2 steps</b><small>2 turns · 1 thread</small></td><td><b>2 models</b><small>qwen-coder, pi-default</small></td><td><span class="tag measured">No caveat</span></td></tr>"""
        + """<tr data-agent="Unattributed" data-unattributed><td><b>Unattributed</b><small>No bot identity · kept separate</small></td><td><b>1,550,000</b><small>Input 900,000 · Output 650,000</small></td><td><b>0 read</b><small>Unknown hit</small></td><td><b>$1.35 USD</b><small>Estimated · USD</small><br><b>Unpriced</b><small>650,000 tokens with no rate or reported charge</small></td><td><b>2 steps</b><small>Turns/threads Unknown</small></td><td><b>2 models</b><small>cursor-fast, grok-3</small></td><td><span class="tag unknown">Coverage</span><small>1 counted request has no run or thread attribution; turns and threads are Unknown.</small></td></tr>"""
        + """</tbody></table>"""
        + """<div class="callout"><b>By agent</b><p>By agent covers effective local request rows. Rows counted under a parent, local history, or account billing are not added; unattributed requests stay in their own row and are never folded into a bot. Aggregated local history and stored run usage without request rows are not attributed to an agent.</p><p>Agent usage is local: imported device snapshots carry no bot attribution. No Show older or pagination for By agent — rows are aggregate.</p></div>"""
    )
    agents_overview_narrow = (
        """<h3 class="provider-h">By agent</h3>"""
        + """<p class="provider-sub">""" + AGENTS_SUB + """</p>"""
        + """<div class="summary-strip"><span>Agents <b>3</b></span><span>Unattributed <b>2 requests</b></span><span>Coverage notes <b>3</b></span></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>Chief of Staff</b><small>Claude · 1 account</small></div><p><b>5,750,000</b> · 2 steps · 2 turns · 1 thread · <b>$9.50 USD</b> Estimated</p><small>5,000,000 read · 92.59% hit · claude-sonnet, claude-opus · No caveat</small></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>U2 · Builder</b><small>Codex · 1 account</small></div><p><b>4,200,000</b> · 2 steps · 2 turns · 1 thread · <b>$4.90 USD</b> Estimated</p><small>3,000,000 read · 71.43% hit · gpt-5.2-codex · No caveat</small></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>U4 · Researcher</b><small>Pi · 1 account</small></div><p><b>1,550,000</b> · 2 steps · 2 turns · 1 thread · <b>$0.90 USD</b> Est + 450,000 Unpriced</p><small>200,000 read · 18.18% hit · qwen-coder, pi-default · No caveat</small></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>Unattributed</b><small>No bot identity · kept separate</small></div><p><b>1,550,000</b> · 2 steps · Turns/threads Unknown · <b>$1.35 USD</b> Est + 650,000 Unpriced</p><small>0 read · Unknown hit · cursor-fast, grok-3 · Coverage: 1 counted request has no run or thread attribution; turns and threads are Unknown.</small></div>"""
    )

    overview = (
        """<div class="summary-strip"><span>Scope <b>All projects · all accounts</b></span><span>Window <b>8–14 Dec 2026</b></span><span>Last refresh <b>11:58</b></span><span>Coverage <b>2 of 2 sources</b></span></div>"""
        + """<h3 class="provider-h">Measured tokens</h3>"""
        + """<p class="provider-sub">Measured from provider-reported request-level usage. This is not an estimate and it is never converted into spend.</p>"""
        + """<div class="stat-grid">"""
        + stat("Processed tokens", """1,200""", """Measured · 1 request · input + output""")
        + stat("Estimated cost", """$16.65""", """API estimate · some usage is unpriced""")
        + stat("Account statement", """$12.40""", """Reported by provider""")
        + stat("Cache hits", """60%""", """Cache reads ÷ (uncached input + cache reads + cache writes)""")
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
        + accounts_overview
        + agents_overview
        + controls(("Open composer context meter", "chat-context-usage", "primary"), ("Session breakdown", "usage-session"), ("Coverage & partial history", "usage-coverage"), ("Accounts", "usage-accounts"))
        + """<div class="callout"><b>Four readings stay separate</b><p>Session tokens and estimated cost are here. Limits are quota remaining and reset time. Account billing is the provider’s own statement over its own window. The composer meter is current context occupancy. None is derived from another.</p><div class="controls">""" + link("Cost", "usage-cost") + link("Limits", "usage-limits") + link("Account billing", "usage-billing") + """</div></div>"""
    )
    page("usage-overview", "Usage",
        """Measured tokens from request-level evidence, with cache reads, reasoning and unknown splits shown honestly. Separate from cost, limits, account billing and the composer context meter.""", overview)

    # Work sidebar active state (#3918): same Usage overview content, new Work entries listed in the existing sidebar.
    work_usage = (chat_nav(True, destination="work-usage", selected="work-usage", full_work=True)
                  + """<div class="workarea"><div class="scroll"><div class="measure form page-wide"><h1>Usage</h1>"""
                  + usage_tabs("usage-overview") + overview + """</div></div></div>""")
    add("Work", "work-usage", "Usage",
        """Sidebar Work frame (#3918): the existing sidebar Work section lists Crew, Reviews, Issues, Scheduled, Plugins, Usage, Skills, Memory and Security review; Usage is active. Page content reuses the Usage Tokens overview (no new readings or claims). Light, Dark and Dim.""",
        work_usage)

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

    # ---------------------------------------------------------------- Pass 632: Cost request pagination (Show older), EUR/mixed, Unavailable/$0
    cost_older = (
        """<div class="summary-strip"><span>Currency <b>Mixed · kept separate</b> (EUR, USD)</span><span>Rate card <b>v2 · effective 1 Dec 2026</b></span><span>Last refresh <b>11:58</b></span></div>"""
        + """<div class="stat-grid">"""
        + stat("Estimated", """$0.0022 · €0.0040""", """Rate card applied per currency; currencies never added or converted""")
        + stat("Reported", """$0.0020 · €0.0100""", """Provider charge replaces the estimate for the same request only""")
        + stat("Unpriced", """1 request""", """No rate card and no reported charge; counted under Unpriced, never $0""")
        + stat("Request rows", """10 of 14""", """Showing newest 10; older rows load with Show older""")
        + """</div>"""
        + """<p class="provider-sub">Showing newest 10 of 14 requests. Older rows are not dropped or estimated: they load on request via Show older (only when requests.length &lt; total and next_before is non-null).</p>"""
        + """<table class="data-table"><thead><tr><th scope="col">Request</th><th scope="col">Tokens</th><th scope="col">Reported</th><th scope="col">Estimated</th><th scope="col">Pricing evidence</th></tr></thead><tbody>"""
        + """<tr><td><b>req_01J…A7</b><small>OpenAI-compatible</small></td><td>1,000 in<br>200 out</td><td><b>$0.0020</b></td><td>$0.0022 <small>superseded for this request</small></td><td>""" + tag("Reported", "reported") + """ provider charge</td></tr>"""
        + """<tr><td><b>req_01J…A6</b><small>Claude SDK</small></td><td>2,000 in<br>400 out</td><td>—</td><td><b>€0.0040</b> <small>Estimated · EUR</small></td><td>""" + tag("Estimated", "estimated") + """ rate card v2 · EUR kept separate</td></tr>"""
        + """<tr><td><b>req_01J…A5</b><small>atlas-custom-1</small></td><td>800 in<br>200 out</td><td>—</td><td><b>Unavailable</b> <small>no rate card for this model</small></td><td>""" + tag("Unpriced", "unavailable") + """ no rate card and no reported charge</td></tr>"""
        + """<tr><td><b>req_01J…A4</b><small>Claude SDK</small></td><td>0 in<br>0 out</td><td><b>$0.00 USD</b></td><td>—</td><td>""" + tag("Reported", "reported") + """ measured zero charge (not missing pricing)</td></tr>"""
        + """<tr><td><b>req_01J…A3</b><small>Codex</small></td><td>1,400 in<br>300 out</td><td><b>€0.0100</b></td><td>€0.0104 <small>superseded</small></td><td>""" + tag("Reported", "reported") + """ provider charge · EUR</td></tr>"""
        + """</tbody></table>"""
        + """<div class="usage-reading-controls"><button type="button" class="usage-tab-link" aria-expanded="false">Show older</button><span class="provider-sub">Showing newest 10 of 14 requests.</span></div>"""
        + """<div class="callout warn"><b>Unpriced is not zero</b><p>A request with no rate card and no reported charge reads Unavailable and counts under Unpriced; it is never shown as $0. A changed price sheet creates a new rate card version and does not rewrite earlier requests.</p></div>"""
        + """<div class="callout"><b>Coverage empty</b><p>No coverage warnings in this window. Sources: Claude Code, Codex.</p><p>No model in this window has a rate card or a reported charge; costs read Unavailable.</p></div>"""
        + """<div class="callout"><b>Design-ahead / mock gap</b><p>Show older appears only when requestPage.requests.length &lt; total and next_before is non-null, with copy “Showing newest {n} of {total} requests.”; no current mock fixture has next_before non-null and none uses EUR (QA), so these states need seeded fixtures. Existing usage-accounts rich fixture already carries EUR, Reported, Unknown, $0.00, Unavailable and Show all 5 accounts; coverage-empty is covered by usage-overview (0 coverage notes) and usage-coverage (No coverage warnings in this window.)</p></div>"""
        + controls(("Account billing", "usage-billing", "primary"), ("Usage overview", "usage-overview"), ("Coverage & partial history", "usage-coverage"), ("Accounts", "usage-accounts"))
    )
    page("usage-cost-older", "Usage · Cost · Show older, mixed currency, Unavailable and $0",
        """Round-23 Pass 632 (design-ahead; QA mock gap): Cost request pagination and edge states — Showing newest 10 of 14 requests. + Show older (shown only when requests.length < total and next_before non-null); Currency Mixed · kept separate (EUR, USD); per-request Reported vs Estimated never added; Unavailable · no rate card for this model (Unpriced, never $0); measured zero charge $0.00 is distinct from missing pricing; empty rate-card provenance; coverage-empty No coverage warnings in this window. Sources: Claude Code, Codex. No current fixture has next_before non-null or EUR — seed a variant; existing usage-accounts rich covers EUR/$0.00/Unavailable/Show all; usage-overview/usage-coverage cover coverage-empty. Light/Dark/Dim + narrow; capture pending.""",
        cost_older)
    page("usage-cost-older-narrow", "Usage · Cost · Show older and edge states · narrow",
        """Narrow 420 px: currency strip, summary and the 10-of-14 request rows stack as cards; Show older stays reachable; Unavailable/$0/Unpriced notes wrap; no sideways scroll; mixed EUR/USD kept separate. Design-ahead (mock gap noted); capture pending.""",
        """<div class="summary-strip"><span>Currency <b>Mixed · kept separate</b> (EUR, USD)</span><span>Request rows <b>10 of 14</b></span></div>"""
        + """<p class="provider-sub">Showing newest 10 of 14 requests. Older rows load with Show older.</p>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>req_01J…A6</b><small>Claude SDK</small></div><p>2,000 in · 400 out</p><p><b>Estimated €0.0040 EUR</b> · EUR kept separate</p></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>req_01J…A5</b><small>atlas-custom-1</small></div><p>800 in · 200 out</p><p><b>Unavailable</b> · no rate card for this model · Unpriced, never $0</p></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>req_01J…A4</b><small>Claude SDK</small></div><p>0 in · 0 out</p><p><b>Reported $0.00 USD</b> · measured zero charge</p></div>"""
        + """<button type="button" class="usage-tab-link" aria-expanded="false">Show older</button>"""
        + """<p class="provider-sub">No coverage warnings in this window. Sources: Claude Code, Codex.</p>""", narrow=True)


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

    # ---------------------------------------------------------------- Account billing (Pass 639 Round-32: W3 partial-read state; org reporting not connected)
    def billing_page(*, state="absent", org=None, org_section=""):
        partial = state in {"partial_known", "partial_zero"}
        connected = state in {"connected_zero", "partial_known", "partial_zero"}
        summary_value = "Reported events" if state == "connected_zero" else ("Partial read" if partial else "Not connected")
        local_window = "19 Nov – 18 Dec 2026" if partial else "1–31 Dec 2026"
        summary = (
            '<div class="summary-strip">'
            + '<span>Account statement <b>' + summary_value + '</b></span>'
            + '<span>Local window <b>' + local_window + '</b></span>'
            + '<span>Last refresh <b>11:58</b></span></div>'
        )
        base_sub = "Account billing is the provider’s own reported charges for the selected window. It is separate from local estimates and is never added to them. "
        if partial:
            sub_text = base_sub + "Account read covers 13–18 Dec 2026 and does not cover the full selected window, so reported events are partial. Organization reporting is not connected."
        else:
            sub_text = base_sub + "Organization reporting is not connected."
        sub = '<p class="provider-sub">' + sub_text + '</p>'
        if state == "connected_zero":
            account_card = stat("Account billing", "$0.00", "Provider-reported charges in this window; never added to local estimates")
        elif state == "partial_known":
            account_card = stat("Account billing", "$5.00", "Partial read (13–18 Dec 2026); reported events known so far; never added to local estimates")
        elif state == "partial_zero":
            account_card = stat("Account billing", "Partial read", "No reported events in the account read window (13–18 Dec 2026); a complete zero is not claimed")
        else:
            account_card = stat("Account billing", "Not connected", "No account statement in this window; organization reporting is not connected")
        cards = (
            '<div class="stat-grid">'
            + stat("Local measured", "1,200", "estimated cost $0.0020 · from request-level evidence, history and imports")
            + account_card
            + '</div>'
        )
        partial_cell = '<span class="tag unknown usage-tag usage-tag-unknown">Partial</span> Read 13–18 Dec 2026; selected window 19 Nov – 18 Dec 2026. Reported events are partial and never added to local estimates.'
        if state == "connected_zero":
            statement_row = '<tr><td><b>Grok Build (Cursor) account statement</b></td><td><b>$0.00</b></td><td>' + tag("Reported", "reported") + ' Provider-reported charges in this window; shown separately and never added to local estimates.</td></tr>'
        elif state == "partial_known":
            statement_row = '<tr><td><b>Grok Build (Cursor) account statement (partial)</b></td><td><b>$5.00</b></td><td>' + partial_cell + '</td></tr>'
        elif state == "partial_zero":
            statement_row = '<tr><td><b>Grok Build (Cursor) account statement (partial)</b></td><td><b>Not complete</b></td><td>' + partial_cell + '</td></tr>'
        else:
            statement_row = '<tr><td><b>Account statement</b></td><td>Not reported</td><td>' + tag("Not connected", "unavailable") + ' No provider account statement in this window.</td></tr>'
        if org == "disconnected":
            org_row = '<tr><td><b>Organization reporting</b></td><td>Not connected</td><td>' + tag("Not connected", "unavailable") + ' Optional organization billing — not connected. Connect OpenAI or Anthropic below.</td></tr>'
        elif org == "connected":
            org_row = '<tr><td><b>Organization reporting</b></td><td>Connected</td><td>' + tag("Connected", "measured") + ' Organization statement shown below; org-wide and never added to local estimates or attributed to bots.</td></tr>'
        else:
            org_row = '<tr><td><b>Organization reporting</b></td><td>Not connected</td><td>' + tag("Not connected", "unavailable") + ' Organization reporting is optional and separately authorized; not implemented. No organization total is claimed; unmatched external use and delayed data would stay in their own rows only after it is connected.</td></tr>'
        table = (
            '<table class="' + ('data-table org-billing-table' if org else 'data-table') + '"><thead><tr><th scope="col">Row</th><th scope="col">Amount</th><th scope="col">Handling</th></tr></thead><tbody>'
            + '<tr><td><b>Local measured requests</b></td><td>$0.0020 <small>1,200 tokens</small></td><td>From this device, local history and imported devices. Estimated from the rate card; no reported charge in this window.</td></tr>'
            + statement_row
            + org_row
            + '</tbody></table>'
        )
        callouts = (
            '<div class="callout warn"><b>Never add a provider statement to local estimates</b><p>A reported charge replaces the estimate for that request only. A separate organization total is never added. Where aggregation prevents exact reconciliation, both sources are shown with a coverage warning instead of one made-up number.</p></div>'
            + '<div class="callout"><b>What is authorized</b><p>Reporting is optional and read-only and can be revoked without affecting chat. Orbyn never stores admin credentials for ordinary use and never allocates team-wide spend to a single bot. When organization reporting is connected, unmatched external use and delayed data stay in their own rows; it is not connected here.</p></div>'
        )
        return summary + sub + cards + table + org_section + callouts + controls(("Cost", "usage-cost", "primary"), ("Usage overview", "usage-overview"))

    page("usage-billing", "Usage · Account billing",
        """Pass 639 Round-32 aligned to W3 partial-read copy (branch audit/r32-billing-followups; landed hash/PR pending): partial-read state main — read 13–18 Dec 2026, selected 19 Nov – 18 Dec 2026, known $5.00. Summary Account statement Partial read; Local window 19 Nov – 18 Dec 2026; Last refresh 11:58; sub with Account read covers 13–18 Dec 2026 and does not cover the full selected window, so reported events are partial. + Organization reporting is not connected.; cards Local measured 1,200 / Account billing $5.00 + note Partial read (13–18 Dec 2026); reported events known so far; never added to local estimates; table Grok Build (Cursor) account statement (partial) $5.00 [Partial] Read 13–18 Dec 2026; selected window 19 Nov – 18 Dec 2026. Reported events are partial and never added to local estimates.; Organization reporting Not connected; callouts/controls unchanged. Partial zero state (Partial read / Not complete / no $0.00) supported in code and noted; absent state strings unchanged from Pass 638 (not shown in the two frames; connected-zero in usage-billing-narrow; audit note/tests). No $0.00 for partial zero. Current f8d986f25/R31 billing baseline verified; W3 landed hash/tests pending.""", billing_page(state="partial_known"), active="usage-billing")
    page("usage-billing-narrow", "Usage · Account billing · narrow",
        """Pass 639 Round-32 narrow connected-zero legacy state (no read metadata): summary Account statement Reported events; Local window 1–31 Dec 2026; Last refresh 11:58; sub without coverage sentence (legacy/no-read keeps Pass 638 behavior); Account billing card $0.00; table Grok Build (Cursor) account statement $0.00 [Reported] Provider-reported charges in this window; shown separately and never added to local estimates.; Organization reporting Not connected; Local measured 1,200; callouts/controls unchanged. Partial known state is usage-billing; partial-zero supported and never shows $0.00; absent strings unchanged from Pass 638.""", billing_page(state="connected_zero"), narrow=True, active="usage-billing")

    # ---------------------------------------------------------------- Organization billing (#3917)
    ORG_SUPPORTED = [
        ("openai", "OpenAI", "OpenAI Organization Usage &amp; Costs API (requires a separate Admin API key).",
         ["/v1/organization/usage/completions", "/v1/organization/costs"]),
        ("anthropic", "Anthropic", "Anthropic Usage &amp; Cost Analytics API (requires a separate Admin API key).",
         ["/v1/organizations/usage_report/messages", "/v1/organizations/cost_report"]),
    ]
    ORG_UNSUPPORTED = [
        ("DeepSeek", "DeepSeek does not expose an organization billing reconciliation API; local measured usage remains separate."),
        ("OpenCode", "OpenCode does not expose an organization billing reconciliation API."),
        ("Antigravity", "Antigravity does not expose an organization billing reconciliation API."),
        ("Pi", "Pi does not expose an organization billing reconciliation API."),
        ("Cursor", "Cursor uses account dashboard billing reads rather than an organization billing reconciliation API."),
        ("Personal", "Personal subscriptions do not expose an organization billing reconciliation API."),
    ]

    def org_disconnected_section():
        providers = ""
        for provider, label, reason, endpoints in ORG_SUPPORTED:
            cls = "org-connect primary" if provider == "openai" else "org-connect"
            providers += (
                f'<div class="org-provider" data-org-provider="{provider}" data-org-support="supported">'
                f'<div class="org-provider-head"><b>{label}</b><span class="pill good sm">Supported</span><span class="grow"></span>'
                f'<a class="{cls}" href="#usage-org-billing-connect" data-org-connect="{provider}">Connect {label}</a></div>'
                f'<p>{reason}</p>'
                f'<div class="org-endpoints">' + "".join(f'<code>{endpoint}</code>' for endpoint in endpoints) + '</div>'
                f'</div>'
            )
        unsupported = "".join(
            f'<li><span><b>{label}</b> — {reason}</span></li>' for label, reason in ORG_UNSUPPORTED
        )
        return (
            '<section class="org-section" aria-label="Organization reporting" data-org-billing="disconnected" data-org-status="disconnected">'
            '<div class="org-head"><h3>Organization reporting</h3><span class="pill muted">Not connected</span></div>'
            '<p class="provider-sub">Optional, read-only organization statements from a supported provider. Kept separate from local estimates and never attributed to individual bots. Requires a separate Admin API key stored in the system keychain.</p>'
            + providers
            + '<details class="org-unsupported"><summary>Other providers (6) are not supported for organization billing</summary><ul class="key-list">'
            + unsupported
            + '</ul></details>'
            + '</section>'
        )

    ORG_DAYS = [
        {"day": "2026-12-18", "label": "18 Dec 2026", "delay": True, "local": (1200, 0.35), "org": (800, 0.25), "matched": (800, 0.25), "unmatched": None, "delayed": (400, 0.10)},
        {"day": "2026-12-17", "label": "17 Dec 2026", "delay": True, "local": (4000, 1.50), "org": (4200, 1.60), "matched": (4000, 1.50), "unmatched": (200, 0.10), "delayed": None},
        {"day": "2026-12-16", "label": "16 Dec 2026", "delay": False, "local": (4500, 1.95), "org": (4500, 1.95), "matched": (4500, 1.95), "unmatched": None, "delayed": None},
        {"day": "2026-12-15", "label": "15 Dec 2026", "delay": False, "local": (2500, 1.00), "org": (2900, 1.20), "matched": (2500, 1.00), "unmatched": (400, 0.20), "delayed": None},
    ]
    ORG_CAVEATS = [
        "Organization billing statements are kept strictly separate from local rate-card estimates and are never summed into local totals.",
        "Organization-wide spend is never allocated to individual bots or agents.",
        "Local measured totals include all local requests for this provider family and may include personal or subscription usage alongside organization API keys.",
        "OpenAI token counts reflect <code>/v1/organization/usage/completions</code>, whereas <code>/v1/organization/costs</code> covers organization-wide spend across all OpenAI endpoints.",
        "Local usage within the last 24h reporting lag window is marked delayed, not missing.",
    ]

    def org_tokens(value):
        return f"{value:,} tokens"

    def org_cell(bucket, empty_note):
        if not bucket:
            return f'<b>—</b><small>{empty_note}</small>'
        return f'<b>{org_tokens(bucket[0])}</b><small>${bucket[1]:,.2f} USD</small>'

    def org_connected_section(narrow=False):
        facts = (
            '<div class="facts">'
            '<div><small>Organization tokens</small><b>12,400</b><em>Input 8,000 · output 3,300 · cache read 1,100 · cache write 0</em></div>'
            '<div><small>Organization cost</small><b>$5.00 USD</b><em>Never added to local estimates</em></div>'
            '<div><small>Local measured</small><b>12,200 tokens · 4 requests</b><em>USD estimated $4.80</em></div>'
            '<div><small>Pages fetched</small><b>1 usage · 1 cost</b></div>'
            '</div>'
        )
        buckets = (
            '<div class="stat-grid">'
            + '<div class="stat" data-org-bucket="matched"><small>Matched</small><b>11,800 tokens</b><span>$4.70 USD · Local and organization records agree</span></div>'
            + '<div class="stat" data-org-bucket="unmatched_external"><small>Unmatched external</small><b>600 tokens</b><span>$0.30 USD · In the organization statement, not in local rows; external use or teammates</span></div>'
            + '<div class="stat" data-org-bucket="delayed"><small>Delayed</small><b>400 tokens</b><span>$0.10 USD · Local usage within the 24h lag window; not missing</span></div>'
            + '</div>'
        )
        if narrow:
            daily = '<div class="org-day-list">'
            for row in ORG_DAYS:
                delay = '<span class="tag">Within 24h lag</span>' if row["delay"] else ""
                def cell(bucket, empty_note):
                    if not bucket:
                        return f'<b>—</b><em>{empty_note}</em>'
                    return f'<b>{org_tokens(bucket[0])}</b><em>${bucket[1]:,.2f} USD</em>'
                daily += (
                    f'<div class="org-day-card" data-org-day="{row["day"]}" data-within-delay="{str(row["delay"]).lower()}">'
                    f'<div class="org-day-head"><b>{row["label"]}</b>{delay}<span class="grow"></span></div>'
                    '<div class="org-day-grid">'
                    f'<div><small>Local measured</small>{cell(row["local"], "None")}</div>'
                    f'<div><small>Organization</small>{cell(row["org"], "None")}</div>'
                    f'<div><small>Matched</small>{cell(row["matched"], "None")}</div>'
                    f'<div><small>Unmatched external</small>{cell(row["unmatched"], "No external use")}</div>'
                    f'<div><small>Delayed</small>{cell(row["delayed"], "No delayed use")}</div>'
                    '</div></div>'
                )
            daily += '</div>'
        else:
            rows = ""
            for row in ORG_DAYS:
                delay = '<span class="tag">Within 24h lag</span>' if row["delay"] else ""
                rows += (
                    f'<tr data-org-day="{row["day"]}" data-within-delay="{str(row["delay"]).lower()}">'
                    f'<td><b>{row["label"]}</b>{delay}</td>'
                    f'<td>{org_cell(row["local"], "None")}</td>'
                    f'<td>{org_cell(row["org"], "None")}</td>'
                    f'<td>{org_cell(row["matched"], "None")}</td>'
                    f'<td>{org_cell(row["unmatched"], "No external use")}</td>'
                    f'<td>{org_cell(row["delayed"], "No delayed use")}</td>'
                    '</tr>'
                )
            daily = (
                '<table class="data-table org-reconcile-table" aria-label="Organization reconciliation by UTC day">'
                '<thead><tr><th scope="col">UTC day</th><th scope="col">Local measured</th><th scope="col">Organization</th>'
                '<th scope="col">Matched</th><th scope="col">Unmatched external</th><th scope="col">Delayed</th></tr></thead>'
                '<tbody>' + rows + '</tbody></table>'
            )
        caveats = '<div class="callout"><b>Caveats</b><ul class="key-list">' + "".join(
            f'<li><span>{caveat}</span></li>' for caveat in ORG_CAVEATS
        ) + '</ul></div>'
        return (
            '<section class="org-section" aria-label="Organization reporting" data-org-billing="connected" data-org-status="connected" data-org-provider="openai" data-org-org-id="org-example-atlas" data-org-label="Atlas Example Org">'
            '<div class="org-head"><h3>Organization reporting</h3><span class="pill good">Connected</span><span class="grow"></span>'
            '<button type="button" class="org-secondary" data-org-reconcile>Reconcile again</button>'
            '<a class="org-danger" href="#usage-org-billing-disconnect" data-org-disconnect>Disconnect</a></div>'
            '<p class="provider-sub">Atlas Example Org · <code>org-example-atlas</code> · Connected 18 Dec 2026 · 09:12 UTC · Last synced 12:04 UTC · Admin API key stored in the system keychain under Orbyn’s org-billing namespace.</p>'
            + facts + buckets
            + '<p class="provider-sub">UTC days, 12–18 Dec 2026 · Windows snap to UTC days; provider reporting can lag by up to 24 hours. Currencies stay separate. Organization-wide spend is never attributed to individual bots or added to local estimates.</p>'
            + '<h3 class="provider-h">By UTC day</h3>' + daily + caveats
            + '</section>'
        )

    def org_connected_content(narrow=False):
        summary = (
            '<div class="summary-strip"><span>Organization <b>Atlas Example Org</b></span><span>Provider <b>OpenAI</b></span>'
            '<span>Window <b>12–18 Dec 2026 UTC</b></span><span>Reconciled <b>12:04 UTC</b></span></div>'
        )
        sub = (
            '<p class="provider-sub">Account billing is the provider’s own reported charges for the selected window. '
            'It is separate from local estimates and is never added to them. Organization reporting is connected for '
            'Atlas Example Org (OpenAI); organization spend is org-wide and never attributed to individual bots.</p>'
        )
        cards = (
            '<div class="stat-grid">'
            + stat("Local measured", "12,200", "USD estimated $4.80 · from request-level evidence, history and imports")
            + stat("Organization statement", "$5.00", "USD · org-wide; never added to local estimates")
            + '</div>'
        )
        table = (
            '<table class="data-table org-billing-table"><thead><tr><th scope="col">Row</th><th scope="col">Amount</th><th scope="col">Handling</th></tr></thead><tbody>'
            '<tr><td><b>Local measured requests</b></td><td>USD estimated $4.80 <small>12,200 tokens</small></td><td>From this device, local history and imported devices. A reported charge replaces the estimate for the same request and is never added. Each currency is shown separately.</td></tr>'
            '<tr><td><b>Organization reporting</b></td><td>$5.00 USD <small>12,400 tokens</small></td><td>' + tag("Connected", "measured") + ' Atlas Example Org · OpenAI. Organization statement kept separate from local estimates and never attributed to individual bots.</td></tr>'
            '</tbody></table>'
        )
        callouts = (
            '<div class="callout warn"><b>Never add a provider statement to local estimates</b><p>A reported charge replaces the estimate for that request only. A separate organization total is never added. Where aggregation prevents exact reconciliation, both sources are shown with a coverage warning instead of one made-up number. Organization statements are org-wide and never allocated to bots or agents.</p></div>'
            '<div class="callout"><b>What is authorized</b><p>Reporting is optional and read-only and can be revoked without affecting chat. Orbyn never stores admin credentials for ordinary use and never allocates team-wide spend to a single bot. Disconnect removes the stored Admin API key and connection metadata; local measured usage, estimates and chat stay.</p></div>'
        )
        return summary + sub + cards + table + org_connected_section(narrow=narrow) + callouts + controls(
            ("Cost", "usage-cost", "primary"), ("Usage overview", "usage-overview"))

    def org_connect_dialog():
        return (
            '<div class="dialog-backdrop"><div class="provider-dialog org-dialog" role="dialog" aria-modal="true" aria-label="Connect OpenAI organization billing" data-org-connect-dialog data-org-provider="openai">'
            '<div class="provider-dialog-head"><h3>Connect OpenAI organization billing</h3></div>'
            '<p>Add a separate Admin API key with organization usage and cost read access. Orbyn keeps it in the system keychain and never shows it again.</p>'
            '<div class="org-form" data-org-connect-form>'
            '<label class="org-field">Provider<select aria-label="Provider" data-org-provider-select><option selected>OpenAI</option><option>Anthropic</option></select>'
            '<small>OpenAI Organization Usage &amp; Costs API · <code>/v1/organization/usage/completions</code> and <code>/v1/organization/costs</code>. Read-only.</small></label>'
            '<label class="org-field">Admin API key<input type="password" placeholder="Paste a separate Admin API key" autocomplete="off" required aria-required="true" data-org-key-input>'
            '<small>Stored only in the system keychain under Orbyn’s org-billing namespace, separate from model keys. Never returned after saving.</small></label>'
            '<details class="org-advanced"><summary>Optional details</summary><div class="org-form">'
            '<label class="org-field">Organization ID<input placeholder="org-example-atlas" autocomplete="off" data-org-org-id-input><small>Sent as the OpenAI-Organization header when set.</small></label>'
            '<label class="org-field">Label<input placeholder="Atlas Example Org" autocomplete="off" data-org-label-input><small>Shown on Account billing.</small></label>'
            '<label class="org-field">Base URL<input placeholder="https://api.openai.com" autocomplete="off" data-org-base-url-input><small>https://, or http:// only for localhost or loopback hosts. No embedded credentials, query or fragment.</small></label>'
            '</div></details>'
            '</div>'
            '<p class="org-dialog-note">Organization reporting is read-only and can be disconnected at any time without affecting chat. Organization-wide spend is never assigned to a single bot.</p>'
            '<div class="provider-dialog-foot"><button type="button" data-dialog-focus>Cancel</button><button type="button" class="primary">Connect OpenAI</button></div>'
            '</div></div>'
        )

    def org_disconnect_dialog():
        return (
            '<div class="dialog-backdrop"><div class="provider-dialog org-dialog" role="dialog" aria-modal="true" aria-label="Disconnect OpenAI organization billing?" data-org-disconnect-dialog data-org-provider="openai">'
            '<div class="provider-dialog-head"><h3>Disconnect OpenAI organization billing?</h3></div>'
            '<p>Remove the Admin API key for <b>Atlas Example Org</b> from the system keychain and delete this connection. Organization statements and reconciliation stop updating.</p>'
            '<ul class="key-list">'
            '<li><span>Local measured usage, estimates and imported history stay on this device.</span></li>'
            '<li><span>Chat and model connections are not affected.</span></li>'
            '<li><span>You can reconnect at any time with a new Admin API key.</span></li>'
            '</ul>'
            '<p class="provider-sub">If the keychain refuses to delete the key, the connection stays listed so you can retry. Nothing is forgotten quietly.</p>'
            '<div class="provider-dialog-foot"><button type="button" data-dialog-focus>Cancel</button><button type="button" class="danger">Disconnect</button></div>'
            '</div></div>'
        )

    def org_dialog_page(key, title, note, content, dialog, narrow=False):
        html = panel(key, title, usage_tabs("usage-billing") + content, "usage") + dialog
        add("Usage", key, title, note, html, narrow=narrow)

    org_disconnected = org_disconnected_section()
    page("usage-org-billing", "Usage · Account billing · Organization reporting",
        """#3917 Organization billing, disconnected entry state (Light/Dark/Dim; narrow in usage-org-billing-narrow), based on usage-billing partial-read. Organization reporting row reads Not connected / Optional organization billing — not connected. Connect OpenAI or Anthropic below; the old “not implemented” copy is removed. Organization reporting section: optional, read-only, kept separate from local estimates, never attributed to bots, separate Admin API key stored in the system keychain. Provider capability cards come from GET /api/usage/billing/org providers: OpenAI Supported — OpenAI Organization Usage & Costs API (requires a separate Admin API key). endpoints /v1/organization/usage/completions and /v1/organization/costs; Anthropic Supported — Anthropic Usage & Cost Analytics API (requires a separate Admin API key). endpoints /v1/organizations/usage_report/messages and /v1/organizations/cost_report; Connect buttons open usage-org-billing-connect with the provider preselected. Other providers (6) are unsupported with exact reasons: DeepSeek, OpenCode, Antigravity, Pi, Cursor (account dashboard billing reads) and Personal subscriptions; unsupported providers never show Connect. Existing summary, Local measured/Account billing cards, partial statement row and callouts unchanged.""",
        billing_page(state="partial_known", org="disconnected", org_section=org_disconnected), active="usage-billing")

    org_connect_dialog_html = org_connect_dialog()
    org_dialog_page("usage-org-billing-connect", "Usage · Account billing · Connect organization",
        """#3917 Connect organization billing dialog over the disconnected Account billing frame (Light/Dark/Dim; narrow in usage-org-billing-connect-narrow). role=dialog aria-modal=true aria-label Connect OpenAI organization billing. Provider select OpenAI (selected) / Anthropic; required Admin API key password field is a separate admin key with organization usage and cost read permissions, stored only in the system keychain under Orbyn’s org-billing namespace, separate from model keys, never returned after saving. Optional details disclosure holds Organization ID (sent as OpenAI-Organization when set), Label (shown on Account billing), Base URL (https remote; http only for localhost/loopback; no embedded credentials, query or fragment). Read-only authority note; Cancel focused and Connect OpenAI. PUT /api/usage/billing/org/{provider} saves key + metadata only and never calls the provider; reconcile afterwards with GET /api/usage/billing/org/{provider}/reconcile. Connect failures show inline error in the dialog and save nothing: invalid_key 400, invalid_input 400 (includes InvalidBaseUrl for base_url and invalid org_id/header), unsupported_provider 400, keychain_unavailable 503, keychain_blocked 409, keychain_failed 500, store_error 500 (rolled back; previous connection intact). Provider auth/forbidden/rate-limit/upstream errors belong to reconcile GET and surface inline in the connected Organization reporting section with Retry, keeping the last successful report and timestamp; a first-load failure shows only connection facts and the error, never $0 or an org total.""",
        billing_page(state="partial_known", org="disconnected", org_section=org_disconnected), org_connect_dialog_html)

    org_connected = org_connected_content()
    page("usage-org-billing-reconcile", "Usage · Account billing · Organization reconciliation",
        """#3917 Connected organization billing reconciliation (Light/Dark/Dim; narrow in usage-org-billing-reconcile-narrow), OpenAI fixture. Summary Organization Atlas Example Org, Provider OpenAI, Window 12–18 Dec 2026 UTC, Reconciled 12:04 UTC. Cards Local measured 12,200 / USD estimated $4.80 and Organization statement $5.00; rows Local measured requests and Organization reporting Connected. Organization section data-org-billing=connected: Atlas Example Org · org-example-atlas · Connected 18 Dec 2026 · 09:12 UTC · Last synced 12:04 UTC; organization tokens 12,400 (input 8,000 · output 3,300 · cache read 1,100 · cache write 0), organization cost $5.00 USD, local 12,200 tokens · 4 requests, pages fetched 1 usage · 1 cost. Buckets Matched 11,800 tokens $4.70 USD, Unmatched external 600 tokens $0.30 USD, Delayed 400 tokens $0.10 USD. Per-UTC-day rows 18–15 Dec: 18 Dec within 24h lag (local 1,200/$0.35, organization 800/$0.25, matched 800/$0.25, delayed 400/$0.10); 17 Dec within 24h lag (local 4,000/$1.50, organization 4,200/$1.60, matched 4,000/$1.50, unmatched 200/$0.10); 16 Dec (both 4,500/$1.95); 15 Dec (local 2,500/$1.00, organization 2,900/$1.20, matched 2,500/$1.00, unmatched 400/$0.20). Caveats: statements kept strictly separate and never summed into local totals; organization-wide spend never allocated to bots/agents; local measured includes all local provider-family requests incl. personal/subscription use; OpenAI token counts reflect /v1/organization/usage/completions while /v1/organization/costs covers all OpenAI endpoints; local usage inside the 24h lag is delayed, not missing. Conditional caveats (settled UTC day local exceeds organization; statement truncated at page cap) specified in the brief. Actions Reconcile again and Disconnect. Reconcile GET errors surface inline in Organization reporting: ProviderAuth 401 -> 502 org_billing_auth_failed; other ProviderAuth -> 502 org_billing_forbidden (offer Update Admin API key via PUT); ProviderRateLimited -> 429 org_billing_rate_limited (Retry); ProviderUpstream -> 502 org_billing_upstream_error (Retry); not_connected 404 -> disconnected state; key_binding_mismatch 409, keychain_unavailable 503, keychain_blocked 409, keychain_failed 500 -> Needs attention with Reconnect/Disconnect; invalid_input 400 includes InvalidWindow/base_url; store_error 500; unsupported_provider 400 shows capability reason. Keep last successful report and timestamp on failure; first-load failure shows no statement, buckets or $0, only connection facts + error + Retry. Organization spend is never added to local totals or attributed to bots; currencies stay separate.""",
        org_connected, active="usage-billing")

    org_disconnect_dialog_html = org_disconnect_dialog()
    org_dialog_page("usage-org-billing-disconnect", "Usage · Account billing · Disconnect organization",
        """#3917 Disconnect confirmation dialog over the connected reconciliation frame (Light/Dark/Dim; narrow in usage-org-billing-disconnect-narrow). role=dialog aria-modal=true aria-label Disconnect OpenAI organization billing?. Body: Remove the Admin API key for Atlas Example Org from the system keychain and delete this connection. Organization statements and reconciliation stop updating. Bullets: local measured usage, estimates and imported history stay on this device; chat and model connections are not affected; reconnect anytime with a new Admin API key. If keychain deletion fails, the connection stays listed so the person can retry; nothing is forgotten quietly. Footer Cancel (focused) and danger Disconnect. DELETE /api/usage/billing/org/{provider} removes the keychain key and connection metadata; success returns to usage-org-billing Not connected with local history untouched; failure keeps the connection with an error and retry.""",
        org_connected, org_disconnect_dialog_html)

    page("usage-org-billing-narrow", "Usage · Account billing · Organization reporting · narrow",
        """Narrow 420 px disconnected organization billing based on usage-billing-narrow (connected-zero Cursor statement base): same organization reporting section, supported provider cards with Connect OpenAI/Connect Anthropic, unsupported details and copy; cards, endpoints, buttons and summary wrap; no sideways scroll; Light/Dark/Dim.""",
        billing_page(state="connected_zero", org="disconnected", org_section=org_disconnected), narrow=True, active="usage-billing")

    org_dialog_page("usage-org-billing-connect-narrow", "Usage · Account billing · Connect organization · narrow",
        """Narrow 420 px connect dialog over the narrow disconnected frame: provider select, required Admin API key password field and Optional details disclosure stack vertically; footer Cancel/Connect OpenAI wrap and stay reachable; same copy and hooks as usage-org-billing-connect; no sideways scroll; Light/Dark/Dim.""",
        billing_page(state="connected_zero", org="disconnected", org_section=org_disconnected), org_connect_dialog_html, narrow=True)

    page("usage-org-billing-reconcile-narrow", "Usage · Account billing · Organization reconciliation · narrow",
        """Narrow 420 px connected reconciliation: summary, cards, facts and Matched/Unmatched external/Delayed buckets stack (2-col/cards); by UTC day renders as org-day-card list with the same 18–15 Dec values and Within 24h lag markers; caveats and Reconcile again/Disconnect wrap; no horizontal table scroll and no sideways page scroll; same copy and hooks as usage-org-billing-reconcile; Light/Dark/Dim.""",
        org_connected_content(narrow=True), narrow=True, active="usage-billing")

    org_dialog_page("usage-org-billing-disconnect-narrow", "Usage · Account billing · Disconnect organization · narrow",
        """Narrow 420 px disconnect dialog over the narrow reconciliation frame: title, body, bullets and keychain-failure note wrap; Cancel and danger Disconnect stack and stay reachable; same copy and hooks as usage-org-billing-disconnect; no sideways scroll; Light/Dark/Dim.""",
        org_connected_content(narrow=True), org_disconnect_dialog_html, narrow=True)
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
    accounts_overview_narrow = (
        """<h3 class="provider-h">Accounts</h3>"""
        + """<p class="provider-sub">Tokens and cost by provider account. Each engine family keeps its accounts apart; accounts are never combined across providers or currencies.</p>"""
        + """<div class="summary-strip"><span>Families <b>6</b></span><span>Accounts <b>8</b></span><span>Currencies <b>USD</b></span><span>Coverage notes <b>0</b></span></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Claude</h3><small>5,750,000 tokens · 2 accounts · 2 models</small></div><div class="usage-family-totals"><span>USD est <b>$9.50</b></span></div></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Codex</h3><small>4,200,000 tokens · 2 accounts · 1 model</small></div><div class="usage-family-totals"><span>USD est <b>$4.90</b></span></div></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>OpenCode</h3><small>1,100,000 tokens · 1 account · 1 model</small></div><div class="usage-family-totals"><span>USD est <b>$0.90</b></span></div></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Grok</h3><small>900,000 tokens · 1 account · 1 model</small></div><div class="usage-family-totals"><span>USD est <b>$1.35</b></span></div></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Grok Build (Cursor)</h3><small>650,000 tokens · 1 account · 1 model</small></div><div class="usage-family-totals"><span>Unpriced <b>650,000</b> tokens · <b>$5.00 billed · partial</b></span></div></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Pi</h3><small>450,000 tokens · 1 account · 1 model</small></div><div class="usage-family-totals"><span>Unpriced <b>450,000</b> tokens</span></div></div>"""
        + """<p class="provider-sub">Default mock: 6 families · 8 accounts · USD · 0 coverage notes; every row No caveat; no fold. Rich states (EUR, reported, unknown, $0.00, Unavailable, Show all 5 accounts) are in usage-accounts. App narrow uses the existing .usage-table horizontal scroll for the Accounts table; overview keeps its compact rows.</p>"""
    )
    narrow = (
        """<div class="summary-strip"><span>Window <b>8–14 Dec 2026</b></span><span>Last refresh <b>11:58</b></span></div>"""
        + """<div class="stat-grid">"""
        + stat("Processed tokens", """1,200""", """Measured · 1 request""")
        + stat("Estimated cost", """$16.65""", """API estimate · some usage is unpriced""")
        + stat("Account statement", """$5.00""", """Partial read; reported events only""")
        + stat("Cache hits", """60%""", """Reads ÷ (uncached + reads + writes)""")
        + """</div>"""
        + """<div class="reading"><div class="reading-main"><b>Input</b><small>Uncached 400 · cache read 600 · cache write Unavailable (not reported)</small></div><div class="reading-value">1,000</div></div>"""
        + """<div class="reading"><div class="reading-main"><b>Output</b><small>Includes 50 reasoning tokens; do not add again</small></div><div class="reading-value">200</div></div>"""
        + line("Provider · Extended-context reasoning model (atlas-coder-2-long)", "1,284 processed tokens", "Details", "usage-cost")
        + """<div class="callout"><b>Long labels wrap before the value</b><p>Model names and provider labels wrap inside their own column; values stay aligned and nothing scrolls sideways. Tabs scroll in one row; tiles stack two across.</p></div>"""
        + accounts_overview_narrow
        + agents_overview_narrow
        + controls(("Cost", "usage-cost", "primary"), ("Limits", "usage-limits"), ("Composer meter", "chat-context-usage"), ("Accounts", "usage-accounts"))
    )
    page("usage-overview-narrow", "Usage · Narrow",
        """Narrow layout: tiles stack two across, long model labels wrap before the value, tabs scroll in one row, and no content clips or scrolls sideways.""", narrow, narrow=True, active="usage-overview")

    # ---------------------------------------------------------------- Accounts breakdown (Pass 628 / Round 19; W3 exact rich fixture)
    def acct_models(count, names, full):
        chips = "".join(f"""<span class="chip">{n}</span>""" for n in names)
        more = f"""<span class="usage-more">+{count - len(names)} more</span>""" if count > len(names) else ""
        return f"""<div class="usage-models" title="{full}" aria-label="Models: {full}"><span class="usage-model-count">{count} model{'s' if count != 1 else ''}</span>{chips}{more}</div>"""

    def acct_cost(est=None, rep=None, unpriced=None, unavailable=False):
        out = []
        if est: out.append(f"""<div>{tag('Estimated', 'estimated')} <b>{est}</b></div>""")
        if rep: out.append(f"""<div>{tag('Reported', 'reported')} <b>{rep}</b></div>""")
        if unpriced: out.append(f"""<div>{tag('Unpriced', 'unknown')} <small>{unpriced}</small></div>""")
        if unavailable: out.append(f"""<div>{tag('Unavailable', 'unavailable')} <small>No rate card or reported charge in this window</small></div>""")
        return "".join(out) if out else tag("Unavailable", "unavailable") + """<small>No rate card or reported charge in this window</small>"""

    def acct_row(engine, alias, total, processed_small, cache_bold, cache_small, cost_html, models_html, coverage_html):
        return f"""<tr data-engine="{engine}" data-account="{alias}"><td><b>{alias}</b><small>{engine} account</small></td><td><b>{total}</b><small>{processed_small}</small></td><td><b>{cache_bold}</b><small>{cache_small}</small></td><td>{cost_html}</td><td>{models_html}</td><td>{coverage_html}</td></tr>"""

    agents_wide = (
        """<section class="usage-section" id="usage-agents" aria-label="By agent" data-usage-agents="true"><div class="callout"><b>By agent</b><p>""" + AGENTS_SUB + """</p></div>"""
        + """<div class="summary-strip usage-summary-strip"><span>Agents <b>5</b></span><span>Unattributed <b>2 requests</b></span><span>Currencies <b>EUR, USD</b></span><span>Coverage notes <b>6</b></span></div>"""
        + """<table class="data-table usage-agent-table" aria-label="Usage by agent"><thead><tr><th scope="col">Agent</th><th scope="col">Processed tokens</th><th scope="col">Cache</th><th scope="col">Cost</th><th scope="col">Activity</th><th scope="col">Models</th><th scope="col">Coverage</th></tr></thead><tbody>"""
        + """<tr data-agent="Chief of Staff"><td><b>Chief of Staff</b><small>Claude · 2 accounts</small></td><td><b>1,200,000</b><small>Input 300,000 · Output 100,000</small></td><td><b>700,000 read</b><small>63.64% hit · 100,000 write</small></td><td><b>$1.20 USD</b><small>Estimated · USD</small><br><b>$1.05 USD</b><small>Reported · USD</small></td><td><b>4 steps</b><small>2 turns · 1 thread</small></td><td><b>4 models</b><small>claude-sonnet-4-5, claude-opus-4-1, claude-haiku-4-5 +1 more</small></td><td><span class="tag measured">No caveat</span></td></tr>"""
        + """<tr data-agent="U2 · Builder"><td><b>U2 · Builder</b><small>Codex · 1 account</small></td><td><b>500,000</b><small>Input 150,000 · Output 80,000</small></td><td><b>270,000 read</b><small>50% hit</small></td><td><b>€0.42 EUR</b><small>Estimated · EUR only</small></td><td><b>3 steps</b><small>1 turn · 1 thread</small></td><td><b>1 model</b><small>claude-sonnet-4-5</small></td><td><span class="tag measured">No caveat</span></td></tr>"""
        + """<tr data-agent="U4 · Researcher"><td><b>U4 · Researcher</b><small>Pi · 1 account</small></td><td><b>50,000</b><small>Input 0 · Output 0<br>50,000 tokens with an unknown split · counted in total, not in input</small></td><td><b>0 read</b><small>Unknown hit</small></td><td><b>Unpriced</b><small>50,000 tokens with no rate or reported charge</small></td><td><b>1 step</b><small>1 turn · 1 thread</small></td><td><b>Unavailable</b><small>no model attribution</small></td><td><span class="tag unknown">Coverage</span><small>50,000 tokens have an unknown split; counted in total, not in input.</small></td></tr>"""
        + """<tr data-agent="U1 · Triage"><td><b>U1 · Triage</b><small>Claude · 1 account</small></td><td><b>10</b><small>Input 0 · Output 0</small></td><td><b>0 read</b><small>Unknown hit</small></td><td><b>$0.00 USD</b><small>Estimated · USD</small><br><b>$0.00 USD</b><small>Reported · USD</small></td><td><b>1 step</b><small>Turns/threads Unknown</small></td><td><b>1 model</b><small>claude-haiku-4-5</small></td><td><span class="tag unknown">Coverage</span><small>1 counted request has no run or thread attribution; turns and threads are Unknown.</small></td></tr>"""
        + """<tr data-agent="U5 · Reviewer"><td><b>U5 · Reviewer</b><small>Codex · 1 account</small></td><td><b>10</b><small>Input 10 · Output 0</small></td><td><b>0 read</b><small>0% hit</small></td><td><b>Unavailable</b><small>No rate card or reported charge in this window</small></td><td><b>1 step</b><small>1 turn · 1 thread</small></td><td><b>1 model</b><small>gpt-5.2-codex</small></td><td><span class="tag measured">No caveat</span></td></tr>"""
        + """<tr data-agent="Unattributed" data-unattributed><td><b>Unattributed</b><small>No bot identity · kept separate</small></td><td><b>75,000</b><small>Input 20,000 · Output 10,000<br>45,000 tokens with no rate or reported charge</small></td><td><b>0 read</b><small>Unknown hit</small></td><td><b>Unpriced</b><small>75,000 tokens with no rate or reported charge</small></td><td><b>2 steps</b><small>Turns/threads Unknown</small></td><td><b>1 model</b><small>gpt-5.2-codex</small></td><td><span class="tag unknown">Coverage</span><small>1 counted request has no run or thread attribution; turns and threads are Unknown.</small></td></tr>"""
        + """</tbody></table>"""
        + """<div class="callout"><b>By agent covers effective local request rows</b><p>Rows counted under a parent, local history, or account billing are not added; unattributed requests stay in their own row and are never folded into a bot. Aggregated local history and stored run usage without request rows are not attributed to an agent. No Show older / no pagination — rows are aggregate.</p><p>Empty: No agent-attributed local request rows in this window. Peer device selected: Agent usage is local: imported device snapshots carry no bot attribution.</p></div>"""
        + """<div class="callout"><b>Activity, turns and threads</b><p>Activity shows steps, turns and threads from counted rows. When some counted rows lack run/thread attribution, turns and threads read Unknown (never 0) with the coverage note “N counted requests have no run or thread attribution; turns and threads are Unknown.” Sorting: known agents by tokens desc then label; Unattributed always last.</p></div>"""
        + controls(("Usage overview", "usage-overview", "primary"), ("Accounts", "usage-accounts"), ("Cost", "usage-cost"), ("Coverage", "usage-coverage")) + """</section>"""
    )
    page("usage-agents", "Usage · By agent",
        """Round-23 Pass 632 design-ahead (W3 proposal; landing now; exact values/captures/hash after): **By agent** section inside Tokens overview, after Accounts and before Coverage (active tab Tokens; no new tab; four readings unchanged); heading By agent; sub “Effective local request rows grouped by Crew agent. Unattributed requests stay in their own row and are never folded into a bot; parent, history and account-billing overlaps are not added.”; summary Agents 5 · Unattributed 2 requests · Currencies EUR, USD · Coverage notes 6; table aria-label Usage by agent; rows tr[data-agent][data-unattributed]; columns Agent | Processed tokens | Cache | Cost | Activity | Models | Coverage; rich fixture: Chief 1,200,000 (USD Est $1.20 + Reported $1.05; 4 models; 4 steps · 2 turns · 1 thread), U2 500,000 (€0.42 EUR only; 3 steps · 1 turn · 1 thread), U4 50,000 (unknown/unpriced; models Unavailable; 1 step; turns/threads Unknown + coverage), U1 10 tokens ($0.00 Reported + Estimated; 1 step; Unknown + coverage), U5 10 tokens (Unavailable, no rate/charge; 0% hit; 1 step · 1 turn · 1 thread; No caveat), Unattributed 75,000 unpriced (2 steps; Unknown; gpt-5.2-codex; coverage); Unattributed always last; no Show older; local only (peer device copy); empty copy; definitions callout. Update usage-overview/-narrow compact section + By agent control; usage-cost/limits/coverage/session unchanged. Source: W3 message; align on landed hash/captures. Light/Dark/Dim + narrow; capture pending.""",
        agents_wide)
    page("usage-agents-narrow", "Usage · By agent · narrow",
        """Narrow 420 px By agent: heading/sub/summary stack; each agent is a card with the same grammar (Agent · engines/accounts; processed/input/output; cache/hit/write; per-currency Estimated/Reported/Unpriced/Unavailable; activity steps/turns/threads or Unknown; models; coverage / No caveat); Unattributed last and separate; no Show older; no sideways scroll. Design-ahead W3; capture pending.""",
        agents_overview_narrow + """<div class="callout"><b>By agent (narrow)</b><p>Same rows and honesty as desktop; Unattributed always last; turns/threads Unknown where counted rows lack run/thread attribution; no pagination.</p></div>""", narrow=True)

    accounts_wide = (
        """<div class="summary-strip"><span>Families <b>3</b></span><span>Accounts <b>7</b></span><span>Currencies <b>EUR, USD</b></span><span>Coverage notes <b>3</b></span></div>"""
        + """<h3 class="provider-h">Accounts</h3>"""
        + """<p class="provider-sub">Tokens and cost by provider account. Each engine family keeps its accounts apart; accounts are never combined across providers or currencies.</p>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Claude</h3><span class="grow"></span><small>1,750,000 tokens · 5 accounts · 4 models</small></div>"""
        + """<div class="usage-family-totals"><span>EUR Estimated <b>€0.42</b></span><span>USD Estimated <b>$1.20</b></span><span>USD Reported <b>$1.05</b></span><span><b>50,000</b> tokens with no rate or reported charge</span><span><b>1</b> cost unavailable</span></div>"""
        + """<p class="provider-sub">Engine notes: Two legacy rows carry unavailable attribution.</p>"""
        + """<table class="data-table usage-account-table" aria-label="Accounts for Claude"><thead><tr><th scope="col">Account</th><th scope="col">Processed tokens</th><th scope="col">Cache</th><th scope="col">Cost</th><th scope="col">Models</th><th scope="col">Coverage</th></tr></thead><tbody>"""
        + acct_row("Claude", "claude-work", "1,200,000", "Input 300,000 · Output 100,000<br>20,000 reasoning · included in output, not added again", "700,000 read", "63.64% hit · 100,000 write", acct_cost("$1.20 USD", "$1.05 USD"), acct_models(4, ["claude-sonnet-4-5", "claude-opus-4-1", "claude-haiku-4-5"], "claude-sonnet-4-5, claude-opus-4-1, claude-haiku-4-5, claude-sonnet-4-6"), """<span class="tag reported">Coverage</span><small>Account rate card version changed mid-window.</small>""")
        + acct_row("Claude", "claude-personal", "500,000", "Input 200,000 · Output 50,000", "250,000 read", "55.56% hit", acct_cost("€0.42 EUR"), acct_models(1, ["claude-opus-4-1"], "claude-opus-4-1"), """<span class="tag estimated">Engine notes</span><small title="Two legacy rows carry unavailable attribution.">1 engine note · see Coverage &amp; partial history</small>""")
        + acct_row("Claude", "claude-legacy", "50,000", "Input 0 · Output 0<br>50,000 tokens with an unknown split · counted in total, not in input", "0 read", "Unknown hit", acct_cost(unpriced="50,000 tokens with no rate or reported charge"), """<span class="tag unavailable">Unavailable</span><small>no model attribution</small>""", """<span class="tag estimated">Engine notes</span><small title="Two legacy rows carry unavailable attribution.">1 engine note · see Coverage &amp; partial history</small>""")
        + acct_row("Claude", "claude-bonus", "0", "Input 0 · Output 0", "0 read", "0% hit", acct_cost("$0.00 USD", "$0.00 USD"), acct_models(1, ["claude-haiku-4-5"], "claude-haiku-4-5"), """<span class="tag estimated">Engine notes</span><small title="Two legacy rows carry unavailable attribution.">1 engine note · see Coverage &amp; partial history</small>""")
        + """</tbody></table>"""
        + """<div class="usage-cap"><span>Showing 4 of 5 accounts; the hidden account (claude-dormant · 0 tokens · Unavailable) is still counted in family totals; no account is dropped.</span><button type="button" aria-expanded="false" aria-controls="claude-accounts">Show all 5 accounts</button></div></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Codex</h3><span class="grow"></span><small>2,300,000 tokens · 2 accounts · 1 model</small></div>"""
        + """<div class="usage-family-totals"><span>USD Estimated <b>$2.10</b></span><span>USD Reported <b>—</b></span><span><b>900,000</b> tokens with no rate or reported charge</span></div>"""
        + """<table class="data-table usage-account-table" aria-label="Accounts for Codex"><thead><tr><th scope="col">Account</th><th scope="col">Processed tokens</th><th scope="col">Cache</th><th scope="col">Cost</th><th scope="col">Models</th><th scope="col">Coverage</th></tr></thead><tbody>"""
        + acct_row("Codex", "codex", "1,400,000", "Input 400,000 · Output 200,000", "800,000 read", "66.67% hit", acct_cost("$2.10 USD"), acct_models(1, ["gpt-5.2-codex"], "gpt-5.2-codex"), """<span class="tag measured">No caveat</span><small>none reported for this account</small>""")
        + acct_row("Codex", "linux-ws", "900,000", "Input 300,000 · Output 100,000", "500,000 read", "62.50% hit", acct_cost(unpriced="900,000 tokens with no rate or reported charge"), acct_models(1, ["gpt-5.2-codex"], "gpt-5.2-codex"), """<span class="tag reported">Coverage</span><small>No price sheet for this account.</small>""")
        + """</tbody></table></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>OpenCode</h3><span class="grow"></span><small>0 accounts · no account rows in scope</small></div><p class="provider-sub">No account breakdown is reported for this engine.</p></div>"""
        + """<div class="callout"><b>Cost labels and currencies</b><ul class="key-list"><li><span><b>Estimated</b> is the rate-card estimate; <b>Reported</b> is the provider’s own charge. Both are shown when present and <b>never added</b>; reported replaces only its own estimate. A real measured zero renders <code>$0.00</code> with its label (claude-bonus shows both $0.00 labels).</span></li><li><span><b>Unpriced</b> appears with <code>N tokens with no rate or reported charge</code> when <code>unpriced_tokens &gt; 0</code>; never shown as $0.00. <b>Unavailable</b> means no rate card or reported charge in this window — also never $0.00 (claude-dormant).</span></li><li><span><b>Currencies are never combined:</b> EUR and USD keep separate subtotals (<code>costs_by_currency</code>); no summed cross-currency total is shown.</span></li></ul></div>"""
        + """<div class="callout"><b>Account rows, cache and coverage</b><ul class="key-list"><li><span><b>Account:</b> raw alias; empty alias reads <b>Default account</b>; the small label is <code>{engine} account</code>. Accounts are kept apart per engine family, never combined across providers.</span></li><li><span><b>Processed tokens:</b> bold total; <code>Input X · Output Y</code>; reasoning when &gt; 0 reads <code>N reasoning · included in output, not added again</code>; unknown split when &gt; 0 reads <code>N tokens with an unknown split · counted in total, not in input</code> (claude-legacy: Input 0 · Output 0 + 50,000 unknown split).</span></li><li><span><b>Cache:</b> bold <code>N read</code>; <code>{hit} hit</code> where hit = reads ÷ (uncached input + reads + writes); <code>· N write</code> only when writes &gt; 0; a measured 0% stays <code>0% hit</code>; <code>Unknown hit</code> when there is no denominator (claude-legacy: 0 read · Unknown hit).</span></li><li><span><b>Coverage:</b> account notes → <code>Coverage</code> + first note (+ <code>+N more</code> when more); engine notes fallback → <code>Engine notes</code> + <code>N engine notes · see Coverage &amp; partial history</code>; <code>No caveat</code> + <code>none reported for this account</code>. AccountUsage.coverage is always [] from Rust today, so account notes in this rich fixture are test-fixture states; the Claude engine note is counted once even though it applies to several accounts.</span></li><li><span><b>Fold:</b> sorted by tokens desc then alias; top <b>4 accounts per engine</b>, button <code>Show all N accounts</code> / <code>Show fewer accounts</code> (<code>aria-expanded</code>, <code>aria-controls</code> → table id). Models: <code>N models</code> + first 3 names + <code>+N more</code> (full list in title/aria-label); empty models → <code>Unavailable</code> + <code>no model attribution</code> (claude-legacy). Coverage: first note + <code>+N more</code>; full notes in title. Empty scope: <code>No account breakdown is reported for this scope. Accounts appear when a provider or stored history records them; the token and cost totals above are unchanged.</code>; engine with none: <code>No account breakdown is reported for this engine.</code> (OpenCode).</span></li></ul></div>"""
        + controls(("Usage overview", "usage-overview", "primary"), ("Cost", "usage-cost"), ("Account billing", "usage-billing"), ("Coverage & partial history", "usage-coverage"), ("Narrow accounts", "usage-accounts-narrow"))
    )
    page("usage-accounts", "Usage · Accounts",
        """Round 19 — **Accounts section inside the Tokens overview** (active Tokens / usage-overview; NOT a fifth reading or new tab; rendered only when metric === "tokens", not Cost). W3 landed copy/DOM (fe5b6c4c0) reflected: section#usage-accounts.usage-section[aria-label="Accounts"][data-usage-accounts="true"]; heading Accounts; W3 sub; summary strip Families/Accounts/Currencies/Coverage notes; family heading nameOf(engine) + {tokens} tokens · {n} accounts · {m} models; table aria-label="Accounts for {engine}"; rows tr[data-engine][data-account]; columns Account | Processed tokens | Cache | Cost | Models | Coverage; account small {engine} account; Input X · Output Y; reasoning/unknown notes; cache N read + hit % + write only >0 (0% hit stays 0%; Unknown hit when no denominator); cost per currency with Estimated/Reported labels, both shown never added; Unpriced + N tokens with no rate or reported charge; Unavailable + No rate card or reported charge in this window (never $0.00); real zero $0.00; models N models + first 3 + +N more (full list title/aria-label); Unavailable + no model attribution when empty; coverage Coverage/Engine notes/No caveat; fold top 4 sorted tokens desc then alias + Show all N accounts/Show fewer accounts (aria-expanded/aria-controls); empty scope/engine copy exact. **Exact rich fixture values from UsageAccounts.test.tsx (W3 sent):** Claude 1,750,000 tokens · 5 accounts · 4 models — claude-work 1,200,000 (Input 300,000 · Output 100,000; 20,000 reasoning; 700,000 read, 100,000 write; 63.64% hit; Estimated $1.20 USD + Reported $1.05 USD; 4 models claude-sonnet-4-5/claude-opus-4-1/claude-haiku-4-5 +1 more claude-sonnet-4-6; account Coverage note Account rate card version changed mid-window.), claude-personal 500,000 (200k/50k; 250,000 read; 55.56% hit; Estimated €0.42 EUR only; claude-opus-4-1; Engine notes), claude-legacy 50,000 (Input 0 · Output 0; 50,000 unknown split; 0 read · Unknown hit; Unpriced 50,000; models Unavailable/no model attribution; Engine notes), claude-bonus 0 (Input 0 · Output 0; 0 read · 0% hit; Estimated $0.00 USD + Reported $0.00 USD measured zero; claude-haiku-4-5; Engine notes), hidden claude-dormant 0 (no costs → Unavailable + No rate card or reported charge in this window; claude-sonnet-4-5; Engine notes) → Showing 4 of 5 accounts + Show all 5 accounts; engine note “Two legacy rows carry unavailable attribution.”; Codex 2,300,000 tokens · 2 accounts · 1 model — codex 1,400,000 (400k/200k; 800,000 read; 66.67% hit; Estimated $2.10 USD; gpt-5.2-codex; No caveat), linux-ws 900,000 (300k/100k; 500,000 read; 62.50% hit; Unpriced 900,000; gpt-5.2-codex; account Coverage note No price sheet for this account.); summary Families 3 · Accounts 7 · Currencies EUR, USD · Coverage notes 3 (1 engine note counted once + 2 account notes); OpenCode 0 accounts retained for the empty-engine state (copy exact; rich fixture itself has 2 families). App default mock values shown in usage-overview/narrow. Narrow: app uses .usage-table horizontal scroll; usage-accounts-narrow keeps stacked cards as design proposal/follow-up (W3 known gap 7; lead/W8 decide). usage-cost/billing/coverage/session/limits unchanged; no tab change; no new contract/route/TS (EngineUsage.accounts: AccountUsage[]).""", accounts_wide, active="usage-overview")

    accounts_narrow = (
        """<div class="summary-strip"><span>Families <b>3</b></span><span>Accounts <b>7</b></span><span>Currencies <b>EUR, USD</b></span><span>Coverage notes <b>3</b></span></div>"""
        + """<h3 class="provider-h">Accounts</h3>"""
        + """<p class="provider-sub">Tokens and cost by provider account. Each engine family keeps its accounts apart; accounts are never combined across providers or currencies.</p>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Claude</h3><small>1,750,000 tokens · 5 accounts · 4 models</small></div><div class="usage-family-totals"><span>EUR est <b>€0.42</b></span><span>USD est <b>$1.20</b></span><span>USD reported <b>$1.05</b></span><span><b>50,000</b> unpriced</span></div><p class="provider-sub">Engine notes: Two legacy rows carry unavailable attribution.</p>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>claude-work</b><small>Claude account</small></div><p><b>1,200,000</b> processed · Input 300,000 · Output 100,000</p><small>20,000 reasoning · included in output, not added again<br>700,000 read · 63.64% hit · 100,000 write</small><p><b>Estimated $1.20 USD</b> · <b>Reported $1.05 USD</b> (never added)</p><div class="usage-models" title="claude-sonnet-4-5, claude-opus-4-1, claude-haiku-4-5, claude-sonnet-4-6" aria-label="Models: claude-sonnet-4-5, claude-opus-4-1, claude-haiku-4-5, claude-sonnet-4-6"><span class="usage-model-count">4 models</span><span class="chip">claude-sonnet-4-5</span><span class="chip">claude-opus-4-1</span><span class="chip">claude-haiku-4-5</span><span class="usage-more">+1 more</span></div><small>Coverage · Account rate card version changed mid-window.</small></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>claude-personal</b><small>Claude account</small></div><p><b>500,000</b> processed · Input 200,000 · Output 50,000</p><small>250,000 read · 55.56% hit</small><p><b>Estimated €0.42 EUR</b> (EUR kept separate from USD)</p><div class="usage-models"><span class="usage-model-count">1 model</span><span class="chip">claude-opus-4-1</span></div><small>Engine notes · 1 engine note · see Coverage &amp; partial history</small></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>claude-legacy</b><small>Claude account</small></div><p><b>50,000</b> processed · Input 0 · Output 0 · 50,000 tokens with an unknown split · counted in total, not in input</p><small>0 read · Unknown hit</small><p><b>Unpriced</b> · 50,000 tokens with no rate or reported charge (not $0.00)</p><div class="usage-models"><span class="tag unavailable">Unavailable</span><small>no model attribution</small></div><small>Engine notes · 1 engine note · see Coverage &amp; partial history</small></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>claude-bonus</b><small>Claude account</small></div><p><b>0</b> processed · Input 0 · Output 0</p><small>0 read · 0% hit</small><p><b>Estimated $0.00 USD</b> · <b>Reported $0.00 USD</b> (real measured zero)</p><div class="usage-models"><span class="usage-model-count">1 model</span><span class="chip">claude-haiku-4-5</span></div><small>Engine notes · 1 engine note · see Coverage &amp; partial history</small></div>"""
        + """<div class="usage-cap"><span>Showing 4 of 5 accounts; the hidden account (claude-dormant · 0 tokens · Unavailable) is counted in totals.</span><button type="button">Show all 5 accounts</button></div></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>Codex</h3><small>2,300,000 tokens · 2 accounts · 1 model</small></div><div class="usage-family-totals"><span>USD est <b>$2.10</b></span><span><b>900,000</b> unpriced</span></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>codex</b><small>Codex account</small></div><p><b>1,400,000</b> processed · Input 400,000 · Output 200,000</p><small>800,000 read · 66.67% hit</small><p><b>Estimated $2.10 USD</b> · reported —</p><div class="usage-models"><span class="usage-model-count">1 model</span><span class="chip">gpt-5.2-codex</span></div><small>No caveat · none reported for this account</small></div>"""
        + """<div class="usage-account-card"><div class="usage-account-head"><b>linux-ws</b><small>Codex account</small></div><p><b>900,000</b> processed · Input 300,000 · Output 100,000</p><small>500,000 read · 62.50% hit</small><p><b>Unpriced</b> · 900,000 tokens with no rate or reported charge (not $0.00)</p><div class="usage-models"><span class="usage-model-count">1 model</span><span class="chip">gpt-5.2-codex</span></div><small>Coverage · No price sheet for this account.</small></div></div>"""
        + """<div class="usage-family"><div class="usage-family-head"><h3>OpenCode</h3><small>0 accounts</small></div><p class="provider-sub">No account breakdown is reported for this engine.</p></div>"""
        + """<div class="callout"><b>Unknown, Unpriced, Unavailable and zero</b><p>Unpriced counts tokens with no rate or reported charge (never $0.00). Unavailable means no rate card or reported charge in this window (also not $0.00); a real zero renders $0.00 with its label (claude-bonus shows both $0.00 labels). Estimated and Reported are both shown when present and never added; EUR and USD stay separate. Coverage / Engine notes / No caveat show coverage honestly; the engine note is counted once in Coverage notes even when it applies to several accounts.</p></div>"""
        + controls(("Usage overview", "usage-overview", "primary"), ("Cost", "usage-cost"), ("Coverage", "usage-coverage"), ("Accounts detail", "usage-accounts"))
    )
    page("usage-accounts-narrow", "Usage · Accounts · Narrow",
        """Narrow Accounts section: same heading/sub/summary/family rows and empty engine state with W3 exact rich fixture values (Claude 1,750,000 · 5 accounts: claude-work, claude-personal, claude-legacy, claude-bonus, hidden claude-dormant; Codex 2,300,000 · 2 accounts: codex, linux-ws; OpenCode 0 accounts); per-account cards stack the same copy (alias + {engine} account; processed total + Input/Output/reasoning/unknown; N read + hit % + write only >0; Estimated/Reported per currency; Unpriced/Unavailable/$0.00 honesty; models count + first 3 + +N more or Unavailable/no model attribution; Coverage/Engine notes/No caveat), 4-of-5 fold + Show all 5 accounts. **App narrow currently uses the existing .usage-table horizontal scroll + wrapped .usage-data-table cells (W3 known gap 7); this stacked card layout is the design proposal for a follow-up CSS change — align to W3/QA capture or keep as proposal per lead.** No sideways page scroll; no tab change.""", accounts_narrow, narrow=True, active="usage-overview")

    # ---------------------------------------------------------------- Composer context meter versus cumulative usage
    chat_live = chat("chat-live")
    assert """<div class="composer ">""" in chat_live
    ring = (
        """<button type="button" class="context-meter" aria-expanded="true" aria-controls="context-usage-pop" """
        """aria-label="Context 34% used, 43,520 of 128,000 tokens; session 8,049,685 tokens">"""
        """<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">"""
        """<circle cx="12" cy="12" r="9.75" pathLength="100"></circle><circle cx="12" cy="12" r="9.75" pathLength="100" stroke-dasharray="34 100"></circle></svg>"""
        """<span>Context <b>34%</b></span></button>"""
    )
    popover = (
        """<div class="context-pop" id="context-usage-pop" role="region" aria-label="Context and session usage">"""
        """<div class="context-row">"""
        """<div class="context-row-head"><b>Context window</b><strong>34%</strong></div>"""
        """<p class="context-row-detail">43,520 of 128,000 tokens · Current prompt and conversation, not spend</p>"""
        """<div class="context-row-actions"><button type="button" class="context-pop-btn">Compact conversation</button></div>"""
        """</div>"""
        """<div class="context-row">"""
        """<div class="context-row-head"><b>Session usage</b></div>"""
        """<p class="context-row-detail">8,049,685 tokens · 85.87% cache hit · ~65 tok/s · 6 turns · 141 steps</p>"""
        """<small>Cumulative across all model calls, including cache reads and output; missing data stays Unknown, never 0.</small>"""
        """</div>"""
        """<div class="context-pop-foot">""" + link("Open Usage", "usage-session", "context-pop-link") + """</div>"""
        """</div>"""
    )
    tools_head, tools_sep, tools_tail = chat_live.partition("""<div class="tools">""")
    assert tools_sep
    tools_tail = tools_tail.replace("""<span class="grow"></span>""", """<span class="grow"></span>""" + ring + popover, 1)
    chat_live = tools_head + tools_sep + tools_tail
    add("Usage", "chat-context-usage", "Session stats and context meter",
        """One compact Context 34% meter trigger with ring sits in the composer toolbar and opens the #context-usage-pop popover above it, with no duplicate strip or Usage link above the composer. The popover separates Context window (43,520 of 128,000 tokens, current prompt and conversation, not spend, 34%, and secondary Compact conversation button) from Session usage (8,049,685 tokens, cache hit, speed, turns and steps across all model calls; missing data stays Unknown, never 0), with one Open Usage link in the footer.""",
        chat_live)
