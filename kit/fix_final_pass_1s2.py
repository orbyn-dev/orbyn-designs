"""Final visual pass, Settings navigation slice 1S2 (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/engineer-designs.html only.

Defects found by the strict by-eye pass of the 49 frames of slice 1S2:
  D1  host-picker-off: the Off host row was dimmed with opacity .5 (text 2.1 to 3.6:1, "Turn on" is an action).
  D2  install-failed: the log card sat 2 px above the Version divider.
  D3  devices-this-device-detail: said the app version is 0.1.0 (1); every other frame says 0.42.1.
  D4  s-about, logo-settings-about: Codex 0.98, while the Providers frames say Codex 0.166.0.
  D5  s-about still had the old "O" tile and no orbyn.dev row; logo-settings-about had no Third-party notices row.
      Both pages now carry the same five rows and the mark.
  D6  Crew budget text "default 1M tokens or $10" (no dollar figures anywhere): profile-list, -none, -invalid,
      -in-use, profile-picker-crew.
  D7  provider-antigravity: "Windows" in a list of things not verified read like a quota window.
  D8  redact-settings, redact-off-project: the row text wrapped and left "are." alone on a second line.
  D9  redact-off-project: the page behind the dialog already listed orbyn-engine as a project with redaction off,
      while the dialog asks to turn it off.
  D10 redact-pattern-add, redact-pattern-error: the list behind the dialog already held the "Stripe live key"
      pattern that the dialog is adding.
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
        assert new in t, (i, old[:80])
        return
    h = h[:s] + t.replace(old, new, count) + h[e:]


# D1 the Off host row recedes by colour, not by opacity; Turn on stays a full-contrast action
sub('host-picker-off', '<div class="pc-dim">', '<div class="pc-off">')
sub('host-picker-off', '<span><b style="font-weight:500">GitLab</b>',
    '<span><b style="font-weight:500;color:var(--t2)">GitLab</b>')
sub('host-picker-off', '<span class="pl" style="background:var(--sel);color:var(--t1)">L</span>',
    '<span class="pl" style="background:var(--sel);color:var(--t2)">L</span>')
sub('host-picker-off', 'The row is dimmed with Off and Turn on.',
    'The row shows Off and a Turn on button, in quieter ink.')

# D2 room between the log card and the Version row
sub('install-failed', '<div style="padding:8px 0 2px"><div class="pa-log">',
    '<div style="padding:8px 0 12px"><div class="pa-log">')

# D3 one app version everywhere
sub('devices-this-device-detail', 'Orbyn Engineering 0.1.0 (1)', 'Orbyn Engineering 0.42.1')

# D4 one Codex version (the Providers frames show 0.166.0 installed)
for i in ('s-about', 'logo-settings-about'):
    sub(i, 'Codex 0.98', 'Codex 0.166.0')

# D5 About: the mark, and the same rows on both frames
MARK = ('<span class="mkt" style="width:40px;height:40px;border-radius:9px"><svg class="mk" width="28" height="28" '
        'aria-hidden="true"><use href="#m-eng"/></svg></span>')
sub('s-about',
    '<span class="pl" style="width:40px;height:40px;border-radius:11px;background:var(--btn);color:var(--btnt);'
    'display:grid;place-items:center;font-weight:500">O</span>', MARK)
ORBYN = ('<div class="srow"><div class="lab2"><b>orbyn.dev</b><small>Website, documentation and release notes'
         '</small></div><span class="ghost">Open</span></div>')
THIRD = ('<div class="srow"><div class="lab2"><b>Third-party notices</b><small>Terminal completions use open command '
         'specs (MIT).</small></div><span class="ghost">View</span></div>')
s0, e0 = span('s-about')
if ORBYN not in h[s0:e0]:
    sub('s-about', THIRD, THIRD + ORBYN)
s0, e0 = span('logo-settings-about')
if THIRD not in h[s0:e0]:
    sub('logo-settings-about', ORBYN, THIRD + ORBYN)
sub('s-about', 'Version, updates and licences. An update downloads',
    'Version, updates, licences, third-party notices and the orbyn.dev link. An update downloads')

# D6 no dollar figures in the Crew budget text
for m in list(re.finditer(r'<section id="([^"]+)"', h)):
    i = m.group(1)
    s, e = span(i)
    t = h[s:e]
    if '1M tokens or $10' in t:
        h = h[:s] + t.replace('1M tokens or $10', '1M tokens') + h[e:]

# D7
sub('provider-antigravity', 'Models, sessions and Windows are not verified.',
    'Models, sessions and running on Windows are not verified.')

# D8 one-line row text
OLD_ROW_TXT = ('<small>orbyn-engine · its threads show “Redaction off” in the header, and agents read its values as '
               'they are.</small>')
NEW_ROW_TXT = '<small>orbyn-engine · threads show “Redaction off”; agents read its real values.</small>'
sub('redact-settings', OLD_ROW_TXT, NEW_ROW_TXT)

# D9 before the dialog is confirmed, no project has redaction off
sub('redact-off-project',
    '<div class="srow"><div class="lab2"><b>Projects with redaction off</b>' + OLD_ROW_TXT +
    '</div><span class="ghost">Manage</span></div>',
    '<div class="srow"><div class="lab2"><b>Projects with redaction off</b>'
    '<small>None. Redaction is on in every project.</small></div></div>')

# D10 the pattern being added is not in the list yet
ROW_START = ('<div class="pd-trow" style="grid-template-columns:minmax(0,1fr) minmax(0,1.4fr) 100px 28px">'
             '<span><b>Stripe live key</b></span>')
for i in ('redact-pattern-add', 'redact-pattern-error'):
    s, e = span(i)
    t = h[s:e]
    a = t.find(ROW_START)
    if a >= 0:
        b = t.index('<div class="pd-trow"', a + 10)
        h = h[:s] + t[:a] + t[b:] + h[e:]

open(P, 'w', encoding='utf-8').write(h)
print('ok')
