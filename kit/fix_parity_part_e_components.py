"""Components, Part E: Terminal input editor (terminal-input) and Library rows (library-rows). Idempotent: does nothing once terminal-input exists.
Run from the repo root, after fix_parity_part_e.py."""
import re
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import parity_e_lib as L  # noqa: E402
from parity_e_work import item, grp, libtabs, lib_search, par, where  # noqa: E402

P = 'artifacts/components.html'
E = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="terminal-input"' in s:
    sys.exit(0)
eng = open(E).read()

# icons the pieces use but Components does not define yet
add_sym = ''
for sid in ('i-sparkle', 'i-bolt', 'i-key', 'i-book', 'i-term', 'i-lock', 'i-clock', 'i-list', 'i-minus', 'i-doc', 'i-folder', 'i-check', 'i-x', 'i-search', 'i-plus', 'i-chat', 'i-git', 'i-laptop', 'i-info', 'i-down', 'i-shield'):
    if 'id="%s"' % sid not in s:
        m = re.search(r'<symbol id="%s".*?</symbol>' % sid, eng, re.S)
        add_sym += m.group(0)
if add_sym:
    i = s.index('</defs>') if '</defs>' in s else s.index('</svg>')
    s = s[:i] + add_sym + s[i:]
i = s.index('</style>')
s = s[:i] + L.PE_CSS + '\n.cmp-demo .pe-pop{position:static;box-shadow:0 0 0 1px var(--line2);width:100%}\n.cmp-demo .pe-in{width:100%}\n' + s[i:]

ic = L.ic
rest = L.pe_input(L.in_head('Shell', right='zsh · fix/login'), L.in_body([L.sh('git push origin fix/lo') + L.caret() + '<span class="pe-ghost">gin</span>']),
                  L.in_foot(L.key('↵', 'Run'), L.key('⇧↵', 'New line'), L.key('→', 'Accept suggestion'), L.key('⇥', 'Complete'), L.key('⌃R', 'History')))
eng_in = L.pe_input(L.in_head('Ask engine', right='Claude Code · Sonnet 5.5 · this thread'),
                    L.in_body([('<span>why does the npm test fail on the redirect test?</span>') + L.caret()], glyph='<span class="pe-pg">%s</span>' % ic('i-sparkle'), nl=True),
                    L.in_foot(L.key('↵', 'Send to Claude Code'), L.key('⌘/', 'Switch to Shell'), right='Nothing runs in the shell'))
pop = L.pop(
    '<div class="pe-phead">%s<span>Options for git commit</span><span class="pe-r">Command specs</span></div>' % ic('i-list', 'ic xs'),
    L.opt('i-minus', '--amend', 'Replace the tip commit', False, hit='--'), L.opt('i-minus', '--no-verify', 'Skip the commit hooks', True, hit='--'),
    L.opt('i-minus', '--signoff', 'Add a Signed-off-by line', False, hit='--'),
    '<div class="pe-docs"><code>--no-verify</code> skips the pre-commit and commit-msg hooks.</div>',
    '<div class="pe-pfoot">%s%s%s</div>' % (L.key('⇥', 'Insert'), L.key('↑↓', 'Choose'), L.key('⎋', 'Close')))
