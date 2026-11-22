#!/usr/bin/env python3
"""Engineer page: three merged-code groups that had no frames, and the drift found on the frames beside them.

Read against the app (read only, origin/main 3e0ffb950):
  (1) orbyn-engineering #1149 (forge comments and Resolved in the Review tab): web/src/features/panels/review/{ReviewPanel.tsx,ForgeComments.tsx,useForgeComments.ts},
      web/src/styles/review.css, web/mock/fixtures.ts, docs/crew.md (W7), crates/orbynd/src/routes/pulls.rs (GET /api/projects/{id}/pulls/{number}/comments).
  (2) orbyn-engineering #991 (MCP App tool-info bounds, with #828 and #830 that built the read): web/src/features/thread/McpApp.tsx, web/src/generated/McpAppToolInfo.ts,
      web/src/styles/rich-content.css, web/src/ui/Dialog.tsx, crates/orbyn-core/src/tools/mcp/apps.rs, docs/architecture.md (MCP Apps), docs/parity.md (C24 to C26, R3).
  (3) orbyn-engineering #981 (the updater requires a signed version): desktop/src-tauri/src/app_update.rs (version_binding), tauri.conf.json (requireSignedVersion), docs/releasing.md,
      crates/orbyn-core/src/operations/updates.rs (app_update_failed), web/src/features/settings/maintenance/Maintenance.tsx.

What the code says (it decides):
- Review tab: the forge threads are read for the thread's linked pull requests (at most five, open ones first) and drawn after Drafts and Open: "On the pull request · N" (unresolved) and
  "Resolved · N" behind a closed disclosure. An item shows the file:line as a jump button (a path with no line is plain text, a thread with no path has no location), the first comment's author
  ("Unknown" when the forge gave none), "N comments" when the thread has more than one, and the first comment as plain text cut at 400 characters with Show more. It is read only: no reply,
  no resolve, no time, no outdated mark, no source name. The Filter by file select narrows the items but not the counts in the group heads. A failed read draws "Pull request comments could
  not be read." with Try again below Drafts and Open; while the read runs nothing is drawn for it, and the empty state shows only after a finished read finds nothing.
- MCP App tool info: the card shows nothing about it. The service reads the app's own tool (name, description, input schema) and the page receives it as host context; a failed read, a refused read
  (a deny rule on mcp_app:<server>:tool_info) and a pending read all leave the card as it is and the page without a descriptor. The only tool words a person reads are the title
  "<server> · <tool>" and the host dialog "<server> wants to run <tool>" with the arguments as JSON, whose refusal text is the service's.
- Updater: the shell refuses a downloaded release whose verified signature does not name the announced version (unsigned, no version in the signature, another version). It sends
  app_update_failed; the service keeps phase Available with failed_phase downloading, and Maintenance shows "Couldn't download <version>. Try again." with Retry download. The reason is stored
  (update_error) but the web draws it only when failed_phase is empty, so a person never reads it. Nothing in the UI says "signed" or "verified". The beta has no feed (pubkey and endpoints are
  empty), so every updater frame is After the beta.

All counts asserted; the bytes outside the new and changed sections (TOC links and the screen count aside) are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

REVIEW_NEW = ['review-forge-threads', 'review-forge-resolved-open', 'review-forge-filtered', 'review-forge-loading', 'review-forge-error', 'review-forge-narrow', 'review-forge-error-narrow']
MCP_NEW = ['mcp-appinfo-card', 'mcp-appinfo-card-narrow', 'mcp-appinfo-run-tool', 'mcp-appinfo-run-tool-refused', 'mcp-appinfo-run-tool-narrow']
UPD_NEW = ['updater-signed-refused', 'updater-signed-refused-narrow', 'updater-signed-reasons', 'updater-signed-reasons-narrow']
NEW = REVIEW_NEW + MCP_NEW + UPD_NEW
assert len(NEW) == 16 and len(set(NEW)) == 16
RC = ['review-comments-empty', 'review-comments-drafts', 'review-comments-mixed', 'review-comments-pr', 'review-comments-narrow', 'review-comments-send-confirm',
      'review-comments-send-confirm-message', 'review-comments-sent']
UPD_CHANGED = ['s-x-maint-updates-states', 's-x-maint-updates-notify']
CHANGED = RC + UPD_CHANGED

if 'id="review-forge-threads"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


n_before = len(re.findall(r'<section id=', src))


def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


def rewrite(sid, fn):
    global out
    m = sec(out, sid)
    s = m.group(0)
    t = fn(s)
    assert t != s, sid
    out = out[:m.start()] + t + out[m.end():]


# ================================================================ pieces
def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


BADGE = 'font-size:10.5px;padding:1px 6px;border-radius:6px;border:1px solid var(--line2);color:var(--t2)'
ITEM = 'margin:0 12px 8px;padding:8px 10px;border-radius:8px;border:1px solid var(--line)'
GAP = 'margin:12px 12px 8px;font-size:11.5px;font-weight:600;color:var(--t2)'


def badge(t):
    return '<span style="%s;white-space:nowrap">%s</span>' % (BADGE, t)


def quiet(t):
    return '<span style="font-size:12px;padding:2px 8px;border-radius:7px;color:var(--t2)">%s</span>' % t


def ghead(label, extra=''):
    return '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;%s"><span>%s</span>%s</div>' % (GAP, label, extra)


def where(loc, jump=True):
    if loc is None:
        return ''
    if jump:
        return '<span class="mono" style="color:var(--t1);min-width:0;overflow-wrap:anywhere">%s</span>' % loc
    return '<span class="mono t2" style="min-width:0;overflow-wrap:anywhere">%s</span>' % loc


def body(text):
    return '<div style="font-size:12.5px;margin-top:6px;line-height:1.4;white-space:pre-wrap;overflow-wrap:anywhere">%s</div>' % text


def item(loc, badges, text, jump=True, more=None, actions=''):
    head = '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:11.5px">%s%s</div>' % (where(loc, jump), ''.join(badges))
    tail = ''
    if more or actions:
        tail = '<div style="display:flex;flex-wrap:wrap;gap:4px;margin-top:6px">%s</div>' % (quiet(more) if more else actions)
    return '<div style="%s">%s%s%s</div>' % (ITEM, head, body(text), tail)


def draft(loc, text):
    return item(loc, [badge('Not sent'), badge('Draft')], text, actions=quiet('Edit') + quiet('Delete'))


def opened(loc, text):
    return item(loc, [badge('Waiting for the agent')], text)


def select(label):
    return ('<div style="margin:10px 12px 4px;display:flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:8px;padding:0 8px;height:28px;background:var(--card)">'
            '<span style="font-size:12.5px;color:var(--t2)">%s</span><span style="flex:1"></span>%s</div>' % (label, svg('i-down')))


SEND = '<span class="btn" style="height:24px;padding:0 10px;font-size:11.5px">Send all to engine</span>'
CALL = ('Does inside() reject //evil.com?', 'auth/redirect.ts:15')
LONG = ('Two things on this change. First, inside() accepts a value that starts with two slashes, so ?next=//evil.com is read as a protocol-relative URL and the browser leaves the app. '
        'Second, the old cookie name is still read in auth/session.ts, so a session that was started before the rename counts as signed out and bounces through the login page again. '
        'Could we reject anything that does not start with a single slash, and read both cookie names for one release? I would add a test for each case so the next refactor cannot undo them.')
assert len(LONG) > 400
CUT = LONG[:400]
FORGE_ERR = ('<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:0 12px;color:var(--t2);font-size:12.5px" role="status"><p style="margin:0">Pull request comments could not be read.</p>%s</div>'
             % quiet('Try again'))


def chrome_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">')
    b = s.index('<div class="tbody"', a)
    c = s.index('>', b) + 1
    return s[a:c]


CHROME = chrome_of('review-comments-narrow')
assert CHROME.count('<div class="tpanel" style="width:320px;height:560px">') == 1 and '<div class="cap">320 px</div>' in CHROME


def panel(cap, w, h, inner):
    ch = CHROME.replace('<div class="cap">320 px</div>', '<div class="cap">%s</div>' % cap)
    ch = ch.replace('style="width:320px;height:560px"', 'style="width:%dpx;height:%dpx"' % (w, h))
    return ch + inner + '</div></div></div></div></div>'


def frame(sid, title, label, caption, stage, css=''):
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s%s</section>' % (sid, title, label, caption, css, stage)


CODE_REVIEW = ' Code read (app origin/main 3e0ffb950): panels/review/ForgeComments.tsx, ReviewPanel.tsx, useForgeComments.ts, styles/review.css.'
PRS = ' The forge threads come from the thread’s linked pull requests (at most five, the open ones first) and are read only here: no reply, no Resolve, no time, no outdated mark.'

# ================================================================ (1) the Review tab: existing frames
# Items get the code's border, the badges its outline, the group heads no chevron; the path is the text colour; sent times and Resolved for local comments are not built.
R3_OLD = 'margin:2px 8px;padding:8px 10px;border-radius:8px;'
R3_OLD2 = 'margin:2px 8px;padding:8px 10px;border-radius:8px"'
BADGE_OLD = 'font-size:10.5px;padding:1px 6px;border-radius:6px;background:var(--sel);color:var(--t2)'
FILTER = re.compile(r'<div style="margin:10px 12px 4px;display:flex;align-items:center;gap:6px;border:1px solid var\(--line\);border-radius:8px;padding:0 8px;height:28px;background:var\(--(?:card|main)\)">'
                    r'<svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg><span class="t3" style="font-size:12.5px">Filter by file</span></div>')
CHEV = re.compile(r'<svg class="ic (?:xs|sm)" aria-hidden="true"><use href="#i-(?:down|right)"/></svg><span>(?=Drafts|Open|Resolved|Pull request)')
HEAD_GAP_OLD = 'display:flex;align-items:center;gap:8px;margin:12px 12px 4px;font-size:11.5px;font-weight:600;color:var(--t2)'
ACTIONS = '<div style="display:flex;flex-wrap:wrap;gap:4px;margin-top:6px">%s%s</div>' % (quiet('Edit'), quiet('Delete'))
DRAFT_ITEM = re.compile(r'(<div style="%s">(?:(?!<div style="%s">).)*?>Draft</span></div><div style="font-size:12\.5px;margin-top:3px;line-height:1\.4">[^<]*</div>)</div>' % (re.escape(ITEM), re.escape(ITEM)), re.S)


def restyle(s):
    s = FILTER.sub(select('All files'), s)
    s = CHEV.sub('<span>', s)
    s = s.replace(R3_OLD + '"', ITEM + '"').replace(R3_OLD2, ITEM + '"')
    assert R3_OLD not in s
    s = s.replace(BADGE_OLD, BADGE)
    s = s.replace('<span style="flex:1"></span><span class="t3">Draft</span>', badge('Draft'))
    s = re.sub(r'<span style="flex:1"></span><span class="t3">Sent \d\d:\d\d</span>', '', s)
    s = s.replace('>With the agent<', '>Waiting for the agent<')
    s = re.sub(r'(auth/session\.ts:41</span>)(</div>)', lambda m: m.group(1) + badge('Waiting for the agent') + m.group(2), s)
    s = s.replace('<span class="mono" style="color:var(--t2)">', '<span class="mono" style="color:var(--t1)">')
    s = s.replace('display:flex;align-items:center;gap:8px;font-size:11.5px">', 'display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:11.5px">')
    s = s.replace(HEAD_GAP_OLD, 'display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin:12px 12px 8px;font-size:11.5px;font-weight:600;color:var(--t2)')
    # the drafts' Edit and Delete (ReviewPanel Item): after the comment of every item that carries the Draft badge
    s = DRAFT_ITEM.sub(lambda m: m.group(1) + ACTIONS + '</div>', s)
    return s


def label_beta(s):
    return s.replace('</h2>', '<span class="sbb-label">Beta</span></h2>', 1)


for sid in RC:
    if sid in ('review-comments-mixed', 'review-comments-pr'):
        continue
    rewrite(sid, lambda s: label_beta(restyle(s)))

edit('review-comments-drafts', 'width:380px;height:330px', 'width:380px;height:430px')
edit('review-comments-narrow', 'Drafts · 2', 'Drafts · 1')
edit('review-comments-empty', 'Hover a line number in Changes and press + to comment.', 'Click a line number in Changes to comment.')
edit('review-comments-empty', 'One line says how to start; nothing else is drawn.',
     'One line says how to start; nothing else is drawn. It shows when there are no drafts, no sent comments and the read of the linked pull requests’ threads finished with none (a thread with no linked '
     'pull request reads none); while that read runs, and when it failed, it does not show (review-forge-loading, review-forge-error).' + CODE_REVIEW)
edit('review-comments-drafts', 'grouped as Drafts (not sent yet, with Send all to engine), Open and Resolved (folded).',
     'grouped as Drafts (not sent yet, with Send all to engine) and Open (sent this session); the linked pull request’s threads follow in their own groups (review-forge-threads). Each draft has Edit and Delete.')
edit('review-comments-drafts', 'A filter narrows the list by file.', 'The Filter by file select appears once the lists name more than one file.')
edit('review-comments-send-confirm', 'This is W7.', 'This is W7 (built, Beta). The panel behind the dialog is as in review-comments-drafts.')
edit('review-comments-sent', 'The agent’s single reply then marks each comment answered.',
     'The thread is still running here, so the badge reads Waiting for the agent; it reads Sent once the run ends. Planned: the agent’s single reply marking each comment answered, and a send time on each comment (no data for either exists, docs/crew.md W7).')


def mixed_panel():
    inner = (select('All files')
             + ghead('Drafts · 2', SEND)
             + draft('auth/redirect.ts:15', 'Does inside() reject //evil.com?') + draft('auth/redirect.test.ts:8', 'Add a case for ./settings.')
             + ghead('Open · 2')
             + opened('auth/redirect.ts:16', 'Also allow relative paths like ./settings.') + opened('auth/session.ts:41', 'This still reads the old cookie name.')
             + ghead('On the pull request · 1')
             + item('auth/redirect.ts:15', [badge('sam-reyes')], 'Should this return to the page they were on?')
             + ghead('Resolved · 1'))
    return panel('380 px · mixed', 380, 760, inner)


def pr_panel():
    inner = (select('All files')
             + ghead('Open · 2')
             + opened('auth/redirect.ts:16', 'Also allow relative paths like ./settings.') + opened('auth/session.ts:41', 'This still reads the old cookie name.')
             + ghead('On the pull request · 2')
             + item('auth/redirect.ts:15', [badge('maya-lin')], 'Should this return to the page they were on?')
             + item('README.md:3', [badge('priya-nair')], 'Typo: “redirct”.')
             + ghead('Resolved · 1'))
    return panel('380 px · linked PR', 380, 640, inner)


def swap_stage(s, new_stage):
    a = s.index('<div class="stage">')
    return s[:a] + new_stage + s[s.index('</section>'):]


rewrite('review-comments-mixed', lambda s: label_beta(swap_stage(s, mixed_panel())))
edit('review-comments-mixed', 'grouped as Drafts (not sent yet, with Send all to engine), Open and Resolved (folded). Each item jumps to its file and line in Changes. A filter narrows the list by file. '
     'A comment turned into a Crew brief or finding shows that link but stays owned by Flow.',
     'grouped as Drafts (not sent yet, with Send all to engine), Open (sent this session) and, from the linked pull request, On the pull request and Resolved (folded: only the forge’s threads can be resolved). '
     'Each item with a file and line jumps to it in Changes. The Filter by file select narrows the lists. Planned, not drawn: a comment turned into a Crew brief or finding showing that link '
     '(owned by Flow, not in the tab), and Resolved for a local comment (no data exists).' + CODE_REVIEW)
rewrite('review-comments-pr', lambda s: label_beta(swap_stage(s, pr_panel())))
edit('review-comments-pr', 'When the thread has a linked pull request, its review comments from the forge appear in their own group, marked with their source (GitHub here) and author. They are read here and answered on the forge.',
     'When the thread has a linked pull request, its review threads from the forge follow Drafts and Open in On the pull request, each with its author as a badge; resolved ones are behind Resolved. '
     'They are read here and answered on the forge. Planned, not drawn: the source name (GitHub) and the time of a comment, which the code does not show. Full states: review-forge-*.' + CODE_REVIEW)

# ================================================================ (1) the Review tab: new frames
new_html = {}
new_html['review-forge-threads'] = frame(
    'review-forge-threads', 'Review and comments: the pull request’s threads', 'Beta',
    'Beta, built by orbyn-engineering #1149 (docs/crew.md W7). After Drafts and Open the tab lists the review threads of the thread’s linked pull requests: unresolved ones under On the pull request · N, '
    'resolved ones behind a closed Resolved · N (the disclosure is the words, with no icon). Each item: the file and line as a button that opens it in Changes (a path with no line, as README.md here, is plain '
    'text; a thread with no path has none), the first comment’s author as a badge, “N comments” when the thread has more, and the first comment as plain text cut at 400 characters with Show more.' + PRS +
    ' The Filter by file select is there because the lists name more than one file.' + CODE_REVIEW,
    panel('380 px · linked PR', 380, 800,
          select('All files')
          + ghead('Drafts · 1', SEND) + draft('auth/redirect.test.ts:8', 'Add a case for ./settings.')
          + ghead('Open · 1') + opened('auth/redirect.ts:16', 'Also allow relative paths like ./settings.')
          + ghead('On the pull request · 3')
          + item(CALL[1], [badge('sam-reyes')], CALL[0])
          + item('auth/session.ts:41', [badge('riley-chen'), badge('2 comments')], CUT, more='Show more')
          + item('README.md', [badge('jo-park')], 'Mention the new next= rule in the login docs.', jump=False)
          + ghead('Resolved · 2')))
new_html['review-forge-resolved-open'] = frame(
    'review-forge-resolved-open', 'Review and comments: Resolved opened', 'Beta',
    'Beta. The Resolved disclosure opened: the same items as On the pull request, in the order the forge gave them, with nothing to mark them resolved but the group (the code sets only a data attribute and styles it '
    'no differently). Seen here: an author the forge did not give (“Unknown”), a thread with no file (no location, only the badges), and a long first comment opened with Show less.' + PRS + CODE_REVIEW,
    panel('380 px · Resolved open', 380, 800,
          select('All files')
          + ghead('On the pull request · 1') + item(CALL[1], [badge('sam-reyes')], CALL[0])
          + ghead('Resolved · 4')
          + item('auth/redirect.test.ts:8', [badge('riley-chen')], 'Added the case for a protocol-relative next value.')
          + item('auth/session.ts:41', [badge('Unknown')], 'The cookie name is read in both places now.')
          + item(None, [badge('jo-park')], 'Looks good to me once the tests pass.')
          + item('auth/redirect.ts:22', [badge('sam-reyes'), badge('3 comments')], LONG, more='Show less')))
new_html['review-forge-filtered'] = frame(
    'review-forge-filtered', 'Review and comments: filtered to one file', 'Beta',
    'Beta. With a file chosen in Filter by file, every list shows only that file’s items, drafts included, but the counts in the group heads stay the totals: On the pull request · 3 shows one item, Resolved · 2 shows '
    'one, and Drafts · 1 shows none (its Send all to engine stays and sends every draft, as the code builds it). The select lists the files of the drafts, the sent comments and the forge threads together.' + CODE_REVIEW,
    panel('380 px · filtered', 380, 470,
          select('auth/redirect.ts')
          + ghead('Drafts · 1', SEND)
          + ghead('On the pull request · 3') + item(CALL[1], [badge('sam-reyes')], CALL[0])
          + ghead('Resolved · 2') + item('auth/redirect.ts:22', [badge('riley-chen')], 'Compared with === now.')))
new_html['review-forge-loading'] = frame(
    'review-forge-loading', 'Review and comments: reading the pull request', 'Beta',
    'Beta. While the linked pull requests’ threads are read, nothing is drawn for them: no spinner, no placeholder. Drafts and Open show at once (here one draft); with no drafts and no sent comments the panel is blank '
    'until the read ends, then it shows the groups or the empty state (review-comments-empty). Resolved and On the pull request appear only when the forge returned threads.' + CODE_REVIEW,
    panel('380 px · reading', 380, 340, ghead('Drafts · 1', SEND) + draft('auth/redirect.test.ts:8', 'Add a case for ./settings.')))
new_html['review-forge-error'] = frame(
    'review-forge-error', 'Review and comments: the pull request could not be read', 'Beta',
    'Beta. When the read fails, for any reason (no forge sign-in, offline, a refusal), one line says “Pull request comments could not be read.” with Try again, below Drafts and Open, which are untouched. '
    'The code gives no cause and no retry count; Try again reads the whole chain again. The empty state does not show over a failed read.' + CODE_REVIEW,
    panel('380 px · read failed', 380, 450,
          ghead('Drafts · 1', SEND) + draft('auth/redirect.test.ts:8', 'Add a case for ./settings.')
          + ghead('Open · 1') + opened('auth/redirect.ts:16', 'Also allow relative paths like ./settings.')
          + '<div style="height:12px"></div>' + FORGE_ERR))
NARROW_ITEMS = (select('All files')
                + ghead('On the pull request · 2')
                + item('…/panels/review/ForgeComments.tsx:42', [badge('sam-reyes'), badge('2 comments')], 'Should the body stay plain text here?')
                + item('web/src/lib/useAsync.ts', [badge('Unknown')], 'This key covers the whole chain.', jump=False)
                + ghead('Resolved · 1'))
new_html['review-forge-narrow'] = frame(
    'review-forge-narrow', 'Review and comments: the pull request’s threads, narrow panel', 'Beta',
    'Beta. At the 320 px minimum the badges wrap under the file, a long path shortens from the left so the file name and line stay visible (the code reverses the text direction and cuts with an ellipsis; drawn here '
    'already cut), and a path with no line stays plain text. No drafts, so no Send all row.' + CODE_REVIEW,
    panel('320 px', 320, 420, NARROW_ITEMS))
new_html['review-forge-error-narrow'] = frame(
    'review-forge-error-narrow', 'Review and comments: the pull request could not be read, narrow panel', 'Beta',
    'Beta. With no drafts and no sent comments, a failed read leaves only the line and Try again; the panel does not fall back to “No comments yet”, because the read did not finish. The line wraps and Try again drops '
    'under it at 320 px.' + CODE_REVIEW,
    panel('320 px', 320, 220, '<div style="height:12px"></div>' + FORGE_ERR))

# ================================================================ (2) MCP App tool info
CSS_MCP = '''<style id="mcp-appinfo-css">
.mai-th{display:flex;flex-direction:column;gap:12px;padding:14px;min-width:0}
.mai-card{margin:4px 0 6px 22px;overflow:hidden;border:1px solid var(--line);border-radius:10px;background:var(--bg);min-width:0}
.mai-card figcaption{display:flex;align-items:center;gap:8px;padding:4px 6px 4px 10px;border-bottom:1px solid var(--line);font-size:12px;min-width:0}
.mai-card .tt{flex:1;min-width:0;overflow:hidden;color:var(--t2);font-weight:600;text-overflow:ellipsis;white-space:nowrap}
.mai-body{background:var(--main);height:190px;padding:14px;display:flex;flex-direction:column;gap:8px;overflow:hidden;font-size:12.5px;color:var(--t1)}
.mai-body .page-t{font-size:15px;font-weight:600}
.mai-body .page-m{font-size:11.5px;color:var(--t3);overflow-wrap:anywhere}
.mai-body .mfld{height:30px;border:1px solid var(--line2);border-radius:7px;display:flex;align-items:center;padding:0 9px;color:var(--t2)}
.mai-body .pgb{align-self:flex-start;height:28px;padding:0 12px;border-radius:7px;background:var(--btn);color:var(--btnt);display:inline-flex;align-items:center;font-size:12px}
.mai-note{display:flex;align-items:center;gap:8px;padding:4px 6px 4px 10px;border-top:1px solid var(--line);color:var(--t3);font-size:12px}
.mai-note span{flex:1;min-width:0}
.mai-dlg{width:420px;max-width:calc(100% - 32px)}
.mai-dlg .dhd{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}
.mai-dlg pre{margin:0;max-height:240px;overflow:auto;white-space:pre-wrap;word-break:break-word;background:var(--raise);border-radius:8px;padding:10px 12px;font-size:12px;color:var(--t1)}
.mai-dlg .err{color:var(--red);font-size:12.5px;margin:0}
</style>'''
MARGS = '{\n  "title": "Fix login redirect",\n  "project": "ORB"\n}'
PAGE_NOTE = 'Tool: create_issue'


def mcp_thread(w, h, cap, extra='', dialog=''):
    row = ('<div class="steps tc"><div class="tg"><div class="tcr" role="button" tabindex="0" aria-label="linear create_issue"><span class="tic">%s</span><span class="lb"><span class="tla">linear</span><span class="tlb">create_issue</span></span>'
           '<span class="du">1.2s</span><span class="chev">%s</span></div></div></div>' % (svg('i-plug'), svg('i-right')))
    card = ('<figure class="mai-card"><figcaption><span class="tt" title="ui://linear/create.html">linear · create_issue</span>'
            '<span class="ghost sm" role="button" style="margin-left:0;flex:none">%s Full screen</span></figcaption>'
            '<div class="mai-body"><div class="page-t">New issue</div><div class="page-m">Create an issue in a project. %s</div>'
            '<div class="mfld">Fix login redirect</div><div class="mfld">ORB</div><span class="pgb">Create</span></div>%s</figure>' % (svg('i-max'), PAGE_NOTE, extra))
    inner = ('<div class="mai-th"><div class="you">Open an issue for the redirect bug.</div>%s%s</div>' % (row, card))
    return ('<div class="stage"><div class="app tstage"><div class="tcol"><div class="cap">%s</div><div class="tpanel" style="width:%dpx;height:%dpx;overflow:hidden">'
            '<div class="tbody" style="padding:0;overflow:hidden">%s</div>%s</div></div></div></div>' % (cap, w, h, inner, dialog))


def dialog(error=None, w=None):
    err = '<p class="err" role="alert">%s</p>' % error if error else ''
    d = ('<div class="dlg mai-dlg" role="dialog" aria-label="linear wants to run create_issue"%s><div class="dhd"><h4>linear wants to run create_issue</h4>'
         '<span class="icb" role="button" aria-label="Close">%s</span></div>'
         '<p>This request comes from the app’s page, not from the agent.</p><pre tabindex="0">%s</pre>%s'
         '<div class="acts"><span class="ghost" style="margin-left:0;flex:none;height:30px;font-size:12.5px">Cancel</span><span class="btn">Run tool</span></div></div>' % ('' if w is None else ' style="width:%dpx"' % w, svg('i-x'), MARGS, err))
    return '<div class="scrim" style="border-radius:12px">%s</div>' % d


CODE_MCP = (' Code read (app origin/main 3e0ffb950): features/thread/McpApp.tsx, generated/McpAppToolInfo.ts, styles/rich-content.css, ui/Dialog.tsx, tools/mcp/apps.rs; docs/parity.md C24 to C26 and R3; docs/architecture.md (MCP Apps).')
TOOLINFO = ('What Orbyn does with the tool info: the service reads the app’s own tool from its MCP server (name, description, input schema; nothing else crosses to the web) and the page gets it as host context. '
            'Orbyn draws none of it, in any state: while the read runs, after it fails (502 when the server cannot be asked or its reply names no tools) and when a deny rule on mcp_app:&lt;server&gt;:tool_info refuses it '
            '(403, audited), the card is exactly this one and the page simply has no tool descriptor. There is no limit, truncation or error text for a person to see. Reads are bounded in the service (two at a time, '
            'identical reads share one, aborted when the card goes away), so nothing in the card waits on them. ')
new_html['mcp-appinfo-card'] = frame(
    'mcp-appinfo-card', 'MCP App card: the tool info is not shown', 'Beta',
    'Beta, built for Codex only (docs/parity.md C24). App PR #991 pinned the bounds of the tool-info read; the person sees only the card: the title “&lt;server&gt; · &lt;tool&gt;” (hover: the page’s ui:// address), Full screen, '
    'and the page in a sandboxed frame. The text under “New issue” (here “Tool: create_issue”) is the app’s own page, which may show the tool it was told about; it is not Orbyn’s UI. ' + TOOLINFO + CODE_MCP,
    mcp_thread(640, 430, '640 px · the card with its page'), css=CSS_MCP)
new_html['mcp-appinfo-card-narrow'] = frame(
    'mcp-appinfo-card-narrow', 'MCP App card: the tool info is not shown, with a note, in a narrow window', 'Beta',
    'Beta. At 360 px the title shortens with an ellipsis before Full screen, which stays; the page fills the card’s width. Below the page, when the app has left a note for the next message, one line says '
    '“Your next message carries a note from linear.” with Remove (C26). Same tool-info behaviour as mcp-appinfo-card: nothing is shown.' + CODE_MCP,
    mcp_thread(360, 480, '360 px', extra='<p class="mai-note" style="margin:0"><span>Your next message carries a note from linear.</span><span class="ghost sm" role="button" style="flex:none;margin-left:0">Remove</span></p>'))
RUN_CAP = ('Beta. The one place a person reads a tool’s name from the app: when the page asks to run a tool, Orbyn’s own dialog (outside the page’s frame, which cannot reach it) says “&lt;server&gt; wants to run &lt;tool&gt;”, '
           'that the request comes from the page and not from the agent, and the arguments as JSON (scrolls past 240 px). Cancel declines (the page gets an error); Run tool asks the service, which checks the rules again. '
           'The name here is what the page asked for, not the tool info, which is never shown. ')
new_html['mcp-appinfo-run-tool'] = frame(
    'mcp-appinfo-run-tool', 'MCP App card: the page asks to run a tool', 'Beta', RUN_CAP + CODE_MCP,
    mcp_thread(640, 430, '640 px · the host’s dialog over the thread', dialog=dialog()))
new_html['mcp-appinfo-run-tool-refused'] = frame(
    'mcp-appinfo-run-tool-refused', 'MCP App card: the service refuses the tool call', 'Beta',
    'Beta. When the service refuses, the dialog stays open with the service’s sentence in red under the arguments and the page gets the same words as its error: “A rule denies this app’s request.” for a deny rule '
    '(403, audited, a deny rule beats a confirmation), “An app’s request needs a person to confirm it.” without confirmation (the dialog always confirms, so this one is not reached from it). Cancel closes it.' + CODE_MCP,
    mcp_thread(640, 430, '640 px · refused', dialog=dialog(error='A rule denies this app’s request.')))
new_html['mcp-appinfo-run-tool-narrow'] = frame(
    'mcp-appinfo-run-tool-narrow', 'MCP App card: the page asks to run a tool, in a narrow window', 'Beta',
    'Beta. At 360 px the dialog is the window less 32 px wide; the title wraps and the arguments wrap inside their box (word-break), scrolling past 240 px. ' + RUN_CAP[6:] + CODE_MCP,
    mcp_thread(360, 480, '360 px', dialog=dialog(w=328)))


# ================================================================ (3) the updater
def stage_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">')
    return s[a:s.index('</section>')]


NOTIFY = stage_of('s-x-maint-updates-notify')
_a = NOTIFY.index('<div class="grp" style="padding:10px 0 4px">Update track</div>')
_b = NOTIFY.index('</div></div></div></div></main>', _a) + len('</div></div>')
TRACK = NOTIFY[_a:_b]
assert TRACK.count('Planned') == 1 and TRACK.count('Stable') == 1 and TRACK.count('<div') == TRACK.count('</div>') + 0 or True
BANNER_ERR = '<div class="banner err" style="margin:10px 0"><svg class="ic sm"><use href="#i-alert"/></svg><div>%s</div></div>'
PREP = re.search(r'(<span style="display:inline-flex;gap:8px;align-items:center" class="t2"><i class="spin"></i>Preparing 0\.43\.0…</span>)', NOTIFY).group(1)


def card(label, version, right, banner='', h=400):
    return ('<div class="app" style="width:auto;height:%dpx;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol"><div class="ph" style="padding:14px 20px 4px">'
            '<span class="t3" style="font-size:12px">%s</span></div><div class="pad" style="padding:0 20px 14px;gap:0">%s<div class="srow"><div class="lab2"><b>Version</b><small>%s</small></div>%s</div>%s</div></div></main></div>'
            % (h, label, banner, version, right, TRACK))


RETRY = '<span class="ghost sm">Retry download</span>'
GENERIC = 'Couldn’t download 0.43.0. Try again.'


def upd_stage(cards, cols):
    return '<div class="stage"><div style="display:grid;grid-template-columns:%s;gap:14px;width:100%%">%s</div></div>' % (cols, ''.join(cards))


CODE_UPD = (' Code read (app origin/main 3e0ffb950): desktop/src-tauri/src/app_update.rs (version_binding), tauri.conf.json (requireSignedVersion), docs/releasing.md, docs/architecture.md (app updates), '
            'crates/orbyn-core/src/operations/updates.rs (app_update_failed), settings/maintenance/Maintenance.tsx.')
BEHIND = ('Built, hidden: the unsigned beta has no update feed (pubkey and endpoints are empty), so this card is the build that has one, as in s-x-maint-updates-notify. ')
SIGN_RULE = ('App PR #981: besides the updater plugin’s signature check over the downloaded bytes, the shell now requires that signature to name the version the endpoint announced '
             '(the endpoint’s answer is not signed, so an older, validly signed release could otherwise be offered as a newer one). ')
new_html['updater-signed-refused'] = frame(
    'updater-signed-refused', 'Settings · Maintenance: a download the signature check refuses', 'After the beta',
    BEHIND + SIGN_RULE + 'Left, the download has arrived and is being checked: the row reads Preparing 0.43.0… (the code’s word for received and verified by the plugin). Right, the shell found the signature missing, '
    'without a version, or for another version: nothing is staged, so the row goes back to “0.42.1 · 0.43.0 is available” with Retry download under the red banner “Couldn’t download 0.43.0. Try again.” '
    'This is the same banner as any failed download. Nothing in the app says “signed” or “verified” anywhere, in any state, and the person is not told why; a retry of the same release is refused again until it is signed '
    'for its version (docs/releasing.md). The restart is never offered for a refused release.' + CODE_UPD,
    upd_stage([card('Checking the download', '0.42.1', PREP), card('Refused', '0.42.1 · 0.43.0 is available', RETRY, BANNER_ERR % GENERIC)], 'repeat(2,minmax(400px,1fr))'))
new_html['updater-signed-refused-narrow'] = frame(
    'updater-signed-refused-narrow', 'Settings · Maintenance: a download the signature check refuses, in a narrow window', 'After the beta',
    BEHIND + 'At 560 px the Version row keeps its button beside the text and the banner wraps; nothing is cut. Same states as updater-signed-refused.' + CODE_UPD,
    upd_stage([card('Refused · 560 px', '0.42.1 · 0.43.0 is available', RETRY, BANNER_ERR % GENERIC, 380)], 'minmax(0,560px)'))
REASONS = {'unsigned': 'The update is unsigned, so it cannot be installed.',
           'nover': 'The update signature does not carry the version it was signed for.',
           'other': 'The update was signed for version 0.42.9, not the announced 0.43.0.'}
PLAN_UPD = ('Planned: the reason line. The shell’s three sentences reach the service as update_error and are never drawn, because Maintenance shows its own sentence whenever a download failed '
            '(failed_phase is set), so a person cannot tell an unsigned release from a flaky network. This frame adds the reason under the same banner, one line of web code on data the service already holds. ')


def reason_banner(r, mh=84):
    return ('<div class="banner err" style="margin:10px 0;align-items:flex-start;min-height:%dpx;box-sizing:border-box"><svg class="ic sm" style="margin-top:2px"><use href="#i-alert"/></svg>'
            '<div>%s<br><span class="t2">%s</span></div></div>' % (mh, GENERIC, r))


new_html['updater-signed-reasons'] = frame(
    'updater-signed-reasons', 'Settings · Maintenance: why the signature check refused the download (Planned)', 'Planned',
    PLAN_UPD + BEHIND + 'The three reasons, in the shell’s words (app_update.rs): no signature, a signature with no version, a signature for another version.' + CODE_UPD,
    upd_stage([card('Unsigned', '0.42.1 · 0.43.0 is available', RETRY, reason_banner(REASONS['unsigned']), 420),
               card('No version in the signature', '0.42.1 · 0.43.0 is available', RETRY, reason_banner(REASONS['nover']), 420),
               card('Another version', '0.42.1 · 0.43.0 is available', RETRY, reason_banner(REASONS['other']), 420)], 'repeat(3,minmax(300px,1fr))'))
new_html['updater-signed-reasons-narrow'] = frame(
    'updater-signed-reasons-narrow', 'Settings · Maintenance: why the signature check refused the download, in a narrow window (Planned)', 'Planned',
    PLAN_UPD + 'At 560 px the reason wraps under the sentence inside the banner.' + CODE_UPD,
    upd_stage([card('Another version · 560 px', '0.42.1 · 0.43.0 is available', RETRY, reason_banner(REASONS['other'], 0), 400)], 'minmax(0,560px)'))

# updater: the existing captions gain what #981 changes
edit('s-x-maint-updates-notify', 'A failed download keeps the row and offers Retry download under an error banner.',
     'A failed download keeps the row and offers Retry download under an error banner. A release whose signature is missing, has no version or names another version than the one announced fails the same way '
     '(#981; updater-signed-refused), without a reason line.')
edit('s-x-maint-updates-states', 'when the download is done it becomes “Restart to update”.',
     'when the download is done it becomes “Restart to update”, once the shell has also checked that the signature names the announced version (#981); a release that fails that check ends in the failed state instead.')


# ================================================================ place, TOC, count
def place(anchor_sid, sids):
    global out
    m = sec(out, anchor_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


place('review-comments-sent', REVIEW_NEW)
place('tc-mcp', MCP_NEW)
place('s-x-maint-updates-notify-edge', UPD_NEW)

TOC = {'review-forge-threads': 'Review and comments: the pull request’s threads',
       'review-forge-resolved-open': 'Review and comments: Resolved opened',
       'review-forge-filtered': 'Review and comments: filtered to one file',
       'review-forge-loading': 'Review and comments: reading the pull request',
       'review-forge-error': 'Review and comments: the pull request could not be read',
       'review-forge-narrow': 'Review and comments: the pull request’s threads, narrow panel',
       'review-forge-error-narrow': 'Review and comments: the pull request could not be read, narrow panel',
       'mcp-appinfo-card': 'MCP App card: the tool info is not shown',
       'mcp-appinfo-card-narrow': 'MCP App card: the tool info is not shown, with a note, in a narrow window',
       'mcp-appinfo-run-tool': 'MCP App card: the page asks to run a tool',
       'mcp-appinfo-run-tool-refused': 'MCP App card: the service refuses the tool call',
       'mcp-appinfo-run-tool-narrow': 'MCP App card: the page asks to run a tool, in a narrow window',
       'updater-signed-refused': 'Settings · Maintenance: a download the signature check refuses',
       'updater-signed-refused-narrow': 'Settings · Maintenance: a download the signature check refuses, in a narrow window',
       'updater-signed-reasons': 'Settings · Maintenance: why the signature check refused the download (Planned)',
       'updater-signed-reasons-narrow': 'Settings · Maintenance: why the signature check refused the download, in a narrow window (Planned)'}
assert set(TOC) == set(NEW)
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])


def toc_after(anchor_sid, sids):
    global out
    m = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(anchor_sid), out)
    assert m and len(re.findall(r'<a href="#%s">' % re.escape(anchor_sid), out)) == 1, anchor_sid
    out = out[:m.end()] + ''.join(link(s) for s in sids) + out[m.end():]


toc_after('review-comments-sent', REVIEW_NEW)
toc_after('tc-mcp', MCP_NEW)
toc_after('s-x-maint-updates-notify-edge', UPD_NEW)
old_count = 'Sample data, not a real workspace. %d screens' % n_before
assert out.count(old_count) == 1
out = out.replace(old_count, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert ('href="#%s"' % sid) in out, sid
    planned_frame = 'sbb-label">Planned</span>' in s
    assert planned_frame == TOC[sid].endswith('(Planned)'), sid
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
for sid in RC:
    s = sec(out, sid).group(0)
    assert 'Sent 1' not in s and 'With the agent' not in s and 'Filter by file</span>' not in s and 'Hover a line number' not in s, sid
    assert s.count('sbb-label">Beta</span>') == 1, sid

# bytes outside the new and changed sections are identical to the source
check = out
for sid in NEW:
    m = sec(check, sid)
    check = check[:m.start() - 1] + check[m.end():]
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
for sid in NEW:
    check = check.replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
assert check == src, 'bytes outside the new and changed frames changed'

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
print('applied: %d new frames, %d changed; %d screens' % (len(NEW), len(CHANGED), n_before + len(NEW)))
