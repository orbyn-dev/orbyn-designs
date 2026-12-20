"""Crew session, direct bot chat, to-dos, session panel and monitoring frames (Pass 618)."""


def crew_session_frames(add, link, glyph, face, line, box, controls, chat, chat_nav, icon, person, panel):
    NAV = lambda: chat_nav(True, destination="crew-team", selected="crew-team")
    _TSEG = '<span class="crew-tseg" role="tablist" aria-label="Reply scope"><button type="button" role="tab" aria-selected="true" title="Chief of Staff with Project Crew delegation">Team</button><button type="button" role="tab" aria-selected="false" title="Direct chat with Chief of Staff only">Solo</button></span>'
    _MIC = '<button type="button" class="voice-composer-btn" aria-label="Talk to Chief of Staff" aria-pressed="false" title="Talk to Chief of Staff (Option+Space)"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg></button>'
    _CHIEF_FACE = '<span class="composer-chief" title="Chief of Staff">' + face("chief", "", 24) + '</span>' 

    def pill(text, tone=""):
        return f"""<span class="pill {tone}">{text}</span>"""

    def recipient_switch(mode="direct", bot="U2"):
        direct = mode == "direct"
        hint = f"Sends once to {bot}; no Chief turn." if direct else f"Goes to Chief of Staff with {bot}’s context."
        return ("""<div class="recipient-switch" role="radiogroup" aria-label="Recipient for this message">"""
                """<span class="recipient-label">Recipient</span>"""
                f"""<button role="radio" aria-checked="{str(direct).lower()}">Message {bot} directly</button>"""
                f"""<button role="radio" aria-checked="{str(not direct).lower()}">Ask Chief about {bot}</button>"""
                f"""<span class="route-hint">{hint}</span></div>""")

    def composer(route, label, placeholder, draft, actions, *, extra="", foot="", attach=True, status="", attach_glyph="paperclip", attach_label="Attach files", attach_title="", attach_disabled=False, bot="U2"):
        if not attach:
            left = ""
        elif attach_disabled:
            left = f"""<button type="button" class="chat-attachments" aria-label="{attach_label}" title="{attach_title or attach_label}" aria-disabled="true" disabled>{icon(attach_glyph)}</button>"""
        else:
            left = glyph(attach_glyph, attach_title or attach_label, "chat-attachments")
        st = f"""<p class="composer-status">{status}</p>""" if status else ""
        return (f"""<div class="pane-composer">{recipient_switch(route, bot)}{extra}"""
                f"""<div class="composer-box"><textarea aria-label="{label}" rows="2" placeholder="{placeholder}">{draft}</textarea>"""
                f"""<div class="tools">{left}<span class="grow"></span>{actions}</div></div>"""
                f"""{st}<div class="foot">{foot}</div></div>""")

    def chief_composer(draft="", actions=None, *, extra="", foot="", attach=True):
        act = actions if actions is not None else """<button disabled aria-label="Send to Chief of Staff">Send</button>"""
        left = glyph("plus", "Attach context", "chat-attachments") if attach else ""
        ft = foot or (icon("shield") + """Ask before changes<span class="grow"></span>Local workspace""")
        return (f"""<div class="pane-composer"><div class="composer-box">{extra}<textarea aria-label="Message Chief of Staff" rows="2" placeholder="Ask Chief of Staff…">{draft}</textarea>"""
                f"""<div class="tools">{left}<span class="grow"></span>{_TSEG}{_CHIEF_FACE}{_MIC}{act}</div></div><div class="foot">{ft}</div></div>""")

    def stats(*items):
        return """<div class="pane-stats">""" + "".join(f"""<span>{x}</span>""" for x in items) + "</div>"

    def todo_dock(expanded=False, summary="3 complete · 1 in progress · 6 pending", items=None, note=""):
        chev = "⌄" if expanded else "⌃"
        out = [f"""<div class="todo-dock"><button class="todo-head" aria-expanded="{str(expanded).lower()}"><b>To-dos</b><span class="todo-summary" aria-live="polite">{summary}</span><span class="chev" aria-hidden="true">{chev}</span></button>"""]
        if expanded and items:
            out.append("""<ul class="todo-list" aria-label="To-dos in source order">""")
            for status, label, text in items:
                out.append(f"""<li data-status="{status}"><span class="todo-state {status}">{label}</span><span class="todo-text">{text}</span></li>""")
            out.append("</ul>")
        if note:
            out.append(f"""<p class="todo-note">{note}</p>""")
        out.append("</div>")
        return "".join(out)

    def pane(role, name, status, transcript, *, todos="", composer_html="", stats_html="", actions="", banner="", motion="", top="", footer_actions=""):
        act = f"""<div class="head-actions">{actions}</div>""" if actions else ""
        foot = f"""<div class="pane-actions">{footer_actions}</div>""" if footer_actions else ""
        return (f"""<div class="crew-pane">""" + top + f"""<div class="pane-head">{face(role, motion, 28)}<div class="who"><b>{name}</b><small>{status}</small></div>{act}</div>"""
                + banner
                + f"""<div class="pane-scroll"><div class="pane-transcript">{transcript}</div></div>"""
                + todos + composer_html + stats_html + foot + "</div>")

    def two(left, right):
        return NAV() + """<div class="crew-workspace split">""" + left + right + "</div>"

    def single(pane_html, narrow_switch="", narrow=False):
        body = NAV() + """<div class="crew-workspace split">""" + narrow_switch + pane_html + "</div>"
        return body

    def crew_page(key, title, note, content, narrow=False):
        bar = f"""<div class="bar"><span class="sub wide">Atlas　 /　 Crew</span><strong>{title}</strong><span class="grow"></span>""" + link("Return to session", "chat-live") + """</div>"""
        body = NAV() + f"""<div class="workarea">{bar}<div class="scroll"><div class="measure copy">{content}</div></div></div>"""
        add("Crew session", key, title, note, body, narrow=narrow)

    def page(key, title, note, content, narrow=False):
        add("Crew session", key, title, note, content, narrow=narrow)

    def team_page(key, title, note, content):
        add("Run states", key, title, note, panel(key, "Project Crew", content, "work", "crew-team"))

    # ---------------------------------------------------------------- Direct bot conversation: independent panes
    chief_transcript = (
        """<p class="user">Make the notification controls shared across the team, with keyboard access.</p>"""
        """<p class="say">I’ll give <b>U2</b> the shared controls, then have U3 and U4 review once U2’s keyboard check passes. U5 waits for both reviews.</p>"""
        + person("builder", "Working on Shared controls", "type")
        + person("reviewer", "Waiting for U2", "waiting")
    )
    u2_transcript = (
        """<div class="assign"><b>Assigned by Chief of Staff · Shared controls</b><small>Brief v3 · owns src/features/settings/controls/* · acceptance: keyboard check passes for the current revision</small></div>"""
        """<p class="say">I’m checking the focus order in the settings dialog. Escape currently lands on the dialog container instead of the trigger.</p>"""
        """<p class="say">I’ve added a focus trap and returned focus to the trigger on close. Running the keyboard fixture next.</p>"""
    )
    chief_stats = stats("""<b>6</b> turns""", """<b>141</b> completed steps""", """<b>8,049,685</b> tokens""", """<b>34%</b> context""")
    u2_stats = stats("""<b>1</b> turn""", """<b>97</b> completed steps""", """<b>5,800,000</b> tokens""", """<b>51%</b> context""")
    stop_u2 = link("Stop U2", "crew-direct-stopped", "primary")
    send_disabled = """<button disabled aria-label="Send">Send</button>"""

    # Chief idle + U2 running, both drafts empty
    left = pane("chief", "Chief of Staff", "Idle · Last reply finished · Goal active", chief_transcript,
                composer_html=chief_composer(), stats_html=chief_stats)
    right = pane("builder", "U2 · Builder", "Working · Shared controls · Last activity 10:41 · Attempt 2", u2_transcript,
                 todos=todo_dock(False),
                 composer_html=composer("direct", "Message U2", "Message U2 directly…", "", stop_u2,
                                        foot="""Direct to U2 · sends once · no Chief turn"""),
                 stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), motion="type")
    page("crew-direct-empty", "Two conversations",
         """The Chief conversation and each bot conversation are independent. With both drafts empty, the Chief pane offers only a disabled Send and the U2 pane offers Stop U2. Stop targets only the confirmed U2 attempt. The recipient is visible before typing.""",
         two(left, right))
    # Chief idle, U2 running, both panes hold separate drafts
    left = pane("chief", "Chief of Staff", "Idle · Last reply finished · Goal active", chief_transcript,
                composer_html=chief_composer("Also check the migration notice.", link("Send", "crew-direct-draft", "primary")),
                stats_html=chief_stats)
    u2_draft = "Focus the dialog when it opens; keep Escape returning to the trigger."
    right = pane("builder", "U2 · Builder", "Working · Shared controls · Last activity 10:41 · Attempt 2", u2_transcript,
                 todos=todo_dock(False),
                 composer_html=composer("direct", "Message U2", "Message U2 directly…", u2_draft,
                                         link("Stop U2", "crew-direct-stopped") + link("Queue for U2", "crew-direct-edit") + link("Steer U2", "crew-direct-draft", "primary"),
                                         foot=icon("shield") + """Enter: Steer U2<span class="grow"></span>Queue explicit · Stop separate"""),
                 stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), motion="type")
    page("crew-direct-draft", "Two conversations · drafts",
         """Both panes keep their own draft and busy state. Typing in the U2 pane shows Steer U2 with Queue explicit and Stop reachable separately; Enter matches the visible primary action. Typing in the Chief pane never moves the U2 draft, and the reverse is also true. Queue for U2 adds a queued direct message that can be edited or removed until it starts; accepted or delivered rows lose the controls, and a removed row reads Declined · Removed before it started. (see crew-direct-edit and crew-direct-removed; old crew-direct-queue-edit/crew-direct-queue-removed hashes alias them).""",
         two(left, right))

    # Explicit quote and attachment routing (Pass 624; aligned to W9 landed quote captures)
    quote_chip = """<div class="quote-chip"><div><b>U2 · Builder · 10:41</b><small>“The keyboard check passes after the dialog fix. The trace is attached.”</small></div><button type="button" aria-label="Remove quote" title="Remove quote">×</button></div>"""
    u2_quote_chip = """<div class="quote-chip"><div><b>U2 · Builder · 10:41</b><small>“The keyboard check passes after the dialog fix. The trace is attached.”</small></div><button type="button" aria-label="Remove quote" title="Remove quote">×</button></div>"""
    chief_quote_chip = """<div class="quote-chip"><div><b>Chief of Staff · 10:41</b><small>“U2 says the keyboard check passes. I’ll keep the evidence in the thread; the trace stays with U2.”</small></div><button type="button" aria-label="Remove quote" title="Remove quote">×</button></div>"""
    QUOTE_FOOTER_ACTIONS = link("Quote to Chief", "crew-direct-quote") + link("Quote to U2", "crew-direct-quote-bot") + link("Ask Chief of Staff", "crew-direct-empty")
    QUOTE_STATUS = "Stopped or finished · Continue resumes the same eligible session; a replacement attempt is never used automatically."
    QUOTE_FOOT = icon("shield") + """Direct to U2 · sends once · no Chief turn<span class="grow"></span>Enter: Continue U2"""
    QUOTE_SEND_ACTIONS = link("Send as new message", "crew-direct-quote-bot") + link("Continue U2", "crew-direct-quote-bot", "primary")
    chief_quote = (
        """<p class="user">Did the keyboard check pass?</p>"""
        """<p class="say">U2 says the keyboard check passes. I’ll keep the evidence in the thread; the trace stays with U2.</p>"""
        + person("builder", "Finished the keyboard check", "settle")
    )
    def u2_quote_reply():
        return ("""<div class="assign"><b>Assigned by Chief of Staff · Shared controls</b><small>Brief v3 · attempt 2 · acceptance: keyboard check passes for the current revision</small></div>"""
                """<p class="say">The keyboard check passes after the dialog fix. The trace is attached.</p>"""
                """<p><span class="attach-chip">focus-trace.png · 240 KB</span></p>""")

    left = pane("chief", "Chief of Staff", "Idle · Last reply finished · Goal active", chief_quote,
                composer_html=chief_composer("What changed in the fix, and did the check cover Escape?", link("Send", "crew-direct-quote", "primary"),
                                             extra=quote_chip,
                                             foot=icon("shield") + """Quoting U2 in your Chief draft<span class="grow"></span>U2’s attachment stays in its route"""),
                stats_html=chief_stats)
    right = pane("builder", "U2 · Builder", "Idle · Last reply 10:41 · Attempt 2", u2_quote_reply(),
                 composer_html=composer("direct", "Message U2", "Message U2 directly…", "Can you attach the trace to the task?",
                                         link("Send as new message", "crew-direct-quote") + link("Continue U2", "crew-direct-quote", "primary"),
                                         extra="""<span class="attach-chip">focus-trace.png · 240 KB</span><p class="draft-note">Attachment stays on the direct route. Changing the recipient never moves it automatically; variants regenerate only when a provider change requires it.</p>""",
                                         status=QUOTE_STATUS, foot=QUOTE_FOOT),
                 stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), footer_actions=QUOTE_FOOTER_ACTIONS)
    page("crew-direct-quote", "Two conversations · quote and attachment",
         """Quoting a bot reply is explicit and addressed. Quote to Chief and Quote to U2 sit in the bot pane footer below the worker stats (the 760 px capture with the composer focused cuts them below the fold); <b>Quote to Chief</b> lands in the Chief draft, while <b>Quote to U2</b> lands in U2’s own direct draft (see crew-direct-quote-bot). U2 has a finished session, so its composer offers <strong>Continue U2</strong> (primary) and <strong>Send as new message</strong>; the footer hint reads “Direct to U2 · sends once · no Chief turn” and “Enter: Continue U2”. U2 keeps its own draft and its attachment; changing recipients never moves attachments; image variants regenerate only after a provider change requires it. Nothing is sent automatically.""",
         two(left, right))

    # Quote to U2: the chosen bot’s independent finished-session draft gets the chip; the Chief draft is untouched.
    bot_quote_left = pane("chief", "Chief of Staff", "Idle · Last reply finished · Goal active", chief_quote,
                          composer_html=chief_composer("What changed in the fix, and did the check cover Escape?", link("Send", "crew-direct-quote-bot", "primary"),
                                                       foot=icon("shield") + """Chief draft unchanged · no quote inserted<span class="grow"></span>Quote to U2 stays in U2’s draft"""),
                          stats_html=chief_stats)
    bot_quote_right = pane("builder", "U2 · Builder", "Idle · Last reply 10:41 · Attempt 2", u2_quote_reply(),
                           composer_html=composer("direct", "Message U2", "Message U2 directly…", "Keep the Escape check in the same fixture.",
                                                   link("Send as new message", "crew-direct-quote-bot") + link("Continue U2", "crew-direct-quote-bot", "primary"),
                                                   extra=u2_quote_chip + """<p class="draft-note">Quote inserted in U2’s own direct draft. Your typed text is kept; remove the chip with ×; nothing is sent until a send action. The quote persists with the direct draft. Rechecking an unavailable recipient never inserts a quote or changes a draft (see crew-direct-quote-unavailable).</p>""",
                                                   status=QUOTE_STATUS, foot=QUOTE_FOOT),
                           stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), footer_actions=QUOTE_FOOTER_ACTIONS)
    page("crew-direct-quote-bot", "Two conversations · quote to U2",
         """<b>Quote to {bot}</b> is explicit and addressed: choosing <b>Quote to U2</b> from the bot pane footer focuses U2’s pane and inserts the quote chip into U2’s own direct composer draft, preserving existing typed text (`Keep the Escape check in the same fixture.`); the chip reads “U2 · Builder · 10:41” + excerpt with a <b>Remove quote</b> × (aria-label and title). U2 has a finished session, so the composer keeps its existing actions: <strong>Continue U2</strong> primary and <strong>Send as new message</strong> secondary, status “Stopped or finished · Continue resumes the same eligible session; a replacement attempt is never used automatically.”, hint “Direct to U2 · sends once · no Chief turn” and “Enter: Continue U2”; nothing sends until a send action. The Chief draft is untouched and keeps its own text. Quote to Chief / Quote to U2 / Ask Chief of Staff sit in the bot pane footer below WorkerStats (the 760 px capture with the composer focused cuts them below the fold — they are present and tested). The quote persists in the direct draft store. <b>Quote to Chief</b> still targets the Chief draft (crew-direct-quote).""",
         two(bot_quote_left, bot_quote_right))

    # Quote to an unavailable bot: U4 not in the live bot list; result event pill still Done; alert inside the card.
    u4_alert = """<div class="callout alert" role="alert"><p>Couldn’t quote to U4: this bot isn’t available in this conversation. Your draft was not changed.</p></div>"""
    u4_card = (
        """<div class="bot-result" role="group" aria-label="Bot result from U4">"""
        + """<div class="bot-result-head">""" + face("reviewer", "", 22, halo=True) + """<b>U4</b><span class="pill sm good">Done</span><span class="grow"></span><div class="bot-result-actions"><button type="button">Ask Chief of Staff</button><button type="button">Quote to U4</button>""" + link("Open session", "crew-direct-empty") + """</div></div>"""
        + u4_alert
        + """<p class="say">The dialog focus trap is in place. The keyboard fixture is still running.</p></div>"""
    )
    unavail_chief = (
        """<p class="user">Make the notification controls shared across the team, with keyboard access.</p>"""
        """<p class="say">I’ll have the Builder trace the keyboard fixture, then check the result.</p>"""
        + u4_card
        + person("reviewer", "1 needs you · 1 queued · 1 inactive")
    )
    unavail_pane = pane("chief", "Chief of Staff", "Idle · Last reply finished · Goal active", unavail_chief,
                        composer_html=chief_composer("What changed in the fix, and did the check cover Escape?", link("Send", "crew-direct-quote-unavailable", "primary"),
                                                     foot=icon("shield") + """Chief draft unchanged · no quote inserted<span class="grow"></span>U4 is not in the live bot list"""),
                        stats_html=chief_stats)
    page("crew-direct-quote-unavailable", "Two conversations · quote to unavailable U4",
         """<b>Quote to U4</b> lives on U4’s result card in the Chief transcript, beside <b>Ask Chief of Staff</b> and <b>Open session</b>. U4’s result event still reads <b>Done</b> — the pill comes from the result event; U4 is simply not in the thread’s live bot list, so the quote is refused. Choosing it revalidates the recipient, opens no pane and inserts nothing: the inline alert renders inside the reply card directly under the header and above the body — “Couldn’t quote to U4: this bot isn’t available in this conversation. Your draft was not changed.” Existing U2, Chief and U4 drafts stay untouched and no request is sent. A retired U4 pane is the secondary state: the same alert renders under its footer actions near the read-only composer.""",
         single(unavail_pane))

    # Quote to U2 from a Chief reply: hover actions Copy, Cite in your message, Quote to U2, Fork, Restore.
    chief_reply_card = (
        """<div class="bot-result" role="group" aria-label="Chief reply with quote actions">"""
        + """<div class="bot-result-head">""" + face("chief", "", 22, halo=True) + """<b>Chief of Staff</b><small>10:41 · Reply</small></div>"""
        + """<p class="say">U2 says the keyboard check passes. I’ll keep the evidence in the thread; the trace stays with U2.</p>"""
        + """<div class="reply-actions"><button type="button">Copy</button>""" + link("Cite in your message", "crew-direct-quote-chief") + """<button type="button" aria-label="Quote to U2" title="Quote to U2">Quote to U2</button><button type="button">Fork</button><button type="button">Restore</button></div></div>"""
    )
    quote_chief_left = pane("chief", "Chief of Staff", "Idle · Last reply finished · Goal active",
                            """<p class="user">Did the keyboard check pass?</p>""" + chief_reply_card,
                            composer_html=chief_composer("What changed in the fix, and did the check cover Escape?", link("Send", "crew-direct-quote-chief", "primary"),
                                                         foot=icon("shield") + """Chief draft unchanged · Cite in your message still targets this draft<span class="grow"></span>Quote to U2 stays in U2’s draft"""),
                            stats_html=chief_stats)
    quote_chief_right = pane("builder", "U2 · Builder", "Idle · Last reply 10:41 · Attempt 2", u2_quote_reply(),
                             composer_html=composer("direct", "Message U2", "Message U2 directly…", "Keep the Escape check in the same fixture.",
                                                     link("Send as new message", "crew-direct-quote-chief") + link("Continue U2", "crew-direct-quote-chief", "primary"),
                                                     extra=chief_quote_chip + """<p class="draft-note">Quote inserted from the Chief reply into U2’s own direct draft (author: Chief of Staff · 10:41). U2’s typed text is kept; remove the chip with ×; nothing is sent until a send action. Cite in your message still targets the Chief draft. Quote to U2 appears beside Cite only while a bot is chosen (hover actions: Copy, Cite in your message, Quote to U2, Fork, Restore); an unavailable chosen bot shows the same inline alert under the reply actions (crew-direct-quote-unavailable).</p>""",
                                                     status=QUOTE_STATUS, foot=QUOTE_FOOT),
                             stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), footer_actions=QUOTE_FOOTER_ACTIONS)
    page("crew-direct-quote-chief", "Two conversations · quote a Chief reply to U2",
         """With U2 chosen as the active bot, a Chief reply in the main transcript shows hover actions <b>Copy</b>, <b>Cite in your message</b>, <b>Quote to U2</b> (icon action; aria-label/title “Quote to U2”), <b>Fork</b> and <b>Restore</b>. Quote to U2 focuses U2’s pane and inserts the Chief excerpt into U2’s own direct draft — chip header “Chief of Staff · 10:41” + excerpt + <b>Remove quote</b> × — keeping U2’s typed text (`Keep the Escape check in the same fixture.`); U2 has a finished session, so the composer offers <strong>Continue U2</strong> primary and <strong>Send as new message</strong> secondary, with the stopped/finished status and “Enter: Continue U2”. <b>Cite in your message</b> stays and still targets the Chief draft; the Chief draft and U2’s existing draft are untouched. Nothing is sent until a send action; Quote to U2 appears only when a bot is chosen (no bot chosen → no Quote to bot); an unavailable chosen bot shows the same inline alert under the reply actions (crew-direct-quote-unavailable). Quote actions sit in the bot pane footer below WorkerStats in the landed UI (cut below the fold in the 760 px focused capture).""",
         two(quote_chief_left, quote_chief_right))
    # ---------------------------------------------------------------- Direct composer attachments (Round 16 / Pass 625, design ahead)
    def att_thumb():
        return f"""<span class="attachment-thumb" aria-hidden="true">{icon("focus")}</span>"""

    def att_image(name="keyboard-focus.png", size="240 KB", kind="Image", remove=True, meta_only=False):
        rem = f"""<button type="button" aria-label="Remove {name}" title="Remove {name}">×</button>""" if remove else ""
        if meta_only:
            lead = f"""<span class="attachment-glyph" aria-hidden="true">{icon("focus")}</span>"""
        else:
            lead = f"""<span class="attachment-thumb" aria-hidden="true">{icon("focus")}</span>"""
        cls = "attachment-chip meta" if meta_only else "attachment-chip"
        return f"""<span class="{cls}">{lead}<span class="attachment-meta"><b>{name}</b><small>{kind} · {size}</small></span>{rem}</span>"""

    def att_file(name="focus-trace.log", size="18 KB", kind="File", remove=True, meta_only=False):
        rem = f"""<button type="button" aria-label="Remove {name}" title="Remove {name}">×</button>""" if remove else ""
        cls = "attachment-chip meta" if meta_only else "attachment-chip"
        return f"""<span class="{cls}"><span class="attachment-meta"><b>{name}</b><small>{kind} · {size}</small></span>{rem}</span>"""

    def att_failed(name="focus-trace.log", size="18 KB", kind="File", service="The service couldn’t store this file."):
        return (f"""<span class="attachment-chip failed"><span class="attachment-meta"><b>{name}</b><small>{kind} · {size}</small>"""
                f"""<small class="attachment-error">{service}</small></span>"""
                f"""<button type="button" aria-label="Retry {name}">Retry</button><button type="button" aria-label="Remove {name}" title="Remove {name}">×</button></span>""")

    def att_strip(*chips):
        return """<div class="attachment-strip">""" + "".join(chips) + "</div>"

    # Attachments: quote + file + image chips in the chosen recipient’s draft; Chief draft untouched.
    att_notes = """<div class="callout"><b>Per-recipient ownership · quote + attachments</b><ul class="key-list"><li><span>Attachments are keyed by project + parent thread + recipient + bot, beside the draft and quote. Switching recipient never moves, copies or clears the other recipient’s attachments; switching back restores them with the draft. Switching <b>Message U2 directly</b> ↔ <b>Ask Chief about U2</b> hides the chips and the attach control; switching back restores them.</span></li><li><span>Quote chip + attachment chips coexist above the typed text; removing a chip affects only that attachment; the quote is removed separately with its ×.</span></li><li><span><strong>Attach files</strong> opens the shared picker; the server capability read <code>GET /api/crew/threads/{id}/bots/{bot_id}/attachments</code> returns <code>supported</code>, <code>kinds</code> (file/image), <code>max_count 10</code>, image 10 MiB, file 50 MiB, total 80 MiB and an optional reason. Files are received by all engines as readable paths; images only where the engine truly takes image input. Send carries <code>attachment_ids</code>; the snapshot is <code>DirectBotAttachment {id, name, mime, size, kind}</code> — no bytes, paths or secret text. Unsupported kinds, upload failures and steer-with-attachments are honest states — see crew-direct-attachment-unsupported, crew-direct-attachment-error and crew-direct-attachment-steer.</span></li><li><span>Nothing sends until <strong>Continue U2</strong> / <strong>Send as new message</strong>; changing recipients never starts a run. A queued message keeps metadata-only attachment chips; remove-before-start keeps declined chips as history (crew-direct-queued-attachments).</span></li></ul></div>"""
    att_left = pane("chief", "Chief of Staff", "Idle · Last reply finished · Goal active", chief_quote + att_notes,
                    composer_html=chief_composer("What changed in the fix, and did the check cover Escape?", link("Send", "crew-direct-attachments", "primary"),
                                                 foot=icon("shield") + """Chief draft unchanged · no attachments inserted<span class="grow"></span>Attachments stay with the recipient’s draft"""),
                    stats_html=chief_stats)
    att_right = pane("builder", "U2 · Builder", "Idle · Last reply 10:41 · Attempt 2", u2_quote_reply(),
                     composer_html=composer("direct", "Message U2", "Message U2 directly…", "Keep the Escape check in the same fixture.",
                                             link("Send as new message", "crew-direct-attachments") + link("Continue U2", "crew-direct-attachments", "primary"),
                                             extra=u2_quote_chip + att_strip(att_image(), att_file()) + """<p class="draft-note">Attachments stay in this direct draft; changing the recipient never moves them. The quote chip, attachment chips and typed text are sent together as the quote block + text with attachment_ids; remove a chip with ×; nothing is sent until Continue U2 / Send as new message.</p>""",
                                             status=QUOTE_STATUS, foot=QUOTE_FOOT, attach_glyph="paperclip", attach_label="Attach files"),
                     stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), footer_actions=QUOTE_FOOTER_ACTIONS)
    page("crew-direct-attachments", "Two conversations · direct composer attachments",
         """Direct bot composer with attachments (Round 16; W2 v1 contract, W9 landed copy — captures pending): the shared main-composer paperclip <strong>Attach files</strong> sits in the composer’s .tools row beside the hint and is shown only for the direct recipient; there is no prior + / Attach-context control to replace here. Image chips are a 28×28 thumbnail + name + “Image · 240 KB” + remove ×; file chips are name + “File · 18 KB” + remove × (no file icon); the quote chip stays above the chips above the typed text. Ownership hint: “Attachments stay in this direct draft; changing the recipient never moves them.” Switching <b>Message U2 directly</b> ↔ <b>Ask Chief about U2</b> hides the chips and the attach control; switching back restores them; switching bots keeps each bot’s own set. The Chief draft is untouched. Send is the quote block + typed text with attachment_ids; nothing is sent until Continue U2 / Send as new message. Fixture values: keyboard-focus.png (240 KB, Image) + focus-trace.log (18 KB, File); unsupported, error/limit, queued and narrow states are separate frames.""",
         two(att_left, att_right))

    # Unsupported: file-only bot; choosing an image renders the exact landed alert; picker stays enabled for files.
    unsupported_notes = """<div class="callout"><b>File-only bot · image refused</b><ul class="key-list"><li><span><strong>Shown (actual landed policy):</strong> the capability read for U2 returns <code>supported:true</code>, <code>kinds:['file']</code> and the server reason “This bot's engine can't take image attachments; files are delivered as readable paths.” Files attach normally; choosing an image renders the inline alert below — no image chip, no upload, text and existing file chips preserved, primary stays usable. <strong>Attach files</strong> stays enabled.</span></li><li><span><strong>Exact landed alert:</strong> “Images can’t be sent to U2: This bot's engine can't take image attachments; files are delivered as readable paths.” (the reason is the server’s; this is the capture’s U2 file-only scenario). Server 422 fallback (shown only when the capability read failed / a refusal reaches the service): “This bot's engine can't take image attachments. Attach files instead, or choose a bot that accepts images.”</span></li><li><span><strong>supported:false / empty kinds (documented alternate, not returned by W2's current policy):</strong> the <strong>Attach files</strong> picker is disabled with the server reason — “Attachments can’t be sent to {bot}: {reason}” — no file dialog opens, draft preserved, text can still be sent.</span></li><li><span>Capabilities come from <code>GET /api/crew/threads/{id}/bots/{bot_id}/attachments</code> (supported, kinds, max_count 10, image 10 MiB, file 50 MiB, total 80 MiB, optional reason) — no per-provider guessing in the UI. All engines receive files as readable paths; images only where the target engine truly takes image input. No fake support, no silent conversion, no automatic bot switch.</span></li></ul></div>"""
    unsupported_pane = pane("reviewer", "U2 · Builder", "Idle · Last reply 10:41 · Attempt 2",
                            unsupported_notes + u2_quote_reply(),
                            composer_html=composer("direct", "Message U2", "Message U2 directly…", "Keep the Escape check in the same fixture.",
                                                    link("Send as new message", "crew-direct-attachment-unsupported") + link("Continue U2", "crew-direct-attachment-unsupported", "primary"),
                                                    extra="""<div class="callout alert" role="alert"><p>Images can’t be sent to U2: This bot's engine can't take image attachments; files are delivered as readable paths.</p></div>""" + att_strip(att_file()) + """<p class="draft-note">No image chip was added and nothing was uploaded for the image; your draft and the valid file chip are preserved, and Continue U2 stays usable. The picker stays enabled for files.</p>""",
                                                    attach_glyph="paperclip", attach_label="Attach files", status=QUOTE_STATUS, foot=QUOTE_FOOT),
                            stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), footer_actions=QUOTE_FOOTER_ACTIONS)
    page("crew-direct-attachment-unsupported", "Two conversations · attachments unsupported (file-only bot)",
         """<b>Honest file-only / image-refused state</b> (Round 16; W2 v1 contract, W9 landed alert). The capability read for the chosen bot says <code>kinds:["file"]</code> with a server reason. Files attach normally as readable paths on every engine; images only where the target engine truly takes image input. Choosing an image here renders the inline alert “Images can’t be sent to U2: This bot's engine can't take image attachments; files are delivered as readable paths.” — no image chip is added, nothing is uploaded, text and existing file chips stay, and the primary stays usable; <b>Attach files</b> stays enabled. If a bot reports <code>supported:false</code>/empty kinds (not returned by W2’s current policy), the picker is disabled with “Attachments can’t be sent to {bot}: {reason}”. No fake support, no silent conversion, no automatic bot switch.""",
         single(unsupported_pane))

    # Upload error: service failure chip + Retry/Remove; exact landed composer alert; primary disabled; limits in callout.
    error_notes = """<div class="callout"><b>Error and limit rules</b><ul class="key-list"><li><span><strong>Upload failed</strong> (shown): the chip shows the name, “File · 18 KB” and the service message (<code>The service couldn’t store this file.</code> in W9’s preview fixture; actual copy is the service message), with <strong>Retry focus-trace.log</strong> and <strong>Remove focus-trace.log</strong> (aria “Retry {name}” / “Remove {name}”). The composer alert is exactly <strong>“An attachment didn’t upload. Retry or remove it before sending.”</strong>; the primary is disabled and typed text, quote and good chips are preserved. While an upload is in flight the status reads <strong>“Waiting for attachments to finish uploading…”</strong> (role status) and the primary is disabled. Retry re-uploads only the failed file; Remove re-enables send.</span></li><li><span><strong>Limits (W2 v1 exact, client-side with server authority):</strong> “A direct message can carry up to 10 attachments.” · “Images can be up to 10 MiB.” · “Files can be up to 50 MiB.” · “Attachments in one direct message can total up to 80 MiB.” Refused files are not uploaded or chipped; the alert stays with the text preserved; the server remains authority.</span></li><li><span><strong>Pre-enqueue validation:</strong> unknown, other-thread, other-project or not-ready attachment → 400 “That attachment is not ready.” No message is queued. After validation passes, existing honest declines remain possible (bot disabled, profile not ready, steer unavailable): row status declined + reason, attachments snapshot stays, no fake acceptance.</span></li><li><span>A failed upload is never silently dropped or sent as an empty/preview-only attachment; retry is explicit; no unsupported conversion is attempted. Photo conversion keeps existing Converting photo… / Shrinking photo · … / Converted to JPEG · … states with Retry/Cancel. Steer is text-only with attachments (Steer U2 disabled + “Attachments can't ride a steer. Send or queue the message instead.”; Queue stays enabled) — see crew-direct-attachment-steer. See crew-direct-attachments and crew-direct-attachment-unsupported.</span></li></ul></div>"""
    error_pane = pane("builder", "U2 · Builder", "Idle · Last reply 10:41 · Attempt 2", error_notes + u2_quote_reply(),
                      composer_html=composer("direct", "Message U2", "Message U2 directly…", "Keep the Escape check in the same fixture.",
                                              """<button disabled>Send as new message</button><button disabled class="primary">Continue U2</button>""",
                                              extra=u2_quote_chip + """<div class="callout alert" role="alert"><p>An attachment didn’t upload. Retry or remove it before sending.</p></div>""" + att_strip(att_image(), att_failed()) + """<p class="draft-note">Only focus-trace.log failed; it is never sent, and send stays disabled until it is retried or removed. The quote, the typed text and the good image chip are preserved. Limit form (not shown): the exact W2 limit sentences and the same preset alert pattern — refused files are not uploaded or chipped. A not-ready attachment fails validation before enqueue with “That attachment is not ready.”</p>""",
                                              status=QUOTE_STATUS, foot=icon("shield") + """Direct to U2 · retry or remove the failed upload before sending<span class="grow"></span>Continue U2 disabled""", attach_glyph="paperclip", attach_label="Attach files"),
                      stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), footer_actions=QUOTE_FOOTER_ACTIONS)
    page("crew-direct-attachment-error", "Two conversations · attachment upload error and limit",
         """<b>Honest upload error / limit state</b> (Round 16; W2 v1 contract, W9 landed copy). A failed upload keeps a chip with name, “File · 18 KB” and the service message (<code>The service couldn’t store this file.</code> in the preview fixture; actual copy is the service message) plus <strong>Retry {name}</strong> and <strong>Remove {name}</strong>; the composer alert is exactly “An attachment didn’t upload. Retry or remove it before sending.”; the primary is disabled and the quote, typed text and good chips are preserved. While an upload is in flight the status reads “Waiting for attachments to finish uploading…” (role status) and the primary is disabled. Client-side limits use W2’s exact sentences — “A direct message can carry up to 10 attachments.”, “Images can be up to 10 MiB.”, “Files can be up to 50 MiB.”, “Attachments in one direct message can total up to 80 MiB.”; refused files are not uploaded/chipped and the server stays authority. Unknown/not-ready → “That attachment is not ready.”; after validation, honest declines (bot disabled, profile not ready, steer unavailable) keep the snapshot on the declined row.""",
         single(error_pane))

    # Attachments cannot ride a steer: running bot + attachment chips → Steer disabled + exact alert; Queue stays enabled.
    steer_notes = """<div class="callout"><b>Steer vs Queue with attachments</b><ul class="key-list"><li><span><b>Running bot + attachments (shown):</b> <strong>Steer U2</strong> disabled with the exact inline alert; <strong>Queue for U2</strong> enabled and sends with <code>attachment_ids</code>; typed text, quote and chips preserved; nothing is silently dropped.</span></li><li><span><b>Removing attachments</b> re-enables <strong>Steer U2</strong>; a text-only message can still be steered. Steer never carries files or images; the server’s 422 <code>attachments_unsupported</code> (<code>Attachments can't ride a steer. Send or queue the message instead.</code>) is the authority if a race reaches it.</span></li><li><span><b>Server 422 race:</b> lands as a declined row with that exact service message; the attachments snapshot stays on the row as history; the draft/chips are not silently stripped. See crew-direct-attachments, crew-direct-queued-attachments and crew-direct-attachment-error.</span></li></ul></div>"""
    steer_state = pane("builder", "U2 · Builder", "Working · Shared controls · Last activity 10:43 · Attempt 2", steer_notes + u2_transcript,
                       composer_html=composer("direct", "Message U2", "Message U2 directly…", "Keep the Escape check in the same fixture.",
                                               link("Stop U2", "crew-direct-stopped") + link("Queue for U2", "crew-direct-attachment-steer") + """<button type="button" disabled title="Steer is text-only; send or queue the message instead.">Steer U2</button>""",
                                               extra=u2_quote_chip + """<div class="callout alert" role="alert"><p>Attachments can't ride a steer. Send or queue the message instead.</p></div>""" + att_strip(att_image(), att_file()) + """<p class="draft-note">Attachments stay in this direct draft; changing the recipient never moves them. U2 is running, so Steer U2 is disabled while attachments are present (steer is text-only). Queue for U2 stays enabled and sends the message with attachment_ids. Typed text, quote and chips are preserved; removing the attachments re-enables Steer U2. A server 422 attachments_unsupported (e.g. a race) lands as a declined row with the same service message; nothing is silently dropped.</p>""",
                                               status="Working · steer the running turn or queue behind it.", foot=icon("shield") + """Direct to U2 · sends once · no Chief turn<span class="grow"></span>Enter: Steer U2 · Queue explicit · Stop separate""", attach_glyph="paperclip", attach_label="Attach files"),
                       stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), footer_actions=QUOTE_FOOTER_ACTIONS)
    page("crew-direct-attachment-steer", "Two conversations · attachments can't ride a steer",
         """<b>Steer is text-only with attachments</b> (Round 16; W2 `attachments_unsupported` + W9 landed composer state). When U2 is running and the message has attachments, <b>Steer U2</b> is disabled and an inline alert above the field reads exactly “Attachments can't ride a steer. Send or queue the message instead.” (W2 copy, straight apostrophe). <b>Queue for U2</b> stays enabled and sends the message with <code>attachment_ids</code>; typed text, quote chip and image/file chips are preserved. Removing the attachments re-enables Steer U2. A server 422 <code>attachments_unsupported</code> (e.g. a race) lands as a declined row with that exact service message; attachments are never silently dropped and a text-only message can still be steered. Server copy: 422 <code>attachments_unsupported</code> “Attachments can't ride a steer. Send or queue the message instead.”; capability reason final: “This bot's engine can't take image attachments; files are delivered as readable paths.”""",
         single(steer_state))

    # Chief offline while direct chat stays available
    queue_chief = ("""<div class="queue"><div class="queue-item"><div class="queue-body">Ask U2 to finish the keyboard check before 11:30.<small>Waiting for Chief · durable queue status · not rerouted to U2</small></div><div class="queue-actions"><button>Edit</button><button>Remove</button></div></div></div>"""
                   """<p class="draft-note">Your text is kept in this durable queue item. It is not sent to U2 and does not wake the Chief.</p>""")
    offline_left = pane("chief", "Chief of Staff", "Offline · Last reply 10:41 · Retrying", chief_transcript,
                        banner="""<div class="pane-banner warn"><span><b>Chief is offline.</b> Your Chief-addressed message waits here and is not rerouted to U2.</span></div>""",
                        composer_html=chief_composer("", """<button disabled aria-label="Send to Chief of Staff">Send</button>""", extra=queue_chief,
                                                     foot=icon("shield") + """Draft kept · durable queue status<span class="grow"></span>Never rerouted"""),
                        stats_html=chief_stats)
    offline_right = pane("builder", "U2 · Builder", "Working · Reachable · Last activity 10:41", u2_transcript,
                         todos=todo_dock(False),
                         composer_html=composer("direct", "Message U2", "Message U2 directly…", "Can you finish the keyboard check before 11:30?",
                                                 link("Stop U2", "crew-direct-stopped") + link("Steer U2", "crew-direct-offline", "primary"),
                                                 foot=icon("shield") + """Direct to U2 · sends once without waking the Chief"""),
                         stats_html=u2_stats, actions=link("History", "crew-direct-stopped"), motion="type")
    page("crew-direct-offline", "Two conversations · Chief offline",
         """Direct chat stays available for a reachable, authorized U2 while the Chief is offline. A direct message sends once to U2 without waking the Chief. A Chief-addressed message waits on its own route with durable queue status and is never rerouted.""",
         two(offline_left, offline_right))

    # ---------------------------------------------------------------- Direct-message queue: queued, edit, remove, settled (Pass 621; ids aligned Pass 622)
    def d_pill(label, tone):
        return f"""<span class="crew-direct-pill {tone}">{label}</span>"""

    def delivery(rows):
        return """<div class="crew-delivery" role="list" aria-label="Delivery status" aria-live="polite">""" + rows + "</div>"

    def delivery_row(status, label, tone, text, detail="", actions="", editing=None, chips="", chips_label=""):
        act = f"""<span class="crew-delivery-actions">{actions}</span>""" if actions else ""
        chips_html = f"""<div class="attachment-strip queued" role="group" aria-label="{chips_label or "Attachments on this message"}">{chips}</div>""" if chips else ""
        if editing is not None:
            edit_html = (f"""<div class="crew-delivery-edit"><textarea aria-label="Edit queued message" rows="2">{editing}</textarea>"""
                         f"""{chips_html}<div class="crew-delivery-actions"><button type="button">Cancel</button><button type="button" class="primary">Save</button></div></div>""")
        else:
            edit_html = chips_html
        txt = f"""<span class="crew-delivery-text">{text}</span>""" if text else ""
        small = f"""<small>{detail}</small>""" if detail else ""
        return (f"""<div class="crew-delivery-row" data-status="{status}" role="listitem">{d_pill(label, tone)}"""
                f"""{txt}{act}{small}{edit_html}</div>""")

    queue_actions = """<button type="button">Edit</button><button type="button">Remove</button>"""
    QUEUE_EDIT_BASIS = ("Aligned with W11 round 12. Queued rows show the waiting prompt with Edit and Remove and “Queued · not sent · editable”; "
                        "Edit opens an inline textarea with Save and Cancel, Save sends PATCH and replaces the waiting prompt, Cancel restores the row, "
                        "and an unsaved edit draft persists. Accepted and delivered rows keep their previous rendering and no queue controls; "
                        "nothing changes before the service answers, refusals refresh the row with the service message, and Park stays deferred.")
    QUEUE_REMOVED_BASIS = ("Aligned with W11 round 12. A removal performed in another window leaves only the server’s declined row: "
                           "“Queue · Removed before it started.” / “Declined · Removed before it started.” with no prompt and no Retry — nothing is fabricated. "
                           "When removed here, the prompt stays in the local persisted entry with Retry under the same durable client id, and Retry re-POSTs it as queued. "
                           "Uncertain is neither Delivered nor removed; Edit/Remove appear only on queued rows that are still waiting.")

    # Stopped bot: queued messages stay editable/removable until they start
    stopped_left = pane("chief", "Chief of Staff", "Idle · Last reply finished · Goal active",
                        chief_transcript + """<p class="say">U2 stopped. Two messages wait in U2’s queue; nothing was sent. Edit or remove them while they are queued; I’ll wait for your decision.</p>""",
                        composer_html=chief_composer(), stats_html=chief_stats)
    stopped_queue = delivery(
        delivery_row("queued", "Queued", "wait", "Also check Escape returns focus to the trigger.", "Queued · not sent · editable", actions=queue_actions)
        + delivery_row("queued", "Queued", "wait", "Focus the dialog when it opens.", "Queued · not sent · editable", actions=queue_actions)
    ) + """<p class="draft-note">A stopped bot keeps queued messages editable and removable until they start. Queued rows say “Queued · not sent · editable”; removing one reads Declined · Removed before it started. and never delivered; editing or removing a queued message never starts a run. Controls disappear once a message is accepted, delivered or removed. A one-shot child stays read-only with no Continue and offers a new linked assignment instead.</p>"""
    stopped_right = pane("builder", "U2 · Builder", "Stopped · Changes kept · Attempt 2", u2_transcript,
                         banner="""<div class="pane-banner warn"><span><b>Stop label: Stopped · Stopped by you</b> (shown while live; after reload a bare Stopped is not distinguishable without a closed cause) · Stop ended the active run; recorded changes, checks and receipts are kept · <b>Policy:</b> Continuous, no turn limit (design-ahead read projection) · <b>Last activity</b> 10:43 · <b>Context 51%</b> · <b>Cumulative usage 5,800,000 tokens</b> · <b>Replacement attempts are never used automatically.</b> This pane stays on U2’s history and its queued messages.</span></div>""",
                         composer_html=composer("direct", "Continue U2", "Continue U2 with a new message…", "",
                                                 link("Ask Chief about history", "crew-direct-stopped") + link("Continue U2", "crew-direct-empty", "primary"),
                                                 extra=stopped_queue,
                                                 foot=icon("shield") + """Stopped or finished · Continue resumes the same eligible session<span class="grow"></span>Edit/Remove while queued · one-shot stays read-only"""),
                         stats_html=u2_stats)
    page("crew-direct-stopped", "Two conversations · stopped bot",
         """A stopped bot keeps its queued messages with Edit and Remove while they wait (“Queued · not sent · editable”). Removing a queued message reads Declined · Removed before it started. and never delivered; editing or removing never starts a run. Continue U2 resumes the same eligible session explicitly; a one-shot child stays read-only. There is no automatic redirect to a replacement attempt and no run starts from inspecting history. Matches W11 round 12. Pass 642 adds Stop label: Stopped · Stopped by you (or Stopped · turn budget / Running as Finite fallback), Policy Continuous (design-ahead read projection) and Last activity/Context/Cumulative readings; after reload a bare Stopped is not distinguishable without a closed cause; queued messages stay editable, Continue U2 stays explicit and eligible-only.""",
         two(stopped_left, stopped_right))

    # Direct queue: inline edit of a queued message; controls gone once accepted/delivered
    queue_edit = delivery(
        delivery_row("delivered", "Delivered", "good", "Steer", "Delivered to U2’s running turn.")
        + delivery_row("queued", "Queued", "wait", "Also check Escape returns focus to the trigger.", "Queued · not sent · editable", actions=queue_actions)
        + delivery_row("queued", "Queued", "wait", "", "", editing="Focus the dialog when it opens.")
        + delivery_row("accepted", "Accepted", "info", "Queue", "Accepted for U2 · waiting for the run to start.")
    ) + f"""<p class="draft-note">{QUEUE_EDIT_BASIS}</p>"""
    queue_edit_pane = pane("builder", "U2 · Builder", "Working · Shared controls · Last activity 10:43 · Attempt 2", u2_transcript,
                           composer_html=composer("direct", "Message U2", "Message U2 directly…", "Also check the migration notice.",
                                                   link("Stop U2", "crew-direct-stopped") + link("Queue for U2", "crew-direct-edit") + link("Steer U2", "crew-direct-edit", "primary"),
                                                   extra=queue_edit,
                                                   foot=icon("shield") + """Direct to U2 · Edit and Remove only while queued<span class="grow"></span>Park is deferred"""),
                           stats_html=u2_stats, motion="type")
    page("crew-direct-edit", "Direct queue · edit a queued message",
         """W11 round 12 queued edit: the bot pane shows the landed delivery list. Delivered keeps “Delivered” + “Steer” + the ack detail; a queued row shows the waiting prompt, “Queued · not sent · editable”, Edit and Remove; Edit opens an inline textarea (prefilled from the waiting prompt or the persisted edit draft) with Save and Cancel, where Save sends PATCH and replaces the waiting prompt without starting a run and Cancel restores the row. Accepted keeps “Accepted” + “Queue” + the ack detail and has no queue controls. Refusals surface the service message and refresh the row; nothing changes optimistically. Design id aligned with the landed app preview id; crew-direct-queue-edit remains an alias hash. Park stays deferred with no Park control.""",
         single(queue_edit_pane))

    # Direct queue: removed/declined row, uncertain and delivered rows
    queue_removed = delivery(
        delivery_row("delivered", "Delivered", "good", "Steer", "Delivered to U2’s running turn.")
        + delivery_row("declined", "Declined", "bad", "Queue · Removed before it started.", "Declined · Removed before it started.")
        + delivery_row("queued", "Queued", "wait", "Also check Escape returns focus to the trigger.", "Queued · not sent · editable", actions=queue_actions)
        + delivery_row("uncertain", "Uncertain", "wait", "Send", "Delivery uncertain · the bot may have received it. Check the conversation before sending again.")
    ) + f"""<p class="draft-note">{QUEUE_REMOVED_BASIS}</p>"""
    queue_removed_pane = pane("builder", "U2 · Builder", "Working · Shared controls · Last activity 10:43 · Attempt 2", u2_transcript,
                              composer_html=composer("direct", "Message U2", "Message U2 directly…", "",
                                                      link("Stop U2", "crew-direct-stopped") + link("Queue for U2", "crew-direct-removed") + link("Steer U2", "crew-direct-removed", "primary"),
                                                      extra=queue_removed,
                                                      foot=icon("shield") + """Direct to U2 · removed messages are declined, never delivered"""),
                              stats_html=u2_stats, motion="type")
    page("crew-direct-removed", "Direct queue · removed and settled messages",
         """W11 round 12 queued remove: a message removed in another window reads “Declined · Queue · Removed before it started.” with “Declined · Removed before it started.” and has no prompt, no Retry and no Edit/Remove; when removed here the prompt stays in the local persisted entry with Retry under the same durable client id, and Retry re-POSTs it as queued. Delivered keeps its chip/action label/ack; Uncertain keeps “Uncertain” + “Send” + “Delivery uncertain · the bot may have received it. Check the conversation before sending again.” and is never treated as delivered or removed. Edit/Remove appear only on queued rows still waiting. Design id aligned with the landed app preview id; crew-direct-queue-removed remains an alias hash.""",
         single(queue_removed_pane))

    # Queued / edited / declined rows with attachment snapshots (W9 exact labels/aria/fixture values).
    queued_notes = """<div class="callout"><b>Queued, edited, removed</b><ul class="key-list"><li><span><strong>Queued rows</strong> (shown): text + metadata-only chips (name + “Image · 240 KB” / “File · 18 KB”, no remove) + “Queued · not sent · editable” + Edit/Remove; no thumbnail; aria group <code>Attachments on the queued message</code>. Image chips carry the image glyph; file chips carry no icon. <code>DirectBotMessage.attachments</code> is always an array of <code>{id, name, mime, size, kind}</code> snapshots — no bytes, paths or secret text.</span></li><li><span><strong>Inline editor</strong> (shown): textarea prefilled with the waiting prompt, the same metadata chips, Save/Cancel; aria group <code>Attachments on this queued message</code>; Save sends PATCH and replaces the waiting prompt without starting a run; Cancel restores the row; edit preserves attachments.</span></li><li><span><strong>Declined / removed (shown):</strong> remove-before-start keeps the declined row (“Queue · Removed before it started.” / “Declined · Removed before it started.”) with its snapshot chips as history (aria <code>Attachments on this message</code>) and releases the ids; nothing is delivered. Delivered/accepted rows keep the snapshot; a removed/failed local retry row uses <code>Attachments on the failed message</code> and Retry resends the same attachment ids under the same durable client id. If an attachment was deleted after acceptance, the worker’s <code>&lt;crew_attachments trust="data"&gt;</code> block names it unavailable — UI metadata still shows the snapshot.</span></li><li><span>Uploads finish before queue; validation is pre-enqueue (“That attachment is not ready.”). Exact fixture values from W9: queued text “Review the attached spec” with keyboard-spec.png (240 KB, Image) + focus-trace.log (18 KB, File); see crew-direct-attachments and crew-direct-attachment-unsupported/error.</span></li></ul></div>"""
    q_att_chips = att_image(name="keyboard-spec.png", remove=False, meta_only=True) + att_file(remove=False, meta_only=True)
    queued_att_state = delivery(
        delivery_row("queued", "Queued", "wait", "Review the attached spec", "Queued · not sent · editable", actions=queue_actions, chips=q_att_chips, chips_label="Attachments on the queued message")
        + delivery_row("queued", "Queued", "wait", "", "", editing="Review the attached spec before the dialog check.", chips=q_att_chips, chips_label="Attachments on this queued message")
        + delivery_row("declined", "Declined", "bad", "Queue · Removed before it started.", "Declined · Removed before it started. · attachments released; snapshot kept as history", chips=q_att_chips, chips_label="Attachments on this message")
    ) + """<p class="draft-note">Queued rows keep metadata-only attachment chips (name + Image · 240 KB / File · 18 KB, image glyph only for images); inline editing keeps the same attachments and Save replaces the waiting prompt without starting a run. A declined row keeps its snapshot chips as history and nothing was delivered.</p>"""
    queued_att_pane = pane("builder", "U2 · Builder", "Working · Shared controls · Last activity 10:43 · Attempt 2", queued_notes + u2_transcript,
                           composer_html=composer("direct", "Message U2", "Message U2 directly…", "Also check the migration notice.",
                                                   link("Stop U2", "crew-direct-stopped") + link("Queue for U2", "crew-direct-edit") + link("Steer U2", "crew-direct-edit", "primary"),
                                                   extra=queued_att_state,
                                                   foot=icon("shield") + """Direct to U2 · Edit and Remove only while queued<span class="grow"></span>Attachments shown as metadata on waiting rows""", attach_glyph="paperclip", attach_label="Attach files"),
                           stats_html=u2_stats, motion="type")
    page("crew-direct-queued-attachments", "Direct queue · queued message with attachments",
         """Round 16 queued/declined message with attachments (W9 exact labels/aria and fixture values; W2 v1). A waiting message keeps its text and metadata-only attachment chips (<strong>name + Image · 240 KB / File · 18 KB</strong>, no remove, image glyph for images, no file icon) with <strong>Queued · not sent · editable</strong> plus Edit and Remove; aria group “Attachments on the queued message”. The inline editor shows the same chips (aria “Attachments on this queued message”) and Save/Cancel; Save replaces the waiting prompt without starting a run; edit preserves attachments. Remove-before-start keeps the declined row with the snapshot chips as history (aria “Attachments on this message”) and releases the ids; nothing is delivered. Delivered/accepted rows keep the snapshot; a removed/failed local retry row uses “Attachments on the failed message” and Retry resends the same attachment ids under the same durable client id. Uploads finish before queue; validation is pre-enqueue (“That attachment is not ready.”). No queue action sends or starts a run.""",
         single(queued_att_pane))

    # Narrow direct conversation
    narrow_switch = ("""<div class="narrow-switch" role="tablist" aria-label="Conversations">"""
                     """<a role="tab" aria-selected="false" href="#crew-direct-narrow">Chief of Staff · idle</a>"""
                     """<a role="tab" aria-selected="true" class="active" href="#crew-direct-narrow">U2 · Builder · working</a></div>""")
    narrow_delivery = delivery(delivery_row("queued", "Queued", "wait", "Also check Escape returns focus.", "Queued · not sent · editable", actions=queue_actions, chips=att_image(remove=False, meta_only=True)))
    narrow_extra = quote_chip + att_strip(att_image(), att_file()) + narrow_delivery
    narrow_pane = pane("builder", "U2 · Builder", "Working · Shared controls · Last activity 10:41", u2_transcript,
                       top=narrow_switch, todos=todo_dock(False),
                       composer_html=composer("direct", "Message U2", "Message U2 directly…", "Focus the dialog on open and keep Escape returning to the trigger.",
                                               link("Stop U2", "crew-direct-stopped") + link("Queue for U2", "crew-direct-edit") + link("Steer U2", "crew-direct-narrow", "primary"),
                                               extra=narrow_extra,
                                               foot=icon("shield") + """Enter: Steer U2<span class="grow"></span>Recipient visible before typing""", attach_glyph="paperclip", attach_label="Attach files"),
                       stats_html=u2_stats + """<p class="draft-note">Chief of Staff draft kept separately. Switching panes preserves drafts, scroll, selection and attachments; opening history never starts a run.</p>""")
    narrow_body = NAV() + """<div class="crew-workspace">""" + narrow_pane + "</div>"
    page("crew-direct-narrow", "Two conversations · narrow",
         """Narrow layout switches conversations with the top tabs (Round 16: the quote chip, image/file attachment chips — thumbnail or image glyph, name + Image · 240 KB / File · 18 KB, remove × — and queued-row metadata chips wrap above the field; the paperclip Attach files picker stays reachable and is shown only for the direct recipient). Ownership hint: “Attachments stay in this direct draft; changing the recipient never moves them.” The recipient stays visible before typing and on Send; switching to Ask Chief about U2 hides the chips and attach control and switching back restores them. A queued message keeps its status chip, Edit and Remove above the composer; a metadata image chip keeps its image glyph; inline editing and removal stay in place and fit the 420 px sheet. Escape returns focus from the recipient selector to the composer. W9 landed copy; design ahead pending captures.""",
         narrow_body, narrow=True)

    # ---------------------------------------------------------------- To-dos above the composer
    todo_items = [
        ("completed", "Complete", "Read the dialog code and keyboard fixture"),
        ("completed", "Complete", "Audit the current focus order"),
        ("completed", "Complete", "Map Escape and close behaviour"),
        ("in_progress", "In progress", "Add the focus trap to the settings dialog"),
        ("in_progress", "In progress", "Update the keyboard handler for Escape"),
        ("pending", "Pending", "Verify Escape returns focus to the trigger"),
        ("pending", "Pending", "Check the narrow dialog layout"),
        ("pending", "Pending", "Run the keyboard fixture for the current revision"),
        ("pending", "Pending", "Compare with the settings dialog"),
        ("pending", "Pending", "Report evidence and open questions to Chief"),
    ]
    def todo_pane(dock, composer_extra="", composer_draft="", foot_extra="", actions=None, policy="Finite · 20 turns", policy_attr="finite", show_policy=False, status=None, paused_reason=""):
        transcript = u2_transcript
        act = actions if actions is not None else link("Stop U2", "crew-direct-stopped", "primary")
        policy_line = ""
        if show_policy:
            state = (f'<span class="todo-reason"><b>Stop reason:</b> {paused_reason}</span>' if paused_reason
                     else '<span class="todo-reason">No stop reason while running</span>')
            policy_line = f'<p class="todo-policy" data-execution-policy="{policy_attr}"><span class="pill sm">{policy}</span>{state}</p>'
        return pane("builder", "U2 · Builder", status or "Working · Shared controls · Last activity 10:43", transcript,
                    todos=dock,
                    composer_html=composer("direct", "Message U2", "Message U2 directly…", composer_draft, act,
                                            extra=composer_extra + policy_line,
                                            foot=icon("shield") + """Direct to U2 · sends once · no Chief turn""" + foot_extra),
                    stats_html=u2_stats, motion="type")
    page("crew-todos-collapsed", "To-dos · collapsed",
         """with ten items the dock starts collapsed and shows 3 complete · 1 in progress · 6 pending. Zero-count segments are omitted. The header is the trigger; expanding lists every item in source order. Adds Policy Continuous (no turn limit; no stop reason while running) and keeps Last activity 10:43, To-dos summary, Stop U2 and footer turns · completed steps · Cumulative 5,800,000 tokens · Context 51%.""",
         single(todo_pane(todo_dock(False, summary="3 complete · 1 in progress · 6 pending", note="10 items · collapsed by default. A summary with zero in progress reads 3 complete · 7 pending."), show_policy=True, policy="Continuous", policy_attr="continuous")))
    page("crew-todos-expanded", "To-dos · expanded",
         """expanded in source order for a worker paused at the turn budget. Starting a second task at 10:43 updates both active rows and the summary without closing or reopening the dock; a polite live region announces the change. Each row states Complete, In progress or Pending in text, not colour alone. Adds Paused + Stopped · turn budget and Policy Finite · 20 turns (design-ahead read projection); Turns 20 of 20 effective window (turns_used + step_count − 1; pauses at step 21); the current step remains the In progress rows; Continue U2 resets task_turns_used and gives another 20-turn window explicitly (goal stays Active; no automatic replacement attempt); Stop U2 stays available; footer readings retained; projection note visible.""",
         single(todo_pane(todo_dock(True, summary="3 complete · 2 in progress · 5 pending", items=todo_items, note="Source order. Second active task started at 10:43: the key handling and the dialog focus trap are both In progress. Paused at the turn budget (Stopped · turn budget; effective window 20 of 20, pauses at step 21); the goal stays Active; nothing re-runs automatically."), show_policy=True, policy="Finite · 20 turns", policy_attr="finite", status="Paused · Stopped · turn budget · Attempt 2 · Last activity 10:43", paused_reason="Stopped · turn budget", actions=link("Continue U2", "chat-live", "primary") + link("Stop U2", "crew-direct-stopped")) + """<p class="provider-sub" data-projection="policy-turn-budget-stop-label">Design-ahead read projection: policy, effective turn window and structured stop label are derived for display from the project profile and run fields; SessionWorker/CrewGoal do not persist them today. No new ledger or table; read-only projection.</p>"""))
    page("crew-todos-empty", "To-dos · no items",
         """With no items the dock renders nothing and reserves no space. The composer stays in place when the first item arrives; the shared board and provider steps are never mixed into this list.""",
         single(todo_pane("", composer_extra="""<p class="provider-sub" style="margin:0 0 6px">No to-dos yet. Nothing is reserved above the composer until a list exists.</p>""")))
    page("crew-todos-complete", "To-dos · all complete",
         """Finishing every task keeps the completed count: 10 complete. In progress and pending are zero and omitted. The list stays in the composer dock; the shared task list and the Chief plan are separate.""",
         single(todo_pane(todo_dock(False, summary="10 complete", note="All tasks finished · completed count retained. Zero counts omitted."))))
    # ---------------------------------------------------------------- Thread-scoped session panel
    def sp_section(label, count, inner):
        return (f"""<section class="sp-section" aria-label="{label}"><div class="sp-section-head"><b>{label}</b><span class="sp-count">{count}</span></div>""" + inner + "</section>")

    def session_panel(env, sections, sub="Remember notifications · Atlas / main", note="", stats=""):
        inner = (sp_section("Session stats", "", stats) if stats else "") + sp_section("Environment", "This thread", env) + "".join(sp_section(k, c, i) for k, c, i in sections)
        if note:
            inner += f"""<p class="sp-foot">{note}</p>"""
        return ("""<div class="session-panel" role="complementary" aria-label="Session panel"><div class="sp-head"><div class="sp-title"><b>Session</b>"""
                + f"""<small>{sub}</small></div><button aria-label="Close session panel">×</button></div><div class="sp-scroll">""" + inner + "</div></div>")

    env_full = ("""<dl class="sp-env"><dt>Execution host</dt><dd>Local service · this Mac</dd><dt>Runtime</dt><dd>DeepSeek Harness 0.3.0-rc.2 · bundled</dd><dt>Profile</dt><dd>Orbyn-owned ACP profile</dd><dt>Checkout</dt><dd>Atlas · main</dd></dl>""")
    def sp_row(dot, name, detail, meta, focus=False, log=False):
        cls = "sp-row focus" if focus else "sp-row"
        log_btn = f"""<button type="button" class="sp-log" aria-label="Log for {name}">Log</button>""" if log else ""
        return f"""<div class="{cls}"><span class="dot {dot}" aria-hidden="true"></span><div class="sp-main"><b>{name}</b><small>{detail}</small></div><span class="sp-meta">{meta}{log_btn}</span></div>"""
    def sp_fold(text):
        return f"""<button class="sp-fold"><span class="chev" aria-hidden="true">›</span>{text}</button>"""

    # ---------------------------------------------------------------- Question/answer outline (Pass 620)
    QUESTION_NOTE = ("Recorded engine question requests only; injected context, retries and tool output are never treated as "
                     "questions. Only advertised option labels are shown as choices; typed free text and secret answers never "
                     "appear, and no answer is fabricated.")
    QUESTION_SUMMARY = "5 · 1 pending · 2 answered · 2 closed"

    def q_marker(label, tone):
        return f"""<span class="pill sm {tone}">{label}</span>"""

    def q_prompt(header, question, options=(), *, multi=False, other=False, secret=False):
        if options:
            opts = """<ul class="crew-q-options">""" + "".join(f"<li>{o}</li>" for o in options) + "</ul>"
        else:
            opts = """<span class="crew-q-muted">No options advertised.</span>"""
        flags = []
        if multi:
            flags.append("""<span class="crew-q-flag">Multi-select</span>""")
        if other:
            flags.append("""<span class="crew-q-flag">Other allowed</span>""")
        if secret:
            flags.append("""<span class="crew-q-flag secret">Secret · answer never shown</span>""")
        head = f"""<b class="crew-q-header">{header}</b>""" if header else ""
        flag_html = f"""<div class="crew-q-flags">{''.join(flags)}</div>""" if flags else ""
        secret_note = ("""<small class="crew-q-muted">No answer value or choice is surfaced for this secret prompt.</small>"""
                       if secret else "")
        return f"""<li class="crew-q-prompt">{head}<p class="crew-q-question">{question}</p>{opts}{flag_html}{secret_note}</li>"""

    def q_row(state, marker, tone, asked, decided, worker, task, prompts, answer, answer_tone="", note=""):
        times = f"Asked {asked}" + (f" · Decided {decided}" if decided is not None else "")
        links = f"""<span class="crew-q-links">{worker}{task}</span>""" if (worker or task) else ""
        note_html = f"""<small class="crew-q-muted">{note}</small>""" if note else ""
        return (f"""<li class="crew-q-row" data-state="{state}"><div class="crew-q-head">{q_marker(marker, tone)}"""
                f"""<span class="crew-q-times">{times}</span>{links}</div><ol class="crew-q-prompts">{prompts}</ol>"""
                f"""<div class="crew-q-answer {answer_tone}">{answer}</div>{note_html}</li>""")

    def question_rows(linked=True):
        """Five recorded U2 questions covering Pending, Answered, Dismissed and Expired.

        The session panel links rows to the worker bot pane and shared task when both are in view; the
        worker Explain tab keeps the same worker/task as plain metadata (the worker is the panel subject).
        """
        if linked:
            w = """<button type="button" class="crew-q-link">Worker U2 · Builder</button>"""
            t1 = """<button type="button" class="crew-q-link">Task T-controls</button>"""
            t2 = """<button type="button" class="crew-q-link">Task T-keyboard</button>"""
        else:
            w = """<span class="crew-q-meta">Worker thread w-build</span>"""
            t1 = """<span class="crew-q-meta">Task T-controls</span>"""
            t2 = """<span class="crew-q-meta">Task T-keyboard</span>"""
        label_note = "Only advertised option labels are recorded; typed free text is never shown."
        return (
            q_row("pending", "Pending", "wait", "19:21", None, w, t1,
                  q_prompt("Command approval", "Run the test command in the worktree?",
                           ("Allow once", "Always allow this command", "Deny")),
                  "Awaiting answer.", "wait")
            + q_row("answered", "Answered", "good", "19:17", "19:18", w, t2,
                    q_prompt("Scope", "Which keyboard checks should run for this revision?",
                             ("Focus order", "Escape closes", "Dialog returns focus"), multi=True, other=True),
                    "Recorded choice: Focus order, Escape closes.", "good", label_note)
            + q_row("answered", "Answered", "good", "19:16", "19:16", w, t1,
                    q_prompt("Access code", "Enter the passcode to unlock the fixture.", secret=True),
                    "Answered · secret prompt; the answer value is masked and never shown.", "good")
            + q_row("expired", "Expired", "muted", "19:08", "Unknown", w, t2,
                    q_prompt("Review", "Which review path should the docs take?", ("Design review", "Docs review")),
                    "Expired without a recorded answer.", "muted")
            + q_row("dismissed", "Dismissed", "muted", "19:02", "19:03", w, t1,
                    q_prompt("Duplicate check", "Should the old keyboard fixture stay enabled?", ("Keep enabled", "Disable")),
                    "Dismissed · recorded choice: Keep enabled.", "muted", label_note)
        )

    def questions_inner(linked=True, summary=False):
        summary_html = f"""<div class="crew-q-summary">{QUESTION_SUMMARY}</div>""" if summary else ""
        label = "Questions" if linked else "Worker questions"
        return (summary_html + f"""<ul class="crew-q-list" aria-label="{label}">""" + question_rows(linked) + "</ul>"
                + f"""<p class="crew-q-note">{QUESTION_NOTE}</p>""")

    def all_questions_section():
        return ("Questions", QUESTION_SUMMARY, questions_inner(linked=True, summary=False))

    def context_compact():
        return ("""<div class="sp-row"><span class="dot good" aria-hidden="true"></span><div class="sp-main"><b>AGENTS.md</b>"""
                """<small>Workspace instructions · sha256:9f2c…41be · Confirmed by provider</small></div></div>"""
                + """<div class="sp-row"><span class="dot blue" aria-hidden="true"></span><div class="sp-main"><b>UI skill · SKILL.md</b>"""
                  """<small>Skill library · revision 7 · Included by Orbyn</small></div></div>""")

    def context_section():
        return ("Context", "2 sources", context_compact())

    def notice_compact():
        return ("""<div class="callout warn"><b>Checkpoint requested · U2 · Builder · Shared controls</b><p>Checkpoint requested at 10:56 · No answer yet. Work continues and was not cancelled.</p><div class="controls">""" + link("Open conversation", "crew-direct-empty") + """</div></div>"""
                + """<div class="callout warn"><b>Unexpected overlap · U2 and U3</b><p>Both wrote """
                """<code>src/features/settings/controls/keyboard.ts</code>. The new write is held; nothing was deleted or stopped. """
                """Resolve with one owner or a path split.</p></div>""")

    def notices_section():
        return ("Monitoring notices", "2", notice_compact())

    def deliverables_section():
        rows = (
            f"""<div class="deliverable-row">{face("builder", "", 24, halo=True)}<div class="deliverable-main"><b>src/features/settings/controls/keyboard.ts</b><small>Builder · revision e421c7 · Selected by person · 10:44</small><small>Verified by keyboard check for revision e421c7</small></div><div class="deliverable-end"><span class="pill sm good">Verified</span><button type="button" class="remove">Remove</button></div></div>"""
            + f"""<div class="deliverable-row">{face("designer", "", 24, halo=True)}<div class="deliverable-main"><b>docs/shared-controls.md</b><small>Designer · revision e421c7 · Presented by Chief · 10:42</small><small>Current digest differs; flag stays until a new verified pass</small></div><div class="deliverable-end"><span class="pill sm wait">Changed</span><button type="button" class="remove">Remove</button></div></div>"""
            + f"""<div class="deliverable-row">{face("builder", "", 24, halo=True)}<div class="deliverable-main"><b>fixtures/keyboard/missing.json</b><small>Builder · revision e421c7 · Selected by person · 10:41</small><small>Missing · last seen 10:41</small></div><div class="deliverable-end"><span class="pill sm bad">Missing</span><button type="button" class="remove">Remove</button></div></div>"""
        )
        return ("Deliverables", "3 · 1 verified · 1 changed · 1 missing", rows + """<p class="crew-q-note">Only selected final files; Present is in the task’s changed files. Presented files name the bot and revision and never imply every attempt or log is complete.</p><div class="controls">""" + link("View all deliverables", "crew-deliverables") + """</div>""")

    def panel_scrolled(sections, sub="Remember notifications · Atlas / main", foot=""):
        inner = "".join(sp_section(k, c, i) for k, c, i in sections)
        if foot:
            inner += f"""<p class="sp-foot">{foot}</p>"""
        return ("""<div class="session-panel" role="complementary" aria-label="Session panel"><div class="sp-head"><div class="sp-title"><b>Session</b>"""
                + f"""<small>{sub}</small></div><button aria-label="Close session panel">×</button></div><div class="sp-scroll">""" + inner + "</div></div>")

    def explain_tabs(active="Questions"):
        names = ("Context", "Questions", "Compaction", "Tool calls", "Outline", "Timeline", "Search", "History")
        return ("""<div class="crew-explain-tabs" role="tablist" aria-label="Execution details">"""
                + "".join(f"""<button type="button" role="tab" aria-selected="{str(n == active).lower()}" """
                          f"""class="crew-explain-tab{' active' if n == active else ''}">{n}</button>""" for n in names) + "</div>")

    workers_full = (
        sp_row("wait", "U3 · Reviewer", "Needs permission to read fixtures/keyboard.json · 2 min", """<span class="wait">Attention</span>""")
        + sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min · Local<br>Checkpoint requested at 10:56 · No answer yet", """<span class="blue">Running</span>""", True)
        + """<div class="sp-detail-card"><b>U2 · Builder · Attempt 2</b><small>Mode: Local (not isolated) · Elapsed 12 min<br>Attributable usage: 5,800,000 tokens · Context 51%<br>Last durable progress: Event-log replay fixtures pass; the resume boundary is recorded · recorded 12:05.<br>Completed steps 4 · Cache hit 85.87% · Tokens/sec ~65 tok/s · Effective model claude-sonnet-4.5 · Effort Medium.<br>Session cumulative 8,049,685 is not the cost of this attempt. U3’s usage is Unknown.<br>Chief asked for a progress checkpoint at 10:56 (possible stall).<br>Chief note: “Share what changed so far; no need to stop.”<br>No answer yet. The worker is still running; nothing was cancelled or stopped.<br>Plan restored at 10:31 · 3 items (1 unfinished) from the worker’s own last recorded pre-compaction plan, once.</small></div>"""
        + sp_row("", "U4 · Reviewer", "Waiting for U2 · 8 min<br>Last durable progress: Unknown<br>Completed steps Unknown · Cache hit Unknown · Tokens/sec Unknown · Effective model Unknown · Effort Unknown", "Waiting")
    )
    tasks_full = (
        sp_row("blue", "Shared controls", "In progress · U2 · owned lease", """<span class="blue">Running</span>""")
        + sp_row("", "Keyboard check", "Blocked by U2 · waiting for dispatch", "Waiting")
        + sp_row("", "Focus order review", "Blocked by U2", "Waiting")
        + sp_row("", "Escape behaviour review", "Blocked by U2", "Waiting")
        + sp_fold("Show 4 more · 2 blocked, 2 complete")
    )
    jobs_full = (
        sp_row("blue", "npm test -- keyboard", "Running · 2 min · U2 attempt 2", "2 min", log=True)
        + sp_row("blue", "vitest run settings", "Running · 4 min · thread level", "4 min", log=True)
        + sp_row("blue", "docs link check", "Running · 6 min · thread level", "6 min", log=True)
        + sp_fold("Show 9 more · 6 complete, 2 failed, 1 stopped")
    )
    stats_present = """<div class="sp-stats" data-session-stats-state="present" aria-label="Session statistics"><div><small>Completed steps</small><b>4</b></div><div><small>Cache hit</small><b>85.87%</b></div><div><small>Tokens/sec</small><b>~65 tok/s</b></div><div><small>Effective model</small><b>claude-sonnet-4.5</b></div><div><small>Effort</small><b>Medium</b></div></div>"""
    panel_html = session_panel(env_full, [("Workers", "3", workers_full), ("Shared tasks", "8 · 2 complete · 1 in progress · 5 blocked", tasks_full), ("Background jobs", "12 · 3 running · 9 settled", jobs_full), all_questions_section(), context_section(), notices_section(), deliverables_section()],
                               stats=stats_present, note="23 activity rows → 10 shown. Folded by lowest hidden weight first: Shared tasks hides 4, Background jobs hides 9. Full counts stay in the headers; rows are never hard-truncated. Environment is always shown. Questions (when present) follows Background jobs, then Context (when present), Monitoring notices and Deliverables last; the lower sections scroll — see session-panel-questions.")
    page("session-panel", "Session panel · 3 workers, 8 tasks, 12 jobs",
         """Thread-scoped session panel in the order Environment, Workers, Shared tasks, Background jobs, Questions (when present), Context (when present), Monitoring notices, Recovery (when present) and Deliverables last. Workers put attention first, then running, then waiting, then settled. Full counts stay visible when folded; above ten items the lower-weight section folds first, keeping up to four active rows. Questions renders only when the session view reports question rows; Context only for a trusted thread. Deliverables lists only selected final files with state pills and Remove; Present stays in the task’s changed files. Focus or hover a worker for mode, elapsed time and attributable usage; missing values stay Unknown. Escape returns focus to the trigger; switching threads clears the old selection.""",
         chat("chat-live") + panel_html)

    env_ten = ("""<dl class="sp-env"><dt>Execution host</dt><dd>Local service · this Mac</dd><dt>Runtime</dt><dd>DeepSeek Harness 0.3.0-rc.2 · bundled</dd><dt>Checkout</dt><dd>Atlas · main</dd></dl>""")
    workers_ten = (sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min", """<span class="blue">Running</span>""")
                   + sp_row("", "U3 · Reviewer", "Waiting for U2", "Waiting"))
    tasks_ten = (sp_row("blue", "Shared controls", "In progress · U2", """<span class="blue">Running</span>""")
                 + sp_row("done", "Read dialog code", "Complete · U2 · 10:18", """<span class="good">Complete</span>""")
                 + sp_row("", "Keyboard review", "Blocked by U2", "Waiting"))
    jobs_ten = (sp_row("blue", "npm test -- keyboard", "Running · 2 min · U2 attempt 2", "2 min", log=True)
                + sp_row("blue", "vitest run settings", "Running · 4 min · thread level", "4 min", log=True)
                + sp_row("good", "npm run build", "Complete · 1 min", "1 min", log=True)
                + sp_row("good", "docs link check", "Complete · 38 s", "38 s", log=True)
                + sp_row("bad", "lint workspace", "Failed · exit 1 · 12 s", "Failed", log=True))
    panel_ten = session_panel(env_ten, [("Workers", "2", workers_ten), ("Shared tasks", "3 · 1 complete · 1 in progress · 1 blocked", tasks_ten), ("Background jobs", "5 · 2 running · 3 settled", jobs_ten), all_questions_section(), context_section(), notices_section(), deliverables_section()],
                              stats=stats_present, note="Ten activity rows: no section auto-folds. All rows stay visible with full counts; only above ten does folding begin. Questions, Context, Monitoring notices and Deliverables follow when present, in that order.")
    page("session-panel-ten", "Session panel · ten items stay open",
         """At ten activity rows nothing auto-folds: every row stays visible with the same full counts. Questions (when present), Context (when present), Monitoring notices and Deliverables follow Background jobs in that order. Above ten, eligible sections fold from the lowest hidden weight, lower section first on ties, keeping up to four active rows; folding stops within the visible budget without hard-truncating rows.""",
         chat("chat-live") + panel_ten)

    narrow_workers = (sp_row("wait", "U3 · Reviewer", "Needs permission · 2 min", """<span class="wait">Attention</span>""")
                      + sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min<br>Checkpoint requested at 10:56 · No answer yet<br>Last durable progress: Event-log replay fixtures pass; the resume boundary is recorded · recorded 12:05<br>Completed steps 4 · Cache hit 85.87% · Tokens/sec ~65 tok/s · Effective model claude-sonnet-4.5 · Effort Medium", """<span class="blue">Running</span>""")
                      + sp_row("", "U4 · Reviewer", "Waiting for U2 · 8 min", "Waiting"))
    narrow_tasks = (sp_row("blue", "Shared controls", "In progress · U2", """<span class="blue">Running</span>""")
                    + sp_fold("Show 7 more · 5 blocked, 2 complete"))
    narrow_jobs = (sp_row("blue", "npm test -- keyboard", "Running · 2 min · U2", "2 min", log=True)
                   + sp_fold("Show 11 more · 9 settled"))
    panel_narrow = session_panel("""<dl class="sp-env"><dt>Execution host</dt><dd>Local service · this Mac</dd><dt>Runtime</dt><dd>DeepSeek Harness 0.3.0-rc.2</dd></dl>""",
                                 [("Workers", "3", narrow_workers), ("Shared tasks", "8 · 2 complete · 1 in progress · 5 blocked", narrow_tasks), ("Background jobs", "12 · 3 running · 9 settled", narrow_jobs), all_questions_section(), context_section(), notices_section(), deliverables_section()],
                                 stats=stats_present, note="Narrow sheet: the panel stays within the 420 px window, sections wrap, counts stay visible when folded, and Escape returns focus to the session trigger. Questions, Context, Monitoring notices and Deliverables follow Background jobs when present.")
    page("session-panel-narrow", "Session panel · narrow",
         """Narrow window: the thread-scoped panel opens as a sheet within bounds. Environment, Workers, Shared tasks, Background jobs, Questions (when present), Context (when present), Monitoring notices and Deliverables stack in order; section counts stay visible when folded; the close control sits in the header and Escape returns focus to the trigger that opened it. Switching threads clears the old selection before showing new data.""",
         chat("narrow-chat") + panel_narrow, narrow=True)

    order_panel = panel_scrolled(
        [all_questions_section(), context_section(), notices_section(), deliverables_section()],
        foot="Scrolled past Environment, Workers, Shared tasks and Background jobs. Questions follows Background jobs, before Context, Monitoring notices and Deliverables last (see crew-deliverables).",
    )
    page("session-panel-questions", "Session panel · Questions, Context, notices and Deliverables",
         """Session panel scrolled to the Questions section: Questions follows Background jobs, before Context, Monitoring notices and Deliverables last. Rows carry Pending, Answered, Dismissed and Expired markers, Asked and Decided times, prompt header, question and advertised options, Multi-select, Other allowed and Secret flags, recorded choice labels for non-secret prompts, and worker/task links that open the bot pane or expand the shared task when both are in view. Deliverables lists selected final files with state pills and Remove; Present stays in the task’s changed files. Secret answers and typed free text never appear; a link whose target is not in view stays plain text.""",
         chat("chat-live") + order_panel)
    # ---------------------------------------------------------------- Shared task details and ownership states
    task_detail = (
        """<div class="task-detail"><div class="task-meta"><h3>Shared controls</h3><span class="pill info">In progress</span><span class="chip">Task rev 4</span><span class="chip">Candidate e421c7</span></div>"""
        + """<p><b>Brief.</b> Make the notification controls in Settings → Notifications shared with the team. Preserve an explicit Off. Keep focus order in the dialog, return focus to the trigger on close, and make Escape close without saving. Own src/features/settings/controls/* and tests/keyboard/*. Do not edit the migration or docs. Run the keyboard fixture and report the result for the current revision.</p>"""
        + """<div class="task-grid">"""
        + """<div><small>Planned owner</small><b>U2 · Builder</b></div>"""
        + """<div><small>Actual owner</small><b>U2 · Builder · attempt 2</b></div>"""
        + """<div><small>Write scope</small><b>src/features/settings/controls/* · tests/keyboard/*<small>Advisory lease; overlapping writes are held, not deleted</small></b></div>"""
        + """<div><small>Task revision</small><b>4</b></div>"""
        + """<div><small>Git candidate</small><b>e421c7</b><small>Separate from task revision</small></div>"""
        + """<div><small>Claimed</small><b>10:14</b><small>Last activity 10:41</small></div>"""
        + """</div>"""
        + """<p><b>Acceptance checks</b></p><ul class="key-list"><li>Tab reaches every control once in visual order.</li><li>Escape closes the dialog and returns focus to the trigger.</li><li>Explicit Off survives a team-default change.</li><li>Tests run for the current candidate revision.</li></ul>"""
        + """<p><b>Observed results</b></p>"""
        + """<div class="verification-check"><div class="check-body"><b>Keyboard check</b><small>Passed for e421c7 · 12 assertions · keyboard-check.log</small></div><span class="pill good">Verified</span></div>"""
        + """<div class="verification-check"><div class="check-body"><b>Unit tests</b><small>Passed for e421c7 · 20 tests</small></div><span class="pill good">Verified</span></div>"""
        + """<div class="verification-check"><div class="check-body"><b>Docs check</b><small>Not observed for e421c7 · checklist complete, verification pending</small></div><span class="pill wait">Pending</span></div>"""
        + """<div class="verification-check"><div class="check-body"><b>Blockers</b><small>U3 and U4 wait for the keyboard check; U5 waits for U3 and U4.</small></div></div>"""
        + """<p class="provider-sub">Planned owner and actual owner are separate. A test command in the brief is an instruction until an actual result arrives. A worker cannot reassign another worker’s task; only the Chief may reassign. Releasing a claim never implies completion.</p>"""
        + """<div class="controls">""" + link("Open U2 conversation", "crew-direct-empty", "primary") + link("Verification evidence", "verification-evidence") + link("View job output", "background-jobs") + """</div></div>"""
    )
    crew_page("shared-task", "Shared task · Shared controls",
        """Expanded shared task detail: complete brief, planned versus actual owner, scope, acceptance checks, observed results and blockers. A test command in a brief is an instruction until a result arrives; planned and actual ownership stay separate; task revision and Git revision are different.""", task_detail)

    states = (
        """<p class="provider-sub">The same task can be Ready, Complete, Verified or unverified. Keep worker outcome, task outcome and verification separate; never claim a state the evidence does not support.</p>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Keyboard check</h3><span class="pill wait">Ready · waiting for dispatch</span><span class="chip">Task rev 5</span></div>"""
        + """<p>U2’s prerequisite completed and the dependency graph is committed. The task reads <b>Ready</b> until Orbyn confirms a dispatch. Planned owner <b>U2 · Builder</b>; actual owner <b>—</b>. A ready row alone never starts a writer.</p>"""
        + """<p class="provider-sub">Releasing a claim does not imply completion. At the ten-item boundary the row stays Ready; a late duplicate event cannot create a second attempt.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Keyboard fixture</h3><span class="pill muted">Completed · Verification unknown</span><span class="chip">Task rev 3</span></div>"""
        + """<p>Contributor <b>U1 · Researcher</b>; closing owner <b>Chief of Staff</b>. U1’s turn errored and the Chief later completed the task. No evidence for the current candidate arrived, so the task reads Completed · Verification unknown rather than Verified.</p>"""
        + """<p class="provider-sub">A completed result stays historical when work is reopened; a new attempt gets a new claim and revision. A lead closing work does not establish a passing check.</p></div>"""
        + """<div class="callout"><b>Race and stale completion</b><p>Two claims race for task revision 4; only the first attempt owns the work. A completion sent against revision 2 is refused. The owner re-reads revision 3 before acting; Orbyn never quietly takes ownership on the user’s behalf.</p></div>"""
        + """<div class="callout"><b>Reassignment authority</b><p>The Chief may reassign. A worker cannot reassign another worker’s task. Planned and actual owners stay separate, and late results from a superseded owner are rejected. Moving active work requires a checkpoint, reconciled changes and release of the old claim.</p></div>"""
        + """<div class="callout"><b>Task revision versus Git revision</b><p>The task revision detects concurrent edits; the Git revision validates evidence. A changed candidate invalidates prior verification where the check depends on that candidate. That is why a task can be complete while verification is unknown.</p></div>"""
    )
    crew_page("shared-task-states", "Shared task · ownership and verification states",
        """Ready until dispatch is confirmed, Completed · Verification unknown, race and stale completion, reassignment authority and the difference between task revision and Git revision. Releasing a claim never implies completion.""", states)

    # ---------------------------------------------------------------- Background jobs
    def job_row(name, dot, detail, actions="", output="", fail=False):
        cls = "job-row fail" if fail else "job-row"
        return (f"""<div class="{cls}"><div class="job-head"><span class="dot {dot}" aria-hidden="true"></span><div class="job-main"><b>{name}</b><small>{detail}</small></div><div class="job-actions">{actions}</div></div>{output}</div>""")
    running_output = ("""<div class="job-output"><pre> RUN  v3.2.1 /Users/example/atlas
 ✓ settings/keyboard.spec.ts (12 tests) 1.84s
 ✓ settings/preferences.spec.ts (8 tests) 0.62s</pre><div class="job-gap">Output gap · 10:32–10:35 · log stream disconnected. Reconnected at 10:35; missing lines are not reconstructed.</div><pre> ✓ focus returns to trigger
 ✓ Escape closes without saving
 Test Files  2 passed (2)</pre></div>""")
    def job_log_panel(title, pill_tone, pill, status, controls, *, notes="", lines="", alert="", foot=""):
        note_html = "".join(n if n.startswith("<") else f"""<p class="job-log-note">{n}</p>""" for n in notes)
        pre = f"""<pre class="job-log-pre" tabindex="0" aria-label="Log of {title}">{lines}</pre>""" if lines else ""
        foot_html = f"""<p class="job-log-foot">{foot}</p>""" if foot else ""
        return (f"""<div class="job-log" role="region" aria-label="Log panel for {title}"><div class="job-log-head"><div class="job-log-title"><small>{status}</small></div><div class="job-log-actions">{controls}</div></div>{alert}{pre}{foot_html}{note_html}</div>""")

    def log_state_table(rows):
        return ("""<div class="pw-table-wrap"><table class="pw-table" aria-label="Job log states"><thead><tr><th scope="col">Phase</th><th scope="col">Status line (exact)</th><th scope="col">Empty / notes</th><th scope="col">Controls</th></tr></thead><tbody>"""
                + "".join(f"""<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td><td>{d}</td></tr>""" for a, b, c, d in rows)
                + "</tbody></table></div>")

    JOB_RUN_LINES = """ RUN  v3.2.1 · atlas
 ✓ settings/keyboard.spec.ts (12 tests) 1.84s
 ✓ settings/preferences.spec.ts (8 tests) 0.62s
 · setup token: [redacted]
 ✓ focus returns to trigger
 ✓ Escape closes without saving
 Test Files  2 passed (2)"""
    JOB_BUILD_LINES = """ RUN  npm run build
 ✓ tsc --noEmit
 ✓ vite build
 ✗ chunk size warning exceeded · exit 1
 Build finished with 1 error at 10:34"""
    JOB_RULES = ("""<div class="callout"><strong>Recorded log only</strong><ul class="key-list"><li><span><strong>Log</strong> opens the recorded log tail for that job row; <strong>Hide log</strong> closes it and <strong>Close log</strong> is the panel close control. <strong>Show output</strong> and <strong>Stop</strong> stay unchanged.</span></li><li><span>The header names the job row (title, kind, task or thread level, state) and the selected thread — never a filesystem path, and the read accepts no arbitrary path. Only <code>background.task.*</code> logs recorded for that thread or its known workers are read; an unknown or other-thread job is 404.</span></li><li><span>The first poll returns the last ≤64 KiB; later polls are deltas from <code>next_cursor</code> (~1 s while tailing and visible, paused when hidden, stopped on ended). A skipped flag replaces the buffer and shows “Earlier log lines were skipped · showing the last 64 KiB.”; the local view bound shows “This view keeps only the last 64 KiB of log.”</span></li><li><span>The <code>&lt;pre&gt;</code> is bounded (≈180 px), scrollable and focusable; the log text is always redacted (<code>[redacted]</code>), never raw. No unredacted content or arbitrary path is ever shown or accepted.</span></li></ul></div>""")

    jobs = (
        """<div class="summary-strip"><span>Thread <b>Remember notifications</b></span><span>Total <b>12 jobs</b></span><span><b>3 running</b> · 9 settled</span><span>Log is read on demand</span></div>"""
        + """<div class="task-detail">"""
        + job_row("npm test -- keyboard", "blue", "Running · 2 min · U2 attempt 2 · job_01J…K2", """<button>Stop</button><button aria-expanded="false">Show output</button><button aria-expanded="false">Log</button>""")
        + job_row("vitest run settings", "blue", "Running · 4 min · thread level · job_01J…K5", """<button>Stop</button><button aria-expanded="true">Hide output</button><button aria-expanded="false">Log</button>""", running_output)
        + job_row("npm run build", "bad", "Failed · exit 1 · 1 min · job_01J…K7", """<button aria-expanded="false">Show output</button><button aria-expanded="false">Log</button>""", "", True)
        + job_row("docs link check", "good", "Stopped · killed · 3 min · job_01J…K9", """<button aria-expanded="false">Show output</button><button aria-expanded="false">Log</button>""")
        + job_row("fixture upload", "", "Running · 6 min · thread level · no reliable task ID", """<button>Stop</button><button aria-expanded="false">Show output</button><button aria-expanded="false">Log</button>""")
        + """</div>"""
        + """<div class="callout"><b>Status and duration without a log stream</b><p>Rows show status and duration without opening output. Use Log for the recorded log tail on demand; Show output still loads output and subscribes. Expanding loads output and subscribes; closing or switching threads unsubscribes. A nonzero exit shows failure even when the row is collapsed. Stop appears only for a stoppable job; a settled job has no Stop. Missing lines are not reconstructed and gaps are not inferred.</p></div>"""
        + """<div class="callout"><b>Thread-level jobs and example counts</b><p>A job without a reliable task ID stays at thread level and is never attached to a worker by matching text. Twelve is the example count, not a hard-coded limit; the observed lead run registered far more jobs than the twelve shown in one screenshot.</p></div>"""
        + controls(("Live log tail", "crew-job-log", "primary"), ("Log ended", "crew-job-log-ended"), ("Log unavailable", "crew-job-log-unavailable"), ("Verification evidence", "verification-evidence"))
    )
    crew_page("background-jobs", "Background jobs",
        """Job rows show status and duration without opening a log stream. Each row has a Log affordance (Hide log while open) for the recorded tail on demand; Log, Show output and Stop stay separate. A nonzero exit is failure; Stop is only for a stoppable job; unlinked jobs stay at thread level; missing lines are not reconstructed and gaps are not inferred. Live states: crew-job-log, crew-job-log-ended, crew-job-log-unavailable and crew-job-log-states.""", jobs)

    # ---------------------------------------------------------------- Background job live log tail (Pass 624, design ahead)
    job_log_open = (
        """<div class="summary-strip"><span>Thread <b>Remember notifications</b></span><span>Job <b>npm test -- keyboard</b></span><span><b>Running</b> · U2 attempt 2</span><span>Recorded log tail</span></div>"""
        + """<div class="task-detail">"""
        + job_row("npm test -- keyboard", "blue", "Running · 2 min · U2 attempt 2 · job_01J…K2", """<button>Stop</button><button aria-expanded="false">Show output</button><button aria-expanded="true">Hide log</button>""",
                  job_log_panel("npm test -- keyboard", "good", "Tailing", "Tailing log · live",
                                """<button type="button">Copy log</button><button type="button">Stop tailing</button><button type="button">Close log</button>""",
                                notes=[f"""<p class="job-log-note warn">Earlier log lines were skipped · showing the last 64 KiB.</p>"""],
                                lines=JOB_RUN_LINES, foot="Secrets are redacted."),
                  False)
        + """</div>"""
        + JOB_RULES
        + """<div class="controls">""" + link("Log ended", "crew-job-log-ended", "primary") + link("Log unavailable", "crew-job-log-unavailable") + link("All log states", "crew-job-log-states") + link("Background jobs", "background-jobs") + """</div>"""
    )
    crew_page("crew-job-log", "Background jobs · live log tail",
        """Recorded job log tail, tailing state (`crew-job-log`): the job row shows `Hide log` while open; the panel header names the job and state — never a filesystem path — with `Tailing log · live`, `Copy log` / `Stop tailing` / `Close log`; a skipped banner (`Earlier log lines were skipped · showing the last 64 KiB.`) replaces the buffer on `truncated:true`; a bounded, focusable, scrollable `<pre>` holds redacted log lines; polling is a delta from `next_cursor` only while visible and not ended. Other states: ended (`crew-job-log-ended`), unavailable (`crew-job-log-unavailable`) and the design-only reference (`crew-job-log-states`).""", job_log_open)

    job_log_ended = (
        """<div class="summary-strip"><span>Thread <b>Remember notifications</b></span><span>Job <b>npm test -- keyboard</b></span><span><b>Complete</b> · 1 min</span><span>Recorded log tail</span></summary>"""
        + """<div class="task-detail">"""
        + job_row("npm test -- keyboard", "good", "Complete · 1 min · U2 attempt 2 · job_01J…K2", """<button aria-expanded="false">Show output</button><button aria-expanded="true">Hide log</button>""",
                  job_log_panel("npm test -- keyboard", "muted", "Ended", "Log ended · the job finished; no more lines will arrive.",
                                """<button type="button">Copy log</button><button type="button">Close log</button>""",
                                lines=JOB_RUN_LINES, foot="Secrets are redacted."),
                  False)
        + """</div>"""
        + """<div class="callout"><b>Ended log</b><p>When the service reports <code>ended:true</code>, polling stops and the panel keeps the recorded tail with Copy log / Close log. If the job wrote nothing, the panel shows “The job finished without writing log output.” The job row still carries its own state; the log does not invent lines and never offers Stop.</p></div>"""
        + """<div class="controls">""" + link("Tailing log", "crew-job-log", "primary") + link("Log unavailable", "crew-job-log-unavailable") + link("All log states", "crew-job-log-states") + """</div>"""
    )
    crew_page("crew-job-log-ended", "Background jobs · log ended",
        """Ended state for the recorded job log (`crew-job-log-ended`): row `Hide log`; header `Log ended · the job finished; no more lines will arrive.`; controls `Copy log` and `Close log` (no Stop tailing); the bounded redacted `<pre>` keeps the final tail; an empty ended job reads `The job finished without writing log output.` No polling after ended, no invented lines, no Stop on a settled job.""", job_log_ended)

    job_log_unavailable = (
        """<div class="summary-strip"><span>Thread <b>Remember notifications</b></span><span>Job <b>fixture upload</b></span><span><b>Running</b> · 6 min</span><span>Thread level</span></div>"""
        + """<div class="task-detail">"""
        + job_row("fixture upload", "", "Running · 6 min · thread level · no reliable task ID", """<button>Stop</button><button aria-expanded="false">Show output</button><button aria-expanded="true">Hide log</button>""",
                  job_log_panel("fixture upload", "muted", "Unavailable", "Log unavailable · no log is recorded for this job, or the recorded log is missing or expired.",
                                """<button type="button">Close log</button>"""),
                  False)
        + """</div>"""
        + """<div class="callout"><b>Unavailable is not empty and not an error</b><p>When the service reports <code>available:false</code>, the buffer is cleared and the panel says “Log unavailable · no log is recorded for this job, or the recorded log is missing or expired.” The job row keeps its real state (running, failed, stopped or complete); no Retry is offered for an unavailable log. An empty but available tailing log reads “No log output yet.”; an empty ended log reads “The job finished without writing log output.”</p></div>"""
        + """<div class="controls">""" + link("Tailing log", "crew-job-log", "primary") + link("Log ended", "crew-job-log-ended") + link("Error and other states", "crew-job-log-states") + """</div>"""
    )
    crew_page("crew-job-log-unavailable", "Background jobs · log unavailable",
        """Unavailable log state (`crew-job-log-unavailable`): row `Hide log` on a thread-level job; header `Log unavailable · no log is recorded for this job, or the recorded log is missing or expired.`; controls `Close log` only (no Retry for unavailable); the job row keeps its real state; empty-tail and empty-ended copy stay distinct; no arbitrary path, no invented lines, no raw content.""", job_log_unavailable)

    job_log_states = (
        """<div class="summary-strip"><span>Thread <b>Remember notifications</b></span><span>Job <b>npm run build</b></span><span><b>Failed</b> · exit 1</span><span>Recorded log tail</span></div>"""
        + """<div class="task-detail">"""
        + job_row("npm run build", "bad", "Failed · exit 1 · 1 min · job_01J…K7", """<button aria-expanded="false">Show output</button><button aria-expanded="true">Hide log</button>""",
                  job_log_panel("npm run build", "bad", "Error", "Couldn't read this job's log · The service didn't answer. Retry when the service is reachable.",
                                """<button type="button">Retry</button><button type="button">Close log</button>"""),
                  True)
        + """</div>"""
        + """<h3 class="provider-h">Log states</h3>"""
        + log_state_table([
            ("""<b>loading</b>""", """Loading log…""", """Empty: `No log output yet.`""", """Close log"""),
            ("""<b>tailing</b>""", """Tailing log · live""", """Empty: `No log output yet.` Plus skipped or trimmed notes below.""", """Copy log · Stop tailing · Close log"""),
            ("""<b>ended</b>""", """Log ended · the job finished; no more lines will arrive.""", """Empty: `The job finished without writing log output.`""", """Copy log · Close log"""),
            ("""<b>unavailable</b>""", """Log unavailable · no log is recorded for this job, or the recorded log is missing or expired.""", """No Retry; job row keeps its real state.""", """Close log"""),
            ("""<b>stopped</b>""", """Tailing stopped.""", """Person stopped tailing; buffer kept as read so far.""", """Copy log · Resume tailing · Close log"""),
            ("""<b>error</b>""", """Couldn't read this job's log · {service message}""", """Fallback: `Couldn't read this job's log · The service didn't answer. Retry when the service is reachable.`""", """Retry · Close log"""),
            ("""<b>notes</b>""", """—""", """skipped: `Earlier log lines were skipped · showing the last 64 KiB.`; trimmed: `This view keeps only the last 64 KiB of log.`""", """Copy log → `Copied`; failure alert `Couldn’t copy the log.`"""),
        ])
        + """<div class="callout"><b>Bounded and honest</b><p>The log region is a bounded, focusable, scrollable <code>&lt;pre&gt;</code> (≈180 px). The first poll returns the last ≤64 KiB; later polls are deltas from <code>next_cursor</code> (~1 s only while visible and tailing; paused when hidden; stopped on ended). <code>truncated:true</code> replaces the buffer; the service text is always redacted. No arbitrary path is accepted or shown and no raw/unredacted content is returned; unknown or other-thread jobs are 404. This reference is design-only; W11 covers these phases in tests.</p></div>"""
        + """<div class="controls">""" + link("Tailing log", "crew-job-log", "primary") + link("Log ended", "crew-job-log-ended") + link("Log unavailable", "crew-job-log-unavailable") + link("Background jobs", "background-jobs") + """</div>"""
    )
    crew_page("crew-job-log-states", "Background jobs · log states",
        """Design-only reference for the job log phases W11 owns in tests: error example on a failed job (`Couldn't read this job's log · The service didn't answer. Retry when the service is reachable.`, Retry + Close log) plus the exact status copy and controls for loading, tailing, ended, unavailable, stopped and error; skipped/trimmed notes; empty handling (`No log output yet.` vs `The job finished without writing log output.`); Copy log → `Copied` and copy failure `Couldn’t copy the log.`; redaction and bounded-scroll rules; no arbitrary path.""", job_log_states)

    job_log_narrow = (
        """<div class="summary-strip"><span>Thread <b>Remember notifications</b></span><span><b>Running</b> · npm test -- keyboard</span></div>"""
        + """<div class="task-detail">"""
        + job_row("npm test -- keyboard", "blue", "Running · 2 min · U2", """<button>Stop</button><button aria-expanded="true">Hide log</button>""",
                  job_log_panel("npm test -- keyboard", "good", "Tailing", "Tailing log · live",
                                """<button type="button">Copy log</button><button type="button">Stop tailing</button><button type="button">Close log</button>""",
                                notes=[f"""<p class="job-log-note warn">Earlier log lines were skipped · showing the last 64 KiB.</p>"""],
                                lines=JOB_RUN_LINES, foot="Secrets are redacted."),
                  False)
        + """</div>"""
        + """<div class="callout"><b>Narrow log</b><p>The row wraps its actions; the log header stacks the status under the title and wraps Copy log / Stop tailing / Close log; the bounded <code>&lt;pre&gt;</code> scrolls inside the card, so the page has one vertical scroll owner and no sideways scroll. Same redaction, skipped/trimmed notes and no-path rule as desktop.</p></div>"""
        + """<div class="controls">""" + link("Live log tail (desktop)", "crew-job-log", "primary") + link("Background jobs", "background-jobs") + """</div>"""
    )
    crew_page("crew-job-log-narrow", "Background jobs · live log · narrow",
        """Narrow 420 px pass for the job log tail: row actions wrap, header stacks status and text-link controls, the bounded focusable `<pre>` scrolls inside the card (no sideways scroll), skipped/trimmed notes and redaction stay visible. Light, Dark and Dim.""", job_log_narrow, narrow=True)

    # ---------------------------------------------------------------- Verification evidence
    verification = (
        """<div class="task-detail"><div class="task-meta"><h3>Shared controls · verification</h3><span class="pill good">Verified</span><span class="chip">Candidate e421c7</span></div>"""
        + """<div class="verification-check"><div class="check-body"><b>Keyboard check</b><small>Passed for e421c7 · 12 assertions · evidence: keyboard-check.log</small></div><span class="pill good">Verified</span></div>"""
        + """<div class="verification-check"><div class="check-body"><b>Unit tests</b><small>Passed for e421c7 · 20 tests · evidence: unit-tests.log</small></div><span class="pill good">Verified</span></div>"""
        + """<div class="verification-check"><div class="check-body"><b>Accessibility check</b><small>Not required for this task</small></div><span class="pill muted">Not required</span></div>"""
        + """<div class="verification-check"><div class="check-body"><b>Docs check</b><small>Stale · passed on earlier candidate e421a0; docs changed after the check</small></div><span class="pill wait">Verification pending</span></div>"""
        + """<p class="provider-sub">Verification matches the current candidate revision. A changed candidate invalidates prior verification where the check depends on it; older evidence stays historical, never relabelled as current.</p></div>"""
        + """<div class="callout warn"><b>Checklist complete · Verification pending</b><p>U2 marked its checklist complete. The required docs check for candidate e421c7 has not arrived. The Chief asks for the missing authorized check once and holds dependent work; unrelated tasks are not blocked. A checklist alone never triggers success motion or a Verified badge.</p><div class="controls">""" + link("Schedule the missing check", "crew-timeline") + link("Open the task", "shared-task") + """</div></div>"""
        + """<div class="callout"><b>Completed · Verification unknown</b><p>The keyboard fixture task was completed by the Chief after U1’s turn errored. No evidence arrived for the current candidate, so the task reads Completed · Verification unknown. Worker outcome, task outcome and verification stay separate.</p></div>"""
        + """<div class="callout"><b>Retries are not new work</b><p>Automatic request retries are distinct from resuming a goal or starting a new worker. A passing check on a previous candidate does not verify the new one; a partially complete workflow can verify one module while another retries.</p></div>"""
        + controls(("Task detail", "shared-task", "primary"), ("Monitoring notices", "crew-monitoring"), ("Job output", "background-jobs"))
    )
    crew_page("verification-evidence", "Verification evidence",
        """Actual successful checks are shown separately from the result, tied to the current candidate revision. Checklist complete · Verification pending and Completed · Verification unknown are explicit states; a checklist alone is never Verified.""", verification)
    # ---------------------------------------------------------------- Chief monitoring notices
    notices = [
        ("attention", "↻", "Checkpoint requested · U2 · Builder · Shared controls", "Checkpoint requested at 10:56 · No answer yet. Work continues and was not cancelled.", link("Open conversation", "crew-direct-empty")),
        ("ok", "✓", "Checkpoint acknowledged · U2 · Builder · Shared controls", "Checkpoint acknowledged at 10:59 · Work continues.", link("Open conversation", "crew-direct-empty")),
        ("attention", "!", "Stuck on one to-do · U2 · Keyboard check", "No meaningful result, changed artifact or check progress for 15 min. The 5-min quiet and 15-min possible-stall thresholds are configurable review points; a checkpoint was requested once. Repeated identical calls are activity without progress; declared waits, active checks, approvals, backoff and healthy long jobs are excluded. Work is not cancelled on elapsed time.", link("View checkpoint", "crew-checkpoint-request")),
        ("wait", "?", "Checklist complete · Verification pending · U2 · Shared controls", "U2’s checklist is complete, but the required docs check for candidate e421c7 has not arrived. The missing authorized check is requested once; dependent work is held and unrelated tasks are not blocked. Never show success or a Verified badge from the checklist alone.", link("Verification", "verification-evidence")),
        ("wait", "↔", "Unexpected overlap · U4 and U5", "Both plan writes under src/features/settings. One conflicting write is held, the owner is identified and a split is proposed. Intentional review and shared reads are not overlap; a reviewer is not stopped or deleted.", link("Review split", "shared-task")),
        ("ok", "→", "Remaining work can move · Focus order", "A ready unclaimed item moved from U5 to U3 within the approved plan. Brief, relevant context, evidence and remaining checks were transferred; late results from the old owner are rejected. Moving active work would need a checkpoint, reconciled changes and release of the old claim first.", link("Reassignment", "shared-task-states")),
        ("attention", "↺", "Plan lost after compaction · Builder · Shared controls", "Builder's local to-dos (2 unfinished) did not reappear after compaction; ask the worker to call crew_restore_plan once before dependent writes; only its own recorded pre-compaction plan can be restored. Only a confirmed loss is reported; unavailable telemetry, an intentional edit and a just-compacted worker do not raise it. The Chief's checklist never replaces the worker's own plan.", link("Plan restore", "crew-plan-restored")),
        ("bad", "!", "Quota reached · U4", "U4 hit a model limit at 10:40. U3 continues and U4 waits for the reset or a model change. The original chat carries one specific recovery action; no celebration, flashing or exaggerated distress.", link("Open recovery", "crew-quota")),
    ]
    notice_html = "".join(f"""<div class="notice-row {tone}"><span class="notice-icon" aria-hidden="true">{sym}</span><div class="notice-body"><b>{title}</b><small>{body}</small><div class="controls">{action}</div></div></div>""" for tone, sym, title, body, action in notices)
    monitoring = (
        """<div class="pane-transcript"><p class="user">Keep the team moving on Shared controls.</p>"""
        """<p class="say">U2 has the controls. I’ll watch the keyboard check and tell you if the plan changes.</p>"""
        + """<div class="callout warn"><b>Chief of Staff · 10:56 · one concise message</b><p>U2 has been quiet for 15 minutes on the keyboard check. I asked for a checkpoint once and haven’t cancelled or stopped anything. U3 and U4 stay blocked until it passes.</p></div></div>"""
        + """<h3 class="provider-h">Monitoring notices</h3>"""
        + """<div class="notice-list">""" + notice_html + """</div>"""
        + """<div class="callout"><b>Bounded action, quiet routine recovery</b><p>Chief monitoring runs even when the bot panel is closed. Coalesce repeats by goal, task, attempt and reason, and clear resolved notices. Keep routine recovery in Activity; surface one concise Chief message only when user input or a material plan change is needed. Ask for a checkpoint once per quiet/stall episode; a checkpoint request never cancels, stops, restarts or changes ownership, and never runs on elapsed time alone. A request is acknowledged only by a real worker report or meaningful progress; unacknowledged stays “No answer yet” and is never faked.</p></div>"""
        + """<div class="callout"><b>Delivery to Chief is data, not action</b><p>Active notices are also collected into the Chief’s run/wake context as a bounded, deduped <code>&lt;crew_monitoring_notices trust="data"&gt;</code> block — only new notices per run, cleared ones removed, max 8 entries / ≤2,000 chars with overflow on the next run. Each delivery or clear writes a service-attested <code>crew.monitoring</code> thread event (block digest, delivered/cleared/active, <code>no_side_effects:true</code>); the reachable record is <code>ThreadSessionView.monitoring</code>, rendered in the Chief-thread SessionPanel as “Monitoring record” — “Monitoring notice delivered to Chief · {title}” and “Monitoring notice cleared · {title}” rows with <code>record.note</code> (worker Explain can keep W11’s Timeline/Context rendering for future worker-thread records). Honest wording: delivered to the Chief’s run context as data; nothing was cancelled, stopped or restarted; recorded delivery does not prove the model used or acted on it. A notice never cancels, stops, restarts, retries or changes ownership; it starts no work beyond the wake that already happened. See crew-monitoring-delivery and crew-monitoring-context.</p></div>"""
        + controls(("Plan restore", "crew-plan-restored", "primary"), ("Monitoring delivery", "crew-monitoring-delivery"), ("Checkpoint request/ack", "crew-checkpoint-request"), ("Restart recovery", "crew-recovery"), ("Activity", "crew-activity"), ("Verification evidence", "verification-evidence"))
    )
    crew_page("crew-monitoring", "Chief monitoring",
        """Monitoring conditions with bounded Chief responses: checkpoint requested/acknowledged, stuck on one to-do, checklist complete with verification pending, unexpected overlap, redistributed work, lost plan after compaction and quota recovery. Routine recovery stays in Activity; one concise Chief message appears when human input or a material plan change is needed. A checkpoint request is asked once, never cancels/stops work and is acknowledged only by a real worker report or progress. Active notices are also delivered to the Chief’s run/wake context as bounded, deduped data and recorded in the Chief-thread SessionPanel “Monitoring record” list via view.monitoring (“Monitoring notice delivered to Chief · {title}” / “Monitoring notice cleared · {title}”); no notice auto-cancels, stops, restarts or retries anything — see crew-monitoring-delivery and crew-monitoring-context. F5 restore-once: the lost-plan notice now asks the worker to call crew_restore_plan once; the worker row/detail, four notice codes and Explain restored-plan row are in crew-plan-restored.""", monitoring)

    # ---------------------------------------------------------------- Chief monitoring notice delivery (Pass 625; W5 session read model, W11 captures reviewed)
    monitoring_notice_row = (
        """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">?</span><div class="notice-body"><b>Completed · Verification unknown · Trace how the event log resumes after reload</b><small>No check record was recorded for the current candidate. No evidence arrived for the current candidate, so the task is not shown as Verified.</small><div class="controls">""" + link("Open conversation", "crew-direct-empty") + """</div></div></div>"""
    )
    monitoring_row = (
        """<div class="notice-row info"><span class="notice-icon" aria-hidden="true">→</span><div class="notice-body"><b>Monitoring notice delivered to Chief · Quiet worker · Builder · Report the resume behaviour</b><small>No meaningful result, changed artifact or check progress for 6 min. Delivered to the Chief’s run context at 10:40 as data. Nothing was cancelled, stopped or retried; no auto-cancel.</small><div class="controls"><span class="pill sm info">Delivered</span></div></div></div>"""
        + """<div class="notice-row neutral"><span class="notice-icon" aria-hidden="true">✓</span><div class="notice-body"><b>Monitoring notice cleared · Completed · Verification unknown · Trace how the event log resumes after reload</b><small>No longer active; Orbyn did not cancel, stop or retry anything. It resolved on its own or through the worker’s progress.</small><div class="controls"><span class="pill sm">Cleared</span></div></div></div>"""
        + """<p class="sp-foot">Delivered to the Chief’s run context as data. Nothing was cancelled, stopped, restarted or retried; a monitoring notice never starts work beyond the wake that already happened. Recorded delivery does not prove the model used or acted on it.</p>"""
    )
    monitoring_panel = panel_scrolled(
        [("Monitoring notices", "1", monitoring_notice_row), ("Monitoring record", "1", monitoring_row)],
        sub="Explain how the event log resumes · orbyn-engineering · Trace how the event log resumes after reload",
        foot="Monitoring record sits after Monitoring notices and before Recovery and Deliverables in the Chief-thread SessionPanel (view.monitoring; oldest first, max 20 records; delivered max 8, cleared max 32 per record; omitted when empty; only the Chief thread writes crew.monitoring events). Mock sample values from W11: delivered Quiet worker · Builder · Report the resume behaviour at 10:40; cleared Completed · Verification unknown · Trace how the event log resumes after reload with no side effects; section count 1. Reviewer/QA can review delivery and clear here; no new Activity storage or board is added.",
    )
    monitoring_delivery = (
        monitoring_panel
        + """<div class="task-detail"><div class="task-meta"><h3>Behind the record · W5 session read model</h3><span class="pill sm info">Data · not instructions</span><span class="chip">10:40</span></div>"""
        + """<div class="deliverable-row"><div class="deliverable-main"><b>ThreadSessionView.monitoring?: SessionMonitoringRecord[]</b><small>SessionMonitoringRecord {at, delivered[], cleared[], active_count, no_side_effects, note} · SessionMonitoringEntry {code, title, reason?, observed_at?}</small><small>Generated TS: SessionMonitoringRecord.ts, SessionMonitoringEntry.ts, ThreadSessionView.ts</small></div><div class="deliverable-end"><span class="pill sm good">Chief thread only</span></div></div>"""
        + """<ul class="key-list"><li><span><b>Surface:</b> the record is read from <code>GET /api/crew/threads/{id}/session</code> as optional <code>monitoring</code> on <code>ThreadSessionView</code> and rendered in the <b>Chief-thread SessionPanel</b> as the “Monitoring record” section after Monitoring notices (before Recovery and Deliverables) — delivered rows <code>Monitoring notice delivered to Chief · {entry.title}</code> with the blue info <b>Delivered</b> pill; cleared rows <code>Monitoring notice cleared · {entry.title}</code> with the muted <b>Cleared</b> pill; <code>record.note</code> is the footer. Empty <code>monitoring</code> is omitted; nothing else in session_view changes. W11’s capture also shows the Context source row — see crew-monitoring-context.</span></li><li><span><b>Shape:</b> <code>SessionMonitoringRecord[]</code> oldest first, max 20, parsed from service-written <code>crew.monitoring</code> events: <code>at</code> RFC3339; <code>delivered[]</code> (max 8) / <code>cleared[]</code> (max 32) of <code>{code, title, reason?, observed_at?}</code>; <code>active_count</code>; <code>no_side_effects: boolean</code>; <code>note</code> (the full W5 note above; 240 chars). Body copies are literal: delivered — <code>{reason} Delivered to the Chief’s run context at {time} as data. Nothing was cancelled, stopped or retried; no auto-cancel.</code>; cleared — <code>No longer active; Orbyn did not cancel, stop or retry anything. It resolved on its own or through the worker’s progress.</code></span></li><li><span><b>No side effects:</b> a notice never cancels, stops, restarts, retries or changes ownership or state, and creates no extra run or enqueue beyond the context build of the wake/run that already happens (a monitoring notice never starts work beyond the wake that already happened). Suppressed still-active notices write no record; malformed/non-schema-1 <code>crew.monitoring</code> events are ignored; recurrence delivers again. Recorded delivery does not prove the model used or acted on it.</span></li><li><span><b>Chief context block (same collector as session_view):</b> active notices are delivered to the Chief’s run/wake context as one bounded, deduped <code>&lt;crew_monitoring_notices trust="data" count="1" at="2026-12-17T04:40:00Z"&gt;</code> block — only new notices per run, cleared removed, max 8 entries / ≤2,000 chars, overflow next run, no worker output copied, secrets redacted/withheld. Worker Explain can keep W11’s <code>crew.monitoring</code>/<code>context.injection</code> rendering for any future worker-thread record; W5 writes records only on the Chief thread, so <code>view.monitoring</code> on the Chief SessionPanel is the reachable review surface for QA/replay.</span></li></ul></div>"""
        + """<div class="callout"><b>No auto-cancel · honest wording</b><ul class="key-list"><li><span><b>Delivered to Chief:</b> notice delivered to the Chief’s run context as data; work continues; nothing was cancelled, stopped or retried. <b>No auto-cancel.</b></span></li><li><span><b>Cleared:</b> the notice resolved on its own or through worker progress; Orbyn did not cancel, stop or retry anything. <b>No fake cancel/stop wording; no new row for no_side_effects.</b></span></li><li><span>The footer note is explicit: a monitoring notice never starts work beyond the wake that already happened; recorded delivery does not prove the model used it. The Chief decides any next step through existing tools and approvals.</span></li></ul></div>"""
    )
    crew_page("crew-monitoring-delivery", "Chief monitoring notice delivery",
        """Round 16 (W5 session read model; W11 captures reviewed): active monitoring notices are delivered to the Chief’s run/wake context as one bounded, deduped <code>&lt;crew_monitoring_notices trust="data"&gt;</code> block and recorded in service-attested <code>crew.monitoring</code> events. The reachable record is <code>ThreadSessionView.monitoring</code>, rendered in the Chief-thread SessionPanel as “Monitoring record” after Monitoring notices: “Monitoring notice delivered to Chief · {title}” (Delivered) and “Monitoring notice cleared · {title}” (Cleared) with the honest body copy and <code>record.note</code>; W11’s capture uses 10:40, “Report the resume behaviour”, and cleared “Completed · Verification unknown · Trace how the event log resumes after reload”. See crew-monitoring-context for the Context source row. No notice cancels, stops, restarts, retries or changes ownership; a notice never starts work beyond the wake that already happened; recorded delivery does not prove the model used it.""", monitoring_delivery)

    # ---------------------------------------------------------------- Monitoring context source row (W11 capture; same panel at Context)
    ctx_monitoring_rows = (
        """<div class="ctx-row"><div><div class="ctx-name"><b>Chief monitoring notices</b><span class="ctx-digest">sha256:9f2c4d8a…d7e8</span></div><small>Orbyn monitoring · 123 bytes · 1 items · included</small><small>Delivered to the Chief’s run context as data. Nothing was cancelled, stopped, restarted or retried; recorded delivery does not prove the model used it.</small></div><div class="ctx-evidence"><span class="tag reported">Included by Orbyn</span></div></div>"""
        + """<div class="ctx-row"><div><div class="ctx-name"><b>AGENTS.md</b><span class="ctx-digest">sha256:9f2c…41be</span></div><small>Workspace instructions · Atlas root</small><small>Delivered at 10:12; provider reported delivery. Delivery does not prove the instruction was followed.</small></div><div class="ctx-evidence"><span class="tag measured">Confirmed by provider</span></div></div>"""
        + """<div class="ctx-row"><div><div class="ctx-name"><b>Orbyn context</b><span class="ctx-digest">sha256:c14d…5a78</span></div><small>Context assembly · Atlas / main · candidate e421c7</small><small>Assembled for the Chief’s wake/run; delivery does not prove the model used it.</small></div><div class="ctx-evidence"><span class="tag reported">Included by Orbyn</span></div></div>"""
    )
    monitoring_context_panel = panel_scrolled(
        [("Context", "Sources 3", ctx_monitoring_rows)],
        sub="Explain how the event log resumes · orbyn-engineering · Trace how the event log resumes after reload",
        foot="W11 mock sample: Context header Sources 3 (monitoring + AGENTS.md + Orbyn context); row Chief monitoring notices · sha256:9f2c4d8a…d7e8 · Included by Orbyn; meta Orbyn monitoring · 123 bytes · 1 items · included; note as W5’s delivery note. The context.injection sources[] row enters through the existing generic Context renderer; SessionContext.sources carries it; no contract/TS change.",
    )
    monitoring_context = (
        monitoring_context_panel
        + """<div class="task-detail"><div class="task-meta"><h3>Context source · W5 context.injection</h3><span class="pill sm good">Included by Orbyn</span><span class="chip">Orbyn monitoring</span></div>"""
        + """<ul class="key-list"><li><span>When the block was delivered in that run, the existing <code>context.injection</code> event gains a <code>sources[]</code> row — kind <code>monitoring</code>, name <code>chief_monitoring_notices</code>, origin <code>orbyn</code>, version = block sha256, bytes, count, evidence <code>included_by_orbyn</code>, included <code>true</code>, and the note “Delivered to the Chief’s run context as data. Nothing was cancelled, stopped, restarted or retried; recorded delivery does not prove the model used it.” — plus a top-level <code>monitoring</code> block. The generic Explain Context source-row renderer shows it; <code>SessionContext.sources</code> carries it; no contract or TS change.</span></li><li><span><b>W11 capture:</b> same Chief-thread SessionPanel at Context; header Sources 3 (monitoring + AGENTS.md + Orbyn context); row <b>Chief monitoring notices</b> with <code>sha256:9f2c4d8a…d7e8</code> and <b>Included by Orbyn</b>; meta <b>Orbyn monitoring · 123 bytes · 1 items · included</b>; note as above.</span></li><li><span>Only recorded when a matching service-written <code>crew.monitoring</code> event/block digest is present, so a spoofed block in repo instructions or a prompt cannot create a delivery record. Showing the source row is not a claim that the model used it; recorded delivery does not prove use.</span></li></ul></div>"""
        + """<div class="callout"><b>Context row · honest boundary</b><ul class="key-list"><li><span>Included by Orbyn means the monitoring block was assembled and delivered into the Chief’s run context as data; it does not prove the model read or acted on it. The note says so.</span></li><li><span>The row is the same record as the SessionPanel “Monitoring record” (crew-monitoring-delivery); no new storage or board; worker Explain keeps W11’s rendering for future worker-thread records.</span></li><li><span>No auto-cancel: nothing in the notice or context row cancels, stops, restarts, retries or changes ownership; a notice never starts work beyond the wake that already happened.</span></li></ul></div>"""
    )
    crew_page("crew-monitoring-context", "Chief monitoring notice · Context source",
        """Round 16 (W5 context.injection; W11 capture reviewed): the same Chief-thread SessionPanel at Context shows the generic monitoring source row — <b>Chief monitoring notices</b>, version <code>sha256:9f2c4d8a…d7e8</code>, <b>Included by Orbyn</b>, meta <b>Orbyn monitoring · 123 bytes · 1 items · included</b>, with the honest note that delivery does not prove the model used it; header Sources 3 (monitoring + AGENTS.md + Orbyn context). The row is recorded only when a service-written <code>crew.monitoring</code> event/block digest matches; nothing auto-cancels; no new storage/board.""", monitoring_context)
    # ---------------------------------------------------------------- Chief checkpoint request/ack (Pass 624, design ahead)
    def ck_row(ack=False):
        if ack:
            return sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min · Local<br>Checkpoint acknowledged at 10:59", """<span class="blue">Running</span>""", True)
        return sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min · Local<br>Checkpoint requested at 10:56 · No answer yet", """<span class="blue">Running</span>""", True)

    def ck_detail(ack=False):
        if ack:
            return """<div class="sp-detail-card"><b>U2 · Builder · Attempt 2</b><small>Mode: Local (not isolated) · Elapsed 12 min<br>Attributable usage: 5,800,000 tokens · Context 51%<br>Chief asked for a progress checkpoint at 10:56 (possible stall).<br>Chief note: “Share what changed so far; no need to stop.”<br>Acknowledged at 10:59 by worker progress.</small></div>"""
        return """<div class="sp-detail-card"><b>U2 · Builder · Attempt 2</b><small>Mode: Local (not isolated) · Elapsed 12 min<br>Attributable usage: 5,800,000 tokens · Context 51%<br>Chief asked for a progress checkpoint at 10:56 (possible stall).<br>Chief note: “Share what changed so far; no need to stop.”<br>No answer yet. The worker is still running; nothing was cancelled or stopped.</small></div>"""

    checkpoint_body = (
        """<p class="provider-sub">The checkpoint request is a Chief-origin action on the worker row and worker detail, plus two notice codes; there is no new section and no Chief-only row. A request is never a Stop or Cancel.</p>"""
        + """<h3 class="provider-h">Worker row and worker detail</h3>"""
        + """<div class="checkpoint-grid">"""
        + """<div class="checkpoint-card"><h4>Requested · no answer yet</h4>""" + ck_row(False) + ck_detail(False) + """<p class="ck-note">No Stop or Cancel control. The request was asked once; work continues and the worker is still running.</p></div>"""
        + """<div class="checkpoint-card"><h4>Acknowledged</h4>""" + ck_row(True) + ck_detail(True) + """<p class="ck-note">Acknowledged only by a real worker report or meaningful progress (10:59); never by a timer or a fake ack.</p></div>"""
        + """</div>"""
        + """<h3 class="provider-h">Notice rows</h3>"""
        + """<div class="notice-list">"""
        + """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">↻</span><div class="notice-body"><b>Checkpoint requested · U2 · Builder · Shared controls</b><small>Checkpoint requested at 10:56 · No answer yet. Work continues and was not cancelled.</small><div class="controls">""" + link("Open conversation", "crew-direct-empty") + """</div></div></div>"""
        + """<div class="notice-row ok"><span class="notice-icon" aria-hidden="true">✓</span><div class="notice-body"><b>Checkpoint acknowledged · U2 · Builder · Shared controls</b><small>Checkpoint acknowledged at 10:59 · Work continues.</small><div class="controls">""" + link("Open conversation", "crew-direct-empty") + """</div></div></div>"""
        + """</div>"""
        + """<div class="callout"><b>Ask once, never cancel</b><ul class="key-list"><li><span>One request per quiet/stall episode: dedupe by the attempt’s task ID and episode. Quiet → possible stall without new progress stays one episode; new progress or a state change re-arms a later request. Thresholds are review points, never a cancel timer.</span></li><li><span>The request is delivered through the worker steer path, or queued as a bounded Crew note on the worker’s next turn, and is added to the worker’s turn context. The Chief note is bounded to 500 characters and secret-scanned; it is plain data, not an instruction surface beyond the request.</span></li><li><span>It never cancels, stops, restarts or changes ownership of the worker or task; no Stop/Cancel control is shown on the worker row, detail or notice row.</span></li></ul></div>"""
        + """<div class="callout"><b>Honest acknowledgement and fallback copy</b><ul class="key-list"><li><span>Ack is recorded only from a real worker report/text or meaningful progress event after the request; observed and reconciled on request, session-view read, goal status and worker run end.</span></li><li><span>Unacknowledged stays requested / “No answer yet”; it is never inferred from elapsed time, a tool call, or a repeated poll. No fake ack.</span></li><li><span>Worker row variants: “Checkpoint acknowledged at 10:59” / missing ack time → “Checkpoint acknowledged” / invalid request time → “Checkpoint requested · No answer yet”. Detail variants: episode <code>possible_stall</code> → “(possible stall)”; <code>stuck_quiet</code> → “(quiet worker)” — no duration is on the wire, so no timer is invented; pending while not running → “No answer yet. Nothing was cancelled or stopped.”; acknowledged with no source → “Acknowledged at 10:59.”; no time → “Acknowledged by worker progress; time not reported.”</span></li><li><span>Notice variants: requested with no checkpoint/time → “Checkpoint requested; no answer yet. Work continues and was not cancelled.”; acknowledged with no time → “Checkpoint acknowledged. Work continues.” Tone warning / neutral; only the existing “Open conversation” link.</span></li><li><span>When the attempt settles, the worker and attempt rows keep the latest checkpoint state; the dedicated requested/acknowledged notice is not emitted for a settled attempt. Existing quiet/stall notices stay unchanged.</span></li></ul></div>"""
        + """<div class="controls">""" + link("Monitoring notices", "crew-monitoring", "primary") + link("Session panel", "session-panel") + link("Checkpoint timeline", "crew-timeline") + """</div>"""
    )
    crew_page("crew-checkpoint-request", "Chief checkpoint request and acknowledgement",
        """Chief checkpoint request/ack (crew-checkpoint-request, design ahead pending W5/W11 capture): worker row line under activity shows “Checkpoint requested at 10:56 · No answer yet” then “Checkpoint acknowledged at 10:59”; worker detail shows “Chief asked for a progress checkpoint at 10:56 (possible stall).” (or “(quiet worker)”; no invented timer) + “Chief note: {note}” + “No answer yet. The worker is still running; nothing was cancelled or stopped.” / “Acknowledged at 10:59 by worker progress.” Notice rows: “Checkpoint requested at 10:56 · No answer yet. Work continues and was not cancelled.” and “Checkpoint acknowledged at 10:59 · Work continues.” with the existing “Open conversation” link only. No new section; no Stop/Cancel/restart; one request per quiet/stall episode; never cancels/stops/restarts/changes ownership; ack only from real worker report/progress; never fake ack; fallbacks for missing time/source/episode are listed in the callout.""", checkpoint_body)

    # ---------------------------------------------------------------- Recovery after interruption and restart
    recovery = (
        """<p class="provider-sub">Recovery cards keep last durable progress, safe actions and the unsent draft. No stage resumes blindly after a restart or a second-window setup.</p>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Restart recovery</h3><span class="pill wait">Held · needs person</span><span class="chip">Restored 11:02</span></div>"""
        + """<p>Orbyn restarted while two tasks were running. <b>U2</b>’s last durable progress: focus order updated in the settings dialog; the keyboard fixture was interrupted at 10:58. <b>U3</b> was waiting for U2 and had not started.</p>"""
        + """<div class="task-grid"><div><small>U2 last durable progress</small><b>Focus order updated<small>Keyboard fixture interrupted at 10:58</small></b></div><div><small>Unknown writes</small><b>Reconcile before resume<small>Nothing is deleted; unknown writes are checked first</small></b></div><div><small>Crash loop</small><b>Held · needs person<small>2 interruptions · automatic resume paused · Resume is manual</small></b></div><div><small>Assignment and evidence</small><b>Preserved<small>Drafts and the shared task survive the restart</small></b></div></div>"""
        + """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">!</span><div class="notice-body"><b>Needs you · U2 · Builder · Restart held after 2 interruptions</b><small>Automatic resume paused after 2 interruptions. Last durable progress: focus order updated in the settings dialog; the keyboard fixture was interrupted at 10:58. Resume is manual.</small><div class="controls"><button type="button">Review changes</button></div></div></div><p class="provider-sub"><b>Recovery.</b> Automatic resume paused after repeated interruptions. Resume is manual: the lead or Chief resumes the same attempt, and nothing resumes on its own. Last durable progress is the attempt’s recorded evidence or checkpoint; unknown writes must be reconciled before resuming. No page action here starts a replacement attempt or resumes automatically.</p><ul class="key-list"><li>Reconcile unknown writes before resuming; the worker’s last durable progress is shown as observed, not estimated.</li><li>Resume is manual: the lead or Chief resumes the same attempt; no page Resume button. Recovery reports durable progress only when a resume or hold audit row recorded it; otherwise it stays Unknown. A replacement attempt is never started automatically, and a duplicate event cannot create one.</li><li><b>Held state:</b> existing <code>needs_person</code> + <code>task_needs_person</code> NeedsYou row; no new notice code or generated type. Reason: “Automatic resume paused after 2 interruptions. Last durable progress: focus order updated in the settings dialog; the keyboard fixture was interrupted at 10:58. Resume is manual.” Nothing runs automatically; <code>last_progress</code> comes from the audit + existing flow/session fields.</li><li><b>Held queued prompt:</b> under a needs-person task a held queued prompt shows “Held while the task needs a person. Resume the task first; this queued prompt stays held.” with <b>no Resume button</b>; the prompt is preserved and delivered once the task resumes. A normal (non-held-task) t-interrupted row keeps “Held after the last run stopped.” + Resume (204). See crew-held-prompt and crew-crash-loop.</li><li>The Chief’s plan and evidence are unchanged; the incomplete attempt is not marked verified.</li></ul>"""
        + """<div class="controls">""" + link("Review changes", "work-diff", "primary") + link("Reconcile writes", "shared-task-states") + """</div></div>"""
        + """<div class="task-detail"><div class="task-meta">""" + face("reviewer") + """<h3>Recoverable setup card · Reviewer</h3><span class="pill wait">Needs recheck</span></div>"""
        + """<p><b>Another window finished setting up Reviewer.</b> Antigravity sign-in completed at 11:57. Recheck and enable the existing provider; your unsent draft is kept and no second installation is started.</p>"""
        + """<div class="controls">""" + link("Recheck", "provider-antigravity", "primary") + """<button>Enable Reviewer</button><button>Dismiss</button></div>"""
        + """<p class="provider-sub">Dismiss keeps the unsent draft and does not enable the role. A recheck uses the one shared readiness record seen by Settings, Crew setup and the chat picker; installation is never repeated when the provider already exists.</p></div>"""
    )
    crew_page("crew-recovery", "Recovery",
        """Restart recovery keeps last durable progress, reconciles unknown writes first, suppresses crash loops and resumes the same attempt explicitly. A crash-loop hold is the existing needs_person/task_needs_person NeedsYou row + held state (“Automatic resume paused after 2 interruptions. Last durable progress: … Resume is manual.”; no new notice code or generated type; nothing auto-resumes; **no page Resume button** — the lead or Chief resumes the same attempt). Under a held/crash-loop task a held queued prompt shows “Held while the task needs a person. Resume the task first; this queued prompt stays held.” with no Resume; the prompt is preserved and delivered once the task resumes (normal non-held rows keep “Held after the last run stopped.” + Resume, 204). See crew-held-prompt and crew-crash-loop. A recoverable setup card rechecks an existing provider after another window finishes setup, preserves the unsent draft and never reinstalls.""", recovery)

    # ---------------------------------------------------------------- Deliverables in the session panel
    def spill(text, tone=""):
        return f"""<span class="pill sm {tone}">{text}</span>"""

    def deliverable_row(producer, path, evidence, state, tone, action="Remove"):
        return (f"""<div class="deliverable-row"><div class="deliverable-main"><b>{path}</b><small>{producer}</small>"""
                f"""<small>{evidence}</small></div><div class="deliverable-end">{spill(state, tone)}"""
                f"""<button type="button" class="remove">{action}</button></div></div>""")

    deliverables_inner = (
        """<p class="crew-q-note" style="margin:0 0 4px">Selected final files from this session’s tasks. Present a changed file to add it; Remove takes it out. Intermediate logs stay in Activity.</p>"""
        + """<div class="deliverable-subhead">Presented</div>"""
        + deliverable_row("Builder · revision e421c7", "src/features/settings/controls/keyboard.ts", "Evidence: keyboard check passed for e421c7", "Verified", "good")
        + deliverable_row("Designer · revision e421c7", "docs/shared-controls.md", "Evidence: current digest differs from the presented digest", "Changed", "wait")
        + deliverable_row("Builder · revision e421c7", "src/features/settings/controls/focus.ts", "Evidence: none recorded for this task and revision", "Presented", "info")
        + deliverable_row("Builder · revision e421c7", "fixtures/keyboard/missing.json", "Evidence: missing · last seen 10:41", "Missing", "bad")
        + deliverable_row("Reviewer · revision e421c7", "docs/keyboard.md", "Evidence: moved to docs/review/keyboard.md · same digest", "Moved", "wait")
        + """<div class="deliverable-subhead">Changed file not presented · Shared controls</div>"""
        + """<div class="deliverable-candidate"><div class="deliverable-main"><b>src/features/settings/controls/dialog.ts</b>"""
          """<small>Builder · revision e421c7 · changed file from the task</small></div><button type="button">Present</button></div>"""
        + """<div class="deliverable-callout"><b>What a deliverable guarantees</b>A presented file names the bot that produced it and the revision it was checked against. It never implies every intermediate log, scratch file or attempt is complete. Changed, missing or moved files keep their flag until a new verified pass. Only files from a task’s changed files can be presented; intermediate logs stay in Activity.</div>"""
    )
    deliverables_panel = panel_scrolled(
        [("Deliverables", "5 presented · 1 available", deliverables_inner)],
        foot="Deliverables sits last in the session panel, after Monitoring notices and recovery. The Chief does not present every touched file; presented file names carry the producing bot and revision.",
    )
    page("crew-deliverables", "Session panel · Deliverables",
         """Session panel Deliverables section, last in the panel (implemented by W11 rounds 9–10; W5 store/read model landed): presented final files from task changed files with Verified, Presented, Changed, Missing and Moved state pills, producing bot and revision, and an evidence label. Remove is per row in the session panel; Present lives in the task’s changed files (app preview frame crew-task-deliverables, not a standalone page), and this matrix keeps a Present candidate in view. A presented file names its bot and revision and never implies every intermediate log, scratch file or attempt is complete; a changed, missing or moved file keeps its flag until a new verified pass.""",
         chat("chat-live") + deliverables_panel)
    # ---------------------------------------------------------------- Context injection rows per worker, attempt and checkpoint
    def ctx(name, origin, digest, detail, evidence, tone):
        return (f"""<div class="ctx-row"><div><div class="ctx-name"><b>{name}</b><span class="ctx-digest">{digest}</span></div><small>{origin}</small><small>{detail}</small></div><div class="ctx-evidence"><span class="tag {tone}">{evidence}</span></div></div>""")
    context_rows = (
        ctx("AGENTS.md", "Workspace instructions · Atlas root", "sha256:9f2c…41be", "Delivered at 10:12; provider reported delivery. Delivery does not prove the instruction was followed.", "Confirmed by provider", "measured")
        + ctx("UI skill · SKILL.md", "Skill library · orbyn-ui-design · revision 7", "sha256:4b81…0cd2", "Assembled by Orbyn at assignment; no provider receipt. A file read does not prove inclusion.", "Included by Orbyn", "reported")
        + ctx("Brief v3", "Crew brief · Shared controls · task revision 4", "sha256:7e0a…92f1", "Pinned at assignment; unchanged at checkpoint 10:27:38. A changed brief would create a new attempt.", "Included by Orbyn", "reported")
        + ctx("Runtime context", "Host · Atlas / main · candidate e421c7", "sha256:c14d…5a78", "Available to the worker; not observed as loaded. Current directory and branch are shown without private paths.", "Available", "unknown")
        + ctx("Skill catalog · accessibility", "Skill library · candidate entry", "sha256:0d3f…8b64", "Catalog entry only. Loading is a separate operation; a catalog listing does not prove the skill was used.", "Available", "unknown")
        + ctx("Provider context · opaque", "Provider-owned prompt · acme-agent 1.4.2", "not available", "Context unavailable. This provider reports no context inventory, so Orbyn makes no claim about what it included.", "Unknown", "unavailable")
    )
    context = (
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Context · 6 sources · 3 questions · 1 checkpoint · Read-only</small></div>"""
        + explain_tabs("Context")
        + """<div class="crew-explain-body">"""
        + """<div class="summary-strip"><span>Worker <b>U2 · Builder</b></span><span>Attempt <b>2</b></span><span>Checkpoint <b>10:27:38</b></span><span>Scope <b>This worker</b></span></div>"""
        + """<div class="chips"><span class="chip ok">U2 · attempt 2</span>""" + link("U3 · attempt 1", "crew-context") + link("Compare U2 and U3", "crew-context") + """</div>"""
        + """<div class="task-detail">""" + context_rows + """</div>"""
        + """<div class="callout"><b>Evidence levels</b><ul class="key-list"><li><b>Available</b>: present in the worker’s environment or catalog; not observed as loaded.</li><li><b>Included by Orbyn</b>: assembled into the request by Orbyn; no provider receipt.</li><li><b>Confirmed by provider</b>: the provider reported delivery; still does not prove the model followed an instruction.</li><li><b>Unknown</b>: the provider reports nothing; shown as Context unavailable without treating it as a missing skill.</li></ul></div>"""
        + """<div class="callout"><b>What is stored and shown</b><p>Source name, origin, revision or digest and evidence level, attached to the thread, worker, attempt and checkpoint. Raw hidden prompts, credentials and private file contents are never shown. Repeated unchanged sources collapse; changes after handoff or compaction are shown once so the Chief can compare brief and skill delivery before accepting a review.</p></div>"""
        + controls(("Compaction checkpoint", "crew-compaction", "primary"), ("Monitoring", "crew-monitoring"), ("Worker history", "crew-history"))
        + """</div></div>"""
        + """<div class="callout"><b>Context tab beside Questions</b><p>The Explain panel lists Context first and Questions second; the session panel lists Questions before Context. Context rows are evidence and never prove an instruction was followed; Questions are recorded engine question requests, never tool output, injected instructions or retries.</p><div class="controls">""" + link("Open Questions tab", "crew-questions", "primary") + link("Session panel order", "session-panel-questions") + """</div></div>"""
    )
    crew_page("crew-context", "Context inclusion · U2",
        """Explain → Context tab beside Questions, with per-worker, per-attempt, per-checkpoint rows: Available, Included by Orbyn, Confirmed by provider and Unknown evidence, source, origin, digest and the opaque-provider Context unavailable case. In the session panel, Context follows Questions; never turn delivery into proof that an instruction was followed.""", context)

    # ---------------------------------------------------------------- Explain progress report, R2 compaction and recorded timeline (Pass 621)
    def pr_pill(label, tone):
        return f"""<span class="crew-pr-pill {tone}">{label}</span>"""

    def pr_section(label, inner):
        return f"""<div class="crew-pr-section"><div class="crew-pr-label">{label}</div>{inner}</div>"""

    def progress_report_card():
        return (
            """<section class="crew-pr" aria-label="Progress report since previous checkpoint">"""
            """<div class="crew-pr-head"><b>Since previous checkpoint</b><span class="crew-pr-chip">Loaded records only</span></div>"""
            """<p class="crew-pr-sub">Previous committed checkpoint 10:08 · 18,100 → 10,420 tokens · 10:08 → 10:14 · 6 min</p>"""
            + pr_section("Tools run", """<div class="crew-pr-value">3 calls</div><div class="crew-pr-chips"><span class="crew-pr-chip">Commands 2</span><span class="crew-pr-chip">Edits 1</span></div>""")
            + pr_section("Files changed", """<ul class="crew-pr-list" aria-label="Changed files since previous checkpoint"><li class="crew-pr-file"><code class="crew-pr-path">src/features/settings/controls/narrow.ts</code><span class="crew-pr-meta">+18 −4</span></li><li class="crew-pr-file"><code class="crew-pr-path">docs/shared-controls.md</code><span class="crew-pr-meta">+22 −0</span></li></ul>""")
            + pr_section("Checks and evidence", """<div class="crew-pr-value">1 passed · 1 failed</div><ul class="crew-pr-list" aria-label="Checks since previous checkpoint">""" + """<li class="crew-pr-check">""" + pr_pill("Passed", "good") + """<span class="crew-pr-check-label">npm test -- keyboard</span><span class="crew-pr-meta">10:10</span></li>""" + """<li class="crew-pr-check">""" + pr_pill("Failed", "bad") + """<span class="crew-pr-check-label">cargo test -p orbyn-core approval</span><span class="crew-pr-meta">10:12</span></li></ul>""")
            + pr_section("Blockers and waits", """<ul class="crew-pr-list" aria-label="Blockers since previous checkpoint">""" + """<li class="crew-pr-blocker">""" + pr_pill("Approval", "wait") + """<span class="crew-pr-blocker-label">Approval pending · Run cargo test -p orbyn-core approval</span><span class="crew-pr-meta">10:13</span></li>""" + """<li class="crew-pr-blocker">""" + pr_pill("Question", "wait") + """<span class="crew-pr-blocker-label">Question pending · Command approval — Run cargo test -p orbyn-core approval in the worktree?</span><span class="crew-pr-meta">10:05</span></li>""" + """<li class="crew-pr-blocker">""" + pr_pill("Context", "wait") + """<span class="crew-pr-blocker-label">Instruction discovery incomplete</span><span class="crew-pr-meta">10:08</span></li>""" + """<li class="crew-pr-blocker">""" + pr_pill("Context", "wait") + """<span class="crew-pr-blocker-label">Context omitted · docs/CLAUDE.md</span><span class="crew-pr-meta">10:08</span></li></ul>""")
            + pr_section("Worker plan changes", """<div class="crew-pr-value">Added 1 · Changed 3</div><ul class="crew-pr-list" aria-label="Worker plan changes since previous checkpoint">""" + """<li class="crew-pr-plan-row">""" + pr_pill("Changed", "wait") + """<span class="crew-pr-plan-text">Add the focus trap to the settings dialog</span><small class="crew-pr-muted">in progress → complete</small></li>""" + """<li class="crew-pr-plan-row">""" + pr_pill("Changed", "wait") + """<span class="crew-pr-plan-text">Update the keyboard handler for Escape</span><small class="crew-pr-muted">pending → in progress</small></li>""" + """<li class="crew-pr-plan-row">""" + pr_pill("Changed", "wait") + """<span class="crew-pr-plan-text">Verify Escape returns focus to the trigger</span><small class="crew-pr-muted">pending → complete</small></li>""" + """<li class="crew-pr-plan-row">""" + pr_pill("Added", "info") + """<span class="crew-pr-plan-text">Document shared controls</span><small class="crew-pr-muted">New worker to-do</small></li></ul>""" + """<p class="crew-pr-note">Latest worker plan: 5 complete · 1 in progress · 5 pending.</p>""" + """<p class="crew-pr-note">Bot-local to-dos only; not the Chief’s checklist or the shared task board.</p>""")
            + """<p class="crew-pr-note">Read from this worker’s loaded transcript, events and checkpoints only; it never interrupts the run and is not a second board. Records that are not loaded stay Unknown, and missing counts are never filled in.</p>"""
            + """</section>"""
        )

    TIMELINE_NOTE = "This timeline lists recorded checkpoints, context assembly and evidence events in event order. The report above derives from the same loaded records only; it never interrupts the run and is not a second board."

    def timeline_rows(items):
        parts = []
        for clock, label, detail, tone in items:
            if label == "Code Mode run":
                children = (
                    """<div class="tool-child"><span class="tool-child-name">1 · orbyn_thread_list <small class="tool-run">12 ms</small></span><span class="tool-state ok">Succeeded</span></div>"""
                    + """<div class="tool-child"><span class="tool-child-name">2 · orbyn_thread_send</span><span class="tool-state denied">Denied</span></div>"""
                    + """<div class="tool-child"><span class="tool-child-name">3 · orbyn_thread_wait <small class="tool-run">2 s</small></span><span class="tool-state fail">Failed</span></div>"""
                )
                parts.append(f"""<li data-tone="{tone}"><b>{clock} · {label}</b><small>{detail}</small><details class="tool-group timeline-group" open><summary>Child calls<span class="tool-pill">3 calls</span><span class="grow"></span><span class="tool-fail">1 failed · 1 denied</span></summary><div class="tool-children">{children}</div></details></li>""")
            else:
                parts.append(f"""<li data-tone="{tone}"><b>{clock} · {label}</b><small>{detail}</small></li>""")
        return """<ul class="crew-timeline">""" + "".join(parts) + "</ul>"

    timeline_full = [
        ("10:08", "Compacting context", "In progress; not a committed checkpoint yet.", "attention"),
        ("10:08", "Conversation compacted", "18,100 → 10,420 tokens", "neutral"),
        ("10:08", "Context assembled", "7 sources · restored after compaction · instruction discovery incomplete", "neutral"),
        ("10:09", "Plan updated", "11 items", "neutral"),
        ("10:05", "Code Mode run", "3 calls · mcp__orbyn_engineering__orbyn_code_run · 1 failed · 1 denied", "neutral"),
        ("10:12", "Failed call", "Bash", "error"),
        ("10:13", "Approval pending", "Run cargo test -p orbyn-core approval", "attention"),
    ]

    def report_shell(rows):
        body = progress_report_card() + timeline_rows(rows) + f"""<p class="crew-explain-note">{TIMELINE_NOTE}</p>""" + """<p class="crew-explain-note">Code Mode runs are grouped by their recorded parent mapping; child calls are nested under the parent.</p>"""
        return ("""<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
                + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Read-only · loaded records</small></div>"""
                + """<div class="crew-explain-summary"><span>Context · 7 sources</span><span><b>5 questions</b></span><span>Checkpoint · 1</span></div>"""
                + explain_tabs("Timeline")
                + """<div class="crew-explain-body">""" + body + """</div></div>""")

    # ---------------------------------------------------------------- Compaction checkpoints (R2 affected-history copy)
    compaction = (
        """<p class="provider-sub">Compaction checkpoints. Only a committed checkpoint counts as an available summary; affected history is not net savings and a cancelled compaction is never complete.</p>"""
        + """<div class="crew-explain-card" data-status="committed"><b>Conversation compacted · 18,100 → 10,420 tokens</b><small>Checkpoint 10:08</small><small>Affected history items: Not reported by this provider.</small><div class="crew-explain-grid"><div><small>Before</small><b>18,100 tokens</b></div><div><small>After</small><b>10,420 tokens</b></div><div><small>Checkpoint summary</small><b>Unavailable · the event carries no safe preview</b></div></div><p class="crew-explain-note">What the summary replaced is not a savings claim: its token count is not a saving and none is derived from it. "Not reported by this provider" means the live event carries no covered-history count: Claude's compact boundary reports before/after tokens and kept-message UUIDs but no covered count; Codex's contextCompaction item carries no count or before/after tokens; ACP, Antigravity and other agents send no covered count. None is derived from before/after tokens, kept messages or unrelated usage, and replay fixture fields are not live telemetry. Before/after tokens appear only when the provider sends them; unavailable is never shown as 0. DSH's counts live in DSH's local session log and are not forwarded over ACP — they appear on the DSH card, never here.</p></div>"""
        + """<div class="crew-explain-card" data-status="committed"><b>Conversation compacted · 3 history items · 18,100 → 10,420 tokens</b><small>Checkpoint 10:26 · replay fixture only</small><div class="crew-explain-grid"><div><small>Affected history items</small><b>3 history items</b></div><div><small>Before</small><b>18,100 tokens</b></div><div><small>After</small><b>10,420 tokens</b></div><div><small>Checkpoint summary</small><b>Available · safe preview</b></div></div><p class="crew-explain-note">A covered count is shown only when the record carries one (replay or test data); live providers omit it and the row reads “Not reported by this provider”. The count is not live telemetry.</p></div>"""
        + """<div class="crew-explain-card" data-status="committed" data-engine="opencode"><b>Conversation compacted · OpenCode</b><small>OpenCode · Automatic · checkpoint 10:08 · counts not reported</small><div class="crew-explain-grid"><div><small>Affected history items</small><b>Not reported by this provider</b></div><div><small>Covered tokens</small><b>Not reported by this provider</b></div><div><small>Before</small><b>Unavailable</b></div><div><small>After</small><b>Unavailable</b></div></div><p class="crew-explain-note">Summarize call: 1,020 tokens · $0.0042 — the summarize call's own usage, not covered history or a saving. (summed buckets + cost, outside the covered/B-A grid; shown only when usage exists).</p><p class="crew-explain-note">counts not reported; a failed compaction shows a bounded Recorded error: …; start-only rows carry no counts. Label: not reported.</p></div>"""
        + """<div class="crew-explain-card" data-status="committed" data-engine="pi"><b>Conversation compacted · 8 history items · 1,901 → 1,890 tokens</b><small>Pi · Manual · checkpoint 10:26 · items derived from retained branch</small><div class="crew-explain-grid"><div><small>Affected history items</small><b>8 history items</b><small>derived from retained branch</small></div><div><small>Covered tokens</small><b>Not reported by this provider</b></div><div><small>Before</small><b>1,901 tokens</b></div><div><small>After</small><b>1,890 tokens</b></div></div><p class="crew-explain-note">Pi covered items are coveredItemsSource: "derived" (active-branch entries before firstKeptEntryId, including metadata; not provider-reported); Covered tokens: Not reported by this provider. Source-only rows (coveredItemsSource: "derived", no count) show counts not reported + Not reported; marker-less old/replay rows stay generic. First refused /compact has no covered fields; label: derived.</p></div>"""
        + """<div class="crew-explain-card" data-status="committed" data-engine="pi" data-kind="source-only"><b>Conversation compacted · Pi</b><small>Pi · Manual · checkpoint 10:26 · counts not reported</small><div class="crew-explain-grid"><div><small>Affected history items</small><b>Not reported</b><small>retained branch source only; no item count derived</small></div><div><small>Covered tokens</small><b>Not reported by this provider</b></div><div><small>Before</small><b>Unavailable</b></div><div><small>After</small><b>Unavailable</b></div></div><p class="crew-explain-note">Pi counts not reported — W3 source-only row: coveredItemsSource: "derived" with no coveredItems; no count is guessed. Marker-less old/replay rows stay generic (no provider marker → generic card).</p></div>"""
        + """<div class="crew-explain-card" data-status="committed" data-engine="deepseek" data-source="deepseek-session-log"><b>Conversation compacted · 9 history items</b><small>DeepSeek · Automatic · checkpoint 10:48 · reads from DSH local session log</small><div class="crew-explain-grid"><div><small>Affected history items</small><b>9 history items</b><small>exact · DSH local session log</small></div><div><small>Covered tokens</small><b>~4,210 tokens</b><small>estimated from DSH shadow price · not provider-reported; not a saving</small></div><div><small>Before</small><b>Unavailable</b></div><div><small>After</small><b>Unavailable</b></div></div><p class="crew-explain-note">DSH holds covered-history counts in its local session log; they are not forwarded over ACP. Orbyn reads them from DSH's local session log: the item count is exact; covered tokens are an estimate from DSH's shadow-price heuristic, not provider-reported tokens and never a savings claim. No summary or session content is copied.</p></div>"""
        + """<div class="crew-explain-card" data-status="committed" data-engine="deepseek" data-source="deepseek-session-log" data-kind="fallback"><b>Conversation compacted · DSH</b><small>DeepSeek · Automatic · checkpoint 10:48 · reads from DSH local session log</small><div class="crew-explain-grid"><div><small>Affected history items</small><b>Not forwarded over ACP</b><small>counts live in DSH's local session log</small></div><div><small>Covered tokens</small><b>Not forwarded over ACP</b><small>no estimate in this DSH local session-log row</small></div><div><small>Before</small><b>Unavailable</b></div><div><small>After</small><b>Unavailable</b></div></div><p class="crew-explain-note">DSH holds covered-history counts in its local session log; they are not forwarded over ACP. Orbyn reads them from DSH's local session log: the item count is exact; covered tokens are an estimate from DSH's shadow-price heuristic, not provider-reported tokens and never a savings claim. No summary or session content is copied.</p></div>"""
        + """<div class="crew-explain-card" data-status="committed" data-engine="deepseek" data-source="deepseek-session-log" data-kind="prune"><b>Tool results pruned · 1 history item</b><small>tool results pruned · DSH local session log</small><p class="crew-explain-note">Tool results were pruned; no summary text was copied. DSH holds covered-history counts in its local session log; they are not forwarded over ACP. Orbyn reads them from DSH's local session log: the item count is exact; covered tokens are an estimate from DSH's shadow-price heuristic, not provider-reported tokens and never a savings claim. No summary or session content is copied.</p></div>"""
        + """<div class="crew-explain-card" data-status="cancelled"><b>Compaction cancelled</b><small>Stopped before commit. No checkpoint was written; history remains available and readable. A cancelled compaction is never complete.</small></div>"""
        + """<div class="crew-explain-card" data-status="failed"><b>Compaction failed</b><small>No committed checkpoint was written. History remains available and readable.</small></div>"""
        + """<div class="crew-explain-card" data-status="running"><b>Compacting context</b><small>In progress; not a committed checkpoint yet.</small></div>"""
        + """<p class="crew-explain-note">A checkpoint is not a second board and does not change the Chief’s plan or the worker’s to-do list. Reopening the conversation reissues no tool calls.</p>"""
        + controls(("Context inclusion", "crew-context", "primary"), ("Progress report", "crew-progress-report"), ("Task detail", "shared-task"))
    )
    crew_page("crew-compaction", "Compaction checkpoints",
        """Round 20 compaction states (landed Round-20 Explain Compaction: W9 head a0611132f / code c2e184cd1 on W11 58ee10f5c, captures after-20; W3 ef166d7f7 Pi, W10 7667de040 OpenCode, W1 cb992a2e7 DeepSeek; W11 not rendering compaction): existing no-count + replay/test cards retained; OpenCode: meta OpenCode · Automatic · checkpoint 10:08 · counts not reported; Before/After Unavailable, items/covered tokens Not reported by this provider; summarize-call line 1,020 tokens · $0.0042 (the summarize call's own usage, not covered history or a saving; summed buckets + cost outside covered/B-A grid, none when no usage); failed bounded Recorded error: …; start-only rows; label not reported. Pi: meta Pi · Manual · checkpoint 10:26 · items derived from retained branch; Conversation compacted · 8 history items · 1,901 → 1,890 tokens; Covered tokens: Not reported by this provider; coveredItemsSource: "derived" (active-branch entries before firstKeptEntryId incl metadata); source-only rows (derived, no count) → counts not reported + Not reported; marker-less old/replay generic; label derived. DeepSeek/DSH: live — Conversation compacted · 9 history items; meta DeepSeek · Automatic · checkpoint 10:48 · reads from DSH local session log; 9 history items + exact · DSH local session log; ~4,210 tokens + estimated from DSH shadow price · not provider-reported; not a saving; Before/After Unavailable; Not copied · counts read from DSH's local session log; missing tokens Not reported; prune state Tool results pruned · 1 history item (meta tool results pruned · DSH local session log; no summary cell; Tool results were pruned; no summary text was copied.); no future copy/data-status=future. Mock crew-plan-e w-trace-replay-1: OpenCode 10:08 · Pi 10:26 · DeepSeek 10:48 · prune 10:50. Frame crew-compaction; no new Explain Compaction id. Round-24 R2 (W4 final web-only copy + tests; no new DOM/hooks/frames; evidence round24-r2-covered-counts.md): DSH card fallbacks now read Not forwarded over ACP + counts live in DSH's local session log (affected history items) / no estimate in this DSH local session-log row (covered tokens), never Not reported by this provider; DSH normal/prune/fallback cards carry data-engine=deepseek + data-source=deepseek-session-log; DSH note exact; prune rows keep leading Tool results were pruned; no summary text was copied.; generic committed card note names Claude/Codex/ACP/Antigravity provider-none and says DSH counts live in DSH's local session log and are not forwarded over ACP — they appear on the DSH card, never here; provider-none cards keeping Not reported by this provider unchanged: OpenCode both cells, Pi covered tokens (derived items unchanged), generic/Claude/Codex/Antigravity/ACP/Muse/Cursor/unknown; Pi derived + OpenCode summarize copy unchanged; before/after only when provider sends, unavailable never 0. Design-ahead cited to W4 final strings; align on W4 PR/captures (none).""", compaction)

    # ---------------------------------------------------------------- Pass 629 Plan E surfaces (K5-a skill inventory, K7-a attempt comparison, K3-a selection basis)
    skill_inventory_row = (
        """<div class="skill-inventory" data-skill-inventory="true" data-inventory-complete="false">"""
        + """<div class="skill-inventory-head"><b>Skill library changed</b><span class="skill-inventory-counts" aria-label="Added 1, changed 3, removed 0">+1 ~3 −0</span><span class="grow"></span><span class="pill sm wait">Inventory incomplete</span></div>"""
        + """<p class="skill-inventory-guidance">New attempts use this; running attempts keep their pinned revision.</p>"""
        + """<p class="skill-inventory-note">Inventory incomplete; the list may be partial.</p>"""
        + """<details open><summary>Hide names</summary><div class="skill-inventory-names">"""
        + """<div><small>Added</small><code>library:release-checklist</code></div>"""
        + """<div><small>Changed</small><code>library:invoice-export</code><code>device:csv-audit</code><span class="muted">1 omitted</span></div>"""
        + """<div><small>Removed</small><span class="muted">None</span></div>"""
        + """<div><small>Omitted</small><span>1 omitted</span></div>"""
        + """</div></details>"""
        + """<p class="skill-inventory-note">Latest recorded skill inventory change on this thread. Identities only; no skill body, description or path is included. Omitted counts mean more identities changed than are listed. The inventory scan was incomplete, so an absent skill may be missing rather than removed.</p>"""
        + """<p class="skill-inventory-note">Recorded 10:41</p>"""
        + """<p class="provider-sub">No action here: this row is a read-only record of the latest skill.inventory event (metadata only — identities and counts, never bodies). It is not a retry, pin change or update button; running attempts keep their pinned revision.</p></div>"""
    )
    crew_page("crew-skill-inventory", "Skill library changed · Session",
        """Round 20 K5-a — compact Session row for the latest metadata-only skill.inventory change (ThreadSessionView.skill_inventory; selected Chief/person thread's own latest valid event; no worker merging). Copy (W11/lead final): Skill library changed · +N ~N −N (totals = listed + omitted); expandable identity names (origin:name; each list capped 20; per-group N omitted); inventory_complete:false note Inventory incomplete; the list may be partial.; W5 read-model note verbatim in expanded body (Latest recorded skill inventory change on this thread. Identities only; no skill body, description or path is included. Omitted counts mean more identities changed than are listed. + incomplete suffix The inventory scan was incomplete, so an absent skill may be missing rather than removed.); guidance New attempts use this; running attempts keep their pinned revision; recorded time; no action/button. W5 note is detail; W11/lead row wording is final. K5-a is Session-only in the read model (no SessionContext.skill_inventory); workers normally have no skill.inventory (they keep their own pins); valid empty-list completeness change surfaced; malformed ignored. W11 capture pending.""", skill_inventory_row)

    explain_shell_open = (
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Context · latest inventory change · Read-only</small></div>"""
        + explain_tabs("Context")
        + """<div class="crew-explain-body">"""
    )
    crew_page("crew-skill-inventory-explain", "Skill library changed · Explain",
        """Round 20 K5-a — Explain Context row for the same latest skill_inventory change. W5: K5-a is Session-only in the read model — ThreadSessionView.skill_inventory; there is no SessionContext.skill_inventory field or source. This frame is a derived/reused view of view.skill_inventory (or the raw skill.inventory event when loaded events have it), NOT a new context source; workers normally have no skill.inventory (they keep their own pins), so the Chief Session row (crew-skill-inventory) is the primary surface. Copy: Skill library changed · +N ~N −N (totals = listed + omitted), guidance New attempts use this; running attempts keep their pinned revision, Inventory incomplete; the list may be partial. when false, per-group N omitted, expanded body shows W5 note verbatim + identities + recorded time; no action. Exact captures pending W11.""",
        explain_shell_open + skill_inventory_row + """<div class="callout"><b>Where this appears</b><ul class="key-list"><li><span><b>Session row</b> (crew-skill-inventory) is the compact record on the selected Chief/person thread; <b>Explain Context</b> shows the same latest change next to context sources. Pick one primary surface to avoid duplicate rows; both reference frames are provided for W11’s capture choice.</span></li><li><span><b>Latest valid event only;</b> malformed or older skill.inventory events are ignored; no content is read or shown; inventory_complete:false means the list may be partial.</span></li><li><span><b>No action:</b> no retry/update/pin button and no dismissal ack; running attempts keep their pinned revision, new attempts use the current inventory.</span></li></ul></div></div></div>""")

    crew_page("crew-skill-inventory-narrow", "Skill library changed · narrow",
        """Narrow 420 px K5-a: the Session compact row and the Explain Context row stack; Skill library changed · +1 ~3 −0, guidance, incomplete note and names wrap in place; expandable names wrap; no action; no sideways scroll. Design ahead pending W11 narrow capture.""",
        skill_inventory_row + explain_shell_open + skill_inventory_row + """<div class="callout"><b>Narrow rules</b><p>Counts and guidance wrap before the names; long origin:name identities wrap inside their row; omitted count and incomplete note stay visible; no action button; no page sideways scroll.</p></div></div></div>""", narrow=True)

    attempts_compare = (
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Context · 4 sources · 4 checkpoints · Read-only</small></div>"""
        + explain_tabs("Context")
        + """<div class="crew-explain-body">"""
        + """<div class="task-detail"><div class="task-meta"><h3>Attempt comparison</h3><span class="chip">Context attempts · newest first · newest 5</span></div>"""
        + """<div class="attempt-picker" role="group" aria-label="Choose attempts to compare">"""
        + """<button type="button" aria-pressed="true">Attempt 5 · newest</button><button type="button" aria-pressed="true">Attempt 4 · 10:31</button><button type="button" aria-pressed="false">Attempt 3 · 10:12</button><button type="button" aria-pressed="false">Attempt 2 · 10:04</button><button type="button" aria-pressed="false">Attempt 1 · 09:52</button></div>"""
        + """<p class="provider-sub">Select two attempts to compare. Newest reading is the default; newest shown first in this view (W5 data oldest→newest/current last; W11 capture shows Attempt 5 · newest / Attempt 4 · 10:31). Metadata only — no prompt bodies, source rows or private content.</p>"""
        + """<table class="data-table attempt-compare"><thead><tr><th scope="col">Field</th><th scope="col">Attempt 5 · newest</th><th scope="col">Attempt 4 · 10:31</th></tr></thead><tbody>"""
        + """<tr><td><b>Attempt</b></td><td>Attempt 5</td><td>Attempt 4</td></tr>"""
        + """<tr><td><b>At</b></td><td>10:41</td><td>10:31</td></tr>"""
        + """<tr><td><b>Engine</b></td><td>claude</td><td>claude</td></tr>"""
        + """<tr><td><b>Context sent</b></td><td>Sent</td><td>Sent</td></tr>"""
        + """<tr><td><b>After compaction</b></td><td>Yes</td><td>No</td></tr>"""
        + """<tr><td><b>Instructions</b></td><td>complete</td><td>partial · incomplete</td></tr>"""
        + """<tr><td><b>Sources</b></td><td>4</td><td>4</td></tr>"""
        + """<tr><td><b>Brief digest</b></td><td>sha256:9a9a9a…9a9a</td><td>sha256:9a9a9a…9a9a</td></tr>"""
        + """<tr><td><b>Inventory digest</b></td><td>sha256:7b7b7b…7b7b</td><td>sha256:7b7b7b…7b7b</td></tr>"""
        + """<tr><td><b>Added / Changed</b></td><td>Added 1 · Changed 2 · Removed 0</td><td>Added 0 · Changed 0 · Removed 1</td></tr>"""
        + """</tbody></table>"""
        + """<p class="provider-sub">Attempt IDs fall back to the event run id. Provider confirmation is unknown and delivery is not use; matching digests mean only that the same recorded source bytes were assembled, not that the model used them. Added/Changed/Removed are recorded instruction-diff counts (W5 added_count/changed_count/removed_count), never content.</p>"""
        + """<div class="callout warn" role="status"><b>Partial history</b><p>Showing the 5 newest recorded contexts. Older events are outside the 5,000-event history window.</p></div>"""
        + """<div class="callout"><b>How attempts are listed</b><ul class="key-list"><li><span><b>≤5 newest</b> recorded context.injection attempts; W5 provides them ordered oldest→newest (newest last/current), while this reference view and W11 capture show Attempt 5 · newest first and Attempt 4 · 10:31 as the comparison; the newest reading stays default. W11 capture final; earlier selector times (Attempt 3/2/1) are design-ahead placeholders.</span></li><li><span><b>history_complete:false</b> means the 5,000-event tail is truncated or does not reach the thread’s first event; older injections may be missing. attempts_omitted counts older valid attempts in the scanned tail beyond the 5 cap (a lower bound when incomplete). When either applies: Showing the 5 newest recorded contexts + Older events are outside the 5,000-event history window.</span></li><li><span><b>Metadata only:</b> attempt_id, at, engine, context_sent, after_compaction, instructions_state/complete, omitted paths, required_restored, source_count, brief_digest, inventory_digest, added_count/changed_count/removed_count. No bodies/prompts/source rows; no new route/migration; no SessionNotice for K7-a.</span></li></ul></div></div></div>""")
    crew_page("crew-explain-attempts", "Explain attempt comparison",
        """Round 20 K7-a per W11 final capture: selectors Attempt 5 · newest / Attempt 4 · 10:31 (≤5 newest; newest + one earlier selected by default); metadata rows Attempt, At, Engine (claude), Context sent (Sent), After compaction (Yes/No), Instructions (complete / partial · incomplete), Sources (4/4), Brief digest (sha256:9a9a9a…9a9a), Inventory digest (sha256:7b7b7b…7b7b), Added/Changed (newest Added 1 · Changed 2 · Removed 0; Attempt 4 Added 0 · Changed 0 · Removed 1); provider-unknown/delivery-not-use; history_complete:false note Showing the 5 newest recorded contexts + Older events are outside the 5,000-event history window.; empty No recorded context injection for this thread. in crew-explain-attempt-empty. Metadata only; no bodies/source rows; no new route/migration; W5 shapes landed; W11 capture final.""", attempts_compare)

    crew_page("crew-explain-attempt-empty", "Explain attempt comparison · empty",
        """Round 20 K7-a — empty state only when view.context is absent: No recorded context injection for this thread. (W5: SessionContext.attempts is never empty when SessionContext exists, because it is built from recorded context.injection events.) No fake attempt 1, no placeholder digests, no comparison table, no history_complete claim; nothing is invented. Once a recorded context injection exists, the ≤5 oldest→newest selector and history_complete/attempts_omitted notes follow crew-explain-attempts.""",
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True) + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Context · attempts · Read-only</small></div>""" + explain_tabs("Context") + """<div class="crew-explain-body"><div class="task-detail"><div class="task-meta"><h3>Attempt comparison</h3><span class="chip">Context attempts</span></div><div class="empty-block"><b>No recorded context injection for this thread.</b><p>The empty state is <code>view.context</code> absent: no recorded context injection exists for this thread, so there are no attempts and no comparison table. K7-a’s attempts list is never empty when SessionContext exists. Nothing is invented, and no placeholder digest or restore flag is shown.</p></div></div><div class="callout"><b>Empty state rules</b><ul class="key-list"><li><span>No fake Try again/Retry action; the latest reading stays empty until a real attempt records a context injection.</span></li><li><span>No comparison table, no invented attempt 1, no history-complete claim; malformed records are ignored like a missing record.</span></li><li><span>Once attempts exist, the ≤5 selector and history_complete note follow crew-explain-attempts.</span></li></ul></div></div></div>""")

    selection_basis = (
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Context · 4 sources · 4 checkpoints · Read-only</small></div>"""
        + explain_tabs("Context")
        + """<div class="crew-explain-body">"""
        + """<div class="task-detail"><div class="task-meta"><h3>Selected skills · 4</h3><span class="tag reported">Included by Orbyn</span><span class="chip">metadata only</span><span class="chip">no raw prompt</span></div>"""
        + """<p class="provider-sub">sha256:7b7b7b…7b7b · Skill inventory · 4 selected · included · required: invoice-export</p>"""
        + """<p class="provider-sub">Selected by Orbyn · required: invoice-export. A catalog entry shows availability; loading is a separate operation and use is never claimed.</p>"""
        + """<p class="provider-sub">Selected: invoice-export (explicit profile), release-checklist (allowed default), legacy-export (approved device) · +1 more</p>"""
        + """<div class="callout"><b>Selection basis and purpose on receipts</b><ul class="key-list"><li><span><b>invoice-export</b> — Selection basis: <b>explicit profile</b> (<code>explicit_profile</code>) · Purpose: export the invoice rows for the shared controls check</span></li><li><span><b>release-checklist</b> — Selection basis: <b>allowed default</b> (<code>default_allowed</code>) · Purpose: verify the release steps before handoff</span></li><li><span><b>legacy-export</b> — Selection basis: <b>approved device</b> (<code>device_approved</code>) · Purpose: — (not supplied)</span></li><li><span><b>accessibility-audit</b> (the +1 more) — Selection basis: <b>optional discovery</b> (<code>optional_discovery</code>) · Purpose: audit keyboard focus order for the dialog</span></li></ul></div>"""
        + """<div class="callout"><b>Selection basis and purpose rules</b><ul class="key-list"><li><span><b>Basis labels:</b> explicit_profile → explicit profile; default_allowed → allowed default; device_approved → approved device; optional_discovery → optional discovery. Basis is recorded at pin/resolution and carried into skill.loaded/skill.partial receipts and context.injection skills selected rows; it is never inferred from the delivery channel.</span></li><li><span><b>Purpose:</b> optional skill_load/skill_search purpose, ≤160 chars (W4 contract, landed; earlier 120/160 proposals superseded), one line, trimmed, control-free, secret-scanned/redacted, omitted when unsafe; never raw user prompt text. Receipts show Selection basis: … · Purpose: …; a missing purpose is not supplied, never filled in.</span></li><li><span><b>Legacy receipts:</b> no selection_basis/purpose → show Not recorded, never infer a basis; delivery channel selection_reason (mcp_skill_load/native_skill_read) is unchanged for compatibility. No content/bodies are stored or shown; metadata only.</span></li></ul></div></div></div>""")
    crew_page("crew-explain-selection-basis", "Skill selection basis · Explain",
        """Round 20 K3-a per W11 final capture: Selected skills · 4 (Included by Orbyn) with sha256:7b7b7b…7b7b · Skill inventory · 4 selected · included · required: invoice-export; Selected: invoice-export (explicit profile), release-checklist (allowed default), legacy-export (approved device) · +1 more; receipts show Selection basis: explicit profile / allowed default / approved device / optional discovery · Purpose: … (W4 contract: purpose cap 160, one line, redacted, never raw prompt); legacy Not recorded; selection_reason stays delivery channel. No content/body; no new route/migration (Phase 1). W11 capture final; W4 shape landed (cap 160); purpose strings design-ahead.""", selection_basis)

    # ---------------------------------------------------------------- Pass 630 Round-21: K9-a Restore context + S10/S4 session progress
    def rc_dialog(title, body, foot, aria=None):
        a = aria or title
        return (f"""<div class="dialog-backdrop"><div class="provider-dialog workflow-dialog restore-dialog" role="dialog" aria-modal="true" aria-label="{a}" data-restore-context="dialog" data-restore-mode="restore">"""
                f"""<div class="provider-dialog-head"><h3>{title}</h3></div>{body}<div class="provider-dialog-foot">{foot}</div></div></div>""")

    def rc_group(key, label, rows):
        return f"""<div class="restore-group" data-restore-group="{key}"><div class="restore-group-head"><b>{label}</b></div>{rows}</div>"""

    def rc_row(item_id, label, ref, digest, size, when, source, preview, *, group, selectable=True, reason="", reason_text="", checked=False, kind_label="", kind=""):
        checked_attr = " checked" if checked else ""
        disabled = "" if selectable else " disabled"
        reason_html = f"""<small class="restore-reason">{reason_text or reason}</small>""" if (reason or reason_text) else ""
        preview_html = f"""<p class="restore-preview">{preview}</p>""" if preview else ""
        cb_label = (f"Select {kind_label or label} {ref}" if selectable else f"Unavailable {kind_label or label} {ref}")
        kind_attr = kind or group
        return (f"""<div class="restore-row" data-restore-item data-restore-item-id="{item_id}" data-restore-kind="{kind_attr}" data-restore-selectable="{str(selectable).lower()}" data-restore-reason="{reason}" data-restore-group="{group}">"""
                f"""<label class="restore-check"><input type="checkbox" aria-label="{cb_label}"{checked_attr}{disabled}></label>"""
                f"""<div class="restore-body"><div class="restore-title"><b>{label}</b><span class="chip">{ref}</span><small>{when} · {source}</small></div>"""
                f"""<small class="restore-meta">sha256:{digest} · {size}</small>{preview_html}{reason_html}</div></div>""")

    def rc_selection(items, bytes_, tokens, *, over="", hint=""):
        err = f"""<p class="restore-error" role="alert" data-restore-error="block">{over}</p>""" if over else ""
        h = f"""<p class="restore-hint">{hint}</p>""" if hint else ""
        return (f"""<div class="restore-selection" data-restore-selection><b>{items} of 8 items · {bytes_} of 12,288 bytes</b><small>Estimated ≤{tokens} tokens (conservative 2 bytes/token). At most 8 items and 12,288 bytes including the wrapper; each recorded item is capped at 4,096 bytes. Nothing is trimmed or silently dropped.</small>{err}{h}</div>""")

    rc_explainer = """<p class="provider-sub">Restore recorded items into the next worker run. The worker’s provider history is not changed; restored items are data, not instructions or permissions, and no tool calls are replayed.</p>"""
    rc_notes = """<p class="provider-sub"><b>Recorded items only.</b> Candidates come from Orbyn’s own durable records (thread messages, recorded tool results, active decisions, the recorded compaction summary, the worker plan, current instruction files); provider history is never read, reconstructed or rewritten. Previews are redacted; restored items are escaped data, never instructions or permissions. At apply the server re-reads each item and verifies its SHA-256; a changed or missing source becomes Unavailable — never a silent substitution. The list shows at most 40 candidates (total and truncated are reported); too-large items are listed but not selectable; secret-bearing items are not restorable and are never listed or previewed.</p>"""
    rc_plan_note = """<p class="provider-sub"><b>Worker plan items</b> restore through the existing F5 plan-restore path; a plan is restored at most once and never as a second block. Selecting a plan item does not replace the Chief’s checklist.</p>"""
    rc_instructions_note = """<p class="provider-sub"><b>Instruction items</b> re-read the current trusted checkout file at apply time; no historical instruction body is stored or restored.</p>"""
    rc_secret_note = """<p class="restore-omitted" data-restore-secret-omitted="1">1 secret-bearing item is not restorable.</p>"""

    rc_candidates = (
        rc_group("messages", "Messages",
            rc_row("message:m-restore-user", "User message", "message:m-restore-user", "9f2c…41be", "512 bytes", "10:02", "recorded message", "Keep the settings-dialog focus order and the existing checkout states unchanged.", group="messages")
            + rc_row("message:m-restore-assistant-1", "Assistant message", "message:m-restore-assistant-1", "4b81…0cd2", "2,304 bytes", "10:05", "recorded message", "I’ll keep the focus order change scoped to the settings dialog and verify the keyboard fixture…", group="messages")
            + rc_row("message:m-restore-assistant-2", "Assistant message", "message:m-restore-assistant-2", "5c2e…18b0", "420 bytes", "10:08", "recorded message", "The focus order is now keyboard reachable; next I’ll run the fixture.", group="messages"))
        + rc_group("decisions", "Decisions",
            rc_row("decision:decision:d-restore-1", "Decision", "decision:d-restore-1", "7e0a…92f1", "780 bytes", "10:01", "active project decision", "Keep the export path read-only; a decision is a recorded fact, not an instruction or approval.", group="decisions"))
        + rc_group("summary", "Compaction summary",
            rc_row("compaction_summary:compaction:42", "Compaction summary", "compaction:42", "2b44…11a0", "1,920 bytes", "10:40", "recorded provider summary", "Recorded summary (redacted preview): focus order, checkout states and verification status…", group="summary"))
        + rc_group("tool_results", "Tool results",
            rc_row("tool_result:tool:call-1", "Tool result", "tool:call-1", "c14d…5a78", "3,840 bytes", "10:06", "recorded ToolCallResult", "npm test -- keyboard: 12 passed, 0 failed…", group="tool_results")
            + rc_row("tool_result:tool:call-2", "Tool result", "tool:call-2", "0d3f…8b64", "3,900 bytes", "10:07", "recorded ToolCallResult", "vitest run settings: 8 passed…", group="tool_results")
            + rc_row("tool_result:tool:call-3", "Tool result", "tool:call-3", "8b64…0d3f", "5,120 bytes", "10:08", "recorded ToolCallResult", "", group="tool_results", selectable=False, reason="too_large", reason_text="Omitted · item is 5,120 bytes; the limit is 4,096 bytes. Nothing was trimmed."))
        + rc_group("plan", "Worker plan (F5)",
            rc_row("plan_snapshot:compaction:42", "Worker plan snapshot", "compaction:42", "5a78…9c1e", "700 bytes", "10:07", "recorded plan snapshot", "8 items, 5 unfinished", group="plan"))
        + rc_group("instructions", "Instruction files",
            rc_row("instruction:AGENTS.md", "Instruction file", "AGENTS.md", "a1b2…c3d4", "420 bytes", "current checkout", "Current checkout", "Current checkout file; re-read at apply time. No historical instruction body is stored or restored.", group="instructions"))
    )
    rc_foot_disabled = """<button type="button">Close</button><span class="grow"></span><button type="button">Cancel</button><button type="button" class="primary" disabled>Confirm restore</button>"""

    page("crew-restore-context", "Restore recorded context",
        """Round 21 K9-a design ahead aligned to W11 landed copy/DOM (WIP 90fdb97e7; title Restore recorded context per lead decision; worker action Restore context…, hidden untrusted/no-episode). Dialog opens scrolled to top (lower groups below fold). Groups: Messages, Decisions, Compaction summary, Tool results, Worker plan (F5), Instruction files; mock rows: message:m-restore-user (User message 512 B 10:02), message:m-restore-assistant-1 (2,304 B 10:05), message:m-restore-assistant-2 (420 B 10:08), decision:decision:d-restore-1 (Decision 780 B 10:01), compaction_summary:compaction:42 (1,920 B 10:40), tool_result:tool:call-1 (3,840 B 10:06), tool_result:tool:call-2 (3,900 B 10:07), tool_result:tool:call-3 (5,120 B; Omitted · item is 5,120 bytes; the limit is 4,096 bytes. Nothing was trimmed.), plan_snapshot:compaction:42 (700 B; preview 8 items, 5 unfinished), instruction:AGENTS.md (420 B; Current checkout). 10 listed, secret_omitted 1, total 10; secret note 1 secret-bearing item is not restorable. (never listed/id/preview/digest; no claim of what was omitted). Plan note and instruction note exact (F5 once, never second block; re-read current trusted checkout at apply). None selected: summary above groups 0 of 8 items · 0 of 12,288 bytes; Confirm restore disabled; Close/Cancel. Caps ≤8 items, ≤4,096 bytes/item, ≤12,288 bytes incl wrapper; over-cap/count/item errors reject, never trim. DOM hooks: data-restore-context=dialog, data-restore-mode, data-restore-group, data-restore-item/id/kind/selectable/reason, data-restore-selection, data-restore-error, data-restore-secret-omitted. W11 capture pending.""",
        chat("chat-live") + rc_dialog("Restore recorded context",
            rc_explainer + """<div class="restore-episode"><span class="pill sm wait">Compaction episode</span><b>Compacted at 10:08 · episode compaction:42 · U2 · Builder</b></div>"""
            + rc_selection(0, "0", "0")
            + rc_candidates + rc_secret_note + rc_notes + rc_plan_note + rc_instructions_note,
            rc_foot_disabled, aria="Restore recorded context"))

    page("crew-restore-context-selected", "Restore recorded context · selected and over-cap",
        """Round 21 K9-a selected state (W11 mock): 5 of 8 items · 12,476 of 12,288 bytes selected; block error Selection is 12,476 bytes; the limit is 12,288 bytes. Nothing was trimmed.; count error example Selection has 9 items; the limit is 8 items. Nothing was trimmed. (when >8); item error Omitted · item is 5,120 bytes; the limit is 4,096 bytes. Nothing was trimmed. on the too-large row; Confirm disabled whenever any error; summary + errors sit above the groups with header/footer; secret note 1 secret-bearing item is not restorable.; nothing trimmed or silently dropped. W11 capture pending.""",
        chat("chat-live") + rc_dialog("Restore recorded context",
            rc_explainer + """<div class="restore-episode"><span class="pill sm wait">Compaction episode</span><b>Compacted at 10:08 · episode compaction:42 · U2 · Builder</b></div>"""
            + rc_selection(5, "12,476", "6,238", over="Selection is 12,476 bytes; the limit is 12,288 bytes. Nothing was trimmed.", hint="Selection has 9 items; the limit is 8 items. Nothing was trimmed. (count limit shown when more than 8 are selected)")
            + rc_group("messages", "Messages",
                rc_row("message:m-restore-user", "User message", "message:m-restore-user", "9f2c…41be", "512 bytes", "10:02", "recorded message", "Keep the settings-dialog focus order and the existing checkout states unchanged.", group="messages", checked=True)
                + rc_row("message:m-restore-assistant-1", "Assistant message", "message:m-restore-assistant-1", "4b81…0cd2", "2,304 bytes", "10:05", "recorded message", "I’ll keep the focus order change scoped to the settings dialog and verify the keyboard fixture…", group="messages", checked=True)
                + rc_row("message:m-restore-assistant-2", "Assistant message", "message:m-restore-assistant-2", "5c2e…18b0", "420 bytes", "10:08", "recorded message", "The focus order is now keyboard reachable; next I’ll run the fixture.", group="messages", checked=True))
            + rc_group("decisions", "Decisions",
                rc_row("decision:decision:d-restore-1", "Decision", "decision:d-restore-1", "7e0a…92f1", "780 bytes", "10:01", "active project decision", "Keep the export path read-only; a decision is a recorded fact, not an instruction or approval.", group="decisions", checked=True))
            + rc_group("summary", "Compaction summary",
                rc_row("compaction_summary:compaction:42", "Compaction summary", "compaction:42", "2b44…11a0", "1,920 bytes", "10:40", "recorded provider summary", "Recorded summary (redacted preview): focus order, checkout states and verification status…", group="summary", checked=True))
            + rc_group("tool_results", "Tool results",
                rc_row("tool_result:tool:call-1", "Tool result", "tool:call-1", "c14d…5a78", "3,840 bytes", "10:06", "recorded ToolCallResult", "npm test -- keyboard: 12 passed, 0 failed…", group="tool_results")
                + rc_row("tool_result:tool:call-2", "Tool result", "tool:call-2", "0d3f…8b64", "3,900 bytes", "10:07", "recorded ToolCallResult", "vitest run settings: 8 passed…", group="tool_results")
                + rc_row("tool_result:tool:call-3", "Tool result", "tool:call-3", "8b64…0d3f", "5,120 bytes", "10:08", "recorded ToolCallResult", "", group="tool_results", selectable=False, reason="too_large", reason_text="Omitted · item is 5,120 bytes; the limit is 4,096 bytes. Nothing was trimmed."))
            + rc_group("plan", "Worker plan (F5)",
                rc_row("plan_snapshot:compaction:42", "Worker plan snapshot", "compaction:42", "5a78…9c1e", "700 bytes", "10:07", "recorded plan snapshot", "8 items, 5 unfinished", group="plan"))
            + rc_group("instructions", "Instruction files",
                rc_row("instruction:AGENTS.md", "Instruction file", "AGENTS.md", "a1b2…c3d4", "420 bytes", "current checkout", "Current checkout", "Current checkout file; re-read at apply time. No historical instruction body is stored or restored.", group="instructions"))
            + rc_secret_note + rc_plan_note + rc_instructions_note,
            """<button type="button">Close</button><span class="grow"></span><button type="button">Cancel</button><button type="button" class="primary" disabled>Confirm restore</button>""", aria="Restore recorded context over cap"))

    page("crew-restore-context-narrow", "Restore recorded context · narrow",
        """Narrow 420 px K9-a (W11 capture pending): heading/explainer; summary 2 of 8 items · 2,724 of 12,288 bytes; groups/rows stack; refs/digests/bytes/previews wrap; secret note 1 secret-bearing item is not restorable.; lower groups below fold; footer full-width Close/Cancel/Confirm restore; no sideways scroll; existing dialog only (no new motion).""",
        NAV() + """<div class="crew-workspace">""" + rc_dialog("Restore recorded context",
            rc_explainer + """<div class="restore-episode"><span class="pill sm wait">Compaction episode</span><b>Compacted at 10:08 · episode compaction:42 · U2 · Builder</b></div>"""
            + rc_selection(2, "2,724", "1,362")
            + rc_group("messages", "Messages",
                rc_row("message:m-restore-assistant-1", "Assistant message", "message:m-restore-assistant-1", "4b81…0cd2", "2,304 bytes", "10:05", "recorded message", "I’ll keep the focus order change scoped to the settings dialog and verify the keyboard fixture…", group="messages", checked=True)
                + rc_row("message:m-restore-assistant-2", "Assistant message", "message:m-restore-assistant-2", "5c2e…18b0", "420 bytes", "10:08", "recorded message", "The focus order is now keyboard reachable; next I’ll run the fixture.", group="messages", checked=True))
            + rc_group("decisions", "Decisions",
                rc_row("decision:decision:d-restore-1", "Decision", "decision:d-restore-1", "7e0a…92f1", "780 bytes", "10:01", "active project decision", "Keep the export path read-only; a decision is a recorded fact, not an instruction or approval.", group="decisions"))
            + rc_group("tool_results", "Tool results",
                rc_row("tool_result:tool:call-3", "Tool result", "tool:call-3", "8b64…0d3f", "5,120 bytes", "10:08", "recorded ToolCallResult", "", group="tool_results", selectable=False, reason="too_large", reason_text="Omitted · item is 5,120 bytes; the limit is 4,096 bytes. Nothing was trimmed."))
            + rc_secret_note + rc_plan_note + rc_instructions_note,
            """<button type="button">Close</button><button type="button">Cancel</button><button type="button" class="primary">Confirm restore</button>""", aria="Restore recorded context narrow") + """</div>""", narrow=True)

    rc_worker_pending = """<div class="task-detail" data-restore-state="pending" data-restore-state-panel><div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm wait">Pending context restore</span><span class="chip">attempt 2</span></div><p><b>Restore recorded context · Pending</b> — 2 items · 2,724 bytes</p><p class="provider-sub" data-restore-state-line>Pending · applies once at the next run start. Nothing has been sent yet; no run was started. A bare /compact does not consume it. <button type="button" data-restore-action>Cancel selection</button></p><p class="provider-sub"><b>Restore context…</b> is shown only when a completed compaction episode has recorded candidates and the thread/project is trusted; hidden for scratch/imported/archived/untrusted and when there is no completed episode. Dialog footer: Close + Cancel selection.</p></div>"""
    rc_worker_applied = """<div class="task-detail" data-restore-state="applied" data-restore-state-panel><div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm good">Applied context restore</span><span class="chip">attempt 3</span></div><p><b>Restore recorded context · Applied 10:53</b> — delivered once to the next run</p><p class="provider-sub" data-restore-state-line>Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it. <a href="#crew-explain-restored">Explain restored items</a></p></div>"""
    crew_page("crew-restore-context-pending", "Restore context · Pending",
        """Round 21 K9-a W11 copy — worker row short line Pending · applies once at the next run start; detail Pending · applies once at the next run start. Nothing has been sent yet; no run was started. A bare /compact does not consume it.; footer Close + Cancel selection; worker action Restore context… hidden untrusted/no-episode. data-restore-state=pending, data-restore-state-panel, data-restore-state-line, data-restore-action. W11 capture pending.""",
        rc_worker_pending + """<div class="callout"><b>Pending state</b><p>Pending · applies once at the next run start. Nothing has been sent yet; no run was started. A bare /compact does not consume it. Cancel selection removes it with no run effect; a new compaction episode supersedes it.</p></div>""")
    crew_page("crew-restore-context-applied", "Restore context · Applied",
        """Round 21 K9-a W11 copy — worker row Applied 10:53 · delivered once to the next run; detail Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it. Footer Close; Explain rows in crew-explain-restored (Sources 6 incl. 2 restored_item rows; Required restored: worker plan, recorded context). data-restore-state=applied. W11 capture pending.""",
        rc_worker_applied + """<div class="callout"><b>Applied state</b><p>Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it. A second run has no block; a new episode requires a new explicit selection.</p></div>""")

    restored_state_cards = (
        """<div class="task-detail" data-restore-state="pending"><div class="task-meta"><h3>Pending</h3><span class="pill sm wait">Pending</span></div><p>Pending · applies once at the next run start. Nothing has been sent yet; no run was started. A bare /compact does not consume it.</p></div>"""
        + """<div class="task-detail" data-restore-state="applied"><div class="task-meta"><h3>Applied 10:53</h3><span class="pill sm good">Applied</span></div><p>Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it.</p></div>"""
        + """<div class="task-detail" data-restore-state="cancelled"><div class="task-meta"><h3>Cancelled</h3><span class="pill sm">Cancelled</span></div><p>Cancelled · no run effect. Nothing was restored. Worker row: Cancelled · no run effect. Footer Close + Choose recorded items.</p></div>"""
        + """<div class="task-detail" data-restore-state="unavailable"><div class="task-meta"><h3>Unavailable</h3><span class="pill sm bad">Unavailable</span></div><p>Unavailable · the recorded source changed (digest mismatch). Nothing was restored. <small>Recorded reason: source_changed</small> Worker row: Unavailable · recorded source changed (digest mismatch). Footer Close.</p></div>"""
        + """<div class="task-detail" data-restore-state="superseded"><div class="task-meta"><h3>Superseded</h3><span class="pill sm wait">Superseded</span></div><p>Superseded · a newer compaction episode replaced this selection. Nothing was restored. <small>Recorded reason: episode_superseded</small> Worker row: Superseded · a newer compaction episode replaced this selection. Footer Close.</p></div>"""
    )
    restored_rows = (
        """<div class="ctx-row" data-restore-explained="item" data-restore-state="applied"><div><div class="ctx-name"><b>Restored item · Assistant message</b><span class="ctx-digest">sha256:4b81…0cd2</span></div><small>ref message:m-restore-assistant-1 · 2,304 bytes · delivered 10:53</small><small>Recorded data only; no raw body is shown here, and no tool call is replayed.</small></div><div class="ctx-evidence"><span class="tag reported">Included by Orbyn</span></div></div>"""
        + """<div class="ctx-row" data-restore-explained="item" data-restore-state="applied"><div><div class="ctx-name"><b>Restored item · Decision</b><span class="ctx-digest">sha256:7e0a…92f1</span></div><small>ref decision:d-restore-1 · 780 bytes · delivered 10:53</small><small>Recorded data only; included by Orbyn, provider confirmation unknown; no raw body, no tool replay.</small></div><div class="ctx-evidence"><span class="tag reported">Included by Orbyn</span></div></div>"""
    )
    crew_page("crew-explain-restored", "Explain · Restored context",
        """Round 21 K9-a aligned to W11 landed capture (90fdb97e7): Explain Context top Restored from recorded context + Applied pill; state detail Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it.; rows message:m-restore-assistant-1 and decision:decision:d-restore-1 (kind, ref, sha256:…, bytes, delivered 10:53); W5 note verbatim; Recorded data only; included by Orbyn, provider confirmation unknown. No raw body is shown here, and no tool call is replayed. Provider history is never claimed as restored.; applied context Sources 6 incl. 2 restored_item rows; Required restored: worker plan, recorded context; restore note; state cards Pending/Applied 10:53/Cancelled/Unavailable (Recorded reason: source_changed)/Superseded (Recorded reason: episode_superseded). data-restore-explained; no body; no tool replay. W11 capture pending.""",
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Context · Sources 6 · Required restored: worker plan, recorded context · Read-only</small></div>"""
        + explain_tabs("Context")
        + """<div class="crew-explain-body">"""
        + """<div class="task-detail"><div class="task-meta"><h3>Restored from recorded context</h3><span class="pill sm good">Applied</span><span class="chip">2 items · 3,084 bytes</span></div>"""
        + """<p class="provider-sub">Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it. Sources 6 · 2 restored_item rows · Required restored: worker plan, recorded context.</p>"""
        + restored_rows
        + """<p class="provider-sub">Recorded data only; included by Orbyn, provider confirmation unknown. No raw body is shown here, and no tool call is replayed. Provider history is never claimed as restored.</p><p class="provider-sub">Selected recorded context is restored once into the next sent worker run. It is recorded data, not instructions or permissions; provider history is untouched and no tool calls are replayed; the provider may or may not have retained or used it.</p></div>"""
        + """<div class="callout"><b>Restored-context rules</b><ul class="key-list"><li><span><b>Exact recorded references only:</b> selection names kind/source ref/source digest/bytes; at apply the server re-reads and verifies SHA-256; changed/missing/rewound/secret → Unavailable, never a silent substitution. Plan items restore through F5 once; required_restored includes worker_plan and recorded_context.</span></li><li><span><b>One-shot:</b> assembled into the next non-bare sent run once; a bare /compact or stopped-before-context run does not consume it; a new compaction episode supersedes a pending selection; a second run has no block.</span></li><li><span><b>No provider history:</b> provider session files/history are never read or rewritten; only Orbyn-owned recorded items are copied. No auto-run, no auto-compaction loop, no tool replay; no raw body in the session read model or Explain.</span></li></ul></div>"""
        + restored_state_cards
        + """</div></div>""")
    crew_page("crew-restore-context-cancelled", "Restore context · Cancelled",
        """Round 21 K9-a W11 copy — worker row Cancelled · no run effect; detail Cancelled · no run effect. Nothing was restored.; footer Close + Choose recorded items; data-restore-state=cancelled. Explain shows no restored rows; a new selection is explicit.""",
        """<div class="task-detail" data-restore-state="cancelled" data-restore-state-panel><div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm">Cancelled</span><span class="chip">episode compaction:42</span></div><p><b>Restore recorded context · Cancelled</b></p><p class="provider-sub" data-restore-state-line>Cancelled · no run effect. Nothing was restored. The selected items were not sent; the provider history is untouched; the next run has no restored-context block.</p><div class="controls"><button type="button" data-restore-action>Close</button><button type="button" data-restore-action>Choose recorded items</button></div></div>""" + restored_state_cards)
    crew_page("crew-restore-context-unavailable", "Restore context · Unavailable",
        """Round 21 K9-a W11 copy — worker row Unavailable · recorded source changed (digest mismatch); detail Unavailable · the recorded source changed (digest mismatch). Nothing was restored. Recorded reason: source_changed; footer Close; data-restore-state=unavailable; no silent substitution; re-read candidates.""",
        """<div class="task-detail" data-restore-state="unavailable" data-restore-state-panel><div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm bad">Unavailable</span><span class="chip">episode compaction:42</span></div><p><b>Restore recorded context · Unavailable</b></p><p class="provider-sub" data-restore-state-line>Unavailable · the recorded source changed (digest mismatch). Nothing was restored. <small>Recorded reason: source_changed</small></p><p class="provider-sub">Orbyn re-read the item at apply and refused; it did not substitute another item or send a changed body. Re-read candidates and choose again. Footer: Close.</p><div class="controls"><button type="button" data-restore-action>Close</button></div></div>""")
    crew_page("crew-restore-context-superseded", "Restore context · Superseded",
        """Round 21 K9-a W11 copy — worker row Superseded · a newer compaction episode replaced this selection; detail Superseded · a newer compaction episode replaced this selection. Nothing was restored. Recorded reason: episode_superseded; footer Close; data-restore-state=superseded; old selection not auto-applied; new explicit selection required.""",
        """<div class="task-detail" data-restore-state="superseded" data-restore-state-panel><div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm wait">Superseded</span><span class="chip">new episode compaction:43</span></div><p><b>Restore recorded context · Superseded</b></p><p class="provider-sub" data-restore-state-line>Superseded · a newer compaction episode replaced this selection. Nothing was restored. <small>Recorded reason: episode_superseded</small></p><p class="provider-sub">The old pending selection is not auto-applied to the new episode; Restore context… lists the new episode’s candidates; any restore is a new explicit selection. Footer: Close.</p><div class="controls"><button type="button" data-restore-action>Close</button></div></div>""")


    stats_present = """<div class="sp-stats" data-session-stats-state="present" aria-label="Session statistics"><div><small>Completed steps</small><b>4</b></div><div><small>Cache hit</small><b>85.87%</b></div><div><small>Tokens/sec</small><b>~65 tok/s</b></div><div><small>Effective model</small><b>claude-sonnet-4.5</b></div><div><small>Effort</small><b>Medium</b></div></div>"""
    stats_absent = """<div class="sp-stats" data-session-stats-state="absent" aria-label="Session statistics"><div><small>Completed steps</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Cache hit</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Tokens/sec</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Effective model</small><b>Unknown</b><small>not reported</small></div><div><small>Effort</small><b>Unknown</b><small>not reported</small></div></div>"""
    stats_held = """<div class="sp-stats" data-session-stats-state="held" aria-label="Session statistics"><div><small>Completed steps</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Cache hit</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Tokens/sec</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Effective model</small><b>claude-sonnet-4.5</b><small>resolved for the header</small></div><div><small>Effort</small><b>Medium</b><small>resolved for the header</small></div></div>"""
    prog_present = (
        """<div class="crew-sp-detail-card" data-session-progress="present" data-execution-policy="finite" role="note" aria-label="Details for Builder">"""
        + """<div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm blue">Running</span><span class="chip">Keyboard check · 12 min · attempt 2</span><span class="chip">Finite · 20 turns</span></div>"""
        + """<p class="worker-policy"><b>Policy:</b> Finite · 20 turns <span class="chip">Saved turn limit 20</span> <span class="chip">design-ahead read projection</span></p>"""
        + """<p><b>Current step:</b> Add the focus trap to the settings dialog</p>"""
        + """<p><b>Last durable progress:</b> Event-log replay fixtures pass; the resume boundary is recorded · recorded 12:05</p>"""
        + """<p class="worker-readings"><b>Last activity 10:43</b> · <b>Context 51%</b> · <b>Cumulative usage 5,800,000 tokens</b><small>Worker-session readings; never parent or attempt totals. Context and cumulative usage stay Unknown when not reported.</small></p>"""
        + """<div class="task-grid" aria-label="Worker statistics" data-session-stats-state="present"><div><small>Completed steps</small><b>4</b><small>completed steps recorded for this attempt</small></div><div><small>Cache hit</small><b>85.87%</b><small>reads ÷ (uncached + reads + writes)</small></div><div><small>Tokens/sec</small><b>~65 tok/s</b><small>timed output ÷ decode seconds</small></div><div><small>Effective model</small><b>claude-sonnet-4.5</b><small>resolved for this attempt</small></div><div><small>Effort</small><b>Medium</b><small>resolved for this attempt</small></div></div>"""
        + """<p class="provider-sub">Worker detail after mode/elapsed/attributable usage; existing fields stay: Context 51% (this worker session) · Elapsed 12 min · Permission mode Local · Attributable usage 5,800,000 tokens (this attempt, not parent total). W10 SessionStats exposes steps_completed only — no N of M denominator is shown; Unknown is never 0, 0% or 0 tok/s; parent/other-worker totals are never substituted.</p></div>"""
    )
    prog_continuous = (
        """<div class="crew-sp-detail-card" data-session-progress="present" data-execution-policy="continuous" role="note" aria-label="Details for Builder">"""
        + """<div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm blue">Running</span><span class="chip">Keyboard check · 12 min · attempt 2</span><span class="chip">Continuous</span></div>"""
        + """<p class="worker-policy"><b>Policy:</b> Continuous <span class="chip">No turn limit</span> · saved turn limit 20 kept for a switch back to Finite <span class="chip">design-ahead read projection</span></p>"""
        + """<p><b>Current step:</b> Add the focus trap to the settings dialog</p>"""
        + """<p><b>Last durable progress:</b> Event-log replay fixtures pass; the resume boundary is recorded · recorded 12:05</p>"""
        + """<p class="worker-readings"><b>Last activity 10:43</b> · <b>Context 51%</b> · <b>Cumulative usage 5,800,000 tokens</b><small>Worker-session readings; never parent or attempt totals. No stop reason is recorded while running; Stop stays available.</small></p>"""
        + """<div class="task-grid" aria-label="Worker statistics" data-session-stats-state="present"><div><small>Completed steps</small><b>4</b><small>completed steps recorded for this attempt</small></div><div><small>Cache hit</small><b>85.87%</b><small>reads ÷ (uncached + reads + writes)</small></div><div><small>Tokens/sec</small><b>~65 tok/s</b><small>timed output ÷ decode seconds</small></div><div><small>Effective model</small><b>claude-sonnet-4.5</b><small>resolved for this attempt</small></div><div><small>Effort</small><b>Medium</b><small>resolved for this attempt</small></div></div>"""
        + """<div class="controls"><button type="button">Stop U2</button></div>"""
        + """<p class="provider-sub">Continuous work proceeds while steps make progress; the saved turn limit is kept for when this project switches back to Finite and is not used here. No stop reason, turns denominator or replacement attempt is invented while the worker is running; unreported readings stay Unknown.</p></div>"""
    )
    prog_stopped = (
        """<div class="crew-sp-detail-card" data-session-progress="stopped" data-execution-policy="finite" role="note" aria-label="Details for Builder">"""
        + """<div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm wait">Paused</span><span class="chip">Stopped · turn budget</span><span class="chip">Keyboard check · 12 min · attempt 2</span><span class="chip">Finite · 20 turns</span></div>"""
        + """<p class="worker-policy"><b>Policy:</b> Finite · 20 turns <span class="chip">design-ahead read projection</span></p>"""
        + """<p><b>Stop label:</b> Stopped · turn budget · <b>Turns</b> 20 of 20 effective window (turns_used + step_count − 1; pauses at step 21)</p>"""
        + """<p><b>Current step:</b> Add the focus trap to the settings dialog</p>"""
        + """<p><b>Last durable progress:</b> 12 of 20 audit rows written · recorded 11:56</p>"""
        + """<p class="worker-readings"><b>Last activity 10:43</b> · <b>Context 51%</b> · <b>Cumulative usage 5,800,000 tokens</b><small>Worker-session readings retained from the last report; never parent or attempt totals. Continue U2 is offered only when this session is eligible.</small></p>"""
        + """<div class="task-grid" aria-label="Worker statistics" data-session-stats-state="present"><div><small>Completed steps</small><b>4</b><small>completed steps recorded for this attempt</small></div><div><small>Cache hit</small><b>85.87%</b><small>reads ÷ (uncached + reads + writes)</small></div><div><small>Tokens/sec</small><b>~65 tok/s</b><small>timed output ÷ decode seconds</small></div><div><small>Effective model</small><b>claude-sonnet-4.5</b><small>resolved for this attempt</small></div><div><small>Effort</small><b>Medium</b><small>resolved for this attempt</small></div></div>"""
        + """<div class="controls"><button type="button" class="primary">Continue U2</button><button type="button">Review changes</button></div>"""
        + """<p class="provider-sub">No automatic replacement attempt is started. The saved turn limit (20 turns) is preserved; Continue U2 resets this task’s turn window (turns_used) and starts another 20-turn window explicitly; the goal stays Active. The same row uses stop labels: “Stopped · Stopped by you” (after reload not distinguishable without a closed cause), or the Running as Finite fallback state; unreported readings stay Unknown. Design-ahead read projection: policy, turn budget and stop label are derived from the project profile and run fields; SessionWorker/CrewGoal do not persist them today; no new ledger or table.</p></div>"""
    )
    prog_absent = (
        """<div class="crew-sp-detail-card" data-session-progress="absent" data-session-stats-state="absent" data-execution-policy="finite" role="note" aria-label="Details for Researcher">"""
        + """<div class="task-meta"><h3>U4 · Researcher</h3><span class="pill sm wait">Attention</span><span class="chip">attempt 1 · 4 min</span><span class="chip">Finite · 20 turns</span></div>"""
        + """<p class="worker-policy"><b>Policy:</b> Finite · 20 turns</p>"""
        + """<p><b>Current step:</b> Unknown <span class="chip">not reported</span> · <b>Last activity:</b> Unknown</p>"""
        + """<p><b>Last durable progress:</b> Unknown</p><p class="provider-sub">No durable progress was recorded for this attempt; nothing is inferred.</p>"""
        + """<p class="worker-readings"><b>Context Unknown</b> · <b>Cumulative usage Unknown</b><small>No context occupancy or cumulative usage was reported for this attempt; nothing is inferred and 0 is never substituted.</small></p>"""
        + """<div class="task-grid" aria-label="Worker statistics"><div><small>Completed steps</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Cache hit</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Tokens/sec</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Effective model</small><b>Unknown</b><small>not reported</small></div><div><small>Effort</small><b>Unknown</b><small>not reported</small></div></div>"""
        + """<p class="provider-sub">All five stats Unknown; details read not reported for this attempt (usage) or not reported (selection); session block Unknown; never 0, 0% or 0 tok/s; no time/summary invented; recorded values elsewhere are not borrowed. Current step, Context and Cumulative usage are also Unknown, never 0.</p></div>"""
    )
    prog_held = (
        """<div class="crew-sp-detail-card" data-session-progress="held" data-session-stats-state="held" data-execution-policy="finite" role="note" aria-label="Details for Builder">"""
        + """<div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm wait">Held · needs person</span><span class="chip">t-interrupted · attempt 2</span><span class="chip">Finite · 20 turns</span></div>"""
        + """<p class="worker-policy"><b>Policy:</b> Finite · 20 turns</p>"""
        + """<p><b>Held reason:</b> Restart interrupted <span class="chip">restart_interrupted</span> · Automatic resume paused; a person must resume.</p>"""
        + """<p><b>Last durable progress:</b> 12 of 20 audit rows written · recorded 11:56</p>"""
        + """<p class="worker-readings"><b>Current step:</b> Add the focus trap to the settings dialog · <b>Last activity 11:56</b> · <b>Context Unknown</b> · <b>Cumulative usage Unknown</b><small>Context and cumulative usage were not reported for this attempt; nothing is inferred. Paused for owner (paused_for_owner) and Retry exhausted (retry_exhausted) use the same precise reason row.</small></p>"""
        + """<div class="task-grid" aria-label="Worker statistics"><div><small>Completed steps</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Cache hit</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Tokens/sec</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Effective model</small><b>claude-sonnet-4.5</b><small>resolved for the header</small></div><div><small>Effort</small><b>Medium</b><small>resolved for the header</small></div></div>"""
        + """<p class="provider-sub">Recovery row: last durable progress: 12 of 20 audit rows written. Stats Unknown; header Effective model claude-sonnet-4.5 / Effort Medium with usage Unknown. Crash-loop copy unchanged; durable progress comes only from the resume/hold audit row. Held reason is a closed code; no automatic replacement attempt is started.</p></div>"""
    )
    page("crew-session-progress", "Session progress and stats · present",
        """Round 21 S10/S4 aligned to W9/W10 landed labels (feat/session-progress-ui abc79fc9a+c5ed0f630 on W10 dcaeae6f1): selected-thread Session stats block at top of SessionPanel (five bars: Completed steps 4, Cache hit 85.87%, Tokens/sec ~65 tok/s, Effective model claude-sonnet-4.5, Effort Medium); worker detail .crew-sp-detail-card[data-session-progress=present] role=note aria-label=Details for Builder, stats group aria-label=Worker statistics; Last durable progress: Event-log replay fixtures pass; the resume boundary is recorded · recorded 12:05. Completed steps is a completed count only (W10 has no steps_total; no N of M); measured_zero shows 0 only for Completed steps; no Turns bar. No Turns bar; no N of M for steps (W10 steps_completed only); no new section heading other than Session stats; existing Context/Elapsed/Permission mode/Attributable usage kept; cumulative vs attempt distinct. data-session-progress=present, data-session-stats-state=present. W9 after-21 captures confirmed: present recorded 12:05; 11 frames x 3 themes, 0 failed. Pass 642 adds Policy (Finite · 20 turns; design-ahead read projection), Current step, Last activity, explicit Context 51% and Cumulative usage 5,800,000 tokens worker-session readings; values stay Unknown when unreported and are never parent/attempt totals; SessionWorker/CrewGoal do not persist policy/turn-budget/closed-cause fields today.""",
        chat("chat-live") + panel_scrolled([("Session stats", "", stats_present), ("Workers", "2", sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min · Finite · 20 turns", """<span class="blue">Running</span>""", True) + prog_present + sp_row("", "U4 · Researcher", "Waiting for U2 · 4 min", "Waiting") + prog_absent)], sub="Remember notifications · Atlas / main", foot="Session stats at panel top; worker detail after mode/elapsed/attributable usage. Present t-done; absent t-approval. Policy, Current step, Context and Cumulative usage are worker-session readings; no stop reason while running."))
    page("crew-session-progress-continuous", "Session progress and stats · continuous running",
        """Design-ahead (Order 2 execution policy + Order 5 status): selected-thread Session stats and worker detail for a running Continuous worker. Policy: Continuous (no turn limit; saved turn limit 20 kept for a switch back to Finite); Current step from the worker plan (Add the focus trap to the settings dialog); Last activity 10:43; Context 51%; Cumulative usage 5,800,000 tokens (worker-session readings, never parent/attempt totals); stats grid retained; Stop U2 available; no stop reason while running; Unknown when a reading is absent. No Turns denominator or automatic replacement attempt is invented. Copy agrees with crew-settings-execution-continuous; Light/Dark/Dim; capture pending.""",
        chat("chat-live").replace("Updating settings · 2 working", "Running continuously · 2 working") + panel_scrolled([("Session stats", "", stats_present), ("Workers", "1", sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min · Continuous", """<span class="blue">Running</span>""", True) + prog_continuous)], sub="Remember notifications · Atlas / main", foot="Continuous: work proceeds while steps make progress; Stop stays available; no stop reason is recorded while running; saved turn limit is kept for Finite and not used here."))
    page("crew-session-progress-stopped", "Session progress and stats · stopped",
        """Design-ahead (Order 1/2 limits + Order 5 status): worker/task pause at the turn budget; the goal stays Active. Paused + Stopped · turn budget; Policy Finite · 20 turns (design-ahead read projection); Turns 20 of 20 effective window (turns_used + step_count − 1; pauses at step 21); Current step Add the focus trap to the settings dialog; Last durable progress 12 of 20 audit rows written · recorded 11:56; Last activity 10:43; Context 51%; Cumulative usage 5,800,000 tokens retained; Continue U2 resets task_turns_used and is offered only when the session is eligible; Review changes; no automatic replacement attempt; saved turn limit preserved. Stop labels: Stopped · Stopped by you (after reload not distinguishable without a closed cause) and Running as Finite fallback; unknown readings stay Unknown. Policy/turn-budget/stop-label are design-ahead read projections; no new ledger/table. Light/Dark/Dim; capture pending.""",
        chat("chat-live").replace("Updating settings · 2 working", "Paused · Builder paused at the turn budget · goal stays Active") + panel_scrolled([("Session stats", "", stats_present), ("Workers", "1", sp_row("wait", "U2 · Builder", "Paused · Stopped · turn budget · Finite · 20 turns", """<span class="wait">Paused</span>""", True) + prog_stopped)], sub="Remember notifications · Atlas / main", foot="Paused at the turn budget; Continue U2 resets this task’s turn window and is explicit and only when eligible; goal stays Active; no automatic replacement attempt; Policy/turn-budget/stop label are design-ahead read projections; Context/Cumulative remain Unknown when unreported."))
    page("crew-session-progress-held", "Session progress and stats · held",
        """Round 21 S10/S4 held state (crew-crash-loop t-interrupted) with Policy Finite · 20 turns and Held reason Restart interrupted (restart_interrupted); automatic resume paused, a person must resume; Paused for owner (paused_for_owner) and Retry exhausted (retry_exhausted) use the same precise reason row. Last durable progress: 12 of 20 audit rows written · recorded 11:56; Recovery row last durable progress: 12 of 20 audit rows written; worker stats Unknown; header Session stats Effective model claude-sonnet-4.5 / Effort Medium with usage Unknown; Current step, Context and Cumulative usage shown/Unknown; data-session-progress=held, data-session-stats-state=held; crash-loop copy unchanged. W9 after-21 captures confirmed: present recorded 12:05 / held recorded 11:56; 11 frames x 3 themes, 0 failed.""",
        chat("chat-live").replace("Updating settings · 2 working", "Held · Builder needs person") + panel_scrolled([("Session stats", "", stats_held), ("Workers", "1", sp_row("wait", "U2 · Builder", "Needs person · automatic resume paused · restart_interrupted", """<span class="wait">Needsperson</span>""", True) + prog_held)], sub="Remember notifications · Atlas / main", foot="Held: progress from the hold audit row; usage/steps/cache/speed Unknown; header resolved model/effort only. Held reason and recovery closed codes are precise; no automatic resume or replacement attempt."))
    page("crew-session-progress-absent", "Session progress and stats · absent / Unknown",
        """Round 21 S10/S4 absent state (crew t-approval) with Policy Finite · 20 turns; Current step Unknown, Last activity Unknown, Context Unknown, Cumulative usage Unknown; worker detail Last durable progress: Unknown + No durable progress was recorded for this attempt; nothing is inferred.; all five stats Unknown, details not reported for this attempt (usage) / not reported (selection); Session stats block Unknown; data-session-progress=absent, data-session-stats-state=absent; never 0/0%/0 tok/s; no time/summary invented; no parent/other-worker substitution. Record with no report: N attempts recorded; no report yet (e.g. 2 attempts recorded; no report yet) — no summary/time invented. measured_zero shows 0 only for Completed steps; other stats stay Unknown. W9 after-21 captures confirmed: present recorded 12:05 / held recorded 11:56; 11 frames x 3 themes, 0 failed.""",
        chat("chat-live") + panel_scrolled([("Session stats", "", stats_absent), ("Workers", "2", sp_row("wait", "U4 · Researcher", "Needs permission to read fixtures/keyboard.json · 4 min", """<span class="wait">Attention</span>""", True) + prog_absent + sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min", """<span class="blue">Running</span>"""))], sub="Remember notifications · Atlas / main", foot="Absent t-approval: session block and worker stats all Unknown; Current step, Context and Cumulative usage Unknown too; nothing inferred; no zero substitution. Record with no report: 2 attempts recorded; no report yet; no summary or time is invented. measured_zero shows 0 only for Completed steps (0); Cache hit, Tokens/sec, Effective model and Effort remain Unknown, and the details read not reported for this attempt / not reported."))
    page("crew-session-progress-narrow", "Session progress and stats · narrow",
        """Narrow 420 px S10/S4: selected-thread Session stats wraps to two columns; worker detail policy line, Current step, Last durable progress, Last activity/Context/Cumulative readings and five stats wrap to two columns; no sideways scroll; focus/scroll to worker detail; no Turns; reduced motion unchanged. data-session-progress=present; Policy Finite · 20 turns; Current step Add the focus trap to the settings dialog; Context 51%; Cumulative usage 5,800,000 tokens. W9 after-21 narrow capture pending.""",
        NAV() + """<div class="crew-workspace">""" + session_panel("""<dl class="sp-env"><dt>Execution host</dt><dd>Local service · this Mac</dd><dt>Runtime</dt><dd>DeepSeek Harness 0.3.0-rc.2</dd></dl>""", [("Session stats", "", stats_present), ("Workers", "1", sp_row("blue", "U2 · Builder", "Working · Keyboard check · 12 min · Finite · 20 turns", """<span class="blue">Running</span>""", True) + prog_present)], note="Narrow: Session stats and worker statistics wrap to two columns; Policy, Current step, Last activity, Context and Cumulative usage wrap without sideways scroll; no stop reason while running; existing Context/Elapsed/Permission mode kept.") + """</div>""", narrow=True)

    # ---------------------------------------------------------------- Pass 631 Round-22: composer controls (main #3521 voice + #3531 Team/Solo)
    CC_MIC = """<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>"""
    CC_STOP = """<svg width="13" height="13" viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="1.8" fill="currentColor"/></svg>"""

    def cc_tray(caption="Listening for Chief of Staff…", primary="Stop & send", *, error=False, disabled=False):
        err = " voice-tray-error" if error else ""
        return (f"""<div class="voice-tray" role="status" aria-live="polite" aria-label="Streaming Voice capture">"""
                f"""<span class="voice-vad" aria-hidden="true"></span><span class="voice-wave" aria-hidden="true">▁▃▅▇▅▃▁</span>"""
                f"""<span class="voice-caption{err}">{caption}</span><span class="grow"></span>"""
                f"""<button type="button" class="primary" data-voice-tray-primary{(' disabled' if disabled else '')}>{primary}</button>"""
                f"""<button type="button">Dismiss</button></div>""")

    def cc_bar(mode="team", *, team_disabled=False, voice="ready", draft="", tray=""):
        team_sel = "true" if (mode == "team" and not team_disabled) else "false"
        solo_sel = "true" if (mode == "solo" or team_disabled) else "false"
        team_dis = " disabled" if team_disabled else ""
        team_title = "Set up Crew for this project to use Team mode" if team_disabled else "Chief of Staff with Project Crew delegation"
        solo_title = "Direct chat with Chief of Staff only"
        if voice == "ready":
            vdis, pressed, glyph, vtitle = "", "false", CC_MIC, "Talk to Chief of Staff (Option+Space)"
        elif voice == "listening":
            vdis, pressed, glyph, vtitle = "", "true", CC_STOP, "Talk to Chief of Staff (Option+Space)"
        elif voice == "desktop":
            vdis, pressed, glyph, vtitle = " disabled", "false", CC_MIC, "Open the desktop app to use Streaming Voice"
        else:
            vdis, pressed, glyph, vtitle = " disabled", "false", CC_MIC, "Enable Streaming Voice in Plugins"
        return ("""<div class="pane-composer cc-demo"><div class="composer-box">""" + tray
                + f"""<textarea aria-label="Message Chief of Staff" rows="2" placeholder="Ask Chief of Staff…">{draft}</textarea>"""
                + """<div class="tools"><button type="button" class="cc-attach" aria-label="Attach files" title="Attach files">＋</button><span class="grow"></span>"""
                + f"""<span class="crew-tseg" role="tablist" aria-label="Reply scope"><button type="button" role="tab" aria-selected="{team_sel}" title="{team_title}"{team_dis}>Team</button><button type="button" role="tab" aria-selected="{solo_sel}" title="{solo_title}">Solo</button></span>"""
                + """<span class="composer-chief" title="Chief of Staff">""" + face("chief", "", 24) + """</span>"""
                + f"""<button type="button" class="voice-composer-btn" aria-label="Talk to Chief of Staff" aria-pressed="{pressed}" title="{vtitle}"{vdis}>{glyph}</button>"""
                + """<button type="button" class="cc-send primary" aria-label="Send">Send</button></div></div></div>""")

    def cc_card(title, body, note=""):
        n = f"""<p class="provider-sub">{note}</p>""" if note else ""
        return f"""<div class="cc-card"><div class="cc-card-head"><b>{title}</b></div>{body}{n}</div>"""

    cc_cards = (
        cc_card("Team mode · Streaming Voice ready",
            cc_bar("team", voice="ready", draft="Check dark mode too"),
            "Composer bar keeps Attach files · Team | Solo (role=tablist aria-label Reply scope) · Chief face · voice mic · Send. Team title: Chief of Staff with Project Crew delegation; Solo title: Direct chat with Chief of Staff only. Voice label: Talk to Chief of Staff; title: Talk to Chief of Staff (Option+Space).")
        + cc_card("Solo mode · Streaming Voice listening",
            cc_bar("solo", voice="listening", draft="", tray=cc_tray("Listening for Chief of Staff…", "Stop & send")),
            "Solo selected; active mic becomes the stop square (aria-pressed=true). ComposerVoiceTray sits above the field with VAD dot, waveform, caption, Stop & send and Dismiss; capture is decoupled from Computer Use.")
        + cc_card("Voice disabled · Team disabled when Crew is not ready",
            cc_bar("solo", team_disabled=True, voice="desktop", draft="", tray=cc_tray("Enable Streaming Voice in Plugins", "Send", disabled=True)),
            "Voice disabled titles: Open the desktop app to use Streaming Voice (no person key) or Enable Streaming Voice in Plugins (voice off); the button is disabled in both. Team disabled title: Set up Crew for this project to use Team mode; Team is skipped by arrow keys and Solo is selected.")
        + cc_card("Voice tray states",
            cc_tray("Couldn’t start the microphone. Check Microphone permission in System Settings.", "Send", error=True)
            + cc_tray("Sending…", "Send", disabled=True)
            + cc_tray("Send the summary when I stop.", "Send"),
            "Tray caption falls back to Listening for Chief of Staff…, Sending… while thinking, service error text (role=alert/inline), or partial/final transcript; primary action is Send when idle/sendable and Stop & send while listening; Dismiss clears the tray. Nothing is sent until Send or Stop & send.")
    )
    crew_page("crew-composer-controls", "Composer controls · Team/Solo + Streaming Voice",
        """Round-22 Pass 631 design-ahead, source-derived from origin/main 0c79f1498: main #3521 ComposerVoiceButton + ComposerVoiceTray (web/src/features/voice/ui/ComposerVoiceControls.tsx) and main #3531 ThreadModeToggle + Chief of Staff with Project Crew delegation title (web/src/features/thread/crew/mode/ThreadModeToggle.tsx). Closes the audit gaps G3/G4 with a focused component reference: Team | Solo segmented control paired with the Chief face in the composer bar (role=tablist aria-label Reply scope; titles Chief of Staff with Project Crew delegation / Direct chat with Chief of Staff only; Team disabled with Set up Crew for this project to use Team mode; arrow keys move tabs and skip disabled Team), voice mic (label Talk to Chief of Staff; title Talk to Chief of Staff (Option+Space) when ready; Open the desktop app to use Streaming Voice / Enable Streaming Voice in Plugins when disabled; stop square + aria-pressed while listening), and tray (VAD dot, waveform, Listening for Chief of Staff…, Sending…, partial/final transcript, service error, Send / Stop & send, Dismiss). Existing chat/crew-direct/session-panel frames still show the pre-control composer; this adds the focused reference; updating every composer-bearing frame is a follow-up if lead wants full-surface visual sync. New ids stable; Light/Dark/Dim/narrow; no new motion (existing transitions only). W11/QA capture pending.""",
        """<div class="cc-cards">""" + cc_cards + """</div>""")
    crew_page("crew-composer-controls-narrow", "Composer controls · narrow",
        """Narrow 420 px: Team | Solo toggle, Chief face, voice mic and Send wrap within the composer bar; tray caption/actions stack without sideways scroll; disabled titles stay reachable via title/aria; no new motion. Source-derived from origin/main; W11/QA capture pending.""",
        """<div class="cc-cards">"""
        + cc_card("Team mode · voice ready", cc_bar("team", voice="ready", draft="Check dark mode too"), "Reply scope Team | Solo in the narrow composer bar; Titles preserved.")
        + cc_card("Solo · listening", cc_bar("solo", voice="listening", tray=cc_tray("Listening for Chief of Staff…", "Stop & send")), "Tray wraps above the field; Stop & send and Dismiss stay reachable.")
        + cc_card("Voice disabled", cc_bar("solo", team_disabled=True, voice="off", tray=cc_tray("Enable Streaming Voice in Plugins", "Send", disabled=True)), "Disabled titles explain how to enable voice or Crew.")
        + """</div>""", narrow=True)


    # ---------------------------------------------------------------- Pass 631 Round-22: Plugins hub + Streaming Voice (source-derived from main 0c79f1498)
    def plugin_page(key, title, note, content, narrow=False):
        nav = chat_nav(True, destination="plugins", selected="plugins-hub")
        bar = f"""<div class="bar"><span class="sub wide">Atlas　 /　 Plugins</span><strong>{title}</strong><span class="grow"></span>""" + link("Return to session", "chat-live") + """</div>"""
        body = nav + f"""<div class="workarea">{bar}<div class="scroll"><div class="plugins-page">{content}</div></div></div>"""
        add("Plugins", key, title, note, body, narrow=narrow)

    def pg_badge(text, tone="muted"):
        return f"""<span class="pg-badge {tone}">{text}</span>"""

    def pg_toggle(on, label, disabled=False):
        dis = ' disabled aria-disabled="true" data-disabled="true"' if disabled else ''
        return f"""<span class="pg-toggle" role="switch" aria-checked="{str(on).lower()}" aria-label="{label}"{dis}><span class="pg-knob" aria-hidden="true"></span></span>"""

    def pg_card(name, desc, badge, badge_tone, on, action="Configure"):
        return (f"""<article class="plugin-card" aria-label="{name}"><div class="plugin-card-top"><div class="plugin-card-identity">"""
                f"""<span class="plugin-icon-box" aria-hidden="true">▣</span><div class="plugin-card-headings"><div class="plugin-card-title-row"><h3>{name}</h3>{pg_badge(badge, badge_tone)}</div>"""
                f"""<p class="plugin-card-desc">{desc}</p></div></div></div><div class="plugin-card-foot"><div class="plugins-grant-actions">{pg_toggle(on, 'Enable ' + name)}<span class="plugin-status-label">{'On' if on else 'Off'}</span></div>"""
                f"""<button type="button" class="plugin-open">{action}</button></div></article>""")

    def pg_quick(name, meta):
        return f"""<a class="plugin-quick-card" href="#plugins-hub"><span class="plugin-quick-copy"><strong>{name}</strong><span>{meta}</span></span><span aria-hidden="true">→</span></a>"""

    builtin_cards = (
        pg_card("Streaming Voice", "Always-available speech-to-Chief-of-Staff capture (built-in or OS-native).", "Built-in", "muted", True)
        + pg_card("Snap Shot", "Instant region & window screenshot capture into chat.", "Built-in", "muted", True)
        + pg_card("Browser & Page Checks", "Governed browser profiles, CDP inspection, and page checks.", "Built-in", "muted", True)
        + pg_card("Semantic Code (sem)", "Structural code entity search, semantic diffs, and impact analysis.", "Built-in", "muted", True)
        + pg_card("Code Mode (PTC)", "Programmatic tool calling script execution sandbox.", "Built-in", "muted", False)
        + pg_card("Devices & Simulators", "iOS Simulator and Android emulator automation and previews.", "Built-in", "muted", True)
    )
    beta_cards = (
        pg_card("Computer Use", "Screen observation, click-through guidance overlays, and consented desktop actions.", "Beta", "warn", False)
        + pg_card("Labs", "Experimental opt-in capabilities and preview workflows.", "Beta", "warn", False)
    )
    installed_quicks = pg_quick("MCP Servers", "2 configured") + pg_quick("Connectors", "2 installed") + pg_quick("Provider Plugins", "2 installed")
    installed_cards = (
        pg_card("GitHub", "External MCP server configured in Claude.", "MCP", "muted", True, "Open")
        + pg_card("postgres-dev", "External MCP server configured in Codex.", "MCP", "muted", False, "Open")
        + pg_card("Linear", "Linear issue tracker connector.", "Connector", "muted", True, "Open")
        + pg_card("OpenBot AG-UI", "OpenBot AG-UI protocol connector.", "Connector", "muted", True, "Open")
        + pg_card("orbyn-skills", "Antigravity plugin orbyn-skills.", "Antigravity", "muted", True, "Open")
        + pg_card("vercel-plugin", "Claude plugin vercel-plugin.", "Claude", "muted", True, "Open")
    )
    hub_body = (
        """<header class="plugins-header"><div class="plugins-title-block"><h1>Plugins</h1><p class="plugins-subtitle">Manage built-in capabilities, experimental beta features, and installed extensions.</p></div>"""
        """<div class="plugins-header-actions"><button type="button">Refresh</button><button type="button" class="primary">Add plugin</button></div></header>"""
        """<div class="plugins-toolbar"><div class="plugins-tabs" role="tablist" aria-label="Plugin groups">"""
        """<button type="button" role="tab" aria-selected="true">All <span class="plugins-tab-count">14</span></button><button type="button" role="tab" aria-selected="false">Built-in <span class="plugins-tab-count">6</span></button><button type="button" role="tab" aria-selected="false">Beta <span class="plugins-tab-count">2</span></button><button type="button" role="tab" aria-selected="false">Installed <span class="plugins-tab-count">6</span></button></div>"""
        """<span class="plugins-search-wrap"><input type="search" aria-label="Filter plugins" placeholder="Filter plugins…"></span></div>"""
        """<section class="plugins-section" aria-label="Built-in"><div class="plugins-section-head"><h2>Built-in</h2><span class="plugins-section-count">6</span></div><div class="plugins-grid">""" + builtin_cards + """</div></section>"""
        """<section class="plugins-section" aria-label="Beta"><div class="plugins-section-head"><h2>Beta</h2><span class="plugins-section-count">2</span></div><div class="plugins-grid">""" + beta_cards + """</div></section>"""
        """<section class="plugins-section" aria-label="Installed & External"><div class="plugins-section-head"><h2>Installed &amp; External</h2><span class="plugins-section-count">6</span></div>"""
        """<div class="plugins-quick-links">""" + installed_quicks + """</div>"""
        """<div class="plugins-grid">""" + installed_cards + """</div></section>"""
    )
    plugin_page("plugins-hub", "Plugins hub",
        """Round-22 Pass 631 design-ahead, source-derived from origin/main 0c79f1498 (web/src/features/plugins/pages/PluginsHubView.tsx, web/mock/api/plugins.ts): Plugins page with sidebar Plugins nav, header Plugins + subtitle “Manage built-in capabilities, experimental beta features, and installed extensions.”, Refresh and Add plugin; tabs All 14 / Built-in 6 / Beta 2 / Installed 6 (role=tablist aria-label Plugin groups, arrow keys) + Filter plugins…; sections Built-in (Streaming Voice, Snap Shot, Browser & Page Checks, Semantic Code (sem), Code Mode (PTC), Devices & Simulators), Beta (Computer Use, Labs), Installed & External quick links (MCP Servers 2 configured, Connectors 2 installed, Provider Plugins 2 installed) and cards (GitHub, postgres-dev, Linear, OpenBot AG-UI, orbyn-skills, vercel-plugin); each card has badge, description, enable toggle + On/Off, Configure/Open. Add plugin dialog, error/empty/loading, Computer Use/MCP/Connectors/Provider Plugins/Browser detail pages and Settings destination are remaining audit gaps (hub + Streaming Voice covered here). New group Plugins; Light/Dark/Dim + narrow; no new motion. W9/QA capture pending.""",
        hub_body)
    plugin_page("plugins-hub-narrow", "Plugins hub · narrow",
        """Narrow 420 px: Plugins header and actions wrap; group tabs scroll/wrap in one row; search full width; cards stack single-column; quick links stack; badges/toggles/actions stay reachable; no sideways scroll. Source-derived; W9/QA capture pending.""",
        hub_body, narrow=True)

    def pg_detail_body(*, failed=False, retry=False):
        if failed:
            pill = """<span class="pill sm bad">Check failed</span>"""
            kv = ("""<div class="plugins-kv-item"><span>Ready</span><strong>Failed to load</strong></div><div class="plugins-kv-item"><span>Model installed</span><strong>Failed to load</strong></div>"""
                  """<div class="plugins-kv-item"><span>Model name</span><strong class="mono">—</strong></div><div class="plugins-kv-item"><span>Listening</span><strong>Unavailable</strong></div>""")
            err = """<div class="plugins-banner plugins-banner-err" role="alert"><span>Couldn’t check voice readiness.</span><button type="button">Retry</button></div>"""
        else:
            pill = """<span class="pill sm good">Ready</span>"""
            kv = ("""<div class="plugins-kv-item"><span>Ready</span><strong>Yes</strong></div><div class="plugins-kv-item"><span>Model installed</span><strong>Installed</strong></div>"""
                  """<div class="plugins-kv-item"><span>Model name</span><strong class="mono">sherpa-onnx-streaming-zipformer-en</strong></div><div class="plugins-kv-item"><span>Listening</span><strong>Idle</strong></div>""")
            err = ""
        return (
            """<header class="plugins-detail-head"><div class="plugins-crumb-bar"><nav class="plugins-crumbs" aria-label="Breadcrumb"><a href="#plugins-hub">Plugins</a><span aria-hidden="true">/</span><span aria-current="page">Streaming Voice</span></nav><button type="button">← Back to Plugins</button></div>"""
            """<div class="plugins-detail-title-row"><div class="plugins-detail-title-left"><span class="plugin-icon-box" aria-hidden="true">▣</span><div class="plugins-title-block"><div class="plugin-card-title-row"><h1>Streaming Voice</h1>""" + pg_badge("Built-in", "muted") + """</div><p class="plugins-subtitle">Always-available speech-to-Chief-of-Staff capture (built-in or OS-native).</p></div></div>"""
            """<span class="plugins-grant-actions">""" + pg_toggle(True, "Enable Streaming Voice") + """<span class="plugin-status-label">On</span></span></div></header>"""
            """<div class="plugins-stack"><div class="plugins-banner" role="status"><span>Streaming Voice is always enable-able and decoupled from Computer Use (Beta) — talking to Chief of Staff works even when Computer Use is Off.</span></div>"""
            """<section class="plugins-detail-card" aria-label="Speech engine and readiness"><div class="plugins-card-head"><h2>Speech engine &amp; readiness</h2><div class="plugins-grant-actions">""" + pill + """<button type="button">Refresh status</button></div></div>"""
            """<div class="plugins-form-row"><label class="plugins-field">Speech engine<select aria-label="Speech engine"><option selected>Built-in sherpa</option><option>OS-native</option></select></label></div>"""
            """<div class="plugins-kv-grid">""" + kv + """</div>""" + err + """</section>"""
            """<section class="plugins-detail-card" aria-label="Shortcut and behavior"><h2>Shortcut &amp; capture behavior</h2><div class="plugins-form-row"><label class="plugins-field">Shortcut<input class="mono" type="text" value="Option+Space" aria-label="Shortcut"></label><button type="button" class="primary">Save shortcut</button></div>"""
            """<div class="setting-list"><div class="setting-line"><b>Floating Voice Pill</b><small>Show the compact floating voice indicator while dictating.</small>""" + pg_toggle(True, "Floating Voice Pill") + """</div>"""
            """<div class="setting-line"><b>Spoken replies (OS TTS)</b><small>Read Chief of Staff replies aloud using operating-system speech synthesis.</small>""" + pg_toggle(False, "Spoken replies (OS TTS)") + """</div>"""
            """<div class="setting-line"><b>Include active window by default</b><small>Attach active window context alongside your voice prompt when available.</small>""" + pg_toggle(False, "Include active window by default") + """</div></div></section></div>"""
        )
    plugin_page("plugins-streaming-voice", "Plugins · Streaming Voice",
        """Round-22 Pass 631 design-ahead, source-derived from origin/main 0c79f1498 (StreamingVoicePage.tsx, ComposerVoiceControls.tsx): detail page with breadcrumb Plugins / Streaming Voice + Back to Plugins, Built-in badge, description, Enable Streaming Voice toggle On; banner “Streaming Voice is always enable-able and decoupled from Computer Use (Beta) — talking to Chief of Staff works even when Computer Use is Off.”; Speech engine & readiness with Ready pill + Refresh status, Speech engine (Built-in sherpa / OS-native), Ready Yes, Model installed Installed, Model name sherpa-onnx-streaming-zipformer-en, Listening Idle; Shortcut & capture behavior with Shortcut Option+Space + Save shortcut, Floating Voice Pill On, Spoken replies (OS TTS) Off, Include active window by default Off. Fix #3523: default mock settles Ready and never shows Check failed; genuine failure still shows Check failed/Failed to load/Retry (see plugins-streaming-voice-failed). Captures pending; Computer Use/MCP/Browser detail pages remain audit gaps.""",
        pg_detail_body(failed=False))
    plugin_page("plugins-streaming-voice-failed", "Plugins · Streaming Voice · failed readiness",
        """Round-22 Pass 631 design-ahead: genuine readiness failure on Streaming Voice — Check failed pill, Failed to load for Ready/Model installed, Model name —, Listening Unavailable, error alert “Couldn’t check voice readiness.” + Retry; no Check failed on the default mock after fix #3523, and a later success clears it. Source-derived; captures pending.""",
        pg_detail_body(failed=True))


    # ---------------------------------------------------------------- Pass 632 Round-23: audit gaps — Plugins detail/hub states, R16 caps/declined, S10 measured_zero, K8 scope hints
    def p632_plugin_head(title, desc, badge, badge_tone="muted", *, enabled=None, toggle_label=None, disabled=False):
        toggle = ""
        if enabled is not None:
            toggle = """<span class="plugins-grant-actions">""" + pg_toggle(enabled, toggle_label or ("Enable " + title), disabled=disabled) + """<span class="plugin-status-label">""" + ("On" if enabled else "Off") + """</span></span>"""
        return ("""<header class="plugins-detail-head"><div class="plugins-crumb-bar"><nav class="plugins-crumbs" aria-label="Breadcrumb"><a href="#plugins-hub">Plugins</a><span aria-hidden="true">/</span><span aria-current="page">""" + title + """</span></nav><button type="button">← Back to Plugins</button></div>"""
                """<div class="plugins-detail-title-row"><div class="plugins-detail-title-left"><span class="plugin-icon-box" aria-hidden="true">▣</span><div class="plugins-title-block"><div class="plugin-card-title-row"><h1>""" + title + """</h1>""" + pg_badge(badge, badge_tone) + """</div><p class="plugins-subtitle">""" + desc + """</p></div></div>""" + toggle + """</div></header>""")

    def p632_panel(title, badge, desc, body, *, badge_tone="muted", enabled=None, toggle_label=None, disabled=False):
        return p632_plugin_head(title, desc, badge, badge_tone, enabled=enabled, toggle_label=toggle_label, disabled=disabled) + """<div class="plugins-stack">""" + body + """</div>"""

    plugin_page("plugins-hub-loading", "Plugins hub · loading",
        """Round-23 Pass 632: hub initial load (PluginsPage waitingInitial) — Plugins header + subtitle, no cards yet; Loading label “Loading plugins” with 4 placeholder rows; no error banner, no empty claim while loading. Source-derived from origin/main 1b19e8e4c (PluginsPage.tsx loading label). Light/Dark/Dim; capture pending.""",
        """<header class="plugins-header"><div class="plugins-title-block"><h1>Plugins</h1><p class="plugins-subtitle">Manage built-in capabilities, experimental beta features, and installed extensions.</p></div><div class="plugins-header-actions"><button type="button" disabled>Refresh</button><button type="button" class="primary" disabled>Add plugin</button></div></header>"""
        + """<div class="plugins-empty" role="status" aria-label="Loading plugins"><strong>Loading plugins</strong><span>Reading built-in, beta and installed plugins…</span><div class="cc-cards" aria-hidden="true">""" + "".join("""<div class="cc-card"><div class="cc-card-head">▣ &nbsp;</div><div class="plugins-banner">Loading…</div></div>""" for _ in range(4)) + """</div></div>""")
    plugin_page("plugins-hub-error", "Plugins hub · error",
        """Round-25 Pass 634 aligned to W11 scenario plugins-overview-error (GET /api/plugins → 500 {code:"plugins_unavailable", message:"Couldn't load plugins. The plugin service did not answer."}): hub banner role=alert data-plugins-error="overview" with exact service message + Retry (re-fetches, stays error); header Refresh/Add plugin; tabs show 0 counts (All/Built-in/Beta/Installed); no cards and no empty-state copy while the read failed (tabs show 0 counts). W11 landed head aa33033ea (Draft PR #3566); captures evidence/crew-ui-captures/images/. QA probe 14/14 passed; no new plugins-overview-error frame id (scenario recorded here). Existing plugins-detail-error uses the same message on Snap Shot detail with toggle disabled.""",
        """<header class="plugins-header"><div class="plugins-title-block"><h1>Plugins</h1><p class="plugins-subtitle">Manage built-in capabilities, experimental beta features, and installed extensions.</p></div><div class="plugins-header-actions"><button type="button">Refresh</button><button type="button" class="primary">Add plugin</button></div></header>"""
        + """<div class="plugins-banner plugins-banner-err" role="alert" data-plugins-error="overview"><span>Couldn't load plugins. The plugin service did not answer.</span><button type="button">Retry</button></div>"""
        + """<div class="plugins-toolbar"><div class="plugins-tabs" role="tablist" aria-label="Plugin groups"><button type="button" role="tab" aria-selected="true">All <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Built-in <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Beta <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Installed <span class="plugins-tab-count">0</span></button></div></div>""")
    plugin_page("plugins-hub-error-narrow", "Plugins hub · error · narrow",
        """Pass 636 Round-27 narrow coverage: plugins overview error at 420 px. Same landed copy/hooks as plugins-hub-error (W11 PR #3566/app main afeec6970; scenario plugins-overview-error): header Refresh/Add plugin wrap; banner role=alert data-plugins-error=overview with exact service message Couldn't load plugins. The plugin service did not answer. + Retry; 0-count tabs (All/Built-in/Beta/Installed) wrap; no cards and no empty-state copy. Narrow shows banner message and Retry stacked/reachable without sideways scroll; no new copy/hooks; coverage frame for prior-gap narrow (QA recommended). Light/Dark/Dim; 0 overflow.""",
                """<header class="plugins-header"><div class="plugins-title-block"><h1>Plugins</h1><p class="plugins-subtitle">Manage built-in capabilities, experimental beta features, and installed extensions.</p></div><div class="plugins-header-actions"><button type="button">Refresh</button><button type="button" class="primary">Add plugin</button></div></header>"""
        + """<div class="plugins-banner plugins-banner-err" role="alert" data-plugins-error="overview"><span>Couldn't load plugins. The plugin service did not answer.</span><button type="button">Retry</button></div>"""
        + """<div class="plugins-toolbar"><div class="plugins-tabs" role="tablist" aria-label="Plugin groups"><button type="button" role="tab" aria-selected="true">All <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Built-in <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Beta <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Installed <span class="plugins-tab-count">0</span></button></div></div>""", narrow=True)

    plugin_page("plugins-hub-empty", "Plugins hub · empty group and filtered empty",
        """Round-23 Pass 632: honest empty states — a filtered group reads “No matching plugins” / “Try clearing your search filter or switching plugin groups.”; an unfiltered empty group reads “No matching plugins” / “No plugins are available in this group.”; installed empty note “No installed extensions” / “Configure MCP servers, connectors, or provider plugins using the links above.”; counts show 0; no cards invented. Source-derived (PluginsHubView empty states). Light/Dark/Dim; capture pending.""",
        """<header class="plugins-header"><div class="plugins-title-block"><h1>Plugins</h1><p class="plugins-subtitle">Manage built-in capabilities, experimental beta features, and installed extensions.</p></div><div class="plugins-header-actions"><button type="button">Refresh</button><button type="button" class="primary">Add plugin</button></div></header>"""
        + """<div class="plugins-toolbar"><div class="plugins-tabs" role="tablist" aria-label="Plugin groups"><button type="button" role="tab" aria-selected="true">All <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Built-in <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Beta <span class="plugins-tab-count">0</span></button><button type="button" role="tab" aria-selected="false">Installed <span class="plugins-tab-count">0</span></button></div><span class="plugins-search-wrap"><input type="search" aria-label="Filter plugins" placeholder="Filter plugins…" value="keyboard"></span></div>"""
        + """<div class="plugins-empty" role="status"><strong>No matching plugins</strong><span>Try clearing your search filter or switching plugin groups.</span></div>"""
        + """<div class="callout"><b>Unfiltered empty group</b><p>No matching plugins — No plugins are available in this group.</p><p><b>Installed empty:</b> No installed extensions — Configure MCP servers, connectors, or provider plugins using the links above.</p></div>""")
    add_dialog = ("""<div class="dialog-backdrop"><div class="provider-dialog workflow-dialog" role="dialog" aria-modal="true" aria-label="Add a plugin or server"><div class="provider-dialog-head"><h3>Add a plugin or server</h3></div>"""
                  """<p class="plugins-subtitle">Orbyn discovers MCP servers, Connectors, and provider plugins from your configured AI providers and CLI workspaces.</p>"""
                  """<div class="plugins-kv-grid"><div class="plugins-kv-item"><span>MCP Servers</span><strong>Configure via Claude Code or Codex CLI</strong></div><div class="plugins-kv-item"><span>Connectors</span><strong>Managed per provider and account</strong></div><div class="plugins-kv-item"><span>Provider Plugins</span><strong>Loaded from Antigravity or Claude plugin dirs</strong></div></div>"""
                  """<div class="plugins-form-row"><button type="button">Open MCP Servers</button><button type="button">Open Connectors</button><button type="button">Provider Settings</button></div>"""
                  """<div class="provider-dialog-foot"><button type="button" class="primary">Done</button></div></div></div>""")
    plugin_page("plugins-add-dialog", "Plugins · Add a plugin or server",
        """Round-23 Pass 632: AddPluginDialog over the hub — title Add a plugin or server; explainer “Orbyn discovers MCP servers, Connectors, and provider plugins from your configured AI providers and CLI workspaces.”; three discovery rows (MCP Servers · Configure via Claude Code or Codex CLI; Connectors · Managed per provider and account; Provider Plugins · Loaded from Antigravity or Claude plugin dirs); actions Open MCP Servers, Open Connectors, Provider Settings; footer Done; close/Escape returns to hub; nothing is installed by this dialog. Source-derived (AddPluginDialog.tsx). Light/Dark/Dim; capture pending.""",
        hub_body + add_dialog)

    comp_body = (
        """<div class="plugins-banner" role="status"><span>Computer Use is Off by default and strictly decoupled from Streaming Voice — turning Computer Use off never disables voice capture.</span></div>"""
        """<section class="plugins-detail-card" aria-label="Operating mode"><div class="plugins-card-head"><h2>Operating mode</h2></div><div class="plugins-form-row"><label class="plugins-field">Computer Use mode<select aria-label="Computer Use mode"><option selected>Off</option><option>Guide only (Annotate)</option><option>Controlled</option></select></label></div>"""
        """<p class="provider-sub">Mode stays Off until chosen; Guide only annotates, Controlled dispatches consented actions; changing mode never turns voice capture on or off.</p></section>"""
        """<section class="plugins-detail-card" aria-label="System permissions"><div class="plugins-card-head"><h2>System permissions</h2><button type="button">Check permissions</button></div>"""
        """<div class="plugins-banner" role="status"><span>Requires desktop app — OS permission panes can only be inspected and opened from the Orbyn desktop shell.</span></div>"""
        """<div class="plugins-perm-row"><div class="plugins-grant-meta"><strong>Accessibility</strong><span>Required to inspect UI elements and dispatch consented actions.</span></div><div class="plugins-grant-actions"><span class="pill sm wait">Requires desktop app</span><button type="button" disabled>Open System Settings</button></div></div>"""
        """<div class="plugins-perm-row"><div class="plugins-grant-meta"><strong>Screen Recording</strong><span>Required to observe the screen for guide overlays and consented actions.</span></div><div class="plugins-grant-actions"><span class="pill sm wait">Requires desktop app</span><button type="button" disabled>Open System Settings</button></div></div></section>"""
        """<section class="plugins-detail-card" aria-label="Safety and interrupts"><h2>Safety &amp; interrupts</h2><div class="setting-list">"""
        """<div class="setting-line"><b>Auto-pause on pointer movement</b><small>Immediately pause automated actions when you move the pointer.</small>""" + pg_toggle(True, "Auto-pause on pointer movement") + """</div>"""
        """<div class="setting-line"><b>Double-Esc panic abort</b><small>Press Escape twice to abort any active Computer Use sequence.</small>""" + pg_toggle(True, "Double-Esc panic abort") + """</div></div></section>"""
        """<section class="plugins-detail-card" aria-label="Per-app consent"><div class="plugins-card-head"><h2>Per-app consent</h2><span class="plugins-section-count">0 rules</span></div><div class="plugins-empty"><strong>No app rules configured</strong><span>Add an app rule below. Password managers and keychains are always blocked.</span></div>"""
        """<p class="provider-sub">Allow once / Always allow / Deny; protected password, keychain and authentication apps stay blocked; consent history is recorded separately.</p></section>"""
    )
    plugin_page("plugins-computer-use", "Plugins · Computer Use",
        """Round-23 Pass 632: Computer Use detail (Beta; Off by default) — title/badge/description, Enable Computer Use Off; decoupling banner “Computer Use is Off by default and strictly decoupled from Streaming Voice — turning Computer Use off never disables voice capture.”; Operating mode Off / Guide only (Annotate) / Controlled; System permissions Accessibility + Screen Recording (Requires desktop app, Check permissions, Open System Settings); Safety & interrupts Auto-pause on pointer movement + Double-Esc panic abort; Per-app consent empty “No app rules configured”/“Add an app rule below. Password managers and keychains are always blocked.”; allow once/always allow/deny. Source-derived from origin/main 1b19e8e4c (ComputerUsePage.tsx). Light/Dark/Dim; capture pending.""",
        p632_panel("Computer Use", "Beta", "Screen observation, click-through guidance overlays, and consented desktop actions.", comp_body, badge_tone="warn", enabled=False, toggle_label="Enable Computer Use"))

    mcp_body = (
        """<section class="plugins-detail-card" aria-label="Configured MCP servers"><div class="plugins-card-head"><h2>Configured MCP servers</h2></div>"""
        """<div class="plugins-grant-row"><div class="plugins-grant-meta"><div class="plugin-card-title-row"><strong>GitHub</strong>""" + pg_badge("MCP") + """</div><span>External MCP server configured in Claude.</span></div><div class="plugins-grant-actions">""" + pg_toggle(True, "Enable GitHub") + """</div></div>"""
        """<div class="plugins-grant-row"><div class="plugins-grant-meta"><div class="plugin-card-title-row"><strong>postgres-dev</strong>""" + pg_badge("MCP") + """</div><span>External MCP server configured in Codex.</span></div><div class="plugins-grant-actions">""" + pg_toggle(False, "Enable postgres-dev") + """</div></div>"""
        """<div class="plugins-empty"><strong>No MCP servers found</strong><span>Configure an MCP server in Claude Code or Codex to manage it here.</span></div></section>"""
        """<section class="plugins-detail-card" aria-label="Claude Code MCP and tools"><div class="plugins-card-head"><h2>Claude Code tools &amp; MCP inspection</h2><button type="button">Refresh</button></div>"""
        """<p class="provider-sub">Tools and MCP inspection are read per engine; Refresh re-reads the engine tools without changing configuration. A failed read reads “Couldn’t inspect Claude Code tools” with its reason.</p>"""
        """<p class="provider-sub">Codex tools &amp; MCP inspection uses the same card; a server configured in one engine is never assumed in another.</p></section>"""
    )
    plugin_page("plugins-mcp", "Plugins · MCP Servers",
        """Round-23 Pass 632: MCP Servers detail — title MCP Servers, badge MCP, description “Configured Model Context Protocol servers and per-engine tool inspections.”; Configured MCP servers rows GitHub (MCP, On) and postgres-dev (MCP, Off) with Enable toggles; empty “No MCP servers found” / “Configure an MCP server in Claude Code or Codex to manage it here.”; per-engine inspection card “Claude Code tools & MCP inspection” with Refresh, read-only tools, failure copy “Couldn’t inspect Claude Code tools”; no add server form (configured in Claude Code/Codex). Source-derived from InstalledPluginPages.tsx. Light/Dark/Dim; capture pending.""",
        p632_panel("MCP Servers", "MCP", "Configured Model Context Protocol servers and per-engine tool inspections.", mcp_body))

    conn_body = (
        """<p class="provider-sub">Connectors are managed per provider and account. Open <b>Settings → Providers</b> to connect a tracker or provider; nothing is added from this page.</p>"""
        """<section class="plugins-detail-card" aria-label="Installed connectors"><div class="plugins-card-head"><h2>Installed connectors</h2></div>"""
        """<div class="plugins-grant-row"><div class="plugins-grant-meta"><div class="plugin-card-title-row"><strong>Linear</strong>""" + pg_badge("Connector") + """</div><span>Linear issue tracker connector.</span></div><div class="plugins-grant-actions">""" + pg_toggle(True, "Enable Linear") + """</div></div>"""
        """<div class="plugins-grant-row"><div class="plugins-grant-meta"><div class="plugin-card-title-row"><strong>OpenBot AG-UI</strong>""" + pg_badge("Connector") + """</div><span>OpenBot AG-UI protocol connector.</span></div><div class="plugins-grant-actions">""" + pg_toggle(True, "Enable OpenBot AG-UI") + """</div></div>"""
        """<div class="plugins-empty"><strong>No connectors installed</strong><span>Connect a tracker or provider under Settings → Providers.</span></div></section>"""
        """<section class="plugins-detail-card" aria-label="Host and account status"><h2>Host &amp; account status</h2><p class="provider-sub">Host and account status shows the recorded connection per connector; a connector that cannot be read stays Unavailable rather than being shown as connected.</p></section>"""
    )
    plugin_page("plugins-connectors", "Plugins · Connectors",
        """Round-23 Pass 632: Connectors detail — title Connectors, badge Connector, description “External issue tracker, protocol, and provider-backed connectors.”; Settings → Providers pointer; Installed connectors rows Linear + OpenBot AG-UI with Enable toggles; empty “No connectors installed” / “Connect a tracker or provider under Settings → Providers.”; Host & account status card (unreadable stays Unavailable). Source-derived from InstalledPluginPages.tsx. Light/Dark/Dim; capture pending.""",
        p632_panel("Connectors", "Connector", "External issue tracker, protocol, and provider-backed connectors.", conn_body))

    prov_body = (
        """<p class="provider-sub">Provider plugins are loaded from Antigravity or Claude plugin directories; Orbyn lists and enables what those providers report and never copies plugin code into the workspace.</p>"""
        """<section class="plugins-detail-card" aria-label="Installed provider plugins"><div class="plugins-card-head"><h2>Installed provider plugins</h2></div>"""
        """<div class="plugins-grant-row"><div class="plugins-grant-meta"><div class="plugin-card-title-row"><strong>orbyn-skills</strong>""" + pg_badge("Antigravity") + """</div><span>Antigravity plugin orbyn-skills.</span></div><div class="plugins-grant-actions">""" + pg_toggle(True, "Enable orbyn-skills") + """</div></div>"""
        """<div class="plugins-grant-row"><div class="plugins-grant-meta"><div class="plugin-card-title-row"><strong>vercel-plugin</strong>""" + pg_badge("Claude") + """</div><span>Claude plugin vercel-plugin.</span></div><div class="plugins-grant-actions">""" + pg_toggle(True, "Enable vercel-plugin") + """</div></div>"""
        """<div class="plugins-empty"><strong>No provider plugins detected</strong><span>Provider plugins from Antigravity or Claude appear here when installed.</span></div></section>"""
    )
    plugin_page("plugins-provider-plugins", "Plugins · Provider Plugins",
        """Round-23 Pass 632: Provider Plugins detail — title Provider Plugins, badge Installed, description “Antigravity and Claude plugin bundles installed in your workspace.”; rows orbyn-skills (Antigravity) and vercel-plugin (Claude) with Enable toggles; empty “No provider plugins detected” / “Provider plugins from Antigravity or Claude appear here when installed.”; no copy/install action. Source-derived from InstalledPluginPages.tsx. Light/Dark/Dim; capture pending.""",
        p632_panel("Provider Plugins", "Installed", "Antigravity and Claude plugin bundles installed in your workspace.", prov_body))

    browser_body = (
        """<section class="plugins-detail-card" aria-label="Browser control status"><div class="plugins-card-head"><h2>Browser &amp; CDP status</h2><button type="button">Refresh</button></div>"""
        """<div class="plugins-kv-grid"><div class="plugins-kv-item"><span>Browser automation</span><strong>Available</strong></div><div class="plugins-kv-item"><span>Browser path</span><strong class="mono">/Applications/Google Chrome.app</strong></div></div>"""
        """<p class="provider-sub">A failed status read shows “Could not check browser control status” with its reason; no status is guessed from the plugin toggle.</p></section>"""
        """<section class="plugins-detail-card" aria-label="Browser profiles"><div class="plugins-card-head"><h2>Browser profiles</h2></div>"""
        """<div class="bp-head"><span class="set-grp">Profiles</span><button type="button">+ New profile</button></div>"""
        """<div class="set-tbl bp-table" role="table" aria-label="Browser profiles"><div role="row" class="set-tr h bp-row"><span role="columnheader">Profile</span><span role="columnheader">Status</span><span role="columnheader" aria-label="Actions"></span></div>"""
        """<div role="row" class="set-tr bp-row"><span role="cell"><b>Work</b></span><span role="cell"><span class="pill sm wait">Open in a tab</span></span><span role="cell" class="bp-acts"><button type="button">Rename…</button><button type="button">Clear…</button><button type="button">Delete…</button></span></div>"""
        """<div role="row" class="set-tr bp-row"><span role="cell"><b>Personal sign-ins</b></span><span role="cell"><span class="t3">Not open</span></span><span role="cell" class="bp-acts"><button type="button">Rename…</button><button type="button">Clear…</button><button type="button">Delete…</button></span></div>"""
        """<div role="row" class="set-tr bp-row"><span role="cell"><b>Work — client portal sign-in with a very long profile name</b></span><span role="cell"><span class="t3">Not open</span></span><span role="cell" class="bp-acts"><button type="button">Rename…</button><button type="button">Clear…</button><button type="button">Delete…</button></span></div></div>"""
        """<p class="provider-sub"><b>Empty default:</b> No profiles yet + New profile. <b>Read error:</b> Couldn’t read the browser profiles. {reason} + Try again. <b>Seeded:</b> 3 rows (Work, Personal sign-ins, long name); Rename…/Clear…/Delete… open confirm dialogs; profiles are separate from the shared browser sign-in.</p></section>"""
    )
    plugin_page("plugins-browser", "Plugins · Browser & Page Checks",
        """Round-23 Pass 632: Browser & Page Checks detail — title/badge/description “Governed browser profiles, CDP inspection, and page checks.”; Browser & CDP status (Browser automation / Browser path; Refresh; failed read “Could not check browser control status”); Browser profiles with New profile, seeded 3 rows Work (Open in a tab), Personal sign-ins (Not open), long-name profile (Not open), Rename…/Clear…/Delete…; QA-verified empty default “No profiles yet” + New profile; read error “Couldn’t read the browser profiles. {reason}” + Try again. Source-derived from BuiltinPluginPages.tsx/BrowserProfilesPanel.tsx + QA fix #3523. Light/Dark/Dim + narrow; capture pending.""",
        p632_panel("Browser & Page Checks", "Built-in", "Governed browser profiles, CDP inspection, and page checks.", browser_body))
    plugin_page("plugins-browser-narrow", "Plugins · Browser & Page Checks · narrow",
        """Narrow 420 px Browser & Page Checks: New profile + profiles stack as cards (Work Open in a tab; Personal sign-ins Not open; long name Not open); Rename…/Clear…/Delete… stay reachable; empty default No profiles yet + New profile; no sideways scroll. Source-derived; capture pending.""",
        p632_panel("Browser & Page Checks", "Built-in", "Governed browser profiles, CDP inspection, and page checks.", browser_body), narrow=True)

    settings_dest = (
        """<header class="plugins-header"><div class="plugins-title-block"><h1>Settings</h1><p class="plugins-subtitle">Connections &amp; access → Plugins is a destination, not a second settings page. Rows that configure a plugin open its Plugins detail page.</p></div></header>"""
        """<div class="plugins-detail-card"><div class="plugins-card-head"><h2>Settings destination · Plugins</h2>""" + pg_badge("Destination") + """</div>"""
        """<p class="provider-sub">Plugins in Settings opens the Plugins hub (Manage built-in capabilities, experimental beta features, and installed extensions.). Settings does not duplicate plugin toggles; each row links to the owning plugin page.</p>"""
        """<div class="plugins-kv-grid"><div class="plugins-kv-item"><span>Plugins</span><strong>Opens Plugins hub</strong></div><div class="plugins-kv-item"><span>Browser</span><strong>Open in Plugins · Browser &amp; Page Checks</strong></div><div class="plugins-kv-item"><span>Snap Shot (General)</span><strong>Configure in Plugins</strong></div><div class="plugins-kv-item"><span>Semantic Code (Maintenance)</span><strong>Open in Plugins</strong></div><div class="plugins-kv-item"><span>Tools and connectors</span><strong>Open in Plugins · MCP servers</strong></div><div class="plugins-kv-item"><span>Provider Settings</span><strong>Opens Settings → Providers</strong></div></div></div>"""
        """<div class="callout"><b>What each Settings row says</b><ul class="key-list"><li><span><b>General · Snap Shot:</b> Instant screen &amp; window capture. Configured in Plugins. → Configure in Plugins.</span></li><li><span><b>Settings · Browser:</b> Browser profiles live in Plugins → Browser &amp; Page Checks; the Settings row opens them there (Open in Plugins).</span></li><li><span><b>Maintenance · Semantic Code:</b> Open in Plugins → Semantic Code (sem).</span></li><li><span><b>Tools and connectors:</b> Open in Plugins → MCP Servers; provider connection settings stay in Providers.</span></li><li><span><b>Plugins destination keywords:</b> voice, computer use, snap shot, mcp, connectors, beta.</span></li></ul></div>"""
    )
    plugin_page("plugins-settings", "Settings · Plugins destination",
        """Round-23 Pass 632: Settings destination — Settings → Connections & access → Plugins is a destination that opens the Plugins hub (not a duplicate settings page); Settings rows link to plugin detail pages: General · Snap Shot “Instant screen & window capture. Configured in Plugins.” → Configure in Plugins; Settings · Browser → Open in Plugins (Browser & Page Checks); Maintenance · Semantic Code → Open in Plugins; Tools and connectors → Open in Plugins (MCP Servers); Provider Settings → Settings → Providers; destination keywords voice/computer use/snap shot/mcp/connectors/beta. Source-derived from SettingsPage destinations + Settings rows. Light/Dark/Dim; capture pending.""",
        settings_dest)

    # R16 — direct attachment caps and declined/failed row chips
    att_cap_items = (
        ("Image cap", att_image("huge-image.png", "10 MiB + 1 byte", "Image", remove=True), "Images can be up to 10 MiB."),
        ("File cap", att_file("huge-file.bin", "50 MiB + 1 byte", "File", remove=True), "Files can be up to 50 MiB."),
        ("Count cap", att_strip(*[att_file("spec-%d.log" % i, "18 KB", "File", remove=True) for i in range(1, 4)]), "A direct message can carry up to 10 attachments."),
        ("Total cap", att_file("large-a.bin", "45 MB", "File", remove=True) + att_file("large-b.bin", "45 MB", "File", remove=True), "Attachments in one direct message can total up to 80 MiB."),
    )
    att_cap_cards = "".join(
        """<div class="cc-card"><div class="cc-card-head">""" + label + """</div>"""
        + """<div class="composer-box">""" + chips + """<div class="callout alert" role="alert"><p>""" + copy + """</p></div><div class="tools"><span class="grow"></span><button type="button" disabled>Send</button></div></div>"""
        + """<p class="provider-sub">Pre-enqueue refusal (capability caps 10 attachments · 10 MiB/image · 50 MiB/file · 80 MiB total): the draft and chips stay; nothing is queued or sent; remove or replace the attachment; the server remains the authority.</p></div>"""
        for label, chips, copy in att_cap_items)
    crew_page("crew-attachment-cap", "Direct composer · attachment caps",
        """Round-23 Pass 632: R16 direct-attachment caps (W2 contract; capability caps 10 attachments / 10 MiB image / 50 MiB file / 80 MiB total) — exact client-side pre-enqueue copy: Images can be up to 10 MiB.; Files can be up to 50 MiB.; A direct message can carry up to 10 attachments.; Attachments in one direct message can total up to 80 MiB. Shown above the field in an inline alert while the draft/chips stay; Send disabled for the refusal; nothing is queued or sent; server stays authority (422 attachment_limit). Source-derived from directAttachmentContract.ts + useDirectAttachments.ts; Light/Dark/Dim; capture pending.""",
        """<div class="callout"><b>Direct attachment caps</b><p>These are the exact W2/W9 pre-enqueue refusals. The server repeats them as 422 attachment_limit; the composer never truncates chips or text, and never sends an over-cap message.</p></div><div class="cc-cards">""" + att_cap_cards + """</div>""")
    crew_page("crew-attachment-declined", "Direct composer · declined row with attachments",
        """Round-23 Pass 632: R16 failed/declined queued row with metadata-only attachment chips — an edited/removed/failed direct message row keeps name · size · kind chips (image thumbnail or glyph; no thumbnails for failed rows? metadata only), never bytes; no Retry/Edit/Remove or prompt replay; the row reads Declined · Removed before it started. (or the recorded failure reason) and its attachments remain listed as “Attachments on this message”. A failed upload chip in the composer still shows name, service message, Retry and Remove (crew-direct-attachment-error); a failed/declined queue row never offers another send. Source-derived from DirectComposer.tsx/DirectMessageAttachments.tsx; Light/Dark/Dim; capture pending.""",
        """<div class="task-detail"><div class="task-meta"><h3>Declined direct message · U2 · Builder</h3><span class="pill sm">Declined</span><span class="chip">removed before it started</span></div>"""
        + """<div class="crew-delivery" role="list" aria-label="Delivery status"><div class="crew-delivery-row" data-status="declined" role="listitem"><span class="pill sm">Declined</span><span class="crew-delivery-text">Declined · Removed before it started.</span>"""
        + att_strip(att_image("keyboard-spec.png", "240 KB", "Image", remove=False, meta_only=True), att_file("focus-trace.log", "18 KB", "File", remove=False, meta_only=True))
        + """<small>Attachments on this message · metadata only</small></div></div>"""
        + """<div class="callout"><b>Failed / declined row rules</b><ul class="key-list"><li><span>Attachments stay metadata-only (name · size · kind) on queued, edited, removed, failed and declined rows; no bytes, preview URL or body are replayed.</span></li><li><span>No Retry, Edit or Remove on a declined row; the message is not sent again. A failed composer upload is separate: name, service message, Retry and Remove (crew-direct-attachment-error).</span></li><li><span>A failed/dead start records the service message; the prompt is never silently requeued and no attachments are sent later.</span></li></ul></div>""")

    # S10 — measured_zero
    prog_zero = (
        """<div class="crew-sp-detail-card" data-session-progress="present" data-session-stats-state="measured_zero" data-execution-policy="finite" role="note" aria-label="Details for Builder">"""
        + """<div class="task-meta"><h3>U2 · Builder</h3><span class="pill sm wait">Not started</span><span class="chip">attempt 1</span><span class="chip">Finite · 20 turns</span></div>"""
        + """<p class="worker-policy"><b>Policy:</b> Finite · 20 turns</p>"""
        + """<p><b>Current step:</b> Unknown <span class="chip">not reported</span> · <b>Last activity:</b> Unknown</p>"""
        + """<p><b>Last durable progress:</b> Unknown</p><p class="provider-sub">No durable progress was recorded for this attempt; nothing is inferred.</p>"""
        + """<p class="worker-readings"><b>Context Unknown</b> · <b>Cumulative usage Unknown</b><small>No context occupancy or cumulative usage was reported for this attempt; measured_zero covers Completed steps only, never Context or Cumulative usage.</small></p>"""
        + """<div class="task-grid" aria-label="Worker statistics" data-session-stats-state="measured_zero"><div><small>Completed steps</small><b>0</b><small>measured zero for Completed steps</small></div><div><small>Cache hit</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Tokens/sec</small><b>Unknown</b><small>not reported for this attempt</small></div><div><small>Effective model</small><b>Unknown</b><small>not reported</small></div><div><small>Effort</small><b>Unknown</b><small>not reported</small></div></div>"""
        + """<p class="provider-sub">measured_zero: a recorded zero session — Completed steps shows a real 0 (strip: Session 0 tokens · not started); usage is Unknown, so Cache hit, Tokens/sec, Effective model and Effort stay Unknown (never 0/0%/0 tok/s). Usage-session copy: No call has run in this session yet: a measured zero, not missing data. Session stats block and worker grid both carry data-session-stats-state=measured_zero. Source-derived from sessionProgress.ts/sessionStatsRows + SessionPanel.tsx; Light/Dark/Dim; capture pending.</p></div>"""
    )
    crew_page("crew-session-progress-zero", "Session progress · measured zero",
        """Round-23 Pass 632: S10 measured_zero (Completed steps 0 + usage Unknown) — recorded zero session: worker detail Last durable progress: Unknown + No durable progress was recorded for this attempt; nothing is inferred.; Completed steps 0 (the only measured zero); Cache hit, Tokens/sec, Effective model and Effort Unknown with not reported for this attempt / not reported; session stats state measured_zero; strip reading Session 0 tokens · not started; never 0 for the other bars. data-session-stats-state=measured_zero. Source-derived from main 1b19e8e4c (sessionStatsRows: zero only for counts; ContextUsageStrip measured_zero); Light/Dark/Dim; capture pending. Pass 642 adds Policy Finite · 20 turns, Current step Unknown, Context Unknown and Cumulative usage Unknown; only Completed steps is a measured zero.""",
        """<div class="callout"><b>measured_zero is not an all-zero row</b><p>A recorded zero session shows Completed steps 0; usage was not reported, so Cache hit, Tokens/sec, Effective model and Effort read Unknown. The session strip says Session 0 tokens · not started. An absent/unknown row (crew-session-progress-absent) still shows Unknown for all five bars.</p></div>"""
        + """<div class="cc-cards">""" + prog_zero + """</div>""")

    # K8 — scope-hint context row (raw-event Explain enrichment)
    scope_rows = (
        """<div class="ctx-row" data-scope-hint="instruction"><div><div class="ctx-name"><b>src/AGENTS.md</b><span class="ctx-digest">sha256:3f9a…c2d1</span></div><small>Workspace instructions · src · scope hint · 420 bytes · included by Orbyn</small><small>Resolved from the trusted checkout. Available does not mean the worker read it; a file read does not prove inclusion.</small></div><div class="ctx-evidence"><span class="tag reported">Included by Orbyn</span></div></div>"""
        + """<div class="ctx-row" data-scope-hint="instruction"><div><div class="ctx-name"><b>AGENTS.md</b><span class="ctx-digest">sha256:9b2e…7a04</span></div><small>Workspace instructions · root · 1,280 bytes · included by Orbyn</small><small>The root file is always discovered; a scope hint adds its scope without replacing the root.</small></div><div class="ctx-evidence"><span class="tag reported">Included by Orbyn</span></div></div>"""
    )
    crew_page("crew-context-scope-hints", "Explain · Context scope hints",
        """Round-23 Pass 632: **K8 scope hint — existing instruction row (no separate row/copy)** — W4/QA: K8-a adds raw metadata instructions.scope_hints:["src"] (Rust-only); there is no separate scope-hint row or copy; the existing Explain instruction row reads path src/AGENTS.md, scope src, evidence included_by_orbyn, origin “Workspace instructions · src”, and Explain already renders it (raw-event enrichment for the matching attempt; root always scanned). This frame shows that existing instruction row and its honest limits, not a new scope-hints row type; instructions.read is also Rust-only. Source-derived from W4/QA round-22 notes: full relative path src/AGENTS.md, origin Workspace instructions · src (scope hint), digest, bytes, Included by Orbyn, and the honest delivery detail. The session record carries the display name only; a different attempt is never merged; no instruction body or prompt text is shown; a file read does not prove inclusion. Scope hints come from prior changed paths on a later attempt (first attempt root only); explicit paths follow discover scope semantics. No new session/injection row is claimed (W4: no context.injection/SessionContextSource row; raw event only). Source-derived from contextEvidence.ts/ContextEvidenceView.tsx + round22-k8-instructions-read.md; Light/Dark/Dim; capture pending.""",
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Context · scope hints · Read-only</small></div>"""
        + explain_tabs("Context")
        + """<div class="crew-explain-body"><div class="crew-explain-strip"><span>Attempt <b>2</b></span><span>Engine <b>Codex</b></span><span>Assembled <b>10:14</b></span><span>Sources <b>4</b></span><span>Context <b>Sent</b></span><span>Provider confirmation <b>Unknown</b></span></div>"""
        + """<div class="crew-explain-card" data-status="ok" aria-label="Instruction discovery"><b>Instruction discovery complete</b><small>Root and scoped instruction files resolved from the trusted checkout; raw event detail is merged only when the attempt matches.</small></div>"""
        + scope_rows
        + """<div class="callout"><b>Scope hints are raw metadata on the existing instruction row</b><ul class="key-list"><li><span>K8-a adds instructions.scope_hints:["src"] to the run context; there is no separate scope-hint row or copy. Explain renders the existing instruction row: src/AGENTS.md · origin Workspace instructions · src · scope src · evidence included_by_orbyn.</span></li><li><span>Scope hints come from prior changed paths; the first attempt gives root only, a later attempt may add e.g. src. Explicit instructions.read paths follow the same discover scope semantics; root is always scanned.</span></li><li><span>The session record carries the display name only; raw event detail is merged only for the matching attempt, never a different one. No instruction body or prompt text is reconstructed; a file read does not prove inclusion; no separate scope-hints row is claimed.</span></li></ul></div></div></div>""")


    # ---------------------------------------------------------------- Pass 632 Round-23: W4 Chief skill-inventory context row (design-ahead; branch not landed)
    sk_chief = (
        """<div class="task-detail" data-chief-skill-inventory="context"><div class="task-meta"><h3>Chief of Staff · nested context</h3><span class="pill sm wait">Design-ahead</span><span class="chip">W4 branch not landed</span></div>"""
        + """<p><b>Skill library changed · +1 ~3 −0</b> <span class="chip">Identities only</span></p>"""
        + """<p class="provider-sub">New attempts use the current inventory; running attempts keep their pinned revision. The inventory scan was incomplete, so an absent skill may be missing rather than removed.</p>"""
        + """<p class="provider-sub">Skill library changed since this thread last ran. New attempts use the current inventory; running attempts keep their pinned revision. This is recorded metadata, not instructions or permissions; no skill body, description or path is included.</p>"""
        + """<div class="ctx-row"><div><div class="ctx-name"><b>Added · library:release-checklist</b></div><small>origen:library</small></div><div class="ctx-evidence"><span class="tag reported">Identities only</span></div></div>"""
        + """<div class="ctx-row"><div><div class="ctx-name"><b>Changed · library:invoice-export, device:csv-audit</b></div><small>origen:library, device</small></div><div class="ctx-evidence"><span class="tag reported">Identities only</span></div></div>"""
        + """<div class="ctx-row"><div><div class="ctx-name"><b>1 omitted</b></div><small>More identities changed than are listed.</small></div><div class="ctx-evidence"><span class="tag unknown">Omitted</span></div></div>"""
        + """<div class="ctx-row"><div><div class="ctx-name"><b>Skill library changed</b><span class="ctx-digest">sha256:9c1e…f4b2</span></div><small>kind skill_inventory · origin Skill inventory · evidence Included by Orbyn · context.injection.sources[] raw row</small><small>Included by Orbyn; delivery does not prove the model used it; no skill body included. Raw-row fallback shows name/origin/note unless W11 adds a dedicated branch.</small></div><div class="ctx-evidence"><span class="tag reported">Included by Orbyn</span></div></div>"""
        + """<p class="provider-sub">Model-facing: &lt;skill_inventory_change trust="data" at="…" inventory_complete="false" added="1" changed="3" removed="0" added_omitted="0" changed_omitted="1" removed_omitted="0"&gt; appended once to the next ordinary Chief/person run context after base/instruction context; Added/Changed/Removed lines show at most 4 identities each (≤80 bytes), block ≤2,400 bytes; not a Session-panel row; Phase 1 skill.inventory row unchanged. Recorded metadata only: no skill body, description or path is included; a library change is not a command, approval or instruction; a bare /compact does not consume; same latest inventory seq → omitted on later runs; a newer skill.inventory event shows again. W4: backend-only, no W4 UI/web/frame/capture; no new frame ids; this is design-ahead — coordinate W11/lead before adding an Explain branch; exact wire/copy aligned with W4 message.</p></div>"""
    )
    crew_page("crew-skill-inventory-chief", "Chief context · skill library changed",
        """Round-23 Pass 632 design-ahead for W4 K5-a Phase 2 (backend-only; no W4 UI/web/frame/capture; no new frame ids from W4; hash/PR to follow): model-facing &lt;skill_inventory_change trust="data" …&gt; block appended once to the next ordinary Chief/person run context; Explain/Context gains a new context.injection.sources[] row kind skill_inventory with name Skill library changed, origin Skill inventory, version digest, bytes, count, evidence included_by_orbyn, included true, note verbatim; raw-row fallback shows name/origin/note unless W11 adds a dedicated branch; raw event skill.inventory.shown one-time; Phase 1 skill.inventory row unchanged; no Session-panel row. Visible copy: Skill library changed · +N ~N −N; New attempts use the current inventory; running attempts keep their pinned revision.; The inventory scan was incomplete, so an absent skill may be missing rather than removed.; Included by Orbyn; delivery does not prove the model used it; no skill body included.; Added (8; showing 4) etc.; max 4 identities/group ≤80 bytes; block ≤2,400 bytes. This frame is design-ahead; coordinate W11/lead before adding an Explain branch; align on W4 hash/captures. Light/Dark/Dim; capture pending.""",
        sk_chief)

    # ---------------------------------------------------------------- Pass 633 Round-24: plugin detail pages (Snap Shot, sem, Code Mode, Devices, Labs), not-found and detail loading/error
    def p633_table(label, headers, rows, cols):
        out = ['<div class="plug-tbl" role="table" aria-label="' + label + '">']
        out.append('<div class="plug-tr h" role="row" style="grid-template-columns:' + cols + '">' + ''.join('<span role="columnheader">' + h + '</span>' for h in headers) + '</div>')
        for row in rows:
            cells = ''.join('<span role="cell" data-label="' + headers[i] + '">' + cell + '</span>' for i, cell in enumerate(row))
            out.append('<div class="plug-tr" role="row" style="grid-template-columns:' + cols + '">' + cells + '</div>')
        out.append('</div>')
        return ''.join(out)

    def p633_setting(title, desc, control):
        return '<div class="setting-line"><div><b>' + title + '</b><small>' + desc + '</small></div><div class="plug-actions">' + control + '</div></div>'

    snap_body = (
        """<div class="plugins-banner" role="status"><span>Snap Shot desktop capture requires the Orbyn desktop app. Open this page in the desktop app to configure global shortcuts and OS permissions.</span></div>"""
        + """<section class="plugins-detail-card" aria-label="Snap Shot settings"><div class="plugins-card-head"><h2>Snap Shot</h2></div><div class="setting-list">"""
        + p633_setting("Snap Shot", "Capture the window in front of Orbyn and add it to a draft. You send it yourself.", pg_toggle(True, "Snap Shot"))
        + p633_setting("Shortcut", "Press it in any app to capture. At least one modifier key.", """<span class="plug-keys"><kbd>⌘</kbd><kbd>⇧</kbd><kbd>9</kbd></span> <button type="button">Change</button>""")
        + p633_setting("Include accessibility text", "Also read the window's text and attach it. Off by default: it sends what is in another app's window. Needs Accessibility.", pg_toggle(True, "Include accessibility text"))
        + p633_setting("Sound", "Played when a window is captured.", """<button type="button">Soft pop ▾</button> <span class="pg-toggle" role="switch" aria-checked="true" aria-label="Play a sound"><span class="pg-knob" aria-hidden="true"></span></span> <small>Play a sound</small>""")
        + p633_setting("Flash", "Flash the screen once when a window is captured.", pg_toggle(True, "Flash"))
        + p633_setting("Animations", "Animate the capture into the draft. Off when Reduce motion is on.", pg_toggle(True, "Animations"))
        + p633_setting("Apps to skip", "Orbyn and password managers are skipped. Add other apps here.", """<span class="t3">None added</span> <button type="button">Edit list…</button>""")
        + p633_setting("Set up", "Screen Recording is allowed. Check the shortcut and try a capture.", """<button type="button">Set up Snap Shot…</button>""")
        + """</div></section>"""
        + """<div class="callout"><b>States and exact copy</b><ul class="key-list"><li><span><b>Off:</b> “Off. Orbyn registers no shortcut and asks macOS for nothing until you turn this on.” Enabling opens setup; no shortcut is registered before the click.</span></li><li><span><b>Shortcut conflict:</b> “Another app uses ⌘⇧9. Snap Shot cannot start from the keyboard until you choose another shortcut or that app lets go of it. The button in the composer still works.” + Try again / Change; recorder “Press the keys you want, with at least one modifier. Escape cancels.” + Cancel; recorder error “Press the keys you want, with at least one modifier. Escape cancels.”</span></li><li><span><b>Accessibility missing:</b> “Accessibility is not allowed for Orbyn, so no text is read. Captures still work without it. Turn Orbyn on under System Settings › Privacy & Security › Accessibility; Orbyn never grants it itself.” + Allow Accessibility; optional Waiting; sound options Soft pop / Shutter; apps-to-skip dialog “Snap Shot skips these apps. It says so and keeps nothing.”, built-in apps stay on the list, “No apps added.”, “App id, for example com.example.app”, Add, “N of 10 added. The built-in apps stay on the list.”</span></li><li><span><b>No desktop shell:</b> the banner above; no shortcut/permission rows are shown; the page never claims the capture works without the desktop app. Search/attach Snap Shot lives in the composer, not here.</span></li></ul></div>"""
    )
    plugin_page("plugins-snap-shot", "Plugins · Snap Shot",
        """Round-24 Pass 633 source-derived from app main 9a629160b (BuiltinPluginPages.tsx + SnapshotSettingsSection.tsx): Snap Shot detail — title Snap Shot, Built-in badge, description “Instant region & window screenshot capture into chat.”, On toggle; desktop banner “Snap Shot desktop capture requires the Orbyn desktop app. Open this page in the desktop app to configure global shortcuts and OS permissions.”; settings Snap Shot toggle (Capture the window in front of Orbyn and add it to a draft. You send it yourself.), Shortcut ⌘⇧9 + Change (press in any app; at least one modifier), Include accessibility text (macOS text attach; off by default; sends another app's window text; needs Accessibility), Sound Soft pop/Shutter + Play a sound, Flash, Animations (off when Reduce motion), Apps to skip + None added + Edit list…, Set up (Screen Recording allowed) + Set up Snap Shot…; states Off/shortcut conflict/Accessibility missing/exclusion dialog/desktop-required recorded. Light/Dark/Dim + narrow; capture pending.""",
        p632_panel("Snap Shot", "Built-in", "Instant region & window screenshot capture into chat.", snap_body, enabled=True, toggle_label="Enable Snap Shot"))
    plugin_page("plugins-snap-shot-narrow", "Plugins · Snap Shot · narrow",
        """Narrow 420 px Snap Shot: desktop banner, Snap Shot toggle, Shortcut keys + Change, accessibility, Sound, Flash, Animations, Apps to skip and Set up rows wrap without sideways scroll; keys and controls stay reachable; no stacked cards invented. Source-derived app main 9a629160b; capture pending.""",
        p632_panel("Snap Shot", "Built-in", "Instant region & window screenshot capture into chat.", snap_body, enabled=True, toggle_label="Enable Snap Shot"), narrow=True)

    sem_body = (
        """<div class="sem-status-card" id="plugins-sem-status" tabindex="-1" role="region" aria-label="Semantic VCS (sem) local status">"""
        + """<div class="sem-status-head"><div class="sem-status-title"><b>Semantic VCS (sem)</b><span class="sem-status-offline-pill">🔒 100% local · Offline</span></div><div class="sem-status-right"><span class="sem-status-ver">v0.30.1 · Bundled helper</span><button type="button" class="sem-status-verify">Verify</button></div></div>"""
        + """<p class="sem-status-sub">Bundled local-only entity diff, caller impact, and review certificates across 32 languages. Zero setup; never uploads code.</p>"""
        + """<div class="sem-status-meta"><span>Pinned v0.30.1 (e8c41a2)</span><span>32 languages · zero cloud client</span></div></div>"""
        + """<div class="callout"><b>States and exact copy</b><ul class="key-list"><li><span><b>Available (shown):</b> version “v0.30.1 · Bundled helper”, pill “100% local · Offline”, Verify; meta Pinned v0.30.1 (e8c41a2) + 32 languages · zero cloud client.</span></li><li><span><b>Unavailable:</b> badge “Not bundled in dev” (or “Unavailable”); reason “Semantic diff falls back cleanly to standard Git line diff until sem is bundled.”; pinned version still shown; Verify re-checks. Nothing uploads; fallback to standard Git line diff is honest.</span></li><li><span><b>Failed:</b> “Could not check local sem status” + Verify; no version claimed; 32 languages · zero cloud client still true. <b>Loading:</b> Verifying… + “Checking local sem helper…”.</span></li><li><span><b>Shared with Settings → Maintenance:</b> same panel (id/keyboard target; title Semantic VCS (sem)); no second copy deck; the plugin toggle does not change sem status or verification.</span></li></ul></div>"""
    )
    plugin_page("plugins-sem", "Plugins · Semantic Code (sem)",
        """Round-24 Pass 633 source-derived from app main 9a629160b (BuiltinPluginPages.tsx + SemStatusPanel.tsx + mock/sem.ts): Semantic Code (sem) detail — title Semantic Code (sem), Built-in, description “Structural code entity search, semantic diffs, and impact analysis.”; On toggle; Semantic VCS (sem) local status region (100% local · Offline; v0.30.1 · Bundled helper; Verify; Bundled local-only entity diff, caller impact, and review certificates across 32 languages. Zero setup; never uploads code.; Pinned v0.30.1 (e8c41a2); 32 languages · zero cloud client); unavailable Not bundled in dev + fallback reason; failed Could not check local sem status; loading Verifying…/Checking local sem helper…; same panel shared with Settings → Maintenance; nothing uploads. Light/Dark/Dim; capture pending.""",
        p632_panel("Semantic Code (sem)", "Built-in", "Structural code entity search, semantic diffs, and impact analysis.", sem_body, enabled=True, toggle_label="Enable Semantic Code (sem)"))

    cm_body = (
        """<div class="plugins-banner" role="status"><span>Programmatic tool calling lets capable engines run short sandboxed scripts across Orbyn tools. Per-engine switches appear when the service offers Code Mode (<code>ORBYN_CODE_MODE</code>).</span></div>"""
        + """<div class="callout"><b>Per-engine switch (Codex shown; Claude and others when offered)</b><p>One switch, off by default, per capable engine; writes only from a click (one click = one PUT); a read that has not answered writes nothing. OpenCode is not offered Code Mode in this list (its own engine host is excluded from capableEngines).</p></div>"""
        + """<section class="plugins-detail-card" aria-label="Codex Code Mode"><h2>Codex</h2><p class="set-grp">Code Mode</p><div class="setting-list">"""
        + p633_setting("Use Code Mode", "Lets this engine write one short script that calls many Orbyn tools. Every call in the script still asks as usual. Codex also has its own code mode. Both work, and neither needs the other.", pg_toggle(False, "Use Code Mode"))
        + """<div class="setting-line"><div><small>Off by default.</small></div></div></div></section>"""
        + """<div class="callout"><b>On state and allowlist</b><p>When on: “Listed to this engine: <code>orbyn_code_search</code>, <code>orbyn_code_describe</code> and <code>orbyn_code_run</code>. Approvals, rules and Autopilot work as for any other call.” Approvals for scripts still ask per call; code-mode approval/verification candidate kinds/labels are pending W2 K9 facts — not invented here.</p></div>"""
        + """<div class="callout"><b>States and exact copy</b><ul class="key-list"><li><span><b>Loading:</b> “Loading installed engines” (rows 2). <b>Error:</b> service error in a role=alert banner + Retry. <b>Empty:</b> “No installed engines support Code Mode” + “Install a supported engine under Settings → Providers to configure Code Mode.”</span></li><li><span><b>Read/write errors:</b> “Couldn't read this setting. {message}” (read; switch hidden until answered) or “{message} Try again.” (write); 404 on both routes means not offered → no group drawn; nothing is written until the service answered the read.</span></li><li><span><b>Setup rows are owned by Settings → Providers:</b> Code Mode detail only shows the per-engine switches and allowlist note; no sandbox editor or script runner here.</span></li></ul></div>"""
    )
    plugin_page("plugins-code-mode", "Plugins · Code Mode (PTC)",
        """Round-24 Pass 633 source-derived from app main 9a629160b (BuiltinPluginPages.tsx + CodeModeSetting.tsx): Code Mode (PTC) detail — title Code Mode (PTC), Built-in, description “Programmatic tool calling script execution sandbox.”; Off toggle; banner Programmatic tool calling lets capable engines run short sandboxed scripts across Orbyn tools... ORBYN_CODE_MODE; per-engine Codex Code Mode card: Use Code Mode Off + description (one short script calling many Orbyn tools; every call still asks; Codex also has its own code mode; both work, neither needs the other), Off by default.; on-state allowlist orbyn_code_search/orbyn_code_describe/orbyn_code_run + Approvals, rules and Autopilot work as for any other call; loading Loading installed engines; error banner + Retry; empty No installed engines support Code Mode + Install a supported engine under Settings → Providers to configure Code Mode.; OpenCode excluded; read/write error copy; K9 approval/verification candidate kinds pending W2 (not invented). Light/Dark/Dim; capture pending.""",
        p632_panel("Code Mode (PTC)", "Built-in", "Programmatic tool calling script execution sandbox.", cm_body, enabled=False, toggle_label="Enable Code Mode (PTC)"))

    devices_rows = [
        ("""<b>Xcode command line tools</b>""", """Required""", """<span class="pill sm good">Ready · v16.2</span>""", """Version 16.2 · found at /Library/Developer"""),
        ("""<b>iOS Simulator runtime</b>""", """Required""", """<span class="pill sm good">Ready · v18.2</span>""", """iOS 18.2 · 7.9 GB"""),
        ("""<b>agent-device</b>""", """Optional""", """<span class="pill sm wait">Missing</span>""", """Installs into Orbyn’s own folder"""),
    ]
    devices_body = (
        """<section class="plugins-detail-card" aria-label="Device toolchain status"><div class="plugins-card-head"><h2>Platform &amp; agent-device toolchain</h2><button type="button">Refresh</button></div>"""
        + p633_table("Device tools", ["Tool", "Role", "Status", "Details"], devices_rows, "1.4fr .7fr 1fr 1.6fr")
        + """<p class="provider-sub">Toolchain rows are the host’s reported state: Xcode command line tools and the iOS Simulator runtime are required and ready; agent-device is optional and missing until installed into Orbyn’s own folder. Nothing is installed or marked ready from this page.</p></section>"""
        + """<div class="callout"><b>States and exact copy</b><ul class="key-list"><li><span><b>Missing host (iOS example):</b> Xcode command line tools Missing / “Not found on this computer”; iOS Simulator runtime Missing / “Needs Xcode first”; agent-device Optional Missing / “Installs into Orbyn’s own folder”. Android host shows Platform tools (adb), Android Emulator and System image: Pixel 8, Android 15 instead, plus agent-device.</span></li><li><span><b>Loading:</b> “Checking device tools” (rows 3). <b>Error:</b> “Couldn’t check device tools” + Retry (compact). <b>Empty:</b> “No device tools reported” + “Check that the Orbyn service is running on a supported host.”</span></li><li><span><b>Refresh:</b> re-reads the toolchain only; a failed read never keeps stale rows as current and never invents Ready. agent-device installs into Orbyn’s own folder; a missing optional tool does not block required rows.</span></li></ul></div>"""
    )
    plugin_page("plugins-devices", "Plugins · Devices & Simulators",
        """Round-24 Pass 633 source-derived from app main 9a629160b (BuiltinPluginPages.tsx DevicesPluginPage + mock/devices.ts iosTools): Devices & Simulators detail — title Devices & Simulators, Built-in, description “iOS Simulator and Android emulator automation and previews.”; On toggle; Platform & agent-device toolchain + Refresh; table role=table aria-label Device tools: Tool/Role/Status/Details — Xcode command line tools (Required, Ready · v16.2, Version 16.2 · found at /Library/Developer), iOS Simulator runtime (Required, Ready · v18.2, iOS 18.2 · 7.9 GB), agent-device (Optional, Missing, Installs into Orbyn’s own folder); missing-host Android variant; loading Checking device tools; error Couldn’t check device tools + Retry; empty No device tools reported + Check that the Orbyn service is running on a supported host.; Refresh re-reads only. Light/Dark/Dim + narrow; capture pending.""",
        p632_panel("Devices & Simulators", "Built-in", "iOS Simulator and Android emulator automation and previews.", devices_body, enabled=True, toggle_label="Enable Devices & Simulators"))
    plugin_page("plugins-devices-narrow", "Plugins · Devices & Simulators · narrow",
        """Narrow 420 px Devices & Simulators: toolchain rows stack (Tool, Role, Status, Details) with labels, status pills wrap, Refresh stays reachable, no sideways scroll; no cards invented; missing/error/empty states recorded. Source-derived app main 9a629160b; capture pending.""",
        p632_panel("Devices & Simulators", "Built-in", "iOS Simulator and Android emulator automation and previews.", devices_body, enabled=True, toggle_label="Enable Devices & Simulators"), narrow=True)

    labs_body = (
        """<section class="plugins-detail-card" aria-label="Experimental options"><div class="plugins-card-head"><h2>Experimental options</h2></div><div class="setting-list">"""
        + p633_setting("Context window indicator", "Shows how full the context is, as a circle in the composer.", pg_toggle(False, "Context window indicator"))
        + """</div></section>"""
        + """<div class="callout"><b>Opt-in beta only</b><ul class="key-list"><li><span>Labs is Beta and Off by default; the only option is Context window indicator, Off by default. Enabling it shows the composer’s context circle; it does not change context limits, compaction, usage totals or provider settings.</span></li><li><span>The toggle writes the UI preference only (contextMeter); no model call, no provider change, no telemetry. Turning the plugin Off leaves the preference stored but the indicator hides.</span></li><li><span>No other Labs experiments are claimed in this workspace; the page never invents preview workflows beyond the option the service/UI actually offers.</span></li></ul></div>"""
    )
    plugin_page("plugins-labs", "Plugins · Labs",
        """Round-24 Pass 633 source-derived from app main 9a629160b (BuiltinPluginPages.tsx LabsPluginPage): Labs detail — title Labs, Beta, description “Experimental opt-in capabilities and preview workflows.”; Off by default; Experimental options card with Context window indicator switch Off + description “Shows how full the context is, as a circle in the composer.”; writes UI preference only; no context limits/compaction/usage/provider changes; no invented experiments. Light/Dark/Dim; capture pending.""",
        p632_panel("Labs", "Beta", "Experimental opt-in capabilities and preview workflows.", labs_body, badge_tone="warn", enabled=False, toggle_label="Enable Labs"))

    plugin_page("plugins-not-found", "Plugins · Plugin not found",
        """Round-24 Pass 633 source-derived from app main 9a629160b (PluginDetailRouter.tsx): unknown plugin route — role=status empty state; h1 “Plugin not found”; “No plugin with ID “keyboard_shortcuts” is registered in this workspace.”; Back to Plugins; no toggle, no detail cards, no invented plugin; known ids route to their pages; alias routes (streaming_voice, computer_use, snap_shot, browser, sem, code_mode, devices, labs, mcp, connectors, provider_plugins) resolve; mcp:/connector:/antigravity:/claude: prefixes fall back to their list pages; an overview read error with an unknown id still shows not-found; while the overview is loading, Loading plugins shows instead of a premature not-found. Light/Dark/Dim; capture pending.""",
        """<div class="plugins-empty" role="status"><h1 class="plugins-title plug-notfound-title" tabindex="-1">Plugin not found</h1><span>No plugin with ID “keyboard_shortcuts” is registered in this workspace.</span><a class="btn" href="#plugins-hub">Back to Plugins</a></div>"""
        + """<div class="callout"><b>What resolves instead</b><ul class="key-list"><li><span>Known aliases: streaming_voice, computer_use, snap_shot, browser, sem, code_mode, devices, labs, mcp, connectors, provider_plugins.</span></li><li><span>Source prefixes: mcp:&lt;id&gt;, connector:&lt;id&gt;, antigravity:&lt;id&gt;, claude:&lt;id&gt; open their list pages rather than not-found.</span></li><li><span>Unknown id only: Plugin not found + the exact ID in curly quotes + Back to Plugins; no toggle or card is rendered. A failed overview read with an unknown id still reads not-found; during the initial load the page waits (Loading plugins), it does not flash not-found.</span></li></ul></div>""")

    plugin_page("plugins-detail-loading", "Plugins · detail loading",
        """Round-24 Pass 633 source-derived from app main 9a629160b (PluginsPage.tsx): plugin detail route while the initial overview is still loading — the page renders only “Loading plugins” with 4 placeholder rows; no breadcrumb, title, badge, toggle, detail card or not-found claim until the overview read answers; route #/plugins/computer_use (or any known/unknown id) carries the Plugins sidebar selection; a failed read then resolves to the detail/fallback or not-found state. Light/Dark/Dim; capture pending.""",
        """<div class="plugins-empty" role="status" aria-label="Loading plugins"><strong>Loading plugins</strong><span>Reading plugin overview before opening this detail page…</span><div class="cc-cards" aria-hidden="true">""" + "".join("""<div class="cc-card"><div class="cc-card-head">▣ &nbsp;</div><div class="plugins-banner">Loading…</div></div>""" for _ in range(4)) + """</div></div>""")

    detail_err_body = (
        """<div class="plugins-banner plugins-banner-err" role="alert" data-plugins-error="detail"><span>Couldn't load plugins. The plugin service did not answer.</span><button type="button">Retry</button></div>"""
        + """<div class="plugins-banner" role="status"><span>Snap Shot desktop capture requires the Orbyn desktop app. Open this page in the desktop app to configure global shortcuts and OS permissions.</span></div>"""
        + """<div class="callout"><b>Fallback detail while the overview read failed</b><ul class="key-list"><li><span>Known id (Snap Shot shown): the page still renders its fallback title/description and fallback enabled state from code, with a role=alert StoreErrorBanner + Retry; toggle is disabled (aria-disabled=true; no saved toggle state or plugin metadata claimed). Banner text is the exact service message from W11 scenario plugins-overview-error (GET /api/plugins → 500 {code: plugins_unavailable, message: Couldn't load plugins. The plugin service did not answer.}); Retry re-fetches and stays in the error state. No new plugins-overview-error frame id.</span></li><li><span>Sem/browser/devices pages keep their own local read errors (“Could not check local sem status”, “Couldn’t read the browser profiles.”, “Couldn’t check device tools”); the overview error is the shared StoreErrorBanner at the top.</span></li><li><span>Snap Shot detail shows no not-found state; the Snap Shot desktop note still shows. Retry re-reads the overview only and never enables/installs anything; Retry clears the banner when the read succeeds (stays error under a persistent failure).</span></li></ul></div>"""
    )
    plugin_page("plugins-detail-error", "Plugins · detail error",
        """Round-25 Pass 634 aligned to W11 scenario plugins-overview-error (GET /api/plugins → 500 {code:"plugins_unavailable", message:"Couldn't load plugins. The plugin service did not answer."}): plugin detail route when the overview read failed — Snap Shot fallback title/description with role=alert data-plugins-error="detail" StoreErrorBanner exact service message + Retry; toggle disabled (aria-disabled=true; no saved metadata/toggle state claimed); Snap Shot keeps the desktop-required banner; sem/browser/devices keep their local read errors; unknown id still routes to the not-found state; Retry re-reads overview only, never enables/installs; no new plugins-overview-error frame id; W11 landing hooks/captures pending; no saved metadata/toggle state claimed; Snap Shot keeps the desktop-required banner; sem/browser/devices keep their local read errors; unknown id still routes to the not-found state; Retry re-reads overview only, never enables/installs. Light/Dark/Dim; capture pending.""",
        p632_panel("Snap Shot", "Built-in", "Instant region & window screenshot capture into chat.", detail_err_body, enabled=True, toggle_label="Enable Snap Shot", disabled=True))


    plugin_page("plugins-detail-error-narrow", "Plugins · detail error · narrow",
        """Pass 636 Round-27 narrow coverage: Snap Shot detail error at 420 px. Same landed copy/hooks as plugins-detail-error (W11 PR #3566/app main afeec6970; scenario plugins-overview-error): PluginDetailChrome title Snap Shot; banner role=alert data-plugins-error=detail with exact message Couldn't load plugins. The plugin service did not answer. + Retry; enable toggle disabled (Enable Snap Shot); Snap Shot desktop note still shows; no not-found. Narrow shows banner/Retry, desktop note and disabled toggle wrapping without sideways scroll; no new copy/hooks; coverage frame for prior-gap narrow. Light/Dark/Dim; 0 overflow.""",
                p632_panel("Snap Shot", "Built-in", "Instant region & window screenshot capture into chat.", detail_err_body, enabled=True, toggle_label="Enable Snap Shot", disabled=True), narrow=True)

    # ---------------------------------------------------------------- Pass 633 Round-24: G11 completion honesty (aligned to W11 landed #3558 605a7fda0 + W5 SessionDelegatedWork contract)
    G11_OPEN = {"running_workers": "1", "waiting_workers": "1", "open_tasks": "1", "awaiting_verification": "1", "blocked_tasks": "4", "ready_tasks": "1", "queued_direct_messages": "0", "running_jobs": "0"}
    G11_QUEUED = {"running_workers": "1", "waiting_workers": "1", "open_tasks": "1", "awaiting_verification": "1", "blocked_tasks": "4", "ready_tasks": "1", "queued_direct_messages": "1", "running_jobs": "1"}
    G11_WAITING = {"running_workers": "0", "waiting_workers": "1", "open_tasks": "0", "awaiting_verification": "0", "blocked_tasks": "0", "ready_tasks": "0", "queued_direct_messages": "0", "running_jobs": "0"}
    G11_ZERO = {k: "0" for k in G11_OPEN}
    G11_KEYS = ("running_workers", "waiting_workers", "open_tasks", "awaiting_verification", "blocked_tasks", "ready_tasks", "queued_direct_messages", "running_jobs")
    G11_PLURAL = {"running_workers": ("worker running", "workers running"), "waiting_workers": ("worker waiting", "workers waiting"), "open_tasks": ("open task", "open tasks"), "awaiting_verification": ("awaiting verification", "awaiting verification"), "blocked_tasks": ("blocked task", "blocked tasks"), "ready_tasks": ("ready task", "ready tasks"), "queued_direct_messages": ("queued message", "queued messages"), "running_jobs": ("job running", "jobs running")}

    def g11_seg(k, n):
        one, many = G11_PLURAL[k]
        return n + " " + (one if n == "1" else many)

    def g11_json_counts(counts):
        return "{" + ",".join('"' + k + '":' + counts[k] for k in G11_KEYS) + "}"

    def g11_count_attrs(state, counts):
        mapped = "open" if state == "work_remaining" else state
        if counts is None:
            return ''' data-g11-state="unknown" data-delegated-work="unknown" data-delegated-work-state="unknown" data-g11-at="10:48" data-g11-unknown-reason="data_incomplete"'''
        attrs = " data-g11-state=\"" + mapped + "\" data-delegated-work=\"" + state + "\" data-delegated-work-state=\"" + state + "\" data-g11-at=\"10:48\" data-g11-counts='" + g11_json_counts(counts) + "'"
        w11 = {"running_workers": "workers-running", "waiting_workers": "waiting-workers", "open_tasks": "open-tasks", "awaiting_verification": "awaiting-verification", "blocked_tasks": "blocked", "ready_tasks": "ready", "queued_direct_messages": "queued", "running_jobs": "jobs"}
        for k in G11_KEYS:
            attrs += " data-g11-" + w11[k] + "=\"" + counts[k] + "\""
            attrs += " data-" + k.replace("_", "-") + "=\"" + counts[k] + "\""
        return attrs

    def g11_count_text(counts):
        parts = []
        for k in G11_KEYS:
            n = counts[k]
            if n == "0":
                continue
            parts.append(g11_seg(k, n))
        return " · ".join(parts)

    def g11_counts_ul(counts):
        items = []
        for k in G11_KEYS:
            n = counts[k]
            if n == "0":
                continue
            items.append("<li>" + g11_seg(k, n) + "</li>")
        return '<ul class="g11-counts" aria-label="Delegated work counts">' + "".join(items) + "</ul>"

    def g11_reply_text(state, counts):
        if state == "work_remaining":
            return "Last reply finished · Work still open — " + g11_count_text(counts)
        if state == "complete":
            return "Last reply finished · All delegated work finished and verified"
        if state == "none":
            return "Last reply finished · No delegated work"
        return "Last reply finished · Delegated work state unknown"

    def g11_session_text(state, counts):
        if state == "work_remaining":
            return "Work still open — " + g11_count_text(counts)
        if state == "complete":
            return "All delegated work finished and verified"
        if state == "none":
            return "No delegated work"
        return "Delegated work state unknown"

    def g11_footer(state, counts):
        dot = {"work_remaining": "", "complete": "done", "none": "none", "unknown": "unknown"}[state]
        extra = ' data-g11-surface="reply" data-g11-reply-key="assistant:m-1042" data-g11-reply-run="run-10:48"'
        if state == "unknown":
            extra += ' data-g11-unknown-reason="data_incomplete"'
        return ('''<div class="g11-footer" data-g11-reply-status="true"''' + g11_count_attrs(state, counts) + extra + '''>'''
                + '''<span class="g11-dot ''' + dot + '''" aria-hidden="true"></span><span data-g11-status-text>''' + g11_reply_text(state, counts) + '''</span>'''
                + '''<a href="#''' + {"work_remaining": "crew-g11-session-open", "complete": "crew-g11-session-complete", "none": "crew-g11-no-delegated", "unknown": "crew-g11-unknown"}[state] + '''">Open session</a></div>''')

    def g11_thread(state, counts, reply, user="Make the notification controls shared across the team, with keyboard access."):
        return ('''<div class="g11-thread"><p class="user">''' + user + '''</p><p class="say"><b>Chief of Staff</b> · ''' + reply + '''</p>''' + g11_footer(state, counts) + '''</div>''')

    def g11_session_inner(state, counts, extra=""):
        attrs = g11_count_attrs(state, counts) if state != "unknown" else ''' data-g11-state="unknown" data-delegated-work="unknown" data-delegated-work-state="unknown" data-g11-at="10:48" data-g11-unknown-reason="data_incomplete"'''
        body = '''<div data-g11-session-status="true" data-g11-surface="session"''' + attrs + '''><span data-g11-status-text>''' + g11_session_text(state, counts) + '''</span>'''
        if state == "unknown":
            body += '''<p class="g11-meta">Reason: required data is incomplete or truncated.</p>'''
        if counts is not None and state in ("work_remaining", "complete", "none"):
            body += g11_counts_ul(counts)
        body += '''<p class="g11-meta">Same derived delegated-work status as the Chief reply footer; zero counts are omitted; waiting workers, blocked tasks, ready tasks, queued messages and jobs running appear only when nonzero; task buckets are disjoint (fixed order: running workers, waiting workers, open tasks, awaiting verification, blocked tasks, ready tasks, queued messages, jobs running). Never a plain Done while work remains.</p>''' + extra + '''</div>'''
        return body

    def g11_session_panel(state, counts, extra=""):
        return session_panel(env_full, [("Delegated work", state, g11_session_inner(state, counts, extra))])

    g11_note = ("""Round-24 Pass 633 **G11 completion honesty (aligned to W11 landed G11 UI (PR #3558, head 605a7fda0; captures evidence/crew-ui-captures/images/) + W5 SessionDelegatedWork contract (head 5bd603699 local; not yet pushed; backend/generated TS pending); lead ruling + W11 final mapping; QA probe matched rendered copy/hooks)**. Both surfaces read one derived SessionDelegatedWork (W5 raw: state complete|work_remaining|none|unknown, running_workers, waiting_workers, open_tasks, awaiting_verification, blocked_tasks, ready_tasks, running_jobs, queued_direct_messages, reason?, at; backend always returns; task buckets are disjoint: open_tasks excludes blocked/ready/awaiting_verification; awaiting_verification = finished-but-unverified; blocked_tasks = goal shared blocked; ready_tasks = goal shared pending + non-goal briefed; total incomplete = open_tasks + awaiting_verification + blocked_tasks + ready_tasks; complete requires all four 0 and waiting/running workers settled; waiting_workers = queued/paused/failed/interrupted/needs-person workers kept in contract and copy; complete only with work exists + all counts 0 + verified/not_required + non-goal passed + workers settled; checklist alone never complete; none = no non-cancelled tasks/workers/jobs/queued direct messages; unknown = untrusted/scratch/data incomplete). Lead ruling: raw contract state names in hooks ([data-delegated-work="work_remaining|complete|none|unknown"]) + W11 hooks ([data-g11-reply-status]/[data-g11-session-status], data-g11-state, data-g11-counts JSON with raw keys, W11 per-count attrs and raw data-running-workers/waiting-workers/open-tasks/awaiting-verification/blocked-tasks/ready-tasks/running-jobs/queued-direct-messages), [data-g11-status-text]; reply attaches to latest finished Chief reply via existing run state (no new reply id/at); crew.delegated_work service-attested event when work_remaining/unknown. Copy wording W11: work_remaining → Last reply finished · Work still open — …; complete → Last reply finished · All delegated work finished and verified; none → Last reply finished · No delegated work; unknown → Last reply finished · Delegated work state unknown. Fixed order: running workers · waiting workers · open tasks · awaiting verification · blocked tasks · ready tasks · queued messages · jobs running; zero counts omitted; pluralized; waiting workers/blocked tasks/ready tasks/queued messages/jobs running appended only when nonzero. Open: Last reply finished · Work still open — 1 worker running · 1 open task · 1 awaiting verification. Complete only when the derived state says all verified: All delegated work finished and verified. No delegated work: No delegated work. Unknown: Delegated work state unknown (counts omitted, never zero/none/complete). Never a plain Done when work remains; no footer while the reply is streaming; footer hidden if a newer user message starts a new turn or when the session read is absent/unavailable; Session panel Delegated work absent on older payloads/worker threads. Scenarios planned/agreed: crew-g11 (work_remaining), crew-g11-complete, crew-g11-none, crew-g11-unknown, crew-g11-queued-jobs, narrow 420. Align exact prefix/punctuation/DOM on W5/W11 landed copy/captures; design-ahead stands until then.""")

    g11_open_excerpt = g11_thread("work_remaining", G11_OPEN, "I’ve started the shared controls work. U2 is running the keyboard check, one task remains open, one change is waiting for verification, four tasks are blocked and one is ready. I’ll report when they finish.")
    crew_page("crew-g11-reply-open", "Completion honesty · Chief reply footer · work still open",
        g11_note + " Surface: Chief reply footer only; work_remaining with 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task; queued messages/jobs zero so omitted; footer appears only after reply finished (never while streaming); never a plain Done. Hooks: data-g11-reply-status=true (presence) + data-g11-state=open (mapped) / data-delegated-work=work_remaining (raw), data-g11-counts, per-count data attrs, [data-g11-status-text]. Source: W11 landed #3558 (605a7fda0) + W5 SessionDelegatedWork contract; QA probe matched; aligned.",
        g11_open_excerpt
        + """<div class="callout"><b>Why this is not Done</b><ul class="key-list"><li><span><b>Open means open:</b> “Last reply finished · Work still open — 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task.” The reply finished; the delegated work did not. Never render a plain Done, Completed or green check while any worker/task/verification remains.</span></li><li><span><b>Fixed order and zero omission:</b> running workers · waiting workers · open tasks · awaiting verification · blocked tasks · ready tasks · queued messages · jobs running; waiting workers/blocked tasks/ready tasks/queued messages/jobs running are appended only when nonzero; pluralized. Counts come from the one derived status, not from scraping the transcript.</span></li><li><span><b>No footer while streaming:</b> the footer attaches only when the Chief reply has finished. A streaming reply shows no completion claim; the Session panel may still show open delegated work.</span></li><li><span><b>Hooks (design-ahead):</b> [data-g11-reply-status] + data-g11-state=open (mapped) / data-delegated-work=work_remaining (raw) + data-g11-counts + per-count data-g11-workers-running/open-tasks/awaiting-verification/waiting workers/blocked tasks/ready tasks/queued messages/jobs running; text [data-g11-status-text]. W11 owns exact DOM/copy; align on landed.</span></li></ul></div>""")
    crew_page("crew-g11-reply-complete", "Completion honesty · Chief reply footer · all verified complete",
        g11_note + " Surface: Chief reply footer complete — only when derived state says all verified: Last reply finished · All delegated work finished and verified; counts all 0; no open workers/tasks/verification; no plain Done; completed work evidenced. Hooks: data-g11-reply-status=true (presence) + data-g11-state=complete, per-count attrs 0, [data-g11-status-text]. Source: W11 landed #3558 (605a7fda0) + W5 contract; aligned.",
        g11_thread("complete", G11_ZERO, "The shared controls work is finished: U2’s keyboard check passed, U3 and U4 verified their reviews, and U5’s review is complete. All delegated work is verified.")
        + """<div class="callout"><b>Complete only when derived state says all verified</b><ul class="key-list"><li><span><b>Never infer complete from the reply text:</b> “All delegated work finished and verified” is shown only when the derived status is complete — every worker stopped, open task closed, awaiting verification cleared and queued/jobs empty; counters are all zero and still exposed as data attributes.</span></li><li><span><b>Phrase:</b> the footer reads “Last reply finished · All delegated work finished and verified”; the Session panel reads “All delegated work finished and verified”. No plain Done/Completed label replaces it; verification evidence remains in the transcript/checks.</span></li><li><span><b>If any count is nonzero or unknown:</b> this frame is not used — open or unknown shows instead. A complete status never hides a blocked/queued/pending item.</span></li></ul></div>""")
    crew_page("crew-g11-session-open", "Completion honesty · Session panel · work still open",
        g11_note + " Surface: Session panel Delegated work section; work_remaining with 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task; queued messages/jobs zero and omitted; same derived status as reply footer; never plain Done. Hooks: data-g11-session-status=true (presence) + data-g11-state=open, data-g11-state=open (mapped) / data-delegated-work=work_remaining (raw), data-g11-counts + per-count attrs, [data-g11-status-text]. Source: W11 landed #3558 (605a7fda0) + W5 contract; aligned.",
        g11_session_panel("work_remaining", G11_OPEN)
        + """<div class="callout"><b>Session panel Delegated work</b><ul class="key-list"><li><span><b>One derived status:</b> the section and the Chief reply footer are two views of the same derived status; they never disagree. Opening the session from the footer lands on this section.</span></li><li><span><b>Displayed counts:</b> 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task; queued messages and jobs are zero and omitted. Counts are grouped by meaning, never summed into a fake total or turned into a progress bar that implies completion.</span></li><li><span><b>Not a to-do list replacement:</b> To-dos remain their own list; Delegated work reports workers, tasks, verification, blocked/ready, queue and jobs from the derived status. No new manual “mark done” action here.</span></li></ul></div>""")
    crew_page("crew-g11-session-queued-jobs", "Completion honesty · Session panel · blocked, ready, queued and jobs appended",
        g11_note + " Surface: Session panel Delegated work with all nonzero counts appended in fixed order: 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task · 1 queued message · 1 job running (scenario crew-g11-queued-jobs). Hooks: data-g11-session-status=true (presence) + data-g11-state=open, data-g11-state=open (mapped) / data-delegated-work=work_remaining (raw), data-g11-counts, per-count attrs, [data-g11-status-text]. Source: W11 landed #3558 (605a7fda0) + W5 contract; aligned.",
        g11_session_panel("work_remaining", G11_QUEUED)
        + """<div class="callout"><b>Appended only when nonzero, in fixed order</b><ul class="key-list"><li><span><b>Order:</b> running workers · waiting workers · open tasks · awaiting verification · blocked tasks · ready tasks · queued messages · jobs running. Running workers, open tasks and awaiting verification are always shown when nonzero; waiting workers, blocked/ready tasks, queued messages and jobs follow when nonzero.</span></li><li><span><b>Exactly the nonzero set:</b> 1 worker running · 1 worker waiting · 1 open task · 1 awaiting verification · 4 blocked tasks · 1 ready task · 1 queued message · 1 job running are all present here; when any becomes zero it disappears from the row and the count attribute reads 0. No placeholder “0 blocked” text.</span></li><li><span><b>Work remains open:</b> even with waiting workers/blocked tasks/ready tasks/queued messages/jobs running present the footer still reads Work still open; never Done. Counts are pluralized (1 job running / 2 jobs running).</span></li></ul></div>""")
    crew_page("crew-g11-session-complete", "Completion honesty · Session panel · all verified complete",
        g11_note + " Surface: Session panel Delegated work complete — All delegated work finished and verified; counts all 0; shown only when derived state says all verified; no plain Done. Hooks: data-g11-session-status=true (presence) + data-g11-state=complete, per-count attrs 0, [data-g11-status-text]. Source: W11 landed #3558 (605a7fda0) + W5 contract; aligned.",
        g11_session_panel("complete", G11_ZERO)
        + """<div class="callout"><b>All verified, not merely finished</b><ul class="key-list"><li><span><b>Complete means verified:</b> “All delegated work finished and verified” requires the derived state to say every delegated worker/task/verification is settled; a worker that stopped or a task closed without verification keeps the status open (awaiting verification) instead.</span></li><li><span><b>Exact copy:</b> Session panel “All delegated work finished and verified”; Chief reply footer “Last reply finished · All delegated work finished and verified”. Never plain Done/Completed.</span></li><li><span><b>Zero counts are explicit in data:</b> all count attrs 0 and data-g11-state=complete; unknown or partial reads never map to complete. Verification evidence stays in the thread and checks, not in this label.</span></li></ul></div>""")
    crew_page("crew-g11-no-delegated", "Completion honesty · no delegated work",
        g11_note + " Surface: Chief reply footer + Session panel in the no-delegated state: No delegated work (footer: Last reply finished · No delegated work); data-g11-state=none; counts all 0; honest none — not complete, not Done, no verification claimed. Hooks: data-g11-reply-status=true (presence) + data-g11-state=none / data-g11-session-status=true (presence) + data-g11-state=none, data-g11-state=none, per-count attrs 0, [data-g11-status-text]. Source: W11 landed #3558 (605a7fda0) + W5 contract; aligned.",
        g11_thread("none", G11_ZERO, "Here’s the explanation you asked for. I didn’t delegate any work for this reply.")
        + g11_session_panel("none", G11_ZERO)
        + """<div class="callout"><b>No delegated work is its own honest state</b><ul class="key-list"><li><span><b>Copy:</b> “No delegated work” (Session panel); “Last reply finished · No delegated work” (reply footer). Not “Done”, not “All verified”, not a zero-count work row.</span></li><li><span><b>None means none:</b> the derived status reports no delegated workers/tasks/verification for this reply; counts are all 0 and state is none. If the status is missing or unreadable, unknown shows instead — never none.</span></li><li><span><b>No footer while streaming:</b> the footer appears only after the reply finishes; during streaming there is no completion claim at all.</span></li></ul></div>""")
    crew_page("crew-g11-unknown", "Completion honesty · unknown delegated status",
        g11_note + " Surface: Chief reply footer + Session panel unknown state: Delegated work state unknown (footer: Last reply finished · Delegated work state unknown); data-g11-state=unknown; counts omitted (not 0), never none/complete/Done; honest gap. Hooks: data-g11-reply-status=true (presence) + data-g11-state=unknown / data-g11-session-status=true (presence) + data-g11-state=unknown, data-g11-state=unknown, [data-g11-status-text] (no per-count attrs). Source: W11 landed #3558 (605a7fda0) + W5 contract; aligned.",
        g11_thread("unknown", None, "I’ve finished the reply, but I can’t confirm the delegated-work status right now.")
        + g11_session_panel("unknown", None)
        + """<div class="callout"><b>Unknown is never zero, none or complete</b><ul class="key-list"><li><span><b>Copy:</b> “Delegated work state unknown” (Session panel); “Last reply finished · Delegated work state unknown” (reply footer). No counts are shown and no count attributes are emitted — an absent read is not 0.</span></li><li><span><b>No inference:</b> unknown does not become none (no delegated work), complete (all verified) or a plain Done. It stays unknown until the derived status reads; a later read replaces it with open/complete/none.</span></li><li><span><b>Still no footer while streaming:</b> before the reply finishes there is no footer or session claim; unknown is for a finished reply whose delegated status could not be read.</span></li></ul></div>""")
    crew_page("crew-g11-waiting", "Completion honesty · waiting workers only (work_remaining)",
        g11_note + " Surface: work_remaining explained by waiting workers alone — 0 running workers, 1 worker waiting, all other counts 0; footer Last reply finished · Work still open — 1 worker waiting; mapped data-g11-state=open; raw data-delegated-work=work_remaining; scenario crew-g11-waiting (mock-only QA). Source: W5/W11 final mapping; W11 landed #3558 (605a7fda0); aligned.",
        g11_thread("work_remaining", G11_WAITING, "I’ve finished the reply. One worker is waiting, so the delegated work is still open.")
        + g11_session_panel("work_remaining", G11_WAITING)
        + """<div class="callout"><b>Waiting workers can explain work_remaining alone</b><ul class="key-list"><li><span><b>Copy:</b> “Last reply finished · Work still open — 1 worker waiting” (reply) / “Work still open — 1 worker waiting” (panel). Running workers, open tasks, awaiting verification, blocked/ready, messages and jobs are all 0 and omitted.</span></li><li><span><b>Never Done/Complete:</b> state is work_remaining (mapped data-g11-state=open) because waiting_workers is nonzero; waiting workers = queued/paused/failed/interrupted/needs-person workers. Complete requires waiting_workers and running_workers 0 plus all task buckets 0 and verification satisfied.</span></li></ul></div>""")
    crew_page("crew-g11-reply-open-narrow", "Completion honesty · Chief reply footer · narrow",
        g11_note + " Narrow 420 px: the Chief reply footer wraps its status text across lines with Open session reachable; counts stay readable and never clip or scroll sideways; waiting workers/blocked tasks/ready tasks/queued messages/jobs running omitted when zero; same hooks/data attributes. Source: W11 landed #3558 (605a7fda0; narrow scenario 420) + W5 contract; aligned.",
        g11_thread("work_remaining", G11_OPEN, "I’ve started the shared controls work. U2 is running the keyboard check, one task remains open, one change is waiting for verification, four tasks are blocked and one is ready. I’ll report when they finish.")
        + """<div class="callout"><b>Narrow wrapping</b><p>The footer keeps the dot, full status text and Open session; the text wraps before the link, counts remain attached to their labels and no count is truncated. No footer while the reply is streaming; never a plain Done while work remains. W11 narrow capture pending; align on landed.</p></div>""", narrow=True)


    # ---------------------------------------------------------------- Pass 633 Round-24: K9 recorded-fact candidate kinds Approval + Verification
    rc_recorded_rows = (
        rc_group("messages", "Messages",
            rc_row("message:m-restore-user", "User message", "message:m-restore-user", "9f2c…41be", "512 bytes", "10:02", "recorded message", "Keep the settings-dialog focus order and the existing checkout states unchanged.", group="messages")
            + rc_row("message:m-restore-assistant-2", "Assistant message", "message:m-restore-assistant-2", "5c2e…18b0", "420 bytes", "10:08", "recorded message", "The focus order is now keyboard reachable; next I’ll run the fixture.", group="messages"))
        + rc_group("decisions", "Decisions",
            rc_row("decision:decision:d-restore-1", "Decision", "decision:d-restore-1", "7e0a…92f1", "780 bytes", "10:01", "active project decision", "Keep the export path read-only; a decision is a recorded fact, not an instruction or approval.", group="decisions"))
        + rc_group("approvals", "Approvals",
            rc_row("approval:approval:appr-restore-1", "Allowed · Command", "approval:appr-restore-1", "b6d1…4e08", "640 bytes", "10:06", "Recorded approval", "Approval allowed by person at 10:06 · Run keyboard fixture", group="approvals", kind="approval", kind_label="Approval"))
        + rc_group("verification", "Verification",
            rc_row("verification:evidence:ev-restore-1", "keyboard · Pass", "evidence:ev-restore-1", "c7e2…9f31", "1,120 bytes", "10:07", "Verification evidence", "npm test -- keyboard · Pass · e421c7", group="verification", kind="verification", kind_label="Verification"))
    )
    rc_recorded_note = (
        """<p class="provider-sub">Recorded facts only: an approval is what a person allowed (status · action kind) and a verification is a recorded check result (check · outcome); neither is an instruction or permission. Previews are bounded, redacted fact lines — no raw prompt, approval payload, tool arguments or full log is shown.</p>"""
        + """<p class="provider-sub">Groups order: Messages → Decisions → Approvals → Verification → Compaction summary → Tool results → Worker plan (F5) → Instruction files → Other recorded items last. Existing groups below remain unchanged; the same 8-item / 12,288-byte selection limits, digest checks and apply path apply to the two new kinds. W2 native mock total 12 candidates (existing IDs unchanged; approval id approval:approval:appr-restore-1; verification id verification:evidence:ev-restore-1).</p>"""
    )
    page("crew-restore-context-recorded-facts", "Restore recorded context · Approval + Verification",
        """Round-24 Pass 633 K9 recorded-fact candidates, aligned to W2 proposed labels/groups (Rust/API kinds approval + verification; sources approval / verification): existing dialog layout, no new components; hooks stay data-restore-kind / data-restore-group / existing checkbox aria-label “Select <kind label> <ref>”. Groups: Approvals (key approvals; kind approval) after Decisions, Verification (key verification; kind verification) after Approvals, before Compaction summary; existing Messages/Decisions/Compaction summary/Tool results/Worker plan (F5)/Instruction files unchanged. Approval row: bold Allowed · Command (title · action kind; action kinds Command/File change/Tool/Computer/Browser/Network/Device), ref approval:appr-restore-1, item id approval:approval:appr-restore-1, source Recorded approval, preview Approval allowed by person at 10:06 · Run keyboard fixture (actor decided_by or person; UTC HH:MM; denied/expired read Approval denied/expired by …), aria-label Select Approval approval:appr-restore-1. Verification row: bold keyboard · Pass (recorded check id · Pass/Fail/Error/Skipped; no humanized check name), ref evidence:ev-restore-1, item id verification:evidence:ev-restore-1, source Verification evidence, preview npm test -- keyboard · Pass · e421c7 (<command> · outcome word · 7-char commit; not counts), aria-label Select Verification evidence:ev-restore-1; full restored text adds exit code, duration, full commit, proves/does-not-prove, redacted excerpt; preview stays bounded 160 chars, no raw detail/args. Group order adds Other recorded items last. No raw prompts/tool args; bounded redacted previews only. Explain rows use the same kind labels (crew-explain-restored-recorded-facts): bold Approval / Verification with ref/digest/bytes/label (not literal Restored item · Approval / Restored item · Verification); no new note/copy. W2 confirmed labels/groups/refs implemented (Rust+web, tests building); design aligned to exact W2 source; cite Pass 633 in PR/evidence.""",
        chat("chat-live") + rc_dialog("Restore recorded context",
            rc_explainer + """<div class="restore-episode"><span class="pill sm wait">Compaction episode</span><b>Compacted at 10:08 · episode compaction:42 · U2 · Builder</b></div>"""
            + rc_selection(0, "0", "0")
            + rc_recorded_rows + rc_recorded_note + rc_notes + rc_plan_note + rc_instructions_note,
            rc_foot_disabled, aria="Restore recorded context"))
    crew_page("crew-explain-restored-recorded-facts", "Explain · Restored Approval and Verification",
        """Round-24 Pass 633 K9 — Explain Context native applied rows aligned to W2 fixture (RESTORE_SELECTION_IDS 4 items: message:m-restore-assistant-1, decision:decision:d-restore-1, approval:approval:appr-restore-1, verification:evidence:ev-restore-1; real refs). Existing "Restored from recorded context" rows unchanged: bold kind label + ref + digest/bytes/delivered + row label only, no source line and no per-row note; section-level notes unchanged. Rows: Assistant message / message:m-restore-assistant-1 / sha256:b2b2… · 2,304 bytes · delivered 10:53 / Assistant findings; Decision / decision:decision:d-restore-1 / sha256:d4d4… · 780 bytes · delivered 10:53 / Use recorded dates for invoice checks; Approval / approval:appr-restore-1 / sha256:e1e1… · 420 bytes · delivered 10:53 / Allowed · Command; Verification / evidence:ev-restore-1 / sha256:f2f2… · 860 bytes · delivered 10:53 / keyboard · Pass. 4 items · 4,364 bytes. QA K9 probe calibrated to native copy; no new note/copy; hooks unchanged (data-restore-explained, data-restore-items=explain, data-restore-kind).""",
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Context · Sources 8 · Required restored: worker plan, recorded context · Read-only</small></div>"""
        + explain_tabs("Context")
        + """<div class="crew-explain-body">"""
        + """<div class="task-detail"><div class="task-meta"><h3>Restored from recorded context</h3><span class="pill sm good">Applied</span><span class="chip">4 items · 4,364 bytes</span></div>"""
        + """<p class="provider-sub">Applied 10:53 · delivered once to the next run. Provider confirmation unknown; the provider may or may not have retained or used it. Sources 8 · 4 restored_item rows · Required restored: worker plan, recorded context.</p>"""
        + """<ul class="crew-restore-items" data-restore-items="explain" aria-label="Selected recorded items">"""
        + """<li class="crew-restore-item-row" data-restore-item-selected="message:m-restore-assistant-1" data-restore-kind="assistant_text"><b>Assistant message</b><code class="crew-restore-ref">message:m-restore-assistant-1</code><small>sha256:b2b2… · 2,304 bytes · delivered 10:53</small><small>Assistant findings</small></li>"""
        + """<li class="crew-restore-item-row" data-restore-item-selected="decision:decision:d-restore-1" data-restore-kind="decision"><b>Decision</b><code class="crew-restore-ref">decision:decision:d-restore-1</code><small>sha256:d4d4… · 780 bytes · delivered 10:53</small><small>Use recorded dates for invoice checks</small></li>"""
        + """<li class="crew-restore-item-row" data-restore-item-selected="approval:approval:appr-restore-1" data-restore-kind="approval"><b>Approval</b><code class="crew-restore-ref">approval:appr-restore-1</code><small>sha256:e1e1… · 420 bytes · delivered 10:53</small><small>Allowed · Command</small></li>"""
        + """<li class="crew-restore-item-row" data-restore-item-selected="verification:evidence:ev-restore-1" data-restore-kind="verification"><b>Verification</b><code class="crew-restore-ref">evidence:ev-restore-1</code><small>sha256:f2f2… · 860 bytes · delivered 10:53</small><small>keyboard · Pass</small></li>"""
        + """</ul>"""
        + """<small class="crew-restore-note">Selected recorded context is restored once into the next sent worker run. It is recorded data, not instructions or permissions; provider history is untouched and no tool calls are replayed; the provider may or may not have retained or used it.</small>"""
        + """<small class="crew-restore-note">Recorded data only; included by Orbyn, provider confirmation unknown. No raw body is shown here, and no tool call is replayed. Provider history is never claimed as restored.</small>"""
        + """<div class="callout"><b>Same labels, no new row copy</b><ul class="key-list"><li><span><b>Rows are the existing metadata list:</b> bold kind label + ref + digest/bytes/delivered + row label; exactly like Assistant message and Decision. No source line and no per-row note are added; section-level notes above are unchanged.</span></li><li><span><b>Approval</b> — ref approval:appr-restore-1, digest sha256:e1e1…, 420 bytes, delivered 10:53, row label Allowed · Command. Recorded fact of what a person allowed; not a permission or instruction.</span></li><li><span><b>Verification</b> — ref evidence:ev-restore-1, digest sha256:f2f2…, 860 bytes, delivered 10:53, row label keyboard · Pass. Recorded evidence only; not re-run or replayed.</span></li><li><span><b>Hooks unchanged:</b> data-restore-explained=applied, data-restore-items=explain, per-row data-restore-item-selected + data-restore-kind; no new note/DOM; W2 native mock applied fixture makes this reproducible (RESTORE_SELECTION_IDS includes approval:approval:appr-restore-1 + verification:evidence:ev-restore-1). QA K9 probe 10/10 native copy.</span></li></ul></div>"""
        + """</div></div></div>""")


    # ---------------------------------------------------------------- Pass 635 Round-26: G11 dedicated Explain row (W11 delegatedWorkEvidence.ts mapping; raw + session paths; replaces raw-fallback detail)
    delegated_counts = 'data-delegated-work-counts="{&quot;running_workers&quot;:1,&quot;waiting_workers&quot;:1,&quot;open_tasks&quot;:1,&quot;awaiting_verification&quot;:1,&quot;blocked_tasks&quot;:4,&quot;ready_tasks&quot;:1,&quot;running_jobs&quot;:0,&quot;queued_direct_messages&quot;:0}"'
    delegated_unknown_counts = 'data-delegated-work-counts="{&quot;running_workers&quot;:200,&quot;waiting_workers&quot;:0,&quot;open_tasks&quot;:0,&quot;awaiting_verification&quot;:0,&quot;blocked_tasks&quot;:0,&quot;ready_tasks&quot;:0,&quot;running_jobs&quot;:0,&quot;queued_direct_messages&quot;:0}"'
    delegated_row = (
        """<ul class="crew-explain-rows"><li class="crew-explain-row" data-kind="delegated_work" data-delegated-work-state="work_remaining" """
        + delegated_counts
        + """"><div class="crew-explain-row-main"><div class="crew-explain-row-head"><b>Delegated work status</b><code class="crew-explain-digest">sha256:7c4e…a91b</code></div>"""
        + """<small>Crew board · 192 bytes · included</small>"""
        + """<small>Recorded 2026-12-17T10:53:00+11:00: state work_remaining; running workers 1, waiting workers 1, open tasks 1, awaiting verification 1, blocked tasks 4, ready tasks 1, running jobs 0, queued messages 0. Counts may change while work runs; does not prove the model used it. Data only; starts no work.</small></div><span class="crew-explain-pill good">Included by Orbyn</span></li></ul>"""
    )
    delegated_unknown_row = (
        """<ul class="crew-explain-rows"><li class="crew-explain-row" data-kind="delegated_work" data-delegated-work-state="unknown" data-delegated-work-reason="data_incomplete" """
        + delegated_unknown_counts
        + """"><div class="crew-explain-row-main"><div class="crew-explain-row-head"><b>Delegated work status</b><code class="crew-explain-digest">sha256:9b2d…c40f</code></div>"""
        + """<small>Crew board · 208 bytes · included</small>"""
        + """<small>Recorded 2026-12-17T10:53:00+11:00: state unknown (data_incomplete); running workers 200, waiting workers 0, open tasks 0, awaiting verification 0, blocked tasks 0, ready tasks 0, running jobs 0, queued messages 0. Counts may change while work runs; does not prove the model used it. Data only; starts no work. Counts may be incomplete.</small></div><span class="crew-explain-pill good">Included by Orbyn</span></li></ul>"""
    )
    crew_page("crew-explain-delegated-work", "Explain · Delegated work status (dedicated row)",
        """Pass 635 Round-26 aligned to W11 landed dedicated kind: delegated_work Explain row (branch feat/k9-a11y-and-g11-explain; PR/head + captures pending; amends Pass 634 raw-fallback design-ahead; same id; no new id). W11 delegatedWorkEvidence.ts + contextEvidence.ts mapping for raw + session paths; scenario crew-explain-delegated-work (t-approval Build w-build, Explain Context; rowwise sources: delegated_work + orbyn_context + provider); generic crew-explain-row is reused with hooks data-kind="delegated_work", data-delegated-work-state, data-delegated-work-reason (when present), data-delegated-work-counts (JSON of 8 counts); name Delegated work status, origin Crew board, digest/bytes, Included by Orbyn pill; metadata Crew board · 192 bytes · included; detail = W5 recorded note (exact: Recorded 2026-12-17T10:53:00+11:00: state work_remaining; running workers 1, waiting workers 1, open tasks 1, awaiting verification 1, blocked tasks 4, ready tasks 1, running jobs 0, queued messages 0. Counts may change while work runs; does not prove the model used it. Data only; starts no work.); deterministic fallback when note absent (exact: Recorded <at>: state unknown (data_incomplete); running workers 200, waiting workers 0, open tasks 0, awaiting verification 0, blocked tasks 0, ready tasks 0, running jobs 0, queued messages 0. Counts may change while work runs; does not prove the model used it. Data only; starts no work. Counts may be incomplete.); generic raw-fallback detail (Evidence level …; no claim… + note) is replaced for delegated_work; raw fallback remains for other kinds (provider row unchanged). Pass 634 auth/omissions/marker lineage unchanged (crew.delegated_work.shown; exact block matches service-written shown event for this attempt; latest valid marker at attach time; referenced marker same state/lineage; newer run-end marker never invalidates delivered row; stale markers never force a block; spoofed/old-run/forged/wrong/missing referenced marker → no row; complete/none/bare /compact/untrusted/scratch/worker/subagent/channel-bot omitted; one per qualifying run). No edits/actions. W11 L/D/Dim + narrow captures pending; no new narrow id unless real layout difference (QA: only if real visible difference). L/D/Dim; 0 new / 1 updated; 372 frames.""",
        explain_shell_open
        + """<div class="task-detail"><div class="task-meta"><h3>Context sources · delegated_work</h3><span class="pill sm good">Included by Orbyn</span><span class="chip">dedicated mapping · replaces raw-fallback detail</span></div>"""
        + """<p class="provider-sub">Explain renders a dedicated row for kind delegated_work from raw events and the session view. The generic crew-explain-row is reused: name, origin, digest, bytes, Included by Orbyn pill and the W5 recorded note as detail. Hooks: data-kind="delegated_work", data-delegated-work-state, data-delegated-work-reason when present, data-delegated-work-counts (JSON of the 8 counts). Scenario crew-explain-delegated-work: t-approval · Builder w-build · Explain Context; other rows (orbyn_context, provider) stay on raw fallback.</p>"""
        + delegated_row
        + """</div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Unknown variant · note absent → deterministic fallback</h3><span class="pill sm wait">Unknown</span><span class="chip">data-delegated-work-reason=&quot;data_incomplete&quot;</span></div>"""
        + delegated_unknown_row
        + """<p class="provider-sub">When the recorded state is unknown (reason data_incomplete) and the W5 note is absent, the dedicated row builds the deterministic fallback detail from the recorded shape (at/state/reason/counts); “Counts may be incomplete.” is appended. Hook data-delegated-work-reason appears only when a reason is recorded; data-delegated-work-counts carries the 8 counts as JSON. Unknown is never complete, none or zero; no editing. When the W5 note is present, detail is the note verbatim (unknown note variant).</p></div>"""
        + """<div class="callout"><b>What changed from Pass 634 raw fallback</b><ul class="key-list"><li><span><b>Dedicated mapping (W11):</b> delegatedWorkEvidence.ts + contextEvidence.ts map kind delegated_work for raw + session paths; generic raw-fallback detail (Evidence level …; no claim… + note) is replaced by the W5 recorded note, or the deterministic fallback when the note is absent. No data-delegated-work-row hook; row hooks are data-kind + data-delegated-work-state + data-delegated-work-reason + data-delegated-work-counts.</span></li><li><span><b>Same row furniture:</b> Delegated work status; Crew board · 192 bytes · included; digest; Included by Orbyn pill. Counts and limitation live in the detail; no separate counts UI and no editing. Raw fallback for other kinds (e.g. provider row) is unchanged.</span></li><li><span><b>Scenario:</b> crew-explain-delegated-work adds Builder worker w-build to t-approval with the recorded context.injection source (delegated_work + orbyn_context + provider); Explain Context shows the dedicated row. W11 branch feat/k9-a11y-and-g11-explain; PR/head + L/D/Dim + narrow captures pending; QA re-check pending.</span></li></ul></div>"""
        + """<div class="callout"><b>Auth, events and omissions (unchanged from Pass 634)</b><ul class="key-list"><li><span><b>Shown event:</b> service-attested crew.delegated_work.shown (schema 1, kind delegated_work, run_id, state, reason?, at, block_digest, block_bytes, 8 counts, marker_seq/marker_state = latest valid crew.delegated_work run-end marker at attach time; no model text); pump drops provider copies. Row/top-level added only when the exact block in run context matches the service-written shown event for this attempt.</span></li><li><span><b>Spoof/stale:</b> repo/prompt block or forged shown → no row; old-run block → no row; a stale marker never forces a block (current session state decides; if state became complete/none, next run omits); the referenced marker must exist with the same state (lineage); a newer marker written at run end never invalidates the delivered row; spoofed/old-run/wrong/missing referenced marker → no row.</span></li><li><span><b>Omitted:</b> complete/none → no block/shown/row; bare /compact → no block; untrusted/scratch/worker/subagent/channel-bot → no block/shown/row (session read model still unknown for untrusted/scratch). Context block bounded ≤2,400 bytes: static copy + numeric counts only, no titles/text/paths; recorded data for judgment, not instructions or permissions; starts/stops/retries/reassigns nothing; recorded delivery does not prove model use.</span></li></ul></div>""")


    # ---------------------------------------------------------------- Pass 634 Round-25: R16 failed-start / uncertain (W11 real-backend finding; no invented status)
    crew_page("crew-direct-failed-start", "Direct delivery · Not started and Uncertain (failed start)",
        """Round-25 Pass 634 aligned to W11 landed R16 (Draft PR #3566 head aa33033ea; captures evidence/crew-ui-captures/images/; scenario + frame crew-direct-failed-start; route #/threads/t-approval, Builder side panel, newest first). Web-only honest copy; no new enum/contract/read-model; no invented failed-start status. Rows: (a) [role=listitem].crew-delivery-row[data-status=declined][data-direct-failure=not-started] — chip Not started (bad/red), main Send · The message was not dispatched: The bot session could not be reached., attachment chips keyboard-focus.png Image · 18 KB + focus-trace.log File · 2 KB, detail Not started · The message was not dispatched: The bot session could not be reached.; no buttons at all (no Retry/Edit/Remove). (b) [data-status=uncertain] (no data-direct-failure) — chip Uncertain (wait/orange), main Send, attachment keyboard-spec.png Image · 9 KB, detail Delivery uncertain · The bot session did not confirm the run.; no buttons. Local composer failure from the same declined POST: same data-direct-failure=not-started + chip + main + attachments + detail, with Retry (same client id); durable rows have none. Acquire/start failures before launch with free-form reasons remain Declined · reason (no prefix/reason code; documented limitation, no heuristic matching; not seeded in the capture). Removed before start (Declined · Removed before it started.), crew-attachment-declined, crew-direct-removed, crew-direct-attachment-error (upload Retry/Remove) unchanged. W11 landed; QA probe 14/14 passed.""",
        """<div class="task-detail"><div class="task-meta"><h3>t-approval · U2 · Builder · newest first</h3><span class="pill sm bad">Not started</span><span class="chip">data-status=&quot;declined&quot; · data-direct-failure=&quot;not-started&quot;</span></div>"""
        + """<div class="crew-delivery" role="list" aria-label="Delivery status">"""
        + """<div class="crew-delivery-row" data-status="declined" data-direct-failure="not-started" role="listitem"><span class="pill sm bad">Not started</span><span class="crew-delivery-text">Send · The message was not dispatched: The bot session could not be reached.</span>"""
        + att_strip(att_image("keyboard-focus.png", "18 KB", "Image", remove=False, meta_only=True), att_file("focus-trace.log", "2 KB", "File", remove=False, meta_only=True))
        + """<small>Not started · The message was not dispatched: The bot session could not be reached.</small></div>"""
        + """<div class="crew-delivery-row" data-status="uncertain" role="listitem"><span class="pill sm wait">Uncertain</span><span class="crew-delivery-text">Send</span>"""
        + att_strip(att_image("keyboard-spec.png", "9 KB", "Image", remove=False, meta_only=True))
        + """<small>Delivery uncertain · The bot session did not confirm the run.</small></div>"""
        + """</div>"""
        + """<p class="provider-sub">Row (a): declined + literal prefix “The message was not dispatched: ” → chip Not started, detail Not started · full reason, hook <b>data-direct-failure="not-started"</b>; the durable row has <b>no buttons</b> (prompt not stored on the message row). Row (b): admission failure after accepted → contract <b>uncertain</b>, chip Uncertain + Delivery uncertain · The bot session did not confirm the run.; no data-direct-failure; no buttons. Attachments stay metadata-only (name · size · kind); no bytes replayed. Nothing resends automatically.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Local composer · same declined POST</h3><span class="pill sm bad">Not started</span><span class="chip">Retry · same client id</span></div>"""
        + """<div class="crew-delivery" role="list" aria-label="Local composer failure"><div class="crew-delivery-row" data-status="declined" data-direct-failure="not-started" role="listitem"><span class="pill sm bad">Not started</span><span class="crew-delivery-text">Send · The message was not dispatched: The bot session could not be reached.</span>"""
        + att_strip(att_image("keyboard-focus.png", "18 KB", "Image", remove=False, meta_only=True), att_file("focus-trace.log", "2 KB", "File", remove=False, meta_only=True))
        + """<small>Not started · The message was not dispatched: The bot session could not be reached.</small><span class="crew-delivery-actions"><button type="button">Retry</button></span></div></div>"""
        + """<p class="provider-sub">The local composer keeps <b>Retry</b> for the same declined POST (same client id, so a retry cannot duplicate the message). Durable rows above have no Retry/Edit/Remove. A failed attachment upload in the composer is separate (chip name + service message + Retry &lt;name&gt; + Remove &lt;name&gt;, <b>crew-direct-attachment-error</b>).</p></div>"""
        + """<div class="callout"><b>Limitations and unchanged states</b><ul class="key-list"><li><span><b>Acquire/start failure before launch (free-form reason):</b> status stays declined; no fixed prefix or reason code, so it remains <b>Declined · &lt;reason&gt;</b> with no heuristic matching to Not started (documented limitation; not seeded in the W11 capture).</span></li><li><span><b>Removed before start:</b> declined + exact “Removed before it started.” → “Declined · Removed before it started.”, no actions (<b>crew-attachment-declined</b> unchanged).</span></li><li><span><b>No new state or contract:</b> statuses stay declined / uncertain; no new enum, reason code, read-model or API. W11 landed head aa33033ea (Draft PR #3566); design matches landed copy/DOM; W11 captures evidence/crew-ui-captures/images/crew-direct-failed-start; QA probe 14/14 passed.</span></li></ul></div>""")


    crew_page("crew-direct-failed-start-narrow", "Direct delivery · Not started / Uncertain · narrow",
        """Pass 636 Round-27 narrow coverage: R16 failed-start at 420 px. Same landed R16 copy/hooks as crew-direct-failed-start (W11 PR #3566/app main afeec6970; scenario crew-direct-failed-start): Not started row (data-status=declined + data-direct-failure=not-started; main Send · The message was not dispatched: The bot session could not be reached.; chips keyboard-focus.png Image · 18 KB + focus-trace.log File · 2 KB; detail Not started · …; no buttons) and Uncertain row (data-status=uncertain, no data-direct-failure; main Send; chip keyboard-spec.png Image · 9 KB; detail Delivery uncertain · The bot session did not confirm the run.; no buttons); local composer Retry same id; acquire limitation. Narrow shows wrapped main text, metadata-only attachment chips under it, wrapped detail, no durable-row actions; no sideways scroll. No new copy/hooks/state; coverage frame for prior-gap narrow (QA recommended). Light/Dark/Dim; 0 overflow.""",
                """<div class="task-detail"><div class="task-meta"><h3>t-approval · U2 · Builder · newest first</h3><span class="pill sm bad">Not started</span><span class="chip">data-status=&quot;declined&quot; · data-direct-failure=&quot;not-started&quot;</span></div>"""
        + """<div class="crew-delivery" role="list" aria-label="Delivery status">"""
        + """<div class="crew-delivery-row" data-status="declined" data-direct-failure="not-started" role="listitem"><span class="pill sm bad">Not started</span><span class="crew-delivery-text">Send · The message was not dispatched: The bot session could not be reached.</span>"""
        + att_strip(att_image("keyboard-focus.png", "18 KB", "Image", remove=False, meta_only=True), att_file("focus-trace.log", "2 KB", "File", remove=False, meta_only=True))
        + """<small>Not started · The message was not dispatched: The bot session could not be reached.</small></div>"""
        + """<div class="crew-delivery-row" data-status="uncertain" role="listitem"><span class="pill sm wait">Uncertain</span><span class="crew-delivery-text">Send</span>"""
        + att_strip(att_image("keyboard-spec.png", "9 KB", "Image", remove=False, meta_only=True))
        + """<small>Delivery uncertain · The bot session did not confirm the run.</small></div>"""
        + """</div>"""
        + """<p class="provider-sub">Row (a): declined + literal prefix “The message was not dispatched: ” → chip Not started, detail Not started · full reason, hook <b>data-direct-failure="not-started"</b>; the durable row has <b>no buttons</b> (prompt not stored on the message row). Row (b): admission failure after accepted → contract <b>uncertain</b>, chip Uncertain + Delivery uncertain · The bot session did not confirm the run.; no data-direct-failure; no buttons. Attachments stay metadata-only (name · size · kind); no bytes replayed. Nothing resends automatically.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Local composer · same declined POST</h3><span class="pill sm bad">Not started</span><span class="chip">Retry · same client id</span></div>"""
        + """<div class="crew-delivery" role="list" aria-label="Local composer failure"><div class="crew-delivery-row" data-status="declined" data-direct-failure="not-started" role="listitem"><span class="pill sm bad">Not started</span><span class="crew-delivery-text">Send · The message was not dispatched: The bot session could not be reached.</span>"""
        + att_strip(att_image("keyboard-focus.png", "18 KB", "Image", remove=False, meta_only=True), att_file("focus-trace.log", "2 KB", "File", remove=False, meta_only=True))
        + """<small>Not started · The message was not dispatched: The bot session could not be reached.</small><span class="crew-delivery-actions"><button type="button">Retry</button></span></div></div>"""
        + """<p class="provider-sub">The local composer keeps <b>Retry</b> for the same declined POST (same client id, so a retry cannot duplicate the message). Durable rows above have no Retry/Edit/Remove. A failed attachment upload in the composer is separate (chip name + service message + Retry &lt;name&gt; + Remove &lt;name&gt;, <b>crew-direct-attachment-error</b>).</p></div>"""
        + """<div class="callout"><b>Limitations and unchanged states</b><ul class="key-list"><li><span><b>Acquire/start failure before launch (free-form reason):</b> status stays declined; no fixed prefix or reason code, so it remains <b>Declined · &lt;reason&gt;</b> with no heuristic matching to Not started (documented limitation; not seeded in the W11 capture).</span></li><li><span><b>Removed before start:</b> declined + exact “Removed before it started.” → “Declined · Removed before it started.”, no actions (<b>crew-attachment-declined</b> unchanged).</span></li><li><span><b>No new state or contract:</b> statuses stay declined / uncertain; no new enum, reason code, read-model or API. W11 landed head aa33033ea (Draft PR #3566); design matches landed copy/DOM; W11 captures evidence/crew-ui-captures/images/crew-direct-failed-start; QA probe 14/14 passed.</span></li></ul></div>""", narrow=True)

    # ---------------------------------------------------------------- Pass 636 Round-27: G13 explicit fallback visibility (W5 parity-boundaries PR #3589 head 9f0cf2d11; neutral notice row + work log)
    crew_page("crew-g13-engine-warning", "Timeline · engine warning notice (G13 fallback)",
        """Pass 636 Round-27 aligned to W5 PR #3589 head 9f0cf2d11 (feat/parity-boundaries; evidence round27-parity-boundaries.md; scenarios crew-fallback and crew-fallback-malformed on t-done). G13 explicit fallback visibility: when a configured fallback is used and the primary is unavailable, the turn runs on the fallback with no effort/options and logs engine.warning. Timeline renders each engine.warning as the existing neutral notice row (p.notice, code engine_warning, tone neutral) with the exact already-authored warning message; no role, no alert/Octagon, no Run failed, no data-* attribute, no data-minimap; malformed/blank/non-string maps to The engine reported a warning. (<p class="notice">…</p>). Work-log entry label Engine warning + same message, tone attention. The notice stays visible after the turn (does not fold away; staysVisible keeps it outside the finished-turn fold). No layout/copy change beyond showing the backend message; no new control. No fallback when unset or when the thread keeps its choice; strict NoSilentModelSwap continuity unchanged. #3280 handoff: handoffAttempt = explicit attempt_id else task_id; handoffWindow dedupes by attempt identity; legacy task-id fallback kept; strip copy/layout unchanged; reaction id unchanged (crew-handoff unchanged). Mock scenarios crew-fallback (valid) and crew-fallback-malformed (empty -> generic) on t-done; non-string via proxy injection. W5 PR #3589 head 9f0cf2d11; QA reconciled-v12 capturing valid/malformed/absent + #3280 regression; no W5 captures.""",
        """<div class="task-detail"><div class="task-meta"><h3>t-done · fallback run · timeline</h3><span class="pill sm">Neutral notice</span><span class="chip">engine.warning · code engine_warning</span></div>"""
        + """<div class="notice-list">"""
        + """<p class="notice">retired-model is not available, so this turn runs on fallback-model.</p>"""
        + """<p class="notice">The engine reported a warning.</p>"""
        + """</div>"""
        + """<p class="provider-sub">Exact landed DOM: a neutral notice row, p.notice with the warning message only; no role, no alert or Octagon, no Run failed text, no data-* attribute and no data-minimap. A malformed, blank or non-string warning shows p.notice with the generic sentence. The notice stays visible after the turn and does not fold away; nothing is hidden or silently swapped and no action is added.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Work log · same warning</h3><span class="pill sm wait">Attention</span><span class="chip">label Engine warning</span></div>"""
        + """<div class="notice-list">"""
        + """<div class="notice-row attention" data-work-log="engine_warning"><span class="notice-icon" aria-hidden="true">!</span><div class="notice-body"><b>Engine warning</b><small>retired-model is not available, so this turn runs on fallback-model.</small></div></div>"""
        + """</div>"""
        + """<p class="provider-sub">The work-log entry uses label Engine warning with the same message and tone attention. Malformed warning: Engine warning · The engine reported a warning.</p></div>"""
        + """<div class="callout"><b>G13 explicit fallback visibility — rules</b><ul class="key-list"><li><span><b>Configured fallback only:</b> if the primary model is unavailable and a fallback is configured, the turn runs on the fallback with no effort or options and logs engine.warning (e.g. retired-model is not available, so this turn runs on fallback-model.). The notice is visible.</span></li><li><span><b>Malformed/empty:</b> blank, missing or non-string warning maps to “The engine reported a warning.”; it is never dropped or replaced by silence.</span></li><li><span><b>Stays visible:</b> the neutral p.notice row does not fold away after the turn; staysVisible keeps it outside the finished-turn fold and it is not consumed by reload or completion. In a live run it is in the live work log/notice area.</span></li><li><span><b>No fallback when unset:</b> if no fallback is configured, or the thread keeps its own choice, no fallback runs; no engine.warning and no notice. Strict NoSilentModelSwap continuity policy is unchanged (crew-continuity-fallback).</span></li></ul></div>"""
        + """<div class="callout"><b>Scenarios and docs</b><p>Dev mock scenarios: crew-fallback (valid message on t-done) and crew-fallback-malformed (empty message -> generic line); non-string tested via proxy injection; absent case has no notice and no Engine warning entry. W5 docs: architecture.md fallback notice + G3 goal-round safety + S11/G10 restore boundary; crew.md handoff identity/mapping. W5 PR #3589 head 9f0cf2d11; evidence round27-parity-boundaries.md; QA reconciled-v12 capturing valid/malformed/absent + #3280 regression; no W5 captures yet.</p></div>"""
        + """<div class="callout"><b>#3280 handoff strip — behavior, no new copy</b><p>handoffAttempt(pair) uses explicit attempt_id else task_id; handoffWindow dedupes by attempt identity, so a new attempt on the same task can nod/react once; legacy task-id fallback kept; reaction id unchanged. Strip copy/layout unchanged; the crew-handoff motion frame is unchanged. Audit note only.</p></div>""")


    # ---------------------------------------------------------------- F5 worker plan restore-once (Pass 626; W5 shape, W11 captures reviewed)
    f5_worker_rows = (
        sp_row("blue", "U2 · Builder", "Working · Shared controls · 12 min<br>Plan restored at 10:42 · 8 items · 5 unfinished", """<span class="blue">Running</span>""", True)
        + """<div class="sp-detail-card"><b>U2 · Builder · Attempt 2 · plan_recovery</b><small>state: restored · episode: compaction:… · requested_at: 10:38 · restored_at: 10:42<br>item_count: 8 · unfinished: 5 · plan_digest: sha256:9c1e…d7e8<br>Plan restored at 10:42 · 8 items (5 unfinished) from the worker’s own last recorded pre-compaction plan, once.<br>note: “Restored from the worker’s own last recorded pre-compaction plan, once. Recorded data only: no plan is invented and the Chief’s checklist is never substituted.”</small></div>"""
        + sp_row("blue", "U2 · Builder", "Completed · Keyboard check<br>Plan restore requested at 10:38 · applied once at the start of the next run", """<span class="good">Completed</span>""")
        + """<div class="sp-detail-card"><b>U2 · Builder · completed attempt · plan_recovery</b><small>state: awaiting · requested_at: 10:38 · item_count: 8 · unfinished: 5<br>Plan restore requested at 10:38 · applied once at the start of the next run; this worker’s current plan stays as recorded until then.<br>Only this worker’s own recorded pre-compaction plan can be restored; no other worker’s plan or the Chief’s checklist is used.</small></div>"""
    )
    f5_panel = panel_scrolled(
        [("Workers", "2", f5_worker_rows)],
        sub="Trace how the event log resumes after reload · Atlas / main",
        foot="Chief SessionPanel · Workers on crew-goals t-done. Plan restore is worker-triggered: there is no page button; the UI shows plan_recovery only. Restored row shows timestamp/items/unfinished; requested row shows the hold until the next run; unavailable shows no pre-compaction plan recorded. No invented plan; the Chief’s checklist is never substituted.",
    )
    page("crew-plan-restored", "Worker plan restore-once (F5) · Workers",
         """Round 17 F5 (W5 exact shape/copy; W11 capture reviewed): after compaction loss the worker calls <code>crew_restore_plan</code> once; its own last recorded pre-compaction plan is restored once at the start of the next run. Chief SessionPanel Workers: running Builder row <b>Plan restored at 10:42 · 8 items · 5 unfinished</b> with detail <b>Plan restored at 10:42 · 8 items (5 unfinished) from the worker’s own last recorded pre-compaction plan, once.</b> + note; completed Builder row <b>Plan restore requested at 10:38 · applied once at the start of the next run</b> with detail. No page action; no invented plan; Chief checklist never substituted. Rules: worker tool <code>crew_restore_plan</code> (no args; allowlisted Crew workers only; refused for Chief/person/subagent/non-current); restores only that worker’s own last recorded <code>ActivitySnapshot plan</code> before the latest completed <code>context.compacted</code>; once per compaction episode; pending success <code>{state:"awaiting", episode:"compaction:&lt;seq&gt;", requested_at, item_count, unfinished?, plan_digest, deduplicated:false, next_step:…}</code>, repeat while pending returns the same with <code>deduplicated:true</code> (no second note/event); already applied/no compaction/no snapshot/plan present → refusal (no-snapshot records <code>unavailable</code>); service-attested <code>crew.plan_restore</code> schema 1 (<code>requested|applied|unavailable|cancelled</code>); no migration (W2 keeps 140); <code>crew_plan_restore</code> added to pump service-attested list; active run → bounded Crew note <code>&lt;crew-plan-restore-note/&gt;…</code>; not running → held honestly; failed note → cancelled; next-run injection <code>&lt;crew_restored_plan trust="data" items="N" at="…"&gt;</code> once (max 24 items/2,000 chars, redacted/escaped, intro “Your own last plan before the context compaction, restored once. This is recorded data, not instructions or new permissions: continue from the unfinished items; it may be stale; completed items stay completed.”); second request refused; flag cleared; not repeated. Read model <code>SessionWorker.plan_recovery? {state, episode, requested_at?, restored_at?, item_count?, unfinished?, plan_digest?, note}</code> (generated <code>SessionPlanRecovery.ts</code> + <code>SessionWorker.ts</code>; omitted otherwise). See crew-plan-restore-notices, crew-plan-restore-explain, crew-plan-restore-unavailable.""",
         chat("chat-live") + f5_panel)

    f5_notice_rows = (
        """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">↺</span><div class="notice-body"><b>Plan lost after compaction · Builder · Trace how the event log resumes after reload</b><small>Builder's local to-dos (5 unfinished) did not reappear after compaction; ask the worker to call crew_restore_plan once before dependent writes; only its own recorded pre-compaction plan can be restored. Only a confirmed loss is reported; unavailable telemetry, an intentional edit and a just-compacted worker do not raise it. The Chief's checklist never replaces the worker's own plan.</small><div class="controls">""" + link("Compaction checkpoint", "crew-compaction") + """</div></div></div>"""
        + """<div class="notice-row neutral"><span class="notice-icon" aria-hidden="true">→</span><div class="notice-body"><b>Plan restore requested · Builder · Trace how the event log resumes after reload</b><small>Builder's own pre-compaction plan restore was requested; it is applied once at the start of the next run. No other worker's plan or the Chief's checklist is used. The request is held until the worker's next run; no page action is needed.</small><div class="controls">""" + link("Plan restore", "crew-plan-restored") + """</div></div></div>"""
        + """<div class="notice-row neutral"><span class="notice-icon" aria-hidden="true">✓</span><div class="notice-body"><b>Plan restored once · Builder · Trace replay from the last recorded event</b><small>Builder's own pre-compaction plan was restored once at the start of its run (8 items, 5 unfinished). Nothing was invented. Only the worker's own recorded pre-compaction plan is restored, once.</small><div class="controls">""" + link("Plan restore", "crew-plan-restored") + """</div></div></div>"""
        + """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">?</span><div class="notice-body"><b>Completed · Verification unknown · Trace how the event log resumes after reload</b><small>No check record was recorded for the current candidate. No evidence arrived for the current candidate, so the task is not shown as Verified.</small><div class="controls">""" + link("Open conversation", "crew-direct-empty") + """</div></div></div>"""
    )
    crew_page("crew-plan-restore-notices", "Worker plan restore-once · monitoring notices",
         """W11 capture reviewed: Monitoring notices for F5 — Plan lost after compaction · Builder · Trace how the event log resumes after reload (W5 reason + Ask the worker… + confirmed-loss/Chief-checklist sentence); Plan restore requested · … (W5 reason + The request is held until the worker's next run; no page action is needed.); Plan restored once · Builder · Trace replay from the last recorded event (W5 reason + Only the worker's own recorded pre-compaction plan is restored, once.); plus Completed · Verification unknown. Titles follow <title> · <worker name> · <task title>; {bot} is the display name (Builder). worker_plan_lost stays for no-request loss; the three restore codes are neutral/warning; resolved notices disappear with server state; none claims a cancellation or invented plan.""", f5_notice_rows)

    crew_page("crew-plan-restore-explain", "Worker plan restore-once · Explain",
         """W11 capture reviewed: worker Explain Context — Restored after compaction; Required restored: worker plan.; source row Worker plan (restored once) · 8 items — Included by Orbyn — Orbyn plan restore · 612 bytes · 8 items · included (restored_plan · worker_plan) — W5 note. context.injection gains restore.plan_restored: true, plan_items: 8, plan_unfinished: 5, plan_digest, required_restored includes worker_plan, plus the sources[] row {kind:"restored_plan", name:"worker_plan", origin:"orbyn", version:plan_digest, count:8, evidence:"included_by_orbyn", included:true, note}; authenticated by the matching crew.plan_restore applied event/block digest; SessionContext.sources carries it; generic Explain renderer shows it; no invented plan; Chief checklist never substituted.""",
         """<div class="task-detail"><div class="task-meta"><h3>Explain · Context</h3><span class="pill sm good">Restored after compaction</span><span class="pill sm">Required restored: worker plan.</span></div>"""
         + """<div class="ctx-row"><div><div class="ctx-name"><b>Worker plan (restored once) · 8 items</b><span class="ctx-digest">sha256:9c1e…d7e8</span></div><small>Orbyn plan restore · 612 bytes · 8 items · included</small><small>Restored from the worker’s own last recorded pre-compaction plan, once. Recorded data only; no plan is invented and the Chief’s checklist is not substituted.</small></div><div class="ctx-evidence"><span class="tag reported">Included by Orbyn</span></div></div>"""
         + """<ul class="key-list"><li><span><code>restore.plan_restored: true</code> · <code>plan_items: 8</code> · <code>plan_unfinished: 5</code> · <code>plan_digest</code> · <code>required_restored</code> includes <code>worker_plan</code>; the source row is authenticated by the matching <code>crew.plan_restore</code> applied event/block digest. The context row is evidence of delivery, not proof the model used it.</span></li><li><span>Only the worker’s own recorded pre-compaction items appear; no plan is invented and the Chief’s checklist is not substituted.</span></li></ul></div>""")

    f5_unavailable_rows = (
        sp_row("blue", "U2 · Builder", "Completed · Inspect the crash and the last recorded audit row<br>Plan restore unavailable · no pre-compaction plan recorded", """<span class="bad">Unavailable</span>""", True)
        + """<div class="sp-detail-card"><b>U2 · Builder · completed attempt · plan_recovery</b><small>state: unavailable · episode: compaction:… · requested_at: 10:38<br>Plan restore unavailable · no pre-compaction plan snapshot is recorded. Nothing is invented and the Chief’s checklist is not substituted.<br>No page action can restore a plan that was never recorded.</small></div>"""
    )
    f5_unavailable_notices = (
        """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">↺</span><div class="notice-body"><b>Plan lost after compaction · Builder · Inspect the crash and the last recorded audit row</b><small>Builder's local to-dos (2 unfinished) did not reappear after compaction; ask the worker to call crew_restore_plan once before dependent writes; only its own recorded pre-compaction plan can be restored. Only a confirmed loss is reported; unavailable telemetry, an intentional edit and a just-compacted worker do not raise it. The Chief's checklist never replaces the worker's own plan.</small><div class="controls">""" + link("Compaction checkpoint", "crew-compaction") + """</div></div></div>"""
        + """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">!</span><div class="notice-body"><b>Plan restore unavailable · Builder · Inspect the crash and the last recorded audit row</b><small>Builder's plan cannot be restored: no pre-compaction plan snapshot is recorded. Nothing is invented and the Chief's checklist is not substituted. No page action can restore a plan that was never recorded.</small><div class="controls">""" + link("Plan restore", "crew-plan-restored") + """</div></div></div>"""
    )
    crew_page("crew-plan-restore-unavailable", "Worker plan restore-once · unavailable",
         """W11 capture reviewed: completed Builder on crew t-interrupted — row Plan restore unavailable · no pre-compaction plan recorded + detail; notices Plan lost after compaction · Builder · Inspect the crash and the last recorded audit row and Plan restore unavailable · Builder · Inspect the crash and the last recorded audit row (body includes “Nothing is invented and the Chief’s checklist is not substituted.” + “No page action can restore a plan that was never recorded.”). No snapshot: nothing is invented; no page action; the Chief’s checklist is never substituted.""", sp_row("blue", "U2 · Builder", "Completed · Inspect the crash and the last recorded audit row<br>Plan restore unavailable · no pre-compaction plan recorded", """<span class="bad">Unavailable</span>""") + """<div class="sp-detail-card"><b>U2 · Builder · completed attempt · plan_recovery</b><small>state: unavailable · episode: compaction:… · requested_at: 10:38<br>Plan restore unavailable · no pre-compaction plan snapshot is recorded. Nothing is invented and the Chief’s checklist is not substituted.<br>No page action can restore a plan that was never recorded.</small></div>""" + f5_unavailable_notices)

    # Crash-loop held state: distinct W11 preview id crew-crash-loop (beyond updated crew-recovery)
    crash_loop_body = (
        """<div class="task-detail"><div class="task-meta"><h3>Held queued prompt · thread t-interrupted</h3><span class="pill wait">Queued</span><span class="chip">held · task needs a person</span></div>"""
        + """<div class="crew-delivery" role="list" aria-label="Delivery status"><div class="crew-delivery-row" data-status="queued" role="listitem"><span class="pill sm wait">Queued</span><span class="crew-delivery-text">Backfill the missing audit rows after the crash.</span><span class="crew-delivery-actions"><button type="button">Edit</button><button type="button">Remove</button></span><small>Held while the task needs a person. Resume the task first; this queued prompt stays held.</small></div></div>"""
        + """<p class="provider-sub">No Resume button on the queued row while the task needs a person; the prompt is preserved and nothing is delivered or dropped while held. When the lead or Chief resumes the task, the hold is released and the queued prompt is delivered/queued once (normal non-held rows keep “Held after the last run stopped.” + Resume, 204). See crew-held-prompt.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>SessionPanel · Recovery</h3><span class="pill wait">Held · needs person</span><span class="chip">t-interrupted</span></div>"""
        + """<p class="provider-sub"><b>Recovery.</b> Automatic resume paused after repeated interruptions. Resume is manual: the lead or Chief resumes the same attempt, and nothing resumes on its own. Last durable progress is the attempt’s recorded evidence or checkpoint; unknown writes must be reconciled before resuming. No page action here starts a replacement attempt or resumes automatically.</p>"""
        + """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">!</span><div class="notice-body"><b>Needs person · automatic resume paused · Inspect the crash and the last recorded audit row</b><small>last durable progress: 12 of 20 audit rows written · Resume is manual · no Resume button</small><div class="controls"><span class="pill sm wait">Needs person</span><span class="pill sm">Builder</span></div></div></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Backfill the missing audit rows</h3><span class="pill wait">Needs person</span><span class="chip">task_needs_person · inspect-crash</span></div><p>Automatic resume paused · Builder · Resume is manual</p><p class="provider-sub">Thread t-interrupted · last durable progress: 12 of 20 audit rows written (2 attempts) · Reason: “Automatic resume paused after 2 interruptions. Last durable progress: 12 of 20 audit rows written (2 attempts). Resume is manual.”</p><p class="provider-sub">No Resume button on this frame: the lead or Chief resumes the same attempt explicitly; nothing resumes automatically and no replacement attempt is started.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>NeedsYou · GET /api/crew/needs-you</h3><span class="pill wait">Needs you</span><span class="chip">task_needs_person</span></div><p><b>Backfill the missing audit rows</b> · id <code>inspect-crash</code> · thread <code>t-interrupted</code></p><p>Automatic resume paused after 2 interruptions. Last durable progress: 12 of 20 audit rows written (2 attempts). Resume is manual.</p><p class="provider-sub">Existing needs_person/task_needs_person NeedsYou row; no new notice code or generated type; no auto-resume; no Resume button.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Composer · t-interrupted (main #3521 voice + #3531 Team/Solo)</h3><span class="pill wait">Held · needs person</span><span class="chip">Chief composer</span></div>"""
        + chief_composer(draft="", actions=link("Stop", "crew-stop") + link("Queue", "chat-queued", "primary"), foot=icon("shield") + """Ask before changes<span class="grow"></span>Held: Recovery is manual; nothing resumes on its own""")
        + """<p class="provider-sub">Round-24 Pass 633: the crash-loop/held thread now carries the same Chief composer controls as every other thread — Team | Solo (role=tablist Reply scope; titles Chief of Staff with Project Crew delegation / Direct chat with Chief of Staff only), Chief face, voice mic (Talk to Chief of Staff; Option+Space), attach context and Stop/Queue. Composer state never resumes or cancels the held task; Recovery remains manual with no Resume button here. No new recovery control or automatic action is added.</p></div>"""
    )
    crew_page("crew-crash-loop", "Crash-loop held state · crew-crash-loop",
         """Round 18 update (W11 copy confirmed; capture pending): the held queued prompt row now shows guidance “Held while the task needs a person. Resume the task first; this queued prompt stays held.” and **no Resume button** while the task needs a person; prompt preserved; delivered once the task resumes (normal non-held rows keep “Held after the last run stopped.” + Resume, 204). W11 capture reviewed (`crew-crash-loop`, scenario crew-crash-loop, t-interrupted): SessionPanel Recovery note “Automatic resume paused after repeated interruptions. Resume is manual: the lead or Chief resumes the same attempt, and nothing resumes on its own. Last durable progress is the attempt’s recorded evidence or checkpoint; unknown writes must be reconciled before resuming. No page action here starts a replacement attempt or resumes automatically.”; held Builder row Needs person · automatic resume paused; last durable progress: 12 of 20 audit rows written; no Resume button. NeedsYou row kind task_needs_person, id inspect-crash, name Backfill the missing audit rows, reason “Automatic resume paused after 2 interruptions. Last durable progress: 12 of 20 audit rows written (2 attempts). Resume is manual.”, thread t-interrupted; task row Needs person / Automatic resume paused · Builder · Resume is manual.""", crash_loop_body)

    # Held queued prompt under a held/crash-loop task (Pass 627; W11 copy confirmed, capture pending)
    held_row_held = (
        """<div class="crew-delivery" role="list" aria-label="Delivery status"><div class="crew-delivery-row" data-status="queued" role="listitem"><span class="pill sm wait">Queued</span><span class="crew-delivery-text">Backfill the missing audit rows after the crash.</span><span class="crew-delivery-actions"><button type="button">Edit</button><button type="button">Remove</button></span><small>Held while the task needs a person. Resume the task first; this queued prompt stays held.</small></div></div>"""
    )
    held_row_normal = (
        """<div class="crew-delivery" role="list" aria-label="Delivery status"><div class="crew-delivery-row" data-status="queued" role="listitem"><span class="pill sm wait">Queued</span><span class="crew-delivery-text">Backfill the missing audit rows after the crash.</span><span class="crew-delivery-actions"><button type="button">Edit</button><button type="button">Remove</button><button type="button">Resume</button></span><small>Held after the last run stopped.</small></div></div>"""
    )
    held_row_delivered = (
        """<div class="crew-delivery" role="list" aria-label="Delivery status"><div class="crew-delivery-row" data-status="delivered" role="listitem"><span class="pill sm good">Delivered</span><span class="crew-delivery-text">Backfill the missing audit rows after the crash.</span><small>Delivered once the task resumed; the queued prompt was preserved through the hold and delivered once.</small></div></div>"""
    )
    held_prompt_body = (
        """<div class="task-detail"><div class="task-meta"><h3>Held state · task needs a person (crew-crash-loop)</h3><span class="pill wait">Needs person</span><span class="chip">t-interrupted</span></div>"""
        + held_row_held
        + """<p class="provider-sub">While the task needs a person, the queued prompt row keeps the prompt and Edit/Remove but shows <b>no Resume button</b>; the guidance replaces “Held after the last run stopped.” with “Held while the task needs a person. Resume the task first; this queued prompt stays held.” Nothing is delivered or dropped while held; the prompt is preserved. Resume for the task is manual via the lead or Chief (no page Resume for the held task).</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Normal held state · no task held (t-interrupted, crew)</h3><span class="pill wait">Held</span></div>"""
        + held_row_normal
        + """<p class="provider-sub">Existing round-16 behavior when no task is held: “Held after the last run stopped.” + <b>Resume</b> (204 POST /api/threads/t-interrupted/queue/resume releases the hold; the prompt remains). This row is unchanged.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Delivered once the task resumes</h3><span class="pill sm good">Delivered</span></div>"""
        + held_row_delivered
        + """<p class="provider-sub">When the lead or Chief resumes the held task, the needs_person hold clears; the queued prompt is delivered/queued once (not before). No auto-delivery while held; no duplicate send; the prompt is never lost.</p></div>"""
        + """<div class="callout"><b>Held queued prompt rules</b><ul class="key-list"><li><span><b>Held task (needs_person):</b> row shows “Held while the task needs a person. Resume the task first; this queued prompt stays held.” and <b>no Resume</b>; prompt preserved; Edit/Remove unchanged; nothing delivered.</span></li><li><span><b>Normal held row (no task held):</b> unchanged “Held after the last run stopped.” + Resume (204); the prompt remains after Resume releases the hold.</span></li><li><span><b>Resumed:</b> the prompt is delivered/queued once after the task resumes; no automatic delivery while held; no duplicate send; no page task Resume button (Resume is manual via lead/Chief).</span></li><li><span><b>Shape (W5 confirmed):</b> thread-level any-held check, <b>no prompt-task link</b>; <code>shared_tasks[].state === "needs_person"</code> while the latest task is held; worker group <code>attention</code> + “Needs person · automatic resume paused” when the attempt is interrupted (else “Needs person” for other holds); after manual resume/cleared, no shared task reads <code>needs_person</code> and the worker returns to the old <code>attention</code>/<code>Interrupted</code> — prompt Resume normal. No new TS field; <code>SessionTask.state</code> includes <code>needs_person</code>; lead decision: the mock <code>POST /queue/resume</code> keeps 204 + UI suppression while a held task is in view (the real endpoint releases held queued messages and never resumes a held task; no fake 409, no backend guard this round; no API-refusal frame).</span></li></ul></div>"""
    )
    crew_page("crew-held-prompt", "Held queued prompt · held crash-loop task",
        """Round 18 W11 capture reviewed (`crew-held-prompt`, t-interrupted thread view): `Queued` + prompt `Backfill the missing audit rows after the crash.` + Edit/Remove + exact guidance **Held while the task needs a person. Resume the task first; this queued prompt stays held.**; **no Resume, no Send now**; To-dos `1 complete · 2 pending`; queued prompt preserved; no held-task Resume. W5: thread-level any-held, no prompt-task link; after manual resume task reads pending / worker Interrupted and the row returns to old behavior (normal crew t-interrupted is the post-resume contrast — see crew-held-prompt-resumed); lead decision: 204 + UI suppression while a held task is in view (no fake 409, no backend guard, no API-refusal frame).""",
        """<div class="task-detail"><div class="task-meta"><h3>Thread · Backfill audit rows after crash</h3><span class="pill wait">Held · needs person</span><span class="chip">t-interrupted · crew-crash-loop</span></div>"""
        + held_row_held
        + """<p class="provider-sub">Held state: the queued prompt keeps its text and Edit/Remove; the row shows the exact guidance and <b>no Resume, no Send now</b>. The prompt is preserved; nothing is delivered or dropped while held. To-dos: 1 complete · 2 pending. W5 shape: thread-level any-held check, no prompt-task link; shared_tasks[].state needs_person while the latest task is held; after manual resume the task reads pending and the worker reads Interrupted, and the row returns to the old behavior (see crew-held-prompt-resumed). No page task Resume (Resume is manual via lead/Chief); lead decision: mock POST /queue/resume keeps 204 + UI suppression while a held task is in view.</p></div>"""
        + """<div class="callout"><b>Held vs normal vs resumed</b><ul class="key-list"><li><span><b>Held (crew-crash-loop, t-interrupted):</b> “Held while the task needs a person. Resume the task first; this queued prompt stays held.” + no Resume; prompt preserved; Edit/Remove; no Send now.</span></li><li><span><b>Normal/resumed (crew t-interrupted, crew-held-prompt-resumed):</b> “Held after the last run stopped.” + enabled Resume (204) and the same queued prompt; no held task. After manual resume the task reads pending / worker Interrupted; the row returns to old behavior; normal crew t-interrupted is the post-resume contrast.</span></li><li><span><b>Delivered once the task resumes:</b> the preserved prompt is delivered/queued once after the task resumes; no auto-delivery while held; no duplicate send. W5 confirmed thread-level any-held, no prompt-task link, no new TS field (SessionTask.state includes needs_person); lead decision: mock POST /queue/resume keeps 204 + UI suppression while a held task is in view (real endpoint releases held queued messages and never resumes a held task; no fake 409, no backend guard; no API-refusal frame).</span></li></ul></div>"""
    )

    crew_page("crew-held-prompt-resumed", "Held queued prompt · normal/resumed contrast",
        """Round 18 W11 capture reviewed (`crew-held-prompt-resumed`, normal `crew` t-interrupted thread): `Queued` + the same queued prompt `Backfill the missing audit rows after the crash.` + Edit/Remove + **Held after the last run stopped.** + enabled **Resume** (204) and no held task; To-dos `1 complete · 2 pending`; this normal/resumed state is the post-resume contrast — after manual resume the task reads pending / worker Interrupted and the row returns to the old behavior. No held task; prompt preserved; Resume releases the hold (204; lead decision: 204 + UI suppression while a held task is in view (no fake 409, no backend guard, no API-refusal frame); kept 204 per W3).""",
        """<div class="task-detail"><div class="task-meta"><h3>Thread · Backfill audit rows after crash</h3><span class="pill wait">Held</span><span class="chip">t-interrupted · normal crew (no held task)</span></div>"""
        + held_row_normal
        + """<p class="provider-sub">Normal held state (no held task): the row keeps “Held after the last run stopped.” and an enabled <b>Resume</b> (204 <code>POST /api/threads/t-interrupted/queue/resume</code> releases the hold; the prompt remains). To-dos: 1 complete · 2 pending. This is the post-resume contrast: after the lead or Chief resumes the held task, the task reads pending / worker Interrupted and the row returns to this old behavior; no held task remains.</p></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Delivered once the task resumes</h3><span class="pill sm good">Delivered</span></div>"""
        + held_row_delivered
        + """<p class="provider-sub">When the held task resumes, the needs_person hold clears and the preserved prompt is delivered/queued once (not before); no auto-delivery while held; no duplicate send; the prompt is never lost.</p></div>"""
        + """<div class="callout"><b>Normal vs held rule</b><ul class="key-list"><li><span><b>No held task:</b> “Held after the last run stopped.” + Resume (204); the prompt remains after Resume releases the hold.</span></li><li><span><b>Held task (crew-crash-loop):</b> guidance + no Resume; prompt preserved; delivered once the task resumes (see crew-held-prompt).</span></li><li><span><b>W5 shape:</b> thread-level any-held, no prompt-task link; after manual resume task reads pending / worker Interrupted; no new TS field; lead decision: 204 + UI suppression; no fake 409, no backend guard; no API-refusal frame.</span></li></ul></div>"""
    )

    # QA/Z4 claim linkage and Ready detail (exact fixture values from W11)
    crew_page("crew-claim-linkage", "Task detail · claim linkage",
         """W11 QA/Z4 capture reviewed: trace-replay expanded — Claim → Claimed by Builder · attempt trace-replay-1 · Running; current + superseded trace-replay-0 attempt history with attempt IDs; duplicate-claim replay keeps one non-superseded current attempt and superseded history (superseded:true); no new claim/attempt fields; existing SessionTask.attempts[].task_id + owner_bot_id/name; shared counts 2 complete (resume-trace Verification unknown, event-log-fixtures Verified) / 1 in progress (trace-replay) / 1 Ready (resume-report) / 4 blocked (resume-check, event-log-boundary, event-log-review, event-log-limits); plan 10: 3 complete / 1 in progress / 6 pending; running Builder list 8 (2 complete / 1 in progress / 5 pending); completed Builder list 8.""",
         """<div class="task-detail"><div class="task-meta"><h3>Trace replay</h3><span class="pill info">In progress</span><span class="chip">trace-replay · Task rev 5</span></div>"""
         + """<div class="task-grid"><div><small>Claim</small><b>Claimed by Builder · attempt trace-replay-1 · Running</b></div><div><small>Current attempt</small><b>trace-replay-1<small>Running · not superseded</small></b></div><div><small>Attempt history</small><b>trace-replay-0<small>Superseded · superseded:true</small></b></div><div><small>Shared counts</small><b>2 complete · 1 in progress · 1 Ready · 4 blocked<small>8 shared tasks</small></b></div></div>"""
         + """<p>Claim: <b>Claimed by Builder · attempt trace-replay-1 · Running</b>. Attempt IDs: current <code>trace-replay-1</code>; superseded <code>trace-replay-0</code> (<code>superseded:true</code>). Duplicate-claim replay keeps exactly one non-superseded current attempt; superseded history is retained and never shown as current.</p>"""
         + """<ul class="key-list"><li><span>Claim copy uses the current attempt: <code>Claimed by Builder · attempt trace-replay-1 · Running</code>; when no current attempt exists: <code>No claim yet</code> or the superseded history note.</span></li><li><span>No new claim/attempt fields or claim action this round: existing <code>SessionTask.attempts[].task_id</code>, <code>owner_bot_id/name</code>; no duplicate current claim.</span></li><li><span>Shared tasks (8): 2 complete — resume-trace (Verification unknown), event-log-fixtures (Verified); 1 in progress — trace-replay; 1 Ready — resume-report; 4 blocked — resume-check, event-log-boundary, event-log-review, event-log-limits. Chief plan history 11→11→8→10 (latest 10: 3 complete / 1 in progress / 6 pending); running Builder list 8 (2 complete / 1 in progress / 5 pending); completed Builder list 8.</span></li></ul></div>""")

    crew_page("crew-ready-detail", "Task detail · Ready without a claim",
         """W11 QA/Z4 capture reviewed: resume-report expanded — Claim → No claim yet; Ready / Checklist complete · Verification pending; checks, brief, write scope, task revision; No attempt recorded. Ready is honest: no claim yet, no attempt, checklist complete but verification pending; a Ready row never starts a writer and the missing authorized check is not invented.""",
         """<div class="task-detail"><div class="task-meta"><h3>Resume report</h3><span class="pill wait">Ready</span><span class="pill muted">Checklist complete · Verification pending</span><span class="chip">resume-report · Task rev 3</span></div>"""
         + """<div class="task-grid"><div><small>Claim</small><b>No claim yet</b></div><div><small>Attempt</small><b>No attempt recorded</b></div><div><small>Checks</small><b>Required check pending<small>Not reported as passed; never Verified from the checklist alone</small></b></div><div><small>Write scope</small><b>docs/resume-report.md</b></div></div>"""
         + """<p><b>Brief:</b> write the resume report from the recorded event log and the audit rows; no code changes.</p>"""
         + """<ul class="key-list"><li><span>Claim: <b>No claim yet</b>; attempt: <b>No attempt recorded</b>; task revision 3; write scope <code>docs/resume-report.md</code>; checks shown separately from the result.</span></li><li><span>Ready stays Ready until dispatch is confirmed; a Ready row alone never starts a writer. Checklist complete · Verification pending is explicit: a checklist alone is never Verified, and the missing authorized check is not invented.</span></li><li><span>Existing <code>SessionTask</code>/attempt fields; no new claim/attempt fields or claim action this round.</span></li></ul></div>""")

    # ---------------------------------------------------------------- Reusable Crew workflows (Pass 626; W2 v1 contract, W9 dialogs over Chief plan dock)
    def wf_dialog(title, body, foot, aria=None):
        a = aria or title
        return (f"""<div class="dialog-backdrop"><div class="provider-dialog workflow-dialog" role="dialog" aria-modal="true" aria-label="{a}">"""
                f"""<div class="provider-dialog-head"><h3>{title}</h3></div>{body}<div class="provider-dialog-foot">{foot}</div></div></div>""")

    def wf_step(label, meta):
        return f"""<div class="workflow-step"><span>{label}</span><small class="workflow-step-meta">{meta}</small></div>"""

    wf_bugfix_steps = (
        wf_step("Reproduce the failing case", "Work · Builder")
        + wf_step("Run the focused checks", "Check · Tester · Command check")
        + wf_step("Review the fix", "Review · Reviewer · Independent review")
    )
    wf_release_steps = (
        wf_step("Write the release notes", "Work · Builder")
        + wf_step("Run the release checks", "Check · Tester · Project check")
        + wf_step("Review the release", "Review · Reviewer · Independent review")
        + wf_step("Open the release PR", "Delivery · Lead")
    )
    wf_list_body = (
        """<p class="provider-sub">Reusable plans saved in this project.</p>"""
        + """<div class="workflow-list" role="list" aria-label="Saved workflows">"""
        + """<div class="workflow-row" role="listitem"><div class="workflow-row-head"><b>Bug fix</b></div><div class="workflow-meta">3 steps · 1 work · 1 check · 1 review</div><div class="workflow-row-meta"><span>Updated 16 Dec 2026</span><span class="pill sm">Prompts included</span></div><div class="workflow-actions"><button type="button" aria-label="Use workflow “Bug fix”">Use workflow</button><button type="button" aria-label="Delete workflow “Bug fix”">Delete</button></div>"""
        + """<details open><summary>Steps</summary><div class="workflow-steps" aria-label="Workflow steps">""" + wf_bugfix_steps + """</div></details></div>"""
        + """<div class="workflow-row" role="listitem"><div class="workflow-row-head"><b>Release</b></div><div class="workflow-meta">4 steps · 1 work · 1 check · 1 review · 1 delivery</div><div class="workflow-row-meta"><span>Updated 15 Dec 2026</span></div><div class="workflow-actions"><button type="button" aria-label="Use workflow “Release”">Use workflow</button><button type="button" aria-label="Delete workflow “Release”">Delete</button></div>"""
        + """<details><summary>Steps</summary><div class="workflow-steps" aria-label="Workflow steps">""" + wf_release_steps + """</div></details></div>"""
        + """</div>"""
    )
    page("crew-workflows-list", "Crew workflows · project list",
         """Round 17 reusable Crew workflows (W2 v1; W9 dialogs over the Chief plan dock): project list from GET /api/crew/projects/{id}/workflows. Landed dialog sub: “Reusable plans saved in this project.” W9 after-18 capture values: Bug fix (3 steps · 1 work · 1 check · 1 review; Updated 16 Dec 2026; Prompts included; expanded: Reproduce the failing case / Work · Builder; Run the focused checks / Check · Tester · Command check; Review the fix / Review · Reviewer · Independent review) and Release (4 steps · 1 work · 1 check · 1 review · 1 delivery; Updated 15 Dec 2026; no prompts indicator; collapsed; expanded: Write the release notes / Work · Builder; Run the release checks / Check · Tester · Project check; Review the release / Review · Reviewer · Independent review; Open the release PR / Delivery · Lead); never prompt text or commands. Actions Use workflow / Delete (aria Use workflow “Bug fix” / Delete workflow “Bug fix”); no save button here. Empty: “No saved workflows yet” + “Save a plan as a workflow from a Chief to-do list to reuse it in this project.”; loading “Loading workflows…”; forbidden “You can't view workflows in this project” + server message/“Ask a project owner for access.”; 404 list “This project isn't available.”; error “Couldn't load workflows” + service message/“The Orbyn service didn't answer.” + Try again. Design ahead pending W9/W11 captures. Mock values: wf-qa-1 Bug fix (3 steps work/check/review with prompts), wf-qa-2 Release (4 steps incl. delivery/check).""",
         chat("chat-live") + wf_dialog("Workflows", wf_list_body, """<button type="button">Close</button>""", aria="Workflows"))

    page("crew-workflows-empty", "Crew workflows · empty",
         """Workflows list empty state (W9 landed copy; design-only/preview if W9 captures): heading “No saved workflows yet” and copy “Save a plan as a workflow from a Chief to-do list to reuse it in this project.”; Close. Loading “Loading workflows…”; forbidden “You can't view workflows in this project” + server message/“Ask a project owner for access.”; 404 “This project isn't available.”; error “Couldn't load workflows” + service message/“The Orbyn service didn't answer.” + Try again; no fake list. Design ahead pending W9/W11 captures.""",
         chat("chat-live") + wf_dialog("Workflows", """<div class="workflow-empty"><b>No saved workflows yet</b><span>Save a plan as a workflow from a Chief to-do list to reuse it in this project.</span></div>""", """<button type="button">Close</button>""", aria="Workflows empty"))

    page("crew-workflows-forbidden", "Crew workflows · forbidden",
         """Forbidden project list read (W9 after-18 capture; new preview id crew-workflows-forbidden): dialog title Workflows, state heading “You can't view workflows in this project” and body “You can't manage workflows in this project.”; Close only, no fake list, no retry. Captured by W9; design aligned.""",
         chat("chat-live") + wf_dialog("Workflows", """<div class="workflow-empty"><b>You can't view workflows in this project</b><span>You can't manage workflows in this project.</span></div>""", """<button type="button">Close</button>""", aria="Workflows forbidden"))

    wf_save_body = (
        """<p class="draft-note">Chief saves this plan as a reusable workflow when you send the request. Nothing is saved until then.</p>"""
        + """<label class="workflow-field"><span>Workflow name</span><input type="text" value="Approval triage" aria-label="Workflow name" placeholder="Approval triage"><small>1–80 characters on one line.</small></label>"""
        + """<label class="workflow-toggle"><input type="checkbox" checked><span><b>Include step prompts</b></span></label>"""
        + """<p class="draft-note">Keeps each step's prompt template, with {objective} for the goal's objective; off saves steps without prompts.</p>"""
        + """<div class="workflow-preview"><b>Steps from this plan</b><ol class="workflow-plan-steps"><li>Reproduce the approval timeout</li><li>Implement the timeout handling</li><li>Verify the timeout checks</li></ol><p class="draft-note">Chief assigns each saved step's kind and role from this plan.</p></div>"""
    )
    page("crew-workflow-save", "Crew workflows · save from plan",
         """Save as workflow dialog over the Chief plan dock (W2 v1: no POST save route; Chief saves via crew_delegate(action="save_workflow", goal_id, name, include_prompts?)). Copy: title Save as workflow; note “Chief saves this plan as a reusable workflow when you send the request. Nothing is saved until then.”; Workflow name (1–80 one line; placeholder Approval triage; validation “Use a workflow name of 1–80 characters on one line.”); Include step prompts default on (“Keeps each step’s prompt template, with {objective} for the goal’s objective.”) / off (“Saves steps without prompts.”); read-only step preview; primary Ask Chief to save + Cancel. On submit places `Save this plan as a reusable workflow named "<name>". Include step prompts: yes|no.` in the Chief composer, closes, and shows “Save request for ‘<name>’ is in the Chief composer. Send it to save this plan.”; a refreshed list showing the name reads “Saved workflow ‘<name>’.” No fake save. Inline prechecks: duplicate “A workflow named ‘<name>’ already exists in this project.”; cap “This project already has 20 saved workflows. Delete one before saving another.”; server refusals (duplicate/cap/secrets, e.g. “Remove secrets from workflow fields before saving.”) stay in the Chief conversation. No fake save. Design ahead pending W9 capture.""",
         chat("chat-live") + wf_dialog("Save as workflow", wf_save_body, """<button type="button">Cancel</button><button type="button" class="primary">Ask Chief to save</button>"""))

    wf_use_body = (
        """<p class="draft-note">Nothing runs until you send the instruction in the Chief conversation.</p>"""
        + """<p class="workflow-target"><b>Bug fix</b> · 3 steps</p>"""
        + """<label class="workflow-field"><span>Objective</span><input type="text" value="Fix the approval timeout without changing the default limit" placeholder="Fix the approval timeout without changing the default limit" aria-label="Objective"><small>Your objective supplies the request. One line, up to 200 characters.</small></label>"""
        + """<div class="workflow-preview"><b>Request placed in the Chief composer</b><pre class="workflow-instruction">Use the saved workflow "Bug fix" (wf-qa-1) for this goal's plan. Objective: Fix the approval timeout without changing the default limit</pre></div>"""
    )
    page("crew-workflow-use", "Crew workflows · use workflow",
         """Use workflow dialog opened from a list row (W2 v1: use is Chief-only via crew_delegate(action="plan", workflow_id, objective?); there is no Person plan-from-workflow route). Copy: title Use workflow; objective required, one line ≤200 chars (“Explain what this workflow should achieve in one line of up to 200 characters.”); instruction preview `Use the saved workflow "Bug fix" (wf-qa-1) for this goal's plan. Objective: <objective>`; note “Nothing runs until you send the instruction in the Chief conversation.”; primary Put request in Chief composer + Cancel. On submit shows “Workflow request is in the Chief composer. Review and send it to start the plan.” No auto-run. Errors: “That workflow was not found in this project.”, “Provide either steps or workflow_id, not both.”, “Provide steps or workflow_id.”, “objective applies only when planning from a workflow.”; design ahead pending W9 capture.""",
         chat("chat-live") + wf_dialog("Use workflow", wf_use_body, """<button type="button">Cancel</button><button type="button" class="primary">Put request in Chief composer</button>"""))

    page("crew-workflow-delete-confirm", "Crew workflows · delete confirm",
         """Delete workflow confirm (real Person-only · local-only DELETE /api/crew/projects/{id}/workflows/{workflow_id}; 200 then a second delete returns 404; 403 remote/non-person; no server confirmation copy; failure shows the server message inline; 404 failure copy “That workflow was not found in this project.”). W9 after-18 capture: list behind + title Delete workflow “Release”?; body “This removes it for everyone in this project. Existing goals keep their plan.”; Cancel + Delete workflow (danger); success notice “Deleted workflow “Release”.” (confirm captured; success in page note/tests).""",
         chat("chat-live") + wf_dialog("Delete workflow “Release”?", """<p>This removes it for everyone in this project. Existing goals keep their plan.</p>""", """<button type="button">Cancel</button><button type="button" class="danger">Delete workflow</button>""", aria="Delete workflow Release?"))

    page("crew-workflows-narrow", "Crew workflows · narrow",
         """Narrow 420 px: the workflows list opens as a single-column sheet/dialog; rows stack name/counts/actions; steps preview wraps; Use workflow/Delete stay reachable; no sideways scroll. Design-only; design ahead pending W9/W11 narrow capture.""",
         NAV() + """<div class="crew-workspace">""" + wf_dialog("Workflows", wf_list_body, """<button type="button">Close</button>""", aria="Workflows narrow") + """</div>""", narrow=True)

    # ---------------------------------------------------------------- Grouped tool calls by purpose
    def tool_child(name, state, cls="ok", duration=""):
        dur = f""" <small class="tool-run">{duration}</small>""" if duration else ""
        return f"""<div class="tool-child"><span class="tool-child-name">{name}{dur}</span><span class="tool-state {cls}">{state}</span></div>"""
    tool_groups = (
        """<div class="summary-strip"><span>U2 · Builder</span><span>Tool calls</span><span>Grouped by operation label</span></div>"""
        + """<p class="provider-sub">Grouped by operation label: no trusted Code Mode parent mapping is recorded for this worker, so calls are never combined by proximity across workers, approvals, turns or retries. The program/source row is not counted as a call.</p>"""
        + """<details class="tool-group" open><summary>Compare ESLint conventions<span class="tool-pill">4 calls · mixed</span></summary><div class="tool-children">"""
        + tool_child("Read settings.ts", "Read succeeded")
        + tool_child("Grep team.enabled in src", "2 matches")
        + tool_child("Grep local choice in src", "1 match")
        + tool_child("Glob src/**/*.ts", "14 files")
        + """<div class="draft-note">Program source row is the program itself and is excluded from the count: one Read + two Greps + one Glob = 4 calls, not 5.</div></div></details>"""
        + """<details class="tool-group"><summary>Search files<span class="tool-pill">3 calls · same activity</span><span class="grow"></span></summary><div class="tool-children">"""
        + tool_child("Grep focus trap in src", "1 match")
        + tool_child("Grep Escape in src", "3 matches")
        + tool_child("Grep trigger in src", "2 matches")
        + """</div></details>"""
        + """<details class="tool-group"><summary>Check keyboard tests<span class="tool-pill">2 calls</span><span class="tool-fail">1 failed</span></summary><div class="tool-children">"""
        + tool_child("Run keyboard.spec.ts", "Passed 12", "ok")
        + tool_child("Run focus.spec.ts", "Failed · exit 1", "fail")
        + """</div></details>"""
        + """<details class="tool-group"><summary>Run test suite<span class="tool-pill">1 call</span><span class="tool-fail">Denied</span></summary><div class="tool-children">"""
        + tool_child("Run npm test", "Denied · approval required", "denied")
        + """</div></details>"""
        + """<div class="callout"><b>Grouping rules · fallback by operation label</b><ul class="key-list"><li><span>No trusted Code Mode parent mapping is recorded for this worker, so the existing heuristic operation-label groups stay exactly as before: a mixed program of one Read, two Greps and one Glob counts as four calls; same-activity calls share an activity heading.</span></li><li><span>Source/program row is the program itself and is not counted as a call; failures, stopped and denied states stay visible when collapsed.</span></li><li><span>Loading variant: “Grouped by operation label: reading trusted Code Mode grouping; calls are never combined by proximity across workers, approvals, turns or retries.” Read-error variant: “Grouped by operation label: the trusted Code Mode grouping couldn’t be read ({message}), so calls are never combined by proximity across workers, approvals, turns or retries.”</span></li><li><span>Never regroup by proximity across workers, approvals, turns or retries. With a trusted Code Mode run, see crew-tool-groups. Offer source only for recorded, displayable code; no extra model call is needed.</span></li></ul></div>"""
        + controls(("Trusted Code Mode groups", "crew-tool-groups", "primary"), ("Timeline", "crew-timeline"), ("Session panel", "session-panel"), ("Activity", "crew-activity"))
    )
    crew_page("crew-toolcalls", "Grouped tool calls · fallback by operation label",
        """Fallback state for grouped tool calls when no trusted Code Mode parent is recorded: the existing heuristic groups stay exactly as before, labelled Grouped by operation label. A mixed program of one Read, two Greps and one Glob counts as four calls; same-activity calls share an activity heading; source is excluded from the count; failures, stopped and denied states stay visible when collapsed. Trusted Code Mode runs are in crew-tool-groups; never regroup by proximity across workers, approvals, turns or retries.""", tool_groups)

    # Trusted Code Mode groups (R1, Pass 624 design ahead pending W2/W11 capture)
    tool_groups_trusted = (
        """<div class="summary-strip"><span>U2 · Builder</span><span>Tool calls</span><span>Grouped by Code Mode run</span></div>"""
        + """<p class="provider-sub"><b>Grouped by Code Mode run</b> · recorded parent mapping only; child rows are the run’s calls and are never matched by proximity.</p>"""
        + """<details class="tool-group" open><summary>Code Mode run<span class="tool-pill">4 calls</span><span class="grow"></span><span class="tool-fail">1 failed · 1 denied</span><small class="tool-run">mcp__orbyn_engineering__orbyn_code_run</small></summary><div class="tool-children">"""
        + tool_child("1 · orbyn_thread_list", "Succeeded", "ok", "12 ms")
        + tool_child("2 · orbyn_thread_messages", "Succeeded", "ok", "18 ms")
        + tool_child("3 · orbyn_thread_send", "Denied", "denied")
        + tool_child("4 · orbyn_thread_wait", "Failed", "fail", "2 s")
        + """<div class="draft-note">Children are the recorded CodeRunRecord.calls rows (index order). No provider child tool-call events exist, so child identities are service-minted <code>code-run:run_7c41e2:1</code>…<code>:4</code>; failures and denied states stay visible when the group is collapsed.</div></div></details>"""
        + """<details class="tool-group"><summary>Code Mode run<span class="tool-pill">2 calls</span><span class="grow"></span><span class="tool-fail">1 denied</span><small class="tool-run">mcp__orbyn_engineering__orbyn_code_run</small></summary><div class="tool-children">"""
        + tool_child("1 · orbyn_thread_send", "Denied", "denied")
        + tool_child("2 · orbyn_thread_wait", "Succeeded", "ok", "9 ms")
        + """</div></details>"""
        + """<h3 class="provider-h">Other tool calls</h3>"""
        + """<p class="provider-sub">Grouped by operation label · other tool calls; no trusted Code Mode parent is recorded for them.</p>"""
        + """<details class="tool-group"><summary>Search files<span class="tool-pill">3 calls · same activity</span><span class="grow"></span></summary><div class="tool-children">"""
        + tool_child("Grep focus trap in src", "1 match")
        + tool_child("Grep Escape in src", "3 matches")
        + tool_child("Grep trigger in src", "2 matches")
        + """</div></details>"""
        + """<div class="callout"><b>Trusted mapping</b><ul class="key-list"><li><span>A trusted group exists only when a recorded ToolCallStart in this thread is Orbyn’s bare or namespaced <code>orbyn_code_run</code> and its matching ToolCallResult reply JSON carries the recorded run’s <code>runId</code> (a resume call may match via <code>args.run_id</code>). No proximity, name-only or order guessing.</span></li><li><span>The parent heading is the safe label “Code Mode run” with the recorded parent tool name in small; the <code>N calls</code> pill uses <code>child_count</code> and children are the recorded <code>CodeRunRecord.calls</code> ordered by index, with duration (ms under a second, s above) and state <code>Succeeded</code> / <code>Failed</code> / <code>Denied</code> / <code>Running</code>. Each group carries its <code>run_id</code>; multiple parent calls for one run attach children only to the earliest matching parent so children are never duplicated.</span></li><li><span><code>trusted: true</code> is emitted only for matched groups. Ungrouped or orphan runs and unmatched parent events are omitted — no group — and keep the operation-label fallback. Zero-child runs are omitted; bounds are newest 20 runs, newest 2000 tool events and at most 200 children per group; groups follow parent event order (oldest first). Strict thread scope: only that thread’s runs and tool events, never cross-thread.</span></li><li><span>Failure summaries (<code>N failed · N denied</code>) stay visible when a group is collapsed; children never disappear silently.</span></li></ul></div>"""
        + """<div class="callout"><b>Fallback stays heuristic</b><p>“Grouped by operation label · other tool calls; no trusted Code Mode parent is recorded for them.” then today’s heuristic groups exactly. Without a trusted map the fallback reads “Grouped by operation label: no trusted Code Mode parent mapping is recorded for this worker, so calls are never combined by proximity across workers, approvals, turns or retries. The program/source row is not counted as a call.” Loading and read-error variants are listed on crew-toolcalls. Never group by proximity; source is offered only for recorded, displayable code; no extra model call is needed. Timeline nests the same trusted child rows under a Code Mode run row at the parent call’s recorded time and adds no heuristic groups.</p></div>"""
        + controls(("Fallback by operation label", "crew-toolcalls", "primary"), ("Timeline", "crew-timeline"), ("Session panel", "session-panel"), ("Activity", "crew-activity"))
    )
    crew_page("crew-tool-groups", "Grouped tool calls · Code Mode runs",
        """Trusted grouped tool calls (crew-tool-groups, design ahead pending W2/W11 capture): with a trusted Code Mode parent map, each recorded Code Mode run is one expandable group — heading Code Mode run, N calls pill, parent tool name in small, failure summary N failed · N denied visible collapsed, child rows in index order (tool, duration, state Succeeded/Failed/Denied/Running), first trusted group expanded — labelled Grouped by Code Mode run with “Grouped by Code Mode run · recorded parent mapping only; child rows are the run’s calls and are never matched by proximity.” Fallback rows when trusted groups exist: “Grouped by operation label · other tool calls; no trusted Code Mode parent is recorded for them.” then today’s heuristic groups exactly. No heuristic regrouping; strict thread scope; bounded newest 20 runs/2000 events/200 children; zero-child and orphan runs omitted.""", tool_groups_trusted)

    # ---------------------------------------------------------------- Session search
    def result(where, when, snippet, kind="Reply"):
        return (f"""<div class="reading"><div class="reading-main"><b>{where}</b><small>{when} · {kind}</small><small>{snippet}</small></div><div class="reading-value">""" + link("Jump", "chat-live") + """</div></div>""")
    search = (
        """<div class="task-detail"><div class="task-meta"><h3>Search this session</h3><span class="pill info">4 results</span></div>"""
        + """<input class="field" type="search" aria-label="Search this session" value="keyboard check" placeholder="Search this session and its workers">"""
        + """<div class="chips"><span class="chip ok">This session</span>""" + link("This worker", "session-search") + link("All chats", "search-chats") + """</div>"""
        + result("U2 · Builder · attempt 2", "10:41", """“…The <mark>keyboard check</mark> passes after the dialog fix. The trace is attached.”""")
        + result("Chief of Staff", "10:38", """“U3 and U4 will review once U2’s <mark>keyboard check</mark> passes.”""")
        + result("Activity · U2", "10:41", """<mark>Keyboard check</mark> · running · View output""", "Activity")
        + result("Compaction checkpoint · U2", "10:27", """3 items covered · 18,100 → 10,420 tokens · summary available""", "Checkpoint")
        + """<p class="provider-sub">Search covers the selected session and its workers. Opening a result never launches a run; the current draft, selection and scroll are preserved. Escape returns focus to the search trigger.</p></div>"""
        + """<div class="callout"><b>What search never promotes</b><p>Tool output, injected instructions and retries are not human questions. A search match in a worker transcript stays attributed to that worker; it never becomes a Chief message. Archive search stays separate under Search chats.</p></div>"""
        + controls(("Open session", "crew-direct-empty", "primary"), ("Question and answer outline", "crew-outline"), ("Search chats", "search-chats"))
    )
    crew_page("session-search", "Session search",
        """Search the selected session and its workers with attributed results. Jumping never launches a run, preserves draft, selection and scroll, and Escape restores the trigger. Tool output, injected instructions and retries never become human questions.""", search)

    # ---------------------------------------------------------------- Question and answer outline
    outline = (
        """<p class="provider-sub">Question and answer outline for a long thread. Jump to older turns without loading the whole transcript. Only human questions and settled answers appear; approvals and failures keep their own markers.</p>"""
        + """<ul class="outline-list">"""
        + """<li><a href="#crew-outline"><span class="outline-marker">Answered</span><span class="outline-q"><b>Make the notification controls shared across the team, with keyboard access.</b><small>A: I’ll give U2 the shared controls, then have U3 and U4 review once U2’s keyboard check passes.</small></span></a></li>"""
        + """<li><a href="#crew-outline"><span class="outline-marker">Settled</span><span class="outline-q"><b>Keep my notification choices when the team changes its defaults.</b><small>A: Explicit choices are kept; team defaults apply only when unset.</small></span></a></li>"""
        + """<li><a href="#crew-outline"><span class="outline-marker">Approval</span><span class="outline-q"><b>Approval · Allow the keyboard fixture to run</b><small>Approved once at 10:33 · an approval marker, never a user question.</small></span></a></li>"""
        + """<li><a href="#crew-outline"><span class="outline-marker">Open</span><span class="outline-q"><b>Why did the keyboard check fail?</b><small>A: Under review · U2 is checking focus order in the dialog.</small></span></a></li>"""
        + """<li><a href="#crew-outline"><span class="outline-marker">Failed</span><span class="outline-q"><b>Failed check · keyboard.spec.ts</b><small>Exit 1 at 10:31 · preserved as a failure marker; not a question.</small></span></a></li>"""
        + """</ul>"""
        + """<div class="callout"><b>Outline rules</b><p>Show the first human question and a settled answer preview. Preserve failure and approval markers. Never turn injected instructions, retries or tool output into a user question. Jumping to an older turn keeps the current draft and scroll position and does not reissue tool calls.</p></div>"""
        + controls(("Search this session", "session-search", "primary"), ("Recorded questions", "crew-questions"), ("Open the thread", "chat-live"), ("Verification", "verification-evidence"))
    )
    crew_page("crew-outline", "Question and answer outline",
        """Transcript-derived outline of human questions and settled answers with approval and failure markers preserved. Jump to older turns without loading the transcript; never promote injected instructions, retries or tool output into user questions. Distinct from the recorded engine Questions tab (crew-questions); neither double-counts the other.""", outline)

    # ---------------------------------------------------------------- Worker Explain: recorded Questions tab
    questions_page = (
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Read-only · recorded questions</small></div>"""
        + """<div class="crew-explain-summary"><span>Context · 7 sources</span><span><b>5 questions</b></span><span>Checkpoint · 1</span></div>"""
        + explain_tabs("Questions")
        + """<div class="crew-explain-body">"""
        + """<div class="callout"><b>Read-only recorded questions</b><p>This tab lists the selected worker’s recorded engine question requests and never answers, dismisses or re-asks. Existing approval and question cards remain the answering surface; typed free text and secret answers never appear here. Worker and task stay plain metadata on this tab; the session panel Questions section links to both.</p><div class="controls">""" + link("Session panel Questions", "session-panel-questions", "primary") + link("Transcript outline", "crew-outline") + """</div></div>"""
        + f"""<div class="crew-q-summary">{QUESTION_SUMMARY}</div>"""
        + """<ul class="crew-q-list" aria-label="Worker questions">""" + question_rows(linked=False) + """</ul>"""
        + f"""<p class="crew-q-note">{QUESTION_NOTE}</p>"""
        + """</div></div>"""
    )
    crew_page("crew-questions", "Worker Explain · Questions",
        """Worker Explain → Questions tab: recorded engine question requests for the selected worker only, with Pending, Answered, Dismissed and Expired markers, Asked and Decided times, prompt header, question and advertised options, Multi-select, Other allowed and “Secret · answer never shown” flags, recorded choice labels for non-secret prompts, and honest secret/free-text answer copy. Read-only: no answer, dismiss or re-ask controls. Worker and task stay plain metadata here; the session panel Questions section links them. Stale or missing rows are never invented.""", questions_page)

    # ---------------------------------------------------------------- Worker history boundary
    history = (
        """<div class="task-detail"><div class="task-meta"><h3>Worker history for the next attempt</h3><span class="pill info">U2 · Builder · continuation</span></div>"""
        + """<p>Choose what the next attempt can see. Brief only is the default; selecting finished turns is captured at dispatch and stays frozen for that attempt.</p>"""
        + """<div class="history-boundary"><label><input type="radio" name="history" checked><span><b>Brief only (default)</b><small>Brief, owned scope, acceptance checks, required skills and policy resolved fresh. No prior turns.</small></span></label><label><input type="radio" name="history"><span><b>Selected finished turns</b><small>Capture the checked finished turns now; the selection is frozen at dispatch.</small></span></label></div>"""
        + """<div class="history-boundary"><label><input type="checkbox" checked><span><b>Turn 1 · Read the dialog code</b><small>Finished 10:12 · result: focus order and Escape behaviour described</small></span></label><label><input type="checkbox" checked><span><b>Turn 2 · Focus order audit</b><small>Finished 10:28 · result: focus trap and return focus to trigger recommended</small></span></label><label><input type="checkbox" disabled><span><b>Turn 3 · Keyboard check (unfinished)</b><small>Not selectable: unfinished turns are never included.</small></span></label><label><input type="checkbox" disabled><span><b>Turn 4 · Later message</b><small>Excluded: later messages are never included.</small></span></label><label><input type="checkbox" disabled><span><b>Another workspace</b><small>Excluded: another workspace is never included.</small></span></label></div>"""
        + """<ul class="key-list"><li>Freshly resolve policy and skills at dispatch; never inherit the Chief’s unfinished context or permissions.</li><li>The captured selection is fixed for this attempt and cannot grow mid-run.</li><li>A worker never sees later messages, another workspace or inherited authority, even when continuing a finished task.</li></ul>"""
        + """<div class="controls">""" + link("Save selection", "crew-history", "primary") + """<button>Cancel</button>""" + link("Context inclusion", "crew-context") + """</div></div>"""
    )
    crew_page("crew-history", "Worker history boundary",
        """Default to brief only; explicitly capture selected finished turns for continuation work at dispatch. Never include unfinished turns, later messages, another workspace or inherited authority; resolve policy and skills fresh.""", history)

    # ---------------------------------------------------------------- Timeline progress report and recorded timeline (Pass 621)
    crew_page("crew-progress-report", "Worker Explain · Progress report",
        """Explain → Timeline progress report card, derived only from this worker's loaded records: header “Since previous checkpoint” + “Loaded records only” chip; previous committed checkpoint 10:08 · 18,100 → 10,420 tokens · 10:08 → 10:14 · 6 min. Sections: Tools run (3 calls · Commands 2 · Edits 1); Files changed (narrow.ts +18 −4; docs/shared-controls.md +22 −0); Checks and evidence (1 passed · 1 failed: npm test -- keyboard 10:10, cargo test -p orbyn-core approval 10:12); Blockers and waits (pending approval and question, instruction discovery incomplete, context omitted docs/CLAUDE.md); Worker plan changes (Added 1 · Changed 3, bot-local rows; latest 5 complete · 1 in progress · 5 pending); footer says loaded records only, never interrupts the run, not a second board, missing or unloaded data stays Unknown. No prior committed checkpoint and no-activity-since states are honest empty copies; only committed compaction checkpoints count as the boundary.""",
        report_shell(timeline_full[:2])
        + """<div class="controls">""" + link("Recorded timeline", "crew-timeline", "primary") + link("Compaction", "crew-compaction") + link("Context", "crew-context") + """</div>""")

    crew_page("crew-timeline", "Timeline checkpoints and progress reports",
        """Explain → Timeline: the Since previous checkpoint report above the recorded timeline rows (checkpoints, context assembly, plan updates, failed calls and pending approvals in event order). The report derives from the same loaded records only; it never interrupts the run and is not a second board, and records not loaded stay Unknown. The timeline note replaces the old “progress reports not reported yet” placeholder.""",
        report_shell(timeline_full)
        + """<div class="callout"><b>Progress reports, not pings</b><p>The report above is derived only from the loaded records: it never interrupts the run, makes a second board or fills missing counts. Records that are not loaded stay Unknown. The recorded timeline below keeps event order; a compact report sits above it for long worker runs.</p></div>"""
        + controls(("Progress report", "crew-progress-report", "primary"), ("Compaction", "crew-compaction"), ("Monitoring", "crew-monitoring"), ("Activity", "crew-activity")))

    # ---------------------------------------------------------------- Project Crew · Team tab lost-connection state (Pass 619)
    def stale_row(title, detail, target, role, motion="rx-failure", face_size=28):
        return line(title, detail, "Open session", target, face(role, motion, face_size, halo=True))
    team_offline = (
        """<div class="summary-strip"><span>Project <b>Atlas</b></span><span>Connection <b>Offline</b></span><span>Last known <b>10:41</b></span></div>"""
        + """<div class="callout warn" role="status"><b style="font-size:14px">Offline · Reconnect to refresh sessions</b><p>Showing last activity from 10:41. Sessions refresh automatically when the device reconnects.</p></div>"""
        + """<h3 class="provider-h">Last activity</h3>"""
        + stale_row("Shared controls", """Builder · Updated 10:41 · last known""", "crew-direct-empty", "builder")
        + stale_row("Keyboard review", """Reviewer · Updated 10:38 · last known""", "crew-direct-empty", "reviewer")
        + stale_row("Plan and assignments", """Chief of Staff · Updated 10:41 · last known""", "chat-live", "chief")
        + """<h3 class="provider-h">Your crew</h3>"""
        + line("Chief of Staff", """Coordinates assignments """ + pill("Offline", "wait"), "Edit", "crew-setup", face("chief", "", 28, halo=True))
        + line("Builder", """Implements changes """ + pill("Offline", "wait"), "Edit", "crew-setup", face("builder", "", 28, halo=True))
        + line("Reviewer", """Reviews the diff """ + pill("Offline", "wait"), "Edit", "crew-setup", face("reviewer", "", 28, halo=True))
        + """<div class="callout"><b>What is last known</b><p>Role cards keep each role’s responsibility line instead of a stale Working label; there is no “Working now” section while live sessions are unavailable. Opening a last-known session shows history and never starts a run. Nothing here is marked current, complete or verified. Pending requests keep their own unavailable/Retry state.</p></div>"""
        + """<div class="callout"><b>Connection states and reviewed copy</b><ul class="key-list"><li><b>Offline</b> — “Offline · Reconnect to refresh sessions”. Showing last activity from 10:41. No button: sessions refresh when the device reconnects. Role pill: Offline (waiting).</li><li><b>Disconnected</b> — “Disconnected”. “Can’t reach the Orbyn service. Showing last activity from 10:41.” Check again. Role pill: Disconnected (failed).</li><li><b>Refreshing</b> — “Refreshing sessions…”. Showing last activity from 10:41. No action. Role pill: Refreshing… (working).</li><li><b>Unavailable</b> — “Some sessions are unavailable.” Retry. Role pill: Status unavailable (waiting).</li></ul></div>"""
        + controls(("Service down state", "crew-team-disconnected", "primary"), ("Team tab", "crew-team"), ("Failure motion", "bot-motion-failure"))
    )
    team_page("crew-team-offline", "Project Crew · Offline",
        """Project Crew → Team tab while the device is offline: reviewed copy keeps “Offline · Reconnect to refresh sessions”, shows last activity from 10:41 and offers no button because sessions refresh when the device reconnects. Role cards use an Offline waiting pill and responsibility text instead of stale Working labels. Last-known faces keep their durable face and settle once, then still; reduced motion keeps them still. Light, Dark and Dim.""", team_offline)

    team_disconnected = (
        """<div class="summary-strip"><span>Project <b>Atlas</b></span><span>Connection <b>Disconnected</b></span><span>Last known <b>10:41</b></span></div>"""
        + """<div class="callout alert" role="status"><div class="row"><b style="font-size:14px">Disconnected</b><span class="grow"></span><button class="primary">Check again</button></div><p>Can’t reach the Orbyn service. Showing last activity from 10:41. “Check again” probes the service now; sessions refresh when it answers.</p></div>"""
        + """<h3 class="provider-h">Last activity</h3>"""
        + stale_row("Shared controls", """Builder · Updated 10:41 · last known""", "crew-direct-empty", "builder")
        + stale_row("Keyboard review", """Reviewer · Updated 10:38 · last known""", "crew-direct-empty", "reviewer")
        + """<h3 class="provider-h">Your crew</h3>"""
        + line("Chief of Staff", """Coordinates assignments """ + pill("Disconnected", "bad"), "Edit", "crew-setup", face("chief", "", 28, halo=True))
        + line("Builder", """Implements changes """ + pill("Disconnected", "bad"), "Edit", "crew-setup", face("builder", "", 28, halo=True))
        + line("Reviewer", """Reviews the diff """ + pill("Disconnected", "bad"), "Edit", "crew-setup", face("reviewer", "", 28, halo=True))
        + """<div class="callout"><b>Reviewed action and copy</b><p><b>Check again</b> is the only connection-loss action in the Team tab; it calls <code>checkConnectionNow()</code> and matches the thread banner wording “Can’t reach the Orbyn service”. Offline has no button because the online event refreshes automatically; unavailable sessions keep Retry. No reinstall, no automatic retry loop, and last-known faces are never X-eyed because they are not known to have failed.</p></div>"""
        + """<div class="callout"><b>Status tones and motion</b><ul class="key-list"><li>Disconnected uses the failed tone; Offline and Status unavailable use the waiting tone (unknown, recoverable); Refreshing uses the working tone.</li><li>Role-card faces stay static during a connection loss; only last-known session rows get one quiet failure settle per connection loss, then stay still. Reduced motion keeps them still.</li><li>App follow-up: <code>botStatusTone</code> currently maps offline, disconnected and unavailable to failed; map offline and unavailable to waiting while keeping disconnected failed.</li></ul></div>"""
        + controls(("Offline state", "crew-team-offline", "primary"), ("Team tab", "crew-team"), ("Failure motion", "bot-motion-failure"))
    )
    team_page("crew-team-disconnected", "Project Crew · Disconnected",
        """Project Crew → Team tab when the service does not answer: reviewed copy names Disconnected, explains “Can’t reach the Orbyn service”, shows last activity from 10:41 and offers Check again. Offline has no button; unavailable sessions keep Retry. Last-known faces settle once and are never X-eyed; role-card faces stay static; reduced motion keeps them still. Light, Dark and Dim.""", team_disconnected)

    # ---------------------------------------------------------------- Crew setup and settings needs-choice selection (Pass 622)
    def crew_choice_table(*, with_responsibility=True, width="840", mode="needs"):
        chief_effort = "Provider default" if mode == "plain" else ("needs" if mode == "needs" else "unsupported")
        roles = [
            ("chief", "Chief of Staff", "Coordinates work", "sonnet-4.6", chief_effort, False),
            ("builder", "Builder", "Implements changes", "Provider default · Codex", "High", True),
            ("reviewer", "Reviewer", "Reviews the diff", "Provider default · Claude SDK", "High", False),
            ("researcher", "Researcher", "Finds supporting evidence", "Provider default · OpenCode", "Provider default", False),
        ]
        rows = ""
        for role, name, duty, model, effort, isolated in roles:
            if effort == "needs":
                effort_cell = ("""<div class="effort-needs"><span class="cell-select"><span>Choose effort</span></span>"""
                               """<span class="needs-choice" role="status" title="Saved legacy effort: Extra high">Choose effort/model</span>"""
                               """<span class="effort-note">Legacy value: Extra high — not offered · hover title: Saved legacy effort: Extra high</span></div>""")
            elif effort == "unsupported":
                effort_cell = ("""<div class="effort-needs"><span class="cell-select"><span>Extra high (unsupported)</span></span>"""
                               """<span class="effort-note">Saved effort not offered; select options: Provider default, Extra high (unsupported)</span></div>""")
            else:
                effort_cell = f"""<span class="cell-select"><span>{effort}</span></span>"""
            iso = (f"""<span class="switch on" role="switch" aria-checked="true" aria-label="Isolated worktree for {name}"></span>"""
                   if isolated else """<span class="cell-muted">Read-only</span>""")
            en = f"""<span class="switch on" role="switch" aria-checked="true" aria-label="Enable {name}"></span>"""
            duty_td = f"<td>{duty}</td>" if with_responsibility else ""
            rows += (f"""<tr><td><div class="role-cell">{face(role, "", 24, halo=True)}<b>{name}</b></div></td>{duty_td}"""
                     f"""<td><span class="cell-select"><span>{model}</span></span></td><td>{effort_cell}</td>"""
                     f"""<td>{iso}</td><td>{en}</td></tr>""")
        duty_th = "<th scope=\"col\">Responsibility</th>" if with_responsibility else ""
        return (f"""<div class="team-table-wrap"><table class="team-role-table" aria-label="Team roles"><thead><tr>"""
                f"""<th scope="col">Role</th>{duty_th}<th scope="col">Model</th><th scope="col">Effort</th>"""
                f"""<th scope="col">Isolated</th><th scope="col">Enabled</th></tr></thead><tbody>{rows}</tbody></table></div>""")

    choice_callout = (
        """<div class="callout"><b>Live offered effort options</b><p>For Chief of Staff, <code>sonnet-4.6</code> on Claude SDK offers Provider default, Low, Medium, High, Max and Ultracode. “Extra high” is not among them, so it shows as needs-choice instead of being silently remapped to High or Max. The effort control reads “Choose effort” with the “Choose effort/model” status, and choosing an offered value writes a v2 selection record and clears the status. A bot whose model disappeared from the live list reads “Provider default” with the same “Choose effort/model” status and blocks Save the same way. Safe legacy migration writes a v2 record for legacy-only bots (no visible copy). The unchanged six-label picker remains only as a compatibility fallback when there is no v2 view and no live v2 offered ids — immediately after a model/provider switch before reload/save, when selection routes/models are unavailable, or engines whose effort option is engine-level non-“effort” (such as DeepSeek config:reasoning_effort). <b>DeepSeek rows (Round-23 W2):</b> session reasoning_effort is now the canonical v2 effort offer, so a DeepSeek row shows live options <b>Provider default, Off, Low, Medium, High, Max</b> (labels from the session; no Extra high), replacing the legacy six-label fallback after switching a model to DeepSeek; same layout and aria labels; provider settings unchanged.</p></div>"""
    )
    choice_save_callout = (
        """<div class="callout warn"><b>Save is blocked naming the bot</b><p>Save team setup refuses while any enabled bot needs a choice and shows the inline alert “Choose effort/model for Chief of Staff before saving.” No profile write and no v2 record is saved until every blocked bot has a chosen value; a later save failure keeps the draft. Selecting a value saves after the profile save as a v2 record.</p></div>"""
    )

    def crew_pages_card():
        pages = [
            ("areas", "Autopilot by area", "Where each area sits now, its ceiling, and what the merge record says."),
            ("thresholds", "Thresholds", "The window, merges and reverts that let an area earn Full or drop to On."),
            ("capacity", "Review capacity", "How many changes can wait for your review before Crew slows new starts."),
            ("coverage", "Review coverage", "Which changes the review lanes covered, and where the gaps are."),
            ("escapes", "Escapes", "Confirmed reverts and post-merge bugs, why they got through, and checks from them."),
            ("possible", "Possible escapes", "Reverts and post-merge bugs waiting for you to confirm or dismiss."),
            ("escape-dashboard", "Escape report", "Merges, escapes, reverts and gaps by week, engine, area and lane."),
            ("lessons", "Lessons", "What Crew learned on this device from failures, escapes and your corrections."),
        ]
        rows = "".join(
            f'<div class="crew-page-row" data-crew-page="{key}"><div><b>{title}</b><small>{desc}</small></div>'
            f'<button type="button" aria-label="Open {title}">Open</button></div>'
            for key, title, desc in pages)
        return ('<section class="team-card crew-pages-card" aria-label="Crew pages">'
                '<div class="team-card-head"><h3>Crew pages</h3><span class="grow"></span>'
                '<small class="provider-sub" style="margin:0">Autopilot, review, escapes and lessons</small></div>'
                '<div class="crew-pages-list">' + rows + '</div></section>')

    setup_choice = (
        chat_nav(True, destination="crew-team", selected="crew-team")
        + """<div class="workarea"><div class="team-bar"><span class="sub">Crew</span><span class="sep">/</span><span class="sub">Atlas</span><span class="sep">/</span><strong>Team setup</strong><span class="grow"></span><button type="button">Cancel</button></div>"""
        + """<div class="team-setup-scroll"><div class="team-setup">"""
        + """<div class="team-banner">""" + face("chief", "", 28, halo=True)
        + """<div class="banner-copy"><b>Chief of Staff proposal</b><small>Detected Claude SDK, Codex and OpenCode on this device. Review the suggested roles for Atlas.</small></div>"""
        + """<div class="banner-actions"><button type="button">Re-scan</button><button type="button" class="primary">Save team setup</button></div></div>"""
        + """<div class="team-card"><div class="team-card-head"><h3>Team roles</h3><span class="grow"></span><button type="button">+ Add role</button></div>"""
        + """<div class="team-goal"><b>Goal</b><span>Ship shared notification controls with keyboard access. Checks: tests, keyboard, docs.</span></div>"""
        + """<p class="field-error" role="alert">Choose effort/model for Chief of Staff before saving.</p>"""
        + crew_choice_table()
        + """</div>"""
        + choice_callout
        + choice_save_callout
        + """<div class="controls">""" + link("Crew settings default roster", "crew-settings-needs-choice", "primary") + link("Crew setup readiness", "crew-setup-readiness") + """</div>"""
        + """</div></div></div>"""
    )
    add("Crew", "crew-setup-needs-choice", "Team setup · Needs-choice effort",
        """Team setup with an unmatched legacy effort: Chief of Staff keeps “Extra high” as needs-choice on sonnet-4.6, the effort control reads “Choose effort” with the “Choose effort/model” status, and the live offered ids are Low, Medium, High, Max and Ultracode (no Extra high). Clicking Save is blocked with the inline alert “Choose effort/model for Chief of Staff before saving.”; no profile or v2 record is saved until a choice is made. A disappeared model shows “Provider default” + the same status and blocks the same way. Light, Dark and Dim.""",
        setup_choice)

    def execution_global_block():
        return (
            """<section class="team-card execution-card" aria-label="Execution policy and wake limit">"""
            """<div class="team-card-head"><h3>Execution policy &amp; wake limit</h3><span class="grow"></span><span class="pill muted">Set per project</span></div>"""
            """<p class="execution-lead">Execution policy and Chief wake ceiling are saved for each project, not in the global defaults. Select a project under “Applying settings for” to choose Finite or Continuous and set its wake ceiling.</p>"""
            """<p class="execution-note">New projects start Continuous with a 20-wake ceiling. Existing projects keep their saved policy and turn limit.</p>"""
            """</section>"""
        )

    settings_choice = (
        chat_nav(True, destination="crew-team", selected="crew-team")
        + """<div class="workarea"><div class="team-bar"><span class="sub">Crew</span><span class="sep">/</span><strong>Crew settings</strong><span class="grow"></span>""" + link("Back to Crew", "crew-team") + """</div>"""
        + """<div class="team-setup-scroll"><div class="team-setup">"""
        + """<p class="settings-sub">Set default team roles and behavior for new threads, or customize individual projects.</p>"""
        + """<div class="settings-scope"><span>Applying settings for</span><span class="value">All projects</span><span class="pill muted">Global defaults</span><span class="grow"></span><span>Choose a specific project to edit a per-project override</span></div>"""
        + crew_pages_card()
        + execution_global_block()
        + """<div class="settings-lines"><div class="settings-line"><div><b>Default mode for new threads</b><small>New threads start with Crew or a single model. Existing threads keep their current mode.</small></div><span class="value">Chief of Staff (Team)</span></div>"""
        + """<div class="settings-line"><div><b>Auto-setup new projects</b><small>Let Chief of Staff detect installed providers and propose a team when a project isn’t set up yet.</small></div><span class="value">On</span></div>"""
        + """<div class="settings-line"><div><b>Bot face animations</b><small>Always respects your system Reduced Motion setting.</small></div><span class="value">Subtle</span></div></div>"""
        + """<div class="team-card"><div class="team-card-head"><h3>Default team template</h3><span class="grow"></span><small class="provider-sub" style="margin:0">Global default roster · applies to projects using global defaults</small></div>"""
        + crew_choice_table(with_responsibility=False)
        + """</div>"""
        + """<div class="callout"><b>Chief’s default-roster selection</b><p>The default roster edits the global scope through the default-roster selection routes (<code>GET/PUT/DELETE /api/crew/settings/default-roster/bots/{bot_id}/selection</code>). Chief of Staff keeps its legacy “Extra high” as needs-choice: the effort control reads “Choose effort” with “Choose effort/model”, and the live offered ids are Provider default, Low, Medium, High, Max and Ultracode. Choosing one immediately writes a v2 record and clears the status; a refusal (for example an unoffered effort) shows the service message instead of dropping the value; a model or provider change clears the stale view. A project override uses the project selection routes instead.</p></div>"""
        + choice_callout
        + """<div class="controls">""" + link("Execution policy examples", "crew-settings-execution-finite") + link("Team setup needs-choice", "crew-setup-needs-choice", "primary") + link("Crew setup readiness", "crew-setup-readiness") + """</div>"""
        + """</div></div></div>"""
    )
    add("Crew", "crew-settings-needs-choice", "Crew settings · Default roster needs-choice",
        """Crew settings with global scope: “Applying settings for All projects”, badge “Global defaults”, and the Default team template. Chief of Staff’s default-roster row shows the same needs-choice state — “Choose effort” + “Choose effort/model” status and legacy “Extra high” not offered; live offered ids are Provider default, Low, Medium, High, Max and Ultracode. Choosing a live effort immediately PUTs a v2 global default-roster record and clears the status; an unoffered value is refused with the service message instead of being dropped; a project override uses the project routes. Pass 640 adds the Execution policy &amp; wake limit block (set per project) above the template; no effort-column layout change. Light, Dark and Dim.""",
        settings_choice)

    unsupported_callout = (
        """<div class="callout"><b>Saved effort not offered on the live list</b><p>A saved effort the live list does not offer stays visible as <code>Extra high (unsupported)</code> — it is never silently remapped or dropped. The select’s option order is now <b>Provider default</b>, then <b>Extra high (unsupported)</b> (previously unsupported first, then Default); choosing Provider default is the explicit way to clear it. The static six-label picker remains only as a compatibility fallback when there is no v2 view and no live v2 offered ids (immediately after a model/provider switch before reload/save, when selection routes/models are unavailable, or engines whose effort option is engine-level non-“effort” such as DeepSeek config:reasoning_effort). <b>DeepSeek rows (Round-23 W2):</b> session reasoning_effort is now the canonical v2 effort offer, so a DeepSeek row shows live options <b>Provider default, Off, Low, Medium, High, Max</b> (labels from the session; no Extra high), replacing the legacy six-label fallback after switching a model to DeepSeek; same layout and aria labels; provider settings unchanged.</p></div>"""
    )
    def choice_shell(table_html, callout_html="", error=""):
        return (chat_nav(True, destination="crew-team", selected="crew-team")
                + """<div class="workarea"><div class="team-bar"><span class="sub">Crew</span><span class="sep">/</span><span class="sub">Atlas</span><span class="sep">/</span><strong>Team setup</strong><span class="grow"></span><button type="button">Cancel</button></div>"""
                + """<div class="team-setup-scroll"><div class="team-setup">"""
                + """<div class="team-banner">""" + face("chief", "", 28, halo=True)
                + """<div class="banner-copy"><b>Chief of Staff proposal</b><small>Detected Claude SDK, Codex and OpenCode on this device. Review the suggested roles for Atlas.</small></div>"""
                + """<div class="banner-actions"><button type="button">Re-scan</button><button type="button" class="primary">Save team setup</button></div></div>"""
                + """<div class="team-card"><div class="team-card-head"><h3>Team roles</h3><span class="grow"></span><button type="button">+ Add role</button></div>"""
                + """<div class="team-goal"><b>Goal</b><span>Ship shared notification controls with keyboard access. Checks: tests, keyboard, docs.</span></div>"""
                + error + table_html + """</div>""" + callout_html + unsupported_callout
                + """<div class="controls">""" + link("Crew settings default roster", "crew-settings-needs-choice", "primary") + link("Crew setup needs-choice", "crew-setup-needs-choice") + """</div></div></div></div>""")
    add("Crew", "crew-setup-unsupported", "Team setup · Saved effort not offered",
        """Round-22 W2 legacy-selection retirement (visible effort-column changes; Crew setup + Settings › Crew only): a saved effort not offered by the live list shows “Extra high (unsupported)” (existing copy) and the select option order is now “Provider default” then “Extra high (unsupported)” (previously unsupported first, then Default); empty option is “Provider default” (was legacy “Default”); live advertised labels replace the static six-label list where a v2 view or live v2 offered ids exist; compatibility fallback remains only when neither exists (model/provider switch before reload/save, selection routes/models unavailable, engine-level non-effort engines like DeepSeek config:reasoning_effort). No layout/header/column changes; no new Save block claimed. Hover title on ambiguous legacy: Saved legacy effort: Extra high (on crew-setup-needs-choice). W2 branch not committed at build time; align/capture when hash lands.""",
        choice_shell(crew_choice_table(mode="unsupported")))
    settings_unsupported = (
        chat_nav(True, destination="crew-team", selected="crew-team")
        + """<div class="workarea"><div class="team-bar"><span class="sub">Crew</span><span class="sep">/</span><strong>Crew settings</strong><span class="grow"></span>""" + link("Back to Crew", "crew-team") + """</div>"""
        + """<div class="team-setup-scroll"><div class="team-setup">"""
        + """<p class="settings-sub">Set default team roles and behavior for new threads, or customize individual projects.</p>"""
        + """<div class="settings-scope"><span>Applying settings for</span><span class="value">All projects</span><span class="pill muted">Global defaults</span><span class="grow"></span><span>Choose a specific project to edit a per-project override</span></div>"""
        + crew_pages_card()
        + execution_global_block()
        + """<div class="team-card"><div class="team-card-head"><h3>Default team template</h3><span class="grow"></span><small class="provider-sub" style="margin:0">Global default roster · applies to projects using global defaults</small></div>"""
        + crew_choice_table(with_responsibility=False, mode="unsupported")
        + """</div>""" + unsupported_callout
        + """<div class="controls">""" + link("Execution policy examples", "crew-settings-execution-finite") + link("Crew setup unsupported", "crew-setup-unsupported", "primary") + link("Crew settings needs-choice", "crew-settings-needs-choice") + """</div></div></div></div>"""
    )
    add("Crew", "crew-settings-unsupported", "Crew settings · Saved effort not offered",
        """Round-22 W2 legacy-selection retirement (Settings › Crew Default team template, effort column only): saved effort not offered shows “Extra high (unsupported)”; option order “Provider default” then “Extra high (unsupported)”; empty option “Provider default” (was legacy “Default”); live advertised labels replace static six-label list where v2/live ids exist; compatibility fallback only when neither exists. No layout/header/column change; Crew settings still PUTs v2 immediately on effort pick (no copy). W2 branch not committed at build time; align/capture when hash lands. Pass 640 adds the Execution policy &amp; wake limit block (set per project) above the template; no effort-column layout change.""",
        settings_unsupported)

    # ---------------------------------------------------------------- Pass 640: execution policy and Chief wake ceiling
    def policy_choice(value, label, desc, selected=False, disabled=False):
        cls = "policy-choice" + (" is-selected" if selected else "") + (" is-disabled" if disabled else "")
        attrs = (" checked" if selected else "") + (" disabled" if disabled else "")
        return (
            """<label class="%S%"><input type="radio" name="execution-policy" value="%V%"%A%>"""
            """<span><b>%L%</b><small>%D%</small></span></label>"""
        ).replace("%S%", cls).replace("%V%", value).replace("%A%", attrs).replace("%L%", label).replace("%D%", desc)

    def wake_control(legacy=False):
        badge = """ <span class="pill wait">Kept from saved turn limit</span>""" if legacy else ""
        return (
            """<span class="policy-control" role="group" aria-label="Chief wake ceiling">"""
            """<button type="button" aria-label="Decrease Chief wake ceiling">−</button>"""
            """<b>20</b><button type="button" aria-label="Increase Chief wake ceiling">+</button>"""
            """<span>wakes</span></span>""" + badge
        )

    def execution_card(state):
        finite_desc = "Pause and ask you before a bot runs past its turn limit."
        continuous_desc = "Keep working past the turn limit while steps make progress. Continuous work can incur charges until you stop it or a provider or budget limit stops it."
        legacy = state == "legacy"
        if state == "unknown":
            badge = """<span class="pill bad">Policy not supported · read-only</span>"""
            lead = "This project’s saved execution policy is newer than this build. The policy controls are read-only; the saved policy is kept and other settings still save."
            choices = (
                """<div class="policy-choices" role="radiogroup" aria-label="Execution policy" aria-disabled="true">"""
                + policy_choice("finite", "Finite", finite_desc, False, True)
                + policy_choice("continuous", "Continuous", continuous_desc, False, True)
                + """</div><div class="policy-readout"><span>Saved policy</span><b>Version 2 · mode not supported</b></div>"""
            )
            callout = (
                """<div class="callout alert" role="alert"><b>This project uses execution policy version 2, which this build doesn’t support.</b>"""
                """<p>Running as Finite for safety. The saved policy is kept, and other settings still save; the saved policy is not sent when you change other settings. Update Orbyn to change this project’s execution policy.</p></div>"""
            )
            wake_desc = "How many automatic Chief-of-Staff wakes in a row are allowed before it pauses and asks you. Separate from the turn limit."
            turn_desc = "Saved turn limit. The fail-safe Finite run uses it."
            note = "No silent downgrade: there is no switch to Finite here; the saved version 2 policy stays stored."
        elif state == "legacy":
            badge = """<span class="pill muted">Existing project · legacy limits</span>"""
            lead = "This project has no saved execution policy or separate wake ceiling. It stays Finite with its saved turn limit."
            choices = (
                """<div class="policy-choices" role="radiogroup" aria-label="Execution policy">"""
                + policy_choice("finite", "Finite", finite_desc, True)
                + policy_choice("continuous", "Continuous", continuous_desc)
                + """</div>"""
            )
            callout = (
                """<div class="callout" role="note"><b>Existing limits are kept</b>"""
                """<p>Your saved turn limit is the effective wake ceiling until you save. Saving pins the wake ceiling separately; later turn-limit changes won’t move it.</p></div>"""
            )
            wake_desc = "Kept from your saved 20-turn limit. Saving sets a separate ceiling; later turn-limit changes won’t move it."
            turn_desc = "Saved turn limit; the existing value is kept."
            note = "Existing projects without a saved policy stay Finite. Nothing is raised or rewritten silently."
        elif state == "continuous":
            badge = """<span class="pill wait">Continuous · default</span>"""
            lead = "Bots keep working while steps make progress, past the saved turn limit, until you stop them or a provider, budget or permission limit stops them."
            choices = (
                """<div class="policy-choices" role="radiogroup" aria-label="Execution policy">"""
                + policy_choice("finite", "Finite", finite_desc)
                + policy_choice("continuous", "Continuous", continuous_desc, True)
                + """</div>"""
            )
            callout = (
                """<div class="callout warn" role="status"><b>Continuous can incur charges</b>"""
                """<p>Bots keep working past the saved turn limit while steps make progress. Continuous can keep running until you stop it or a provider, budget or permission limit stops it. Stop always ends the active run; recorded changes, checks and receipts are kept.</p></div>"""
            )
            wake_desc = "How many automatic Chief-of-Staff wakes in a row are allowed before it pauses and asks you. Still applies while Continuous."
            turn_desc = "Saved for when this project switches back to Finite. Not used while Continuous."
            note = "Continuous is saved for Atlas only. New projects start Continuous; existing projects keep their saved policy."
        else:
            badge = """<span class="pill good">Finite · saved for Atlas</span>"""
            lead = "Choose whether bots stop at the turn limit or may keep working while steps make progress. New projects start Continuous and can incur charges; Finite pauses at the turn limit."
            choices = (
                """<div class="policy-choices" role="radiogroup" aria-label="Execution policy">"""
                + policy_choice("finite", "Finite", finite_desc, True)
                + policy_choice("continuous", "Continuous", continuous_desc)
                + """</div>"""
            )
            callout = """<p class="execution-note"><b>Finite is saved for this project.</b> New projects start Continuous with a 20-wake ceiling. Existing projects keep their saved policy and turn limit.</p>"""
            wake_desc = "How many automatic Chief-of-Staff wakes in a row are allowed before it pauses and asks you. Separate from the turn limit."
            turn_desc = "Pause and ask you before a bot runs past this limit. Used while Finite."
            note = "Execution policy and wake ceiling are saved for Atlas. Other projects keep their own; global defaults don’t set them."
        return (
            """<section class="team-card execution-card" aria-label="Execution policy and wake limit">"""
            """<div class="team-card-head"><h3>Execution policy &amp; wake limit</h3><span class="grow"></span>""" + badge + """</div>"""
            """<p class="execution-lead">""" + lead + """</p>"""
            + choices + callout
            + """<div class="settings-lines execution-lines">"""
            """<div class="settings-line"><div><b>Chief wake ceiling</b><small>""" + wake_desc + """</small></div><div class="policy-field">""" + wake_control(legacy) + """</div></div>"""
            """<div class="settings-line"><div><b>Turn limit per task</b><small>""" + turn_desc + """</small></div><span class="value">20 turns</span></div>"""
            """</div>"""
            """<p class="execution-note">""" + note + """</p>"""
            """</section>"""
        )

    def advanced_card():
        return (
            """<div class="team-card advanced-card"><div class="team-card-head"><h3>Advanced</h3><span class="grow"></span>"""
            """<small class="provider-sub" style="margin:0">Concurrency, worktree cleanup, and delegation depth</small></div>"""
            """<div class="settings-lines settings-in-card">"""
            """<div class="settings-line"><div><b>Max parallel bots</b><small>How many bots can work at the same time in one repository.</small></div><span class="value">3</span></div>"""
            """<div class="settings-line"><div><b>Clean up bot worktrees</b><small>Remove temporary worktree folders automatically after work finishes.</small></div><span class="value">On complete</span></div>"""
            """<div class="settings-line"><div><b>Sub-bot delegation</b><small>Workers finish their assigned slice and never spawn nested teams.</small></div><span class="value">1 level (Chief of Staff only)</span></div>"""
            """</div></div>"""
        )

    def execution_page(state, *, dialog=False):
        controls_map = {
            "finite": (("Continuous", "crew-settings-execution-continuous"), ("Confirmation dialog", "crew-settings-execution-continuous-confirm"), ("Legacy example", "crew-settings-execution-legacy"), ("Unknown example", "crew-settings-execution-unknown")),
            "continuous": (("Finite", "crew-settings-execution-finite"), ("Confirmation dialog", "crew-settings-execution-continuous-confirm"), ("Unknown example", "crew-settings-execution-unknown")),
            "legacy": (("Finite", "crew-settings-execution-finite"), ("Continuous", "crew-settings-execution-continuous")),
            "unknown": (("Finite", "crew-settings-execution-finite"), ("Open app updates", "update-unavailable", "primary")),
        }
        ctl = controls_map[state]
        links_html = """<div class="controls">""" + "".join(link(x[0], x[1], x[2] if len(x) > 2 else "") for x in ctl) + """</div>"""
        scope_map = {
            "continuous": """<div class="settings-scope"><span>Applying settings for</span><span class="value">Atlas</span><span class="pill wait">Not set up yet</span><span class="grow"></span><span>Saved for Atlas only</span></div>""",
            "finite": """<div class="settings-scope"><span>Applying settings for</span><span class="value">Atlas</span><span class="pill info">Project override</span><span class="grow"></span><button type="button">Reset to global defaults</button></div>""",
            "legacy": """<div class="settings-scope"><span>Applying settings for</span><span class="value">Atlas</span><span class="pill muted">Using global defaults</span><span class="grow"></span><span>Saved for Atlas only</span></div>""",
            "unknown": """<div class="settings-scope"><span>Applying settings for</span><span class="value">Atlas</span><span class="pill info">Project override</span><span class="grow"></span><span>Saved for Atlas only</span></div>""",
        }
        scope = scope_map[state]
        body = (
            chat_nav(True, destination="crew-team", selected="crew-team")
            + """<div class="workarea"><div class="team-bar"><span class="sub">Crew</span><span class="sep">/</span><strong>Crew settings</strong><span class="grow"></span>""" + link("Back to Crew", "crew-team") + """</div>"""
            + """<div class="team-setup-scroll"><div class="team-setup">"""
            + """<p class="settings-sub">Set default team roles and behavior for new threads, or customize individual projects.</p>"""
            + scope
            + crew_pages_card()
            + execution_card(state)
            + """<div class="settings-lines"><div class="settings-line"><div><b>Default mode for new threads</b><small>New threads start with Crew or a single model. Existing threads keep their current mode.</small></div><span class="value">Chief of Staff (Team)</span></div>"""
            + """<div class="settings-line"><div><b>Auto-setup new projects</b><small>Let Chief of Staff detect installed providers and propose a team when a project isn’t set up yet.</small></div><span class="value">On</span></div>"""
            + """<div class="settings-line"><div><b>Bot face animations</b><small>Always respects your system Reduced Motion setting.</small></div><span class="value">Subtle</span></div></div>"""
            + advanced_card()
            + links_html
            + """</div></div></div>"""
        )
        if dialog:
            body += (
                """<div class="dialog-backdrop"><div class="provider-dialog execution-dialog" role="dialog" aria-modal="true" aria-label="Turn on continuous execution?">"""
                """<div class="provider-dialog-head"><h3>Turn on continuous execution?</h3></div>"""
                """<p>Bots can keep working past the 20-turn limit while steps make progress. Continuous work can incur charges until you stop it or a provider or budget limit stops it.</p>"""
                """<p>The saved turn limit (20 turns) is kept for when you switch back to Finite. The 20-wake ceiling still applies.</p>"""
                """<p>Stop always ends the active run; recorded changes, checks and receipts are kept.</p>"""
                """<div class="provider-dialog-foot"><button type="button" class="primary">Keep Finite</button><button type="button">Turn on Continuous</button></div>"""
                """</div></div>"""
            )
        return body

    add("Crew", "crew-settings-execution-finite", "Crew settings · Execution policy finite",
        """Project Crew settings, project scope Atlas, saved explicit Finite override: badge `Finite · saved for Atlas`; scope Project override with Reset to global defaults (Reset returns to the Continuous default); Finite selected; lead copy says new projects start Continuous and can incur charges; note `Finite is saved for this project. New projects start Continuous with a 20-wake ceiling. Existing projects keep their saved policy and turn limit.`; Chief wake ceiling 20 wakes (separate from the 20-turn window); Turn limit per task 20 turns beside the policy (`Used while Finite.`); Advanced keeps concurrency/cleanup/delegation only. ProjectCrewProfile fields (not CrewGlobalSettings). Light, Dark and Dim.""",
        execution_page("finite"))
    add("Crew", "crew-settings-execution-continuous", "Crew settings · Continuous default",
        """Project Crew settings, new/no-row project on the new default: badge `Continuous · default`; scope `Not set up yet` with no Reset; Continuous selected; lead says bots keep working past the saved turn limit; `Continuous can incur charges` callout with Stop truth; 20-wake ceiling still applies; saved 20-turn limit kept for switching back to Finite and not used while Continuous; note `Continuous is saved for Atlas only. New projects start Continuous; existing projects keep their saved policy.` Light, Dark and Dim.""",
        execution_page("continuous"))
    add("Crew", "crew-settings-execution-continuous-confirm", "Crew settings · Turn on continuous execution?",
        """Choosing Continuous from an explicit Finite override opens a confirmation dialog before saving: charge warning, saved turn limit kept, 20-wake ceiling still applies and Stop truth. Keep Finite is focused; Escape or Cancel returns without saving. Behind the dialog: `Finite · saved for Atlas`, Project override and Reset to global defaults. Light, Dark and Dim.""",
        execution_page("finite", dialog=True))
    add("Crew", "crew-settings-execution-legacy", "Crew settings · Legacy execution limits",
        """Existing project with no saved execution policy or separate wake ceiling: scope `Using global defaults`; remains Finite; 20-wake ceiling kept from the saved 20-turn limit; saving pins the ceiling separately and later turn-limit changes do not move it; new projects start Continuous with a 20-wake ceiling; nothing is raised or rewritten silently. Light, Dark and Dim.""",
        execution_page("legacy"))
    add("Crew", "crew-settings-execution-unknown", "Crew settings · Unsupported execution policy",
        """Saved execution policy version 2 (unknown mode): scope `Project override` with Reset hidden while unsupported; read-only policy controls and alert that the project runs as Finite for safety; saved policy is kept and not sent when other settings save; no switch to Finite that would overwrite the saved policy; update Orbyn to change it; ceiling and other settings stay editable. New projects start Continuous; existing projects keep their saved policy. Light, Dark and Dim.""",
        execution_page("unknown"))
    add("Crew", "crew-settings-execution-narrow", "Crew settings · Execution policy · narrow",
        """Narrow 420 px project Crew settings: scope row (`Project override`, Reset), policy choices, `Finite is saved for this project.` note, ceiling and turn-limit rows and Advanced rows stack; no sideways scroll; every control and note stays reachable; same copy and states as the explicit Finite override crew-settings-execution-finite. Light, Dark and Dim.""",
        execution_page("finite"), narrow=True)

    def pages_page():
        return (
            chat_nav(True, destination="crew-team", selected="crew-team")
            + """<div class="workarea"><div class="team-bar"><span class="sub">Crew</span><span class="sep">/</span><strong>Crew settings</strong><span class="grow"></span>""" + link("Back to Crew", "crew-team") + """</div>"""
            + """<div class="team-setup-scroll"><div class="team-setup">"""
            + """<p class="settings-sub">Set default team roles and behavior for new threads, or customize individual projects.</p>"""
            + """<div class="settings-scope"><span>Applying settings for</span><span class="value">All projects</span><span class="pill muted">Global defaults</span><span class="grow"></span><span>Choose a specific project to edit a per-project override</span></div>"""
            + crew_pages_card()
            + execution_global_block()
            + """<div class="settings-lines"><div class="settings-line"><div><b>Default mode for new threads</b><small>New threads start with Crew or a single model. Existing threads keep their current mode.</small></div><span class="value">Chief of Staff (Team)</span></div>"""
            + """<div class="settings-line"><div><b>Auto-setup new projects</b><small>Let Chief of Staff detect installed providers and propose a team when a project isn’t set up yet.</small></div><span class="value">On</span></div>"""
            + """<div class="settings-line"><div><b>Bot face animations</b><small>Always respects your system Reduced Motion setting.</small></div><span class="value">Subtle</span></div></div>"""
            + """<div class="team-card"><div class="team-card-head"><h3>Default team template</h3><span class="grow"></span><small class="provider-sub" style="margin:0">Global default roster · applies to projects using global defaults</small></div>"""
            + crew_choice_table(with_responsibility=False, mode="plain")
            + """</div>"""
            + """<div class="controls">""" + link("Default roster needs-choice", "crew-settings-needs-choice") + link("Execution policy finite", "crew-settings-execution-finite", "primary") + """</div>"""
            + """</div></div></div>"""
        )
    add("Crew", "crew-settings-pages", "Crew settings · Crew pages",
        """Global-scope Crew settings with the Crew pages entry rows above the Execution policy & wake limit block: Autopilot by area (areas), Thresholds (thresholds), Review capacity (capacity), Review coverage (coverage), Escapes (escapes), Possible escapes (possible), Escape report (escape-dashboard) and Lessons (lessons). Each row has a one-line description and an Open action; retired oracle/backtest/estimate/report pages get no row, and Escape settings stays reachable from the Escapes header. The rows are present at both scopes and pass the selected project's repo when a project is selected. With All projects selected, Autopilot by area and Thresholds use the first git repository, the other pages use the first visible project, and Review coverage, Escapes, Possible escapes, Escape report and Lessons keep their own project chip; Review capacity has no project chip. Light, Dark and Dim.""",
        pages_page())
    add("Crew", "crew-settings-pages-narrow", "Crew settings · Crew pages · narrow",
        """Narrow 420 px Crew settings: the Crew pages rows stack description above Open, long labels wrap without sideways scroll, and all eight page actions stay reachable. Same rows and copy as crew-settings-pages. Light, Dark and Dim.""",
        pages_page(), narrow=True)

    # ---------------------------------------------------------------- Pass 643: goal activity and proof detail
    def goal_grid(policy, *, current_step="Add the focus trap to the settings dialog", progress="12 of 20 audit rows written · recorded 11:56", last_activity="10:43", context="51%", cumulative="5,800,000 tokens", turns=None):
        turns_cell = ("""<div><small>Turns</small><b>""" + turns + """</b><small>effective window (turns_used + step_count − 1); pauses at step 21</small></div>""") if turns else ""
        return (
            """<div class="goal-grid" aria-label="Goal status">"""
            """<div><small>Policy</small><b>""" + policy + """</b><small>design-ahead read projection</small></div>"""
            """<div><small>Current step</small><b>""" + current_step + """</b></div>"""
            """<div><small>Last durable progress</small><b>""" + progress + """</b></div>"""
            """<div><small>Last activity</small><b>""" + last_activity + """</b></div>"""
            + turns_cell +
            """<div><small>Context</small><b>""" + context + """</b><small>Builder worker session; goal total not summed</small></div>"""
            """<div><small>Cumulative usage</small><b>""" + cumulative + """</b><small>Builder worker session; goal total Unknown</small></div>"""
            """</div>"""
        )

    def goal_rows(mode="working"):
        if mode == "working":
            build_row = """<div class="goal-row" role="listitem"><span class="goal-dot blue" aria-hidden="true"></span><div><b>Build · Shared controls</b><small>Builder · Working · Attempt 1 · Current step: Add the focus trap to the settings dialog</small></div><span class="pill sm blue">Working</span></div>"""
        elif mode == "worker_paused":
            build_row = """<div class="goal-row" role="listitem"><span class="goal-dot wait" aria-hidden="true"></span><div><b>Build · Shared controls</b><small>Builder · Paused · Attempt 1 · Stopped · turn budget · Turns 20 of 20 effective window (pauses at step 21); goal stays Active</small></div><span class="pill sm wait">Paused</span><span class="chip">Stopped · turn budget</span></div>"""
        elif mode == "goal_paused_repeat":
            build_row = """<div class="goal-row" role="listitem"><span class="goal-dot wait" aria-hidden="true"></span><div><b>Build · Shared controls</b><small>Builder · Paused · Attempt 1 · Stopped · repeated failure (E1) · Last durable progress recorded 11:56</small></div><span class="pill sm wait">Paused</span><span class="chip">Stopped · repeated failure</span></div>"""
        elif mode == "goal_paused_stall":
            build_row = """<div class="goal-row" role="listitem"><span class="goal-dot wait" aria-hidden="true"></span><div><b>Build · Shared controls</b><small>Builder · Paused · Attempt 1 · Stopped · unacknowledged stall (E1) · Last durable progress recorded 11:56</small></div><span class="pill sm wait">Paused</span><span class="chip">Stopped · unacknowledged stall</span></div>"""
        else:
            build_row = """<div class="goal-row" role="listitem"><span class="goal-dot wait" aria-hidden="true"></span><div><b>Build · Shared controls</b><small>Builder · Paused · Attempt 1 · Last durable progress recorded 11:56</small></div><span class="pill sm wait">Paused</span></div>"""
        return (
            """<div class="goal-rows" role="list" aria-label="Goal steps">"""
            + build_row
            + """<div class="goal-row" role="listitem"><span class="goal-dot" aria-hidden="true"></span><div><b>Check · Keyboard check</b><small>Waiting for Build · Keyboard check passes for the current revision</small></div><span class="pill sm">Waiting</span></div>"""
            + """<div class="goal-row" role="listitem"><span class="goal-dot" aria-hidden="true"></span><div><b>Review · Shared controls</b><small>Waiting for Check · independent Reviewer</small></div><span class="pill sm">Waiting</span></div>"""
            + """<div class="goal-row" role="listitem"><span class="goal-dot" aria-hidden="true"></span><div><b>Deliver · Pull request</b><small>Waiting for Review · Patch delivery</small></div><span class="pill sm">Waiting</span></div>"""
            + """</div>"""
        )

    def goal_summary(role_label="1 active writer"):
        return (
            """<div class="goal-summary" role="group" aria-label="Role counts"><span class="pill sm">""" + role_label + """</span><span class="chip">Queue time excluded</span><span class="chip">1 Reviewer</span>"""
            """<details class="goal-attempts"><summary>Attempts (2) · Current evidence + superseded history</summary><p>Attempt 1 · Builder · Build · running or paused; superseded prior attempts stay listed and are never deleted. No overlap duration is claimed in this example.</p></details></div>"""
        )

    goal_reasons = (
        """<div class="goal-reasons" aria-label="Stop labels and goal pause reasons">"""
        """<h3>Stop labels (worker/task) and goal pause reasons</h3>"""
        """<p class="provider-sub" data-legend="partial"><b>Partial legend.</b> Shipped bot stop labels: <code>Stopped · turn budget</code> (worker/task pauses at the budget; goal stays Active; Continue resets <code>task_turns_used</code>), <code>Stopped · repeated failure</code> (E1), <code>Stopped · unacknowledged stall</code> (E1), <code>Stopped · write outcome unknown</code> (E1), and fallback <code>Stopped · stalled</code> (E2, older/unclassified stalls). <code>Stopped · Stopped by you</code> is live copy; after reload a bare <code>Stopped</code> is not distinguishable without a closed cause.</p>"""
        """<p class="provider-sub">Goal pause reasons are free-text summaries (for example “A worker was stopped. Review its changes before resuming.” or “The lead did not advance the goal after one corrective planning turn…”), with structured codes only where shipped: <code>no_progress_after_corrective_turn</code>, <code>wake_ceiling_reached</code>, <code>paused_for_owner</code>, <code>restart_interrupted</code>, <code>retry_exhausted</code>. <b>Partial / deferred:</b> other goal pause reasons — <code>invalid_plan</code>, attempt budget exhausted, <code>stale_wait</code>, <code>missing_wake_condition</code>, CI waits, worker stopped and restart pauses — render from their free-text summary; no closed code is invented.</p>"""
        """<dl>"""
        """<dt>Stopped · turn budget</dt><dd>Worker/task paused at the turn budget; goal stays Active; Turns 20 of 20 effective window (<code>turns_used + step_count − 1</code>; pauses at step 21); Continue resets <code>task_turns_used</code> for an explicit new 20-turn window; no silent re-run.</dd>"""
        """<dt>Stopped · repeated failure (E1)</dt><dd>Worker stopped after repeated failures; goal stays Active unless paused separately; existing changes are kept.</dd>"""
        """<dt>Stopped · unacknowledged stall (E1)</dt><dd>Worker stopped after an unacknowledged stall; no automatic retry or replacement.</dd>"""
        """<dt>Stopped · write outcome unknown (E1)</dt><dd>Worker stopped with an unknown write outcome; verify the checkout before retrying; nothing is marked verified.</dd>"""
        """<dt>Stopped · stalled (E2 fallback)</dt><dd>Older/unclassified stall; shown only when no E1 label applies.</dd>"""
        """<dt>Goal paused · free-text summary</dt><dd>“A worker was stopped. Review its changes before resuming.” Resume goal only clears the summary and wakes the lead; it does not reset a task’s turn window; Stop goal is final.</dd>"""
        """</dl>"""
        """<p class="provider-sub" data-projection="policy-turn-budget-stop-label">Design-ahead read projection: policy, effective turn window and structured stop labels are derived from the project profile + run fields; SessionWorker/CrewGoal do not persist them today. No new ledger or table; read-only projection.</p>"""
        """</div>"""
    )

    goal_continuous = (
        """<div class="goal-activity" data-goal-state="active" data-execution-policy="continuous">"""
        """<div class="goal-head"><div><small>Parallel runs · Active · Pull request</small><h2>Keep notification preferences when defaults change</h2></div><div class="goal-actions"><a href="#chat-live">Steer in chat</a><button type="button">Pause</button><button type="button" class="danger-outline">Stop goal</button></div></div>"""
        """<p class="goal-acceptance"><b>Acceptance</b> · Keyboard check passes for the current revision</p>"""
        """<div class="goal-policy-row"><span class="pill blue" data-execution-policy="continuous">Continuous</span><span class="chip">No turn limit</span><span>Policy: Continuous · no turn limit · saved turn limit 20 kept for a switch back to Finite</span><span class="chip">design-ahead read projection</span></div>"""
        + goal_grid("Continuous · no turn limit")
        + """<div class="goal-reason" data-reason="none" role="status"><b>No stop reason while active.</b> Pause stops new assignments; already assigned work can finish; the goal pause reason is a free-text summary. Stop always wins over automatic continuation; Stop ends the active run; recorded changes, checks and receipts are kept. Goal resume only clears the pause summary and wakes the lead; it does not reset a task’s turn window.</div>"""
        + goal_summary("1 active writer")
        + goal_rows("working")
        + """<p class="goal-state-note">Attempts, current step and worker-session readings come from recorded goal and session data. Goal-total usage is Unknown, never summed from workers; no progress is fabricated. Pause/resume semantics follow the shipped backend: goal pause reason is free text; goal resume only clears the summary and wakes the lead; task Continue resets <code>task_turns_used</code>.</p>"""
        + """<div class="controls">""" + link("Goal-paused examples", "crew-goal-activity-goal-paused", "primary") + link("Worker-paused / fallback", "crew-goal-activity-stopped") + link("Narrow goal activity", "crew-goal-activity-narrow") + link("Activity", "crew-activity") + """</div>"""
        + """</div>"""
    )
    goal_stop_dialog = (
        """<div class="dialog-backdrop"><div class="provider-dialog goal-stop-dialog" role="dialog" aria-modal="true" aria-label="Stop this goal?">"""
        """<div class="provider-dialog-head"><h3>Stop this goal?</h3></div>"""
        """<p>Stop work on “Keep notification preferences when defaults change” and cancel its queued assignments. Existing changes are kept.</p>"""
        """<p class="provider-sub">Cancel is focused by default; Escape or Cancel returns without stopping. Stop always wins over automatic continuation; Stop goal is final; recorded changes, checks and receipts are kept; no automatic replacement goal is started.</p>"""
        """<div class="provider-dialog-foot"><button type="button" class="primary">Cancel</button><button type="button" class="danger">Stop goal</button></div>"""
        """</div></div>"""
    )
    crew_page("crew-goal-activity-continuous", "Goal activity · Controlled continuous goal",
        """Design-ahead (Order 5): the Crew goal activity surface (CrewGoalActivity/CrewGoalSummary/CrewGoalRows) for an Active Continuous goal with Pause, Stop goal and Stop goal confirmation. Parallel runs · Active · Pull request; objective “Keep notification preferences when defaults change”; Acceptance Keyboard check passes for the current revision; Policy Continuous · no turn limit (saved turn limit 20 kept for a switch back to Finite; design-ahead read projection); current step, last durable progress 12 of 20 audit rows written · recorded 11:56, Last activity 10:43, Context 51%, Cumulative usage 5,800,000 tokens as Builder worker-session readings (goal total Unknown, never summed); no stop reason while active; human Stop wins; Stop ends the active run and recorded changes, checks and receipts are kept; goal pause is free text; goal resume only clears the summary and wakes the lead (does not reset a task’s turn window); Stop this goal? confirm with shipped copy “Stop work on … and cancel its queued assignments. Existing changes are kept.”; Cancel focused/default (primary) and Stop goal (danger); Escape/Cancel returns without stopping; no automatic replacement goal; no fabricated progress. Light/Dark/Dim; narrow at 420 px in crew-goal-activity-narrow.""",
        goal_continuous + goal_stop_dialog)

    goal_stopped = (
        """<div class="goal-activity" data-goal-state="active" data-execution-policy="finite-fallback">"""
        """<div class="callout alert" role="alert" data-policy-fallback="finite" data-saved-policy-version="2"><b>Running as Finite fallback</b><p>This build doesn’t recognize this project’s saved execution policy (version 2). The saved policy is kept. Update Orbyn to use it. <a href="#update-unavailable">Open app updates</a> Saved policy version 2 is preserved; no control here rewrites it.</p></div>"""
        """<div class="goal-head"><div><small>Parallel runs · Active · Pull request</small><h2>Keep notification preferences when defaults change</h2></div><div class="goal-actions"><a href="#chat-live">Steer in chat</a><button type="button">Pause</button><button type="button" class="danger-outline">Stop goal</button></div></div>"""
        """<p class="goal-acceptance"><b>Acceptance</b> · Keyboard check passes for the current revision</p>"""
        """<div class="goal-policy-row"><span class="pill wait" data-execution-policy="finite-fallback">Finite fallback · 20 turns</span><span>Policy: Finite fallback · 20 turns · saved policy version 2 kept as stored</span><span class="chip">design-ahead read projection</span></div>"""
        """<div class="goal-reason" data-reason="worker-turn-budget" role="status"><b>Goal Active · no goal pause reason.</b> Worker/task paused at the turn budget: <b>Stopped · turn budget</b> — Builder reached the 20-turn budget for this task. Turns 20 of 20 is the effective window (<code>turns_used + step_count − 1</code>); the next step pauses at 21.</div>"""
        + goal_grid("Finite fallback · 20 turns", turns="20 of 20")
        + """<div class="goal-task-pause" data-run-state="turn-limit-paused" role="status" aria-label="Builder paused at the turn budget"><div class="goal-task-head"><b>Builder paused at the turn budget</b><span class="pill wait">Paused</span><span class="pill wait">Stopped · turn budget</span></div><p>Goal stays Active; only this task is paused. <b>Continue Builder</b> resets this task’s turn window (<code>task_turns_used</code>) and gives another explicit 20-turn window; if it hits the budget again it pauses for you. No automatic replacement attempt.</p><div class="controls"><button type="button" class="primary">Continue Builder</button><a href="#work-diff">Review changes</a><button type="button">Stop goal</button></div><p class="provider-sub">Resume goal is not shown here because the goal is not paused. Goal resume only clears a goal pause summary and wakes the lead; it does not reset a task’s turn window.</p></div>"""
        + """<p class="goal-state-note"><b>Goal stays Active.</b> This task is paused at the turn budget; Continue Builder resets <code>task_turns_used</code> and is explicit. Stop goal is final; human Stop wins; recorded changes, checks and receipts are kept; the saved policy stays version 2 and no control here rewrites it. Policy, effective turn window and structured stop label are design-ahead read projections; E1/E2 labels and partial goal-pause list are in the legend.</p>"""
        + goal_summary("1 writer paused")
        + goal_rows("worker_paused")
        + goal_reasons
        + """<div class="controls">""" + link("Continuous goal activity", "crew-goal-activity-continuous", "primary") + link("Goal paused examples", "crew-goal-activity-goal-paused") + link("Narrow goal activity", "crew-goal-activity-narrow") + link("Activity", "crew-activity") + """</div>"""
        + """</div>"""
    )
    crew_page("crew-goal-activity-stopped", "Goal activity · Active goal, worker paused at the turn budget (Finite fallback)",
        """Design-ahead (Order 5 + Order 1/2/4 codes): Goal ACTIVE, worker/task paused at the turn budget under an unsupported saved policy. Running as Finite fallback alert (saved policy version 2 kept; Open app updates; no rewrite control); Parallel runs · Active · Pull request; no goal pause reason; worker/task Stopped · turn budget — Builder reached the 20-turn budget for this task; Turns 20 of 20 effective window (turns_used + step_count − 1; pauses at step 21); Continue Builder resets task_turns_used and gives another 20-turn window explicitly; Stop goal always available (human Stop wins; Stop ends the active run; recorded changes/checks/receipts kept); no Resume goal (goal is not paused; Resume goal only clears a summary and wakes the lead and does not reset a task window); Policy Finite fallback · 20 turns (design-ahead read projection); current step/last durable progress/Last activity 10:43/Context 51%/Cumulative usage 5,800,000 tokens (worker session, goal total Unknown); rows show Build Paused + Stopped · turn budget + waiting steps; full legend: Stopped · turn budget, E1/E2 labels (repeated failure, unacknowledged stall, write outcome unknown; fallback stalled), goal pause free-text summaries, partial/deferred other goal pause reasons, Stopped by you reload caveat; unknown never rendered as reason; no fabricated progress. Light/Dark/Dim.""",
        goal_stopped)

    goal_paused = (
        """<div class="goal-activity" data-goal-state="paused" data-execution-policy="finite">"""
        """<div class="goal-head"><div><small>Parallel runs · Paused · Pull request</small><h2>Keep notification preferences when defaults change</h2></div><div class="goal-actions"><a href="#chat-live">Steer in chat</a><button type="button" class="primary">Resume goal</button><button type="button" class="danger-outline">Stop goal</button></div></div>"""
        """<p class="goal-acceptance"><b>Acceptance</b> · Keyboard check passes for the current revision</p>"""
        """<div class="goal-policy-row"><span class="pill wait" data-execution-policy="finite">Finite · 20 turns</span><span>Policy: Finite · 20 turns</span><span class="chip">design-ahead read projection</span></div>"""
        """<div class="goal-reason" data-reason="goal-paused-free-text" role="status"><b>Pause reason:</b> A worker was stopped. Review its changes before resuming. <span class="chip">free-text summary</span></div>"""
        + goal_grid("Finite · 20 turns")
        + """<p class="goal-state-note"><b>Goal paused.</b> Already assigned work can finish; new assignments are paused. <b>Resume goal</b> resumes the goal and wakes the lead; it does not reset this task’s turn window or restart a stopped worker. Continue on the task gives another explicit 20-turn window when eligible (resets <code>task_turns_used</code>). <b>Stop goal</b> is final and cancels queued assignments; recorded changes, checks and receipts are kept. Goal pause reason is a free-text summary; stop labels are shipped bot labels (E1/E2); other goal pause reasons are partial/deferred; policy is a design-ahead read projection.</p>"""
        + goal_summary("1 writer recorded")
        + goal_rows("goal_paused_repeat")
        + goal_reasons
        + """<div class="controls">""" + link("Worker paused at the limit", "crew-goal-activity-stopped", "primary") + link("Goal-paused narrow", "crew-goal-activity-goal-paused-narrow") + link("Continuous goal activity", "crew-goal-activity-continuous") + link("Activity", "crew-activity") + """</div>"""
        + """</div>"""
    )
    crew_page("crew-goal-activity-goal-paused", "Goal activity · Paused goal with free-text summary",
        """Design-ahead (Order 5 + Order 1/2/4 codes): GOAL paused with a real free-text summary (“A worker was stopped. Review its changes before resuming.”), separate from the worker/task turn-budget pause. Parallel runs · Paused · Pull request; actions Steer in chat, Resume goal, Stop goal; Policy Finite · 20 turns (design-ahead read projection); Pause reason free-text summary (no invented closed code); Resume goal resumes the goal and wakes the lead, does not reset this task’s turn window or restart a stopped worker; Continue on the task gives another explicit 20-turn window when eligible (resets task_turns_used); Stop goal is final, cancels queued assignments, keeps recorded changes/checks/receipts; worker row Paused + Stopped · repeated failure (E1); full legend: Stopped · turn budget, E1/E2 labels (repeated failure, unacknowledged stall, write outcome unknown; fallback stalled), goal pause free-text summaries and partial/deferred other goal pause reasons, Stopped by you reload caveat; no fabricated progress. Light/Dark/Dim.""",
        goal_paused)

    goal_narrow = (
        """<div class="goal-activity" data-goal-state="active" data-execution-policy="finite">"""
        """<div class="goal-head"><div><small>Parallel runs · Active · Patch</small><h2>Keep notification preferences when defaults change</h2></div><div class="goal-actions"><a href="#chat-live">Steer in chat</a><button type="button">Pause</button><button type="button" class="danger-outline">Stop goal</button></div></div>"""
        """<p class="goal-acceptance"><b>Acceptance</b> · Keyboard check passes for the current revision</p>"""
        """<div class="goal-policy-row"><span class="pill wait" data-execution-policy="finite">Finite · 20 turns</span><span>Policy: Finite · 20 turns</span><span class="chip">design-ahead read projection</span></div>"""
        """<div class="goal-reason" data-reason="worker-turn-budget" role="status"><b>Goal Active · no goal pause reason.</b> Worker/task paused at the turn budget: <b>Stopped · turn budget</b>; Turns 20 of 20 effective window (pauses at step 21).</div>"""
        + goal_grid("Finite · 20 turns", turns="20 of 20")
        + """<div class="goal-task-pause" data-run-state="turn-limit-paused" role="status"><div class="goal-task-head"><b>Builder paused at the turn budget</b><span class="pill wait">Paused</span><span class="pill wait">Stopped · turn budget</span></div><p>Goal stays Active. Continue Builder resets task_turns_used and gives another explicit 20-turn window; Stop goal stays available and human Stop wins; no automatic replacement goal.</p><div class="controls"><button type="button" class="primary">Continue Builder</button><button type="button">Stop goal</button></div></div>"""
        + """<p class="goal-state-note">Resume goal is not shown because the goal is not paused; goal resume only clears a summary and wakes the lead. Policy/turn-budget/stop label are design-ahead read projections; E1/E2 legend and partial goal-pause list link to the worker-paused and goal-paused frames.</p>"""
        + goal_summary("1 writer paused")
        + goal_rows("worker_paused")
        + """<div class="controls">""" + link("Worker-paused + legend", "crew-goal-activity-stopped", "primary") + link("Goal-paused narrow", "crew-goal-activity-goal-paused-narrow") + link("Continuous goal activity", "crew-goal-activity-continuous") + link("Activity", "crew-activity") + """</div>"""
        + """</div>"""
    )
    crew_page("crew-goal-activity-narrow", "Goal activity · narrow",
        """Narrow 420 px Crew goal activity: Goal ACTIVE, worker/task paused at the turn budget under Finite · 20 turns; Paused + Stopped · turn budget; Turns 20 of 20 effective window (pauses at step 21); Goal Active · no goal pause reason; no Resume goal; Continue Builder (resets task_turns_used; explicit new 20-turn window; goal stays Active) and Stop goal reachable; goal grid wraps; goal rows stack; no sideways scroll; legend and goal-paused variants linked; policy/turn-budget/stop-label read-projection note; no fabricated progress. Light/Dark/Dim.""",
        goal_narrow, narrow=True)

    goal_paused_narrow = (
        """<div class="goal-activity" data-goal-state="paused" data-execution-policy="finite">"""
        """<div class="goal-head"><div><small>Parallel runs · Paused · Patch</small><h2>Keep notification preferences when defaults change</h2></div><div class="goal-actions"><a href="#chat-live">Steer in chat</a><button type="button" class="primary">Resume goal</button><button type="button" class="danger-outline">Stop goal</button></div></div>"""
        """<p class="goal-acceptance"><b>Acceptance</b> · Keyboard check passes for the current revision</p>"""
        """<div class="goal-policy-row"><span class="pill wait" data-execution-policy="finite">Finite · 20 turns</span><span>Policy: Finite · 20 turns</span><span class="chip">design-ahead read projection</span></div>"""
        """<div class="goal-reason" data-reason="goal-paused-free-text" role="status"><b>Pause reason:</b> The lead did not advance the goal after one corrective planning turn. Resume with guidance, a changed approach, or action=ask for a person decision. <span class="chip">no_progress_after_corrective_turn</span></div>"""
        + goal_grid("Finite · 20 turns")
        + """<p class="goal-state-note">Goal paused with a real free-text summary plus the shipped structured code where available. Resume goal resumes the goal and wakes the lead; it does not reset this task’s turn window or restart a stopped worker. Continue on the task gives another explicit 20-turn window when eligible. Stop goal is final; recorded changes, checks and receipts are kept. Other goal pause reasons are partial/deferred; E1/E2 legend links to the desktop goal-paused frame.</p>"""
        + goal_summary("1 writer recorded")
        + goal_rows("goal_paused_stall")
        + """<div class="controls">""" + link("Goal-paused desktop + legend", "crew-goal-activity-goal-paused", "primary") + link("Worker paused at the limit", "crew-goal-activity-stopped") + link("Activity", "crew-activity") + """</div>"""
        + """</div>"""
    )
    crew_page("crew-goal-activity-goal-paused-narrow", "Goal activity · paused goal narrow",
        """Narrow 420 px goal paused: real free-text summary (“The lead did not advance the goal after one corrective planning turn. Resume with guidance, a changed approach, or action=ask for a person decision.”) with shipped no_progress_after_corrective_turn code; Actions Steer in chat, Resume goal, Stop goal reachable; Resume goal only clears the summary and wakes the lead, does not reset this task’s turn window; Continue on the task gives another explicit 20-turn window when eligible; Stop goal final; worker row Paused + Stopped · unacknowledged stall (E1); policy/turn-budget/stop-label design-ahead read projection; no sideways scroll; no fabricated progress. Light/Dark/Dim.""",
        goal_paused_narrow, narrow=True)

    def proof_sources():
        return """<p class="proof-sources">Sources: immutable check Evidence rows, verification and review gates, the device-signed <b>run proof</b> (final work task only: brief_digest + result + commit + evidence IDs; signed_at), and existing goal/PR reads. Scenario/input/grant freshness, missing-head Unknown and the incomplete local report are design-ahead read-only projections; no new ledger or table; local only, nothing uploaded; all values are fictional examples.</p>"""
    proof_links = """<div class="controls">""" + link("Open Activity", "crew-activity", "primary") + link("While you were away", "crew-return-briefing") + link("Stale example", "crew-proof-stale") + link("Incomplete example", "crew-proof-incomplete") + link("Verification evidence", "verification-evidence") + """</div>"""

    proof_fresh = (
        """<div class="proof-card" data-proof-state="fresh" data-proof-source="activity-return-briefing">"""
        """<div class="proof-head">""" + face("qa", "", 28, halo=True) + """<div><b>Run proof · settings.ts</b><small>Claim: Passed for the current head a41c9e2 · 3 checks · 1 reviewer lane</small></div><div class="proof-pills"><span class="pill good">Fresh</span><span class="pill good">Run proof</span></div></div>"""
        """<p class="proof-banner good" role="status"><b>Fresh on the current head a41c9e2.</b> Run proof: Verified on this device (signed_at 11:58); signed only for the final work task. Check and review receipts stay separate.</p>"""
        """<div class="proof-rows">"""
        """<div class="proof-row"><small>Claim</small><div><b>Verified on current head a41c9e2</b><p>3 checks passed · 1 reviewer lane (Codex) · 0 open findings · acceptance met: keyboard check passes for the current revision.</p></div></div>"""
        """<div class="proof-row"><small>Inputs</small><div><b>What this claim depends on</b><p>Goal acceptance: Keyboard check passes for the current revision · Checks: keyboard, unit, docs · <b>Brief digest (brief_digest):</b> 2a9c… (worker context brief; not a check or review receipt) · Scenario/fixture and input/grant freshness: design-ahead read-only projection.</p><p>Check commands and proves are shown only once the task is final; this run proof covers the final work task.</p></div></div>"""
        """<div class="proof-row"><small>Commit, tree and environment</small><div><b>Commit a41c9e2 · Tree: Not recorded for this task · Clean checkout: Not recorded · Environment: Not recorded for this check</b><p>Ordinary task Evidence records commit, command, outcome, log hash and artifacts; it does not record a tree id, clean flag or environment digest. Comparison runs use RunnerTree (commit, tree, tree_digest, clean, workspace, binary_digest, ui_digest); those fields are shown only when that record exists. Not recorded is never inferred or filled with a passing value. Run proof binds commit a41c9e2 + brief_digest + evidence IDs.</p></div></div>"""
        """<div class="proof-row"><small>Check and review receipt</small><div><b>Checks: 3 passed (unit, keyboard, docs) · Review gate: 1 lane (Codex) Pass · 0 findings</b><p>Receipt: unit Passed · keyboard Passed · docs Passed · outcomes and exit codes recorded · log hashes recorded · commands and proves present after final. Not verified: dark-mode live contrast; provider telemetry. <b>Run proof: Verified on this device (signed_at 11:58)</b>; signed only for the final work task — individual check and review receipts are not device-signed; merge gate not opened.</p></div></div>"""
        """<div class="proof-row"><small>Freshness</small><div><b>Fresh · current head a41c9e2 matches the proof head; scenario/input/grant freshness is a design-ahead read-only projection; task final</b><p>Current head read from the pull request: a41c9e2. Changing the head, scenario/base or fixture, check inputs or goal acceptance, or revoking/expiring a grant invalidates freshness; when the current head or an input cannot be read, show Unknown — never Fresh. Scenario/input/grant freshness and missing-head Unknown are design-ahead read-only projections (shipped comparison covers the proof head); see the stale example.</p></div></div>"""
        """<div class="proof-row"><small>Recorded and links</small><div><b>Run proof recorded 11:58 · local only · original receipts immutable</b><p>Open the source records from Activity, While you were away, the task’s verification evidence or the review record. Nothing is uploaded; a missing record is Unverified/Unknown, never a pass.</p></div></div>"""
        """</div>""" + proof_sources() + proof_links + """</div>"""
    )
    crew_page("crew-proof-detail", "Run proof · settings.ts",
        """Design-ahead (Order 4 Slice G + Order 5 review G5): compact run-proof detail assembled from existing records, no new ledger/table. Claim → inputs → commit/tree/environment → check/review receipt → freshness → recorded/links. Labeled RUN PROOF: “Run proof: Verified on this device (signed_at 11:58)”, signed only for the final work task; check/review receipts are separate and not individually device-signed. Brief digest (brief_digest) 2a9c… is the worker context brief hash. Fresh on current head a41c9e2; 3 checks passed; 1 reviewer lane (Codex); explicit Not recorded for ordinary-task tree/clean/environment; RunnerTree reuse for comparisons. Scenario/input/grant freshness, missing-head Unknown and incomplete local report are design-ahead read-only projections; links to Activity/return briefing/stale/incomplete/verification evidence. Light/Dark/Dim; narrow in crew-proof-narrow.""",
        proof_fresh)

    proof_stale = (
        """<div class="proof-card" data-proof-state="stale" data-stale-reasons="head,scenario,inputs,grant">"""
        """<div class="proof-head">""" + face("qa", "", 28) + """<div><b>Run proof · settings.ts</b><small>Run-proof receipt for a41c9e2 · current head e7d03bb</small></div><div class="proof-pills"><span class="pill wait">Stale</span><span class="pill muted">Historical</span></div></div>"""
        """<p class="proof-banner warn" role="alert"><b>Stale · this pull request is now at e7d03bb; the run-proof receipt covers a41c9e2.</b> The checks below are historical and are not relabelled current. The run proof does not cover e7d03bb.</p>"""
        """<div class="proof-rows">"""
        """<div class="proof-row"><small>Claim</small><div><b>Passed on a41c9e2 (historical) · 3 checks · 1 reviewer lane</b><p>This was a valid claim for a41c9e2 only. It is not a claim about the current head e7d03bb and is never shown as Verified for the new head.</p></div></div>"""
        """<div class="proof-row"><small>Inputs</small><div><b>Receipt inputs remain a41c9e2</b><p>Goal acceptance: Keyboard check passes for the current revision · Checks: keyboard, unit, docs · <b>Brief digest (brief_digest):</b> 2a9c… (worker context brief) · Scenario/fixture and input/grant freshness: design-ahead read-only projections.</p></div></div>"""
        """<div class="proof-row"><small>Commit, tree and environment</small><div><b>Commit a41c9e2 · Tree: Not recorded for this task · Clean checkout: Not recorded · Environment: Not recorded for this check</b><p>For a Reality or counterexample comparison, RunnerTree records commit, tree, tree_digest, clean, workspace, binary_digest and ui_digest; a changed base revision, fixture digest, tree or dirty workspace invalidates that proof. Those fields are Not recorded for this ordinary task receipt.</p></div></div>"""
        """<div class="proof-row"><small>Check and review receipt</small><div><b>Historical receipt retained: 3 passed (unit, keyboard, docs) · 1 review lane Pass · 0 findings · run proof signed_at 11:58 (final work task only)</b><p>The original receipts stay immutable and readable; no result is rewritten, no old run proof clears a newer-head stale state. Check/review receipts are not device-signed. Not verified for the new head.</p></div></div>"""
        """<div class="proof-row"><small>Freshness</small><div><b>Stale · reasons that invalidate a claim</b><ul class="proof-causes">"""
        """<li><b>Head moved</b> — current head e7d03bb differs from the run-proof receipt’s a41c9e2; stale (this example).</li>"""
        """<li><b>Scenario/fixture changed</b> — a different base revision, fixture digest or RunnerTree tree/tree_digest/clean state invalidates a comparison receipt; <b>design-ahead read-only projection</b> (shipped head comparison covers the proof head); the old result is historical and a new run is required.</li>"""
        """<li><b>Inputs changed</b> — a changed check command/key, brief_digest or goal acceptance means the receipt does not prove the new inputs; <b>design-ahead read-only projection</b>; re-run needed.</li>"""
        """<li><b>Grant revoked or expired</b> — a revoked/expired grant, consent or workspace authority invalidates the claim for current use; <b>design-ahead read-only projection</b>; the old receipt remains historical, never silently fresh.</li>"""
        """<li><b>Current head or input unread</b> — show Unknown; never show Fresh. <b>Design-ahead read-only projection</b>; missing evidence is Unverified/Unknown.</li>"""
        """</ul></div></div>"""
        """<div class="proof-row"><small>Recorded and links</small><div><b>Historical run proof recorded 11:58 · local only · not relabelled current</b><p>Open Activity, While you were away, verification evidence or the fresh run-proof example. Re-check the current head only through the existing explicit action; no automatic re-run.</p></div></div>"""
        """</div>""" + proof_sources() + """<div class="controls">""" + link("Open Activity", "crew-activity", "primary") + link("While you were away", "crew-return-briefing") + link("Fresh run proof", "crew-proof-detail") + link("Incomplete example", "crew-proof-incomplete") + """</div>""" + """</div>"""
    )
    crew_page("crew-proof-stale", "Run proof · stale and historical",
        """Design-ahead (Order 4 Slice G + G5): freshness invalidation frame. Stale run-proof receipt for a41c9e2 while current head is e7d03bb; Historical pill (no green Verified); claim/inputs/receipt preserved; Brief digest (brief_digest) shown, not check receipt; commit/tree/environment show Not recorded for ordinary task and RunnerTree fields for comparisons; freshness causes: head moved, scenario/fixture changed, inputs changed, grant revoked/expired, current head unread → Unknown — scenario/input/grant freshness and missing-head Unknown marked design-ahead read-only projections; old run proof never clears a newer-head stale state; no automatic re-run. Run proof signed_at 11:58 only for final work task; links to Activity, return briefing, fresh and incomplete examples. Light/Dark/Dim.""",
        proof_stale)

    proof_incomplete = (
        """<div class="proof-card" data-proof-state="incomplete">"""
        """<div class="proof-head">""" + face("builder", "", 28) + """<div><b>Incomplete local report · Builder</b><small>Interrupted before checks finished · no final result</small></div><div class="proof-pills"><span class="pill wait">Incomplete</span><span class="pill muted">No pass claimed</span></div></div>"""
        """<p class="proof-banner warn" role="alert"><b>Incomplete local report · saved on this device.</b> Builder was interrupted before checks finished. This is a design-ahead read-only projection; <b>Interrupted</b> and <b>Not run</b> are local-report states, not shipped FlowRunCheck outcomes (shipped outcomes: pass, fail, error, skipped). Nothing here is a pass or Verified; missing evidence stays Unverified/Unknown.</p>"""
        """<div class="proof-rows">"""
        """<div class="proof-row"><small>Claim</small><div><b>Incomplete — no final CrewResult; no pass claim</b><p>State: Held · needs person (restart_interrupted). A late worker cannot revive a stopped or cancelled task, and cannot overwrite a newer result; this report is historical and local. No signed run proof (run proof is signed only for the final work task).</p></div></div>"""
        """<div class="proof-row"><small>Inputs</small><div><b>Known inputs only</b><p>Goal acceptance: Keyboard check passes for the current revision · Checks known: keyboard, unit, docs · Current step: Add the focus trap to the settings dialog · <b>Brief digest (brief_digest):</b> Not recorded (no final work-task brief digest).</p></div></div>"""
        """<div class="proof-row"><small>Commit, tree and environment</small><div><b>Commit a41c9e2 (last durable checkout) · Tree: Not recorded · Clean checkout: Not recorded · Environment: Not recorded</b><p>These values were not recorded for this interrupted attempt; they stay Not recorded rather than being guessed from the last known checkout.</p></div></div>"""
        """<div class="proof-row"><small>Check and review receipt</small><div><b>2 of 3 checks ran before interruption: unit Passed; keyboard Interrupted; docs Not run</b><p><b>Interrupted</b> and <b>Not run</b> are local-report states, not shipped FlowRunCheck outcomes (pass/fail/error/skipped). No review gate, no signed run proof (signed only for the final work task), no final acceptance. Not verified: dark-mode live contrast; provider telemetry; any check not completed. Last durable progress: 12 of 20 audit rows written · recorded 11:56 · Context 51% · Cumulative usage 5,800,000 tokens retained from the last report (Builder worker session); Unknown stays Unknown.</p></div></div>"""
        """<div class="proof-row"><small>Freshness</small><div><b>Incomplete local report · saved 11:57 · live task not on this device · design-ahead read-only projection</b><p>Local only; nothing uploaded. Missing evidence is Unverified/Unknown, never a pass. Re-check only after an explicit eligible resume; no automatic retry or replacement attempt.</p></div></div>"""
        """<div class="proof-row"><small>Recorded and links</small><div><b>Saved on this device · not uploaded · no final paid call</b><p>Retry only where safe: Resume in chat is explicit and eligibility-checked; no automatic retry, replacement or re-run. Open Activity or While you were away for the recorded state.</p></div></div>"""
        """</div>""" + proof_sources() + """<div class="controls"><button type="button" class="primary">Save local report</button>""" + link("Open Activity", "crew-activity") + link("While you were away", "crew-return-briefing") + link("Resume in chat", "chat-live") + link("Fresh run proof", "crew-proof-detail") + """</div>""" + """</div>"""
    )
    crew_page("crew-proof-incomplete", "Run proof · incomplete local report",
        """Design-ahead (Order 4 Slice G + Order 3 recovery codes + G5): incomplete local report for an interrupted run; design-ahead read-only projection. Incomplete · No pass claimed pills; no green Verified; State Held · needs person (restart_interrupted); 2 of 3 checks ran (unit Passed; keyboard Interrupted; docs Not run) — Interrupted and Not run are local-report states, not shipped FlowRunCheck outcomes (pass/fail/error/skipped); no review gate, no signed run proof (signed only for final work task), no final acceptance; commit a41c9e2 last durable; tree/clean/environment Not recorded; brief_digest Not recorded; last durable progress 12 of 20 audit rows written · recorded 11:56; Context 51% and Cumulative 5,800,000 tokens retained from last report; saved 11:57 local only, not uploaded, no final paid call; late worker cannot revive/overwrite; save local report, Activity, return briefing, explicit Resume in chat only; no automatic retry/replacement. Light/Dark/Dim.""",
        proof_incomplete)

    crew_page("crew-proof-narrow", "Run proof · narrow",
        """Narrow 420 px run-proof detail: same claim → inputs → commit/tree/environment → check/review receipt → freshness → recorded/links as crew-proof-detail; Labeled Run proof, signed_at only for final work task; Brief digest (brief_digest); Not recorded/Unknown explicit; Fresh on current head a41c9e2; scenario/input/grant freshness and missing-head Unknown marked design-ahead read-only projections; all proof rows and links stack; no sideways scroll; buttons/links reachable; stale/incomplete headers are not color-only. Light/Dark/Dim.""",
        proof_fresh, narrow=True)

    crew_page("crew-progress-report-narrow", "Worker Explain · Progress report · narrow",
        """Narrow 420 px gap for the progress report: the Explain tabs scroll in one row, the Since previous checkpoint card stacks its sections, tool/file/check/blocker/plan rows wrap under their labels (no sideways scroll), the footer stays below, and the recorded timeline remains below the card. Same loaded-records-only derivation, boundary, counts and honest Unknown copy as the desktop frame; if anything does not fit it scrolls vertically only.""",
        report_shell(timeline_full[:2])
        + """<div class="controls">""" + link("Progress report (desktop)", "crew-progress-report", "primary") + link("Session panel narrow", "session-panel-narrow") + """</div>""", narrow=True)

    # ---------------------------------------------------------------- F1 wake suppression (#3905)
    wake_skip_label = "CI recheck wake skipped"
    wake_skip_detail = "Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked"
    wake_skip_body = wake_skip_detail + ". No wake was consumed."
    wake_skip_note = "Skipped only after the live goal, useful work, lease and authority checks passed. Nothing was cancelled or stopped."
    wake_skip_row = (
        """<div class="crew-sp-monitoring-record"><ul class="crew-sp-mlist" aria-label="Wake suppression record">"""
        + """<li class="crew-sp-mrow" data-state="skipped"><div class="crew-sp-mrow-head"><b>CI recheck wake skipped · 10:41</b><span class="crew-sp-pill muted">Skipped</span></div>"""
        + f"""<p>{wake_skip_body}</p></li></ul>"""
        + f"""<p class="crew-sp-note">{wake_skip_note}</p></div>"""
    )
    wake_skip_panel = panel_scrolled(
        [("Wake suppression record", "1", wake_skip_row)],
        sub="Explain how the event log resumes · orbyn-engineering · Trace how the event log resumes after reload",
        foot="Wake suppression record sits inside the Details disclosure of Session Details directly after Monitoring record and before Delegated work (Recovery and Deliverables come earlier). Monitoring record is unchanged; see crew-monitoring-delivery. view.wake_suppressed is optional and nullable (SessionWakeSuppressed[] | null), oldest first, at most 20 valid records, absent when empty. Mock scenario crew-wake-suppression on t-done: one record at 10:41; section count 1. Read-only — no Retry, Dismiss or acknowledgement; no wake was consumed.",
    )
    wake_skip_spec = (
        """<div class="task-detail"><div class="task-meta"><h3>Wake suppression record · W5 session read model (F1 · default OFF)</h3><span class="pill sm info">Data · not instructions</span><span class="chip">t-done · 10:41</span></div>"""
        + """<div class="deliverable-row"><div class="deliverable-main"><b>ThreadSessionView.wake_suppressed?: SessionWakeSuppressed[] | null</b><small>SessionWakeSuppressed {at, edge, reason, recheck, next_check_secs, useful_work, authority_recheck} · closed fields only; no task, thread, prompt, path or error ids · optional and nullable; absent or null when empty</small><small>Generated TS: SessionWakeSuppressed.ts, ThreadSessionView.ts · reader sessionWakeSuppressedOf caps at 20 and drops malformed rows</small></div><div class="deliverable-end"><span class="pill sm">Read-only</span></div></div>"""
        + """<ul class="key-list"><li><span><b>Surface:</b> optional and nullable <code>wake_suppressed</code> on <code>ThreadSessionView</code> from <code>GET /api/crew/threads/{id}/session</code>, parsed from service-written <code>crew.wake_suppressed</code> thread events. Rendered inside the Details disclosure of Session Details as the <b>Wake suppression record</b> section directly after Monitoring record and before Delegated work (Recovery and Deliverables come earlier); the count is the number of valid records; oldest first, at most 20; absent or null when empty (for example t-done without the crew-wake-suppression scenario).</span></li><li><span><b>Row:</b> <code>li.crew-sp-mrow[data-state="skipped"]</code> inside <code>ul.crew-sp-mlist[aria-label="Wake suppression record"]</code>; title <b>CI recheck wake skipped · 10:41</b> (short clock of <code>at</code>; <b>Unknown</b> when <code>at</code> cannot be parsed), muted <b>Skipped</b> pill; body <b>Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked. No wake was consumed.</b>; note <b>Skipped only after the live goal, useful work, lease and authority checks passed. Nothing was cancelled or stopped.</b></span></li><li><span><b>Accepted records:</b> schema 1; <code>edge</code> <code>ci_recheck</code>; <code>reason</code> <code>redundant_unchanged</code>; <code>recheck</code> 1 or 2; <code>next_check_secs</code> 60 or 120; <code>useful_work</code> true; <code>authority_recheck</code> true; non-empty <code>at</code> (kept even when unparseable; the clock then reads <b>Unknown</b>; a missing, empty or non-string <code>at</code> drops the record). Other schema, edge, reason, counts, flags or malformed rows are dropped, never guessed or rendered; the section count only counts valid records.</span></li></ul></div>"""
    )
    wake_skip_callout = (
        """<div class="callout"><b>F1 stays default OFF · a skip consumes no wake</b><ul class="key-list"><li><span><b>Opt-in only:</b> the automatic CI-recheck suppression gate (F1) is default OFF in this build. When off, CI rechecks wake the lead as before and no <code>crew.wake_suppressed</code> event or record exists; the section stays absent.</span></li><li><span><b>Only a real skip:</b> a record is written only after the live goal, useful work, lease, authority and fresh observation checks pass for a redundant unchanged CI recheck. Budget at cap never suppresses. Nothing was cancelled, stopped, retried or reassigned; no wake was consumed.</span></li><li><span><b>Read-only:</b> no Retry, Resume, Dismiss or acknowledgement control. The section is a diagnostic record, not a board, not an approval and not a reason to resume. No new route, tab or storage; the same event feeds the Explain Timeline row (crew-wake-suppression-timeline).</span></li></ul></div>"""
    )
    crew_page("crew-wake-suppression-details", "Session Details · Wake suppression record",
        """Design review for #3905 / F1 wake suppression (crew.wake_suppressed schema 1; W5 session read model; W11 mock scenario crew-wake-suppression on t-done): the Session Details panel shows the new “Wake suppression record” section (count 1) inside Details directly after Monitoring record and before Delegated work (Recovery and Deliverables come earlier). Row: “CI recheck wake skipped · 10:41” with Skipped pill, body “Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked. No wake was consumed.” and note “Skipped only after the live goal, useful work, lease and authority checks passed. Nothing was cancelled or stopped.” F1 stays default OFF; read-only; no controls; optional and nullable wake_suppressed, absent or null when empty; oldest first, max 20 valid records. The clock reads Unknown when at is present but unparseable; missing, empty or non-string at drops the record. Aligned to W11 #3937 landed copy/DOM; design captures pending.""",
        wake_skip_panel + wake_skip_spec + wake_skip_callout
        + controls(("Explain Timeline row", "crew-wake-suppression-timeline", "primary"), ("Session Details narrow", "crew-wake-suppression-details-narrow"), ("Monitoring record", "crew-monitoring-delivery")))
    crew_page("crew-wake-suppression-details-narrow", "Session Details · Wake suppression record · narrow",
        """Narrow 420 px Session Details for #3905: the same Wake suppression record inside Details after Monitoring record and before Delegated work (Recovery and Deliverables come earlier), same row copy and hooks (data-state=skipped, Skipped pill, Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked. No wake was consumed., note) and the same F1 default OFF read-only spec. The section header, count and row wrap inside the panel; the long note wraps under the row; no sideways scroll and no controls. Light/Dark/Dim.""",
        wake_skip_panel + wake_skip_spec + wake_skip_callout
        + controls(("Session Details desktop", "crew-wake-suppression-details", "primary"), ("Explain Timeline narrow", "crew-wake-suppression-timeline-narrow")),
        narrow=True)
    wake_timeline_rows = [
        ("10:08", "Context assembled", "7 sources · restored after compaction · instruction discovery incomplete", "neutral"),
        ("10:09", "Plan updated", "11 items", "neutral"),
        ("10:12", "Failed call", "cargo test -p orbyn-core approval", "error"),
        ("10:13", "Approval pending", "Run cargo test -p orbyn-core approval", "attention"),
        ("10:41", wake_skip_label, wake_skip_detail, "neutral"),
    ]
    wake_timeline_shell = (
        """<div class="crew-explain-shell"><div class="crew-explain-head">""" + face("builder", "", 24, halo=True)
        + """<b>Explain execution · U2 · Builder</b><span class="grow"></span><small>Timeline · read-only · loaded records</small></div>"""
        + """<div class="crew-explain-summary"><span>Context · 7 sources</span><span>Checkpoint · 1</span></div>"""
        + explain_tabs("Timeline")
        + """<div class="crew-explain-body">"""
        + timeline_rows(wake_timeline_rows)
        + f"""<p class="crew-explain-note">{TIMELINE_NOTE}</p>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Timeline row · crew.wake_suppressed (schema 1)</h3><span class="pill sm">Neutral</span><span class="chip">t-approval · Builder w-build · 10:41</span></div>"""
        + """<p class="provider-sub">Explain Timeline reads the worker thread log. Each valid service-written crew.wake_suppressed event adds exactly one neutral row in event order: <b>10:41 · CI recheck wake skipped</b>, detail <b>Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked</b>; no role, alert mark, warning tone, action or minimap. Before the fixture (plain crew scenario) no row exists. The same event also feeds the Session Details record.</p>"""
        + """<ul class="key-list"><li><span><b>Accepted event:</b> <code>crew.wake_suppressed</code> schema 1; <code>edge</code> <code>ci_recheck</code>; <code>reason</code> <code>redundant_unchanged</code>; <code>recheck</code> 1 or 2; <code>next_check_secs</code> 60 or 120; <code>useful_work</code> true; <code>authority_recheck</code> true; clock from <code>at</code> (10:41). Label and detail are fixed closed-code copy for those values; the row is neutral and read-only.</span></li><li><span><b>Clock fallback:</b> the clock uses <code>shortClock(asText(body.at) ?? wire.ts)</code>: any non-empty string <code>at</code> is used even when it is not a parseable date. It falls back to the event timestamp (<code>ts</code>) only when <code>at</code> is missing, empty or non-string; if the chosen timestamp fails to parse, the row renders the label without a clock prefix and keeps the same detail. The row still appears; Session Details keeps any non-empty <code>at</code> and renders <code>shortClock(at) ?? "Unknown"</code>, dropping only missing, empty or non-string <code>at</code>.</span></li><li><span><b>Ignored, never inferred:</b> schema other than 1, any other edge or reason (for example idle_goal), <code>recheck</code> 3, <code>next_check_secs</code> outside 60/120, false or missing booleans, malformed payloads. No row, no synthetic detail and no fallback copy.</span></li><li><span><b>Closed fields only:</b> <code>SessionWakeSuppressed {at, edge, reason, recheck, next_check_secs, useful_work, authority_recheck}</code>; no task, thread, prompt, path or error ids. Data, not instructions; no actions.</span></li></ul></div>"""
        + """<div class="callout"><b>F1 stays default OFF · a skip consumes no wake</b><ul class="key-list"><li><span><b>Opt-in only:</b> the automatic CI-recheck suppression gate (F1) is default OFF in this build. When off, CI rechecks wake the lead as before and no <code>crew.wake_suppressed</code> event or row exists.</span></li><li><span><b>Only a real skip:</b> the event is written only after the live goal, useful work, lease, authority and fresh observation checks pass for a redundant unchanged CI recheck. Budget at cap never suppresses. Nothing was cancelled, stopped, retried or reassigned; no wake was consumed.</span></li><li><span><b>Read-only diagnostic:</b> no action, no new tab or board; “Before” fixture crew-wake-suppression-timeline-before has no row. Aligned to W11 #3937 landed copy/DOM; design captures pending.</span></li></ul></div>"""
        + """</div></div>"""
    )
    crew_page("crew-wake-suppression-timeline", "Explain Timeline · CI recheck wake skipped",
        """Design review for #3905 / F1 wake suppression: Explain Timeline on a Builder worker thread shows one neutral row in event order — 10:41 · CI recheck wake skipped — with detail “Recheck 1 · redundant state · next check in 60 s · useful work active · authority rechecked”. The row comes from the service-written crew.wake_suppressed event (schema 1; closed fields only), accepted only for edge ci_recheck, reason redundant_unchanged, recheck 1 or 2, next_check_secs 60 or 120, useful_work true and authority_recheck true; malformed or other-edge events add no row; the clock uses any non-empty at even when it is not a parseable date, falls back to the event timestamp only when at is missing, empty or non-string, and renders the label without a clock prefix if the chosen timestamp cannot be parsed. F1 stays default OFF; no wake was consumed; nothing was cancelled or stopped; read-only, no actions. Light/Dark/Dim; narrow in crew-wake-suppression-timeline-narrow.""",
        wake_timeline_shell
        + controls(("Timeline checkpoints", "crew-timeline", "primary"), ("Session Details record", "crew-wake-suppression-details"), ("Timeline narrow", "crew-wake-suppression-timeline-narrow")))
    crew_page("crew-wake-suppression-timeline-narrow", "Explain Timeline · narrow",
        """Narrow 420 px Explain Timeline for #3905: the Explain tabs wrap in one row, the same neutral 10:41 · CI recheck wake skipped row and detail wrap under the clock inside the timeline (no sideways scroll), and the spec and F1 default OFF read-only callout stack below. Same closed event contract, exact copy and no actions as crew-wake-suppression-timeline. Light/Dark/Dim.""",
        wake_timeline_shell
        + controls(("Explain Timeline desktop", "crew-wake-suppression-timeline", "primary"), ("Session Details narrow", "crew-wake-suppression-details-narrow")),
        narrow=True)
