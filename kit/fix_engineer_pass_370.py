#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 370: Worktrees cleanup rules (app pull request #2457, service side only). Four new Planned frames on page 2:
s-x-worktrees-cleanup-rules, -narrow, -days-error and s-x-worktrees-delete-reasons. The app shell, Settings nav, Worktrees page, scope bar, row and
dialog markup are cloned from s-x-worktrees-cleanup and s-x-worktrees-delete on page 1 (read only; page 1 is not changed). Each new section goes
after the last Settings frame on page 2 and gets a table of contents entry. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 370 (app origin/main 3f649bebe).'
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
def fail(m): print('Pass 370: '+m); sys.exit(1)
def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
def section(t, i):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(i), t, re.S))
    if len(ms) != 1: fail('expected one section %s, found %d' % (i, len(ms)))
    return ms[0]

IDS = ['s-x-worktrees-cleanup-rules', 's-x-worktrees-cleanup-rules-narrow', 's-x-worktrees-cleanup-rules-days-error', 's-x-worktrees-delete-reasons']
TITLES = {
    IDS[0]: 'Settings · Worktrees: cleanup rules',
    IDS[1]: 'Settings · Worktrees: cleanup rules in a narrow window',
    IDS[2]: 'Settings · Worktrees: cleanup rules, days out of range',
    IDS[3]: 'Settings · Worktrees: delete worktrees, with the reason for each',
}
WAIT = 'Waits on an app PR: orbyn-engineering #2457 is the service side, the web form is not built. '
CAPS = {
    IDS[0]: WAIT + 'Each project now has three cleanup rules. Settled removes a worktree some days after its thread settled. Merged removes it some days after its work is merged into the branch the project’s folder has checked out; this is checked with Git on this device only, and a squash merge does not count. Unchanged removes a worktree nobody did anything in since it was made. Each rule has its own Off or On select and, when On, its own Days field (a whole number from 0 to 3650); a rule is Off until it is set. The project row picks Off, Custom or Inherit. Custom shows the three rules to edit, Inherit shows the three values it takes from This Mac in muted text that can’t be edited (Settled can come from the older single setting, so it may show days; Merged and Unchanged have no older setting and show the environment’s Custom value, else Off; if This Mac’s cleanup is Off, all three read Off), and Off hides the rules. A rule left Off is stored as no value. 0 days means right after the thread settles. Merged and Unchanged never fall back to the old single setting. Sample data: project names and days are examples. ',
    IDS[1]: WAIT + 'The same page in a 640 px wide window. The app’s left bar is hidden (the title bar keeps the sidebar toggle, Back and Forward) and the settings list stays on the left, so the content column is narrow: each rule row stacks its controls under its name and helper line instead of sitting beside them. Sample data: project names and days are examples. ',
    IDS[2]: WAIT + 'The Merged Days field holds 4000. The field gets a red border and a red line under it, “Enter a whole number from 0 to 3650.”, and nothing is saved while the value is out of range: the other rules and the other projects stay as they were. The line is the same red alert line the other Settings pages use under a field. Sample data: project names and days are examples. ',
    IDS[3]: WAIT + 'Delete settled worktrees now lists the worktrees under their project and puts the reason on the right of each name in muted text: “Settled over 7 days ago”, “Merged into main” (the branch the project’s folder has checked out) or “Unchanged since it was made”. The title drops the word settled, “Delete 4 worktrees?”, because the reasons now differ. The red button names the count, Cancel has focus, and the worktree with uncommitted changes is still shown as kept. Sample data: project names, worktree names and days are examples. ',
}

SEL = lambda text, mn=74: '<span class="sel" style="min-width:%dpx;justify-content:space-between">%s<svg class="ic sm"><use href="#i-down"/></svg></span>' % (mn, text)
INH = lambda title: '<span class="inh" title="%s" aria-label="%s"><svg class="ic sm"><use href="#i-layers"/></svg></span>' % (title, title)
def numin(v, err=False):
    box = '<span class="box" style="border-color:var(--red)" aria-invalid="true">%s</span>' % v if err else '<span class="box">%s</span>' % v
    return '<span class="numin">%s<span class="t3">days</span></span>' % box
