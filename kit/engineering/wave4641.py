"""Pass 644 — #4641 Orbyn Product Overhaul 5-Phase Design Spec (#4636-#4640)."""

SHAPES_14 = [
    ("Diamond", "M32 8Q36 8 40 12L52 24Q58 32 52 40L40 52Q32 58 24 52L12 40Q6 32 12 24L24 12Q28 8 32 8Z"),
    ("Block", "M20 11H28L30 14H34L36 11H44L53 20V44L44 53H20L11 44V20Z"),
    ("Squircle", "M32 10C47 10 54 17 54 32S47 54 32 54S10 47 10 32S17 10 32 10Z"),
    ("Shield", "M12 19Q12 11 21 11H43Q52 11 52 19V33Q52 48 32 56Q12 48 12 33Z"),
    ("Hexagon", "M32 9L53 20V44L32 55L11 44V20Z"),
    ("Cloud", "M21 50C5 50 5 27 17 25C17 8 43 7 46 23C61 23 61 50 44 50Z"),
    ("Pebble", "M15 24C14 13 27 9 39 12C51 15 55 28 51 41C47 53 31 55 20 49C11 44 16 35 15 24Z"),
    ("Leaf", "M14 48C12 28 24 12 50 11C51 35 37 52 14 48Z"),
    ("Clover", "M32 12C40 6 52 16 46 26C56 30 54 46 42 46C38 56 26 56 22 46C10 46 8 30 18 26C12 16 24 6 32 12Z"),
    ("Droplet", "M32 8C42 21 52 30 52 40A20 20 0 1 1 12 40C12 30 22 21 32 8Z"),
    ("Starburst", "M32 8L38 18L50 16L46 28L56 36L45 43L46 54L32 50L18 54L19 43L8 36L18 28L14 16L26 18Z"),
    ("Arch", "M14 52V28A18 18 0 0 1 50 28V52Q32 56 14 52Z"),
    ("Capsule", "M14 26A18 18 0 0 1 50 26V38A18 18 0 0 1 14 38Z"),
    ("Sprout", "M32 53C17 53 11 43 13 30C15 19 25 14 32 18C39 10 51 15 51 28C51 43 46 53 32 53Z"),
]
# Fixed WCAG 2.1 AA (>= 4.5:1) bot-identity swatches (bg, eye_ink, computed ratio)
PALETTE_10 = [
    ("Amber", "#B45309", "#FFFFFF", "5.02:1"), ("Cobalt", "#2563EB", "#FFFFFF", "5.17:1"),
    ("Emerald", "#047857", "#FFFFFF", "5.48:1"), ("Violet", "#7C3AED", "#FFFFFF", "5.70:1"),
    ("Rose", "#E11D48", "#FFFFFF", "4.70:1"), ("Teal", "#0F766E", "#FFFFFF", "5.47:1"),
    ("Indigo", "#4F46E5", "#FFFFFF", "6.29:1"), ("Terracotta", "#C2410C", "#FFFFFF", "5.18:1"),
    ("Slate", "#334155", "#FFFFFF", "10.35:1"), ("Ochre", "#CA8A04", "#18181B", "6.03:1"),
]
SHAPE_MAP = dict(SHAPES_14)
COLOR_MAP = {name: (bg, ink) for name, bg, ink, _ in PALETTE_10}


