#!/usr/bin/env python3
"""Final visual pass 3, group workflow-* (Library) + t-skills count + t-memory-detail claim.

Idempotent: every edit checks for its new text before replacing the old text, and fails loudly
if neither the old nor the new text is found. Touches only the named sections and one CSS rule.
Run from the repository root:  python3 kit/fix_final_pass_3_workflow.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')

src = open(PATH, encoding='utf-8').read()


def span(sid):
    a = src.index('<section id="%s"' % sid)
    b = src.index('</section>', a) + len('</section>')
    return a, b


def edit(sid, old, new, count=1, done=None):
    """Replace `old` with `new` inside section sid (idempotent; `done` is a marker only the new text has)."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if done and done in sec:
        return
    if new in sec and old not in sec:
        return
    if old not in sec:
        sys.exit('MISSING in %s: %r' % (sid, old[:80]))
    if sec.count(old) != count:
        sys.exit('COUNT %d != %d in %s: %r' % (sec.count(old), count, sid, old[:80]))
    src = src[:a] + sec.replace(old, new) + src[b:]


# ---- D1 workflow-empty-personal: no exclusivity claim ("Only you see them")
edit('workflow-empty-personal',
     'Only you see them, and they stay on this computer.',
     'They are not in the repo and stay on this computer.')

# ---- D2 the beta has no interactive shell: the run target is named by what it is, not "zsh"
edit('workflow-run', 'zsh · this thread’s terminal', 'This thread’s terminal')
edit('workflow-run-error', 'zsh · this thread’s terminal', 'This thread’s terminal')
edit('workflow-env-apply', 'zsh · fix/login', 'This thread’s terminal')

# ---- D4 the staging env set has 3 secrets (STRIPE_KEY, DATABASE_URL, DEPLOY_TOKEN)
edit('workflow-repo', '5 variables · 2 are secrets', '5 variables · 3 are secrets')
edit('workflow-narrow', '5 variables · 2 secrets', '5 variables · 3 secrets')

# ---- D5 API_URL value fits its column (it started 10 px left of the other values)
edit('workflow-env', 'https://staging.example.test', 'https://stg.example.test')
edit('workflow-env-apply', 'https://staging.example.test', 'https://stg.example.test')

# ---- D7 same label as workflow-env for the device-only secrets
edit('workflow-env-apply', 'Secret · value on this computer', 'Secret (this device only)', count=2)

# ---- D9 the note lists all three secrets by name (it named only STRIPE_KEY)
for _sid in ('workflow-env', 'workflow-env-apply'):
    edit(_sid,
         'lists <code>STRIPE_KEY</code> by name; each person adds the value once on their computer.',
         'lists the secrets by name only (<code>STRIPE_KEY</code>, <code>DATABASE_URL</code>, <code>DEPLOY_TOKEN</code>); '
         'each person adds the values once on their computer.')

# ---- D6 applying an env set to a shell you type in comes after the beta
edit('workflow-env-apply',
     'so a command never runs with a variable that is silently empty.</p>',
     'so a command never runs with a variable that is silently empty. '
     'In the beta an env set is applied when a workflow runs (its Environment field); applying one to a shell '
     'you type in comes after the beta, with the interactive terminal.</p>',
     done='applying one to a shell you type in comes after the beta')
edit('workflow-env',
     'Reveal here shows the values on this screen only',
     'Apply to a terminal… is for a shell you type in and comes after the beta; in the beta an env set is applied when a '
     'workflow runs (its Environment field). Reveal here shows the values on this screen only',
     done='is for a shell you type in and comes after the beta')

# ---- D8 Insert into the terminal line needs the interactive terminal (after the beta)
edit('workflow-insert',
     '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>'
     'Insert into the terminal line<span class="k"></span></div>',
     '')
edit('workflow-insert',
     'Into the composer it lands as text the person can send to the engine.',
     'Into the composer it lands as text the person can send to the engine. '
     'Insert into the terminal line (it lands in the input line and waits for ↵) needs the interactive terminal and '
     'comes after the beta; the menu has only the composer and Copy in the beta.',
     done='the menu has only the composer and Copy in the beta')
edit('workflow-insert',
     'It never runs anything: into the terminal it lands in the input line and waits for ↵. ',
     'It never runs anything. ')

# ---- D3 workflow-run-result: an app-run block, as the redrawn block-* frames (#220)
a, b = span('workflow-run-result')
sec = src[a:b]
if '<span>Test one package</span>' not in sec:
    old_tab = ('<span class="ptab on"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span>zsh</span>'
               '<span class="icb" style="width:18px;height:18px" role="button" aria-label="Close zsh">')
    new_tab = ('<span class="ptab on"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>'
               '<span>Test one package</span>'
               '<span class="icb" style="width:18px;height:18px" role="button" aria-label="Close Test one package">')
    if old_tab not in sec:
        sys.exit('MISSING run-result tab')
    sec = sec.replace(old_tab, new_tab)
    # drop the typed `git status` block (a command typed in a shell: after the beta)
    k0 = sec.index('<div class="pd-blk" role="group" aria-label="Command git status">')
    k1 = sec.index('<div class="pd-blk" role="group" aria-label="Command npm test -- auth">')
    sec = sec[:k0] + sec[k1:]
    # drop the prompt line (no interactive shell in the beta)
    p0 = sec.index('<div class="pd-prompt">')
    p1 = sec.index('</div>', p0) + len('</div>')
    sec = sec[:p0] + sec[p1:]
    sec = sec.replace('<div class="drawer" style="height:470px;position:relative">',
                      '<div class="drawer" style="height:330px;position:relative">')
    src = src[:a] + sec + src[b:]
edit('workflow-run-result',
     'A workflow run is an ordinary terminal block: command, exit code and time, the output, and Run again.',
     'A workflow run is an ordinary terminal block: command, exit code and time, the output, and Run again. '
     'The terminal tab is named after the item that ran it; in the beta a block is a command Orbyn runs, '
     'so there is no prompt line (typed commands come after the beta).',
     done='so there is no prompt line (typed commands come after the beta)')

# the shared block header: 8 px between the exit/time and the block border (as in the redrawn block-* frames)
css_anchor = '.pd-bf .t3{font-size:12px}\n'
css_new = '#workflow-run-result .pd-bh .pd-meta:last-child{margin-right:8px}\n'
if css_new not in src:
    if src.count(css_anchor) != 1:
        sys.exit('CSS anchor not unique')
    src = src.replace(css_anchor, css_anchor + css_new)

# ---- t-skills: the sidebar says 39 skills in every frame, so the page says 37 built in + 2 from this project
edit('t-skills', 'The 39 built-in skills and this project’s own', 'The 37 built-in skills and this project’s own')
edit('t-skills', '39 built in · 2 from this project', '37 built in · 2 from this project')

# ---- t-memory-detail: no "the server can't read it" and no replacement line (not backed by code)
edit('t-memory-detail',
     'The lesson, why it exists, which agents found it, and proof the server can’t read it.',
     'The lesson, why it exists and which agents found it.')
edit('t-memory-detail',
     '<div class="kv"><span>Sync</span><b>Encrypted · 2 machines</b></div>\n'
     '<div class="banner" style="margin-top:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>'
     'The server stores this encrypted and can’t read it.</div>',
     '')

open(PATH, 'w', encoding='utf-8').write(src)
print('ok')
