"""Part E: CLI-agent attention (attention-*, W10): an engine running in a terminal waits for input. build(B, s) -> list of (id, nav label, html)."""
import re
from parity_e_lib import *  # noqa: F401,F403
from parity_e_work import fld, tin, ghostb

ENG = 'Claude Code'
SPIN_ROW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
DOT_ROW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span></div>'
QUESTION = 'Overwrite auth/redirect.ts with the new version?'

TL_A = thread(
    you('Run the login end-to-end tests with Claude Code in the terminal and fix what fails.'),
    steps(step('i-term', 'Started <span class="mono" style="font-size:11.5px">claude</span> in the terminal “dev”'), step('i-eye', 'Read 4 files')),
    say('Claude Code is working in the terminal “dev”. I will tell you when it needs something from you.'))


def card(inner):
    return '<div class="pe-ask" role="group" aria-label="Needs you">%s</div>' % inner


def lab(t='Needs you'):
    return '<span class="pe-lab"><span class="pe-dot"></span>%s</span>' % t


def tail(lines, hl=None):
    h = '<div class="pe-tail" aria-label="Last lines in the terminal">'
    h += '\n'.join(('<span class="pe-hl">%s</span>' % esc(l)) if (hl is not None and k == hl) else esc(l) for k, l in enumerate(lines))
    return h + '</div>'


def waiting_ph(ph, status='Needs you · 38 s', badge=True):
    ph = ph.replace('<i class="spin" aria-label="Working"></i>Working · 42s', '<span class="pe-dot"></span>%s' % status)
    if badge:
        ph = re.sub(r'(aria-label="Terminal")>(<svg.*?</svg>)</span>', r'\1 title="Terminal: waiting for you" style="position:relative">\2<i class="pe-badge"></i></span>', ph, count=1)
    return ph