sec1 = ('<section id="terminal-input"><h2>Terminal input editor</h2><p>The line at the bottom of the terminal drawer. It is an editor with a cursor and selection, colours the command, flags, strings and variables, and carries the Shell / Ask engine switch that says where ↵ sends the line. '
        'Shell lines are monospace with the prompt; Ask engine lines are a sentence in the interface font with a sparkle, so the two are never mistaken for each other. Lists (history search, completions) open above the line and never change it until a row is chosen. Used by the terminal frames in Engineer Designs.</p>'
        '<div class="stage"><div class="cmp-demo"><div class="app" data-th="light" style="padding:14px;display:flex;flex-direction:column;gap:14px;height:auto;width:560px">'
        + rest + eng_in + pop + '</div></div></div>'
        '<div class="cmp-spec"><b>Head</b><span>30 px: the switch at the left (22 px segments, 8 px radius), context at the right in --t3</span><b>Line</b><span>mono 12 px / 19 px, left padding 14 px; sentence 13 px interface font; grows to 8 lines then scrolls</span>'
        '<b>Colours</b><span>command --c1, flags --c3, strings --c2 (each mixed with --t1 so text passes 4.5:1); suggestion and operators --t3</span><b>Foot</b><span>11.5 px key hints, keys as 18 px chips in --raise; hints change with the state</span>'
        '<b>List</b><span>opens above the line, width 470 px (full width when narrow), rows 28 px, selected row --sel, usage line under the list, 400 ms before a slow list appears</span>'
        '<b>Switch states</b><span>Shell, Ask engine, locked (engine signed out or offline: lock icon, outlined, never selectable)</span><b>Never silent</b><span>a sentence in Shell mode is not run without asking when Ask engine is unavailable</span></div></section>')
lib = (libtabs('Repo', ('7', '3')) + lib_search() + where('repo') + grp('Workflows', '3')
       + item('wf', 'Test one package', 'Runs the tests for one package · 1 parameter', on=True, hov='Run') + item('wf', 'Start dev server', 'Starts the app on a port · 2 parameters')
       + grp('Prompts', '1') + item('pr', 'Review a diff for open redirects', 'Asks the engine to check a change') + grp('Env sets', '1') + item('env', 'staging', '5 variables · 2 are secrets'))
chips = ('<div class="pe-box">%s</div><div class="pe-box" style="margin-top:8px"><span class="pe-vr">STRIPE_KEY</span> <span class="pe-mask" aria-label="Hidden value">••••••••••••••••</span> <span class="t3" style="font-size:11.5px;font-family:var(--sans)">secret · value on this computer</span></div>'
         % ('<span class="pe-c">npm</span> test <span class="pe-op">--</span> ' + par('package') + ' &nbsp; <span class="pe-par bad">{{pkg}}</span>'))
sec2 = ('<section id="library-rows"><h2>Library rows, parameters and secret values</h2><p>The pieces of the Library panel. A row has a kind icon (bolt for a workflow, speech bubble for a prompt, key for an env set), a name, one line of description and, on hover or selection, its main action. Parameters are written <code>{{name}}</code> and drawn as chips; an undeclared one is outlined in red. '
        'A secret value is masked with the same grey mask as terminal blocks and never leaves the computer. Used by the Library frames in Engineer Designs.</p>'
        '<div class="stage"><div class="cmp-demo"><div class="app" data-th="light" style="padding:10px;width:400px;height:auto"><div class="pe-lib" style="padding:6px 8px">' + lib + '</div></div>'
        '<div class="app" data-th="light" style="padding:14px;width:400px;height:auto;display:flex;flex-direction:column;gap:6px">' + chips + '</div></div></div>'
        '<div class="cmp-spec"><b>Row</b><span>2 lines, 8 px padding, 26 px icon tile (8 px radius, --raise), name 12.5 px medium, description 12 px --t3, one line with an ellipsis</span><b>States</b><span>rest, hover or selected (--sel, main action shown), keyboard focus (2 px ring in --t1)</span>'
        '<b>Group header</b><span>11.5 px --t3 with the count; the first group needs no top gap</span><b>Parameter chip</b><span>mono 11.5 px, --raise, 1 px --line outline; invalid: --red outline</span><b>Secret value</b><span>grey mask, never revealed in the list; Reveal here shows it on screen only</span>'
        '<b>Where note</b><span>12 px --t3 under the tabs: the folder in the repo, or “Only on this computer”</span></div></section>')
a = s.index('<section id="changes-diff"')
b = s.index('</section>', a) + 10
s = s[:b] + sec1 + sec2 + s[b:]
m = re.search(r'<a href="#changes-diff">.*?</a>', s)
s = s[:m.end()] + '<a href="#terminal-input">Terminal input editor</a><a href="#library-rows">Library rows and secret values</a>' + s[m.end():]
open(P, 'w').write(s)
print('components sections', s.count('<section id='))
