#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 355: four frames labelled Planned whose feature is built are redrawn to the build (tc-denied, tc-fetch, x-chat-context -> Beta; x-chat-code stays Planned). Idempotent; --dry-run; --out-page1/--out-page2."""
import hashlib, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 355 (app origin/main e306c7492).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))

def rd(p):
    with open(p, encoding='utf-8', newline='') as f: return f.read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad.append(t)
def bad(x): b=Bal(); b.feed(x); return len(b.bad)+len(b.st)
def dups(x):
    ids=re.findall(r'\sid="([^"]+)"',x); return {i for i in ids if ids.count(i)>1}
def fail(m): print('Pass 355: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)
def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

PL = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
BE = '<span class="st beta" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Beta</span>'
LABELS = ('Needs owner decision: ',)

def caption(sec, fid, text, keep_label):
    """Replace the whole caption: the old label is kept only when the frame stays Planned."""
    a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
    old = sec[a:pe]
    label = next((l for l in LABELS if old.startswith(l)), None)
    if label is None: fail(fid + ': no label to replace')
    return sec[:a] + (label if keep_label else '') + text + sec[pe:]

def cut_div(sec, marker, size, sha, fid):
    if sec.count(marker) != 1: fail('%s: marker %r found %d times' % (fid, marker[:60], sec.count(marker)))
    a = sec.index(marker); d = 0; e = None
    for m in re.finditer(r'<div\b|</div>', sec[a:]):
        d += 1 if m.group(0) == '<div' else -1
        if d == 0: e = a + m.end(); break
    blk = sec[a:e]
    if len(blk) != size or hashlib.sha1(blk.encode()).hexdigest() != sha: fail(fid + ': block to replace has changed')
    return a, e

def ic(name): return '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % name

# ---------------------------------------------------------------- tc-denied
APPROVAL = ('<div class="ask apr" role="article" aria-label="Push the fix so CI runs on it">'
  '<div class="apr-top"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span class="apr-wait">Waiting for approval</span></div>'
  '<div class="apr-tg">' + ic('term') + '<span class="apr-c">git push origin fix/login</span></div>'
  '<div class="apr-kv"><span>Why</span><b>Push the fix so CI runs on it</b></div>'
  '<div class="apr-kv"><span>Reaches</span><b class="mono">github.com</b></div>'
  '<div class="apr-kv"><span>Runs in</span><b class="mono">~/orbyn-engineering</b></div>'
  '<div class="apr-line"><span class="ghost" role="button" aria-haspopup="menu">More</span><span class="ghost apr-al" role="button">Always allow this command</span><span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div></div>')
DEN_CAP = ('Built in the app (web/src/features/thread/ApprovalCard.tsx, tests in ApprovalCard.test.tsx and App.test.tsx). '
  'A command the mode will not run on its own waits as an approval card in the thread, after the trail, not as a row inside it. '
  'The card says Needs you · command and Waiting for approval, with no timer, then the command with its terminal icon, a Why line when the service’s summary is not the command itself, '
  'Reaches for an address and Runs in for a folder, then More, Always allow this command, Deny and Allow. '
  'Allow runs it now. Always allow this command sits apart and asks once more. Deny tells the agent no. '
  'More holds one item, Cancel, which cancels the run. The thread’s row in the left bar shows the amber dot and the word Approval; the thread header says Waiting for you. '
  'Tests by title, ApprovalCard.test.tsx: ‘shows what it would run’ (the command text and Waiting for approval), ‘Allow sends allow=true’, ‘Deny sends allow=false’, '
  '‘asks once before always allowing, and Cancel sends nothing’ (the Always allow this command button, its accessible description and its confirm dialog), ‘freezes options while a decision is pending’, '
  '‘says so when another decision already won’ and ‘offers no decisions on a closed approval’; App.test.tsx: ‘renders a thread’s log, tool calls and pending approval’ (the card as an article named by its summary, and the thread’s Approval state). '
  'No test asserts the Needs you · command label, the Why, Reaches or Runs in lines, the More menu, the left bar row’s word Approval or the header’s Waiting for you chip. '
  'Not for the beta: the earlier drawing of the command inside a Waiting for you trail row with a $ line and a folder footer, and the sentence naming Supervised mode as the reason; the card never says which mode stopped the command. ')

# ---------------------------------------------------------------- tc-fetch
FET_CAP = ('Built in the app (web/src/features/thread/trail/blocks/RemoteBlocks.tsx, fetchBlock). A fetch leads with the host name, not the page title: the row reads Fetched and the host with its time, '
  'and the opened block has a globe and the host, one URL line, the text the tool returned as plain text, then the footer with the time, Open in Browser (only for an http or https address), Copy link and Raw result. '
  'Tests by title, ToolTrail.test.tsx: ‘opens a fetched page in the Browser only for an http or https address’ (the Open in Browser button is there for https and absent for file, javascript and chrome addresses), '
  '‘groups several searches, MCP calls or fetches into one counted row’, ‘says in the group row that a fetch ended without a result, and does not mark the row failed’ and ‘a page fetch: the highlights match the count’ (find in the thread); '
  'toolCalls.test.ts: ‘labels each kind with its own verb, object and note’ (Fetched, then the host, no note). '
  'No test opens a fetch block to read its header or URL line, clicks Copy link, or opens Raw result on a fetch (‘opens the call’s raw result from the footer, on every kind that has one’ opens it on a command only). '
  'Not for the beta: the page title in the row and in the block, the Status and Size lines (the app keeps neither for a fetch), the GET word in the footer, and the rule that only a short excerpt is kept in the thread (the app shows the result text it was given). ')

# ---------------------------------------------------------------- x-chat-code
CODE_CAP = ('Built in the app (web/src/features/content/code/CodeBlock.tsx): a fenced code block has a header with the language as written in the fence, a line wrap toggle and a Copy code button, '
  'and the code below it with highlighted tokens and no line numbers. Copying turns the button into a check mark and its label into Copied for about a second and a half; there is no word Copied beside it. '
  'The header’s buttons show on hover or focus. The only test that reads a code block is web/e2e/workspace.spec.ts ‘code blocks get a language header and highlighted tokens’ (the first header says rust and the code has coloured token spans). '
  'No test presses Copy code, reads Copied or toggles line wrap, so this frame stays Planned. '
  'Not for the beta: the file name in the header, the line count, Apply to file, line numbers, and the fold with Show 31 more lines (the app shows the whole block). ')

# ---------------------------------------------------------------- x-chat-context
CTX_CAP = ('Built in the app (web/src/features/thread/composer/ComposerExtras.tsx, ContextMeter and CompactOffer; composer/compactOffer.ts). '
  'The composer bar shows a small ring with the percent beside it as soon as the engine has reported usage, at any fill level, in the same muted ink; it never turns amber or red. '
  'When the engine lists /compact the ring is a button that sends /compact, and a refusal is read out in its label; otherwise it is a plain image. Its label reads Context 86% used, 172k of 200k tokens. '
  'It is on by default and Settings › Labs › Legacy › Context window indicator turns it off (useUi contextMeter). '
  'The chip above the composer is a separate offer (B54): coming back to an idle Claude thread after its prompt cache expired, it says This thread’s prompt cache has expired. Compact it before the next turn? with Compact and Dismiss. '
  'Tests by title, ComposerExtras.test.tsx: ‘names the share, rounds token counts and clamps a report over the window at 100%’, ‘offers Compact only when the engine lists it, and reports a refused compact’, '
  '‘compacts on press, is disabled while the thread is busy, and asks for the thread after a success’, ‘waits for the kept usage report before deciding, then offers and dismisses for this visit’, '
  '‘compacts, dims while the run starts, dismisses on success and refreshes the thread’ and ‘keeps the offer and explains a failed compact’; compactOffer.test.ts: ‘offers compaction when a Claude thread is returned to after the cache expired’. '
  'No test asserts the setting’s default or the ring’s colour. '
  'Not for the beta: the 80 percent threshold, the line past 90 percent that offers Compact now, its Not now button and the 184k of 200k bar; the app’s meter has no threshold and the chip depends on the cache, not on how full the window is. '
  'The frame draws the ring and the chip together only to show both. ')
RING = ('<span class="ctxm" role="button" aria-label="Context 86% used, 172k of 200k tokens. Compact the conversation" title="Context 86% used, 172k of 200k tokens. Compact the conversation" '
  'style="display:inline-flex;align-items:center;gap:4px;margin-left:auto;margin-right:4px;color:var(--t3);font-size:11.5px;font-variant-numeric:tabular-nums">'
  '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" style="rotate:-90deg;flex:none">'
  '<circle cx="12" cy="12" r="9.75" pathLength="100" fill="none" stroke="currentColor" stroke-opacity=".24" stroke-width="3"/>'
  '<circle cx="12" cy="12" r="9.75" pathLength="100" stroke-dasharray="86 100" fill="none" stroke="currentColor" stroke-opacity=".72" stroke-width="3" stroke-linecap="round"/></svg>'
  '<span aria-hidden="true">86%</span></span>')
CHIP = ('<div class="compact-offer" role="status" style="display:flex;align-items:center;gap:8px;margin-bottom:6px;padding:6px 10px;border-radius:10px;background:var(--raise);box-shadow:inset 0 0 0 1px var(--line);font-size:12px;color:var(--t2)">'
  '<span style="flex:1;min-width:0">This thread\'s prompt cache has expired. Compact it before the next turn?</span>'
  '<span class="ghost sm" role="button" aria-label="Compact">Compact</span>'
  '<span class="icb" role="button" aria-label="Dismiss compact offer">' + ic('x') + '</span></div>')

def edit(sec, fid):
    if fid == 'tc-denied':
        a, e = cut_div(sec, '<div class="tg"><div class="tcr s-warn is-open"', 2057, 'e7a21fcd79d77b3a769f5de7ea5d27ba756af51b', fid)
        if sec[e:e+6] != '</div>': fail(fid + ': the trail container does not close after the block')
        sec = sec[:a] + '</div>' + APPROVAL + sec[e+6:]
        sec = rep(sec, '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span></div>',
                  '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n" style="display:inline-flex;align-items:center;gap:5px;color:var(--amber-text)"><span class="dot amber"></span>Approval</span></div>', fid)
        sec = rep(sec, PL, BE, fid)
        return caption(sec, fid, DEN_CAP, False)
    if fid == 'tc-fetch':
        sec = rep(sec, 'aria-label="Fetched cheatsheetseries.owasp.org · “Unvalidated redirects and forwards” 1.1s"', 'aria-label="Fetched cheatsheetseries.owasp.org 1.1s"', fid)
        sec = rep(sec, '<span class="tln">· “Unvalidated redirects and forwards”</span>', '', fid)
        sec = rep(sec, '<span class="cx sans"><b style="font-weight:500">Unvalidated redirects and forwards cheat sheet</b></span>', '<span class="cx">cheatsheetseries.owasp.org</span>', fid)
        sec = rep(sec, '<b>Status</b><span>200 OK</span><b>Size</b><span>48 kB · text/html</span>', '', fid)
        sec = rep(sec, '<span class="tfm">GET <span class="t4">·</span> 1.1s</span>', '<span class="tfm">1.1s</span>', fid)
        sec = rep(sec, '<span class="bt" role="button" aria-label="Raw result"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span class="t">Raw result</span></span>',
                  '<span class="bt" role="button" aria-label="Raw result"><span class="t">Raw result</span></span>', fid)
        sec = rep(sec, '<h2>Web fetch, with the page title<', '<h2>Web fetch, with the host name<', fid)
        sec = rep(sec, PL, BE, fid)
        return caption(sec, fid, FET_CAP, False)
    if fid == 'x-chat-code':
        old_head = ('<span class="mono t2">auth/redirect.ts</span><span class="t4" style="font-size:11.5px">TypeScript · 38 lines</span><span style="margin-left:auto;display:flex;align-items:center;gap:4px">'
                    '<span class="pillx"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>Copied</span><span class="icb" role="button" aria-label="Copy code"><svg class="ic sm" aria-hidden="true"><use href="#i-copy"/></svg></span>'
                    '<span class="icb" role="button" aria-label="Apply to file"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg></span></span>')
        wrap = ('<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
                '<line x1="3" x2="21" y1="6" y2="6"/><path d="M3 12h15a3 3 0 1 1 0 6h-4"/><polyline points="16 16 14 18 16 20"/><line x1="3" x2="10" y1="18" y2="18"/></svg>')
        new_head = ('<span class="t3" style="font-size:11.5px">typescript</span><span style="margin-left:auto;display:flex;align-items:center;gap:4px">'
                    '<span class="icb" role="button" aria-label="Enable line wrap" aria-pressed="false">' + wrap + '</span>'
                    '<span class="icb" role="button" aria-label="Copied">' + ic('check') + '</span></span>')
        sec = rep(sec, old_head, new_head, fid)
        sec = rep(sec, 'padding:6px 8px 6px 12px;border-bottom:1px solid var(--line);background:var(--raise)', 'padding:6px 6px 0 12px', fid)
        for n in range(1, 8): sec = rep(sec, '<i>%d</i>' % n, '', fid)
        sec = rep(sec, '<div class="src">', '<div class="src" style="padding:10px 14px">', fid)
        sec = rep(sec, '<div style="border-top:1px solid var(--line);padding:6px 12px;display:flex;align-items:center;gap:8px" class="t3"><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>Show 31 more lines</div>', '', fid)
        return caption(sec, fid, CODE_CAP, True)
    if fid == 'x-chat-context':
        card = ('<div class="card" style="flex-direction:row;align-items:center;gap:12px;"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
                '<span class="t2">Context is 92% full. Compact to keep going without losing the thread.</span><span style="margin-left:auto;display:flex;gap:6px"><span class="ghost">Not now</span><span class="ghost">Compact now</span></span></div>')
        sec = rep(sec, card, '', fid)
        bar = ('<div style="display:flex;align-items:center;gap:10px;color:var(--t3);font-size:11.5px"><span style="flex:1;height:3px;border-radius:2px;background:var(--raise);overflow:hidden">'
               '<i style="display:block;width:92%;height:100%;background:var(--t2)"></i></span>184k of 200k tokens</div>')
        sec = rep(sec, bar, CHIP, fid)
        sec = rep(sec, '<span class="pick">Opus 5.5<svg', RING + '<span class="pick">Opus 5.5<svg', fid)
        sec = rep(sec, PL, BE, fid)
        return caption(sec, fid, CTX_CAP, False)
    fail('no edit for ' + fid)
IDS = ['tc-denied', 'tc-fetch', 'x-chat-code', 'x-chat-context']
NAV_OLD = '<a href="#tc-fetch">Web fetch, with the page title</a>'
NAV_NEW = '<a href="#tc-fetch">Web fetch, with the host name</a>'

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
        if fid == 'tc-fetch':
            if pages[p].count(NAV_OLD) != 1: fail('tc-fetch: expected one index link, found %d' % pages[p].count(NAV_OLD))
            pages[p] = pages[p].replace(NAV_OLD, NAV_NEW)
    if done == len(IDS): print('Pass 355: already applied'); return
    if done: fail('partly applied')
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) >= 16600000: fail('size guard')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
