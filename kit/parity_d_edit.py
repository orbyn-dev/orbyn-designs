"""Part D: code editor tab (editor-*), Changes hunk actions (hunk-*) and batched review feedback (review-comments-send-*).
build(B, s) -> list of (id, nav label, html)."""
import re
from parity_d_lib import *  # noqa: F401,F403
from parity_d_term import narrowize, dlg, composer_with

SHORT = [(0, 'auth', 'dir', True, ''), (1, 'redirect.ts', 'file', None, 'M'), (1, 'redirect.test.ts', 'file', None, 'M'), (1, 'session.ts', 'file', None, ''),
         (0, 'web', 'dir', False, ''), (0, 'docs', 'dir', False, '')]

TL_ED = thread(
    you('Make sure next can never point outside the app.'),
    steps(step('i-eye', 'Read <span class="mono" style="font-size:11.5px">auth/redirect.ts</span>'), step('i-edit', 'Edited <span class="mono" style="font-size:11.5px">auth/redirect.ts</span> <span class="num">+2 <span class="r">−1</span></span>')),
    say('<code>inside()</code> now rejects <code>//</code> paths, so <code>next=//evil.com</code> goes to <code>/</code>.'))


def ed_header(name='redirect.ts', where='fix/login', dirty=False, ro=False, narrow=False, saving=False):
    chipx = ''
    if dirty:
        chipx = '<span class="t2" style="margin-left:8px;font-size:12px">Unsaved</span>'
    elif ro:
        chipx = '<span class="st" style="margin-left:8px;height:20px">%sRead-only</span>' % ic('i-lock', 'ic xs')
    save = ''
    if not ro:
        if narrow:
            save = icb('i-check', 'Save', dirty)
        else:
            save = '<span class="%s" style="height:26px;padding:0 10px;font-size:12px" title="Save ⌘S">%s</span>' % ('btn' if dirty else 'ghost dis', 'Saving…' if saving else 'Save')
    return ('<div class="phd2"><b>%s</b><span class="t3" style="margin-left:8px;white-space:nowrap">%s</span>%s<span class="pha" style="align-items:center;gap:6px">%s%s</span></div>'
            % (name, where, chipx, save, icb('i-more', 'Tab menu')))


def crumb(path=('auth',), name='redirect.ts', narrow=False):
    h = '<div class="x2crumb">%s' % ic('i-folder')
    for p in path:
        h += '<span>%s</span>%s' % (p, ic('i-right', 'ic xs'))
    h += '<b style="color:var(--t1);font-weight:500">%s</b><span class="x2sp"></span>' % name
    h += icb('i-search', 'Find ⌘F') + icb('i-hash', 'Go to line ⌘G')
    return h + '</div>'


def ed_body(code, stat, banner_html='', find_html='', crumb_html=None):
    return '<div class="pd-ed">%s%s%s%s%s</div>' % (crumb_html if crumb_html is not None else crumb(), find_html, banner_html, code, stat)


def tabs(dirty=False, name='redirect.ts'):
    st = strip([(name, 'i-doc'), ('Changes', 'i-diff'), ('Browser', 'i-globe')], name)
    if dirty:
        st = st.replace('aria-label="%s" title="%s">' % (name, name), 'aria-label="%s, unsaved changes" title="%s, unsaved">' % (name, name), 1)
        i = st.index('title="%s, unsaved">' % name) + len('title="%s, unsaved">' % name)
        j = st.index('</span>', i)
        st = st[:j] + '<i class="pd-tdot"></i>' + st[j:]
    return st


CMT = ('<div class="cmt2"><span><b>You</b> · Also allow relative paths like <span class="mono" style="font-size:11.5px">./settings</span>. <span class="t3">Sent to the agent</span></span>'
       '<span><b>Agent</b> · Done: <span class="mono" style="font-size:11.5px">inside()</span> now accepts <span class="mono" style="font-size:11.5px">./</span> paths.</span>'
       '<div class="row"><span class="ghost" style="height:24px">Reply</span><span class="ghost" style="height:24px">Resolve</span></div></div>')

DIFF2 = [('', 20, 'export function inside(path) {'), ('del', 21, '  return path.startsWith("/")'),
         ('add', 21, '  return path.startsWith("/") && !path.startsWith("//")'), ('', 22, '}')]
