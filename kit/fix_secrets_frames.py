"""Secrets settings frames and "Synced now" truthfulness (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/engineer-designs.html only.

A  Settings > Secrets (redact-*), as decided with Engineering 2:
   1  "Projects with redaction off" always shows Manage, also when none. New frame redact-manage-projects: Manage
      opens a dialog that lists the projects with their state; "Turn off..." opens the warning dialog
      (redact-off-project), "Turn on" is a plain button with no confirm.
   2  Pattern row menu (the dots on each row of Your patterns): Edit and Remove. New frames redact-pattern-menu and
      redact-pattern-remove (Remove asks once, Cancel is the default).
   3  No global "What agents read" switch: the row reads "On by default" with no toggle; the one place to switch it
      off is Manage, for one project.
   4  Recognised formats lists the nine formats in the app's order with masked shapes built from the public prefix.
   5  redact-pattern-broad: the check runs on a sample of ordinary text, counts in characters of that sample.
B  "Synced now" only where sync is working: acct-reauth-network (Orbyn can't be reached: Offline) and devices-error
   (the list couldn't load: Couldn't sync). The other 24 frames show a healthy sync (footer Synced, Settings sync
   "Up to date" where it is drawn) and keep "Synced now".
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
    if new in t:
        return
    assert old in t, (i, old[:90])
    t = t.replace(old, new) if count == 0 else t.replace(old, new, count)
    h = h[:s] + t + h[e:]


def balanced_end(t, start):
    """Index just after the </div> that closes the <div> opening at t[start]."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0).startswith('<div') else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


# ---------------------------------------------------------------- A: Secrets
TGL = '<span class="tgl on" role="switch" aria-checked="true"></span>'
GRP = '<div class="grp" style="padding:18px 0 4px">%s</div>'
FORMATS = [
    ('Private key block', '-----BEGIN … PRIVATE KEY-----'),
    ('API key', 'sk-••••••••'),
    ('GitHub token', 'ghp_••••••••'),
    ('AWS access key', 'AKIA••••••••'),
    ('AWS secret key', '40 characters after an access key'),
    ('Slack token', 'xoxb-••••••••'),
    ('Bearer token', 'Bearer ••••••••'),
    ('JSON Web Token', 'eyJ•••••.•••••.•••••'),
    ('Environment values named like a secret', 'KEY, TOKEN, SECRET, PASSWORD'),
]


def fmt_row(name, ex):
    return ('<div class="srow"><div class="lab2"><b>%s</b><small><span class="pd-ex">%s</span></small></div>%s</div>'
            % (name, ex, TGL))


AGENTS_SMALL = ('A hidden value is replaced by a label such as [hidden: AWS secret key]. On by default. Switched off '
                'per project.')
AGENTS_ROW = ('<div class="srow"><div class="lab2"><b>What agents read</b><small>%s</small></div></div>')
AGENTS_SMALL_NARROW = 'Replaced by a label. On by default. Switched off per project.'
PROJ_ROW = ('<div class="srow"><div class="lab2"><b>Projects with redaction off</b><small>%s</small></div>'
            '<span class="ghost">Manage</span></div>')
PROJ_NONE = 'None. Redaction is on in every project.'
CREW_ROW = ('<div class="srow"><div class="lab2"><b>Crew ledger and Crew objects</b><small>Locked on. No Crew object holds '
            'a secret: this is a hard rule, so it can’t be switched off, for any project.</small></div>'
            '<span class="pd-lockrow"><svg class="ic xs" aria-hidden="true"><use href="#i-lock"/></svg>Always on'
            '</span></div>')
PROJ_ONE = 'orbyn-engine · threads show “Redaction off”; agents read its real values.'

FULL = ['redact-settings', 'redact-off-project', 'redact-pattern-add', 'redact-pattern-error',
        'redact-pattern-broad', 'redact-builtin-off']
HEIGHT = {'redact-settings': 1160, 'redact-off-project': 1160, 'redact-pattern-add': 1100,
          'redact-pattern-error': 1100, 'redact-pattern-broad': 1145, 'redact-builtin-off': 1145,
          'redact-settings-narrow': 700}


