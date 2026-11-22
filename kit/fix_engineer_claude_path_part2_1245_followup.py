#!/usr/bin/env python3
"""Follow-up to fix_engineer_claude_path_part2_1245.py (code decides).
1. enginehost-thread-send-disabled and its narrow twin: the can't-send line is .eh-line in the app (enginehost.css:45), red text on the red soft background, radius-xl (16).
   The frames drew the text in the page colour and a 12 px radius; it now reads red like the new Claude frames.
2. enginehost-picker-missing: the sentence prints the engine name (gaps.ts:40), so Claude reads "the Claude Code SDK" (gaps.test.ts:17).
3. enginehost-picker-narrow drew a shortened sentence; it now draws the code's whole sentence (list +30 px, app +30 px) and the same sample note.
Idempotent; a second run changes nothing. Bytes outside these three sections stay identical."""
import re, sys
P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
OLD = 'padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;margin:0 28px 8px;max-width:660px"><svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;width:14px;height:14px;color:var(--red)">'
NEW = 'padding:10px 14px;border-radius:16px;background:var(--red-bg);color:var(--red);font-size:13px;margin:0 28px 8px;max-width:660px"><svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;width:14px;height:14px;color:var(--red)">'
CAP_OLD = 'This build does not include the Claude SDK. Claude Code runs'
CAP_NEW = 'This build does not include the Claude Code SDK. Claude Code runs'
CAPTION_OLD = 'Claude’s SDK section shows the SDK-missing row in place of its models, with the sentence as drawn here and no chip'
CAPTION_ADD = ' The sentence prints the engine’s name, so Claude reads “the Claude Code SDK” (gaps.ts:40; gaps.test.ts:17).'
SAMPLE = ' (a sample)'
changed = []
def edit(sid, fn):
    global s
    m = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)); assert len(m) == 1, sid
    old = m[0].group(0); new = fn(old)
    if new != old:
        s = s[:m[0].start()] + new + s[m[0].end():]; changed.append(sid)
def line(t):
    if NEW in t: return t
    assert t.count(OLD) == 1; return t.replace(OLD, NEW)
for sid in ('enginehost-thread-send-disabled', 'enginehost-thread-send-disabled-narrow'): edit(sid, line)
def miss(t):
    if CAP_NEW in t: return t
    assert t.count(CAP_OLD) == 1 and t.count(CAPTION_OLD) == 1
    t = t.replace(CAP_OLD, CAP_NEW)
    i = t.index('the host chip, Not used, is a sample, since the core sends no sdk_missing field today.')
    return t[:i] + 'the host chip, Not used, is a sample, since the core sends no sdk_missing state yet.' + CAPTION_ADD + t[i + len('the host chip, Not used, is a sample, since the core sends no sdk_missing field today.'):]
edit('enginehost-picker-missing', miss)
def narrow(t):
    if 'Runs through its claude program.' not in t: return t
    assert t.count('<small style="white-space:normal;overflow:visible;text-overflow:clip">Runs through its claude program.</small>') == 1
    t = t.replace('>Runs through its claude program.</small>', '>This build does not include the Claude Code SDK. Claude Code runs through its claude program.</small>')
    assert t.count('style="width:640px;height:1083px"') == 1 and t.count('<div class="mpl top" style="height:643px">') == 1
    t = t.replace('style="width:640px;height:1083px"', 'style="width:640px;height:1113px"').replace('<div class="mpl top" style="height:643px">', '<div class="mpl top" style="height:673px">')
    t = t.replace('the host chip, Not used, is a sample, since the core sends no sdk_missing field today.', 'the host chip, Not used, is a sample, since the core sends no sdk_missing state yet. The sentence is the code’s, with the engine’s name (gaps.ts:40).')
    return t
edit('enginehost-picker-narrow', narrow)
if not changed: print('already applied: nothing to do'); sys.exit(0)
open(P, 'w', encoding='utf-8').write(s); print('changed', changed)
