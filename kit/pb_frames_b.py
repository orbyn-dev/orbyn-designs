"""Parity batch 2, part B: J26 usage-limit recovery banner, K15 element inspector, K26 background work pause rules, K55 settings breadcrumb, K59 Welcome gaps.

Code decides (orbyn-engineering origin/main, read only): web/src/features/thread/ThreadBanners.tsx (LimitBanner: Resume, Resume at reset or Cancel auto-resume, Snooze until reset or Wake now, the countdown and “The wait is over.”),
web/e2e/real/limits.spec.ts, ThreadLifecycle/ThreadLimit (resets_at, resume_at), settings/pages/Appearance.tsx (ThemeEditorPage: a token list, no inspector), settings/sections/GeneralSection.tsx
(Activity profile, git fetch and provider health minutes, keep awake; no pause rules), web/src/features/onboarding/WelcomePage.tsx (Use for new threads, Recent projects),
Crew escape pages (crumb Settings › Crew › ...; Back to ... in a narrow window), docs/parity.md rows J26, K15, K26, K55, K59, H34.
"""
import re

SRC_J26 = ('Beta: all of it is in the app (ThreadBanners.tsx LimitBanner; the buttons, the countdown and the toasts are the app’s words). Sample: the engine’s message and the times are examples.')
SRC_K15 = ('Beta: the app’s theme editor edits the palette token by token and has no element inspector yet, and Engineering 1 builds it this sprint (parity K15). The token names and labels are the app’s (THEME_TOKENS). Sample: values and the elements shown are examples.')
SRC_K26 = ('Beta: the Activity profile choice and the two intervals are in the app. Not in the app yet, and Engineering 1 builds it this sprint: a cadence of its own for each profile, and the pause rules (screen locked, on battery, low-power mode); the profile and interval values are stored with nothing reading them yet '
           'and there is no pause behaviour (parity K26). Sample: the minutes are examples.')
SRC_K55 = ('Beta: Settings has the section list and section links but no breadcrumb yet, and Engineering 1 builds it this sprint (parity K55). The wording follows the Crew escape pages: ancestors in grey with a chevron, the current page in bold, and in a 640 px window or a 320 px panel “Back to …” '
           'instead (Settings › Crew › Reviewer backtest). On a wide window the breadcrumb replaces the back link; the back link stays on a narrow one. Sample: pages are examples.')
SRC_K59 = ('Beta: the one-page Welcome is built (WelcomePage.tsx: Agents, Use for new threads, Projects with New project, Clone a repository and Add a folder, Recent projects) and is drawn by the merged t3gap-welcome-page frames, which these frames do not repeat: they add what those lack. '
           'The first run opens the welcome steps (K35); once they are finished or skipped an empty home shows Welcome where the old empty home was. With projects the home stays the draft view and Welcome stays in the command palette (the Welcome entry under Actions). '
           'Recent projects lists the person’s own projects, so on an empty home it says “Projects you open or clone show up here.” Sample: projects, paths and times are examples.')