def build(B, s):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    F0, SIDE0, CHG = make_F(B)
    SIDE = SIDE0.replace(SPIN_ROW, DOT_ROW)

    def F(sid, title, desc, tl='', drw='', overlay='', panel_html='', narrow=False, ph_status='Needs you · 38 s', badge=True, side=None, comp=None):
        ph = ph_variant(B.ph, False, bool(panel_html))
        if narrow:
            ph = re.sub(r'<span class="sub">.*?</span></span>', '', ph, count=1, flags=re.S)
        else:
            ph = waiting_ph(ph, ph_status, badge) if ph_status else ph
        ec = (comp if comp is not None else B.ecomp) + drw
        t = frame(B, sid, title, desc, side or SIDE, panel_html, overlay, ph=ph, tl=tl, ecomp=ec, height=(None if narrow else 860))
        return narrowize(t, 640, 860) if narrow else t

    def thread_with(card_html, extra=''):
        return TL_A.replace('</div></div>', '<div style="height:4px"></div>%s%s</div></div>' % (card_html, extra), 1) if False else \
            '<div class="tl"><div class="col">%s%s%s%s</div></div>' % (
                you('Run the login end-to-end tests with Claude Code in the terminal and fix what fails.'),
                steps(step('i-term', 'Started <span class="mono" style="font-size:11.5px">claude</span> in the terminal “dev”'), step('i-eye', 'Read 4 files')),
                say('Claude Code is working in the terminal “dev”.'), card_html + extra)

    TAIL = ['  Claude Code · auth/redirect.ts', '> Overwrite auth/redirect.ts with the new version?', '  (y/N)']
    # ----------------------------------------------------------------- the Needs you card in the thread
    c1 = card('<div style="display:flex;flex-direction:column;gap:3px">%s<span class="pe-q3">%s in the terminal “dev” is waiting for an answer.</span></div>%s'
              '<div class="pe-why">It stopped printing 38 s ago, and its last line reads like a question.</div>'
              '<div class="pe-acts"><span class="btn">%sOpen terminal</span><span class="ghost">%sAnswer here</span><span class="pe-r">Told you at 14:12</span></div>'
              % (lab(), ENG, tail(TAIL, 1), ic('i-term', 'ic xs'), ic('i-edit', 'ic xs')))
    add('attention-thread', 'Terminal agent waiting: the Needs you item', F(
        'attention-thread', 'Terminal agent: a Needs you item in the thread',
        'When an engine running in a terminal (an engine console) stops and its last line reads like a question or a choice, Orbyn notices and adds a Needs you item to the thread that owns the terminal. The item names the engine and the terminal, shows the terminal’s last lines with the question marked, and says why Orbyn thinks it is waiting. '
        'The sidebar row and the thread header get the amber mark (amber means Needs you and nothing else), and the terminal button gets a dot. Open terminal goes to the tab; Answer here is next. This is W10.',
        tl=thread_with(c1, ''), panel_html=CHG))

    ans = card('<div style="display:flex;flex-direction:column;gap:3px">%s<span class="pe-q3">%s in the terminal “dev” is waiting for an answer.</span></div>%s'
               '<div class="pe-fld"><span>Type what you would type in the terminal</span><span class="pe-tin" style="background:var(--main)">y%s</span><small>Sent to the terminal as typed text, then Enter. It is not a message to the engine, and the thread does not keep it.</small></div>'
               '<div class="pe-acts"><span class="btn">Send to the terminal</span><span class="ghost">Cancel</span><span class="pe-r">%s</span></div>'
               % (lab(), ENG, tail(TAIL, 1), caret(), key('↵', 'Send')))
    add('attention-answer', 'Terminal agent waiting: answering here', F(
        'attention-answer', 'Terminal agent: answer without opening the terminal',
        'Answer here opens a one-line field under the terminal’s last lines. What is typed goes to the terminal exactly as typed, followed by Enter; the terminal tab shows it as the person’s input. It is not sent to the engine as a chat message, and it is not kept in the thread. '
        'A yes/no question also offers the two answers as buttons (not drawn here). If the answer would be a secret the terminal hides, this field is not offered (next frame).',
        tl=thread_with(ans), panel_html=CHG))

    pw = card('<div style="display:flex;flex-direction:column;gap:3px">%s<span class="pe-q3">%s asked for a password in the terminal “dev”.</span></div>%s'
              '<div class="pe-why">Orbyn does not take passwords, tokens or keys here. Type it in the terminal, where it stays hidden.</div>'
              '<div class="pe-acts"><span class="btn">%sOpen terminal</span><span class="pe-r">Told you at 14:12</span></div>' % (lab(), ENG, tail(['  sudo: auth required', 'Password:'], 1), ic('i-term', 'ic xs')))
    add('attention-password', 'Terminal agent waiting: a password prompt', F(
        'attention-password', 'Terminal agent: a prompt for a secret',
        'When the terminal is asking for something it hides as it is typed (a password, a passphrase, a token), the item has only Open terminal: there is no answer field and the notification does not repeat the prompt’s text. '
        'Orbyn tells such a prompt apart by the terminal’s no-echo mode, so it is not a guess from the words. The last-lines box shows only the prompt’s label.',
        tl=thread_with(pw), panel_html=CHG))

    clr = '<div class="pe-cleared">%s<span>You answered <span class="mono" style="font:12px var(--mono)">y</span> · %s continued in the terminal “dev” · 14:13</span></div>' % (ic('i-check', 'ic xs'), ENG)
    add('attention-cleared', 'Terminal agent waiting: answered', F(
        'attention-cleared', 'Terminal agent: answered',
        'Once the terminal moves on (after an answer here or one typed in the terminal itself), the item collapses to one quiet line that says what was answered and when, the amber marks go away and the sidebar row shows the thread working again. '
        'If the person answered in the terminal, the line says “Answered in the terminal”. Nothing about the answer is kept except this line.',
        tl=thread_with(clr), panel_html=CHG, ph_status=None, side=SIDE0, badge=False).replace('<h3>Fix login redirect</h3>', '<h3>Fix login redirect</h3>', 1))

    # ----------------------------------------------------------------- the terminal tab
    def box(*lines, w=46):
        t = '<span class="pd-t">╭%s╮</span>\n' % ('─' * w)
        for l in lines:
            t += '<span class="pd-t">│</span> %s <span class="pd-t">│</span>\n' % esc(l).ljust(w - 2 + (len(esc(l)) - len(l)))
        return t + '<span class="pd-t">╰%s╯</span>\n' % ('─' * w)
    cli = ('<div class="pd-full" style="margin:0;border-radius:0;flex:1;background:var(--raise)">' + box('Claude Code · fix the login end-to-end test') + '\n'
           ' Edited e2e/login.spec.ts\n Ran npm test -- e2e/login.spec.ts\n\n ● I changed the redirect to use <span class="pd-t">next</span>. Updating auth/redirect.ts.\n\n'
           ' <b style="font-weight:600;color:var(--t1)">Overwrite auth/redirect.ts with the new version?</b>\n  <b style="font-weight:600;color:var(--t1)">(y/N)</b>%s</div>' % caret())
    wait = ('<div class="pe-wait"><span class="pe-dot"></span><span><span class="pe-lab2">Waiting for you</span> · %s has been silent for 38 s</span><span class="pe-r"><span class="ghost sm">%sAnswer here</span></span></div>' % (ENG, ic('i-edit', 'ic xs')))
    dr = ('<div class="drawer" style="height:450px;position:relative">%s%s%s</div>'
          % (dtabs(('zsh', 'dev'), 1).replace('<span class="padd"', '<span class="padd"', 1), wait, cli))
    # the dev tab carries the badge
    dr = dr.replace('<span>dev</span>', '<span>dev</span><span class="pe-dot" aria-label="Waiting for you" style="margin-left:2px"></span>', 1)
    add('attention-badge', 'Terminal agent waiting: the terminal tab', F(
        'attention-badge', 'Terminal agent: the terminal tab',
        'In the drawer, the terminal that is waiting has a dot on its tab, and a strip under the tabs says the engine has been silent for how long and offers Answer here. The engine’s own screen stays as it is (an engine console is a full-screen program, so it is not split into blocks). '
        'The dot clears when the terminal prints again or the person types in it. The thread header’s terminal button has the same dot while the drawer is closed.',
        tl=thread_with('', ''), drw=dr, panel_html=CHG))

    # ----------------------------------------------------------------- many waiting
    def qrow(term, q, small, secret=False):
        acts = ('<span class="ghost sm">Open</span>' if secret else '<span class="ghost sm">Open</span><span class="ghost sm">Answer</span>')
        return '<div class="pe-qrow"><div class="pe-tx"><span>%s</span><small>%s</small></div><div class="pe-acts">%s</div></div>' % (q, small, acts)
    many = card('<div style="display:flex;flex-direction:column;gap:3px">%s<span class="pe-q3">3 terminals are waiting for you.</span></div>' % lab()
                + '<div>'
                + qrow('dev', '“dev” · Claude Code', 'Overwrite auth/redirect.ts with the new version? (y/N)')
                + qrow('test', '“test” · Codex', 'Apply these 3 changes to auth/session.ts? [Y/n]')
                + qrow('release', '“release” · Claude Code', 'Password:', True)
                + '</div><div class="pe-why">Each terminal is answered on its own. Orbyn does not answer several at once.</div>')
    add('attention-many', 'Terminal agents waiting: several', F(
        'attention-many', 'Terminal agents: several are waiting',
        'When more than one terminal in the thread is waiting, one item lists them, each with the engine, the terminal and its question, and its own Open and Answer. A prompt for a secret has Open only. '
        'There is no answer-all: each question is a separate decision. The item’s count follows the terminals and clears row by row. The sidebar and header marks stay until none is waiting.',
        tl=thread_with(many), panel_html=CHG))

    # ----------------------------------------------------------------- notifications
    toast = ('<div class="toast" style="right:18px;bottom:18px"><span class="dot amber"></span><span>%s needs you in “dev” · Fix login redirect</span></div>' % ENG)
    other_tl = ('<div class="tl"><div class="col">%s%s</div></div>' % (you('Add an icon for each project in the sidebar.'),
                                                                       say('I added a picker with 12 icons and saved the choice per project.')))
    side_other = SIDE.replace('<div class="nav sub on"><span class="nm">Fix login redirect</span>', '<div class="nav sub"><span class="nm">Fix login redirect</span>').replace(
        '<div class="nav sub"><span class="nm">Project icon picker</span>', '<div class="nav sub on"><span class="nm">Project icon picker</span>')
    t = F('attention-toast', 'Terminal agent waiting: in-app toast',
          'While the app is open and the person is in another thread, a text-only toast says which engine needs them and where; the sidebar row of the thread has the amber dot. Choosing the toast opens that thread at the item. '
          'It follows the in-app notifications setting. A toast for a password prompt names the terminal and not the prompt.',
          tl=other_tl, overlay=toast, panel_html=CHG, ph_status=None, badge=False, side=side_other)
    t = t.replace('<h3>Fix login redirect</h3>', '<h3>Project icon picker</h3>', 1).replace('fix/login</span><span class="status">', 'feat/icons</span><span class="status">', 1)
    add('attention-toast', 'Terminal agent waiting: toast in the app', t)

    osn = ('<div class="pe-os" role="alert"><div class="pe-oh"><span class="pe-appic">%s</span><b>Orbyn Engineering</b><span style="margin-left:auto">now</span></div>'
           '<div class="pe-ot">%s is waiting for you</div><div>“dev” · Fix login redirect<br><span style="color:var(--t3)">Overwrite auth/redirect.ts with the new version?</span></div>'
           '<div class="pe-acts"><span class="ghost sm">Open</span><span class="ghost sm">Dismiss</span></div></div>' % (ic('i-term', 'ic xs'), ENG))
    add('attention-notification', 'Terminal agent waiting: system notification', F(
        'attention-notification', 'Terminal agent: system notification',
        'When Orbyn is in the background the same event is a system notification: the engine, the terminal and thread, and the question’s text. Open brings the app to that thread. '
        'For a prompt for a secret the body says “is waiting for a password” and shows no prompt text. The notification follows Thread notifications in Settings › General. The card is drawn here in our style to show the copy; the real one is the system’s.',
        tl=thread_with(c1, ''), overlay=osn, panel_html=CHG))

    add('attention-narrow', 'Terminal agent waiting: narrow window', F(
        'attention-narrow', 'Terminal agent: narrow window',
        'In a narrow window the item keeps the engine, the terminal and the question, drops the last-lines box to the question line, and stacks Open terminal and Answer here. The marks are the same.',
        tl='<div class="tl"><div class="col">%s%s</div></div>' % (you('Run the login end-to-end tests with Claude Code in the terminal.'),
                                                                   card('<div style="display:flex;flex-direction:column;gap:3px">%s<span class="pe-q3">%s in “dev” is waiting for an answer.</span></div>'
                                                                        '<div class="pe-tail">%s</div><div class="pe-acts"><span class="btn">Open terminal</span><span class="ghost">Answer here</span></div>' % (lab(), ENG, esc('> ' + QUESTION + ' (y/N)')))),
        narrow=True))

    # ----------------------------------------------------------------- Settings
    src = s[s.index('<section id="s-general"'):s.index('</section>', s.index('<section id="s-general"')) + 10]
    rows = ('<div class="srow"><div class="lab2"><b>Terminal agents waiting for you</b><small>When an engine in a terminal stops and waits for an answer: a Needs you item, a dot on the terminal and a notification as set above. Passwords and tokens are never read.</small></div><span class="tgl on"></span></div>'
            '<div class="srow"><div class="lab2"><b>Quiet time before it counts as waiting</b><small>Proposed: 20 seconds. The last line must also read like a question or a choice.</small></div><span class="sel">20 seconds%s</span></div>' % ic('i-down'))
    anchor = '<div class="srow"><div class="lab2"><b>Quit confirmation</b>'
    assert anchor in src
    h = src.replace(anchor, rows + anchor, 1)
    h = h.replace('id="s-general"', 'id="attention-settings"', 1)
    h = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Settings · General: terminal agents waiting</h2><p>Two rows under the notification settings. The first turns the feature on or off; it is on by default because it only adds a Needs you item, a dot and a notification that already follow Thread notifications and In-app notifications. '
               'The second is the quiet time before a silent terminal counts as waiting; 20 seconds is a proposal until it is measured. The engine’s last line must also read like a question or a choice, so a long-running build that is quiet is not reported as waiting.</p>', h, count=1, flags=re.S)
    add('attention-settings', 'Settings: terminal agents waiting', h)
    return out