def _bot(shape, color, size=34, state="idle", cls="", shades=False, label="Bot"):
    fill, ink = COLOR_MAP[color]
    if state == "thinking":
        eyes = f'<g fill="{ink}"><circle class="w4641-d1" cx="23" cy="32" r="2.7"/><circle class="w4641-d2" cx="32" cy="32" r="2.7"/><circle class="w4641-d3" cx="41" cy="32" r="2.7"/></g>'
    elif state == "verified":
        eyes = f'<g fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 34L25 28L30 34"/><path d="M34 34L39 28L44 34"/><path d="M26 42Q32 47 38 42"/></g>'
    elif state == "failed":
        eyes = f'<g fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"><path d="M22 28L28 34M28 28L22 34"/><path d="M36 28L42 34M42 28L36 34"/></g>'
    elif shades:
        eyes = '<g fill="#111111" stroke="#FFFFFF" stroke-width="1.4"><rect x="17" y="26" width="13" height="9" rx="3"/><rect x="34" y="26" width="13" height="9" rx="3"/><path d="M30 30H34"/></g>'
    else:
        eyes = f'<g class="w4641-eyes" fill="{ink}"><rect x="22" y="26" width="5.5" height="10.5" rx="2.75"/><rect x="36.5" y="26" width="5.5" height="10.5" rx="2.75"/></g>'
    return f'<svg class="{cls}" width="{size}" height="{size}" viewBox="4 4 56 56" role="img" aria-label="{label}"><path d="{SHAPE_MAP[shape]}" fill="{fill}"/>{eyes}</svg>'


def _ico(d, size=15):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'