def frames(L):
    ic = L.ic
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    def into_app(html, overlay):
        assert html.endswith('</div></div>')
        return html[:-len('</div></div>')] + overlay + '</div></div>'

    # =============================================================== J26: usage limit recovery banner
    BAR = ('<span aria-hidden="true" style="display:inline-block;width:110px;height:4px;border-radius:2px;background:var(--line2);position:relative;vertical-align:middle;margin-left:8px">'
           '<i style="position:absolute;left:0;top:0;bottom:0;width:%d%%;border-radius:2px;background:var(--amber-text)"></i></span>')

    def limit(msg, reset='Resets Fri 3:40 PM.', left=None, share=60, btns=(), over=False, ring=None):
        text = '<b style="color:var(--amber-text);font-weight:500">Rate limited</b> ' + msg + ((' ' + reset) if reset else '') + (' The wait is over.' if over else '')
        count = ('<span class="t2" style="font-size:12.5px;display:inline-flex;align-items:center">Try again in <b style="font-weight:500;color:var(--t1);margin-left:4px">%s</b>.%s</span>' % (left, BAR % share)) if left else ''
        bs = ''.join('<span class="ghost sm" role="button"%s>%s%s</span>' % (' style="outline:2px solid var(--t1);outline-offset:2px"' if ring == b[0] else '', ic(b[1]) if b[1] else '', b[0]) for b in btns)
        return ('<div class="banner warn" role="group" aria-label="Limited" style="flex-direction:column;align-items:stretch;gap:8px;margin:0">'
                '<div style="display:flex;gap:10px;align-items:flex-start">%s<span role="status" style="line-height:1.45">%s</span></div>'
                '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">%s<span style="margin-left:auto;display:flex;gap:6px;flex-wrap:wrap">%s</span></div></div>' % (ic('chart', 'ic sm', 'flex:none;margin-top:1px;color:var(--amber-text)'), text, count, bs))

    MSG = 'You’ve hit your usage limit.'
    B_WAIT = [('Resume', 'refresh'), ('Resume at reset', ''), ('Snooze until reset', 'clock')]
    B_SCHED = [('Resume', 'refresh'), ('Cancel auto-resume', ''), ('Snooze until reset', 'clock')]
    B_SNOOZE = [('Resume', 'refresh'), ('Resume at reset', ''), ('Wake now', 'clock')]
    CONV_J = ('<div class="tl"><div class="col"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div><div class="steps"><div class="step">%s Read 4 files</div>'
              '<div class="step">%s Edited <span class="t2">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div></div></div></div>' % (ic('eye'), ic('edit')))

    def jwin(banner, side_mark='Limited', status='<span class="dot amber"></span>Limited', conv=None, narrow=False, extra=''):
        tl = conv or CONV_J
        # the banner sits at the foot of the conversation, above the composer
        tl = tl[:-len('</div></div>')] + '<div style="margin-top:16px">%s</div></div></div>' % banner if banner else tl
        head = L.thread_head(sub_extra='<span class="status">%s</span>' % status)
        head = head.replace('<span class="icb on" role="button" aria-label="Show side panel">', '<span class="icb" role="button" aria-label="Show side panel">')
        main = '<div class="ecol">%s%s%s</div>' % (head, tl, L.COMPOSER)
        if narrow:
            return L.narrow(main, w=640, h=700, extra=extra)
        side = L.ASIDE_T
        old = '<span class="nm">Fix login redirect</span>'
        i = side.index(old) + len(old)
        j = side.index('</div>', i)
        mark = '<span class="n"></span>' if side_mark is None else ('<span class="n amber">%s</span>' % side_mark if side_mark else '<span class="n"><i class="spin" aria-label="Working"></i></span>')
        side = side[:i] + mark + side[j:]
        return L.wide(side, main, extra=extra)

    add('pb-j26-waiting', 'Thread: usage limit stop with a wait ahead', 'Beta',
        'Beta. An engine stopped on a limit and said when it returns. The banner at the foot of the conversation has the engine’s words, the reset time, a countdown with a bar for how much of the wait has passed, and three actions: Resume (continue now), '
        'Resume at reset (send Continue when the allowance returns) and Snooze until reset (hide the thread until then). The thread’s row in the left bar says Limited. The two defaults are the Chat settings Resume after usage limits and Snooze until limits reset. ' + SRC_J26,
        jwin(limit(MSG, left='1h 12m', btns=B_WAIT)))
    add('pb-j26-scheduled', 'Thread: Resume at reset is scheduled', 'Beta',
        'Beta. After Resume at reset the button becomes Cancel auto-resume; nothing else on the banner changes. When the reset comes the app sends “Continue where you left off.” itself (also after a restart, before queued messages), the same message Resume sends. ' + SRC_J26,
        jwin(limit(MSG, left='1h 12m', btns=B_SCHED)))
    add('pb-j26-snoozed', 'Thread: snoozed until the reset', 'Beta',
        'Beta. After Snooze until reset the thread leaves the working list until the allowance returns, and the banner’s third action becomes Wake now, which ends the snooze without starting a run. Resume and Resume at reset stay. ' + SRC_J26,
        jwin(limit(MSG, left='1h 12m', btns=B_SNOOZE), side_mark='Snoozed', status='<span class="dot amber"></span>Snoozed'))
    add('pb-j26-over', 'Thread: the wait is over', 'Beta',
        'Beta. When the reset time has passed the countdown goes away and the line adds “The wait is over.”; Resume at reset and Snooze have nothing left to wait for, so Resume is the one action. ' + SRC_J26,
        jwin(limit(MSG, over=True, btns=[('Resume', 'refresh')])))
    add('pb-j26-no-reset', 'Thread: the engine gave no reset time', 'Beta',
        'Beta. Some engines stop without saying when the allowance returns. There is no countdown and no Resets, so nothing can be scheduled: Resume is the only action and the thread waits for the person. ' + SRC_J26,
        jwin(limit('Usage limit reached.', reset='', btns=[('Resume', 'refresh')])))
    conv_resumed = ('<div class="tl"><div class="col"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div><div class="steps"><div class="step">%s Read 4 files</div>'
                    '<div class="step">%s Edited <span class="t2">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div></div>'
                    '<div class="you">Continue where you left off.</div><div class="steps"><div class="step">%s Read <span class="t2">auth/session.ts</span></div></div></div></div>' % (ic('eye'), ic('edit'), ic('eye')))
    add('pb-j26-resumed', 'Thread: resumed', 'Beta',
        'Beta. Resume, or a scheduled resume when the reset arrives, sends “Continue where you left off.” as the person’s next message. The limit is cleared, so the banner is gone, the header says Running and the row’s Limited mark gives way to the spinner. ' + SRC_J26,
        jwin('', side_mark='', status='<i class="spin" aria-label="Running"></i>Running', conv=conv_resumed))
    add('pb-j26-cancelled', 'Thread: auto-resume cancelled', 'Beta',
        'Beta. Cancel auto-resume takes the schedule off the thread and the button goes back to Resume at reset (it has the focus ring because it was just pressed). The thread waits for the person again. No message is shown: the label is the whole change. ' + SRC_J26,
        jwin(limit(MSG, left='1h 12m', btns=B_WAIT, ring='Resume at reset')))
    toast = ('<div class="toast" role="status" style="right:18px;bottom:130px">%s<span>Couldn’t do that. The service did not answer.</span><span class="ta"><span class="ghost sm" role="button">Dismiss</span></span></div>' % ic('alert', 'ic sm', 'color:var(--red);flex:none'))
    add('pb-j26-error', 'Thread: a limit action failed', 'Beta',
        'Beta. If the service does not take Resume at reset, Cancel auto-resume, Snooze until reset or Wake now (or Resume), a toast says “Couldn’t do that.” with the service’s reason. The banner stays as it was, so nothing looks done that is not. ' + SRC_J26,
        jwin(limit(MSG, left='1h 12m', btns=B_SCHED), extra=toast))
    add('pb-j26-narrow', 'Thread in a narrow window: usage limit stop', 'Beta',
        'Beta. In a 640 px window the banner keeps its two lines and the actions wrap under the countdown. ' + SRC_J26,
        jwin(limit(MSG, left='1h 12m', btns=B_WAIT), narrow=True))

    # =============================================================== K26: background work
    SCOPE = '<div class="scope">%sApplies to this computer</div>' % ic('info')

    def numin(v, unit='minutes', ring=False):
        return '<span class="numin"><span class="box"%s>%s</span><span class="t3">%s</span></span>' % (' style="outline:2px solid var(--t1);outline-offset:1px"' if ring else '', v, unit)

    def gpage(body, pill='', title='General'):
        return L.rpage(title, SCOPE + body, pill=pill)

    PROFILE = L.srow('Activity profile', 'How often the app refreshes in the background', '<span class="segx"><span class="on">Balanced</span><span>Saver</span><span>Performance</span></span>')
    FETCH = L.srow('Git fetch interval', 'Background git fetch period', numin(5))
    HEALTH = L.srow('Provider health interval', 'How often providers are checked', numin(10))
    TAIL = (L.srow('Check providers for updates', '', '<span class="tgl on"></span>') +
            L.srow('Keep the computer awake during runs', 'Desktop app. The display can still sleep.', '<span class="tgl on"></span>'))
    add('pb-k26-profile', 'Settings · General: activity profile', 'Beta',
        'Beta. The Activity profile choice (Balanced, Saver, Performance) sits above the two intervals it is about, as the app orders them. This frame is the background-work part of the page as built (Base directory and the confirmations are drawn in s-x-general-background); the frames after it add the cadence each profile carries and the pause rules, which are built this sprint. ' + SRC_K26,
        L.settings('General', gpage(PROFILE + FETCH + HEALTH + TAIL), base='s-x-general-background'))

    GRID = 'minmax(0,1fr) 150px 170px'

    def prow(name, a, b, cur=False):
        return ('<div class="tr" style="grid-template-columns:%s"><span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500">%s</b>%s</span><span>%s</span><span>%s</span></div>'
                % (GRID, name, ('<span class="st beta"><i class="sd"></i>In use</span>') if cur else '', numin(a, 'min'), numin(b, 'min')))
    cad = ('<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;gap:8px">Cadence per profile%s</div>' % L.BETA +
           '<p class="t3" style="margin:0 0 6px;font-size:12.5px;max-width:560px;line-height:1.5">Each profile keeps its own times. Choosing a profile above switches all three at once; a time you change here belongs to that profile only.</p>'
           '<div class="tbl"><div class="tr h" style="grid-template-columns:%s"><span>Profile</span><span>Git fetch</span><span>Provider health</span></div>%s%s%s</div>'
           % (GRID, prow('Balanced', '5', '10', True), prow('Saver', '15', '30'), prow('Performance', '1', '2')))
    add('pb-k26-cadence', 'Settings · General: cadence per profile', 'Beta',
        'Beta. The two intervals become a table with one row per profile: the git fetch period and the provider health period each profile uses. The profile in use is marked; the rest are editable without switching to them. '
        'The app stores one pair of intervals today and nothing reads the profile, so this is new work. ' + SRC_K26,
        L.settings('General', gpage(PROFILE + cad + TAIL), base='s-x-general-background'))

    def rule(title, small, on, extra='', dim=False):
        r = L.srow(title, small, extra + '<span class="tgl%s"></span>' % (' on' if on else ''))
        return r.replace('<div class="srow">', '<div class="srow" style="opacity:.5" aria-disabled="true">', 1) if dim else r
    PAUSE_HEAD = ('<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;gap:8px">Pause background work%s</div>' % L.BETA +
                  '<p class="t3" style="margin:0 0 6px;font-size:12.5px;max-width:560px;line-height:1.5">While a rule applies, git fetches, provider checks and update checks wait. Running threads are never paused.</p>')
    rules = (rule('When the screen is locked', 'Resumes when you unlock', True) + rule('On battery', 'Resumes when the computer is plugged in', False) + rule('In low-power mode', 'Follows the system setting', True))
    add('pb-k26-pause-rules', 'Settings · General: pause rules', 'Beta',
        'Beta. Three switches say when background work waits: the screen is locked, the computer runs on battery, or the system is in low-power mode. They are independent, and any one that applies pauses the work. Running threads are never paused. '
        'The pause rules are not in the app: nothing reads the lock, battery or low-power state yet. ' + SRC_K26,
        L.settings('General', gpage(PROFILE + FETCH + HEALTH + PAUSE_HEAD + rules + TAIL), base='s-x-general-background', height=860))
    paused = ('<div class="banner info" role="status" style="margin:10px 0 4px">%s<div>Background work is paused: the screen is locked. It resumes when you unlock.</div></div>' % ic('pause'))
    rules2 = (rule('When the screen is locked', 'Resumes when you unlock', True, extra='<span class="st warn" style="margin-right:12px"><i class="sd"></i>Paused now</span>') +
              rule('On battery', 'Resumes when the computer is plugged in', False) + rule('In low-power mode', 'Follows the system setting', True))
    add('pb-k26-paused', 'Settings · General: paused now', 'Beta',
        'Beta. While a rule applies the page says so at the top, and the rule that is holding the work is marked Paused now. The same state shows in Maintenance › Diagnostics. Nothing is stopped for good: when the rule no longer applies the next fetch and check run on their own. ' + SRC_K26,
        L.settings('General', gpage(paused + PROFILE + FETCH + HEALTH + PAUSE_HEAD + rules2 + TAIL), base='s-x-general-background', height=900))
    rules3 = (rule('When the screen is locked', 'Needs the desktop app', True, dim=True) + rule('On battery', 'Needs the desktop app', False, dim=True) + rule('In low-power mode', 'Needs the desktop app', True, dim=True))
    add('pb-k26-unavailable', 'Settings · General: pause rules in a browser tab', 'Beta',
        'Beta. A web page cannot see the lock screen or the battery, so in a browser tab the three switches are dimmed and each says “Needs the desktop app”, as Keep the computer awake already says Desktop app. The rest of the page works. ' + SRC_K26,
        L.settings('General', gpage(PROFILE + FETCH + HEALTH + PAUSE_HEAD + rules3 + TAIL), base='s-x-general-background', height=860))

    # =============================================================== K55: settings breadcrumb
    CHAT_ROWS = (L.srow('Search engine', 'For the Browser panel’s address bar', L.sel('DuckDuckGo', 170)) +
                 L.srow('Open links in', '', '<span class="segx"><span>System browser</span><span class="on">Browser panel</span></span>') +
                 L.srow('Open links from other apps here', 'macOS links open in the Browser panel', '<span class="tgl"></span>'))
    add('pb-k55-page', 'Settings: breadcrumb on a page', 'Beta',
        'Beta. The Settings header carries a breadcrumb above the page title: Settings in grey (a link back to the first page), a chevron, and the current page in bold. It names where the person is when a page is opened from a link, not only from the list. '
        'The list on the left stays; on a wide window the breadcrumb replaces the back link, and on a narrow one the back link stays (see the narrow frame). ' + SRC_K55,
        L.settings('Chat', L.rpage('Chat', CHAT_ROWS, crumb=['Settings', 'Chat'])))

    te = L.sec('s-x-theme-editor')
    r = te[te.index('<div class="r">') + len('<div class="r">'):]
    r = r[r.index('<div class="pad"'):]
    tail = '</div></div></div></main></div></div></div></section>'
    assert r.endswith(tail)
    r = r[:-len(tail)]
    add('pb-k55-sub-page', 'Settings: breadcrumb on a sub-page', 'Beta',
        'Beta. A page inside a page, the Theme editor, shows the whole path: Settings › Appearance › Theme editor. Each ancestor goes back to its page; this replaces the small “Appearance” back link in front of the title. Current page in bold, as on the Crew escape pages. ' + SRC_K55,
        L.settings('Appearance', L.crumb(['Settings', 'Appearance', 'Theme editor']) +
                   '<div class="ph" style="padding-top:6px"><h3 style="font-size:18px">Theme editor</h3><span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">%s</span></span></div>' % ic('x', 'ic') + r,
                   base='s-x-theme-editor'))

    anchor = 'box-shadow:inset 0 0 0 2px var(--blue-solid);border-radius:10px;background:var(--sel)'
    rows_dl = (L.srow('Search engine', 'For the Browser panel’s address bar', L.sel('DuckDuckGo', 170)).replace('<div class="srow">', '<div class="srow" style="%s;padding-left:12px;padding-right:12px;margin:0 -12px">' % anchor, 1) +
               L.srow('Open links in', '', '<span class="segx"><span>System browser</span><span class="on">Browser panel</span></span>') +
               L.srow('Open links from other apps here', 'macOS links open in the Browser panel', '<span class="tgl"></span>'))
    add('pb-k55-deep-link', 'Settings: opened from a link to one setting', 'Beta',
        'Beta. A link to a section opens Settings at that page, and a link to one setting also scrolls to it and marks the row with a ring and the selected background so it is found at once. The breadcrumb and the list show the page it is on. '
        'Section links are in the app; the row anchor is new. ' + SRC_K55,
        L.settings('Chat', L.rpage('Chat', rows_dl, crumb=['Settings', 'Chat'])))
    note_un = ('<div class="banner info" role="status" style="margin:12px 0 4px">%s<div>There is no setting called “voice” in this app. Showing General instead.</div><div class="end"><span class="ghost sm" role="button">Dismiss</span></div></div>' % ic('info'))
    add('pb-k55-unknown', 'Settings: a link to a page that is not here', 'Beta',
        'Beta. A link to a settings page the app does not have (one that exists elsewhere but has no backend here is left out of the list) opens General and says so in a banner under the header, with Dismiss; the breadcrumb names the page that is open. '
        'The person is not left on an empty page. ' + SRC_K55,
        L.settings('General', L.rpage('General', note_un + SCOPE + FETCH + HEALTH + TAIL, crumb=['Settings', 'General']), base='s-x-general-background'))

    back = ('<div style="padding:70px 20px 0"><span role="link" tabindex="0" style="display:inline-flex;align-items:center;gap:2px;color:var(--t2);font-size:12.5px;white-space:nowrap">%s'
            '<span style="text-decoration:underline;text-underline-offset:2px">Back to Appearance</span></span></div>' % ic('left'))
    tokens = '<div class="tokg" style="grid-template-columns:minmax(0,1fr)">' + ''.join('<div class="tkn"><b>%s</b><span class="swc" style="background:%s"></span><span class="tin mono" style="width:132px;">%s</span></div>' % t for t in
                     [('Window', '#f6f6f6', '#f6f6f6'), ('Surface', '#ffffff', '#ffffff'), ('Raised', 'rgba(0,0,0,.035)', 'rgba(0,0,0,.035)'), ('Selected', 'rgba(0,0,0,.065)', 'rgba(0,0,0,.065)'),
                      ('Line', 'rgba(0,0,0,.07)', 'rgba(0,0,0,.07)'), ('Text 1', 'rgba(0,0,0,.92)', 'rgba(0,0,0,.92)')]) + '</div>'
    main_n = ('<div class="ecol">%s<div class="ph" style="padding-top:6px"><h3 style="font-size:18px">Theme editor</h3></div><div class="pad" style="gap:0">'
              '<div style="display:flex;gap:8px;align-items:center;padding:4px 0 6px"><span class="sel" style="min-width:200px;justify-content:space-between">Light theme · Orbyn Light%s</span>'
              '<span style="margin-left:auto;display:flex;gap:6px"><span class="ghost sm">Import…</span><span class="ghost sm">Reset</span></span></div>%s</div></div>' % (back, ic('down', 'ic sm', 'color:var(--t3)'), tokens))
    add('pb-k55-narrow', 'Settings in a narrow window: Back to Appearance', 'Beta',
        'Beta. In a 640 px window (and a 320 px panel) there is no room for the breadcrumb, so a “Back to Appearance” link with a left arrow sits above the title, the way the Crew escape pages do (Back to Review capacity). It only navigates. ' + SRC_K55,
        L.narrow(main_n, w=640, h=620))

    # =============================================================== K15: element inspector in the theme editor
    SEL_CSS = 'box-shadow:inset 0 0 0 2px var(--blue-solid);border-radius:8px;background:var(--sel)'

    def theme_editor(bar_extra='', selected=None, card='', banner=''):
        body = r
        body = body.replace('<span style="margin-left:auto;display:flex;gap:6px"><span class="ghost sm">Import…</span>',
                            '<span style="margin-left:auto;display:flex;gap:6px">%s<span class="ghost sm">Import…</span>' % bar_extra, 1)
        if selected:
            old = '<div class="tkn"><b>%s</b>' % selected
            assert body.count(old) == 1
            body = body.replace(old, '<div class="tkn" style="%s;padding:0 8px"><b>%s</b>' % (SEL_CSS, selected), 1)
        # card and banner go above the token grid
        k = body.index('<div class="tokg">')
        body = body[:k] + banner + card + body[k:]
        return (L.crumb(['Settings', 'Appearance', 'Theme editor']) + '<div class="ph" style="padding-top:6px"><h3 style="font-size:18px">Theme editor</h3>%s'
                '<span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">%s</span></span></div>' % (L.BETA, ic('x', 'ic')) + body)

    INSPECT = '<span class="ghost sm" role="button">%sInspect</span>' % ic('cursor')
    add('pb-k15-start', 'Settings · Theme editor: Inspect', 'Beta',
        'Beta. The Theme editor’s row of actions gets an Inspect button before Import…. It starts the element inspector: instead of finding the colour in a list of 17, the person points at part of the app and the editor shows which colour it uses. '
        'The token list is unchanged. ' + SRC_K15,
        L.settings('Appearance', theme_editor(INSPECT), base='s-x-theme-editor'))

    bar = ('<div style="position:absolute;left:50%%;transform:translateX(-50%%);top:236px;display:flex;align-items:center;gap:10px;padding:7px 8px 7px 14px;border-radius:12px;background:var(--main);'
           'box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);z-index:6;font-size:12.5px;color:var(--t1)" role="status">%s<span>Point at part of the app to see which colour it uses. Esc cancels.</span>'
           '<span class="ghost sm" role="button" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span></div>' % ic('cursor', 'ic sm', 'color:var(--t2)'))
    DIM = '<div aria-hidden="true" style="position:absolute;inset:0;background:rgba(0,0,0,.14);z-index:4"></div>'
    thread = jwin('', side_mark=None, status='Done', conv=L.CONV)
    hover = ('<div aria-hidden="true" style="position:absolute;left:254px;top:598px;width:660px;height:83px;border-radius:14px;outline:2px solid var(--blue-solid);outline-offset:0;background:rgba(59,130,246,.1);z-index:5"></div>'
             '<div role="tooltip" style="position:absolute;left:260px;top:508px;display:flex;flex-direction:column;gap:3px;padding:8px 10px;border-radius:10px;background:var(--main);box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);z-index:6;width:230px">'
             '<span style="display:flex;align-items:center;gap:8px"><span class="swc" style="background:rgba(0,0,0,.035)"></span><b style="font-weight:500;color:var(--t1)">Raised</b></span>'
             '<span class="mono t2" style="font-size:11.5px">--color-sunken</span><span class="t3" style="font-size:12px">Click to edit this colour</span></div>')
    add('pb-k15-picking', 'Theme editor: picking an element', 'Beta',
        'Beta. Inspect does not close Settings: it hides Settings’ modal layer and dims the app, so the person can point at the app itself, and Settings comes back, as it was, when picking ends. A bar at the top says what to do and has Cancel (Esc does the same). The element under the pointer is outlined, and a note beside it gives the theme colour it uses by its editor label and token name: '
        'here the composer’s box is Raised, --color-sunken. Clicking it picks it. ' + SRC_K15,
        into_app(thread, DIM + bar + hover))

    sel_card = ('<div class="banner" role="group" aria-label="Picked element" style="margin:8px 0 10px;flex-direction:column;align-items:stretch;gap:10px;box-shadow:0 0 0 1px var(--line2);background:var(--main)">'
                '<div style="display:flex;align-items:center;gap:10px"><span class="swc" style="background:#ffffff"></span><div style="display:flex;flex-direction:column;gap:1px"><b style="font-weight:500;color:var(--t1)">Surface</b>'
                '<span class="mono t3" style="font-size:11.5px">--color-background</span></div><span style="margin-left:auto;display:flex;gap:6px"><span class="ghost sm" role="button">%sPick again</span><span class="ghost sm" role="button">Reset this colour</span></span></div>'
                '<div class="t2" style="font-size:12.5px">You picked the thread’s background. It uses Surface. Changing the colour below changes it everywhere Surface is used: the thread, the composer and the dialogs.</div></div>' % ic('cursor'))
    add('pb-k15-selected', 'Theme editor: the picked element’s colour', 'Beta',
        'Beta. After a pick Settings’ modal layer is shown again, on the Theme editor, with the colour the element uses selected in the list (outlined, and scrolled into view), and a card above the list says what was picked, which colour it maps to and where else it is used. '
        'The value is edited in the list as before; Pick again starts over and Reset this colour puts back the theme’s own value. ' + SRC_K15,
        L.settings('Appearance', theme_editor(INSPECT, selected='Surface', card=sel_card), base='s-x-theme-editor'))

    shared_card = ('<div class="banner" role="group" aria-label="Picked element" style="margin:8px 0 10px;flex-direction:column;align-items:stretch;gap:10px;box-shadow:0 0 0 1px var(--line2);background:var(--main)">'
                   '<div style="display:flex;align-items:center;gap:10px"><span class="swc" style="background:rgba(0,0,0,.60)"></span><div style="display:flex;flex-direction:column;gap:1px"><b style="font-weight:500;color:var(--t1)">Text 3</b>'
                   '<span class="mono t3" style="font-size:11.5px">--color-muted</span></div><span style="margin-left:auto;display:flex;gap:6px"><span class="ghost sm" role="button">%sPick again</span><span class="ghost sm" role="button">Reset this colour</span></span></div>'
                   '<div class="t2" style="font-size:12.5px">You picked a thread row’s time. It uses Text 3, which 14 other parts of the app use as well: hints, paths and counts. Changing it changes all of them.</div></div>' % ic('cursor'))
    add('pb-k15-shared', 'Theme editor: a colour many elements share', 'Beta',
        'Beta. Most colours are shared, so the card says how many other parts use the same one before the person edits it. There is no per-element override: the inspector finds the colour, the list changes it. ' + SRC_K15,
        L.settings('Appearance', theme_editor(INSPECT, selected='Text 3', card=shared_card), base='s-x-theme-editor'))

    thread2 = jwin('', side_mark=None, status='Done', conv=L.CONV)
    hover2 = ('<div aria-hidden="true" style="position:absolute;left:19px;top:482px;width:8px;height:8px;border-radius:50%;outline:2px solid var(--blue-solid);outline-offset:1px;z-index:5"></div>'
              '<div role="tooltip" style="position:absolute;left:246px;top:436px;display:flex;flex-direction:column;gap:3px;padding:8px 10px;border-radius:10px;background:var(--main);box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);z-index:6;width:230px">'
              '<b style="font-weight:500;color:var(--t1)">No theme colour</b><span class="t3" style="font-size:12px">This colour is the project’s own, set in the project’s settings. The theme cannot change it.</span></div>')
    add('pb-k15-unmapped', 'Theme editor: an element the theme does not colour', 'Beta',
        'Beta. Some colours belong to the content, not the theme: a project’s colour, a provider’s tint, terminal output. The note says so and points to where it is set; clicking such an element picks nothing and keeps the inspector open. ' + SRC_K15,
        into_app(thread2, DIM + bar + hover2))
    cancelled = ('<div class="banner" role="status" style="margin:8px 0 10px;gap:10px">%s<div>Nothing picked. The colours are as they were.</div><div class="end"><span class="ghost sm" role="button">Dismiss</span></div></div>' % ic('info'))
    add('pb-k15-cancelled', 'Theme editor: picking cancelled', 'Beta',
        'Beta. Cancel or Esc ends picking: the dim goes, Settings’ modal layer is shown again and the Theme editor is exactly as it was, with a one-line note that nothing was picked. No colour changes and no list row is selected. ' + SRC_K15,
        L.settings('Appearance', theme_editor(INSPECT, banner=cancelled), base='s-x-theme-editor'))

    # =============================================================== K59: Welcome gaps
    def wrow(initial, name, small, right, mono=False):
        return ('<div class="pc-row"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span><span><b>%s</b><small%s>%s</small></span><span style="display:flex;gap:8px;align-items:center">%s</span></div>'
                % (initial, name, ' class="mono"' if mono else '', small, right))

    CLAUDE_USED = wrow('C', 'Claude Code', '2.1.318 · signed in', '<span class="t2" style="display:inline-flex;align-items:center;gap:5px;font-size:12px">%sUsed for new threads</span>' % ic('check2'))

    def agents(second, first=None):
        return ('<div style="display:flex;flex-direction:column;gap:6px"><div class="grp" style="padding:8px 0 2px;display:flex;align-items:center;gap:8px">Agents</div><div class="tbl">%s%s%s</div></div>'
                % (first or CLAUDE_USED,
                   second,
                   wrow('O', 'OpenCode', '2.2.5 · found. Add a model in its own config.', '<span class="st "><i class="sd"></i>Needs a model</span><span class="ghost sm" role="button">Check again</span>')))

    CODEX_USE = wrow('X', 'Codex', '0.166.0 · signed in', '<span class="st ok"><i class="sd"></i>Ready</span><span class="ghost sm" role="button">Use for new threads</span>')
    CODEX_USED = wrow('X', 'Codex', '0.166.0 · signed in', '<span class="t2" style="display:inline-flex;align-items:center;gap:5px;font-size:12px">%sUsed for new threads</span>' % ic('check2'))
    CLAUDE_USE = wrow('C', 'Claude Code', '2.1.318 · signed in', '<span class="ghost sm" role="button">Use for new threads</span>')

    def proj(initial, name, path, when, n):
        return ('<div class="pc-row" role="link" tabindex="0"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span><span><b>%s</b><small class="mono">%s</small></span>'
                '<span class="t3" style="font-size:12px;white-space:nowrap">%s · %s</span></div>' % (initial, name, path, when, n))

    EMPTY_RECENT = '<p class="t3" style="margin:0;font-size:12.5px;padding:6px 0">Projects you open or clone show up here.</p>'

    def projects(narrow=False, rows_on=True):
        rows = (proj('O', 'orbyn-engineering', '~/Documents/Github/orbyn-engineering', '4 min ago', '12 threads') + proj('P', 'orbyn-planner', '~/Documents/Github/orbyn-planner', '2 d ago', '5 threads') +
                proj('E', 'orbyn-engine', '~/Documents/Github/orbyn-engine', '1 w ago', '1 thread'))
        return ('<div style="display:flex;flex-direction:column;gap:6px"><div class="grp" style="padding:8px 0 2px;display:flex;align-items:center;gap:8px">Projects</div>'
                '<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="ghost" role="button">%s New project</span><span class="ghost" role="button">%s Clone a repository</span><span class="btn" role="button">%s Add a folder</span></div>'
                '<div class="grp" style="padding:12px 0 0;font-size:12px">Recent projects</div>%s</div>'
                % (ic('plus', 'ic sm'), ic('download', 'ic sm'), ic('folder', 'ic sm'), ('<div class="tbl">%s</div>' % rows) if rows_on else EMPTY_RECENT))

    def welcome(second, extra='', narrow=False, h=None, first=None, rows_on=False, with_projects=False, ovl=''):
        main = ('<div class="ecol"><div class="doc" style="max-width:760px;gap:14px%s"><div><h4 style="font-size:22px;margin:0">Welcome to Orbyn Engineering <span class="st beta"><i class="sd"></i>Beta</span></h4>'
                '<p class="t3" style="margin:6px 0 0;font-size:13px">Open a project and pick the engine your threads start with.</p></div>%s%s</div></div>' % (';padding-top:60px' if narrow else '', agents(second, first), projects(narrow, rows_on)))
        if narrow:
            html = L.narrow(main, w=640, h=h or 840, extra=extra)
        else:
            side = L.ASIDE_T.replace('<div class="nav sub on">', '<div class="nav sub">', 1) if with_projects else L.ASIDE_NP
            html = L.wide(side, main, height=h or 760, extra=extra)
        return into_app(html, ovl) if ovl else html

    PALETTE_OVL = ('<div class="scrim" style="background:rgba(0,0,0,.08)"></div><div class="menu" style="left:50%;top:64px;transform:translateX(-50%);width:600px;padding:8px"><div class="search" style="height:40px;background:var(--main);box-shadow:0 0 0 1px var(--line2);color:var(--t1)">'
                   '<svg class="ic sm"><use href="#i-search"/></svg><span style="color:var(--t3)">Search threads, pull requests and commands</span></div><div class="mh2">Actions</div>'
                   '<div class="mi"><svg class="ic sm"><use href="#i-sun"/></svg>Toggle theme<span class="k"></span></div><div class="mi"><svg class="ic sm"><use href="#i-edit"/></svg>New thread<span class="k"></span></div>'
                   '<div class="mi"><svg class="ic sm"><use href="#i-edit"/></svg>New thread in...<span class="k"></span></div><div class="mi on"><svg class="ic sm"><use href="#i-sparkle"/></svg>Welcome<span class="k"></span></div>'
                   '<div class="mi"><svg class="ic sm"><use href="#i-folder"/></svg>Add project<span class="k"></span></div><div class="mh2">Settings</div>'
                   '<div class="mi"><svg class="ic sm"><use href="#i-gear"/></svg>General<span class="k"></span></div><div class="mi"><svg class="ic sm"><use href="#i-gear"/></svg>Appearance<span class="k"></span></div>'
                   '<div style="display:flex;gap:14px;padding:8px 9px 2px;margin-top:6px;border-top:1px solid var(--line);font-size:11.5px;color:var(--t3)"><span><kbd>↑</kbd><kbd>↓</kbd> Navigate</span><span><kbd>Enter</kbd> Select</span><span><kbd>Esc</kbd> Close</span></div></div>')

    add('pb-k59-empty-home', 'Welcome: the empty home after the steps', 'Beta',
        'Beta. The first run opens the welcome steps. Once they are finished or skipped and there is no project, home is the Welcome page in the place of the old empty home: Agents, then Projects with New project, Clone a repository and Add a folder, then Recent projects, which is empty because nothing has been opened yet (“Projects you open or clone show up here.”). '
        'Each ready agent either says Used for new threads (a tick) or offers Use for new threads, which sets the engine a new thread starts on. The left bar is the empty one. ' + SRC_K59,
        welcome(CODEX_USE))
    add('pb-k59-palette', 'Welcome: the command palette entry', 'Beta',
        'Beta. With projects the home stays the draft view; Welcome is one entry in the command palette, Welcome under Actions (the sparkle icon), after New thread in… and before Add project. Enter opens the page. ' + SRC_K59,
        into_app(jwin('', side_mark=None, status='Done', conv=L.CONV), PALETTE_OVL))
    add('pb-k59-reopened', 'Welcome: opened from the palette, with projects', 'Beta',
        'Beta. Opened from the command palette while there are projects, Welcome shows the same sections with the person’s projects in the left bar. Recent projects lists each one with its path, when it was last used and its thread count; a row opens the project (a new thread in it, or the trust question first for a folder that is not trusted yet). ' + SRC_K59,
        welcome(CODEX_USE, rows_on=True, with_projects=True))
    NEW_DLG = ('<div class="scrim"><div class="dlg" style="width:500px"><h4>New project</h4><div class="form" style="width:auto"><label>Name</label><div class="field" style="color:var(--t1)">orbyn-notes</div>'
               '<span class="t3" style="font-size:12px">Created in <span class="mono">~/Documents/Github</span>, your base directory. <span class="link">Change</span></span>'
               '<span class="t3" style="font-size:12px">Creates a folder with a README and an initial commit, so worktrees work.</span></div><div class="acts"><span class="ghost">Cancel</span><span class="btn">Create project</span></div></div></div>')
    CLONE_DLG = ('<div class="scrim"><div class="dlg" style="width:500px"><h4>Clone a repository</h4><div class="form" style="width:auto"><label>Git URL or owner/name</label><div class="field" style="color:var(--t1)"><span class="mono" style="font-size:12.5px">orbyn-dev/orbyn-notes</span></div>'
                 '<span class="t3" style="font-size:12px">A Git URL works, or an owner/name on GitHub. It is cloned into <span class="mono">~/Documents/Github</span>; progress shows in the sidebar until it finishes.</span></div><div class="acts"><span class="ghost">Cancel</span><span class="btn">Clone</span></div></div></div>')
    FOLDER_MENU = ('<div class="scrim" style="background:rgba(0,0,0,.08)"></div><div class="menu" style="left:50%;top:70px;transform:translateX(-50%);width:560px;padding:8px"><div class="search" style="height:38px;background:var(--main);box-shadow:0 0 0 1px var(--line2);color:var(--t1)">'
                   '<svg class="ic sm"><use href="#i-folder"/></svg><span class="mono" style="font-size:12.5px">~/Documents/Github/orb</span></div><div class="mh2">Folders</div>'
                   '<div class="mi on"><svg class="ic sm"><use href="#i-folder"/></svg><span class="mono">~/Documents/Github/orbyn-engine</span><span class="k">Git · main</span></div>'
                   '<div class="mi"><svg class="ic sm"><use href="#i-folder"/></svg><span class="mono">~/Documents/Github/orbyn-planner</span><span class="k">Git · main</span></div>'
                   '<div class="mi"><svg class="ic sm"><use href="#i-folder"/></svg><span class="mono">~/Documents/Github/orbyn-references</span><span class="k">Folder</span></div></div>')
    add('pb-k59-new-project', 'Welcome: New project', 'Beta',
        'Beta. New project on the Welcome page opens the same New project dialog as the command palette (add-project-new): a name, the base directory it is created in, a README and an initial commit so worktrees work. One click on the button, one dialog. ' + SRC_K59,
        welcome(CODEX_USE, ovl=NEW_DLG))
    add('pb-k59-clone', 'Welcome: Clone a repository', 'Beta',
        'Beta. Clone a repository opens the Git URL dialog of the command palette (add-project-clone): a Git URL or an owner/name on GitHub, cloned into the base directory, with its progress in the sidebar. ' + SRC_K59,
        welcome(CODEX_USE, ovl=CLONE_DLG))
    add('pb-k59-add-folder', 'Welcome: Add a folder', 'Beta',
        'Beta. Add a folder opens the palette on its folder list (add-project): type a path or pick a folder; it is added in place, not copied. ' + SRC_K59,
        welcome(CODEX_USE, ovl=FOLDER_MENU))
    toast_ok = '<div class="toast" role="status" style="right:18px;bottom:18px">%s<span>New threads start on Codex.</span></div>' % ic('check2', 'ic sm', 'color:var(--green);flex:none')
    add('pb-k59-engine-chosen', 'Welcome: Use for new threads chosen', 'Beta',
        'Beta. Pressing Use for new threads on Codex moves the tick to Codex, which now says Used for new threads, Claude Code offers the button, and a toast says “New threads start on Codex.” ' + SRC_K59,
        welcome(CODEX_USED, extra=toast_ok, first=CLAUDE_USE))
    toast_bad = '<div class="toast" role="status" style="right:18px;bottom:18px">%s<span>Couldn’t change the engine. The service did not answer.</span></div>' % ic('alert', 'ic sm', 'color:var(--red);flex:none')
    add('pb-k59-engine-failed', 'Welcome: the engine could not be changed', 'Beta',
        'Beta. If the service does not take the change, a toast says “Couldn’t change the engine.” with the reason and the tick stays where it was; the button is pressable again. ' + SRC_K59,
        welcome(CODEX_USE, extra=toast_bad))
    add('pb-k59-narrow', 'Welcome in a narrow window: opened from the palette, with projects', 'Beta',
        'Beta. In a 640 px window the left bar is folded and the sections stack; each project row keeps its name, its path, the time and the thread count on one line. ' + SRC_K59,
        welcome(CODEX_USE, narrow=True, h=900, rows_on=True))

    return out
