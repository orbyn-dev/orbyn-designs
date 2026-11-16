#!/usr/bin/env python3
"""Engineer approval card (2026-11-16): the compact "Run X?" card redrawn as the app's real approval card, in every frame that drew it.
Compared with the real app (orbyn-dev/orbyn-engineering origin/main, read only): web/src/features/thread/ApprovalCard.tsx,
web/src/features/thread/approvalDetail.ts and the .approval rules of web/src/styles/thread-ask.css.

The app card: top row = status dot + "Needs you · command" (or "file change" / "tool") and "Waiting for approval" on the right;
the target row = kind icon (terminal / file diff / wrench) + the command or path in mono; "Why <summary>" only when the summary differs
from the target; "Reaches <address>" / "Runs in <folder>" (mono) when the approval has one; one action line: More, Always allow this command,
Deny, Allow (Allow is the primary). More holds one item, Cancel (cancels the run). No "Run X?" question, no sentence under the label.
The app has no "Waiting on you · run N" label, no "Supervised · waiting 1m" and no "Allow once" on this card.

Changed:
  A  96 old cards in 95 frames  ("Run <cmd>?" + why)          -> the app card with the same command and the same Why text
  B  shell-ledger, thread-details-ledger ("Waiting on you · run 3", npm install) and shell-reading, thread-details-reading ("Push the fix with <cmd>?")
  C  approval: its card had a prompt line, "Supervised · waiting 1m" and Always allow in the app's order already; redrawn as the same card, text reconciled.
Not changed on purpose: scopes-request (a Planned remote-access dialog, not the approval card) and device-agent-permission (a Planned Device
permission with Allow once / Allow for this thread, not the command approval card).

Idempotent: python3 kit/fix_engineer_approval_card.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}

IDS = re.findall(r'<section id="([^"]+)"', src)

ICON = {'command': 'i-term', 'file_change': 'i-diff', 'tool': 'i-wrench'}
KIND = {'command': 'command', 'file_change': 'file change', 'tool': 'tool'}


def card(target, why=None, kv=(), kind='command'):
    """The app's pending approval card (ApprovalCard.tsx). kv: (label, mono value) pairs after Why."""
    rows = ''
    if why and why != target:
        rows += '<div class="apr-kv"><span>Why</span><b>%s</b></div>' % why
    for label, val in kv:
        rows += '<div class="apr-kv"><span>%s</span><b class="mono">%s</b></div>' % (label, val)
    return ('<div class="ask apr" role="group" aria-label="Approval needed">'
            '<div class="apr-top"><span class="lab"><span class="dot amber"></span>Needs you · %s</span><span class="apr-wait">Waiting for approval</span></div>'
            '<div class="apr-tg"><svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg><span class="apr-c">%s</span></div>'
            '%s'
            '<div class="apr-line"><span class="ghost" role="button" aria-haspopup="menu">More</span>'
            '<span class="ghost apr-al" role="button">Always allow this command</span>'
            '<span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div></div>'
            % (KIND[kind], ICON[kind], target, rows))


# A and B: the old compact card in its four wordings
OLD_A = re.compile(r'<div class="ask"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>Needs you</span>'
                   r'<span class="q">Run <span class="code">([^<]*)</span>\?</span><span class="why">([^<]*)</span></div>'
                   r'<div class="acts"><span class="ghost">Deny</span><span class="btn">Allow</span></div></div>')
OLD_B1 = re.compile(r'<div class="ask"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>Waiting on you · run 3</span>'
                    r'<span class="q">Run <span class="code">([^<]*)</span>\?</span><span class="why">([^<]*)</span></div>'
                    r'<div class="acts"><span class="ghost">Deny</span><span class="btn">Allow</span></div></div>')
OLD_B2 = re.compile(r'<div class="ask"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>Needs you</span>'
                    r'<span class="q">Push the fix with <span class="code">([^<]*)</span>\?</span><span class="why">([^<]*)</span></div>'
                    r'<div class="acts"><span class="ghost">Deny</span><span class="btn">Allow</span></div></div>')
OLD_ANY = re.compile(r'<div class="ask"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>[^<]*</span><span class="q">[^<]*<span class="code">')


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def run(item, ids, fn):
    global src
    CHANGED.setdefault(item, set())
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        new = fn(sec)
        if new != sec:
            src = src[:a] + new + src[b:]
            CHANGED[item].add(sid)


def redraw(sec):
    for rx in (OLD_A, OLD_B1, OLD_B2):
        sec = rx.sub(lambda m: card(m.group(1), m.group(2)), sec)
    return sec