def wave4641_frames(*, add):
    # Frame 1 (#4636 / #4637): Alive Crew BotFaces & 14x10 Avatar Palette
    states = [
        ("idle", "Idle", "Staggered blink (4.6s, offset per bot)", "w4641-face-idle", "Diamond", "Amber", "Ready"),
        ("thinking", "Thinking", "Calm ••• morph inside eye slot", "w4641-face-think", "Cloud", "Violet", "Planning…"),
        ("working", "Working", "Eye-glance + shimmering 1-line tool label", "w4641-face-work", "Block", "Cobalt", '<span class="w4641-shimmer">Reading src/settings.ts…</span>'),
        ("verified", "Verified", "^ ^ smile flash once on verified pass", "", "Hexagon", "Emerald", '<span class="w4641-pill good">✓ 42/42 passed</span>'),
        ("needs-you", "Needs you", "Attentive pulse + non-color amber pill", "w4641-face-needs", "Shield", "Ochre", '<span class="w4641-pill wait">⚠ Approval</span>'),
        ("failed", "Failed", "Static X-eyes + subtle red status dot", "", "Squircle", "Rose", '<span class="w4641-pill bad"><i class="w4641-dot bad"></i>Exit 1</span>'),
    ]
    state_cards = "".join(
        f'<div class="w4641-card" data-bot-state="{st}"><div class="w4641-row">{_bot(sh, col, 38, st, cls, label=f"{t} bot")}<div><p class="w4641-title">{t}</p><p class="w4641-muted">{d}</p></div></div><div class="w4641-row">{b}</div></div>'
        for st, t, d, cls, sh, col, b in states
    )
    shapes_grid = "".join(
        f'<div class="w4641-cell" data-silhouette="{n.lower()}">{_bot(n, PALETTE_10[i % 10][0], 32, "idle", f"w4641-face-idle s{(i % 3) + 1}", label=n)}<span>{n}</span></div>'
        for i, (n, _) in enumerate(SHAPES_14)
    )
    swatches_grid = "".join(
        f'<div class="w4641-cell" data-palette-color="{n.lower()}" data-bg="{bg}" data-ink="{ink}" data-ratio="{r}"><svg width="28" height="28" viewBox="0 0 28 28" role="img" aria-label="{n} AA swatch"><rect width="28" height="28" rx="8" fill="{bg}"/><circle cx="10.5" cy="14" r="2.2" fill="{ink}"/><circle cx="17.5" cy="14" r="2.2" fill="{ink}"/></svg><b>{n}</b><span class="w4641-muted">{r} AA</span></div>'
        for n, bg, ink, r in PALETTE_10
    )
    f1 = (
        '<div class="w4641-wrap" data-overhaul-phase="1"><div class="w4641-page">'
        '<div class="w4641-head"><div><p class="w4641-title">Alive Crew BotFaces · Expressive Open-Eye Defaults (#4636 / #4637)</p>'
        '<p class="w4641-muted">All roles default to expressive open eyes; sunglasses remain an optional per-bot accessory.</p></div>'
        '<div class="w4641-row" data-sunglasses-toggle="optional">'
        + _bot("Shield", "Emerald", 28, "idle", "w4641-face-idle", label="Reviewer open-eye default")
        + '<span class="w4641-pill good">Default: Open eyes</span>'
        + _bot("Shield", "Emerald", 28, "idle", "", shades=True, label="Reviewer optional sunglasses")
        + '<span class="w4641-pill">Sunglasses: Optional</span></div></div>'
        f'<div class="w4641-grid3" data-state-table="6-states">{state_cards}</div>'
        f'<div class="w4641-card"><div class="w4641-head"><p class="w4641-title">14 Organic Silhouettes</p><span class="w4641-muted">Distinct forms with staggered idle blinks</span></div><div class="w4641-palette" data-silhouettes="14">{shapes_grid}</div></div>'
        f'<div class="w4641-card"><div class="w4641-head"><p class="w4641-title">10 AA-Contrast Colors (≥ 4.5:1 eye ink contrast)</p><span class="w4641-muted">14 × 10 = 140 legible Crew identities across Light, Dark &amp; Dim</span></div><div class="w4641-swatch-row" data-palette-colors="10">{swatches_grid}</div></div></div></div>'
    )
    add("Chat", "overhaul-botfaces-palette", "Product Overhaul · Alive Crew BotFaces & 14×10 Palette",
        "Orbyn Product Overhaul (#4641, Phases #4636/#4637): expressive open-eye BotFace defaults (sunglasses optional), 6-state micro-animation table (idle staggered blink, thinking ••• morph, working eye-glance + shimmering 1-line tool label, verified ^ ^ smile flash, needs-you attentive pulse, failed subtle dot), and 14 organic silhouettes × 10 AA-contrast colors. Light/Dark/Dim.", f1)

    # Frame 2 (#4637): Calm Core Workspace & Clean Worker Drawer
    b_chip = f'<span class="w4641-chip" data-mention="builder">{_bot("Block", "Cobalt", 14, label="Builder")}@Builder</span>'
    r_chip = f'<span class="w4641-chip" data-mention="reviewer">{_bot("Shield", "Emerald", 14, label="Reviewer")}@Reviewer</span>'
    f2 = (
        '<div class="w4641-wrap" data-overhaul-phase="2">'
        '<nav class="w4641-rail" aria-label="Calm workspace navigation" data-sidebar-mode="decluttered">'
        '<a class="w4641-nav" href="#search-chats">Quick jump<span class="grow"></span><span class="w4641-key">⌘K</span></a>'
        '<a class="w4641-nav" href="#chat-empty">New chat</a>'
        '<a class="w4641-nav active" href="#inbox" data-hub="inbox">Inbox<span class="grow"></span><span class="w4641-pill">2</span></a>'
        '<a class="w4641-nav" href="#crew-team" data-hub="crew">Crew</a>'
        '<a class="w4641-nav" href="#plugins-hub" data-hub="tools-apps">Tools &amp; Apps</a>'
        '<div class="over">Atlas</div>'
        '<a class="w4641-nav active" href="#chat-live">Remember notifications<span class="grow"></span><i class="w4641-dot"></i></a>'
        '<a class="w4641-nav" href="#chat-complete">Prepare beta release<span class="grow"></span><span class="w4641-muted">3h</span></a>'
        '<span class="grow"></span><a class="w4641-nav" href="#overhaul-settings-vault-bot">Settings</a></nav>'
        '<div class="workarea"><div class="w4641-topbar" data-topbar-budget="4">'
        '<div class="w4641-row grow"><strong>Remember notifications</strong><span class="w4641-pill w4641-mono">main</span></div>'
        '<a class="w4641-btn" href="#code-git">Git ▾</a><a class="w4641-btn" href="#crew-worker-record">Crew</a>'
        '<button type="button" class="w4641-btn" aria-label="More thread actions">•••</button></div>'
        '<div class="w4641-page">'
        f'<p class="w4641-muted">Chief of Staff handed the settings migration to {b_chip} and asked {r_chip} to check edge cases.</p>'
        f'<div class="w4641-dispatch" data-dispatch-card="hairline"><div class="w4641-head"><div class="w4641-row">{_bot("Block", "Cobalt", 22, label="Builder")}<b>Builder</b><span class="w4641-muted w4641-mono">wt/notify-prefs · Sonnet 4.6</span></div><span class="w4641-pill good">✓ 42/42 tests passed</span></div><div class="w4641-head"><span class="w4641-muted">Preserved explicit false preferences across team default sync.</span><a class="w4641-btn" href="#work-diff">Inspect diff →</a></div></div>'
        '<div class="w4641-row" data-live-activity-line="true">' + _bot("Shield", "Emerald", 22, "working", "w4641-face-work", label="Reviewer working") + '<b>Reviewer</b><span class="w4641-shimmer">Checking src/settings.ts · 6s</span></div>'
        '<div class="w4641-card raised" data-inline-choices="abc"><p class="w4641-title">How should team defaults merge on next sync?</p>'
        '<button type="button" class="w4641-choice rec"><span class="w4641-key">A</span><span>Keep explicit local choices</span><span class="grow"></span><span class="w4641-pill blue">Recommended</span></button>'
        '<button type="button" class="w4641-choice"><span class="w4641-key">B</span><span>Ask before overwriting</span></button>'
        '<button type="button" class="w4641-choice"><span class="w4641-key">C</span><span>Always apply team defaults</span></button></div>'
        '<div class="w4641-grid2"><div class="w4641-menu" role="menu" aria-label="Composer plus menu" data-composer-plus="4-items">'
        '<button type="button" role="menuitem" class="w4641-nav">Attach files</button><button type="button" role="menuitem" class="w4641-nav">Model &amp; effort</button>'
        '<button type="button" role="menuitem" class="w4641-nav">Permissions</button><button type="button" role="menuitem" class="w4641-nav">Tools &amp; MCP</button></div>'
        '<div class="w4641-card" data-empty-launchpad="warm"><p class="w4641-title">Warm Empty Launchpad</p><p class="w4641-muted">What are we working on today?</p>'
        '<div class="w4641-row"><a class="w4641-btn primary" href="#chat-empty">Start a thread</a><a class="w4641-btn" href="#switch-project">Open project</a><a class="w4641-btn" href="#crew-team">Ask Crew</a></div></div></div></div></div>'
        '<aside class="w4641-drawer" aria-label="Worker drawer" data-worker-drawer="clean" data-no-raw-xml="true">'
        '<div class="w4641-topbar"><div class="w4641-row grow">' + _bot("Block", "Cobalt", 24, "idle", "w4641-face-idle", label="Builder drawer") + '<strong>Builder · U2</strong></div><button type="button" class="w4641-btn" aria-expanded="false">Details</button></div>'
        '<div class="w4641-page"><p class="w4641-muted w4641-mono" data-worker-meta="1-line">wt/notify-prefs · Sonnet 4.6 · 14k tok</p>'
        '<div class="w4641-card"><p class="w4641-title">Task summary</p><p class="w4641-muted">Updated resolveSettings to check local preference before falling back to team defaults. Added 3 regression tests.</p><span class="w4641-pill good">✓ Clean transcript · No raw XML</span></div>'
        '<span class="grow"></span><div class="w4641-comp" data-worker-message-bar="single"><input class="grow" aria-label="Message U2 directly" placeholder="Message U2 directly…"><button type="button" class="w4641-btn primary">Send</button></div></div></aside></div>'
    )
    add("Chat", "overhaul-calm-workspace", "Product Overhaul · Calm Core Workspace & Clean Worker Drawer",
        "Orbyn Product Overhaul (#4641, Phase #4637): OG shell simplicity with hairline-accented Crew Dispatch Cards (@Builder/@Reviewer chips + LiveBotActivityLine), decluttered sidebar (Inbox, Crew, Tools & Apps hub), 4-element topbar, clean Worker Drawer (zero raw XML, 1-line metadata + Details, single message bar), inline [A]/[B]/[C] choice cards, 4-item composer + menu, and warm empty launchpad. Light/Dark/Dim.", f2)

    # Frame 3 (#4638): 7-Tab Settings, Local Encrypted Vault & Per-Bot Editor
    tabs_7 = [("general", "General"), ("crew-bots", "Crew & Bots"), ("providers", "Providers & Models"), ("safety", "Permissions & Safety"), ("vault", "Vault"), ("budgets", "Usage & Budgets"), ("shortcuts", "System & Shortcuts")]
    nav_7 = "".join(
        f'<button type="button" class="w4641-nav{" active" if tid == "vault" else ""}" data-settings-tab="{tid}"'
        + (' aria-current="page"' if tid == "vault" else "") + f'>{lbl}</button>'
        for tid, lbl in tabs_7
    )
    f3 = (
        '<div class="w4641-wrap" data-overhaul-phase="3"><nav class="w4641-rail" aria-label="Consolidated 7-tab settings" data-settings-tabs="7">'
        '<a class="w4641-nav" href="#overhaul-calm-workspace">← Return to workspace</a><input class="field" type="search" aria-label="Search settings" placeholder="Search settings">' + nav_7 + '</nav>'
        '<div class="w4641-page"><div class="w4641-card raised" data-vault-panel="encrypted">'
        '<div class="w4641-head"><div class="w4641-row"><p class="w4641-title">Vault</p><span class="w4641-pill good">AES-256-GCM · Local Keychain</span></div><button type="button" class="w4641-btn primary">+ Add secret</button></div>'
        '<div class="w4641-row" role="tablist" aria-label="Vault categories" data-vault-categories="5">'
        '<button type="button" role="tab" aria-selected="true" class="w4641-pill blue">All</button><button type="button" role="tab" aria-selected="false" class="w4641-pill">Env secrets</button>'
        '<button type="button" role="tab" aria-selected="false" class="w4641-pill">API tokens</button><button type="button" role="tab" aria-selected="false" class="w4641-pill">Logins</button><button type="button" role="tab" aria-selected="false" class="w4641-pill">Contact info</button></div>'
        '<table class="w4641-table"><thead><tr><th>Name</th><th>Category</th><th>Value</th><th>Action</th></tr></thead><tbody>'
        '<tr><td class="w4641-mono">OPENAI_API_KEY</td><td>Env secrets</td><td class="w4641-mono">••••4k9a</td><td><button type="button" class="w4641-btn">Copy</button></td></tr>'
        '<tr><td class="w4641-mono">GITHUB_TOKEN</td><td>API tokens</td><td class="w4641-mono">••••8m2p</td><td><button type="button" class="w4641-btn">Copy</button></td></tr>'
        '<tr><td>staging.atlas.test</td><td>Logins</td><td class="w4641-mono">qa-bot · ••••</td><td><button type="button" class="w4641-btn">Reveal</button></td></tr>'
        '<tr><td>release-bot@atlas.test</td><td>Contact info</td><td>Atlas Release Bot</td><td><button type="button" class="w4641-btn">Edit</button></td></tr></tbody></table></div>'
        '<div class="w4641-grid2"><div class="w4641-card" data-usage-budgets="dollar-caps">'
        '<div class="w4641-head"><p class="w4641-title">Usage &amp; Budgets</p><span class="w4641-pill">$18.40 / $50.00</span></div>'
        '<div class="w4641-meter" role="progressbar" aria-label="Monthly budget usage: $18.40 of $50.00" aria-valuenow="36" aria-valuemin="0" aria-valuemax="100"><i></i></div>'
        '<p class="w4641-muted">Monthly dollar cap $50.00 · Warn at 80% · Pause Crew runs at 100%.</p></div>'
        '<div class="w4641-card" data-system-shortcuts="true"><p class="w4641-title">System &amp; Shortcuts</p>'
        '<div class="w4641-head"><span>Dictate (push-to-talk / toggle)</span><span class="w4641-key">⌘D</span></div>'
        '<div class="w4641-head"><span>Point &amp; Chat (screen overlay)</span><span class="w4641-key">⌥ Space</span></div></div></div>'
        '<div class="w4641-grid2"><div class="w4641-card raised" data-per-bot-editor="true">'
        '<div class="w4641-head"><div class="w4641-row">' + _bot("Block", "Cobalt", 34, "idle", "w4641-face-idle", label="Builder editor") + '<div><p class="w4641-title">Per-Bot Editor · Builder</p><p class="w4641-muted">Shape: Block · Cobalt AA · Sunglasses: Off</p></div></div><span class="w4641-pill">Sonnet 4.6 · Medium</span></div>'
        '<p class="w4641-muted">Voice: Cove (1.0x) · Permissions: Supervised · Instructions: Keep diffs focused and run tests.</p></div>'
        '<div class="w4641-card raised" role="dialog" aria-label="Add MCP Server" data-add-mcp-modal="true">'
        '<div class="w4641-head"><p class="w4641-title">+ Add MCP Server</p><span class="w4641-pill blue">Stdio · HTTP</span></div>'
        '<p class="w4641-muted w4641-mono">Name: atlas-docs-mcp · Cmd: npx -y @atlas/docs-mcp</p>'
        '<p class="w4641-muted">Vault binding: <code>vault://DOCS_API_TOKEN</code> (never stored in plaintext)</p>'
        '<div class="w4641-row"><button type="button" class="w4641-btn">Test connection</button><button type="button" class="w4641-btn primary">Add server</button></div></div></div></div></div>'
    )
    add("Chat", "overhaul-settings-vault-bot", "Product Overhaul · 7-Tab Settings, Vault & Per-Bot Editor",
        "Orbyn Product Overhaul (#4641, Phase #4638): 7-tab Settings consolidation (General, Crew & Bots, Providers & Models, Permissions & Safety, Vault, Usage & Budgets with dollar caps, System & Shortcuts with ⌘D Dictate and ⌥ Space Point & Chat), Local Encrypted Vault (All, Env secrets, API tokens, Logins, Contact info), Per-Bot editor, and in-app + Add MCP Server modal. Light/Dark/Dim.", f3)

    # Frame 4 (#4639): Full-Duplex Streaming Voice & Dual Composer
    mic_svg = _ico('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>', 15)
    wave_svg = _ico('<path d="M4 12v0M8 8v8M12 5v14M16 8v8M20 12v0"/>', 16)
    send_svg = _ico('<path d="M12 19V5M5 12l7-7 7 7"/>', 16)
    voices = [("Sage", "Warm & calm", "Chief of Staff", True), ("Cove", "Crisp & clear", "Builder", False), ("Juniper", "Bright & steady", "", False), ("Ember", "Low & focused", "Reviewer", False), ("Vale", "Neutral studio", "", False), ("Breeze", "Light & fast", "", False)]
    voice_cards = "".join(
        f'<div class="w4641-card" data-voice-card="{v.lower()}"><div class="w4641-head"><div><b>{v}</b><p class="w4641-muted">{t}</p></div>'
        + f'<button type="button" class="w4641-btn" aria-label="{"Pause preview " + v if pl else "Preview " + v}" aria-pressed="{"true" if pl else "false"}">{"❚❚" if pl else "▷"}</button></div>'
        + (f'<span class="w4641-pill blue" data-active-bot-badge="true">Active: {b}</span>' if b else '<span class="w4641-muted">Available</span>') + '</div>'
        for v, t, b, pl in voices
    )
    f4 = (
        '<div class="w4641-wrap" data-overhaul-phase="4"><div class="w4641-page"><div class="w4641-grid2">'
        '<div class="w4641-card" data-dual-composer="empty"><div class="w4641-head"><p class="w4641-title">Dual Composer · Empty Input</p><span class="w4641-muted">Primary button = Start voice chat</span></div>'
        f'<div class="w4641-comp"><button type="button" class="w4641-btn" aria-label="Composer menu">+</button><input class="grow" aria-label="Empty composer input" placeholder="Ask Chief of Staff…"><button type="button" class="w4641-mic-btn" title="Click or hold ⌘D to dictate" aria-label="Click or hold ⌘D to dictate">{mic_svg}</button><button type="button" class="w4641-voice-btn" aria-label="Start voice chat" title="Start voice chat">{wave_svg}</button></div>'
        '<p class="w4641-muted">Tooltip: Click or hold ⌘D to dictate · Primary circular waveform starts full-duplex voice.</p></div>'
        '<div class="w4641-card" data-dual-composer="typing"><div class="w4641-head"><p class="w4641-title">Dual Composer · Typing Input</p><span class="w4641-muted">Morphs cleanly to ↑ Send</span></div>'
        f'<div class="w4641-comp"><button type="button" class="w4641-btn" aria-label="Composer menu">+</button><input class="grow" aria-label="Typing composer input" value="Keep explicit choices when defaults sync"><button type="button" class="w4641-mic-btn" title="Click or hold ⌘D to dictate" aria-label="Click or hold ⌘D to dictate">{mic_svg}</button><button type="button" class="w4641-voice-btn" aria-label="Send message" title="Send">{send_svg}</button></div>'
        '<p class="w4641-muted">On any keystroke, waveform morphs to ↑ Send while ⌘D Dictate stays beside it.</p></div></div>'
        '<div class="w4641-grid2"><div class="w4641-card raised" data-voice-picker="2-col">'
        '<div class="w4641-head"><p class="w4641-title">Voice Picker</p><button type="button" class="w4641-pill" data-voice-lang="auto">Language: Auto-detect ▾</button></div>'
        '<div class="w4641-head" data-speed-slider="0.75-1.5"><span class="w4641-muted">Speed</span><input type="range" min="0.75" max="1.5" step="0.05" value="1.1" aria-label="Voice speed 0.75x to 1.5x"><span class="w4641-mono">1.1x (0.75x–1.5x)</span></div>'
        f'<div class="w4641-grid2">{voice_cards}</div></div>'
        '<div class="w4641-voice-overlay" role="dialog" aria-label="Live Voice Call" data-voice-overlay="full-duplex">'
        '<span class="w4641-pill good"><i class="w4641-dot"></i>Full-duplex streaming · Listening</span><div class="w4641-aura">'
        + _bot("Diamond", "Amber", 46, "working", "w4641-face-work", label="Chief of Staff live call")
        + '</div><p class="w4641-title">Chief of Staff · Sage (1.1x)</p><div class="w4641-wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>'
        '<p class="w4641-muted">“Checking whether explicit false survives the next team sync — interrupt anytime.”</p>'
        '<div class="w4641-row"><button type="button" class="w4641-btn">Mute (M)</button><button type="button" class="w4641-btn">Interrupt</button><button type="button" class="w4641-btn danger">End call (Esc)</button></div></div></div></div></div>'
    )
    add("Chat", "overhaul-voice-duplex", "Product Overhaul · Full-Duplex Voice & Dual Composer",
        "Orbyn Product Overhaul (#4641, Phase #4639): dual composer with secondary mic (Click or hold ⌘D to dictate) and primary circular Start voice chat waveform button morphing to ↑ Send on typing, curated 2-column Voice Picker (Speed slider 0.75x–1.5x, 1-click preview ▷, active bot badge, Language: Auto-detect), and sleek Live Voice Call full-duplex overlay. Light/Dark/Dim.", f4)

    # Frame 5 (#4640): Computer Use Native macOS Drag-to-Grant TCC & Live Preview
    f5 = (
        '<div class="w4641-wrap" data-overhaul-phase="5"><div class="w4641-page"><div class="w4641-card" data-macos-settings="tcc">'
        '<div class="w4641-head"><p class="w4641-title">macOS System Settings › Privacy &amp; Security › Accessibility</p><span class="w4641-pill wait">Drop target active</span></div>'
        '<div class="w4641-card raised"><div class="w4641-head"><span>Allow applications below to control your computer and record screen sessions:</span><span class="w4641-muted">Drop Orbyn.app here</span></div>'
        '<div class="w4641-head"><span>Orbyn.app</span><span class="w4641-pill wait">Waiting for grant…</span></div></div></div>'
        '<div class="w4641-nspanel" role="region" aria-label="Orbyn Computer Use permission panel" data-nspanel="non-activating">'
        + _bot("Block", "Cobalt", 38, "working", "w4641-face-work", label="Watching BotFace")
        + '<div class="grow"><div class="w4641-row"><p class="w4641-title">Grant Computer Use in 2 quick drops</p><span class="w4641-row" data-step-dots="2" aria-label="Step 1 of 2: Accessibility, next Screen Recording"><i class="w4641-dot"></i><i class="w4641-dot sub"></i><span class="w4641-muted">1/2 · Accessibility → 2/2 · Screen Recording</span></span></div>'
        '<p class="w4641-muted">Borderless non-activating NSPanel docked below System Settings · Auto-dismisses immediately on grant.</p></div>'
        '<button type="button" class="w4641-drag-pill" draggable="true" data-drag-grant="true">Orbyn Computer Use ⋮⋮</button><button type="button" class="w4641-btn">Later</button></div>'
        '<div class="w4641-grid2" data-bots-computer-preview="awake-asleep">'
        '<div class="w4641-thumb" data-computer-state="awake"><div class="w4641-head"><div class="w4641-row">' + _bot("Block", "Cobalt", 22, "working", "w4641-face-work", label="Builder awake") + '<b>Bot’s computer</b></div><span class="w4641-pill good"><i class="w4641-dot"></i>Awake</span></div>'
        '<div class="w4641-card"><span class="w4641-mono">localhost:3000/settings · 1280×800</span><span class="w4641-shimmer">Builder inspecting toggle contrast…</span></div>'
        '<div class="w4641-row"><a class="w4641-btn primary" href="#preview">Watch live</a><a class="w4641-btn" href="#crew-workspaces-takeover">Take control</a></div></div>'
        '<div class="w4641-thumb asleep" data-computer-state="asleep"><div class="w4641-head"><div class="w4641-row">' + _bot("Block", "Slate", 22, "idle", "", label="Builder asleep") + '<b>Bot’s computer</b></div><span class="w4641-pill"><i class="w4641-dot sub"></i>Asleep</span></div>'
        '<div class="w4641-card"><span class="w4641-muted">Isolated desktop paused · 0% CPU · Screen blanked</span></div>'
        '<div class="w4641-row"><button type="button" class="w4641-btn">Wake computer</button></div></div></div></div></div>'
    )
    add("Chat", "overhaul-computer-use-tcc", "Product Overhaul · Computer Use Drag-to-Grant TCC & Live Preview",
        "Orbyn Product Overhaul (#4641, Phase #4640): borderless non-activating macOS NSPanel docked below System Settings with draggable Orbyn Computer Use ⋮⋮ pill, 2-step dots (Accessibility & Screen Recording), watching BotFace, auto-dismiss on grant, plus Bot's computer Awake and Asleep live mini-thumbnails. Light/Dark/Dim.", f5)
