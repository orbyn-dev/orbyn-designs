"""Final visual pass, Settings navigation slice 1S1 (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/engineer-designs.html only.

Defects found by the strict by-eye pass of the 49 frames of slice 1S1:
  D1  acct-2fa-wrong: the error line wrapped and left "left." alone on a second line.
  D2  devices-error: the last list was dimmed with opacity .55, so every row text measured
      2.3 (Light), 2.79 (Dark) and 3.25 (Dim) against 4.5:1. The red row above already says it failed.
  D3  acct-signup-done: the sidebar footer said "Synced" while the card says the settings are not
      connected yet; it now reads "Not connected", like acct-settings-not-connected.
  D4  The Account page lists three devices (two when narrow) under a header that said "Devices · 5":
      the header now says how many of the five are shown.
"""
import re

P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new, count=1):
    """Replace old by new inside section i; no-op when already done."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new in t, (i, old[:70])
        return
    h = h[:s] + t.replace(old, new, count) + h[e:]


# D1 one line, no orphan word
sub('acct-2fa-wrong',
    'That code isn’t right. Codes change every 30 seconds, so try the current one. 3 tries left.',
    'That code isn’t right. Codes change every 30 seconds. 3 tries left.')

# D2 the stale list keeps full contrast; the red row above is the signal
sub('devices-error', '<div style="opacity:.55;pointer-events:none">', '<div style="pointer-events:none">')
sub('devices-error',
    'keeps the last list dimmed. Red is only this failure.',
    'keeps the last list at full contrast, with its buttons inactive. Red is only this failure.')

# D3 footer says what is true before the connect step
sub('acct-signup-done',
    '<span class="ac-st "><svg class="ic xs" aria-hidden="true"><use href="#i-check2"/></svg>Synced</span>',
    '<span class="ac-st ">Not connected</span>')
sub('acct-signup-done', 'aria-label="Account and sync: Synced"', 'aria-label="Account and sync: Not connected"')
sub('acct-signup-done',
    'The person is signed in now, so the sidebar footer shows the sync status.',
    'The person is signed in now, but this computer’s settings are not connected yet, so the sidebar footer reads “Not connected” until the connect step is finished or skipped.')

# D4 the header counts what is shown out of what exists
for m in list(re.finditer(r'<section id="([^"]+)"', h)):
    i = m.group(1)
    s, e = span(i)
    t = h[s:e]
    if 'Devices · 5' in t:
        rows = len(re.findall(r'class="ac-dev"', t))
        assert rows in (2, 3), (i, rows)
        h = h[:s] + t.replace('Devices · 5', 'Devices · %d of 5' % rows) + h[e:]

open(P, 'w', encoding='utf-8').write(h)
print('ok')