FLEX = 'display:inline-flex;align-items:center;gap:10px'
ALERT = '<div role="alert" style="color:var(--red);font-size:12px;margin-top:6px">Enter a whole number from 0 to 3650.</div>'
HELP = {
    'Settled': None,
    'Merged': 'Needs the work merged into main with Git. A squash merge does not count.',
    'Unchanged': 'Nothing was done in the worktree since it was made.',
}

def project_row(name, policy, note, narrow):
    cols = 'minmax(0,1fr) auto' if narrow else 'minmax(0,1fr) 270px'
    ttl = {'Custom': 'Set for this project', 'Inherit': 'Inherited from This Mac', 'Off': 'Off for this project'}[policy]
    right = '<span style="%s">%s%s%s</span>' % (FLEX, INH(ttl), SEL(policy, 90), '<span class="t3">%s</span>' % note if note else '')
    return '<div class="tr" style="grid-template-columns:%s"><span>%s</span><span>%s</span></div>' % (cols, name, right)

def rule_row(rule, on, days, narrow, err=False, muted=False, static=None):
    help_ = HELP[rule]
    lab = '<span style="display:flex;flex-direction:column;gap:1px;padding-left:%dpx"><span class="%s">%s</span>%s</span>' % (
        0 if narrow else 22, 't3' if muted else 't2', rule, '<span class="t3" style="font-size:12px">%s</span>' % help_ if help_ else '')
    if muted:
        ctl = '<span class="t3">%s</span>' % static
    else:
        ctl = '<span style="display:flex;flex-direction:column;align-items:%s"><span style="%s">%s%s</span>%s</span>' % (
            'flex-start' if narrow else 'flex-start', FLEX, SEL('On' if on else 'Off'), numin(days, err) if on else '', ALERT if err else '')
    if narrow:
        return '<div class="tr" style="grid-template-columns:minmax(0,1fr);gap:6px;padding:8px 4px 8px 22px;align-items:start">%s%s</div>' % (lab, ctl)
    return '<div class="tr" style="grid-template-columns:minmax(0,1fr) 270px;padding-top:6px;padding-bottom:6px;align-items:start">%s%s</div>' % (lab, ctl)

def table(narrow, err=False):
    h = ('<div class="tr h" style="grid-template-columns:minmax(0,1fr)"><span>Project and cleanup rules</span></div>' if narrow else
         '<div class="tr h" style="grid-template-columns:minmax(0,1fr) 270px"><span>Project and cleanup rules</span><span>Automatic worktree cleanup</span></div>')
    rows = [h, project_row('orbyn-engineering', 'Custom', '', narrow),
            rule_row('Settled', True, 7, narrow), rule_row('Merged', True, 4000 if err else 3, narrow, err=err), rule_row('Unchanged', False, 0, narrow),
            project_row('orbyn-planner', 'Inherit', 'from This Mac', narrow),
            rule_row('Settled', 0, 0, narrow, muted=True, static='14 days'), rule_row('Merged', 0, 0, narrow, muted=True, static='Off'), rule_row('Unchanged', 0, 0, narrow, muted=True, static='Off'),
            project_row('orbyn-engine', 'Off', '', narrow)]
    note = '<div class="t3" style="font-size:12px;padding:8px 4px 0">Each rule counts its days from when the thread settled. 0 removes a worktree right after its thread settles.</div>'
    return '<div class="tbl">' + ''.join(rows) + '</div>' + note

def reasons_card():
    def w(n, r): return '<div class="kv" style="padding-left:12px"><span style="color:var(--t1)">%s</span><b style="color:var(--t3)">%s</b></div>' % (n, r)
    return ('<div class="card" style="gap:4px"><div class="kv"><span>orbyn-engineering</span></div>' + w('design-shell', 'Settled over 7 days ago') +
            w('fix-login', 'Merged into main') + w('icon-picker', 'Unchanged since it was made') +
            '<div class="kv"><span>orbyn-planner</span></div>' + w('calendar-feed', 'Settled over 14 days ago') +
            '<div class="kv"><span>Kept</span><b>1 with uncommitted changes</b></div></div>')

