#!/usr/bin/env python3
"""Engineer Designs: decisions of record on Part E (Products Research).

1. The classifier only SUGGESTS. A visible Shell / Engine / Suggest switch (Suggest is the default); nothing goes to the engine
   until the person confirms with Enter; Undo for a sent prompt stays (english-*).
2. The quiet time before a terminal counts as waiting stays a proposed 20 seconds and becomes a setting, 10 to 120 seconds
   (attention-settings).
3. Env sets: plain values may be committed in the repo's .orbyn/; secret values stay on this device only. Every value says
   which it is and secrets are redacted everywhere (workflow-env, workflow-env-apply).
4. History search covers this shell by default with a visible scope chip that can widen to this project's terminal blocks;
   never other projects, never across devices (input-history, input-history-empty).
5. Answer here: Yes / No buttons only for a yes/no prompt, otherwise a text field; a password prompt has no Answer here, only
   Open terminal; an answer or a password never passes through the composer, the ledger or a notification (attention-*).
6. A paste is held as a chip over four lines or 2,000 characters (input-paste).
7. Third-party notices in Settings > About for the completion specs (MIT; Engineering verifies the licence at the pinned
   version): a row in s-about and the new frame s-about-notices.
8. Library stays the + menu entry (no change).
Idempotent: does nothing once s-about-notices exists.  Run from the repo root.
"""
import re
import sys

P = sys.argv[1] if len(sys.argv) > 1 else 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="s-about-notices"' in s:
    sys.exit(0)


