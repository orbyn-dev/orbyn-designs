#!/usr/bin/env python3
"""Engineer rulings 13 (2026-11-18): Products Research rulings c1, c2, c3, d. Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main):
web/src/features/settings/sections/SourceControlSection.tsx, SourceControlWriting.tsx, settingsSearch.ts, crates/orbyn-core/src/source_control/forge/{mod,status}.rs,
crates/orbyn-core/src/source_control/scm/forges.rs, crates/orbyn-core/src/settings/preferences.rs (auto_pull false by default), web/src/product/ui/states.tsx,
web/src/features/crew/settings/crew.tsx, web/src/features/crew/flow/live/CrewNavRow.tsx.

c1 Settings > Source control (s-source, s-x-source-more, s-x-source-states). The page is, in order: Writing style (How generated commit messages read; a select Repository conventions /
   Conventional Commits / Custom instructions, a 3-row textarea only for Custom, and a switch "Follow change request templates", on by default), Automatically pull (Keep tracked
   branches up to date in the background; off by default), then Hosts with a small Rescan button. One row per forge in the service's list of five (GitHub, GitLab, Azure DevOps, Forgejo,
   Bitbucket): a letter mark, the name and under it the problem text or the signed-in accounts joined with ", ", and one pill: "Can't reach <name>" (amber) when the service has a problem and
   the CLI is not signed in, else Signed in, else Not signed in or Not installed. There are no Sign in, Sign out or Retry buttons: a sign-in happens in the forge's own CLI. s-source had
   other rows (Commit messages, Who writes them, Sign commits, GitHub Manage, Check pull requests in the background) that the code has not: it now draws the code's rows.
   States: Loading is three skeleton rows (the words are read aloud only), Empty is "No Git hosts found" with Rescan, an error is the ErrorState "Couldn't check source control" with Retry,
   offline is the banner and a disabled Rescan. Sign out and Sign in on a row are not built: s-x-source-more keeps them with a Planned pill.
c2 profile-list, profile-none, profile-invalid, profile-in-use: the "Tiers, limits and digest" group (Engine tiers, Limits, Budget, Daily digest as four link rows) is replaced by the flat
   rows of the Crew settings page, in the code's order (crew.tsx): budget, questions that can wait, same-engine review, review windows, review capacity, independent oracle, reviewer
   backtest, daily digest, digest notification, exchanges, posts, engine tiers with its three engine rows, repo rules. The Execution profiles block above stays and stays Planned.
c3 profile-duplicate: a new profile starts with "Use for new threads" off (the app has no profiles to read a default from, and the Default already exists: the new one is not it).
d  explorer-default, explorer-conflict-states, explorer-readonly-locked, explorer-truncated, explorer-non-git, explorer-no-thread: the two rows under Crew (Login redirect fix, Calendar
   feed token) are removed: CrewNavRow draws the Crew row alone. explorer-crew keeps them as a Planned frame.

Idempotent: python3 kit/fix_engineer_rulings_13.py edits artifacts/engineer-designs.html in place; a second run changes nothing. It prints the changed ids; with --ids it merges them into
audit/fix-pr-ids-13.json.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}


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
    if new not in sec:
        sys.exit('neither old nor new text found: %r' % old[:70])
    return sec


def set_desc(sec, text):
    d0 = sec.index('<p>') + 3
    d1 = sec.index('</p>')
    return sec[:d0] + text + sec[d1:]


# ---------------------------------------------------------------- c1 Source control
SC = '’'
DOWN = '<svg class="ic sm"><use href="#i-down"/></svg>'


def sel(text, min_width=None):
    st = ' style="min-width:%dpx;justify-content:space-between"' % min_width if min_width else ''
    return '<span class="sel"%s>%s%s</span>' % (st, text, DOWN)


def tgl(on):
    return '<span class="tgl%s" role="switch" aria-checked="%s"></span>' % (' on' if on else '', 'true' if on else 'false')


def writing_style(mode, templates, inh=None):
    """The code's row: a select, a textarea for Custom only, and the Follow change request templates switch."""
    ctl = ['<span style="display:flex;flex-direction:column;align-items:flex-end;gap:8px">', sel(mode, 190)]
    if mode == 'Custom instructions':
        ctl.append('<span class="tin" style="width:280px;height:64px;align-items:flex-start;padding-top:6px;white-space:normal;line-height:1.4" aria-label="Custom source control writing instructions">'
                   'Subject under 60 characters, imperative mood, no scope prefix.</span>')
    ctl.append('<span style="display:inline-flex;align-items:center;gap:8px;font-size:12.5px;color:var(--t2)">%s Follow change request templates</span>' % tgl(templates))
    ctl.append('</span>')
    row = ('<div class="srow" style="align-items:flex-start"><div class="lab2"><b>Writing style</b><small>How generated commit messages read</small></div>%s</div>' % ''.join(ctl))
    return row