DIFF1 = [('', 14, 'export function after(req) {'), ('del', 15, '  return "/home"'), ('add', 15, '  const next = req.query.next'),
         ('add', 16, '  return inside(next) ? next : "/"'), ('', 17, '}')]


def hunk(title, lines, actions='', hov=None, sel=(), after=None, edit=None, edit_html=None, dim=False):
    h = '<div class="d2"><div class="hh2 pd-hh"><span>%s</span><span class="pd-ha">%s</span></div>' % (title, actions)
    for kind, n, code in lines:
        if edit and (kind, n) == edit:
            h += edit_html
            continue
        row_html = ln(n, kind, code.replace('"', '&quot;'), hov=(hov == (kind, n)), sel=((kind, n) in sel))
        if hov == (kind, n):
            row_html = row_html[:-6] + '<span class="pd-hb ic1 pd-pen" role="button" aria-label="Edit this line" title="Edit this line">%s</span></div>' % ic('i-edit', 'ic xs')
        h += row_html
        if after and (kind, n) in after:
            h += after[(kind, n)]
    return h + '</div>'


def chg_panel(hunks_html, name='auth/redirect.ts', files=None, narrow=True, width=None, banner_html='', footer=True, plus='+5', minus='−4', fplus='+3', fminus='−2'):
    h = ch_header('Working tree', plus, minus, narrow=narrow)
    h += banner_html
    h += file_list(files or [('auth/redirect.ts', 'M', '%s %s' % (fplus, fminus)), ('auth/redirect.test.ts', 'M', '+2 −2')], 0)
    h += fhead(name, 'M', fplus, fminus)
    h += hunks_html
    if footer:
        h += '<div class="x2foot"><span class="ghost">%sCreate pull request</span></div>' % ic('i-pr')
    return panel(strip([('Changes', 'i-diff'), ('Browser', 'i-globe')], 'Changes'), h, phd('Changes'), width=width)


def file_tab_panel():
    """The panel of the older explorer-file-tab frame, now showing the editor (width left to the default 380 px)."""
    return panel(tabs(), ed_body(code_lines(cur=16, chg=(15, 16)), status()), ed_header())