def rewrite(i, narrow=False):
    global h
    s, e = span(i)
    t = h[s:e]
    if 'Bearer token' in t:
        return
    # What agents read: no switch, "On by default"
    k = t.index('<div class="srow"><div class="lab2"><b>What agents read</b>')
    k2 = balanced_end(t, k)
    t = t[:k] + AGENTS_ROW % (AGENTS_SMALL_NARROW if narrow else AGENTS_SMALL) + t[k2:]
    # Projects with redaction off: always present, always with Manage
    if '<b>Projects with redaction off</b>' in t:
        k = t.index('<div class="srow"><div class="lab2"><b>Projects with redaction off</b>')
        k2 = balanced_end(t, k)
        old = t[k:k2]
        small = PROJ_ONE if 'orbyn-engine ·' in old else PROJ_NONE
        t = t[:k] + PROJ_ROW % small + t[k2:]
    else:
        g = t.index(GRP % 'Recognised formats')
        t = t[:g] + PROJ_ROW % PROJ_NONE + t[g:]
    # one Crew ledger row on every Secrets page (the pattern frames had a shorter variant)
    k = t.index('<div class="srow"><div class="lab2"><b>Crew ledger')
    k2 = balanced_end(t, k)
    t = t[:k] + CREW_ROW + t[k2:]
    # nine formats, the app's order (narrow: the first four, the page scrolls)
    a = t.index(GRP % 'Recognised formats') + len(GRP % 'Recognised formats')
    if narrow:
        # the narrow frame ends right after the last format row
        last = t.rindex('<div class="srow">')
        b = balanced_end(t, last)
    else:
        b = t.index(GRP % 'Your patterns')
    rows = FORMATS[:4] if narrow else FORMATS
    t = t[:a] + ''.join(fmt_row(n, x) for n, x in rows) + t[b:]
    t = t.replace('style="height:%dpx"' % 1090, 'style="height:%dpx"' % HEIGHT[i], 1) if not narrow else t
    h = h[:s] + t + h[e:]


for i in FULL:
    rewrite(i)
rewrite('redact-settings-narrow', narrow=True)

# --- descriptions
sub('redact-settings',
    'Settings › Secrets lists where values are hidden (terminal blocks, what agents read, the Crew ledger), the formats '
    'Orbyn recognises, and the person’s own patterns. “What agents read” is on by default and can be switched off per '
    'project, a visible, deliberate step with a warning and a “Redaction off” indicator in that project’s threads; '
    'Terminal blocks can be turned off too.',
    'Settings › Secrets lists where values are hidden (terminal blocks, what agents read, the Crew ledger), the nine '
    'formats Orbyn recognises, and the person’s own patterns. “What agents read” is on by default and has no switch '
    'for all projects: it reads “On by default. Switched off per project.” and has no button. There is exactly one '
    'Manage button on the page, on the row “Projects with redaction off” (also when no project is off): a project is '
    'switched off from there, a visible, deliberate step with a warning and a “Redaction off” indicator in that '
    'project’s threads; Terminal blocks can be turned off too.')
sub('redact-settings', 'Each recognised format can be turned off alone and shows what it looks like.',
    'Each recognised format can be turned off alone and shows what it looks like: a masked shape built from its '
    'public prefix, never a secret-shaped string. The pattern rows have a menu with Edit and Remove.')
sub('redact-off-project',
    'Switching “What agents read” off for one project asks once and says what changes:',
    'Manage lists the projects (redact-manage-projects); Turn off… on one project opens this dialog. It asks once and '
    'says what changes:')
sub('redact-settings-narrow',
    'Rows keep their switch at the right; the example text under a format is cut with an ellipsis.',
    'Rows keep their switch at the right; the example text under a format is cut with an ellipsis, and the page '
    'scrolls to the rest of the nine formats. What agents read has no switch and no button; the one Manage button is on Projects with redaction off.')
sub('redact-pattern-broad',
    'Orbyn tests a new pattern against the last 200 lines of the thread’s terminal output. A pattern that would hide '
    'nearly everything gets a note with the numbers; the person can still add it, because a broad pattern may be what '
    'they mean.',
    'Orbyn tests a new pattern on a sample of ordinary text. A pattern that would hide nearly all of it gets a note '
    'with the numbers; you can still add it, because a broad pattern may be what you mean.')
# the in-frame check: counts in characters of the sample drawn ("npm run build" = 13 characters)
sub('redact-pattern-broad',
    '<b>Matched 38 of 40 lines</b>The last 40 lines of this terminal',
    '<b>Hides 13 of 13 characters</b>of the sample text above')
sub('redact-pattern-broad',
    '<b style="font-weight:500">This pattern is very broad.</b> It would hide 38 of the last 40 lines of terminal '
    'output. Check the pattern, or add it anyway.',
    '<b style="font-weight:500">This pattern is very broad.</b> This would hide 13 of 13 characters of the sample. '
    'Check the pattern, or add it anyway.')
sub('redact-pattern-add',
    'Add pattern takes a name, a pattern (plain text or a regular expression) and where it applies.',
    'Add pattern takes a name, a pattern (plain text or a regular expression) and where it applies. The pattern '
    'rows have a menu with Edit and Remove (redact-pattern-menu).')


# --- new frames, built from redact-settings
def new_frame(fid, title, desc, overlay):
    global h
    if '<section id="%s"' % fid in h:
        return
    s, e = span('redact-settings')
    t = h[s:e]
    t = t.replace('<section id="redact-settings">', '<section id="%s">' % fid, 1)
    t = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>%s</h2><p>%s</p>' % (title, desc), t, count=1, flags=re.S)
    assert t.endswith('</main></div></div></div></section>')
    t = t[:-len('</main></div></div></div></section>')] + overlay + '</main></div></div></div></section>'
    # insert the new frame right after redact-off-project
    s2, e2 = span('redact-off-project')
    h = h[:e2] + t + h[e2:]