def auto_pull(on):
    return ('<div class="srow"><div class="lab2"><b>Automatically pull</b><small>Keep tracked branches up to date in the background</small></div>%s</div>' % tgl(on))


def hosts_head(disabled=False):
    btn = ('<span class="ghost sm" aria-disabled="true" style="opacity:.5"><svg class="ic sm"><use href="#i-refresh"/></svg>Rescan</span>' if disabled
           else '<span class="ghost sm"><svg class="ic sm"><use href="#i-refresh"/></svg>Rescan</span>')
    return '<div style="display:flex;align-items:center;padding:16px 0 8px"><b style="font-weight:500;flex:1;color:var(--t1)">Hosts</b>%s</div>' % btn


COLS = 'grid-template-columns:28px minmax(0,1fr) 172px'
COLS_ACT = 'grid-template-columns:28px minmax(0,1fr) 172px 150px'
PLANNED = '<span class="st planned" style="margin-left:0" title="Planned: a sign-in happens in the host’s own command line tool today"><i class="sd"></i>Planned</span>'


def host(name, sub, pill, action=None):
    mark = '<span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>' % name[0]
    nm = '<span><b style="font-weight:500">%s</b>%s</span>' % (name, '<br><span class="t3" style="font-size:12px">%s</span>' % sub if sub else '')
    if pill == 'in':
        p = '<span class="pillx"><svg class="ic sm"><use href="#i-check"/></svg>Signed in</span>'
    elif pill == 'out':
        p = '<span class="pillx">Not signed in</span>'
    else:
        p = '<span class="pillx amber">Can%st reach %s</span>' % (SC, name)
    cols = COLS_ACT if action else COLS
    act = ''
    if action:
        act = '<span style="display:inline-flex;align-items:center;gap:6px"><span class="ghost sm">%s</span>%s</span>' % (action, PLANNED)
    return '<div class="tr" style="%s">%s%s<span>%s</span>%s</div>' % (cols, mark, nm, p, act)


NOCLI = 'Install %s and sign in to it to use this.'
BB = 'Bitbucket has no command line tool, and Orbyn holds no forge tokens.'


def hosts(accounts_github, gitlab_in, actions=False):
    rows = [host('GitHub', accounts_github, 'in', 'Sign out' if actions else None)]
    if gitlab_in:
        rows.append(host('GitLab', 'sam-arden', 'in'))
    else:
        rows.append(host('GitLab', '', 'out', 'Sign in' if actions else None))
    rows += [host('Azure DevOps', NOCLI % 'az', 'bad'), host('Forgejo', NOCLI % 'tea', 'bad'), host('Bitbucket', BB, 'bad')]
    return '<div class="tbl">%s</div>' % ''.join(rows)


def pad_swap(sec, new_inner):
    """Replace everything after the scope bar inside the page's .pad (up to the four closing divs of the page)."""
    sb = sec.index('class="scopebar"')
    start = sec.index('</div>', sec.index('This Mac', sb)) + len('</div>')
    stop = sec.index('</div></div></div></div></main>', start)
    if sec[start:stop] == new_inner:
        return sec
    return sec[:start] + new_inner + sec[stop:]


S_DESC = ('Settings › Source control, as the app draws it: Writing style (a select of Repository conventions, Conventional Commits or Custom instructions, with a switch for Follow change '
          'request templates, on by default), Automatically pull (off by default) and Hosts with a small Rescan button. Each host is one row: its mark, its name, the accounts it is signed in as '
          '(or the reason it can’t be used) and one status pill. The bar under the title says which project and which device these settings apply to.')


def s_source(sec):
    inner = writing_style('Repository conventions', True) + auto_pull(False) + hosts_head() + hosts('sam-arden', False)
    sec = pad_swap(sec, inner)
    return set_desc(sec, S_DESC)


edit('c1 s-source: the code’s rows', 's-source', s_source)