def section(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return m


def patch(sid, fn):
    global s
    m = section(sid)
    new = fn(m.group(0))
    assert new != m.group(0), 'no change in ' + sid
    s = s[:m.start()] + new + s[m.end():]


def rep(h, old, new, count=1):
    assert old in h, old[:90]
    return h.replace(old, new, count)


def head(h, title, text):
    h = re.sub(r'<h2>.*?</h2>', '<h2>%s</h2>' % title, h, count=1, flags=re.S)
    return re.sub(r'<p>.*?</p>', '<p>%s</p>' % text, h, count=1, flags=re.S)


def insert_after(sid, html, new_id, label):
    global s
    m = section(sid)
    s = s[:m.end()] + html + s[m.end():]
    n = re.search(r'<a href="#%s">.*?</a>' % re.escape(sid), s)
    assert n, 'nav ' + sid
    s = s[:n.end()] + '<a href="#%s">%s</a>' % (new_id, label) + s[n.end():]


# --- 1. Shell / Engine / Suggest ----------------------------------------------------------------------------------------
MODE = re.compile(r'<span class="pe-mode"[^>]*>(.*?Ask engine</span>)</span>', re.S)
ICON = {'Shell': 'i-term', 'Engine': 'i-sparkle', 'Suggest': 'i-info'}
TIP = {'Shell': 'Shell: ↵ always runs the line in the shell',
       'Engine': 'Engine: ↵ always sends the line to the engine',
       'Suggest': 'Suggest: the line stays a command; a sentence is only offered to the engine'}


def switch(on):
    out = '<span class="pe-mode" role="radiogroup" aria-label="Where this line goes">'
    for k in ('Shell', 'Engine', 'Suggest'):
        out += ('<span class="%s" role="radio" aria-checked="%s" aria-label="%s" title="%s"><svg class="ic xs" aria-hidden="true">'
                '<use href="#%s"/></svg>%s</span>' % ('on' if k == on else '', 'true' if k == on else 'false', k, TIP[k], ICON[k], k))
    return out + '</span>'


OVERRIDE = {'english-detected': 'Suggest'}
default_on = {}
n_sw = 0
for m in list(re.finditer(r'<section id="([^"]+)">.*?</section>', s, re.S)):
    sid = m.group(1)
    if 'class="pe-mode"' not in m.group(0):
        continue
    default_on[sid] = True
for sid in default_on:
    def conv(h, sid=sid):
        def one(mm):
            inner = mm.group(1)
            was = 'Engine' if re.search(r'class="on" role="radio" aria-checked="true" aria-label="Ask engine"', inner) else 'Shell'
            on = OVERRIDE.get(sid) or ('Suggest' if (sid.startswith('input-') and was == 'Shell') else was)
            return switch(on)
        return MODE.sub(one, h)
    patch(sid, conv)
    n_sw += 1
for sid in default_on:  # the old label also appears in key hints and descriptions
    m = section(sid)
    s = s[:m.start()] + m.group(0).replace('Switch to Ask engine', 'Switch to Engine').replace('Ask engine', 'Engine') + s[m.end():]

# english-detected: the line stays a command, a note offers to send it, ↵ confirms
def detected(h):
    h = head(h, 'Plain English: Orbyn suggests sending a question',
             'A local check reads the line as it is typed and only suggests. When it looks like a question the line stays exactly '
             'as typed and a note under it says “Looks like a question. Send to Claude?”; ↵ confirms and sends it to the engine, '
             'Esc or Keep in shell leaves it a command. Nothing goes to the engine until the person confirms with ↵. The switch above '
             'the line always shows Shell, Engine or Suggest; Suggest is the default and the one drawn here. The check runs on this '
             'computer and sends nothing; a sent prompt can be taken back (see english-undo).')
    h = rep(h, '<div class="pe-ibody pe-nl"><span class="pe-pg"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg></span>',
            '<div class="pe-ibody"><span class="pe-pg">~/orbyn-engineering (fix/login) $</span>')
    h = rep(h, 'list the files that changed since main', 'why does the e2e login test fail?')
    h = rep(h, '<b>Looks like a sentence.</b> ↵ will ask Claude Code, not run it in the shell.',
            '<b>Looks like a question.</b> Send to Claude?')
    h = rep(h, '<span class="ghost sm">Run in the shell instead</span>', '<span class="ghost sm">Keep in shell</span>')
    h = rep(h, '<span class="pe-r">Chosen by the line’s wording</span>', '<span class="pe-r">Suggest · nothing is sent until you confirm</span>')
    h = rep(h, '<span class="pe-key"><b>↵</b>Send to Claude Code</span><span class="pe-key"><b>⌘/</b>Switch to Shell</span><span class="pe-sp">Nothing runs in the shell</span>',
            '<span class="pe-key"><b>↵</b>Send to Claude Code</span><span class="pe-key"><b>Esc</b>Keep in shell</span>'
            '<span class="pe-sp">Nothing is sent until you press ↵</span>')
    return h


patch('english-detected', detected)
patch('english-shell', lambda h: rep(h, 'This is W3: a local check, always shown, never silent.',
                                     'This is W3: a local check, always shown, never silent. Suggest (the default) only offers a sentence to the engine; '
                                     'Shell never asks; Engine always sends to the engine.'))

# --- 2. Quiet time is a setting -----------------------------------------------------------------------------------------
patch('attention-settings', lambda h: rep(rep(
    h, '<span class="sel">20 seconds<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span>',
    '<span style="display:flex;align-items:center;gap:8px"><span class="ac-tag">Proposed</span><span class="segx" role="group" '
    'aria-label="Quiet time in seconds"><span aria-label="Shorter">−</span><span class="on">20 s</span><span aria-label="Longer">+</span></span></span>'),
    '<small>Proposed: 20 seconds. The last line must also read like a question or a choice.</small>',
    '<small>10 to 120 seconds. Proposed: 20 seconds until it is measured. The last line must also read like a question or a choice.</small>'))
patch('attention-settings', lambda h: rep(
    h, 'The second is the quiet time before a silent terminal counts as waiting; 20 seconds is a proposal until it is measured.',
    'The second is the quiet time before a silent terminal counts as waiting: a setting from 10 to 120 seconds, labelled Proposed at 20 seconds until it is measured.'))

# --- 3. Env sets: plain in the repo, secret on this device ---------------------------------------------------------------
def env(h):
    h = rep(h, '<span class="mono">API_URL</span></span>', '<span class="mono">API_URL</span><small>Plain (in the repo)</small></span>')
    h = rep(h, '<span class="mono">LOG_LEVEL</span></span>', '<span class="mono">LOG_LEVEL</span><small>Plain (in the repo)</small></span>')
    h = h.replace('<small>Secret · value on this computer</small>', '<small>Secret (this device only)</small>')
    h = rep(h, '<span class="mono">DEPLOY_TOKEN</span><small>Secret</small>', '<span class="mono">DEPLOY_TOKEN</span><small>Secret (this device only)</small>')
    h = rep(h, 'Plain values are shown; a variable marked secret is masked with the same grey mask as in terminal blocks, and says its value lives on this computer.',
            'Every value says what it is: Plain (in the repo) is committed in .orbyn/ and shown; Secret (this device only) never leaves this computer and is masked with the same grey mask as in terminal blocks, here and in blocks, context chips and the Crew ledger.')
    return h


patch('workflow-env', env)
patch('workflow-env-apply', lambda h: rep(
    h, '4 of 5 will be set: API_URL, LOG_LEVEL, STRIPE_KEY, DATABASE_URL',
    '4 of 5 will be set: API_URL and LOG_LEVEL (plain), STRIPE_KEY and DATABASE_URL (secret, this device only)'))
patch('workflow-env-apply', lambda h: rep(
    h, 'nothing is written to disk and secrets stay hidden in blocks.',
    'nothing is written to disk, secrets stay hidden in blocks and are never sent to an engine or kept in the ledger.'))

# --- 4. History scope ---------------------------------------------------------------------------------------------------
def hist(h):
    h = rep(h, '<span>History in this shell</span>',
            '<span>History</span><span class="ac-tag" role="button" aria-haspopup="menu" aria-label="Scope: this shell. Widen to this project’s terminal blocks" '
            'style="margin-left:6px">This shell<svg class="ic xs" aria-hidden="true"><use href="#i-down"/></svg></span>')
    return h


patch('input-history', hist)
patch('input-history', lambda h: rep(
    h, '<span class="pe-key"><b>⌃R</b>Next match</span>', '<span class="pe-key"><b>⌃R</b>Next match</span><span class="pe-key"><b>⇧⌃R</b>This project</span>'))
patch('input-history', lambda h: rep(
    h, '⌃R opens a search over this shell’s history.',
    '⌃R opens a search over this shell’s history. The scope chip says “This shell” and can be widened to this project’s terminal blocks (⇧⌃R); it never reaches other projects and never crosses devices.'))
patch('input-history-empty', hist)
patch('input-history-empty', lambda h: rep(
    h, 'No match says so in one sentence', 'The scope chip reads “This shell” and widens to this project’s terminal blocks only. No match says so in one sentence'))

# --- 6. Paste threshold -------------------------------------------------------------------------------------------------
patch('input-paste', lambda h: rep(
    h, 'Short multi-line pastes (up to four lines) go straight into the line.',
    'A paste is held as a chip when it is longer than four lines or 2,000 characters; shorter pastes go straight into the line.'))

# --- 5. Answer here / secrets never pass through the composer, the ledger or a notification ---------------------------------
NEVER = (' What is typed in the terminal, an answer or a password, never passes through the composer, the Crew ledger or a notification.')
ans = section('attention-answer').group(0)
yesno = ans.replace('<section id="attention-answer">', '<section id="attention-answer-yesno">', 1)
yesno = head(yesno, 'Terminal agent: a yes/no question',
             'When the prompt looks like a yes/no question ([y/N] and similar) the item offers Yes and No as buttons. Choosing one sends '
             'that letter to the terminal followed by Enter, exactly as if it were typed there. It is not a message to the engine and the '
             'thread does not keep it.' + NEVER + ' Any other question gets a text field (attention-answer); a password prompt gets neither '
             '(attention-password).')
FLD = re.search(r'<div class="pe-fld"><span>Type what you would type in the terminal</span>.*?</small></div>', yesno, re.S)
assert FLD
yesno = yesno.replace(FLD.group(0), '')
yesno = rep(yesno, '<div class="pe-acts"><span class="btn">Send to the terminal</span><span class="ghost">Cancel</span><span class="pe-r"><span class="pe-key"><b>↵</b>Send</span></span></div>',
            '<div class="pe-acts"><span class="btn">Yes</span><span class="ghost">No</span><span class="ghost">Open terminal</span><span class="pe-r">Sent to the terminal as y or n</span></div>')

def ans_text(h):
    h = head(h, 'Terminal agent: answer without opening the terminal',
             'When the question is not yes/no, Answer here opens a one-line field under the terminal’s last lines. What is typed goes to the terminal '
             'exactly as typed, followed by Enter; the terminal tab shows it as the person’s input. It is not sent to the engine as a chat message, and '
             'it is not kept in the thread.' + NEVER + ' A yes/no question offers Yes and No instead (attention-answer-yesno); a prompt for a secret '
             'offers only Open terminal (attention-password).')
    h = rep(h, '<span class="pe-hl">&gt; Overwrite auth/redirect.ts with the new version?</span>\n  (y/N)',
            '<span class="pe-hl">&gt; Which test command should I run to check the fix?</span>')
    h = rep(h, '<span class="pe-tin" style="background:var(--main)">y<span class="pd-caret"></span></span>',
            '<span class="pe-tin" style="background:var(--main)">npm run test:e2e<span class="pd-caret"></span></span>')
    return h


m = section('attention-answer')
s = s[:m.start()] + ans_text(m.group(0)) + s[m.end():]
insert_after('attention-answer', yesno, 'attention-answer-yesno', 'Terminal agent: yes/no question')


def pw(h):
    h = rep(h, '  sudo: auth required\n<span class="pe-hl">Password:</span>', '<span class="pe-hl">Password:</span>')
    h = rep(h, 'the item has only Open terminal: there is no answer field and the notification does not repeat the prompt’s text.',
            'the item has only Open terminal: there is no Answer here, no Yes/No and no answer field, and the notification does not repeat the prompt’s '
            'text.' + NEVER)
    return h


patch('attention-password', pw)
notif = section('attention-notification').group(0)
notif_pw = notif.replace('<section id="attention-notification">', '<section id="attention-notification-password">', 1)
notif_pw = head(notif_pw, 'Terminal agent: system notification for a prompt for a secret',
                'For a prompt for a password, passphrase or token the notification says only that the engine is waiting for a password: no prompt text and no '
                'answer. Open brings the app to the thread, where the item has only Open terminal.' + NEVER + ' The card is drawn here in our style to show '
                'the copy; the real one is the system’s.')
notif_pw = rep(notif_pw, '<div class="pe-ot">Claude Code is waiting for you</div><div>“dev” · Fix login redirect<br><span style="color:var(--t3)">Overwrite auth/redirect.ts with the new version?</span></div>',
               '<div class="pe-ot">Claude Code is waiting for a password</div><div>“dev” · Fix login redirect</div>')
notif_pw = rep(notif_pw, '<div class="pe-acts"><span class="ghost sm">Open</span><span class="ghost sm">Dismiss</span></div>',
               '<div class="pe-acts"><span class="ghost sm">Open</span><span class="ghost sm">Dismiss</span></div>')
# the thread behind the card is the password item
PW_ITEM = re.search(r'<div class="pe-ask" role="group" aria-label="Needs you">.*?</div></div></div><div class="ecomp">',
                    section('attention-password').group(0), re.S)
NT_ITEM = re.search(r'<div class="pe-ask" role="group" aria-label="Needs you">.*?</div></div></div><div class="ecomp">', notif_pw, re.S)
assert PW_ITEM and NT_ITEM
notif_pw = notif_pw.replace(NT_ITEM.group(0), PW_ITEM.group(0))
insert_after('attention-notification', notif_pw, 'attention-notification-password', 'Terminal agent: notification for a secret prompt')
patch('attention-notification', lambda h: rep(
    h, 'For a prompt for a secret the body says “is waiting for a password” and shows no prompt text.',
    'For a yes/no or other non-secret question the body carries the question. For a prompt for a secret the body says “is waiting for a password” and shows no prompt text '
    '(attention-notification-password).' + NEVER))
patch('attention-toast', lambda h: rep(
    h, 'A toast for a password prompt names the terminal and not the prompt.',
    'A toast for a password prompt names the terminal and not the prompt, and no toast ever carries an answer or a password.'))

# --- 7. Third-party notices ---------------------------------------------------------------------------------------------
patch('s-about', lambda h: rep(
    h, '<div class="srow"><div class="lab2"><b>Open-source licences</b></div><span class="ghost">View</span></div>',
    '<div class="srow"><div class="lab2"><b>Open-source licences</b></div><span class="ghost">View</span></div>'
    '<div class="srow"><div class="lab2"><b>Third-party notices</b><small>Terminal completions use open command specs (MIT).</small></div><span class="ghost">View</span></div>'))
about = section('s-about').group(0).replace('<section id="s-about">', '<section id="s-about-notices">', 1)
about = head(about, 'Settings · About: third-party notices',
             'Third-party notices lists the open material Orbyn Engineering ships with and the licence each is under. Terminal completions (commands, flags, paths) '
             'come from open command specs such as the MIT-licensed Fig autocomplete specs; Engineering verifies the licence at the pinned version before each release, '
             'so the version shown here is a sample. Each row has View licence for the full text.')
BODY = re.search(r'<div class="pad" style="gap:0">.*?</div></div></div></div></div></main>', about, re.S)
assert BODY
NEW_BODY = (
    '<div class="pad" style="gap:0"><div class="srow"><div class="lab2"><b>Command completion specs</b><small>Open specs for command and flag completion in the terminal input. '
    'Sample version: pinned at build.</small></div><span class="ac-tag">MIT</span><span class="ghost">View licence</span></div>'
    '<div class="srow"><div class="lab2"><b>Notice file</b><small>Every third-party notice and licence, with the version it applies to.</small></div><span class="ghost">Open notice file</span></div>'
    '<div class="t3" style="font-size:12px;margin-top:14px">Open-source licences for the app itself are under About › Open-source licences.</div>'
    '</div></div></div></div></div></main>')
about = about.replace(BODY.group(0), NEW_BODY)
about = rep(about, '<div class="ph"><h3 style="font-size:18px">About</h3></div>',
            '<div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px"><svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>About</span>'
            '<h3 style="font-size:18px">Third-party notices</h3></div>')
insert_after('s-about', about, 's-about-notices', 'Settings · About: third-party notices')

total = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % total, s)
open(P, 'w', encoding='utf-8').write(s)
print('sections', total, 'switches', n_sw)