MANAGE = ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Redaction by project" style="width:520px">'
          '<h4>Redaction by project</h4><p>“What agents read” is on in every project until you turn it off for one. '
          'Terminal blocks and Crew objects are not affected.</p><div>'
          '<div class="srow"><div class="lab2"><b>orbyn-engineering</b><small>Redaction on</small></div>'
          '<span class="ghost">Turn off…</span></div>'
          '<div class="srow"><div class="lab2"><b>orbyn-planner</b><small>Redaction on</small></div>'
          '<span class="ghost">Turn off…</span></div>'
          '<div class="srow"><div class="lab2"><b>orbyn-engine</b><small>Redaction off · agents read its real values'
          '</small></div><span class="ghost">Turn on</span></div></div>'
          '<div class="acts"><span class="btn">Done</span></div></div></div>')
new_frame('redact-manage-projects', 'Secrets: redaction by project',
          'Manage opens a list of the projects with their state. Turn off… on a project that has redaction on opens the '
          'warning dialog (redact-off-project); Turn on is a plain button with no confirmation, because it is the safe '
          'direction. The row behind it shows Manage also when no project is off. Terminal blocks and Crew objects are '
          'not affected by anything in this list.', MANAGE)

MENU = ('<div class="menu" role="menu" aria-label="Pattern actions" style="right:RIGHTpx;top:TOPpx;width:170px">'
        '<div class="mi on" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/>'
        '</svg>Edit<span class="k"></span></div>'
        '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-trash"/>'
        '</svg>Remove…<span class="k"></span></div></div>')
MENU = MENU.replace('RIGHT', '32').replace('TOP', '1010')
PRESSED_OLD = '<span class="icb" role="button" aria-label="Pattern menu"'
PRESSED_NEW = '<span class="icb on" role="button" aria-label="Pattern menu"'
new_frame('redact-pattern-menu', 'Secrets: a pattern’s menu',
          'The ⋯ on a pattern row opens a menu with Edit and Remove. Edit opens the same dialog as Add a pattern with the '
          'pattern filled in. Remove… asks once (redact-pattern-remove). Pattern changes apply to new output.', MENU)

REMOVE = ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Remove Stripe live key?" style="width:440px">'
          '<h4>Remove Stripe live key?</h4><p>Values that match it will no longer be hidden.</p>'
          '<div class="acts"><span class="ghost">Cancel</span><span class="danger">Remove</span></div></div></div>')
new_frame('redact-pattern-remove', 'Secrets: remove a pattern',
          'Remove asks once and says what changes: values that match the pattern will no longer be hidden. The default '
          'button is Cancel. Nothing is removed until the button is pressed.', REMOVE)

s_, e_ = span('redact-pattern-menu')
if PRESSED_NEW not in h[s_:e_]:
    h = h[:s_] + h[s_:e_].replace(PRESSED_OLD, PRESSED_NEW, 1) + h[e_:]

# ---------------------------------------------------------------- B: Synced now


def foot_me(sec_id):
    s_, e_ = span(sec_id)
    t_ = h[s_:e_]
    a = t_.index('<div class="ac-me"')
    return s_ + a, s_ + balanced_end(t_, a)


def sync_row(sec_id):
    s_, e_ = span(sec_id)
    t_ = h[s_:e_]
    k = t_.index('<b>Settings sync</b>')
    a = t_.rindex('<div class="srow">', 0, k)
    return s_ + a, s_ + balanced_end(t_, a)


OLD = '4 months ago · Synced now</small>'
# acct-reauth-network: Orbyn can't be reached -> the page behind says Offline (footer, Settings sync row, This device)
a1, b1 = foot_me('acct-settings-offline')
OFF_FOOT = h[a1:b1]
a2, b2 = foot_me('acct-reauth-network')
if h[a2:b2] != OFF_FOOT:
    h = h[:a2] + OFF_FOOT + h[b2:]
a1, b1 = sync_row('acct-settings-offline')
OFF_ROW = h[a1:b1]
a2, b2 = sync_row('acct-reauth-network')
if h[a2:b2] != OFF_ROW:
    h = h[:a2] + OFF_ROW + h[b2:]
sub('acct-reauth-network', OLD, '4 months ago · Offline</small>')

# devices-error: the list could not be loaded -> Couldn't sync (footer and This device row)
a1, b1 = foot_me('acct-settings-error')
ERR_FOOT = h[a1:b1]
a2, b2 = foot_me('devices-error')
if h[a2:b2] != ERR_FOOT:
    h = h[:a2] + ERR_FOOT + h[b2:]
sub('devices-error', OLD, '4 months ago · Couldn’t sync</small>')

open(P, 'w', encoding='utf-8').write(h)
print('ok', len(h))