M_DESC = ('Writing style with Custom instructions chosen: the textarea (three rows, up to 8,000 characters) appears under the select, and the switch for Follow change request templates stays. '
          'Automatically pull is on here. Hosts lists the five hosts the service knows, one pill each; several accounts on one host are joined with commas. Sign out and Sign in on a row are '
          'Planned: a sign-in happens in the host’s own command line tool today, and the app only reads it. Rescan asks the tools again. The bar under the title says which project and which '
          'device these settings apply to.')


def s_more(sec):
    inner = writing_style('Custom instructions', True) + auto_pull(True) + hosts_head() + hosts('sam-arden, sam-work', False, actions=True)
    sec = pad_swap(sec, inner)
    return set_desc(sec, M_DESC)


edit('c1 s-x-source-more: the code’s rows', 's-x-source-more', s_more)

STATES_DESC = ('Rescan reads the remotes and asks each host’s tool again. While it runs the page shows three grey rows (the words “Checking source control” are read aloud, not drawn); a host the '
               'tool can’t reach says so by name with the reason under it; with no hosts the page says so and offers Rescan; an error says “Couldn’t check source control” with Retry; offline '
               'shows the last scan time and disables Rescan.')

CELL = '<div class="app" style="width:auto;height:240px;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol"><div class="ph" style="padding:14px 20px 4px"><span class="t3" style="font-size:12px">%s</span></div><div class="pad" style="padding:0 20px 14px;gap:0">%s</div></div></main></div>'
SK = '<div class="skel" style="height:38px;border-radius:8px;margin-top:8px"></div>'
HEAD_SM = lambda disabled=False: hosts_head(disabled).replace('padding:16px 0 8px', 'padding:4px 0 4px')


def states_grid(sec):
    cells = [
        CELL % ('Hosts · scanning', HEAD_SM() + '<span role="status" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap">Rescanning your remotes…</span>' + SK * 3),
        CELL % ('Hosts · none found', '<div class="empty" style="align-items:flex-start"><h4>No Git hosts found</h4><p>Add a project with a remote and they appear here.</p>'
                '<span class="ghost sm"><svg class="ic sm"><use href="#i-refresh"/></svg>Rescan</span></div>'),
        CELL % ('Hosts · one can' + SC + 't be reached', HEAD_SM() + '<div class="tbl">' + host('GitLab', NOCLI % 'glab', 'bad') + '</div>'),
        CELL % ('Hosts · couldn' + SC + 't check', '<div class="banner err" role="alert" style="margin:10px 0;align-items:flex-start"><svg class="ic sm" style="margin-top:2px;color:var(--red)"><use href="#i-alert"/></svg>'
                '<div style="flex:1"><b style="font-weight:500;display:block">Couldn' + SC + 't check source control</b><span class="t2">Check that the Orbyn service is running.</span></div>'
                '<span class="ghost sm">Retry</span></div>'),
        CELL % ('Hosts · offline', HEAD_SM(True) + '<div class="banner" role="status" style="margin:6px 0"><svg class="ic sm"><use href="#i-cloudoff"/></svg><div>You' + SC + 're offline. Showing the last scan from 09:12. '
                'Rescan and sign-in are unavailable.</div></div>'),
    ]
    a = sec.index('<div style="display:grid;grid-template-columns:repeat(2,minmax(400px,1fr));gap:14px;width:100%">')
    gstart = a + sec[a:].index('>') + 1
    gend = sec.index('</div></div></section>', gstart)
    new = ''.join(cells)
    if sec[gstart:gend] == new:
        return sec
    return sec[:gstart] + new + sec[gend:]


def s_states(sec):
    sec = states_grid(sec)
    return set_desc(sec, STATES_DESC)


edit('c1 s-x-source-states: the code’s states', 's-x-source-states', s_states)