def build(p1):
    c = section(p1, 's-x-worktrees-cleanup').group(0)
    d = section(p1, 's-x-worktrees-delete').group(0)
    scope_a = c.index('<div class="scopebar"'); tbl_a = c.index('<div class="tbl">')
    pre = c[c.index('<div class="stage">'):scope_a]
    scope = c[scope_a:tbl_a]
    srow_a = c.index('<div class="srow"'); srow_end = c.index('Delete…</span></div>', srow_a) + len('Delete…</span></div>')
    srow = c[srow_a:srow_end]; tail = c[srow_end:].rsplit('</section>', 1)[0]
    srow = rep(srow, 'Removes 4 settled worktrees (2.1 GB) from disk.', 'Removes 4 worktrees that match a cleanup rule (2.1 GB) from disk.', 'srow')
    # the delete frame must be the same page behind its dialog; take its tail (the dialog) after the same row
    ds_end = d.index('Delete…</span></div>') + len('Delete…</span></div>'); dtail = d[ds_end:].rsplit('</section>', 1)[0]
    dlg_a = dtail.index('<div class="scrim">'); body_close = dtail[:dlg_a]; dlg = dtail[dlg_a:]
    if tail[:len(body_close)] != body_close: fail('delete tail differs from cleanup tail')
    # dialog: new title and reasons, same buttons
    dlg = rep(dlg, '<h4>Delete 4 settled worktrees?</h4>', '<h4>Delete 4 worktrees?</h4>', 'dlg')
    card_a = dlg.index('<div class="card"'); card_b = dlg.index('<div class="acts">')
    dlg = dlg[:card_a] + reasons_card() + dlg[card_b:]
    dlg = rep(dlg, '<div class="dlg" style="width:480px">', '<div class="dlg" style="width:500px">', 'dlg')
    wide_tail = tail
    # narrow shell
    npre = pre
    npre = rep(npre, '<div class="app uni has-side" style="height:784px">', '<div class="app uni has-side collapsed" style="width:640px;height:960px">', 'narrow')
    npre = rep(npre, 'aria-label="Hide sidebar"', 'aria-label="Show sidebar"', 'narrow')
    npre = rep(npre, 'grid-template-columns:224px minmax(0,1fr)', 'grid-template-columns:minmax(0,1fr)', 'narrow')
    a = npre.index('<aside class="side">'); b = npre.index('</aside>') + len('</aside>')
    npre = npre[:a] + npre[b:]
    out = {}
    def sec(i, stage):
        return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p>%s</section>' % (i, TITLES[i], CAPS[i] + PIN, stage)
    out[IDS[0]] = sec(IDS[0], pre + scope + table(False) + srow + wide_tail)
    out[IDS[1]] = sec(IDS[1], npre + scope + table(True) + srow + wide_tail)
    out[IDS[2]] = sec(IDS[2], pre + scope + table(False, err=True) + srow + wide_tail)
    # dialog goes inside the app, after </main></div>: the delete frame's own tail layout
    out[IDS[3]] = sec(IDS[3], pre + scope + table(False) + srow + dtail[:dlg_a] + dlg)
    return out

def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    t2 = pages[P2]
    have = [i for i in IDS if '<section id="%s">' % i in t2]
    if len(have) == len(IDS) and all(PIN in section(t2, i).group(0) for i in IDS): print('Pass 370: already applied'); return
    if have: fail('partly applied: ' + ', '.join(have))
    new = build(pages[P1])
    heads = [(m.group(1), m) for m in re.finditer(r'<section id="([^"]+)"><h2>([^<]*)', t2) if m.group(2).startswith('Settings ·')]
    anchor = heads[-1][0]
    am = section(t2, anchor)
    ins = ''.join(new[i] for i in IDS)
    t2 = t2[:am.end()] + ins + t2[am.end():]
    toc = re.search(r'<nav class="toc".*?</nav>', t2, re.S)
    link = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(anchor), toc.group(0))
    if not link: fail('anchor %s has no table of contents entry' % anchor)
    entries = ''.join('<a href="#%s">%s</a>' % (i, TITLES[i]) for i in IDS)
    ntoc = toc.group(0)[:link.end()] + entries + toc.group(0)[link.end():]
    t2 = t2[:toc.start()] + ntoc + t2[toc.end():]
    pages[P2] = t2
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) >= 16600000: fail('size guard')
    print('after', anchor)
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
