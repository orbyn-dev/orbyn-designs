#!/usr/bin/env python3
"""Engineer Designs: Products Research rulings (follow-ups of #257 and #260), compared with the real app code, read
only (orbyn-engineering web/src/features/settings/providers/{ProviderDetail,ProviderTable,AcpRegistry}.tsx,
crates/orbyn-core/src/agents/provider_list, docs/parity.md I17; orbyn-code DiffPanel.tsx scope menu). Only <section>
frames change (plus one sentence of the header lede). Ids and order are unchanged. Idempotent: an edit that is
already applied is skipped; every edit is data in EDITS, so the byte-identity proof can undo them. From the repo root:
  python3 kit/fix_engineer_followups.py

  1. install-registry, s-x-acp-registry: OpenCode is its own provider, not a registry row. The row is now a plainly
     marked example row, example-agent (Goose and Kimi Code stay).
  2. provider-cursor: draws what the code does. Cursor starts over ACP as `cursor-agent acp` when the program is
     found (known.rs); the row says Not verified; the Cursor SDK runtime is not built and the launch is unobserved
     (parity I17). The detail page shows Version, Login, Location and Models like ProviderDetail; Change account,
     Sign out, the API key override and the read-only sub-agent threads carry a Planned pill.
  3. changes-markdown-rendered: the code's scopes (Changes, Uncommitted, Latest turn, Turn, Commits), no Thread or Branch.
  4. changes-empty, thread-details-empty: the link reads "Changes" (was "Show Branch changes").
  5. Wording sweep: no "end-to-end" (a browser test is named as one); the five "does not pass through" sentences are
     plain statements of what the design does; the header lede no longer says the builder tools are in every sidebar.
  6. explorer-threads-files-pair, explorer-switch-narrow: "Crew (Planned)" reads "Crew (Preview)", like the row.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')

PLANNED = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'

EDITS = []  # (ruling, section id or None for outside the sections, old, new)


def edit(ruling, sid, old, new):
    EDITS.append((ruling, sid, old, new))


# ------------------------------------------------------------------ 1. registry example row
edit(1, 'install-registry',
     '>O</span></span><span><b style="font-weight:400;color:var(--t1)">OpenCode</b><br><small class="t3" style="font-size:12px">Installed · 2.2.5</small>',
     '>E</span></span><span><b style="font-weight:400;color:var(--t1)">example-agent</b><br><small class="t3" style="font-size:12px">Example row · Installed · 1.0.0</small>')
edit(1, 'install-registry',
     'Removal is refused while a thread is running on the engine, with the reason.</p>',
     'Removal is refused while a thread is running on the engine, with the reason. The example-agent row is an example, not a real registry entry.</p>')
edit(1, 's-x-acp-registry',
     '>O</span></span><span><b style="font-weight:500">OpenCode</b><br><span class="t3" style="font-size:12px">SST</span>',
     '>E</span></span><span><b style="font-weight:500">example-agent</b><br><span class="t3" style="font-size:12px">Example row, not a real registry entry</span>')
edit(1, 's-x-acp-registry',
     'Add puts one in Providers as an instance you can edit and sign in to.</p>',
     'Add puts one in Providers as an instance you can edit and sign in to. The example-agent row is an example, not a real registry entry.</p>')

# ------------------------------------------------------------------ 2. provider-cursor
edit(2, 'provider-cursor',
     'Cursor runs as the cursor-agent program. Each instance has its own sign-in; Orbyn shows the engine’s state and its '
     'sign-in command and never holds a password or key. An API key override per instance is Planned. Change account and '
     'Sign out stop that instance’s threads, so they say so first. Not in the beta: this detail page is the target for '
     'later; the engine’s row in the list has no Open button.</p>',
     'Cursor starts over ACP: when Orbyn finds the cursor-agent program on this computer it launches cursor-agent acp. '
     'The Cursor SDK runtime is not built, and a launch, the models and approvals have not been seen on a real install, '
     'so the row says Not verified. This page draws what the detail page of an engine shows: Version, Login (the '
     'engine’s sign-in state), Location and Models. Orbyn stores no password or key. A separate sign-in per instance, '
     'Change account, Sign out and the API key override are ' + PLANNED + ', and so are the read-only sub-agent threads. '
     'No model is listed yet, so the list is empty. Not in the beta: this detail page is the target for later; the '
     'engine’s row in the list has no Open button.</p>')
edit(2, 'provider-cursor',
     '<div class="srow"><div class="lab2"><b>Sign-in</b><small>This instance is signed in as sam@example.com</small></div>'
     '<span class="ghost sm">Change account…</span><span class="ghost sm">Sign out…</span></div>',
     '<div class="srow"><div class="lab2"><b>Login</b><small>Signed in as sam@example.com</small></div></div>'
     '<div class="srow"><div class="lab2"><b>Change account, Sign out</b><small>Per instance. Both stop that instance’s running '
     'threads, so they say so first.</small></div><span class="ghost sm">Change account…</span>'
     '<span class="ghost sm">Sign out…</span><span class="st planned">Planned</span></div>')
edit(2, 'provider-cursor',
     '<div class="srow"><div class="lab2"><b>Starts as</b><small>cursor-agent acp</small></div>'
     '<span class="tin mono" style="width:150px">cursor-agent acp</span></div>',
     '<div class="srow"><div class="lab2"><b>Location</b><small>/usr/local/bin/cursor-agent · Orbyn starts it as '
     'cursor-agent acp</small></div></div>')
edit(2, 'provider-cursor',
     '<div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">Models are listed once Orbyn has seen a '
     'session start. None have yet.</span></div>',
     '<div style="display:flex;gap:8px;padding:4px 0"><span class="ghost sm"><svg class="ic sm" aria-hidden="true">'
     '<use href="#i-plus"/></svg>Add custom model</span><span class="ghost sm"><svg class="ic sm" aria-hidden="true">'
     '<use href="#i-refresh"/></svg>Refresh models</span></div>')
edit(2, 'provider-cursor',
     '<div class="pa-cap" style="padding-top:10px">Not verified, as designed but never seen on a real install: Change account '
     'and Sign out stop this instance’s running threads, and the sub-agent threads it starts are read-only.</div>',
     '<div class="pa-cap" style="padding-top:10px"><span class="st planned">Planned</span> Not built yet: Change account and '
     'Sign out stopping this instance’s running threads, and the sub-agent threads it starts being read-only.</div>')

# ------------------------------------------------------------------ 3. changes-markdown-rendered
edit(3, 'changes-markdown-rendered',
     'Rendered is offered in the Uncommitted and Thread scopes only: Branch reads only the working copy, so Rendered there '
     'could show the wrong content.',
     'Rendered is offered in the Uncommitted scope only: it reads the working copy, so in Changes, Latest turn, Turn and '
     'Commits it could show the wrong content.')
edit(3, 'changes-markdown-rendered',
     'aria-label="Scope: Thread">Thread<', 'aria-label="Scope: Uncommitted">Uncommitted<')

# ------------------------------------------------------------------ 4. empty frames
edit(4, 'changes-empty', 'here “Show Branch changes”.', 'here “Changes”.')
edit(4, 'changes-empty', '<span class="link" role="link" tabindex="0">Show Branch changes</span>',
     '<span class="link" role="link" tabindex="0">Changes</span>')
edit(4, 'thread-details-empty', '<span class="ghost">Show Branch changes</span>', '<span class="ghost">Changes</span>')

# ------------------------------------------------------------------ 5. wording sweep
PASS_OLD = ('What is typed in the terminal, an answer or a password, does not pass through the composer, the Crew ledger '
            'or a notification.')
PASS_NEW = ('In this design the typed text goes to the terminal and is not written to the composer, the thread, the Crew '
            'ledger or a notification; the terminal keeps its own scrollback (5,000 lines, 8 MiB), and Add selection can '
            'copy from it.')
for sid in ('attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-notification',
            'attention-notification-password'):
    edit(5, sid, PASS_OLD, PASS_NEW)

LEDE_OLD = 'the builder tools (Memory, Review gate, Skills, Diagrams, Security audit and Inspect) in every sidebar,'
LEDE_NEW = ('the Skills row in every sidebar, the other builder tools (Memory, Review gate, Diagrams, Security audit and '
            'Inspect) only in their own feature frames,')
edit(5, None, LEDE_OLD, LEDE_NEW)

# "end-to-end" is replaced by what the test is: a browser test (e2e/login.spec.ts)
E2E = [('end-to-end login test', 'browser login test'), ('end-to-end test', 'browser test')]

# ------------------------------------------------------------------ 6. Crew row text
for sid in ('explorer-threads-files-pair', 'explorer-switch-narrow'):
    edit(6, sid, 'Crew ' + PLANNED + ',', 'Crew (Preview),')  # only the first frame has this form
    edit(6, sid, 'Crew (' + PLANNED + ')', 'Crew (Preview)')  # only the second has this one
OPTIONAL = {(6, 'explorer-threads-files-pair', 'Crew (' + PLANNED + ')'), (6, 'explorer-switch-narrow', 'Crew ' + PLANNED + ',')}


def span(src, sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def sections(src):
    return [(m.group(1), m.start(), m.end()) for m in re.finditer(r'<section id="([^"]+)".*?</section>', src, flags=re.S)]


def apply(src):
    """Apply EDITS and the end-to-end sweep; returns the new text and the ids of the sections that changed."""
    changed = set()
    for ruling, sid, old, new in EDITS:
        if sid is None:
            if old in src:
                if src.count(old) != 1:
                    sys.exit('lede: %r found %d times' % (old[:60], src.count(old)))
                src = src.replace(old, new)
            elif new not in src:
                sys.exit('lede: neither the old nor the new sentence is there')
            continue
        a, b = span(src, sid)
        sec = src[a:b]
        if old in sec:
            src = src[:a] + sec.replace(old, new) + src[b:]
            changed.add(sid)
        elif new not in sec and (ruling, sid, old) not in OPTIONAL:
            sys.exit('%s: %r not found' % (sid, old[:70]))
    for sid in [sid for sid, a, b in sections(src) if 'end-to-end' in src[a:b]]:
        a, b = span(src, sid)
        sec = src[a:b]
        for old, new in E2E:
            sec = sec.replace(old, new)
        if 'end-to-end' in sec:
            sys.exit('%s: an end-to-end is left that the sweep does not know' % sid)
        src = src[:a] + sec + src[b:]
        changed.add(sid)
    return src, changed


if __name__ == '__main__':
    src = open(PATH, encoding='utf-8').read()
    new, changed = apply(src)
    if re.search(r'end[- ]to[- ]end', new, flags=re.I):
        sys.exit('end-to-end is still in the file')
    if new != src:
        open(PATH, 'w', encoding='utf-8').write(new)
    print('sections changed this run: %d' % len(changed))
    print(json.dumps(sorted(changed)))