# ---------------------------------------------------------------- c2 flat Crew settings rows under the profile frames
ROWS = [
    ('Default budget for a new crew', 'Used when you start a crew without setting one. Each engine counts in its own unit, so there is no single percentage.', 'Claude Code 1M tokens · Codex 800k tokens', 0),
    ('Questions that can wait', 'Low-risk questions are batched and wait up to this long before they interrupt you. Irreversible, security, money and data-loss questions interrupt at once, whatever this says.', '10 minutes', 0),
    ('Review on the same engine', 'When no engine but the author' + SC + 's is signed in, Crew asks you first. This lets it go ahead without asking; the review is always labelled “Same engine as author”.', 'Ask me before it runs', 0),
    ('Review windows after a merge', 'How long you have to review what Crew merged under Autopilot. A High change sits at the top of the Review queue and raises an overdue alert when its window passes. Low changes are batched with no deadline and listed in the digest.', 'High 4 hours · Medium 24 hours · Low no deadline', 0),
    ('Review capacity', 'How many High and Medium changes you can have waiting before Crew pauses new Low-priority starts, and whether low-risk batches are sampled. Open Review capacity.', 'Not set', 0),
    ('Independent oracle', 'Who writes the answer key (an engine other than the builder) and whether a mutation gate checks that the key can catch a break. Open Independent oracle.', 'Another engine · gate on', 0),
    ('Reviewer backtest', 'Replay your review lanes and checks on merged pull requests whose outcome is known, to see what each would have caught. Needs a run budget for each engine. Open Reviewer backtest.', 'Budget not set', 0),
    ('Daily digest', 'What merged, what is waiting for your review and what was reverted, sent once a day in your local time.', '17:00', 0),
    ('Digest notification', 'A notification when the digest is ready. There is none on a day when nothing happened; the digest is still there to open.', 'On', 0),
    ('Exchanges before the lead is told', 'How many messages two members may trade before the lead steps in.', '3 · Default', 1),
    ('Posts per member in one run', 'A limit that stops a runaway conversation.', '30 · Default', 1),
    ('Engine tiers', 'The tier each engine fills when Crew routes work: Lead, Builder or Scout. Claude Code and Codex fill the tiers their own models give. For an engine that connects over ACP, you map the tier here. Crew never guesses a tier from a model name; an engine you haven' + SC + 't mapped shows “Builder · not mapped” until you do.', '3 engines', 0),
    ('OpenCode', 'Connects over ACP. Mapped by you.', 'Builder', 2),
    ('Cursor', 'Connects over ACP. Not mapped yet, so it is treated as Builder and marked “not mapped” wherever its tier shows.', 'Builder · not mapped <u>Map it</u>', 2),
    ('Kimi CLI', 'Not installed.', 'Not installed', 3),
    ('Repo rules', 'Each repo' + SC + 's .orbyn/crew.json holds review lanes (add or tighten, never remove), allowed hosts, the repository' + SC + 's own checks and path classes. Orbyn only reads it. Personal defaults are on this page.', 'BTN', 0),
]


def flat_rows():
    out = []
    for title, small, val, kind in ROWS:
        indent = ' style="padding-left:20px"' if kind >= 2 else ''
        if val == 'BTN':
            v = '<span class="ghost sm" style="flex:none">Open in orbyn-engineering</span>'
        else:
            color = ' t3' if kind in (1, 3) else ' t2'
            v = '<span class="%s" style="flex:none;max-width:240px;text-align:right;font-size:12.5px">%s</span>' % (color.strip(), val)
        out.append('<div class="srow"%s><div class="lab2"><b>%s</b><small>%s</small></div>%s</div>' % (indent, title, small, v))
    return ''.join(out)


GRP_OLD_RE = re.compile(r'<div class="grp" style="padding:18px 0 4px">Tiers, limits and digest(?:<span class="st planned"[^>]*><i class="sd"></i>Planned</span>)?</div>'
                        r'<div class="srow"><div class="lab2"><b>Engine tiers</b>.*?<b>Daily digest</b><small>17:00 local time · notification on</small></div>'
                        r'<svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></div>', re.S)

CREW_NOTE = (' Below the profiles the page is the app' + SC + 's Crew settings, flat and in its order: default budget, questions that can wait, same-engine review, review windows, review capacity, '
             'independent oracle, reviewer backtest, daily digest, digest notification, exchanges, posts, engine tiers (with each engine under it) and repo rules.')
OLD_NOTE = CREW_NOTE.replace('and repo rules.', 'and repo rules; there is no “Tiers, limits and digest” group.')


HEIGHTS = {'profile-list': 1664, 'profile-none': 1600, 'profile-invalid': 1724, 'profile-in-use': 1664}