run('A+B cards', IDS, redraw)
for sid in IDS:
    a, b = span(sid)
    if OLD_ANY.search(src[a:b]):
        sys.exit('old card left in %s' % sid)

# C approval frame: the card the description talks about
APPR_OLD = re.compile(r'<div class="ask" style="flex-direction:column;align-items:stretch;gap:10px"><div style="display:flex;align-items:center;gap:10px">'
                      r'<span class="lab"><span class="dot amber"></span>Needs you · command</span><span class="t3" style="font-size:12px;margin-left:auto">Supervised · waiting 1m</span></div>'
                      r'<div class="term"[^>]*><span class="p">[^<]*</span> <span class="ok">([^<]*)</span></div>'
                      r'<div class="kv"><span>Why</span><b>([^<]*)</b></div><div class="kv"><span>Reaches</span><b class="mono">([^<]*)</b></div>'
                      r'<div style="display:flex;gap:6px;align-items:center"><span class="ghost">Always allow this command</span><span style="flex:1"></span><span class="ghost">Deny</span><span class="btn">Allow</span></div></div>')
run('C approval card', ['approval'], lambda sec: APPR_OLD.sub(lambda m: card(m.group(1), m.group(2), [('Reaches', m.group(3))]), sec))

D_OLD = ('An approval card shows the exact command, where it runs and what it reaches. Allow runs it once. Always allow this command sits apart from Allow and asks once more: '
         'it allows this exact command for this engine in every project. To explain a denial, type it in the composer.')
D_NEW = ('An approval card shows what the agent wants to do: the exact command (or file or tool) with its kind icon, a Why line when the reason is not the command itself, '
         'and Reaches or Runs in when the approval names an address or a folder. It says Waiting for approval until you decide. The action line is More, Always allow this command, Deny and Allow. '
         'Allow runs it once. Always allow this command sits apart at the left and asks once more: it allows this exact command for this engine in every project. '
         'More holds one item, Cancel, which cancels the run. Deny just declines; to explain a denial, type it in the composer.')


def desc(sec):
    return sec.replace(D_OLD, D_NEW) if D_OLD in sec else sec


run('C approval text', ['approval'], desc)

# shared style (head), after the sweep 7 block
CSS_ANCHOR = '</style>'
CSS_NEW = (
    '/* Engineer approval card: the app\'s pending approval (ApprovalCard.tsx, thread-ask.css). Tokens only, so Light, Dark and Dim follow. */\n'
    '.ask.apr{flex-direction:column;align-items:stretch;justify-content:flex-start;gap:6px;min-width:0}\n'
    '.ask.apr .apr-top{display:flex;align-items:center;gap:10px;margin-bottom:4px}\n'
    '.ask.apr .apr-wait{margin-left:auto;color:var(--t3);font-size:12px;text-align:right}\n'
    '.ask.apr .apr-tg{display:flex;align-items:center;gap:10px;min-width:0;padding:8px 12px;border-radius:10px;background:var(--main);box-shadow:0 0 0 1px var(--line)}\n'
    '.ask.apr .apr-tg .ic{flex:none;color:var(--t3)}\n'
    '.ask.apr .apr-c{min-width:0;font-family:var(--mono);font-variant-ligatures:none;font-size:12px;color:var(--t1);overflow-wrap:anywhere}\n'
    '.ask.apr .apr-kv{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:26px;color:var(--t3);font-size:12px}\n'
    '.ask.apr .apr-kv b{min-width:0;font-weight:400;color:var(--t1);text-align:right;overflow-wrap:anywhere}\n'
    '.ask.apr .apr-kv b.mono{font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px}\n'
    '.ask.apr .apr-line{display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:6px;margin-top:6px}\n'
    '.ask.apr .apr-line .apr-al{margin-right:auto;background:transparent;box-shadow:inset 0 0 0 1px var(--line2)}\n')
if CSS_NEW not in src:
    if src.count(CSS_ANCHOR) != 1:
        sys.exit('css anchor found %d times' % src.count(CSS_ANCHOR))
    src = src.replace(CSS_ANCHOR, CSS_NEW + CSS_ANCHOR)
    CHANGED.setdefault('css', set()).add('head')

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values()) - {'head'})
for k, v in sorted(CHANGED.items()):
    print('%-18s %3d' % (k, len(v)))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
if os.environ.get('APPROVAL_IDS'):
    json.dump(changed_all, open(os.environ['APPROVAL_IDS'], 'w'), indent=1)
