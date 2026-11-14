"""Components claims fixes (2026-11-14). Idempotent; run from the repo root. Edits artifacts/components.html only.
Removes statements a release build cannot back (account gate Off, no sync, no update channel; settings and memory are stored on this
device; engines keep their own login), plus: menus key label, model-picker names, status specimens."""
P = 'artifacts/components.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new):
    """Replace old by new inside section i; no-op when already done (new present and old absent)."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new == '' or new in t, (i, old[:70])
        return
    h = h[:s] + t.replace(old, new, 1) + h[e:]


# inputs: choice specimens without protection/encryption wording, no sync toggle
sub('inputs', '<span class="chk"><span class="radio on"></span>Standard protection</span><span class="chk"><span class="radio"></span>Advanced protection</span>',
    '<span class="chk"><span class="radio on"></span>Compact</span><span class="chk"><span class="radio"></span>Comfortable</span>')
sub('inputs', '<span class="chk"><span class="tgl on" role="switch" aria-checked="true"></span>Sync on mobile data</span>',
    '<span class="chk"><span class="tgl on" role="switch" aria-checked="true"></span>Wrap long lines</span>')
sub('inputs', '<b>Standard protection</b><small>Encrypted on your device. You can recover with your email and a trusted device.</small>',
    '<b>Compact</b><small>Fits more rows on the screen.</small>')
sub('inputs', '<b>Advanced protection</b><small>Only your devices hold the keys. If you lose them and your recovery key, Orbyn cannot help.</small>',
    '<b>Comfortable</b><small>More space between rows.</small>')

# menus: ⌘D is Toggle Changes in the app; Duplicate has no key
sub('menus', '<use href="#i-copy"/></svg>Duplicate<kbd>⌘D</kbd></div>', '<use href="#i-copy"/></svg>Duplicate</div>')

# dialogs: the typed-confirmation specimen no longer carries protection or key claims
sub('dialogs', '<h4>Turn on Advanced protection</h4><p>Only your devices will hold the keys. Save your recovery key before you continue.</p>',
    '<h4>Remove orbyn-docs</h4><p>This removes the project from the list in Orbyn.</p>')
sub('dialogs', '<span class="ghost">Not now</span><span class="btn dis">Turn on</span>', '<span class="ghost">Not now</span><span class="btn dis">Remove</span>')

# toasts: no recovery key / sync / update specimens
sub('toasts', 'Save your recovery key. Without it, Advanced protection can’t be undone if you lose this device.<div class="end"><span class="ghost sm">Later</span><span class="btn sm">Save key</span></div>',
    'A worker is waiting for you to allow a command.<div class="end"><span class="ghost sm">Later</span><span class="btn sm">Review</span></div>')
sub('toasts', 'Couldn’t sync 2 changes. The server refused them because the list was deleted on another device.',
    'Couldn’t save 2 changes. The file was changed on disk.')
sub('toasts', 'Orbyn Notes 1.4 is ready. It installs when you quit.<div class="end"><span class="ghost sm">Restart now</span></div>',
    'The dev server is running on localhost:5173.<div class="end"><span class="ghost sm">Open</span></div>')
sub('toasts', 'Offline · 3 changes waiting. They sync as soon as you’re back online.<div class="end"><span class="ghost sm">See changes</span></div>',
    'You’re offline. Check your connection.<div class="end"><span class="ghost sm">Retry</span></div>')

# states: nothing is claimed about sync or safety
sub('states', 'Your note is safe on this device. Try again, or check your connection.', 'Your note is still on this device. Try again, or check your connection.')
sub('states', 'Everything here still works. 2 changes will sync later.</span><span class="ghost">See changes</span>',
    'Everything here still works.</span><span class="ghost">Try again</span>')

# status: sync words are the After-the-beta account feature; progress meters are specimens
sub('status', '<h5>Sync</h5>', '<h5>Sync · after the beta</h5>')
sub('status', '<h5>Progress</h5>', '<h5>Progress · specimen</h5>')

# library-rows: no "never leaves the computer"
sub('library-rows', ' and never leaves the computer.', '.')

# model-picker: the app's Codex model is GPT-5.5; no invented Mini
sub('model-picker', '<b>GPT-5.2 Codex</b>', '<b>GPT-5.5</b>')
sub('model-picker', '<div class="mpr" role="option" aria-selected="false"><span class="mtx"><b>GPT-5.2 Codex Mini</b><small>Quick answers and small fixes.</small></span></div>', '')

# inputs (found on the by-eye pass): a read-only field without the recovery key / "stored only on your devices" claim; the email hint
# no longer says "we send a code, never a password" (sign-up is email, password, then code)
sub('inputs', '<label>Recovery key</label><div class="inp"><span class="v mono">ORB-4K2P-…-9QXA</span></div><small class="hint">Shown once. Stored only on your devices.</small>',
    '<label>Project path</label><div class="inp"><span class="v mono">~/code/orbyn-docs</span></div><small class="hint">Read-only.</small>')
sub('inputs', '<small class="hint">We send a code, never a password.</small>', '<small class="hint">Check the spelling before you continue.</small>')
# toasts: the offline toast says nothing about where changes are kept
sub('toasts', 'You’re offline. Changes are saved on this device.', 'You’re offline.')

# menus: the tooltip specimen shows no shortcut (⌘⇧P is not an app command); status: the sync words are marked in the section text too
sub('menus', '<span class="cmp-tip">Pinned · ⌘⇧P</span>', '<span class="cmp-tip">Pinned</span>')
sub('status', 'Planned; Synced, Syncing, Offline, Couldn’t sync.</p>', 'Planned; Synced, Syncing, Offline, Couldn’t sync (the sync words come after the beta).</p>')

for bad in ('Advanced protection', 'recovery key', 'Recovery key', 'Stored only on your devices', 'never a password', 'saved on this device',
            'GPT-5.2', 'never leaves the computer', 'will sync later', 'Restart now', 'Duplicate<kbd>'):
    assert bad not in h, bad
open(P, 'w', encoding='utf-8').write(h)
