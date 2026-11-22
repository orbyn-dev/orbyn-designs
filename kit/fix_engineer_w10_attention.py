#!/usr/bin/env python3
"""Engineer page: the attention-* frames (W10, CLI-agent attention) redrawn from the merged code (app PR #1019, commit c0a720181).

Read against the app (read only): docs/cli-agent-attention.md, docs/crew.md (W10 row), docs/parity.md (G19), web/mock/attention.ts,
web/src/features/panels/terminal/attention/{contract,text,store,TerminalAttention,useAttention,AttentionPreview,previews}.ts(x),
web/src/styles/terminalAttention.css, web/src/features/thread/ThreadView.tsx (TerminalAttention sits in the composer stack, above the composer),
web/src/product/ui/Toasts.tsx, web/src/app/TitleBar.tsx, web/src/product/runs/stateLabels.ts.

What the code says:
- The web side is built hidden. The service does not detect a waiting terminal, so the production build has no client and draws nothing. Frames are Planned,
  the way the Device frames are (the UI is built, the service is not): captions say "built, hidden" or "not built".
- The item is one `section.ta` in the composer stack above the composer (not in the transcript): a "Needs you" tag, a title ("<Engine> in the terminal “<title>” is
  waiting for an answer." or "<Engine> asked for a password in the terminal “<title>”."), a box (engine name, then the last lines as text in a `pre`, up to 6; the last
  line is marked with "> " and bold), a why line ("It stopped printing N s ago, and its last line reads like a question." or the password sentence), and Open terminal,
  Dismiss and "Told you at HH:MM". A secret has the same buttons (Open terminal, Dismiss); the doc says "Open alone" and the code draws Dismiss too.
- More than one waiting terminal: one item, "N terminals are waiting for you.", one row each (“title” · Engine, its last line, Open), and one why line.
- A cleared item becomes one quiet line: "Answered in the terminal “t” · HH:MM" (input), "<Engine> in the terminal “t” continued · HH:MM" (output),
  "The terminal “t” closed · HH:MM". What was typed is never known, so "You answered y" cannot be drawn. A dismissed item draws nothing.
- Narrow: the item is a container; at 420 px or less the engine name and every line but the question go, "Told you at" goes, and the buttons stay on one row.
- Not built: Answer here, Yes and No, the answer field, the terminal tab dot and silence strip, the header and sidebar marks (the thread's header and row follow its run,
  and a terminal is not a run), the two Settings rows, a Crew inbox kind.
- Toast (In-app notifications): "<Engine> needs you in “t” · <thread>" with an Open action, only when another thread is on screen, once per terminal per 30 s;
  the same text for a secret (it never carries the prompt). System notification (Thread notifications): title is the thread's title, body
  "<Engine> in “t” · <thread>: <last line>" or, for a secret, "<Engine> is waiting for a password in “t”"; only when the window is in the background and the permission is
  already granted; clicking focuses the window and brings the terminal forward; it has no Open or Dismiss buttons.

Idempotent: does nothing when attention-hostile exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; bytes outside the changed
sections, their TOC labels and the screen count are identical."""
import html
import re
import sys

