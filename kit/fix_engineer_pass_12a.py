#!/usr/bin/env python3
"""Engineer pass 12a (2026-11-18): by-eye pass over the next 40 frames of the worst-first ranking (rank-engineer-10), Light, Dark and Dim.
Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main 5d52eb55: SecretsSection.tsx, ProjectsOffDialog.tsx, PatternDialog.tsx,
SourceControlSection.tsx, ProviderDetail.tsx, InstallPanel.tsx, ProviderInstances.tsx, providerLabels.ts, crew/settings/crew.tsx).

A  Secrets family (redact-*, 10 frames; 8 viewed, redact-settings and redact-pattern-add scripted): the shared page drew an intro, "Reveal" wording, a Terminal blocks
   and What agents read description, a Crew ledger description, no group descriptions, and a patterns table with a Pattern column listing the pattern text. The code:
   intro "Orbyn hides values that look like secrets in the Crew ledger and in what Crew stores...", "Replaced by a grey mask.", "On by default. Switched off per project.",
   the long Crew ledger sentence, descriptions under Recognised formats and Your patterns, a Type column (Text / Regular expression) and no pattern text; the pattern
   menu item is "Remove" and opens under its button; the Manage dialog is "Projects with redaction off" with a Close X, one line per project ("name · Redaction on"),
   no Done; the Pattern field has its hint line.
B  Source control hosts (host-picker-menu, host-picker-off): the code lists a host with a status pill only; the per-host menu, Sign out / Sign in / Turn on buttons and
   the Off state are not built: Planned pills.
C  Provider detail (acp-detail, provider-opencode, install-done, install-failed): ProviderDetail.tsx draws the engine name as the title, a Version row with a
   Check for update button (Update to <latest> when newer), Login, Location and a Models group; no Ready pill, no Limited support pill on the version, no Crew tier row.
D  provider-states: "The eight states" over nine chips.
E  Execution profiles (profile-*): the app's Settings > Crew is the Crew Designs frame settings-crew; execution profiles are not built: Planned pill on the heading / dialog title.

Idempotent: python3 kit/fix_engineer_pass_12a.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}
PLANNED = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
PLANNED_PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new, count=1):
    """Exact replacement, asserted; text that is already new is left alone."""
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copy of %r, found %d' % (count, old[:60], sec.count(old)))
        return sec.replace(old, new)
    return sec


# ---------------------------------------------------------------- A Secrets family
SECRETS = ['redact-settings', 'redact-off-project', 'redact-pattern-remove', 'redact-pattern-menu', 'redact-manage-projects', 'redact-pattern-add',
           'redact-pattern-error', 'redact-pattern-broad', 'redact-builtin-off', 'redact-settings-narrow']
SCRIPTED = {'redact-settings', 'redact-pattern-add'}
INTRO_OLD = 'Orbyn hides values that look like secrets before they are shown on screen, copied into a message or stored. Reveal shows a value on that screen only.'
INTRO_NEW = ('Orbyn hides values that look like secrets in the Crew ledger and in what Crew stores. Your own patterns also mask ledger text when you read it, old rows '
             'included. Terminal blocks and what agents read follow later.')
BANNER_NARROW = '<div class="pad" style="gap:0px"><div class="t3" style="font-size:12.5px;line-height:1.5;padding-bottom:6px">Hiding in terminal blocks'
GRP_FORMATS = '<div class="grp" style="padding:18px 0 4px">Recognised formats</div>'
GRP_PATTERNS = '<div class="grp" style="padding:18px 0 4px">Your patterns</div>'
NOTE = '<div class="t3" style="font-size:12px;line-height:1.45;padding:0 0 6px">%s</div>'
HINT = ('<small class="t3" style="font-size:12px;line-height:1.4">Describe the shape of the value rather than pasting the value: a pattern is kept as written.</small>')


def secrets(sec):
    sec = rep(sec, INTRO_OLD, INTRO_NEW)
    if BANNER_NARROW in sec and INTRO_NEW not in sec:
        sec = rep(sec, BANNER_NARROW, '<div class="pad" style="gap:0px"><div class="t3" style="font-size:12.5px;line-height:1.5;padding-bottom:6px">' + INTRO_NEW
                  + '</div><div class="t3" style="font-size:12.5px;line-height:1.5;padding-bottom:6px">Hiding in terminal blocks')
    sec = rep(sec, 'Replaced by a grey mask. Reveal here shows the value on this screen only.', 'Replaced by a grey mask.')
    sec = rep(sec, 'A hidden value is replaced by a label such as [hidden: AWS secret key]. On by default. Switched off per project.', 'On by default. Switched off per project.')
    sec = rep(sec, 'Replaced by a label. On by default. Switched off per project.', 'On by default. Switched off per project.')
    sec = rep(sec, 'Locked on. No Crew object holds a secret: this is a hard rule, so it can’t be switched off, for any project.',
              'Locked on. Crew blocks every recognised format, whatever is set here, so a recognised secret cannot be stored in the ledger or in a Crew object. '
              'It can’t be switched off, for any project.')
    sec = rep(sec, 'orbyn-engine · threads show “Redaction off”; agents read its real values.', 'orbyn-engine. Agents read their real values.')
    if 'Not applied yet to terminal blocks and what agents read.' not in sec:
        sec = rep(sec, GRP_FORMATS, GRP_FORMATS + NOTE % 'Not applied yet to terminal blocks and what agents read. Crew uses every format whatever is set here.')
    if 'Today they apply to the Crew ledger' not in sec and GRP_PATTERNS in sec:
        sec = rep(sec, GRP_PATTERNS, GRP_PATTERNS + NOTE % 'Today they apply to the Crew ledger when you read it, old rows included. They do not apply to terminal blocks or what agents read yet.')
    # patterns table: Type column, never the pattern text
    sec = rep(sec, '<span>Name</span><span>Pattern</span><span>Applies to</span>', '<span>Name</span><span>Type</span><span>Applies to</span>', count=sec.count('<span>Name</span><span>Pattern</span><span>Applies to</span>'))
    sec = rep(sec, '<span class="pd-ex">sk_live_[A-Za-z0-9]{24}</span>', '<span>Regular expression</span>')
    sec = rep(sec, '<span class="pd-ex">*.corp.example.com</span>', '<span>Text</span>')
    # pattern menu: the item is "Remove", under its button
    sec = rep(sec, 'aria-label="Pattern actions" style="right:32px;top:1010px;width:170px"', 'aria-label="Pattern actions" style="right:32px;top:1086px;width:170px"')
    sec = rep(sec, '<use href="#i-trash"/></svg>Remove…<span class="k"></span>', '<use href="#i-trash"/></svg>Remove<span class="k"></span>')
    # the Pattern field hint of PatternDialog.tsx
    if '<div class="pd-fld"><span>Pattern</span>' in sec and 'Describe the shape of the value' not in sec.split('<div class="scrim">')[-1]:
        sec = re.sub(r'(<div class="pd-fld"><span>Pattern</span><div style="display:flex;gap:8px;align-items:center">.*?</div>)', lambda m: m.group(1) + HINT, sec, count=1, flags=re.S)
    return sec


for sid in SECRETS:
    edit('A Secrets page and dialogs' + (' (scripted)' if sid in SCRIPTED else ''), sid, secrets)

MANAGE_DLG_OLD = ('<div class="dlg" role="dialog" aria-label="Redaction by project" style="width:520px"><h4>Redaction by project</h4>'
                  '<p>“What agents read” is on in every project until you turn it off for one. Terminal blocks and Crew objects are not affected.</p>')
MANAGE_DLG_NEW = ('<div class="dlg" role="dialog" aria-label="Projects with redaction off" style="width:520px">'
                  '<h4 style="display:flex;align-items:center;justify-content:space-between">Projects with redaction off'
                  '<span class="icb" role="button" aria-label="Close" title="Close"><svg class="ic" aria-hidden="true"><use href="#i-x"/></svg></span></h4>'
                  '<p>Redaction is on in every project unless it is turned off here. Only the project you pick is affected.</p>')


def manage(sec):
    sec = rep(sec, MANAGE_DLG_OLD, MANAGE_DLG_NEW)
    for name, state in (('orbyn-engineering', 'Redaction on'), ('orbyn-planner', 'Redaction on')):
        sec = rep(sec, '<div class="lab2"><b>%s</b><small>%s</small></div>' % (name, state),
                  '<div class="lab2"><span>%s<span class="t3" style="font-size:12px"> · %s</span></span></div>' % (name, state))
    sec = rep(sec, '<div class="lab2"><b>orbyn-engine</b><small>Redaction off · agents read its real values</small></div>',
              '<div class="lab2"><span>orbyn-engine<span class="t3" style="font-size:12px"> · Redaction off</span></span></div>')
    sec = rep(sec, '<div class="acts"><span class="btn">Done</span></div>', '')
    sec = rep(sec, 'The row behind it shows Manage also when no project is off. Terminal blocks and Crew objects are not affected by anything in this list.',
              'The row behind it shows Manage also when no project is off. Only the project you pick is affected; Crew objects stay locked on whatever this list says. '
              'The dialog has a Close button in its header and no Done.')
    return sec


edit('A Manage dialog', 'redact-manage-projects', manage)
edit('A off-project description', 'redact-off-project', lambda sec: rep(
    sec, 'The default button is Cancel; the project’s threads then show “Redaction off” in the header until it is turned back on.',
    'The default button is Cancel. The Manage list then shows the project as “Redaction off” until it is turned back on; a “Redaction off” label in the thread header is not in the app.'))

# ---------------------------------------------------------------- B hosts
HOST_GRID_OLD = 'grid-template-columns:28px minmax(0,1fr) 150px 150px'
HOST_GRID_NEW = 'grid-template-columns:28px minmax(0,1fr) 150px 200px'
SIGNOUT_OLD = ('<span><span class="ghost sm">Sign out</span><span class="icb" role="button" aria-haspopup="menu" aria-label="More" title="More">'
               '<svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></span>')
SIGNOUT_NEW = SIGNOUT_OLD[:-len('</span>')] + '<span class="st planned" style="margin-left:6px"><i class="sd"></i>Planned</span></span>'
TODAY = ('In the app today a host row shows its name, its accounts and one status pill (Signed in, Not signed in, Not installed or Can’t reach), with Rescan above the list '
         '(SourceControlSection.tsx); ')


def hosts_common(sec):
    return rep(sec, HOST_GRID_OLD, HOST_GRID_NEW, count=sec.count(HOST_GRID_OLD))


def host_menu(sec):
    sec = hosts_common(sec)
    sec = rep(sec, SIGNOUT_OLD, SIGNOUT_NEW)
    sec = rep(sec, '<span><span class="btn sm">Sign in</span></span>', '<span><span class="btn sm">Sign in</span><span class="st planned" style="margin-left:6px"><i class="sd"></i>Planned</span></span>')
    sec = rep(sec, 'aria-label="GitHub" style="right:22px;top:156px;width:210px"', 'aria-label="GitHub" style="right:22px;top:156px;width:250px"')
    sec = rep(sec, '<span class="k"></span></div>', '<span class="st planned" style="margin-left:auto"><i class="sd"></i>Planned</span></div>', count=sec.count('<span class="k"></span></div>'))
    return rep(sec, '<p>The ⋯ on a host opens', '<p>' + TODAY + 'the per-host menu and the Sign out and Sign in buttons are Planned. The ⋯ on a host opens')


def host_off(sec):
    sec = hosts_common(sec)
    sec = rep(sec, SIGNOUT_OLD, SIGNOUT_NEW)
    sec = rep(sec, '<span><span class="ghost sm">Turn on</span></span>', '<span><span class="ghost sm">Turn on</span><span class="st planned" style="margin-left:6px"><i class="sd"></i>Planned</span></span>')
    return rep(sec, '<p>Each host Orbyn found has an on switch.', '<p>' + TODAY + 'the on switch, the Off state, Turn on and Sign out are Planned. Each host Orbyn found has an on switch.')


edit('B host menu Planned', 'host-picker-menu', host_menu)
edit('B host off Planned', 'host-picker-off', host_off)

# ---------------------------------------------------------------- C provider detail
CHECK = '<span class="ghost sm">Check for update</span>'


def version_button(label):
    def fn(sec):
        return rep(sec, '<span class="st ok"><i class="sd"></i>Ready</span></div>', '<span class="ghost sm">%s</span></div>' % label, count=sec.count('<span class="st ok"><i class="sd"></i>Ready</span></div>'))
    return fn


edit('C Version row button', 'install-done', version_button('Check for update'))
edit('C Version row button', 'install-failed', version_button('Update to 0.167.0'))
edit('C failed banner reason', 'install-failed', lambda sec: rep(
    sec, '<div>Couldn’t update Codex. It is still on 0.166.0.</div>',
    '<div>Couldn’t update Codex. It is still on 0.166.0. npm error EACCES: permission denied, mkdir ‘/usr/local/lib/node_modules’</div>'))
edit('C acp title and Version button', 'acp-detail', lambda sec: version_button('Check for update')(rep(sec, '<h3 style="font-size:18px">Goose · from the ACP registry</h3>', '<h3 style="font-size:18px">Goose</h3>')))
edit('C acp description', 'acp-detail', lambda sec: sec if 'ProviderDetail.tsx' in sec else rep(
    sec, 'Goose is an example row from the ACP registry.',
    'Goose is an example row from the ACP registry. The page is the app’s (ProviderDetail.tsx): the engine name as the title, then Version with Check for update; the Login, Location and '
    'Models rows that follow are left out here because this frame is about the missing protocol row.'))

OC_OLD_RE = re.compile(r'<div class="srow"><div class="lab2"><b>Installed</b>.*?<span class="ghost sm">Open Settings › Crew</span></div>', re.S)


def sw(label, on=True):
    return ('<div class="srow"><div class="lab2"><b>%s</b></div><span class="tgl%s" role="switch" aria-checked="%s"></span></div>' % (label, ' on' if on else '', 'true' if on else 'false'))


OC_NEW = ('<div class="srow"><div class="lab2"><b>Version</b><small>1.13.2</small></div><span class="ghost sm">Check for update</span></div>'
          '<div class="srow"><div class="lab2"><b>Login</b><small>Signed in</small></div></div>'
          '<div class="srow"><div class="lab2"><b>Location</b><small><span class="pd-ex">/usr/local/bin/opencode</span></small></div></div>'
          '<div class="grp" style="padding:18px 0 4px">Models</div>'
          + sw('anthropic/claude-sonnet-5-5') + sw('openai/gpt-5.5')
          + '<div style="display:flex;gap:8px;padding:12px 0"><span class="ghost sm"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add custom model</span>'
            '<span class="ghost sm">Refresh models</span></div>'
          '<div class="srow"><div class="lab2"><b>Crew tier mapping</b><small>Crew maps its tiers to OpenCode models in Settings › Crew.</small></div>'
          '<span class="ghost sm">Open Settings › Crew</span><span class="st planned"><i class="sd"></i>Planned</span></div>')


def opencode(sec):
    if 'Installed</b>' not in sec:
        return sec
    if len(OC_OLD_RE.findall(sec)) != 1:
        sys.exit('opencode rows not found once')
    sec = OC_OLD_RE.sub(lambda m: OC_NEW, sec, count=1)
    return rep(sec, 'its version, whether it is signed in, its models, the Limited support label for 1.x and a link to the tier mapping in Settings › Crew. No other row is drawn: a limit window reads Not reported and has no row. The values are samples.',
               'its version with Check for update, its login, its location and its models, each with a switch (ProviderDetail.tsx). The Limited support message is the banner above the rows; '
               'the app has no Limited support label on the detail page and no Crew tier mapping row, so that row, a link to Settings › Crew, is Planned. No other row is drawn: a limit '
               'window reads Not reported and has no row. The values are samples.')


edit('C OpenCode rows', 'provider-opencode', opencode)

# ---------------------------------------------------------------- D provider-states
edit('D nine states', 'provider-states', lambda sec: rep(sec, 'The eight states and what Orbyn promises with each.', 'The nine labels and what Orbyn promises with each.'))

# ---------------------------------------------------------------- E execution profiles (not built) and small button/tone fixes
PROFILES = ['profile-duplicate', 'profile-editor', 'profile-in-use', 'profile-invalid', 'profile-list', 'profile-none']
GRP_PROFILES = '<div class="grp" style="padding:18px 0 4px">Execution profiles</div>'
GRP_TIERS = '<div class="grp" style="padding:18px 0 4px">Tiers, limits and digest</div>'
PILL10 = '<span class="st planned" style="margin-left:10px"><i class="sd"></i>Planned</span>'
PROFILE_NOTE = ('Execution profiles are Planned: Settings › Crew in the app is the list of Crew settings (budget, questions that can wait, review windows, digest, engine tiers; '
                'crew/settings/crew.tsx) and has no profiles, no profile editor and no Default profile. ')


def profiles(sec):
    if PROFILE_NOTE not in sec:
        sec = re.sub(r'(<section id="[^"]+"><h2>[^<]*</h2><p>)', lambda m: m.group(1) + PROFILE_NOTE, sec, count=1)
    sec = rep(sec, GRP_PROFILES, '<div class="grp" style="padding:18px 0 4px">Execution profiles' + PLANNED + '</div>')
    sec = rep(sec, GRP_TIERS, '<div class="grp" style="padding:18px 0 4px">Tiers, limits and digest' + PLANNED + '</div>')
    for title in ('Edit profile · Careful', 'New profile'):
        h3 = '<h3 style="font-size:18px">%s</h3>' % title
        if h3 in sec and h3 + PILL10 not in sec:
            sec = rep(sec, h3, h3 + PILL10)
    return sec


for sid in PROFILES:
    edit('E profiles Planned', sid, profiles)

# a confirm that removes is the danger tone; Check again and Add pattern are secondary buttons (Button default tone)
edit('F Remove confirm is red', 'install-remove', lambda sec: rep(sec, '<span class="ghost">Cancel</span><span class="btn">Remove</span>', '<span class="ghost">Cancel</span><span class="danger">Remove</span>'))
edit('F Check again is secondary', 'install-vendor', lambda sec: rep(sec, '<span class="btn sm">Check again</span>', '<span class="ghost sm">Check again</span>'))
ADD_PATTERN_OLD = '<span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add pattern</span>'
ADD_PATTERN_NEW = '<span class="ghost sm"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add pattern</span>'
for sid in SECRETS:
    if sid != 'redact-settings-narrow':
        edit('F Add pattern is secondary' + (' (scripted)' if sid in SCRIPTED else ''), sid, lambda sec: rep(sec, ADD_PATTERN_OLD, ADD_PATTERN_NEW))

# ---------------------------------------------------------------- G changes scope labels, compare menu, explorer
SC_OLD = 'aria-label="Scope: Changes">Changes'
SC_NEW = 'aria-label="Scope: Branch">Branch'
for sid in ('changes-compare-menu', 'changes-file-menu', 'changes-more-files', 'changes-wide'):
    edit('G scope label is Branch' + (' (scripted)' if sid == 'changes-wide' else ''), sid, lambda sec: rep(sec, SC_OLD, SC_NEW))
edit('G scope label is Working tree', 'explorer-default', lambda sec: rep(sec, 'Scope: Uncommitted">Uncommitted', 'Scope: Working tree">Working tree'))

BR = '<svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>'


def compare_menu(sec):
    sec = rep(sec, 'The pair \u201cmain \u2192 origin/main\u201d is a button: it picks the base and the branch compared with it. It matters for the Changes and Commit scopes; for Uncommitted the pair is shown as context and the menu is disabled.',
              'The pair \u201cmain \u2192 fix/login\u201d is a button: it picks the base; the branch compared with it is the open thread\u2019s branch. It matters for the Branch scope; for the other scopes the pair is shown as context and the menu is disabled (ChangesHeader.tsx).')
    sec = rep(sec, 'aria-label="Compare main to origin/main"><span class="mono">main</span><svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg><span class="mono">origin/main</span>',
              'aria-label="Compare main to fix/login"><span class="mono">main</span><svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg><span class="mono">fix/login</span>')
    old = ('<div class="mi on" role="menuitem" tabindex="0">' + BR + 'origin/main<span class="k"></span></div>'
           '<div class="mi" role="menuitem" tabindex="0">' + BR + 'fix/login<span class="k">this branch</span></div>'
           '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-git"/></svg>Merge base<span class="k"></span></div>')
    new = '<div class="mi on" role="menuitem" tabindex="0">' + BR + 'fix/login<span class="k">this branch</span></div>'
    return rep(sec, old, new)


edit('G compare menu rebuilt from ChangesHeader.tsx', 'changes-compare-menu', compare_menu)

# the narrow Secrets frame is a height-limited column whose rows shrink once the longer copy lands: keep each row its own height
def narrow_rows(sec):
    if '<div class="srow" style="flex-shrink:0">' in sec:
        return sec
    n = sec.count('<div class="srow">')
    assert n > 5, n
    return rep(sec, '<div class="srow">', '<div class="srow" style="flex-shrink:0">', count=n)


edit('G narrow Secrets rows keep their height', 'redact-settings-narrow', narrow_rows)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-44s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) <= 10 else ''))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
