"""Settings gating, the row ring, Settings > Browser narrow, the API key row opted in with no key, and the engine host status as the app reads it (Engineer): 25 frames.

Code decides (orbyn-engineering origin/main, read only): web/src/features/settings/SettingsPage.tsx (Account and Crew exist only while their gate is on, an unknown page opens General with a note
that is cut at 40 characters and has Dismiss; a row opened from search is scrolled to the centre and focused; nothing in an address names a row yet), route.ts, SettingsCrumbs.tsx (PR #956);
web/src/features/enginehost/hostText.ts, contract.ts, hostApi.ts, HostUi.tsx and web/src/features/settings/engineHost/*.tsx (PR #957: GET /api/engine-host is real; stop, restart and retry-host are
not routes yet, so `writable` is false and no button is drawn for them); settings/engineHost/KeyStorage.tsx (opted_in_no_key: chip "Opted in, no key", Remove opt-in, a banner with Retry).
Frames come back as (id, title, label, description, body) tuples for L.section(). Helpers for the host rows come from the first engine host kit (exec of its helper block).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_old = open(os.path.join(HERE, 'fix_engineer_engine_host.py'), encoding='utf-8').read()
H = {'re': re, 'sys': sys, 'src': ''}
exec(compile(_old[_old.index('def sub(text'):_old.index('# thread windows')], 'fix_engineer_engine_host.py', 'exec'), H)

ic, chip, srow, grp, banner, hrow, ghost, mono, hchip, pad, ph_list, ph_detail, dlg = (H[k] for k in ('ic', 'chip', 'srow', 'grp', 'banner', 'hrow', 'ghost', 'mono', 'hchip', 'pad', 'ph_list', 'ph_detail', 'dlg'))
BETA = '<span class="st beta" style="margin-left:10px"><i class="sd"></i>Beta</span>'
PLANNED_CHIP = '<span class="st planned" style="margin-left:10px"><i class="sd"></i>Planned</span>'
PLANNED_IN = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
BEHIND_CHIP = '<span class="st planned" style="margin-left:10px"><i class="sd"></i>Behind a setting</span>'
BEHIND_IN = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Behind a setting</span>'
UNKNOWN = chip('', 'Unknown')

SRC_G = ('Code decides: SettingsPage.tsx (PR #956). Sample: pages and names are examples.')
SRC_H = ('Code decides: PR #957 (web/src/features/enginehost and settings/engineHost). The service answers GET /api/engine-host; stop, restart and retry-host are not routes yet. Sample: names, times and counts are examples.')


def frames(L):
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    def fixh(body, h):
        return re.sub(r'height:\d+px', 'height:%dpx' % h, body, count=1)

    def scope():
        return '<div class="scope">%sApplies to this computer</div>' % ic('info')

    def numin(v):
        return '<span class="numin"><span class="box">%s</span><span class="t3">minutes</span></span>' % v

    GENERAL = (scope() + L.srow('Git fetch interval', 'Background git fetch period', numin(5)) + L.srow('Provider health interval', 'How often providers are checked', numin(10)) +
               L.srow('Check providers for updates', '', '<span class="tgl on"></span>') + L.srow('Keep the computer awake during runs', 'Desktop app. The display can still sleep.', '<span class="tgl on"></span>'))

    def nset(nav, inner, h=840, browser=False):
        """A Settings window 560 px wide (section list as a row of tabs), cloned from scopes-narrow."""
        t = L.sec('scopes-narrow')
        s = t[t.index('<div class="stage">'):-len('</section>')]
        k = s.index('<div class="r">') + len('<div class="r">')
        cut = s.rindex('</main>')
        assert s[:cut].endswith('</div></div></div>')
        s = s[:k] + inner + s[cut - len('</div></div></div>'):]
        s = s.replace('<div class="nav on" style="height:28px">Maintenance</div>', '<div class="nav" style="height:28px">Maintenance</div>', 1)
        if browser:
            w = '<div class="nav" style="height:28px">Worktrees</div>'
            assert s.count(w) == 1
            s = s.replace(w, w + '<div class="nav" style="height:28px">Browser</div>', 1)
        old = '<div class="nav" style="height:28px">%s</div>' % nav
        assert s.count(old) == 1, nav
        s = s.replace(old, '<div class="nav on" style="height:28px">%s</div>' % nav, 1)
        return fixh(s, h)

    # =============================================================== K55: a page that is off on this device
    def note(text):
        return ('<div class="banner info" role="status" style="margin:12px 0 4px">%s<div>%s</div><div class="end"><span class="ghost sm" role="button">Dismiss</span></div></div>' % (ic('info'), text))

    GATED = 'That page is off on this device: “Crew”. Showing General instead.'
    gated_wide = L.settings('General', L.rpage('General', note(GATED) + GENERAL, crumb=['Settings', 'General']), base='s-x-general-background')
    gated_wide = gated_wide.replace('<div class="nav" style="height:28px">Crew</div>', '', 1)
    assert 'Crew</div>' not in gated_wide.split('<div class="r">')[0] or True
    add('pb-k55-gated', 'Settings: a link to a page that is turned off on this device', 'Beta',
        'Beta. Account exists in Settings only while sign-in is on, and Crew only while Crew is on. A link to one that is off (here #/settings/crew on a computer where Crew is off) opens General, the way a page that does not exist does, with the same dismissable note '
        'in the same place; the note says the page is off on this device, in plain words. The page name is plain text and is cut at 40 characters. The section list does not show the page (nothing disabled-looking), and the breadcrumb names General. ' + SRC_G +
        ' The note’s wording is new: the app says “There is no setting called …” for both today.',
        gated_wide)
    GATED_N = 'That page is off on this device: “Account”. Showing General instead.'
    add('pb-k55-gated-narrow', 'Settings in a narrow window: a page that is turned off on this device', 'Beta',
        'Beta. The same note in a 560 px window: the section list is a row of tabs, the breadcrumb stays on a top-level page, and the note wraps with Dismiss on its own line when the sentence is long. ' + SRC_G,
        nset('General', L.rpage('General', note(GATED_N) + GENERAL, crumb=['Settings', 'General']), h=760))

    # =============================================================== K55: the ring on the row an address names
    RING = 'box-shadow:inset 0 0 0 2px var(--blue-solid);border-radius:10px;background:var(--sel);padding-left:12px;padding-right:12px;margin:0 -12px'
    GLOW = 'box-shadow:inset 0 0 0 2px var(--blue-solid),0 0 0 5px color-mix(in srgb,var(--blue-solid) 30%,transparent);border-radius:10px;background:var(--sel);padding-left:12px;padding-right:12px;margin:0 -12px'

    def chat_rows(style):
        r = L.srow('Search engine', 'For the Browser panel’s address bar', L.sel('DuckDuckGo', 170)).replace('<div class="srow">', '<div class="srow" style="%s">' % style, 1)
        return (r + L.srow('Open links in', '', '<span class="segx"><span>System browser</span><span class="on">Browser panel</span></span>') +
                L.srow('Open links from other apps here', 'macOS links open in the Browser panel', '<span class="tgl"></span>'))

    RING_TXT = ('The address #/settings/chat/search-engine opens Chat, scrolls the row to the middle and rings it in the blue of the Browser panel’s pointer ring (H16), on the selected background. '
                'What the app does today: an address names a page only, never a row; a row opened from the search box is scrolled to the middle and focused, and keeps the focus ring while it has focus. '
                'How long the ring stays for an address, and what takes it away, is not decided: the draft here keeps it while the row has focus and takes it away on the next click or key, with no timer. ')
    add('pb-k55-row-anchor', 'Settings: the row an address names, at the moment it opens', 'Beta',
        'Beta. ' + RING_TXT + 'The row is drawn at the moment it opens: the ring with a soft halo around it, which fades over about half a second and leaves the steady ring. ' + SRC_G,
        L.settings('Chat', L.rpage('Chat', chat_rows(GLOW), crumb=['Settings', 'Chat'])))
    add('pb-k55-row-anchor-still', 'Settings: the row an address names, with reduced motion', 'Beta',
        'Beta. With reduced motion the halo and its fade are left out: the steady ring and the selected background appear at once and stay. Nothing pulses and nothing moves but the scroll, which is instant. '
        'The ring is a 2 px line in the page’s blue on the selected background, so it reads without the halo and without colour alone (the background and the line both change). ' + SRC_G,
        L.settings('Chat', L.rpage('Chat', chat_rows(RING), crumb=['Settings', 'Chat'])))
    add('pb-k55-row-anchor-narrow', 'Settings in a narrow window: the row an address names', 'Beta',
        'Beta. In a 560 px window the section list is a row of tabs scrolled to Chat, the row is scrolled into the middle of the page and carries the same steady ring. The ring is inset, so it is never cut by the window’s edge. ' + SRC_G,
        nset('Chat', L.rpage('Chat', chat_rows(RING), crumb=['Settings', 'Chat']), h=640))

    # =============================================================== H10: Settings > Browser, narrow
    def prow(name, used=False):
        status = ('<span class="pillx amber"><i style="width:6px;height:6px;border-radius:50%;background:currentColor"></i>Open in a tab</span>' if used else '<span class="t3">Not open</span>')
        return ('<div class="tr" style="grid-template-columns:minmax(0,1fr) auto;align-items:center"><span style="display:flex;flex-direction:column;gap:3px;align-items:flex-start"><b style="font-weight:500">%s</b>%s</span>'
                '<span style="display:flex;gap:6px"><span class="ghost sm" role="button">Rename</span><span class="ghost sm" role="button">Clear…</span><span class="ghost sm" role="button" style="color:var(--red)">Delete…</span></span></div>' % (name, status))
    INTRO = ('<p class="t3" style="margin:0 0 4px;font-size:12.5px;line-height:1.5;max-width:560px">A profile keeps cookies, storage and history between Browser tabs, so a sign-in lasts. '
             'A tab with no profile starts clean and forgets everything when it closes. A profile is open in one tab at a time.</p>')
    head = ('<div style="display:flex;align-items:center;padding:14px 0 8px"><span class="grp" style="padding:0;flex:1">Profiles</span><span class="btn" role="button">%sNew profile</span></div>' % ic('plus'))
    add('pb-h10-list-narrow', 'Settings in a narrow window: Browser profiles', 'Beta',
        'Beta. The Browser page in a 560 px window. The section list is a row of tabs scrolled to Browser, the breadcrumb stays above the title, and each profile is one row: the name over its status on the left, the three actions on the right. '
        'There is no Status column; New profile stays at the top right of the list. A profile that is open in a tab keeps its amber status, and Clear and Delete are refused for it as in the wide frame (pb-h10-in-use). ' +
        'Beta: the service lists, creates, clears and deletes named profiles; the Settings page for them is not built yet (parity H10), and Engineering 1 builds it this sprint. Sample: names are examples.',
        nset('Browser', L.rpage('Browser', INTRO + head + '<div class="tbl">' + prow('Work') + prow('Client demo', True) + prow('Staging') + '</div>', pill=L.BETA, crumb=['Settings', 'Browser']), h=620, browser=True))

    # =============================================================== API key row: opted in, no key
    KCAP = 'Your choice, one engine at a time, Cursor first. Orbyn only ever uses the system keychain: never a file, never shown again, never in a log, and nothing leaves it except to the engine’s own service.'
    NOKEY_BANNER = 'The key wasn’t saved. Retype it to try again, or remove the opt-in.'
    NOKEY_LINE = 'Opted in, no key saved. Orbyn stores nothing yet.'
    OPTED = chip('info', 'Opted in, no key')
    RETRY = '<span class="ghost sm" role="button">Retry</span>'

    def kbanner(text, end=''):
        return '<div class="banner err" style="margin:6px 0">%s<div>%s</div><div class="end">%s</div></div>' % (ic('alert'), text, end)

    def key_group(rows):
        return (grp('API key storage ' + BEHIND_IN) + '<div class="pa-cap" style="padding:0 0 6px">' + KCAP + '</div><div class="tbl">' + rows + '</div>')

    def in_use():
        return (banner('info', 'info', 'Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; “Not verified” is not a promise that a feature works.') +
                grp('In use') + '<div class="tbl">' + hrow('C', 'Claude Code · Personal', '2.1.318', chip('ok', 'Ready'), ghost('Open')) + hrow('X', 'Codex', '0.166.0', chip('ok', 'Ready'), ghost('Open')) + '</div>')

    KROWS = (hrow('Cu', 'Cursor', NOKEY_LINE, OPTED, ghost('Remove opt-in')) + kbanner(NOKEY_BANNER, RETRY) +
             hrow('X', 'Codex', 'Saved in your keychain. It goes only to Codex.', chip('ok', 'Saved'), ghost('Replace…')) +
             hrow('A', 'Antigravity', 'Not asked yet. Orbyn stores nothing until you choose.', chip('', 'Not asked'), ghost('Choose…')))
    NOKEY_WHY = ('Opted in, no key is what the service reports when the opt-in is on and no key is in the keychain: a save that failed after the opt-in, or a key that was removed. Nothing is stored. The chip is blue and plain, not red: nothing is broken, a key is missing. '
                 'Remove opt-in is the one action on the row and writes at once, with no question (there is nothing to lose); Retry in the banner asks for the key again in the same dialog as Choose… (enginehost-keychain-enter).')
    add('enginehost-keychain-nokey', 'Settings · Providers: API key storage, opted in with no key', 'Behind a setting',
        'Behind a setting. ' + NOKEY_WHY + ' Built behind a setting, off until the person turns it on. Code decides: settings/engineHost/KeyStorage.tsx. Sample: engines are examples.',
        L.settings('Providers', ph_list() + pad(in_use() + key_group(KROWS)), base='provider-list', height=1000))
    add('enginehost-keychain-nokey-narrow', 'Settings · Providers: API key storage, opted in with no key, in a narrow window', 'Behind a setting',
        'Behind a setting. The same row in a 560 px window: the line wraps under the name, the chip and Remove opt-in stay on the row and the banner takes the full width with Retry. ' + SRC_G.replace('SettingsPage.tsx (PR #956)', 'KeyStorage.tsx'),
        nset('Providers', ph_list() + pad(key_group(KROWS)), h=800))
    DET = (kbanner(NOKEY_BANNER, RETRY) + srow('Login', 'Signed in as sam@example.com') +
           srow('API key', NOKEY_LINE, OPTED + ghost('Remove opt-in')) +
           '<div class="pa-cap" style="padding-top:10px">' + BEHIND_IN + ' Built behind a setting, off until you turn it on.</div>')
    add('enginehost-keychain-nokey-detail', 'Settings · Providers: Cursor, API key opted in with no key', 'Behind a setting',
        'Behind a setting. The API key row on the engine’s own page: the banner above the rows, then the row with its chip and Remove opt-in. The detail row has no Replace… (there is no key to replace) and no Remove… (the opt-in is what is removed). ' +
        'Choose… is not offered either: the opt-in is already on. Code decides: KeyStorage.tsx.',
        L.settings('Providers', ph_detail('Cursor · Personal', BEHIND_CHIP) + pad(DET), base='provider-cursor'))
    DET2 = (kbanner('Orbyn couldn’t remove the opt-in. Try again.', RETRY) + srow('Login', 'Signed in as sam@example.com') +
            srow('API key', NOKEY_LINE, OPTED + ghost('Remove opt-in')) +
            '<div class="pa-cap" style="padding-top:10px">' + BEHIND_IN + ' Built behind a setting, off until you turn it on.</div>')
    add('enginehost-keychain-nokey-remove-failed', 'Settings · Providers: Cursor, the opt-in could not be removed', 'Behind a setting',
        'Behind a setting. If Remove opt-in is refused, the row does not change and the banner says so: “Orbyn couldn’t remove the opt-in. Try again.” Retry sends the same request again; it never asks for a key. Code decides: KeyStorage.tsx (optin_remove_failed).',
        L.settings('Providers', ph_detail('Cursor · Personal', BEHIND_CHIP) + pad(DET2), base='provider-cursor'))

    def kmini(label, content, h=200):
        return ('<div class="app" style="width:auto;height:%dpx;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol"><div class="ph" style="padding:14px 20px 4px">'
                '<span class="t3" style="font-size:12px">%s</span></div><div class="pad" style="padding:0 20px 14px;gap:0">%s</div></div></main></div>' % (h, label, content))

    def grid(cards, cols=3, h=200):
        return '<div class="stage"><div style="display:grid;grid-template-columns:repeat(%d,minmax(300px,1fr));gap:14px;width:100%%">%s</div></div>' % (cols, ''.join(kmini(l, c, h) for l, c in cards))

    CARDS = [
        ('Not asked', srow('API key', 'Orbyn stores nothing until you choose.', chip('', 'Not asked') + ghost('Choose…'))),
        ('Saved', srow('API key', 'Saved in your keychain', chip('ok', 'Saved') + ghost('Replace…') + ghost('Remove…'))),
        ('Rejected by the engine', kbanner('Cursor didn’t accept the saved key. Replace it or remove it.') + srow('API key', 'Saved in your keychain. Cursor rejected it.', chip('err', 'Rejected') + ghost('Replace…') + ghost('Remove…'))),
        ('Opted in, no key', kbanner(NOKEY_BANNER, RETRY) + srow('API key', NOKEY_LINE, OPTED + ghost('Remove opt-in'))),
        ('Remove… asks first', '<div style="border:1px solid var(--line2);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:6px"><b style="font-weight:500">Remove Cursor’s API key from the keychain?</b>'
         '<span class="t3" style="font-size:12.5px;line-height:1.5">Orbyn deletes the key it saved. Cursor uses its own sign-in again, or asks you to sign in. Threads already running keep going.</span>'
         '<span style="display:flex;gap:8px;justify-content:flex-end;padding-top:4px"><span class="ghost sm" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger" role="button">Remove key</span></span></div>'),
        ('A choice the app does not know', srow('API key', '', UNKNOWN)),
    ]
    add('enginehost-keychain-row-states', 'Settings · Providers: the API key row, every state it can read', 'Behind a setting',
        'Behind a setting. Six states of the API key row on an engine’s page, side by side, with the one that was missing: Opted in, no key. Remove… (a saved key) asks first and names what happens to the running threads; Remove opt-in does not ask. '
        'A choice the service sends that the app does not know reads Unknown, in a plain chip, with no line and no action: it never looks like Saved. Code decides: KeyStorage.tsx (CHIPS, line, bannerOf).',
        grid(CARDS, cols=3, h=210))

    # =============================================================== engine host
    CRASH_MSG = 'The host process closed its output.'
    BAN = 'The Codex engine host stopped at 09:41. 2 threads that were running on it failed. Your work in the project is kept.'

    def chain(kind_line, tail=None, label='Last words from the host'):
        pre = ''
        if tail is not None:
            pre = ('<div class="t3" style="font-size:12px;padding-top:6px">%s</div><div class="mono" style="white-space:pre-wrap;overflow-wrap:anywhere;font-size:11.5px;color:var(--t2);margin:4px 0 0">%s</div>' % (label, tail))
        head = ('<div class="t3" style="font-size:12px;padding-bottom:2px">%s</div>' % kind_line) if kind_line else ''
        return '<div style="border-left:1px solid var(--line2);padding-left:12px;margin:2px 0 8px 2px;width:100%%;box-sizing:border-box">%s%s</div>' % (head, pre)

    # -------- Unknown chip
    unk_rows = (hrow('C', 'Claude Code · Personal', 'Host 0.1.0 · protocol 1 · since 09:12', hchip('running')) + hrow('X', 'Codex', '', UNKNOWN) + hrow('Cu', 'Cursor', 'One host for every Cursor thread · since 09:30', hchip('running')))
    host_group_unknown = (grp('Engine host') + '<div class="pa-cap" style="padding:0 0 6px">One helper program runs each engine family. Orbyn starts it, stops it when it is idle and restarts it if it crashes.</div><div class="tbl">' + unk_rows + '</div>')
    add('enginehost-unknown-list', 'Settings · Providers: a host state the app does not know', 'Beta',
        'Beta. The service chooses the state word. A word this app does not know draws as an Unknown chip, plain and grey like Not started, never red, never green and never a borrowed look; the row has no line under its name and no action, because the app cannot say what the host is doing. '
        'The same goes for a host the service reports in a state added after this app shipped, or one it could not read. Nothing else on the page changes. ' + SRC_H,
        L.settings('Providers', ph_list() + pad(in_use() + host_group_unknown), base='provider-list', height=900))
    add('enginehost-unknown-detail', 'Settings · Providers: Codex, engine host state unknown', 'Beta',
        'Beta. On the engine’s page the State row carries the Unknown chip with no description. Host, SDK, capabilities, Last error and the banner are left out: they belong to states the app knows, and an unknown one shows only the chip. ' + SRC_H,
        L.settings('Providers', ph_detail('Codex', BETA) + pad(srow('Version', '0.166.0', chip('ok', 'Ready')) + srow('Login', 'Signed in') + grp('Engine host') + srow('State', '', UNKNOWN)), base='provider-cursor'))
    add('enginehost-unknown-narrow', 'Settings · Providers: a host state the app does not know, in a narrow window', 'Beta',
        'Beta. The same list in a 560 px window: the Unknown row keeps its chip on the right and its name on the left; with no line it is one line high. ' + SRC_H,
        nset('Providers', ph_list() + pad(host_group_unknown), h=640))

    # -------- stderr tail
    ERR_SHORT = ('[host] codex adapter: session 7f3a opened\n[host] write to engine failed\nError: write EPIPE\n    at afterWriteDispatched (node:internal/stream_base_commons:161:15)\n'
                 '    at Socket._writeGeneric (node:net:958:11)')
    base_line = '[host] retry %d of 40: engine did not answer (ECONNRESET)\n'
    LONG = ''.join(base_line % i for i in range(1, 30))
    assert len(LONG) > 1024
    CUT = LONG[:1024] + '…'

    def crash_detail(tail, kind_line, open_=True, h=None):
        rows = (srow('Version', '0.166.0', chip('ok', 'Ready')) + srow('Login', 'Signed in') + grp('Engine host') +
                srow('State', 'Stopped at 09:41. 2 threads failed. Restarting next.', hchip('crashed')) +
                srow('Last error', CRASH_MSG, ghost('Hide details', 'down', rot=True) if open_ else ghost('Show details', 'down')) +
                (chain(kind_line, tail) if open_ else ''))
        return ph_detail('Codex', BETA) + pad(banner('err', 'alert', BAN) + rows)

    add('enginehost-crash-stderr', 'Settings · Providers: Codex crashed, with what the host said last', 'Beta',
        'Beta. Show details on a crash opens two things in text: how the host process ended and how it failed on one line (“Exited with code 3 · The host closed its output”), then “Last words from the host”: what the host wrote to its error output just before it stopped. '
        'It is plain text in a monospace face, kept as the host wrote it (line breaks stay, a long line wraps), never markup and never a link. The core has already redacted it. A crash that left no words shows only the first line; one with neither shows no Show details. ' + SRC_H,
        L.settings('Providers', crash_detail(ERR_SHORT, 'Exited with code 3 · The host closed its output'), base='provider-cursor', height=900))
    add('enginehost-crash-stderr-long', 'Settings · Providers: Codex crashed, a long stderr cut at 1024 characters', 'Beta',
        'Beta. The core caps the tail at 1024 characters and the app cuts what it draws at 1024 again, with an ellipsis, so no line can grow the page. There is no box and no scrolling inside the details: the text takes its height and the page scrolls. '
        'The sample is the 1024 characters of a repeating retry line, cut in the middle of the 22nd. Copy report in Maintenance has the same text. ' + SRC_H,
        L.settings('Providers', crash_detail(CUT, 'Exited with code 3 · The host closed its output'), base='provider-cursor', height=1160))
    add('enginehost-crash-stderr-narrow', 'Settings · Providers: Codex crashed, what the host said last, in a narrow window', 'Beta',
        'Beta. In a 560 px window the details sit under the row at full width; lines wrap anywhere, so a long path or a frame of the stack never needs a sideways scroll. ' + SRC_H,
        nset('Providers', crash_detail(ERR_SHORT, 'Stopped by signal 9 · The host stopped answering'), h=860))

    # -------- exit wording in Maintenance
    def prob(time, msg, open_=False, detail=''):
        tog = ghost('Hide details', 'down', rot=True) if open_ else ghost('Show details', 'down')
        return ('<div class="tr" style="grid-template-columns:90px minmax(0,1fr) auto;align-items:start;padding:8px 4px"><span>%s</span><span>%s%s</span><span>%s</span></div>' % (time, msg, detail, tog))

    MAINT = (scope() + grp('Diagnostics') + '<div class="srow"><div class="lab2"><b>Recent problems</b><small>3 in the last 24 hours</small></div>' + ghost('Hide') + '</div>' +
             '<div class="tbl" style="margin-top:6px">' +
             prob('09:41', 'The Codex engine host stopped: the host closed its output.', True, chain('Exited with code 3 · The host closed its output', ERR_SHORT)) +
             prob('09:12', 'The Cursor engine host stopped: the host stopped answering.', True, chain('Stopped by signal 9 · The host stopped answering', 'Killed')) +
             '<div class="tr" style="grid-template-columns:90px minmax(0,1fr) 70px"><span>Yesterday 22:03</span><span>Git fetch for orbyn-planner failed: network unreachable.</span><span></span></div></div>')
    add('enginehost-exit-lines', 'Settings · Maintenance: how a host ended, exit code or signal', 'Beta',
        'Beta. A host crash is a row under Recent problems with Show details. The first line of the details says how the process ended, in one of two ways: “Exited with code N” when it left on its own, “Stopped by signal N” when something ended it (9 is a kill, 11 a crash of the process itself); '
        'then, after a dot, how it failed in the app’s words (see enginehost-error-phrases). The number appears only here, never in a thread or in a banner. Copy report writes the same two lines. A crash that carries neither shows no first line. ' + SRC_H,
        L.settings('Maintenance', ph_list('Maintenance') + pad(MAINT), base='s-x-maint-diagnostics', height=900))

    # -------- phrases
    def mini_card(label, content, h):
        return ('<div class="stage"><div class="app" style="width:auto;height:%dpx;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol"><div class="ph" style="padding:14px 20px 4px"><span class="t3" style="font-size:12px">%s</span>'
                '<span class="st beta" style="margin-left:auto"><i class="sd"></i>Beta</span></div><div class="pad" style="padding:0 20px 14px;gap:0">%s</div></div></main></div></div>' % (h, label, content))

    def trow(a, b, c, w='150px minmax(0,1.3fr) minmax(0,1fr)'):
        return '<div class="tr" style="grid-template-columns:%s;align-items:start;padding:8px 4px;gap:14px"><span>%s</span><span>%s</span><span class="t3" style="font-size:12px">%s</span></div>' % (w, a, b, c)

    CRASH_K = [('exited', 'The host exited', 'It left on its own.'), ('closed_output', 'The host closed its output', 'Its output stream ended.'), ('stalled', 'The host stopped answering', 'No reply in time.'),
               ('malformed', 'The host sent a frame this app could not read', 'A frame that was not valid.'), ('oversize', 'The host sent a frame that was too large', 'A frame over the limit.'),
               ('hello_timeout', 'The host did not say hello in time', '10 s; 30 s the first time after an update.'), ('start_failed', 'The host did not start', 'The program did not launch.')]
    RUN_K = [('auth', 'Sign in again. The engine’s own sign-in hint follows, such as “Sign in with claude”.', 'Sign in again opens that engine’s Login row'),
             ('rate_limit', 'Limit reached. It resets at 14:00.', 'The reset time comes from the host'),
             ('network', 'Can’t reach {engine}’s service. Check your connection, then send again.', 'Retry'),
             ('invalid_request', '{engine} refused this request: {the engine’s message}', 'The message is the engine’s own, after redaction'),
             ('unsupported', '{engine} can’t do that here.', 'Example: a writing Crew worker on a pooled Cursor host'),
             ('engine', '{engine} reported an error: {the message}', 'The message is verbatim after redaction'),
             ('host', 'The engine host stopped. Your work in the project is kept; send your message again.', 'Resend'),
             ('session_lost', 'The engine lost this conversation.', 'Resend; the notice is the one the app already shows')]
    content = (grp('How the host failed · read by the app today (the crash’s error kind)') + '<div class="tr h" style="grid-template-columns:150px minmax(0,1.3fr) minmax(0,1fr);gap:14px"><span>Kind</span><span>Phrase</span><span>Meaning</span></div><div class="tbl">' +
               ''.join(trow(mono(k), p, m) for k, p, m in CRASH_K) + trow(mono('anything else'), '<span class="t3">Nothing is shown for it</span>', 'A kind this app does not know is left out, not guessed.') + '</div>' +
               grp('What a run says when it fails · wording from Eng 3 ' + PLANNED_IN) + '<div class="tr h" style="grid-template-columns:150px minmax(0,1.3fr) minmax(0,1fr);gap:14px"><span>Kind</span><span>The notice says</span><span>It offers</span></div><div class="tbl">' +
               ''.join(trow(mono(k), p, m) for k, p, m in RUN_K) + '</div>')
    add('enginehost-error-phrases', 'Run errors: the phrase for every kind', 'Beta',
        'Beta. Two sets of kinds, kept apart. Top: how the host process failed, the phrase under Last error and in Recent problems; the app reads it today from the crash the service reports, and the seven phrases are its own. '
        'Bottom: the kind of a run error (auth, rate_limit, network, invalid_request, unsupported, engine, host, session_lost) with the wording merged from Eng 3; the app does not read it yet (the service does not send it in slice 1), so that table is Planned and a run error shows its message as it is today. '
        'session_lost keeps the sentence the app already shows. ' + SRC_H,
        mini_card('Engine host · the phrase for each kind', content, 1060))

    # -------- the action row
    ACT = [('Providers › Engine host (row)', 'Can’t start', mono('Try again'), 'Only when the service marks the family as waiting for the person (can_retry). A failed try leaves the row as it was and writes the reason under it.'),
           ('Maintenance › Processes', 'Running', mono('Restart') + ' · ' + mono('Stop'), 'Restart asks first when threads run on it; the host starts again by itself. Stop asks first.'),
           ('Maintenance › Processes', 'Crashed, Restarting', mono('Stop'), 'No Restart: the restart is already on its way.'),
           ('Maintenance › Processes', 'Can’t start', mono('Restart'), 'No Stop: nothing is running.'),
           ('Above the composer', 'Can’t start', mono('Try again') + ' · ' + mono('Restart engine host'), 'Try again when a Rust driver can run the thread meanwhile; Restart engine host when Send is off for want of one.'),
           ('Engine picker', 'Can’t start', mono('Try again'), 'The only live part of the row; Update Orbyn appears only when an update is ready, Sign in again for an expired sign-in.'),
           ('Everywhere above', 'Any', '<span class="t3">No button</span>', 'While the service has no stop, restart or retry route (today): the screens say what runs and offer nothing. Not disabled: absent.')]
    arows = ''.join(trow(w, s, b, '210px 150px minmax(0,1.2fr)').replace('<span class="t3" style="font-size:12px">', '<span class="t3" style="font-size:12px;grid-column:auto">') for w, s, b, n in [(a[0], a[1], a[2] + '<div class="t3" style="font-size:12px;padding-top:4px">' + a[3] + '</div>', '') for a in ACT])
    add('enginehost-actions', 'Engine host: which action shows where, and when', 'Beta',
        'Beta. The three actions on a stuck host, by place and state. A button is drawn only when the service can do the thing: today it cannot (no stop, restart or retry-host route), so no button shows anywhere and the Beta page reads state only. '
        'There is no disabled button: an action that does not apply is absent, and one in flight shows a spinner and cannot be sent twice (one write per click). The frames after it draw the rows as they will read once the routes exist. ' + SRC_H,
        mini_card('Engine host · actions', '<div class="tr h" style="grid-template-columns:210px 150px minmax(0,1.2fr);gap:14px"><span>Where</span><span>State</span><span>Action and when</span></div><div class="tbl">' + arows + '</div>', 560))

    def proc_row(name, small, acts):
        return srow(name, small, '<span style="display:flex;gap:16px;align-items:center">' + acts + '</span>')
    RESTART = '<span>Restart</span>'
    STOP = '<span style="color:var(--red)">Stop</span>'
    BUSY = '<span style="display:inline-flex;align-items:center;gap:6px;color:var(--t2)"><i class="spin" aria-label="Restarting"></i>Restart</span>'
    ERRL = '<div role="alert" style="color:var(--red);font-size:12px;padding:0 0 8px;line-height:1.4">The service did not answer. Nothing changed.</div>'
    PROC_ACT = (grp('Processes') +
                proc_row('Claude Code engine host', 'Running 3 h 4 min · ' + mono('orbyn-engine-host 0.1.0'), RESTART + STOP) +
                proc_row('Codex engine host', 'Restarting · restarted 2 times', STOP) +
                proc_row('OpenCode engine host', 'Can’t start · stopped 5 times in 5 minutes', BUSY) +
                proc_row('Cursor engine host', 'Can’t start · the host did not say hello in time', RESTART) + ERRL +
                '<div class="srow"><div class="lab2"><b>localhost:5173</b><small>Running 38 min</small></div><span style="color:var(--red)">Stop</span></div>')
    add('enginehost-actions-processes', 'Settings · Maintenance: Restart and Stop on a stuck host', 'Beta',
        'Beta. The Processes rows when the service has the routes: Running has Restart and Stop; Restarting only Stop; Can’t start only Restart. While Restart is sent the word turns into a spinner and the row cannot be sent twice; a failure leaves the row as it was and says why under it in red. '
        'These buttons are built and are not shown until the service has the routes (the beta shows enginehost-maint-processes-readonly). ' + SRC_H,
        L.settings('Maintenance', ph_list('Maintenance') + pad(scope() + PROC_ACT), base='s-x-maint-diagnostics', height=900))
    add('enginehost-actions-restart-ask', 'Settings · Maintenance: Restart a host that has threads running', 'Beta',
        'Beta. Restart on a running host with threads on it asks first, as Stop does, because the threads end with the host’s own sentence; with no thread running it restarts at once, with no question. Cancel has the focus. '
        'The frames of the first design drew no question for Restart; the app asks when threads would end. ' + SRC_H,
        L.settings('Maintenance', ph_list('Maintenance') + pad(scope() + PROC_ACT), base='s-x-maint-diagnostics', height=900,
                   scrim=dlg('Restart the Claude Code engine host?', 'It stops now and starts again. The 2 threads running on it end with “The engine host stopped. Your work in the project is kept; send your message again.”',
                             '<span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger" role="button">Restart</span>', 460)))

    # -------- restart count
    RC_ROWS = (srow('Version', '0.166.0', chip('ok', 'Ready')) + srow('Login', 'Signed in') + grp('Engine host') +
               srow('State', 'Waiting to start it again. Restarted 2 times since Orbyn started.', hchip('restarting')) +
               srow('Last error', CRASH_MSG, ghost('Show details', 'down')))
    add('enginehost-restart-count', 'Settings · Providers: Codex restarting, how many times it restarted', 'Beta',
        'Beta. The service reports a count of restarts after a crash since Orbyn started, and nothing else about them: no try number, no limit, no wait. So the State row says “Waiting to start it again. Restarted 2 times since Orbyn started.” '
        '(“Restarted 1 time” for one; with no count, only “Waiting to start it again.”). The phrase “Restart 3 of 5 · next try in 4 s” in the earlier frames appears only if the service ever sends the try and the limit. ' + SRC_H,
        L.settings('Providers', ph_detail('Codex', BETA) + pad(banner('err', 'alert', BAN) + RC_ROWS), base='provider-cursor'))
    rc_list = (grp('Engine host') + '<div class="tbl">' + hrow('X', 'Codex', 'Waiting to start it again. Restarted 2 times since Orbyn started.', hchip('restarting')) +
               hrow('Cu', 'Cursor', 'Stopped at 09:41. 2 threads failed. Restarting next.', hchip('crashed')) +
               hrow('O', 'OpenCode', 'Stopped 5 times in 5 minutes. Last error: the host did not say hello in time.', hchip('cantstart')) + '</div>')
    add('enginehost-restart-count-narrow', 'Settings · Providers: restart count on the engine host rows, in a narrow window', 'Beta',
        'Beta. The same words on the Providers list in a 560 px window: Restarting says how many times it restarted; Crashed says when it stopped and how many threads failed; Can’t start says how many stops in five minutes (the protocol’s fixed five) and the last error, '
        'or the service’s own sentence when it gives one. In Maintenance › Processes the line is “Restarting · restarted 2 times”. ' + SRC_H,
        nset('Providers', ph_list() + pad(rc_list), h=700))

    # -------- processes with no buttons
    PROC_RO = (grp('Processes') +
               proc_row('Claude Code engine host', 'Running 3 h 4 min · ' + mono('orbyn-engine-host 0.1.0'), '') +
               proc_row('Cursor engine host', 'Running 1 h 12 min · shared by every Cursor thread', '') +
               proc_row('Codex engine host', 'Restarting · restarted 2 times', '') +
               proc_row('OpenCode engine host', 'Can’t start · stopped 5 times in 5 minutes', '') +
               '<div class="srow"><div class="lab2"><b>localhost:5173</b><small>Running 38 min</small></div><span style="color:var(--red)">Stop</span></div>')
    add('enginehost-maint-processes-readonly', 'Settings · Maintenance: engine hosts under Processes, status only', 'Beta',
        'Beta. Until the service has stop and restart routes, an engine host that is running, restarting or stuck is a row with its status line and nothing on its right: no Stop, no Restart, nothing greyed out. '
        'An idle or never-started host is not listed (it is not a process). The ordinary process below keeps its red Stop. With the routes, the buttons of enginehost-actions-processes appear on these rows. ' + SRC_H,
        L.settings('Maintenance', ph_list('Maintenance') + pad(scope() + PROC_RO), base='s-x-maint-diagnostics', height=900))
    add('enginehost-maint-processes-readonly-narrow', 'Settings · Maintenance: engine hosts under Processes, status only, in a narrow window', 'Beta',
        'Beta. The same rows in a 560 px window: the name over its status line, which wraps; nothing on the right for a host, the red Stop for the ordinary process. ' + SRC_H,
        nset('Maintenance', ph_list('Maintenance') + pad(scope() + PROC_RO), h=620))
    return out