def flat(sec):
    m = GRP_OLD_RE.findall(sec)
    new = flat_rows()
    if m:
        if len(m) != 1:
            sys.exit('expected one tiers group, found %d' % len(m))
        sec = GRP_OLD_RE.sub(lambda _: new, sec)
    elif new not in sec:
        sys.exit('flat rows not found and old group not found')
    # taller page: the 17 rows are about 1,050 px
    sid = re.search(r'<section id="([^"]*)"', sec).group(1)
    sec, n = re.subn(r'<div class="app uni has-side" style="height:\d+px">', '<div class="app uni has-side" style="height:%dpx">' % HEIGHTS[sid], sec, count=1)
    if n != 1:
        sys.exit('page height not found in ' + sid)
    sec = sec.replace('Tiers, limits, budget and the daily digest are on the same page below (drawn in Crew Designs).', 'The rest of the Crew settings are on the same page below (drawn in Crew Designs).')
    sec = sec.replace(OLD_NOTE, CREW_NOTE)
    if CREW_NOTE not in sec:
        d1 = sec.index('</p>')
        sec = sec[:d1] + CREW_NOTE + sec[d1:]
    return sec


for sid in ('profile-list', 'profile-none', 'profile-invalid', 'profile-in-use'):
    edit('c2 flat Crew settings rows, no Tiers, limits and digest group', sid, flat)

# ---------------------------------------------------------------- c3 profile-duplicate
DUP_OLD = '<div class="srow"><div class="lab2"><b>Use for new threads</b><small>This is the Default profile.</small></div><span class="tgl on" role="switch" aria-checked="true"></span></div>'
DUP_NEW = '<div class="srow"><div class="lab2"><b>Use for new threads</b><small>New threads keep using Careful, the Default profile.</small></div><span class="tgl" role="switch" aria-checked="false"></span></div>'
DUP_NOTE = (' A new profile starts with Use for new threads off: the Default profile already exists and stays the Default until a person turns this on. The app has no profiles yet, so there is no code default to read.')


def dup(sec):
    sec = rep(sec, DUP_OLD, DUP_NEW)
    if DUP_NOTE not in sec:
        d1 = sec.index('</p>')
        sec = sec[:d1] + DUP_NOTE + sec[d1:]
    return sec


edit('c3 profile-duplicate: Use for new threads off', 'profile-duplicate', dup)

# ---------------------------------------------------------------- d Crew sub-rows in the explorer frames
SUB = ('Crew<span class="n">Preview</span></div><div class="nav sub"><span class="nm">Login redirect fix</span><span class="n"><span class="dot amber"></span></span></div>'
       '<div class="nav sub"><span class="nm">Calendar feed token</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>')


SUBS_REMOVED = []


def subrows(sec):
    n = sec.count(SUB)
    if n == 0:
        if 'Crew<span class="n">Preview</span></div><div class="nav sub"><span class="nm">Login redirect fix</span>' in sec:
            sys.exit('unexpected crew sub-rows')
        return sec
    SUBS_REMOVED.append(n)
    return sec.replace(SUB, 'Crew<span class="n">Preview</span></div>')


for sid in ('explorer-default', 'explorer-conflict-states', 'explorer-readonly-locked', 'explorer-truncated', 'explorer-non-git', 'explorer-no-thread'):
    edit('d explorer: no Crew sub-rows', sid, subrows)

if SUBS_REMOVED and sum(SUBS_REMOVED) != 7:
    sys.exit('expected 7 sub-row pairs in 6 frames, removed %r' % SUBS_REMOVED)
if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-60s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) <= 8 else ''))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))

def merge_ids(page, ids):
    """Merge changed frame ids into audit/fix-pr-ids-13.json here and in the parallel Crew batch's worktree (same file, merged, never overwritten)."""
    for base in (ROOT, os.path.join(os.path.dirname(ROOT), 'pass-13-crew-5')):
        if not os.path.isdir(base):
            continue
        d = os.path.join(base, 'audit')
        os.makedirs(d, exist_ok=True)
        f = os.path.join(d, 'fix-pr-ids-13.json')
        data = json.load(open(f)) if os.path.exists(f) else {}
        cur = data.get(page, [])
        for i in ids:
            if i not in cur:
                cur.append(i)
        data[page] = cur
        json.dump(data, open(f, 'w'), indent=1)


if '--ids' in sys.argv:
    merge_ids('engineer-designs', ['s-source', 's-x-source-more', 's-x-source-states', 'profile-list', 'profile-none', 'profile-invalid', 'profile-in-use',
                                   'profile-duplicate', 'explorer-default', 'explorer-conflict-states', 'explorer-readonly-locked', 'explorer-truncated',
                                   'explorer-non-git', 'explorer-no-thread'])