def build(B, s):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    SIDE = left_bar(project_tree(files_rows(rows=SHORT, active='redirect.ts'), True, threads=False))

    def F(sid, title, desc, pnl, overlay='', tl=TL_ED, narrow=False, comp=None, height=None):
        ph = ph_variant(B.ph, False, True)
        if narrow:
            ph = re.sub(r'<span class="sub">.*?</span></span>', '', ph, count=1, flags=re.S)
        ec = comp if comp is not None else B.ecomp
        t = frame(B, sid, title, desc, SIDE, pnl, overlay, ph=ph, tl=tl, ecomp=ec, height=(None if narrow else (height or 760)))
        return narrowize(t, 800, 760) if narrow else t

    W = 460
    cl = lambda **k: code_lines(**k)

    # ----------------------------------------------------------------- W5 editor
    add('editor-default', 'Editor: a file', F(
        'editor-default', 'Editor: a file opened from the left bar',
        'A file opened from the left bar opens in an editor tab, with syntax colour, line numbers, a bar in the gutter beside lines that differ from the last commit, a highlighted current line, find (⌘F), go to line (⌘G) and save (⌘S). '
        'The line under the tab strip names the file and its worktree; the bar under the code shows the cursor, the language, the encoding, the line ending, the indent and whether the file is saved. '
        'The tab is icon-only like every other tab, can be closed, reordered and maximised, and is remembered per thread. Open in an outside editor stays in the Details popover (⌘O). Language-server features come after the beta. This is W5.',
        panel(tabs(), ed_body(cl(cur=16, chg=(15, 16)), status()), ed_header(), width=W)))

    add('editor-unsaved', 'Editor: unsaved changes', F(
        'editor-unsaved', 'Editor: unsaved changes',
        'An edited file shows a dot on its tab, “Unsaved” beside the name and an active Save button (⌘S). The status bar says Unsaved. Closing the tab asks before anything is lost (next frame). Nothing is saved on its own, and nothing is lost: the unsaved text is kept if the app is closed and offered again when the file is reopened.',
        panel(tabs(dirty=True), ed_body(cl(cur=21, chg=(15, 16, 21), dot=(21,), marks={21: hl('  return path.startsWith("/") && !path.startsWith("//") && !path.includes("\\\\")') + caret()}),
                                       status('Ln 21, Col 74', right='Unsaved')), ed_header(dirty=True), width=W)))

    add('editor-save-error', 'Editor: couldn’t save', F(
        'editor-save-error', 'Editor: couldn’t save',
        'A failed save keeps the text and the unsaved mark and says why in plain words: the file is read-only, the disk is full or the file was deleted. Try again repeats the save; Save as… writes a copy elsewhere. Red marks the failure.',
        panel(tabs(dirty=True), ed_body(cl(cur=21, chg=(21,), dot=(21,)), status('Ln 21, Col 8', right='Unsaved'),
                                       banner_html=banner('err', 'i-alert', '<b style="font-weight:500">Couldn’t save auth/redirect.ts.</b> The file is read-only. Your changes are still here.',
                                                          '<span class="ghost sm">Save as…</span><span class="btn sm">Try again</span>')), ed_header(dirty=True), width=W)))

    dlg_close = dlg('Save changes to redirect.ts?', '', '<span class="ghost">Cancel</span><span class="ghost">Don’t save</span><span class="btn">Save</span>', w=420,
                    sub='Your changes to auth/redirect.ts will be lost if you don’t save them.')
    add('editor-close-confirm', 'Editor: close with unsaved changes', F(
        'editor-close-confirm', 'Editor: closing an unsaved file',
        'Closing a tab (or the thread, or the app) with unsaved changes asks once: Save, Don’t save or Cancel. Save is the default button, ⌘↵ confirms it and Esc cancels. With several unsaved files the question names the file it is about and asks again for each.',
        panel(tabs(dirty=True), ed_body(cl(cur=21, chg=(21,), dot=(21,)), status('Ln 21, Col 8', right='Unsaved')), ed_header(dirty=True), width=W), overlay=dlg_close))

    def mk(raw, curidx):
        parts = raw.split('next')
        o = hl(parts[0])
        for i, p in enumerate(parts[1:]):
            o += '<span class="pd-m%s">next</span>' % (' cur' if (curidx == i) else '') + hl(p)
        return o
    find_bar = ('<div class="pd-find"><span class="pd-in">%s<span>next</span>%s</span><span class="pd-cnt">1 of 4</span>%s%s%s</div>'
                % (ic('i-search', 'ic xs'), caret(), icb('i-up', 'Previous match'), icb('i-down', 'Next match'), icb('i-x', 'Close find')))
    add('editor-find', 'Editor: find', F(
        'editor-find', 'Editor: find in a file',
        'Find marks every match in the file, with the current one filled, and says “1 of 4”. ↵ goes to the next match, ⇧↵ to the previous one, Esc closes the bar and keeps the cursor on the match. With no match the count says No matches and the field keeps its text. Replace is not part of the beta.',
        panel(tabs(), ed_body(cl(cur=15, marks={15: mk('  const next = req.query.next', 0).replace('<span class="pd-m cur">next</span> = ', '<span class="pd-m cur">next</span> = '), 16: mk('  return inside(next) ? next : "/"', -1)}), status('Ln 15, Col 8')), ed_header(), width=W)
        .replace('<div class="pd-ed">%s' % crumb(), '<div class="pd-ed">%s%s' % (crumb(), find_bar), 1)))

    goto_bar = ('<div class="pd-find"><span class="t3" style="font-size:12px;white-space:nowrap">Go to line</span><span class="pd-in"><span>21</span>%s</span><span class="pd-cnt">1 to 148</span><span class="ghost sm">Go</span></div>' % caret())
    add('editor-goto', 'Editor: go to line', F(
        'editor-goto', 'Editor: go to line',
        'Go to line (⌘G) takes a number, says how many lines the file has (“1 to 148”) and moves the cursor there with the line scrolled into view. A number outside the range goes to the nearest line and the field says so.',
        panel(tabs(), ed_body(cl(cur=21), status('Ln 21, Col 1')), ed_header(), width=W)
        .replace('<div class="pd-ed">%s' % crumb(), '<div class="pd-ed">%s%s' % (crumb(), goto_bar), 1)))

    add('editor-comment', 'Editor: a line comment', F(
        'editor-comment', 'Editor: line comments',
        'Line comments in the editor are the same threads as in Changes: hovering a line number shows “+”, clicking it opens the comment box, and a thread stays under its line with the agent’s reply and Resolve. A line with a thread has a small dot beside its number. '
        'Comments written here also appear in Review and comments, with the file and line.',
        panel(tabs(), ed_body(cl(cur=16, dot=(16,), hov=19, after={16: CMT}), status('Ln 16, Col 28')), ed_header(), width=W)))

    cw = banner('', 'i-alert', '<b style="font-weight:500">Changed on disk</b> since you opened it.',
                '<span class="ghost sm">Compare</span><span class="ghost sm">Keep mine</span><span class="btn sm">Reload</span>')
    add('editor-conflict', 'Editor: changed on disk', F(
        'editor-conflict', 'Editor: the file changed on disk',
        'When the file changes on disk while it is open, a clean file reloads quietly with a one-line note. A file with unsaved changes asks: Reload (drops the unsaved changes), Keep mine (the next save overwrites the file on disk) or Compare (opens the two versions in Changes style). Nothing is chosen for the person.',
        panel(tabs(dirty=True), ed_body(cl(cur=21, chg=(21,), dot=(21,)), status('Ln 21, Col 8', right='Unsaved'), banner_html=cw), ed_header(dirty=True), width=W)))

    lg = banner('', 'i-info', '<b style="font-weight:500">Large file · 14.2 MB.</b> Showing the first 5,000 lines read-only so the app stays responsive.',
                '<span class="ghost sm">Open anyway</span>')
    csv = ['id,name,email,created', '1,Maya Chen,maya@example.com,2026-01-04', '2,Jordan Blake,jordan@example.com,2026-01-04', '3,Priya Shah,priya@example.com,2026-01-05',
           '4,Alex Rowe,alex@example.com,2026-01-06', '5,Sam Rivera,sam@example.com,2026-01-06', '6,Lee Park,lee@example.com,2026-01-07']
    add('editor-large', 'Editor: a large file', F(
        'editor-large', 'Editor: a large file',
        'Files over 5 MB open read-only and show their first 5,000 lines, with the size in the banner. Open anyway loads the whole file for editing and warns that it may be slow. Syntax colour is off for lines the file is too long for.',
        panel(tabs(name='export.csv'), ed_body(cl(lines=csv, start=1, marks={i + 1: esc(l) for i, l in enumerate(csv)}),
                                               status('Ln 1, Col 1', 'CSV · UTF-8 · LF', 'Read-only', 'i-lock'), banner_html=lg, crumb_html=crumb(('data',), 'export.csv')),
              ed_header('export.csv', ro=True), width=W)))

    bn = ('<div class="x2empty">%s<h4>Can’t show this file</h4><span>logo.icns is a binary file (2.4 MB). Images, PDFs and archives preview in the file tab; this type has no preview.</span>'
          '<div class="x2chips"><span class="ghost">Reveal in Finder</span><span class="ghost">Open with the default app</span></div></div>' % ic('i-doc', 'ic big'))
    add('editor-binary', 'Editor: a binary file', F(
        'editor-binary', 'Editor: a binary file',
        'A binary file has no text editor. The tab says so, gives the size and offers Reveal in Finder and Open with the default app. Types Orbyn can preview (images, PDFs, archives) open as the preview tab instead; this frame is for the rest.',
        panel(tabs(name='logo.icns'), '<div class="pd-ed">%s%s</div>' % (crumb(('assets',), 'logo.icns'), bn), ed_header('logo.icns', ro=True), width=W)))

    ro = banner('', 'i-lock', '<b style="font-weight:500">Read-only · not this thread’s worktree.</b> This file is in feat/crew-map.', '<span class="btn sm">Start a thread here</span>')
    add('editor-readonly', 'Editor: another worktree', F(
        'editor-readonly', 'Editor: a file in another worktree',
        'A file from a worktree this thread is not running in opens read-only, with the banner used in the left bar: “Read-only · not this thread’s worktree”. Start a thread here opens a new thread in that worktree, where the file is editable. The cursor and find work; typing does not, and the Save button is not shown.',
        panel(tabs(), ed_body(cl(cur=16), status('Ln 16, Col 1', right='Read-only', right_icon='i-lock'), banner_html=ro), ed_header(where='feat/crew-map', ro=True), width=W)))

    sk = '<div class="pd-skel">%s</div>' % ''.join('<i style="width:%d%%"></i>' % w for w in (62, 48, 0, 71, 55, 66, 40, 0, 58, 44))
    sk = sk.replace('<i style="width:0%"></i>', '<i style="width:0%;opacity:0"></i>')
    add('editor-loading', 'Editor: loading', F(
        'editor-loading', 'Editor: loading a file',
        'A file that takes longer than 400 ms to open shows grey lines where the code will be. The tab, the file name and the crumb are already there. A file that cannot be read shows the error row used elsewhere with Try again.',
        panel(tabs(), '<div class="pd-ed">%s%s%s</div>' % (crumb(), sk, status('', '', 'Opening…')), ed_header(), width=W)))

    add('editor-narrow', 'Editor: narrow window', F(
        'editor-narrow', 'Editor: in a narrow window',
        'In a narrow window (800 px here) the side panel is 320 px. Save becomes a check icon beside More, the crumb keeps just the file name, long lines are cut with an ellipsis, and the status bar keeps the cursor and the saved state. The left bar is folded.',
        panel(tabs(dirty=True), ed_body(cl(cur=21, chg=(21,), dot=(21,)), status('Ln 21, Col 8', '', 'Unsaved'), crumb_html=crumb((), 'redirect.ts')), ed_header(dirty=True, narrow=True), width=320), narrow=True))

    # ----------------------------------------------------------------- W6 hunk actions
    revert_btn = '<span class="pd-hb">%sRevert hunk</span>' % ic('i-left', 'ic xs')
    h1 = hunk('@@ after(req)', DIFF1, actions=revert_btn, hov=('add', 16))
    h2 = hunk('@@ inside(path)', DIFF2)
    add('hunk-actions', 'Changes: hunk actions', F(
        'hunk-actions', 'Changes: revert a hunk, edit a line',
        'Each hunk’s header has Revert hunk when the pointer is over the hunk or it has keyboard focus. A line under the pointer shows its “+” (comment) in the gutter and a pencil at its right edge (edit this line in place, ↵ or double-click). '
        'Revert hunk and editing change the working tree only; the diff updates at once. Changes stays read-only for staged files. This is W6.',
        chg_panel(h1.replace('class="l add hov"', 'class="l add hov"') + h2)))

    cf = dlg('Revert this hunk?', '', '<span class="ghost">Cancel</span><span class="danger">Revert hunk</span>', w=440,
             sub='Lines 15 to 16 of auth/redirect.ts go back to the last commit. This can’t be undone from here. Copy the lines first if you may want them back.')
    add('hunk-revert-confirm', 'Changes: confirm reverting a hunk', F(
        'hunk-revert-confirm', 'Changes: confirm reverting a hunk',
        'Reverting a hunk asks once, in words that say what changes and that it can’t be undone from here (the agent can still redo the edit). The default button is Cancel. The red button is the one red element on the screen, because it is the destructive choice. Esc cancels.',
        chg_panel(hunk('@@ after(req)', DIFF1, actions=revert_btn) + h2), overlay=cf))

    t_ok = '<div class="toast static" style="margin:6px 12px;min-width:0"><span>Hunk reverted in auth/redirect.ts.</span><span class="ta"><span class="ghost sm">Dismiss</span></span></div>'
    add('hunk-reverted', 'Changes: hunk reverted', F(
        'hunk-reverted', 'Changes: after reverting a hunk',
        'The reverted hunk leaves the diff and the counts update (this file goes from +3 −2 to +1 −1, the total from +5 −4 to +3 −3). A short message says what happened. It does not offer Undo, because the change is gone from the working tree; the agent’s earlier edit is still in the thread.',
        chg_panel(h2, banner_html=t_ok, plus='+3', minus='−3', fplus='+1', fminus='−1')))

    ed_line = '<div class="pd-ledit"><i>16</i><b>+</b><code>  return inside(next) &amp;&amp; next.length &lt; 200 ? next : &quot;/&quot;%s</code></div>' % caret()
    ed_bar = '<div class="pd-ebar">Esc cancels · ⌘↵ saves to the file<span class="end"><span class="ghost sm">Cancel</span><span class="btn sm">Save line</span></span></div>'
    h_edit = hunk('@@ after(req)', DIFF1, edit=('add', 16), edit_html=ed_line + ed_bar)
    add('hunk-edit', 'Changes: edit a line in place', F(
        'hunk-edit', 'Changes: editing a line in place',
        'Editing a line in place turns that one line into a text field with the code on it. ⌘↵ writes the line to the file, Esc cancels. Added and unchanged lines can be edited; a removed line cannot. For more than a line, open the file in the editor (the tab icon in the file header).',
        chg_panel(h_edit + h2)))

    eb = banner('err', 'i-alert', '<b style="font-weight:500">Couldn’t save the line.</b> auth/redirect.ts changed on disk. Reload the diff, then edit again.', '<span class="btn sm">Reload diff</span>')
    add('hunk-edit-error', 'Changes: couldn’t save the line', F(
        'hunk-edit-error', 'Changes: couldn’t save an edited line',
        'If the file changed since the diff was read, the edit is not written. The message says why and offers Reload diff; the typed text stays in the field until the person leaves it.',
        chg_panel(h_edit + h2, banner_html=eb)))

    rb = banner('err', 'i-alert', '<b style="font-weight:500">Couldn’t revert the hunk.</b> The file has changed since this diff was read. Nothing was changed.', '<span class="btn sm">Refresh diff</span>')
    add('hunk-revert-error', 'Changes: couldn’t revert the hunk', F(
        'hunk-revert-error', 'Changes: couldn’t revert a hunk',
        'Revert hunk fails when the lines no longer match what the diff showed. The message says nothing was changed and offers Refresh diff. It is the same message pattern as a failed edit.',
        chg_panel(h1 + h2, banner_html=rb)))

    sbar = '<div class="pd-sbar"><span>%sComment</span><span class="on">%sSend selection to engine</span><span aria-label="Copy" title="Copy">%s</span></div>' % (ic('i-chat', 'ic xs'), ic('i-up', 'ic xs'), ic('i-copy', 'ic xs'))
    h_sel = hunk('@@ after(req)', DIFF1, sel=(('add', 15), ('add', 16)), after={('add', 16): sbar})
    add('hunk-select', 'Changes: selected lines', F(
        'hunk-select', 'Changes: selecting lines',
        'Dragging down the gutter (or Shift+click) selects lines. A small bar under the selection offers Comment (as before), Send selection to engine and a Copy icon. Send selection to engine adds the lines to the composer as a context chip (next frame); it does not send a message. ↵ on the selection sends it to the engine with the chip.',
        chg_panel(h_sel + h2)))

    chip_s = '<span class="pd-chip">%s<b>auth/redirect.ts · lines 15–16</b><span class="pd-x" role="button" aria-label="Remove">%s</span></span>' % (ic('i-diff', 'ic xs'), ic('i-x', 'ic xs'))
    add('hunk-send-chip', 'Changes: selection added to the composer', F(
        'hunk-send-chip', 'Changes: a selection in the composer',
        'The selected lines become a context chip in the composer, named by file and line range, with the lines kept selected in the diff. The chip can be removed or clicked to jump back to the lines. The person types the question and sends; nothing is sent before that.',
        chg_panel(h_sel.replace('<div class="pd-sbar">', '<div class="pd-sbar" style="display:none">') + h2),
        comp=composer_with(B, chip_s, text='Can this accept a path with a query string?' + '')))

    nar_actions = icb('i-more', 'Hunk actions')
    h_nar = hunk('@@ after(req)', DIFF1, actions=nar_actions, hov=('add', 16))
    nm = menu([('i-left', 'Revert hunk', '', ''), ('i-edit', 'Edit a line…', '', ''), ('i-copy', 'Copy hunk', '', '')], 'right:30px;top:360px;width:190px', 'Hunk actions')
    add('hunk-narrow', 'Changes: narrow panel', F(
        'hunk-narrow', 'Changes: hunk actions in a narrow panel',
        'In a 320 px panel the hunk’s actions fold into one More button: Revert hunk, Edit a line and Copy hunk. The confirm and error messages are the same as at full width.',
        chg_panel(h_nar + h2, width=320), overlay=nm, narrow=True))

    # ----------------------------------------------------------------- W7 batched review feedback
    # rebuild the drafts list explicitly (the stage frame wraps it differently)
    def item(loc, text, chips='', right='Draft'):
        return ('<div style="margin:2px 8px;padding:8px 10px;border-radius:8px"><div style="display:flex;align-items:center;gap:8px;font-size:11.5px"><span class="mono" style="color:var(--t2)">%s</span>%s'
                '<span style="flex:1"></span><span class="t3">%s</span></div><div style="font-size:12.5px;margin-top:3px;line-height:1.4">%s</div></div>' % (loc, chips, right, text))
    notsent = '<span style="font-size:10.5px;padding:1px 6px;border-radius:6px;background:var(--sel);color:var(--t2)">Not sent</span>'
    filt = ('<div style="margin:10px 12px 4px;display:flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:8px;padding:0 8px;height:28px;background:var(--main)">%s<span class="t3" style="font-size:12.5px">Filter by file</span></div>' % ic('i-search'))
    head = lambda t, n, extra='': ('<div style="display:flex;align-items:center;gap:8px;margin:12px 12px 4px;font-size:11.5px;font-weight:600;color:var(--t2)">%s<span>%s · %s</span><span style="flex:1"></span>%s</div>' % (ic('i-down'), t, n, extra))
    drafts = (filt + head('Drafts', 2, '<span class="btn" style="height:24px;padding:0 10px;font-size:11.5px">Send all to engine</span>') +
              item('auth/redirect.ts:15', 'Does inside() reject //evil.com?', notsent) + item('auth/redirect.test.ts:8', 'Add a case for ./settings.', notsent))
    rp = panel(strip([('Changes', 'i-diff'), ('Review and comments', 'i-chat')], 'Review and comments'), '<div class="pd-ed" style="margin:0">%s</div>' % drafts, phd('Review and comments'))
    batch = ('<div class="pd-fld"><span>What the agent receives</span><div class="pd-pre"><b>Review comments on fix/login (2)</b>\n1. auth/redirect.ts:15: Does inside() reject //evil.com?\n2. auth/redirect.test.ts:8: Add a case for ./settings.</div></div>'
             '<div class="pd-lockrow">%s<span>Each comment is sent with the lines it is on. Secrets in those lines are hidden first.</span></div>' % ic('i-shield', 'ic xs'))
    cd = dlg('Send 2 comments to the engine?', batch, '<span class="ghost">Cancel</span><span class="btn">Send as one message</span>', w=480,
             sub='They go together as one message, so the agent can fix everything in a single pass and reply once.')
    add('review-comments-send-confirm', 'Review and comments: confirm sending all', F(
        'review-comments-send-confirm', 'Review and comments: send all as one message',
        'Send all to engine confirms the behaviour before it happens: all drafts go as one message, in the order they were written, each with its file, line and the lines themselves. The dialog shows the message the agent will receive. '
        'One message means one reply and one pass of edits, not a reply per comment. Cancel leaves the drafts as they are. This is W7.',
        rp, overlay=cd))

    sent_user = '<div class="you" style="max-width:92%%;border-radius:16px 16px 4px 16px"><b style="font-weight:500">Review comments on fix/login (2)</b><br><span class="mono" style="font-size:11.5px">1. auth/redirect.ts:15</span> Does inside() reject //evil.com?<br><span class="mono" style="font-size:11.5px">2. auth/redirect.test.ts:8</span> Add a case for ./settings.</div>'
    tl_sent = thread(sent_user, steps(step('i-eye', 'Read 2 files'), step('i-edit', 'Edited <span class="mono" style="font-size:11.5px">auth/redirect.test.ts</span> <span class="num">+9 <span class="r">−0</span></span>')),
                     say('Both are handled: <code>//evil.com</code> is rejected, and the test now covers <code>./settings</code>.'))
    open_items = (filt + head('Open', 2, '') + item('auth/redirect.ts:15', 'Does inside() reject //evil.com?', '<span style="font-size:10.5px;padding:1px 6px;border-radius:6px;background:var(--sel);color:var(--t2);white-space:nowrap">With the agent</span>', 'Sent 14:20') +
                  item('auth/redirect.test.ts:8', 'Add a case for ./settings.', '<span style="font-size:10.5px;padding:1px 6px;border-radius:6px;background:var(--sel);color:var(--t2);white-space:nowrap">With the agent</span>', 'Sent 14:20'))
    rp2 = panel(strip([('Changes', 'i-diff'), ('Review and comments', 'i-chat')], 'Review and comments'), '<div class="pd-ed" style="margin:0">%s</div>' % open_items, phd('Review and comments'))
    add('review-comments-sent', 'Review and comments: sent as one message', F(
        'review-comments-sent', 'Review and comments: after sending',
        'After sending, the two drafts move to Open and say they are with the agent; the thread shows one message listing both comments. The agent’s single reply then marks each comment answered. Comments sent this way keep their place in the diff and the editor.',
        rp2, tl=tl_sent))

    return out
