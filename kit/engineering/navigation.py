"""Sidebar Work frames (#3918): Usage, Skills, Memory and Security review active in the existing Work list."""


def navigation_frames(*, add, link, glyph, face, line, box, controls, icon, chat_nav, field):
    skill_rows = [
        ("accessibility-check", "Check keyboard focus, labels and contrast before shipping a UI change.", "Accessibility"),
        ("offline-startup", "Verify the app starts and reads saved choices without a connection.", "Reliability"),
        ("migration-review", "Compare old and new data shapes and require a reversible step.", "Data"),
        ("test-gaps", "Find behaviour changed without a matching check and suggest the missing case.", "Testing"),
        ("diff-hygiene", "Keep changes small, scoped and free of unrelated files.", "Review"),
        ("release-notes", "Summarise user-visible changes in plain words without internal jargon.", "Docs"),
    ]
    skill_cards = "".join(
        '<button type="button" class="skills-card"><span class="skills-row-main"><strong>' + name
        + '</strong><span class="skills-description">' + desc + '</span></span>'
        + '<span class="skills-foot"><span class="pill sm">' + category + '</span></span></button>'
        for name, desc, category in skill_rows)
    skills = (
        chat_nav(True, destination="work-skills", selected="work-skills")
        + '<div class="workarea"><div class="skills-page">'
        + '<header class="skills-heading"><h1>Skills</h1><span class="skills-subtitle">6 built in</span></header>'
        + '<div class="skills-filters" role="group" aria-label="Filter skills"><div class="skills-chip-rail">'
        + '<button type="button" class="skills-filter" aria-pressed="true">All</button>'
        + '<button type="button" class="skills-filter" aria-pressed="false">Accessibility</button>'
        + '<button type="button" class="skills-filter" aria-pressed="false">Data</button>'
        + '<button type="button" class="skills-filter" aria-pressed="false">Docs</button>'
        + '<button type="button" class="skills-filter" aria-pressed="false">Reliability</button>'
        + '<button type="button" class="skills-filter" aria-pressed="false">Review</button>'
        + '<button type="button" class="skills-filter" aria-pressed="false">Testing</button>'
        + '</div><label class="skills-search">' + icon("search")
        + '<input type="search" aria-label="Search skills" placeholder="Search skills"></label></div>'
        + '<div class="skills-content"><div class="skills-group-head"><span>Built in</span><span class="pill sm">6</span></div>'
        + '<div class="skills-grid" role="list" aria-label="Built-in skills">' + skill_cards + '</div></div>'
        + '</div></div>'
    )
    add("Work", "work-skills", "Skills",
        """Sidebar Work frame (#3918): the existing sidebar Work section lists Crew, Reviews, Issues, Scheduled, Plugins, Usage, Skills, Memory and Security review; Skills is active. Current Skills library page: heading Skills with 6 built in, category filters (All selected, Accessibility, Data, Docs, Reliability, Review, Testing) and Search skills, then the Built in list of six skill cards with name, description and category pill (fictional placeholder data). Light, Dark and Dim.""",
        skills)

    memory_rows = [
        ("Keep explicit notification choices", "Only use the team default when there is no saved choice.", "Approved", "good", "This project (Atlas)", "You", "2m"),
        ("Run the keyboard check before merge", "Keyboard and focus checks are required for settings dialogs.", "Approved", "good", "Personal", "You", "1h"),
        ("Offline startup keeps saved choices", "Saved preferences are read before the connection is checked.", "Stale", "muted", "This project (Atlas)", "Reviewer", "Yesterday"),
    ]
    memory_list = "".join(
        '<li><button type="button" class="mem-row" aria-pressed="false">'
        + '<div class="mem-row-top"><span class="mem-row-title">' + title
        + '</span><span class="pill ' + tone + ' sm">' + status + '</span></div>'
        + '<p class="mem-row-lesson">' + lesson + '</p>'
        + '<div class="mem-row-meta"><span>' + scope + '</span><span>·</span><span>' + author
        + '</span><span>·</span><time>' + stamp + '</time></div></button></li>'
        for title, lesson, status, tone, scope, author, stamp in memory_rows)
    memory = (
        chat_nav(True, destination="work-memory", selected="work-memory")
        + '<div class="workarea"><div class="mem-main">'
        + '<header class="mem-head"><div class="mem-head-title"><h1>Memory</h1><span class="mem-count">4 memories</span></div>'
        + '<button type="button" class="primary">Add memory</button></header>'
        + '<div class="mem-controls"><div class="mem-seg" role="group" aria-label="Memory scope filter">'
        + '<button type="button" aria-pressed="true">All</button>'
        + '<button type="button" aria-pressed="false">This project</button>'
        + '<button type="button" aria-pressed="false">Personal</button></div>'
        + '<label class="mem-search">' + icon("search")
        + '<input type="search" aria-label="Search memory" placeholder="Search memory"></label></div>'
        + '<section class="mem-needs-you" aria-labelledby="mem-needs-you-heading">'
        + '<div class="mem-section-head"><h2 id="mem-needs-you-heading">Needs you</h2><span class="pill wait sm">1</span></div>'
        + '<ul class="mem-pending-list" aria-label="Pending memory suggestions"><li class="mem-pending-card">'
        + '<button type="button" class="mem-pending-select"><span class="mem-row-title">Keep keyboard focus in the dialog</span>'
        + '<span class="mem-row-lesson">When a dialog closes, return focus to the control that opened it.</span>'
        + '<span class="mem-row-meta"><span>This project</span><span>·</span><span>Suggested by Reviewer</span></span></button>'
        + '<div class="mem-pending-actions"><button type="button">Discard</button><button type="button" class="primary">Save</button></div>'
        + '</li></ul></section>'
        + '<section class="mem-section" aria-labelledby="mem-saved-heading">'
        + '<div class="mem-section-head"><h2 id="mem-saved-heading">Saved memories</h2></div>'
        + '<ul class="mem-list" aria-label="Saved memories">' + memory_list + '</ul></section>'
        + '</div></div>'
    )
    add("Work", "work-memory", "Memory",
        """Sidebar Work frame (#3918): the existing sidebar Work section lists Crew, Reviews, Issues, Scheduled, Plugins, Usage, Skills, Memory and Security review; Memory is active. Current Memory page: Memory heading with 4 memories and Add memory, scope filter (All selected, This project, Personal) and Search memory, Needs you with one pending suggestion (Discard/Save), and Saved memories with three rows (Approved/Stale, scope, author, time; fictional placeholder data). Light, Dark and Dim.""",
        memory)

    security = (
        chat_nav(True, destination="work-security-review", selected="work-security-review", full_work=True)
        + '<div class="workarea"><div class="scroll"><div class="psr-page"><div class="psr-layout">'
        '<div class="psr-main"><section class="psr-card" aria-label="Start private security review">'
        '<div class="psr-card-head"><div><h2 class="psr-title">Private security review</h2>'
        '<p class="psr-subtitle">Choose exact changed text files to review. Nothing runs automatically, and results stay in owner-only local storage.</p></div>'
        '<button type="button" class="psr-btn-ghost">Refresh scope</button></div>'
        '<div class="psr-field-row"><label class="psr-label" for="psr-project-select">Project</label>'
        '<select id="psr-project-select" class="psr-select"><option>Atlas</option></select></div>'
        '<dl class="psr-meta-grid">'
        '<div><dt>Base revision</dt><dd class="psr-mono">main</dd></div>'
        '<div><dt>Head revision</dt><dd class="psr-mono" title="a41c9e2b7c4d">a41c9e2</dd></div>'
        '<div><dt>Eligible files</dt><dd>3</dd></div>'
        '<div><dt>Selected</dt><dd>1</dd></div>'
        '</dl>'
        '<div class="psr-section"><h3 class="psr-section-title">Changed text files</h3><ul class="psr-file-list">'
        '<li class="psr-file-item"><label class="psr-check-label"><input type="checkbox" checked><span class="psr-mono">web/src/settings.ts</span></label></li>'
        '<li class="psr-file-item"><label class="psr-check-label"><input type="checkbox"><span class="psr-mono">web/src/notifications.ts</span></label></li>'
        '<li class="psr-file-item"><label class="psr-check-label"><input type="checkbox"><span class="psr-mono">docs/notifications.md</span></label></li>'
        '</ul></div>'
        '<div class="psr-section"><h3 class="psr-section-title">Exact redacted material preview</h3>'
        '<div class="psr-preview-list"><div class="psr-preview-file">'
        '<div class="psr-preview-file-head"><span class="psr-mono">web/src/settings.ts</span><span class="psr-chip">1 value redacted</span></div>'
        '<pre class="psr-code-block">const token = "[REDACTED]";\nreturn resolveSettings(local, team);</pre>'
        '</div></div></div>'
        '<div class="psr-section psr-disclosure"><p class="psr-disclosure-bar">'
        '<span>Claude SDK · <span class="psr-mono">sonnet-4.6</span></span><span aria-hidden="true">·</span>'
        '<span>Sent to provider</span><span aria-hidden="true">·</span><span>Estimated $0.02</span></p>'
        '<details class="psr-disclosure-details"><summary>Disclosure details</summary><dl class="psr-disclosure-list">'
        '<div><dt>Retention terms</dt><dd>Provider keeps the redacted request for 30 days; the report stays in owner-only local storage on this device.</dd></div>'
        '<div><dt>Permissions required</dt><dd>Local authenticated owner with trusted access to this project.</dd></div>'
        '<div><dt>Snapshot digest</dt><dd class="psr-mono" title="sha256:9f2c4a7e6b1d">sha256:9f2c4a7e</dd></div>'
        '</dl></details></div>'
        '<div class="psr-confirm-box"><label class="psr-check-label"><input type="checkbox">'
        '<span>I confirm that I am authorized to review these selected redacted files and understand the disclosure and retention terms.</span></label></div>'
        '<div class="psr-actions"><button type="button" class="psr-btn-primary" disabled>Request private review</button>'
        '<span class="psr-disabled-reason">Confirm the redacted scope and disclosure terms above.</span></div>'
        '</section></div>'
        '<aside class="psr-history" aria-label="Saved private reports"><div class="psr-card">'
        '<h3 class="psr-section-title">Private reports</h3>'
        '<p class="psr-muted">Owner-only local reports for Atlas.</p>'
        '<p class="psr-muted">No saved reports yet.</p>'
        '</div></aside>'
        '</div></div></div></div>'
    )
    add("Work", "work-security-review", "Security review",
        """Sidebar Work frame (#3918): the existing sidebar Work section lists Crew, Reviews, Issues, Scheduled, Plugins, Usage, Skills, Memory and Security review; Security review is active. Start state: Private security review with Atlas selected, head a41c9e2, 3 eligible files and 1 selected (web/src/settings.ts), redacted preview (1 value redacted, fictional placeholder), Claude SDK · sonnet-4.6 disclosure with retention terms and snapshot digest, unchecked confirmation and disabled Request private review with its reason. Private reports is empty. Light, Dark and Dim.""",
        security)

    narrow_chat = (
        chat_nav(True, destination="work", selected="", full_work=True)
        + '<div class="workarea"><div class="bar"><strong>Remember notifications</strong></div>'
        + '<div class="scroll"><div class="measure copy">'
        + '<p class="user">Keep my notification choices when the team changes its defaults.</p>'
        + '<p class="reply">I found the reset in settings.ts. I’ll keep explicit choices and use team defaults only for new profiles.</p>'
        + '</div></div></div>'
        + '<div class="drawer-scrim" aria-hidden="true"></div>'
    )
    add("Work", "work-sidebar-narrow", "Work sidebar · narrow drawer",
        """Narrow 420 px Sidebar Work frame (#3918): the slide-over sidebar drawer is open over the chat with Work expanded and no Work entry active. Rows keep the desktop order and labels (Crew, Reviews, Issues, Scheduled, Plugins, Usage, Skills, Memory, Security review); every row stays reachable inside the one scrolling sidebar, and selecting a row closes the drawer. Light, Dark and Dim.""",
        narrow_chat, narrow=True, drawer=True)