HERE = __import__('os').path.dirname(__import__('os').path.abspath(__file__))
PATH = __import__('os').path.join(__import__('os').path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

OLD = ['attention-thread', 'attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-cleared', 'attention-badge', 'attention-many', 'attention-toast',
       'attention-notification', 'attention-notification-password', 'attention-narrow', 'attention-settings']
NEW = ['attention-hostile', 'attention-cleared-more', 'attention-many-narrow', 'attention-toast-password']
assert len(OLD) == 12 and len(NEW) == 4

if 'id="attention-hostile"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def balanced_div(t, start):
    assert t.startswith('<div', start), t[start:start + 40]
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def cut_div(t, marker):
    """Remove the balanced div that starts with `marker`; return (text without it, the div)."""
    assert t.count(marker) == 1, (marker, t.count(marker))
    a = t.index(marker)
    b = balanced_div(t, a)
    return t[:a] + t[b:], t[a:b]


def app_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">') + len('<div class="stage">')
    b = balanced_div(s, a)
    assert s[b:] == '</div></section>', sid
    return s[a:b]


n_before = len(re.findall(r'<section id=', src))
E = html.escape

# ---------------------------------------------------------------- the item, as the code draws it
CSS = '''<style id="attn-w10-css">
.ta-stack{margin:0 28px 8px;max-width:660px;display:flex;flex-direction:column;gap:6px;flex:none;min-width:0}
.ta-stack .pe-ask{gap:6px;padding:10px 12px;border-radius:12px}
.ta-stack .pe-ask .pe-lab{font-size:11px;font-weight:600}
.ta-stack .pe-ask .pe-q3.ta-t{font-weight:600}
.ta-box{border-radius:10px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);overflow:hidden;min-width:0}
.ta-eng{padding:4px 10px;font-size:11px;color:var(--t3);border-bottom:1px solid var(--line)}
.ta-lines{margin:0;padding:6px 10px;font:12px/1.5 var(--mono);color:var(--t2);white-space:pre-wrap;overflow-wrap:anywhere;max-height:9em;overflow:hidden}
.ta-lines .ta-ln{display:block}
.ta-lines .ta-q{color:var(--t1);font-weight:600}
.ta-row-n{font-weight:600}
.ta-clr{margin:0;padding:2px 4px;font-size:12px;color:var(--t3)}
.ta-stack .pe-qrow .pe-tx small{font:12px var(--ui,inherit);color:var(--t3)}
.ta-stack .pe-qrow .pe-tx>span{font-weight:600}
.ta-narrow .ta-eng,.ta-narrow .ta-ln:not(.ta-q){display:none}
.ta-narrow .pe-ask .pe-acts{flex-wrap:nowrap}
.ta-narrow .pe-ask .pe-acts .pe-r{display:none}
</style>'''

QUESTION = 'Overwrite auth/redirect.ts with the new version? (y/N)'
CONTEXT = 'Updating auth/redirect.ts.'


def box(engine, lines):
    ls = ''.join('<span class="ta-ln%s">%s%s</span>' % (' ta-q' if i == len(lines) - 1 else '', '&gt; ' if i == len(lines) - 1 else '', E(x, quote=False)) for i, x in enumerate(lines))
    return '<div class="ta-box"><div class="ta-eng">%s</div><pre class="ta-lines" aria-label="Last lines in the terminal">%s</pre></div>' % (E(engine), ls)


def item(title, lines, why, acts, engine='Claude Code', label='Needs you'):
    return ('<div class="pe-ask" role="group" aria-label="Terminal agents waiting for you"><span class="pe-lab">%s</span><span class="pe-q3 ta-t">%s</span>%s%s<div class="pe-acts">%s</div></div>'
            % (label, title, box(engine, lines), '<div class="pe-why">%s</div>' % why if why else '', acts))


WHY = 'It stopped printing 38 s ago, and its last line reads like a question.'
WHY_SECRET = 'Orbyn does not take passwords, tokens or keys here. Type it in the terminal, where it stays hidden.'
ACTS = '<span class="btn">Open terminal</span><span class="ghost">Dismiss</span><span class="pe-r">Told you at 14:12</span>'
ACTS_NARROW = '<span class="btn">Open terminal</span><span class="ghost">Dismiss</span>'
T_Q = 'Claude Code in the terminal “dev” is waiting for an answer.'
T_Q_NARROW = 'Claude Code in the terminal “dev” is waiting for an answer.'
T_SECRET = 'Claude Code asked for a password in the terminal “dev”.'


def many_item(rows, why='Each terminal is answered on its own. Orbyn does not answer several at once.'):
    rs = ''.join('<div class="pe-qrow"><div class="pe-tx"><span>%s</span><small>%s</small></div><div class="pe-acts"><span class="ghost sm" role="button" aria-label="Open terminal %s">Open</span></div></div>'
                 % (E(n, quote=False), E(q, quote=False), E(t, quote=False)) for n, q, t in rows)
    return ('<div class="pe-ask" role="group" aria-label="Terminal agents waiting for you"><span class="pe-lab">Needs you</span><span class="pe-q3 ta-t">%d terminals are waiting for you.</span><div>%s</div>'
            '<div class="pe-why">%s</div></div>' % (len(rows), rs, why))


def clr(text):
    return '<p class="ta-clr" role="status">%s</p>' % text


def stack(inner, narrow=False):
    return '<div class="ta-stack%s" aria-label="Terminal agents waiting for you">%s</div>' % (' ta-narrow' if narrow else '', inner)


# ---------------------------------------------------------------- the pages: old pieces, minus what the code does not draw
OLD_THREAD = app_of('attention-thread')
OLD_NARROW = app_of('attention-narrow')
OLD_TOAST = app_of('attention-toast')
COMPOSER_MARKER = '<div class="ecomp">'
_, COMPOSER = cut_div(OLD_NARROW, COMPOSER_MARKER)   # a composer with no run behind it
assert 'aria-label="Stop"' not in COMPOSER


def drop_marks(app):
    """The header status, the terminal dot and the sidebar marks follow a run; a terminal is not a run, so none is drawn for it."""
    app = once(app, '<span class="status"><span class="pe-dot"></span>Waiting for you</span>', '') if '<span class="status"><span class="pe-dot"></span>Waiting for you</span>' in app else app
    app, n = re.subn(r'<span class="icb" role="button" aria-label="Terminal" title="Terminal: waiting for you" style="position:relative">(<svg.*?</svg>)<i class="pe-badge"></i></span>',
                     r'<span class="icb" role="button" aria-label="Terminal">\1</span>', app, flags=re.S)
    assert n in (0, 1)
    assert '<i class="pe-badge"></i>' not in app
    return app


def thread_page(item_html, stack_narrow=False):
    app = drop_marks(OLD_THREAD)
    app, _block = cut_div(app, '<div class="pe-ask"')
    app = once(app, '<span class="n amber">2</span>', '<span class="n amber">1</span>')
    app = once(app, '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span></div>',
               '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">2m</span></div>')
    app, _old = cut_div(app, COMPOSER_MARKER)
    # `.ecol` now ends right before the panel: the stack and the composer go back at its end, the stack above the composer as in ThreadView
    marker = '</div><aside class="panel">'
    assert app.count(marker) == 1
    return app.replace(marker, stack(item_html, stack_narrow) + COMPOSER + marker)


def narrow_page(item_html):
    app = drop_marks(OLD_NARROW)
    app, _block = cut_div(app, '<div class="pe-ask"')
    app, _old = cut_div(app, COMPOSER_MARKER)
    app = once(app, 'width:640px;height:860px', 'width:460px;height:720px')
    marker = '</div></main>'
    assert app.count(marker) == 1
    return app.replace(marker, stack(item_html, True) + COMPOSER + marker)


# ---------------------------------------------------------------- captions
P_BUILT = 'Planned (W10): built, hidden. The web side exists and is tested against a mock (dev-only page #/preview/attention); the service does not detect a waiting terminal yet, so the real app draws nothing today. '
P_NOT = 'Planned (W10): not built. '
IN_DESIGN = ('In this design the typed text goes to the terminal and is not written to the composer, the thread, the Crew ledger or a notification; the terminal keeps its own scrollback '
             '(5,000 lines, 8 MiB), and Add selection can copy from it. ')
SAMPLE = 'Sample data.'
CAPS = {}
CAPS['attention-thread'] = (
    'Terminal agent: a Needs you item in the thread',
    P_BUILT + 'When an engine running in a terminal (an engine console) stops and its last line reads like a question or a choice, the thread that owns the terminal gets a Needs you item above the composer. '
    'It names the engine and the terminal, shows the terminal’s last lines (at most 6) with the question line marked, and says how long it has been silent. '
    'Open terminal goes to the thread and brings that terminal forward; it writes nothing to it. Dismiss hides the item on this window and changes nothing on the service. '
    '“Told you at” is when this window heard. The terminal’s text is drawn as plain text, never as markup or a link (attention-hostile). In the built item nothing else marks it yet: the terminal tab dot and the thread’s sidebar row are Planned (attention-badge), and the thread header stays about runs only, because a terminal is not a run. Answer here, Yes and No are Planned (attention-answer, attention-answer-yesno). ' + SAMPLE)
CAPS['attention-answer'] = (
    'Terminal agent: answer without opening the terminal',
    P_NOT + 'Answer here is not built: it would write to the terminal’s own connection, which is a Person-class action, so it stays Planned until the field and its rule are built and reviewed. '
    'When the question is not yes/no, Answer here would open a one-line field under the terminal’s last lines. What is typed goes to the terminal exactly as typed, followed by Enter; the terminal tab shows it as the person’s input. '
    'It is not sent to the engine as a chat message, and it is not kept in the thread. ' + IN_DESIGN +
    'A yes/no question would offer Yes and No instead (attention-answer-yesno); a prompt for a secret offers Open terminal alone (attention-password). The item above the field is the built one (attention-thread). ' + SAMPLE)
CAPS['attention-answer-yesno'] = (
    'Terminal agent: a yes/no question',
    P_NOT + 'Yes and No are not built (the built item has Open terminal and Dismiss only, attention-thread). When the prompt looks like a yes/no question ([y/N] and similar) the item would offer Yes and No as buttons. '
    'Choosing one would send that letter to the terminal followed by Enter, exactly as if it were typed there. It is not a message to the engine and the thread does not keep it. ' + IN_DESIGN +
    'Any other question would get a text field (attention-answer); a password prompt gets neither (attention-password). ' + SAMPLE)
CAPS['attention-password'] = (
    'Terminal agent: a prompt for a secret',
    P_BUILT + 'When the terminal is asking for something it hides as it is typed (a password, a passphrase, a token), the title says the engine asked for a password and the box shows only the prompt’s label, never anything typed. '
    'The item has Open terminal and Dismiss (Dismiss only hides the item on this device): no Answer here, Yes or No, and no answer field. Orbyn takes no password, token or key. The toast and the system notification say the engine is waiting for a password and never carry the prompt or its label (attention-toast-password, attention-notification-password). '
    'The service tells such a prompt apart by the terminal’s no-echo mode, not from the words. ' + SAMPLE)
CAPS['attention-hostile'] = (
    'Terminal agent: text that looks like markup',
    P_BUILT + 'A program can print markup, escape sequences or a fake prompt. The item strips escape and control characters, cuts every line again, and draws the lines and the terminal’s title as plain text in a pre: '
    'the tag below is shown as typed, the link sequence leaves only its words, and the colour codes are gone. Nothing here is a link or a button, and Open terminal only moves focus: a fake prompt cannot make Orbyn type. '
    'Sample data: the terminal is named &lt;b&gt;dev&lt;/b&gt; and its lines are examples.')
CAPS['attention-cleared'] = (
    'Terminal agent: answered',
    P_BUILT + 'When the person types in the terminal, the service sends a clear and the item collapses to one quiet line: “Answered in the terminal”, with the time. Orbyn sees that something was typed, not what, so the line never says what the answer was. '
    'The line stays in the thread until the window is reloaded. ' + SAMPLE)
CAPS['attention-cleared-more'] = (
    'Terminal agent: one still waiting, two moved on',
    P_BUILT + 'A thread keeps the lines of terminals that moved on under the item of the one that still waits. A terminal that printed again says “continued”; a terminal that ended or was closed says “closed”; one answered in the terminal says “Answered in the terminal” (attention-cleared). '
    'Open terminal belongs to the terminal that waits. ' + SAMPLE)
CAPS['attention-badge'] = (
    'Terminal agent: the terminal tab',
    P_NOT + 'In the drawer, the terminal that is waiting would have a dot on its tab, and a strip under the tabs would say the engine has been silent for how long and offer Answer here. '
    'The engine’s own screen stays as it is (an engine console is a full-screen program, so it is not split into blocks). The dot would clear when the terminal prints again or the person types in it. '
    'Two surfaces would show attention, both from the same event: this dot and the amber dot on the thread’s row in the sidebar. Neither is in the header, which keeps showing run status only (a terminal is not a run). '
    'The dot goes when the event clears (the person typed, the terminal printed, or it closed) or the item is dismissed. ' + SAMPLE)
CAPS['attention-many'] = (
    'Terminal agents: several are waiting',
    P_BUILT + 'When more than one terminal in the thread is waiting, one item lists them, each row with the terminal’s name, the engine, its last line and its own Open. A prompt for a secret shows its label and Open. '
    'There is no answer-all and no Answer button: each terminal is answered in its own terminal. The count follows the terminals and a row leaves when its terminal moves on. ' + SAMPLE)
CAPS['attention-many-narrow'] = (
    'Terminal agents: several are waiting, narrow window',
    P_BUILT + 'The same item at 460 px. Each row keeps its name and engine, its last line is cut with an ellipsis and Open stays on the row. ' + SAMPLE)
CAPS['attention-toast'] = (
    'Terminal agent waiting: in-app toast',
    P_BUILT + 'While the app is open and the person is in another thread, a toast says which engine needs them, in which terminal and which thread, with an Open action that goes to that thread and brings the terminal forward. '
    'It follows In-app notifications, appears once per terminal in 30 seconds, and is not shown for the thread that is open (its item is already on screen). A password prompt gets a different toast (attention-toast-password). ' + SAMPLE)
CAPS['attention-toast-password'] = (
    'Terminal agent waiting for a password: in-app toast',
    P_NOT + 'For a password, passphrase or token prompt the toast says only that the engine is waiting for a password, with the thread, and an Open action. It never carries the prompt, its label or the terminal’s name, because a prompt can echo program output. '
    'The code differs today (its toast text is the same for every kind), and Eng 1 will change it, so this wording is Planned; the question and yes/no toast stays as drawn in attention-toast. ' + SAMPLE)
CAPS['attention-notification'] = (
    'Terminal agent: system notification',
    P_BUILT + 'When Orbyn is in the background the same event is a system notification. Its title is the thread’s title; its body names the engine, the terminal and the thread, then the question’s last line. '
    'It is raised only when Thread notifications is on and the permission is already granted: Orbyn asks for none. Clicking it brings the window forward and goes to the thread with the terminal in front; the notification has no Open or Dismiss button of its own. '
    + IN_DESIGN + 'The card is drawn here in our style to show the copy; the real one is the system’s. ' + SAMPLE)
CAPS['attention-notification-password'] = (
    'Terminal agent: system notification for a prompt for a secret',
    P_NOT + 'For a password, passphrase or token prompt the body says only that the engine is waiting for a password: no prompt text, no prompt label, no terminal name and no answer, because a prompt can echo program output. The title is still the thread’s title. '
    'The code differs today (it names the terminal), and Eng 1 will change it, so this wording is Planned. Clicking the notification goes to the thread, where the item has Open terminal and Dismiss. ' + IN_DESIGN + 'The card is drawn here in our style to show the copy; the real one is the system’s. ' + SAMPLE)
CAPS['attention-narrow'] = (
    'Terminal agent: narrow window',
    P_BUILT + 'When the item is 420 px wide or less (a window of about 460 px, drawn here), the box keeps only the question line, the engine name and “Told you at” are left out, and Open terminal and Dismiss stay on one row. '
    'Everything else is the same. ' + SAMPLE)
CAPS['attention-settings'] = (
    'Settings · General: terminal agents waiting',
    P_NOT + 'Two rows under the notification settings. The first would turn the feature on or off; it is on by default because it adds a Needs you item and a notification that already follow Thread notifications and In-app notifications. '
    'The second is the quiet time before a silent terminal counts as waiting: a setting from 10 to 120 seconds, labelled Proposed at 20 seconds until it is measured. The engine’s last line must also read like a question or a choice, so a long-running build that is quiet is not reported as waiting. '
    'Neither row is in the app yet (the detection and its settings belong to the service); Open at launch and Send anonymous crash reports are Planned too, and the other rows are in the app.')


def section(sid, app):
    title, cap = CAPS[sid]
    return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p><div class="stage">%s</div></section>' % (sid, title, cap, app)


# ---------------------------------------------------------------- the frames
new_html = {}
LINES = [CONTEXT, QUESTION]
new_html['attention-thread'] = section('attention-thread', thread_page(item(T_Q, LINES, WHY, ACTS)))
new_html['attention-thread'] = new_html['attention-thread'].replace('<div class="stage">', CSS + '<div class="stage">', 1)

FIELD = ('<div class="pe-fld"><span>Type what you would type in the terminal</span><span class="pe-tin" style="background:var(--main)">npm run test:e2e<span class="pd-caret"></span></span>'
         '<small>Sent to the terminal as typed text, then Enter. It is not a message to the engine, and the thread does not keep it.</small></div>')
a_item = item(T_Q, ['Edited e2e/login.spec.ts', 'Which test command should I run to check the fix?'], WHY,
              '')
a_item = a_item.replace('<div class="pe-acts"></div>', FIELD + '<div class="pe-acts"><span class="btn">Send to the terminal</span><span class="ghost">Cancel</span><span class="pe-r"><span class="pe-key"><b>↵</b>Send</span></span></div>')
new_html['attention-answer'] = section('attention-answer', thread_page(a_item))
new_html['attention-answer-yesno'] = section('attention-answer-yesno', thread_page(item(T_Q, LINES, WHY,
    '<span class="btn">Yes</span><span class="ghost">No</span><span class="ghost">Open terminal</span><span class="ghost">Dismiss</span><span class="pe-r">Sent to the terminal as y or n</span>')))
new_html['attention-password'] = section('attention-password', thread_page(item(T_SECRET, ['Password:'], WHY_SECRET, ACTS)))
new_html['attention-hostile'] = section('attention-hostile', thread_page(item(
    'Claude Code in the terminal “%s” is waiting for an answer.' % E('<b>dev</b>', quote=False),
    ['<img src=x onerror=alert(1)>', 'a link', 'Delete everything? (y/N)'], WHY,
    ACTS)))
new_html['attention-cleared'] = section('attention-cleared', thread_page(clr('Answered in the terminal “dev” · 14:13')))
new_html['attention-cleared-more'] = section('attention-cleared-more', thread_page(
    item('Codex in the terminal “test” is waiting for an answer.', ['Running 3 changes for auth/session.ts.', 'Apply these 3 changes to auth/session.ts? [Y/n]'], WHY, ACTS, engine='Codex')
    + clr('Claude Code in the terminal “dev” continued · 14:13') + clr('The terminal “release” closed · 14:13')))
ROWS = [('“dev” · Claude Code', 'Overwrite auth/redirect.ts? (y/N)', 'dev'), ('“test” · Codex', 'Apply these 3 changes to auth/session.ts? [Y/n]', 'test'), ('“release” · Claude Code', 'Password:', 'release')]
new_html['attention-many'] = section('attention-many', thread_page(many_item(ROWS)))
new_html['attention-many-narrow'] = section('attention-many-narrow', narrow_page(many_item(ROWS)))
new_html['attention-narrow'] = section('attention-narrow', narrow_page(item(T_Q_NARROW, LINES, WHY, ACTS_NARROW)))

# the toast: a thread that is not the one with the terminal is open; the toast sits above the composer at the sheet's left edge, as the app puts it
toast_app = drop_marks(OLD_TOAST)
old_toast_el = re.search(r'<div class="toast" style="right:18px;bottom:18px"><span class="dot amber"></span><span>[^<]*</span></div>', toast_app)
assert old_toast_el
toast_el = ('<div class="toast" role="status" style="left:16px;right:auto;bottom:126px;max-width:380px"><span class="dot amber"></span><span>Claude Code needs you in “dev” · Fix login redirect</span>'
            '<span class="ta"><span class="ghost sm" role="button">Open</span></span></div>')
toast_app = toast_app.replace(old_toast_el.group(0), toast_el)
toast_app = once(toast_app, '<span class="n amber">1</span>', '')
toast_app = once(toast_app, '<div class="nav sub"><span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span></div>',
                 '<div class="nav sub"><span class="nm">Fix login redirect</span><span class="n">2m</span></div>')
new_html['attention-toast'] = section('attention-toast', toast_app)
_t = 'Claude Code needs you in “dev” · Fix login redirect'
assert toast_app.count(_t) == 1
new_html['attention-toast-password'] = section('attention-toast-password', toast_app.replace(_t, 'Claude Code is waiting for a password · Fix login redirect'))

# system notifications
NOTE_OLD_RE = r'<div class="pe-os" role="alert">(<div class="pe-oh">.*?</div>)<div class="pe-ot">.*?</div><div>.*?</div><div class="pe-acts">.*?</div></div>'


APPIC = re.search(r'<span class="pe-appic">(<svg.*?</svg>)</span>', sec(src, 'attention-notification').group(0), re.S).group(1)


def note_page(title, body):
    app = thread_page(item(T_Q if 'password' not in body else T_SECRET, LINES if 'password' not in body else ['Password:'], WHY if 'password' not in body else WHY_SECRET, ACTS))
    card = ('<div class="pe-os" role="alert"><div class="pe-oh"><span class="pe-appic">%s</span><b>Orbyn Engineering</b><span style="margin-left:auto">now</span></div>'
            '<div class="pe-ot">%s</div><div>%s</div></div>' % (APPIC, title, body))
    assert app.count('</main>') == 1
    return app.replace('</main>', card + '</main>', 1)


new_html['attention-notification'] = section('attention-notification', note_page('Fix login redirect', 'Claude Code in “dev” · Fix login redirect: %s' % QUESTION))
new_html['attention-notification-password'] = section('attention-notification-password', note_page('Fix login redirect', 'Claude Code is waiting for a password'))

# the badge frame: kept as drawn (Planned), only the title pill and the caption change
b = sec(src, 'attention-badge').group(0)
b_app = drop_marks(app_of('attention-badge'))
new_html['attention-badge'] = section('attention-badge', b_app)

# settings: the two rows carry the Planned mark the other unbuilt rows have
s_app = app_of('attention-settings')
for name in ('Terminal agents waiting for you', 'Quiet time before it counts as waiting'):
    s_app = once(s_app, '<b>%s</b>' % name, '<b>%s<span class="st planned" style="margin-left:6px">Planned</span></b>' % name)
new_html['attention-settings'] = section('attention-settings', s_app)

assert set(new_html) == set(OLD) | set(NEW)

# ---------------------------------------------------------------- place
for sid in OLD:
    m = sec(out, sid)
    out = out[:m.start()] + new_html[sid] + out[m.end():]
PLACE = {'attention-toast-password': 'attention-toast', 'attention-hostile': 'attention-password', 'attention-cleared-more': 'attention-cleared', 'attention-many-narrow': 'attention-many'}
for sid, after in PLACE.items():
    m = sec(out, after)
    out = out[:m.end()] + '\n' + new_html[sid] + out[m.end():]

TOC_NEW = {'attention-hostile': 'Terminal agent: text that looks like markup', 'attention-cleared-more': 'Terminal agent: one still waiting, two moved on',
           'attention-many-narrow': 'Terminal agents: several are waiting, narrow window', 'attention-toast-password': 'Terminal agent waiting for a password: in-app toast'}
OLD_LABELS = {}
for sid in OLD:
    ms = re.findall(r'<a href="#%s">([^<]*)</a>' % re.escape(sid), out)
    assert len(ms) == 1, sid
    OLD_LABELS[sid] = ms[0]
    out = once(out, '<a href="#%s">%s</a>' % (sid, ms[0]), '<a href="#%s">%s (Planned)</a>' % (sid, ms[0]))
for sid, after in PLACE.items():
    anchor = '<a href="#%s">%s (Planned)</a>' % (after, OLD_LABELS[after])
    out = once(out, anchor, anchor + '<a href="#%s">%s (Planned)</a>' % (sid, TOC_NEW[sid]))
out = once(out, 'Sample data, not a real workspace. %d screens' % n_before, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ checks
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in OLD + NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert s.count('<span class="sbb-label">Planned</span>') == 1, sid
    assert ('href="#%s"' % sid) in out, sid
    assert 'Answer here' not in s[s.index('<div class="stage">'):] or sid in ('attention-thread', 'attention-answer', 'attention-badge', 'attention-settings'), sid
    assert 'You answered' not in s, sid
    assert 'class="pe-badge"' not in s or sid == 'attention-badge', sid
# bytes outside the changed sections, their TOC labels and the screen count are identical
check = out
for sid in NEW:
    check = check.replace('\n' + new_html[sid], '', 1).replace('<a href="#%s">%s (Planned)</a>' % (sid, TOC_NEW[sid]), '', 1)
for sid in OLD:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
    check = check.replace('<a href="#%s">%s (Planned)</a>' % (sid, OLD_LABELS[sid]), '<a href="#%s">%s</a>' % (sid, OLD_LABELS[sid]), 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
assert check == src, 'bytes outside the changed frames changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed, %d added' % (OUT, len(OLD), len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed, %d added' % (len(OLD), len(NEW)))
