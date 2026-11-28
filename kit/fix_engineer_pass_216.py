#!/usr/bin/env python3
"""Engineer, pass 216: idle compaction as built (I14), warm next turn (I61), Update all re-judged (I38/I39), Remove on the Claude Code page.

Read against the app (origin/main 7d73663d9, via git fetch and git show only; see audit/pass-216-idle-updateall.md for every claim, test title and verdict).

  engineer-designs.html
    s-x-chat-links          redrawn as built (app PR #1933): Never live, On return and Before cache expiry disabled with the reason; Compact idle threads off; labelled Beta;
                            caption names the tests, the rows no test asserts, and says warm next turn (I61) has no control.
    idle-compaction-return  NEW, Planned, after s-x-chat-links: the later design (compaction only on return, only what the thread would compact itself, one muted line with Undo;
                            Before cache expiry rejected).
    updateall-*  (6)        Planned -> Beta (web done, tests named, untested parts said); the "no update feed" note is removed (engine updates do not use the app's update feed);
                            the engine rows follow the service's list order (Claude Code before Codex) in updateall-running and updateall-partial.
    s-x-provider-detail, claude-path-settings-{sdk,cli,host-restarting,host-unavailable,host-mismatch}  the Remove row is gone from the Claude Code page (Claude is a native engine);
    claude-path-settings-{sdk,cli}-narrow  caption only.

Idempotent: does nothing once the pin "Pass 216 (app origin/main 7d73663d9)" is in engineer-designs.html. --out-eng PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed and new sections identical; ids of existing sections and their order stable; the new section sits after s-x-chat-links with a table of contents entry.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


E = open(P_ENG, encoding='utf-8').read()
PIN = 'Pass 216 (app origin/main 7d73663d9)'
if PIN in E:
    print('already applied: nothing to do')
    sys.exit(0)


def sub1(s, old, new):
    assert s.count(old) == 1, (old[:100], s.count(old))
    return s.replace(old, new)


S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S)}
TOC = re.search(r'<nav class="toc".*?</nav>', E, re.S).group(0)


def caption_of(s):
    return re.search(r'<p>.*?</p>', s, re.S)


def set_caption(s, fn):
    cap = caption_of(s)
    return s[:cap.start()] + fn(cap.group(0)) + s[cap.end():]


def with_pin(p):
    assert p.endswith('</p>')
    body = p[:-len('</p>')].rstrip()
    if not body.endswith('.'):
        body += '.'
    return body + ' ' + PIN + '.</p>'


CHANGED = {}
NEW = {}

# ------------------------------------------------------------------------------------------------ I14 / I61: Settings > Chat as built
TIP = 'Planned: compaction spends model usage you did not ask for at that moment'
s = S['s-x-chat-links']
s = sub1(s, '<h2>Settings · Chat: links, idle threads and usage limits</h2>', '<h2>Settings · Chat: links, idle threads and usage limits<span class="sbb-label">Beta</span></h2>')
s = sub1(s, '<div class="srow"><div class="lab2"><b>Compact idle threads</b></div><span class="tgl on"></span></div>',
         '<div class="srow"><div class="lab2"><b>Compact idle threads</b></div><span class="tgl"></span></div>')
OLD_ROW = ('<div class="srow"><div class="lab2"><b>Idle compaction</b><small>When an idle thread is compacted</small></div>'
           '<span class="segx"><span class="on">On return</span><span>Before cache expiry</span><span>Never</span></span></div>')
DIS = 'role="radio" aria-checked="false" aria-disabled="true" title="%s" style="opacity:.45;cursor:default"' % TIP
NEW_ROW = ('<div class="srow"><div class="lab2"><b>Idle compaction</b><small>When an idle thread is compacted. The other two choices are Planned: compaction spends model usage you did not ask for at that moment.</small></div>'
           '<span class="segx" role="radiogroup" aria-label="Idle compaction"><span %s>On return</span><span %s>Before cache expiry</span><span class="on" role="radio" aria-checked="true">Never</span></span></div>' % (DIS, DIS))
s = sub1(s, OLD_ROW, NEW_ROW)


def cap_links(p):
    p = sub1(p, '<p>Where links open, and what happens to idle threads and to threads that hit a usage limit. Search engine is the one the Browser panel’s address bar uses for words that are not addresses: DuckDuckGo (default), Google, Bing, Brave, Kagi or Startpage. Idle compaction is a choice of when: on return, before the cache expires, or never.',
             '<p>Beta, as built (idle compaction: app PR #1933). Where links open, and what happens to idle threads and to threads that hit a usage limit. Search engine is the one the Browser panel’s address bar uses for words that are not addresses: DuckDuckGo (default), Google, Bing, Brave, Kagi, Startpage or Custom…. '
             'Open links from other apps here is on a Mac client only. '
             'Idle compaction: only Never is live. On return and Before cache expiry are disabled, each with the tooltip “' + TIP + '”, and the row’s help line says the same; whatever value is stored, the control reads Never, because nothing compacts. '
             'Compact idle threads is a stored switch that nothing reads (parity I14), off by default, so it does nothing today. '
             'Tests: PreferenceSections.test.tsx “offers Never as the only live idle-compaction choice and says why the other two wait”, “shows Open links from other apps here on a Mac client” and “offers the reference usage-limit defaults with their existing preference keys”; SearchAddress.test.tsx for the search engine select. '
             'No test asserts Open links in or Compact idle threads. The app gives a disabled choice no style of its own, so the browser’s disabled text colour applies; this picture dims it, which is close, not exact. '
             'The later design for On return is idle-compaction-return (Planned). '
             'Warm next turn (parity I61) has no control here: it is off by default and, by ruling, stays off with no control, because Claude runs hooks and starts MCP servers at launch; to be revisited after one real signed-in Claude run.')
    return with_pin(p)


s = set_caption(s, cap_links)
CHANGED['s-x-chat-links'] = s

# ------------------------------------------------------------------------------------------------ I14 later design: the Planned frame
base = S['x-chat-compacting']
stage = base[base.index('<div class="stage">'):base.rindex('</section>')]
stage = sub1(stage, '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>',
             '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">5h</span></div>')
stage = sub1(stage, '<span class="status"><i class="spin" aria-label="Working"></i>Compacting</span>', '')
stage = sub1(stage, '<div class="steps"><div class="step"><i class="spin" aria-label="Working"></i>Compacting · 184k tokens</div></div><span class="t3" style="font-size:12px">Files, the plan and your messages are kept. Older tool output is summarised.</span>',
             '<div class="say">Updated the redirect and the tests. All 48 pass.</div>'
             '<div style="display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>'
             'Summarised the earlier conversation to save usage<span class="t4" aria-hidden="true">·</span>'
             '<span role="button" tabindex="0" aria-label="Undo the summary" style="color:var(--t2);text-decoration:underline;text-underline-offset:2px">Undo</span></div>')
stage = sub1(stage, '<span class="phd">Waiting for compact to finish</span>', '<span class="txt">Now add a test for a path with a query string.</span>')
stage = sub1(stage, '<span class="send" role="button" aria-label="Send message" style="opacity:.35">', '<span class="send" role="button" aria-label="Send message">')
assert 'Compacting' not in stage and stage.count('Summarised the earlier conversation to save usage') == 1
NEW_ID = 'idle-compaction-return'
NEW_TITLE = 'Thread: idle compaction on return'
NEW_CAP = ('Planned, not built: the later design for the Idle compaction choice On return, which the app keeps disabled today (s-x-chat-links). A proposal until the owner decides (parity I14). '
           'Compaction runs only when the person returns to an idle thread, never while nobody is there. It compacts only what the thread would compact on its own at the context limit (x-chat-compacting: files, the plan and your messages are kept, older tool output is summarised), and no more. '
           'Before the next message sends, the thread shows one muted line, “Summarised the earlier conversation to save usage · Undo”, and the person’s draft stays in the composer; Undo puts the earlier conversation back and the message then sends on the full thread. The line is the whole announcement: no dialog and no banner. '
           'Before cache expiry <span class="sbb-label" style="margin-left:2px">Rejected</span>: it would compact in the background with nobody present, spending model usage at a moment the person did not choose, so the later Settings row offers On return and Never only, and Never stays the default. '
           'Sample thread; the sidebar row reads 5h because the thread has been idle.')
NEW[NEW_ID] = (NEW_TITLE, '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s %s.</p>%s</section>' % (NEW_ID, NEW_TITLE, NEW_CAP, PIN, stage))

# ------------------------------------------------------------------------------------------------ I38 / I39: Update all
NOTE_RE = re.compile(r'<span class="sbb-note">The unsigned beta has no update feed:[^<]*</span>')
NOTE_NEW = ('Engine updates do not use the app’s update feed: the latest version comes from the engine’s own driver or the npm registry, so Update all is built in the unsigned beta '
            '(“Updates aren’t set up for this build.” is the app’s own line about Orbyn, not the engines).')
UA = {
    'updateall-confirm': ('Beta, built (parity I39). Tests, ProviderFeedback.test.tsx describe “update all”: “offers update all for two owned engines with newer versions and reports a failure” (the Update all button, the dialog “Update 2 engines?”, each installer command, the Update 2 engines button) and '
                          '“names an engine with no installer as skipped, and Try again runs only the one that failed” (the Skipped sentence). The version arrows and the list order are not asserted.'),
    'updateall-running': ('Beta, built (parity I38, I39: UpdateAll.tsx, UpdateAllView). A row shows what its installer last said, its command when it starts and then its lines (engineUpdates.tsx), and its result as it ends (Updating…, then Updated to the new version under its last line, not drawn here). '
                          'Rows follow the service’s list order, one engine at a time, so Claude Code is first and Codex waits on its current version with no pill. '
                          'Tests: “offers update all for two owned engines with newer versions and reports a failure” asserts the heading “Updating engines”; the rows’ lines and the Updating… pill are not asserted in this view, only for a single engine’s update (ProviderUpdateProgress.test.tsx “shows the installer\'s command and lines while the update runs, and drops them when it finished”), which uses the same store.'),
    'updateall-partial': ('Beta, built (parity I39). Rows follow the service’s list order: Claude Code failed first, then Codex was updated. Tests, ProviderFeedback.test.tsx: “offers update all for two owned engines with newer versions and reports a failure” (the banner “1 of 2 engines couldn’t be updated.” and the service’s reason, which is “claude has an active run or update” there) and '
                          '“names an engine with no installer as skipped, and Try again runs only the one that failed” (“brew: Permission denied” is that test’s sample; only the failed engine is updated again; the banner goes). The “still on 2.1.318” text and the Updated pill are not asserted.'),
    'updateall-offline': ('Beta, built. The banner and its Check again are in ProviderRecheck.test.tsx “updates catalogue rows after repeated checks with unchanged engine status, including offline”. The disabled Update all is `disabled={offline}` in Providers.tsx; no test asserts it.'),
    'updateall-none': ('Beta, built (the table and the missing button). Test: ProviderFeedback.test.tsx “does not offer update all for a single engine or one already current”. The banner “Every engine is up to date” carries its own Planned chip: the app does not draw it.'),
    'updateall-narrow': ('Beta, built; the content is that of updateall-confirm and its two tests. No test measures the 560 px layout (jsdom has no layout), so the widths below are read from the styles.'),
}
for sid, lead in UA.items():
    s = S[sid]
    s = sub1(s, '<span class="sbb-label">Planned</span></h2>', '<span class="sbb-label">Beta</span></h2>')
    assert len(NOTE_RE.findall(s)) == 1, sid

    def fix(p, lead=lead):
        p = NOTE_RE.sub(NOTE_NEW, p)
        p = sub1(p, '<p>', '<p>' + lead + ' ')
        return with_pin(p)
    s = set_caption(s, fix)
    CHANGED[sid] = s

# running: Claude Code first (updating), Codex waiting; partial: Claude Code failed first, then Codex updated
ROW_RE = re.compile(r'<div class="tr" style="grid-template-columns:28px minmax\(0,1fr\) auto auto">(?:(?!</div>).)*</div>', re.S)
s = CHANGED['updateall-running']
rows = ROW_RE.findall(s)
assert len(rows) == 2 and 'Codex' in rows[0] and 'Claude Code' in rows[1] and 'Updating…' in rows[1]
codex_waiting = ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span><span class="pl" style="background:var(--sel);color:var(--t1)">X</span></span>'
                 '<span><b style="font-weight:400;color:var(--t1)">Codex</b><br><small class="t3" style="font-size:12px">0.166.0</small></span>'
                 '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end"></span><span></span></div>')
CHANGED['updateall-running'] = sub1(s, rows[0] + rows[1], rows[1] + codex_waiting)
s = CHANGED['updateall-partial']
rows = ROW_RE.findall(s)
assert len(rows) == 2 and 'Codex' in rows[0] and 'Claude Code' in rows[1] and 'Failed' in rows[1]
CHANGED['updateall-partial'] = sub1(s, rows[0] + rows[1], rows[1] + rows[0])

# ------------------------------------------------------------------------------------------------ the Remove row on the Claude Code page
RM_RE = re.compile(r'<div class="srow"( style="margin-top:12px")?><div class="lab2"><b>Remove</b><small>Removes this engine from Orbyn\. Its sign-in and sessions stay with the engine\.</small></div><span style="color:var\(--red\)">Remove…</span></div>')
RM_NOTE = (' Pass 216: the Claude Code page has no Remove row. ProviderDetail.tsx draws it when `instance !== undefined || engine.tier !== "native"`, and Claude’s driver tier is Native (claude/mod.rs, instances.rs), so the row is gone from this picture; an ACP engine’s page keeps it (s-x-provider-detail-update). '
           'No test asserts its absence on Claude (ProviderModels.test.tsx draws the row with the tier set to acp).')
for sid in ['s-x-provider-detail', 'claude-path-settings-sdk', 'claude-path-settings-cli', 'claude-path-settings-host-restarting',
            'claude-path-settings-host-unavailable', 'claude-path-settings-host-mismatch']:
    s = S[sid]
    assert len(RM_RE.findall(s)) == 1, sid
    s = RM_RE.sub('', s)

    def fix(p, sid=sid):
        if sid == 's-x-provider-detail':
            p = sub1(p, ', and Remove at the end in red. Pass 215', '. Pass 215')
        p = p.replace('The Models and Remove rows are unchanged.', 'The Models row is unchanged.')
        return p[:-len('</p>')] + RM_NOTE + ' ' + PIN + '.</p>'
    CHANGED[sid] = set_caption(s, fix)
for sid in ['claude-path-settings-sdk-narrow', 'claude-path-settings-cli-narrow']:
    s = S[sid]
    assert not RM_RE.search(s), sid

    def fix(p):
        p = sub1(p, 'The Models and Remove rows are unchanged.', 'The Models row is unchanged.')
        return p[:-len('</p>')] + RM_NOTE + ' ' + PIN + '.</p>'
    CHANGED[sid] = set_caption(s, fix)
assert len(CHANGED) == 1 + 6 + 6 + 2, len(CHANGED)

# ------------------------------------------------------------------------------------------------ assemble
out_e = E
for sid, new in CHANGED.items():
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out_e, re.S)
    out_e = out_e[:m.start()] + new + out_e[m.end():]
m = re.search(r'<section id="s-x-chat-links">.*?</section>', out_e, re.S)
out_e = out_e[:m.end()] + NEW[NEW_ID][1] + out_e[m.end():]
link = re.search(r'<a href="#s-x-chat-links">[^<]*</a>', TOC)
toc = TOC[:link.end()] + '<a href="#%s">%s</a>' % (NEW_ID, NEW_TITLE) + TOC[link.end():]
assert out_e.count(TOC) == 1
out_e = out_e.replace(TOC, toc)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text):
    text = re.sub(r'<nav class="toc".*?</nav>', '', text, flags=re.S)
    return re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S))


a, b = sections(E), sections(out_e)
assert imbalance(out_e) == imbalance(E) == (0, 0), (imbalance(out_e), imbalance(E))
assert sorted(set(b) - set(a)) == [NEW_ID] and set(a) <= set(b)
assert [i for i in b if i in a] == list(a), 'order of existing sections changed'
assert sorted(i for i in a if a[i] != b[i]) == sorted(CHANGED)
assert outside(E) == outside(out_e), 'bytes outside the changed and new sections differ'
new_toc = re.search(r'<nav class="toc".*?</nav>', out_e, re.S).group(0)
assert new_toc.replace('<a href="#%s">%s</a>' % (NEW_ID, NEW_TITLE), '') == TOC, 'the table of contents changed beyond the new entry'
keys = list(b)
assert keys[keys.index('s-x-chat-links') + 1] == NEW_ID
assert new_toc.count('<a href="#%s">' % NEW_ID) == 1
assert imbalance(b[NEW_ID]) == (0, 0) and b[NEW_ID].count('<div class="stage">') == 1 and b[NEW_ID].count('class="app ') == 1
assert re.findall(r'sbb-label[^>]*>([^<]*)', b[NEW_ID]) == ['Planned', 'Rejected']
for i in CHANGED:
    assert imbalance(b[i]) == (0, 0), i
    assert b[i].count(PIN) == 1, i
# the as-built row
c = b['s-x-chat-links']
assert re.findall(r'sbb-label">([^<]*)', c) == ['Beta']
assert c.count('aria-disabled="true"') == 2 and c.count('role="radio" aria-checked="true">Never</span>') == 1 and '<span class="on">On return</span>' not in c
assert '<b>Compact idle threads</b></div><span class="tgl"></span>' in c
assert 'Beta' in c and 'warm' not in re.sub(r'<p>.*?</p>', '', c, flags=re.S).lower()
assert 'Warm next turn' in caption_of(c).group(0)
# Update all
for i in UA:
    assert re.findall(r'sbb-label">([^<]*)', b[i]) == ['Beta'], i
    assert 'no update feed' not in b[i] and 'sbb-note' not in b[i], i
assert re.search(r'Updating engines.*?Claude Code.*?Updating….*?Codex', re.sub(r'<[^>]+>', ' ', b['updateall-running']), re.S)
assert re.search(r'couldn’t be updated.*?Claude Code.*?Failed.*?Codex.*?Updated', re.sub(r'<[^>]+>', ' ', b['updateall-partial']), re.S)
assert b['updateall-none'].count('st planned') >= 1 or 'Planned</span>' in b['updateall-none'][b['updateall-none'].index('<div class="stage">'):]
# Remove
for i in ['s-x-provider-detail', 'claude-path-settings-sdk', 'claude-path-settings-cli', 'claude-path-settings-host-restarting', 'claude-path-settings-host-unavailable', 'claude-path-settings-host-mismatch']:
    assert '<b>Remove</b>' not in b[i], i
assert '<b>Remove</b>' in b['s-x-provider-detail-update'] and b['s-x-provider-detail-update'] == a['s-x-provider-detail-update']

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out_e)
print('new (1): %s' % NEW_ID)
print('changed (%d): %s' % (len(CHANGED), ', '.join(CHANGED)))
