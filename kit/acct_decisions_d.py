"""Part D decisions of record (coordinator list items 1 to 13) applied to the Part D frames of Engineer Designs. apply(s) -> s."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acct_decisions import span, edit, rep, desc, add_desc, add_section, remove_section, retitle  # noqa: E402
from acct_lib import svg, dlg, ic, tin, sel, seg3, fld, tgl, srow, grp, list_ph, Tpl, Base, thread, you, say  # noqa: E402


def sec_of(s, sid):
    a, b = span(s, sid)
    return s[a:b]


def clone(s, src, sid, h2, d):
    x = sec_of(s, src)
    x = x.replace('id="%s"' % src, 'id="%s"' % sid, 1)
    return re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (h2, d), x, count=1, flags=re.S)


# ---------------------------------------------------------------- the one Start a crew dialog (item 12)
def start_crew_dialog(goal, evidence='', profile='Careful'):
    body = (fld('Goal', '<div class="tin" style="height:auto;min-height:48px;white-space:normal;align-items:flex-start;padding:8px 10px;width:100%">' + goal + '</div>')
            + evidence
            + '<div class="pd-grid2">%s%s</div>' % (
                fld('Profile', sel(profile, '100%'), small='Sets the engine tier, permission mode and Autopilot mode. Change any of them for this crew.'),
                fld('Budget', tin('1M tokens or $10', w='100%'), small='Set when a crew starts. The default is in Settings › Crew.'))
            + fld('Autopilot mode', seg3(['Off', 'On', 'Full'], 'On'), small='From the profile “Careful”. Without a profile the mode is Full, the default.'))
    return dlg('Start a crew', body, '<span class="ghost">Cancel</span><span class="btn">Start crew</span>', w=520,
               sub='The lead splits the goal into briefs and routes them. You can change a profile for one brief later.')


EVID = ('<div class="pd-fld"><span>Evidence</span><span class="pd-chip"><svg class="ic xs" aria-hidden="true"><use href="#i-term"/></svg><b>npm test · exit 1 · 7 lines</b><span class="pd-x"></span></span></div>')


def crew_dialogs(s):
    s = edit(s, 'profile-picker-crew', lambda x: re.sub(r'<div class="scrim">.*?</div></div></div></main>', lambda m: start_crew_dialog('Fix the failing end-to-end login test and prove the fix with checks.') + '</main>', x, count=1, flags=re.S))
    s = edit(s, 'profile-picker-crew', lambda x: re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Crew: the Start a crew dialog</h2><p>Starting a crew is one dialog: the goal, a Profile (it sets the engine tier, the permission mode and the Autopilot mode, and any of them can be changed for this crew), the Budget (set when the crew starts, with a default in Settings › Crew) and the Autopilot mode (Full is the default when no profile sets one). '
                                                      'A brief on the Taskboard can still be given another profile (Reassign engine). Preview, like Crew. Crew Designs’ budget dialog (crew-budget-start) is changed separately to match.</p>', x, count=1, flags=re.S))
    # Ask Crew to fix: any thread; with no crew it offers Start a crew with this brief
    s = edit(s, 'block-ask-crew', lambda x: re.sub(r'This is a Preview feature, like Crew\. It is not shown in a thread without a crew\.',
                                                   'This is a Preview feature, like Crew. Ask Crew to fix is available in any thread. In a thread with no crew the same action reads “Start a crew with this brief” and opens the Start a crew dialog already filled in (block-start-crew).', x))
    sc = clone(s, 'block-ask-crew', 'block-start-crew', 'Terminal: start a crew with this brief',
               'In a thread with no crew, Ask Crew to fix reads “Start a crew with this brief”. It opens the Start a crew dialog filled in from the block: the goal from the failing test, the block attached as evidence (secrets hidden), and the profile. Nothing starts until Start crew is pressed. '
               'The same dialog is used from the Crew page and the composer (profile-picker-crew).')
    sc = re.sub(r'<div class="scrim">.*?</div></div></div></main>', lambda m: start_crew_dialog('Fix the failing end-to-end test e2e/login.spec.ts: it expects /settings after sign-in but gets /home.', EVID) + '</main>', sc, count=1, flags=re.S)
    s = add_section(s, 'block-ask-crew', 'block-start-crew', sc)
    return s


# ---------------------------------------------------------------- full-screen program ends as one block (item 2)
def fullscreen(s):
    x = sec_of(s, 'block-default')
    x = x.replace('id="block-default"', 'id="block-fullscreen-ended"', 1)
    x = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Terminal: after a full-screen program</h2><p>When a full-screen program exits (here vim notes.md) the blocks return with ONE block for it: its command, its exit status and time, and the text “Full-screen program, output not kept”. Its screen output is not stored, so Copy output, Filter and Find are not offered on this block; Run again is. Orbyn tells such a program apart by the terminal’s alternate screen, not by the command’s name.</p>', x, count=1, flags=re.S)
    blk = ('<div class="pd-blks"><div class="pd-blk" role="group" aria-label="Command vim notes.md"><div class="pd-bh"><span class="pd-mk"><svg class="ic xs" aria-hidden="true"><use href="#i-check"/></svg></span><span class="pd-cmd">vim notes.md</span><span class="pd-meta">exit 0 · 38 s</span>'
           '<span class="pd-bacts" role="toolbar" aria-label="Block actions"><span class="icb" role="button" aria-label="Run again" title="Run again"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg></span></span></div>'
           '<div class="pd-out" style="color:var(--t3);font-family:var(--sans);font-size:12.5px">Full-screen program, output not kept</div></div></div>')
    x = re.sub(r'<div class="pd-blks">.*?</div></div></div><div class="pd-prompt">', lambda m: blk + '<div class="pd-prompt">', x, count=1, flags=re.S)
    assert 'Full-screen program, output not kept' in x
    s = add_section(s, 'block-fullscreen', 'block-fullscreen-ended', x)
    return edit(s, 'block-fullscreen', lambda y: rep(y, 'When the program exits the blocks come back with one block for the program (its command, exit code and time), and its screen output is not kept.',
                                                     'When the program exits the blocks come back with ONE block for the program: its command and exit status, and the text “Full-screen program, output not kept” (see block-fullscreen-ended).', must=False))


# ---------------------------------------------------------------- redaction (items 4 and 5)
def redaction(s):
    s = edit(s, 'redact-revealed', lambda x: re.sub(r'The block hides its values again when the person presses Hide again, when the thread is closed, or after two minutes\.',
                                                    'Reveal hides again after 2 minutes, or when the person leaves the thread or the tab, whichever comes first; Hide again does it at once.', x))

    def settings(x):
        x = rep(x, '<small>A hidden value is replaced by a label such as [hidden: AWS secret key].</small>',
                '<small>On by default. A hidden value is replaced by a label such as [hidden: AWS secret key]. It can be switched off for one project, with a warning (below).</small>')
        x = rep(x, '<div class="lab2"><b>Crew ledger</b><small>Crew never stores a secret, so this cannot be turned off.</small></div>',
                '<div class="lab2"><b>Crew ledger and Crew objects</b><small>Locked on. No Crew object holds a secret: this is a hard rule, so it can’t be switched off, for any project.</small></div>')
        row = ('<div class="srow"><div class="lab2"><b>Projects with redaction off</b><small>orbyn-engine · its threads show “Redaction off” in the header, and agents read its values as they are.</small></div><span class="ghost">Manage</span></div>')
        x = rep(x, '<div class="grp" style="padding:18px 0 4px">Recognised formats</div>', row + '<div class="grp" style="padding:18px 0 4px">Recognised formats</div>')
        return add_desc(desc(x, 'Two of them can be turned off, which is a visible, deliberate step; the Crew ledger cannot, because Crew’s rule is that no object holds a secret.',
                             '“What agents read” is on by default and can be switched off per project, a visible, deliberate step with a warning and a “Redaction off” indicator in that project’s threads; Terminal blocks can be turned off too. The ledger and every Crew object are locked on: “no secrets in any object” is a hard rule, and the row says why.'),
                        'Pattern changes apply to new output.')
    s = edit(s, 'redact-settings', settings)

    T = Tpl(s)
    right = None
    x = sec_of(s, 'redact-settings')
    m = re.search(r'<div class="r">.*</div></div></div></main>', x, re.S)
    off = clone(s, 'redact-settings', 'redact-off-project', 'Secrets: turn off redaction for a project',
                'Switching “What agents read” off for one project asks once and says what changes: agents in that project read secret-looking values as they are, and may repeat them in messages, commands and files. The default button is Cancel; the project’s threads then show “Redaction off” in the header until it is turned back on. '
                'Terminal blocks and Crew objects are not affected: the ledger and Crew objects stay locked on.')
    body = ('<div class="ac-note" style="margin:0">%s<div><b>Agents will see real secrets in this project.</b> Values such as keys and tokens in files, terminal output and environment variables are sent to the engine as they are.</div></div>' % ic('i-alert', 'ic sm')
            + fld('Project', sel('orbyn-engine', '100%')))
    off = off.replace('</main>', dlg('Turn off redaction for orbyn-engine?', body, '<span class="ghost">Cancel</span><span class="danger">Turn off redaction</span>', w=500,
                                     sub='Only this project is affected. You can turn it back on at any time.') + '</main>', 1)
    s = add_section(s, 'redact-settings', 'redact-off-project', off)
    T = Tpl(s)
    chip_html = '<span class="st" style="background:var(--sel);color:var(--t1)" title="Redaction is off for this project"><i class="sd"></i>Redaction off</span>'
    ind = T.chat('redact-off-indicator', 'Secrets: the “Redaction off” indicator',
                 'While redaction is off for a project its threads show “Redaction off” in the header, beside the branch, until it is turned back on. The chip is neutral, not red: nothing failed, but the person should always be able to see that agents in this thread read secrets as they are. Clicking it opens Settings › Secrets.',
                 thread(you('Why does the deploy script fail?'), say('It reads AWS_ACCESS_KEY_ID from the environment. I can see the value, because redaction is off for this project.')), chip_html=chip_html)
    s = add_section(s, 'redact-off-project', 'redact-off-indicator', ind)
    return s


# ---------------------------------------------------------------- editor limit and the outside editor (items 6 and 7)
def editor(s):
    def large(x):
        x = rep(x, '<b style="font-weight:500">Large file · 14.2 MB.</b> Showing the first 5,000 lines read-only so the app stays responsive.',
                '<b style="font-weight:500">Large file · 14.2 MB.</b> Over the 5 MB limit (proposed). Showing the first 5,000 lines (proposed) read-only so the app stays responsive.')
        return desc(x, 'Files over 5 MB open read-only and show their first 5,000 lines', 'Files over 5 MB (proposed limit) open read-only and show their first 5,000 lines (also proposed)')
    s = edit(s, 'editor-large', large)

    def filemenu(x):
        x = rep(x, 'Open in editor<span class="k">⌥↵</span>', 'Open in an outside editor<span class="k">⌥↵</span>')
        return add_desc(x, 'Open in an outside editor uses the favourite editor picker (the editor chosen in Settings › General), and sits in the same three places everywhere: here, the editor tab’s ⋯ menu and the Details popover. Open opens the file in Orbyn’s own editor tab.')
    s = edit(s, 'explorer-file-menu', filemenu)

    # the Details popover row, in every frame that draws it
    n = s.count('<span class="dl">Open in editor</span>')
    s = s.replace('<span class="dl">Open in editor</span>', '<span class="dl">Open in an outside editor</span>')
    s = re.sub(r'aria-label="Open in editor" tabindex="0"', 'aria-label="Open in an outside editor" tabindex="0"', s)
    s = edit(s, 'details-popover', lambda x: desc(x, 'then Open in editor.', 'then Open in an outside editor (⌘O), which uses the favourite editor picker.'))
    s = edit(s, 'editor-default', lambda x: desc(x, 'Open in an outside editor stays in the Details popover (⌘O).',
                                                  'Open in an outside editor is in the tab’s ⋯ menu (editor-tab-menu), the file menu in the left bar and the Details popover (⌘O), all using the favourite editor picker.'))

    ed = sec_of(s, 'editor-default')
    new = ed.replace('id="editor-default"', 'id="editor-tab-menu"', 1)
    new = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Editor: the tab’s more menu and the editor picker</h2><p>The ⋯ in the editor tab’s header opens Copy path, Copy relative path, Reveal in the left bar, Open in an outside editor and Close tab. Open in an outside editor opens the file in the favourite editor (here Cursor); the arrow opens the picker of installed editors, with the favourite marked, and “Choose favourite in Settings” opens Settings › General. '
                 'The picker is the one the app already has; the same list is used by the file menu and the Details popover.</p>', new, count=1, flags=re.S)
    items = [('i-copy', 'Copy path', ''), ('i-copy', 'Copy relative path', ''), ('i-folder', 'Reveal in the left bar', ''), ('-', '', ''), ('i-edit', 'Open in an outside editor', 'Cursor ›'), ('-', '', ''), ('i-x', 'Close tab', '⌘W')]
    mh = '<div class="menu" role="menu" aria-label="Editor tab" style="right:84px;top:120px;width:240px;left:auto">'
    for ic_, t, k in items:
        mh += '<div class="msep"></div>' if ic_ == '-' else '<div class="mi on" role="menuitem">%s%s<span class="k">%s</span></div>' % (svg(ic_, 'ic sm'), t, k) if t.startswith('Open in an') else '<div class="mi" role="menuitem">%s%s<span class="k">%s</span></div>' % (svg(ic_, 'ic sm'), t, k)
    mh += '</div>'
    pick = ('<div class="menu" role="menu" aria-label="Open in" style="right:-160px;top:176px;width:230px;left:auto"><div class="mh2">Open in</div>'
            '<div class="mi" role="menuitem"><span class="mono" style="width:16px"></span>Cursor<span class="k">Favourite ✓</span></div><div class="mi" role="menuitem"><span class="mono" style="width:16px"></span>Visual Studio Code</div><div class="mi" role="menuitem"><span class="mono" style="width:16px"></span>Zed</div>'
            '<div class="mi" role="menuitem"><span class="mono" style="width:16px"></span>Xcode</div><div class="msep"></div><div class="mi" role="menuitem">%sChoose favourite in Settings…</div></div>' % svg('i-gear', 'ic sm'))
    new = new.replace('</main>', mh + '</main>', 1)
    s = add_section(s, 'editor-default', 'editor-tab-menu', new)
    pk = ed.replace('id="editor-default"', 'id="editor-open-outside"', 1)
    pk = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Editor: choosing the outside editor</h2><p>The picker lists the editors found on this computer. The favourite is marked and is what ⌘O and Open in an outside editor use; picking another editor here opens the file in it once and does not change the favourite. “Choose favourite in Settings…” opens Settings › General. With none found the picker says so and shows how to set an editor command.</p>', pk, count=1, flags=re.S)
    pk = pk.replace('</main>', mh.replace('right:84px;top:120px', 'right:84px;top:120px') + pick.replace('right:-160px;top:176px', 'right:330px;top:176px') + '</main>', 1)
    s = add_section(s, 'editor-tab-menu', 'editor-open-outside', pk)
    return s


# ---------------------------------------------------------------- revert a hunk (items 8 and 9)
def hunks(s):
    s = edit(s, 'hunk-reverted', lambda x: rep(x, '<span class="ta"><span class="ghost sm">Dismiss</span></span>', '<span class="ta"><span class="ghost sm">Undo · 10 s</span><span class="ghost sm">Dismiss</span></span>'))
    s = edit(s, 'hunk-reverted', lambda x: re.sub(r'It does not offer Undo, because.*?in the thread\.', 'The message offers Undo for 10 seconds, which puts the lines back as they were; after that the message goes away and the thread’s checkpoints can bring the lines back. The agent’s earlier edit is still in the thread either way.', x, count=1, flags=re.S))
    s = edit(s, 'hunk-revert-confirm', lambda x: rep(x, 'This can’t be undone from here. Copy the lines first if you may want them back.', 'You can undo it for 10 seconds afterwards; after that the thread’s checkpoints can bring the lines back.'))
    s = edit(s, 'hunk-revert-confirm', lambda x: re.sub(r'in words that say what changes and that it can’t be undone from here \(the agent can still redo the edit\)', 'in words that say what changes and that it can be undone for 10 seconds afterwards', x, count=1))
    st = clone(s, 'hunk-actions', 'hunk-revert-staged', 'Changes: reverting a staged hunk',
               'Revert hunk is off for a hunk that is staged, with the reason in a tip: “Staged: unstage it in your Git tool first”. Orbyn’s Changes tab is read-only for staging and has no unstage button, so the reason points to the Git tool the person uses. Editing a line is off for the same reason. Nothing here is red: a staged hunk is not an error.')
    st = rep(st, '<span class="pd-hb"><svg class="ic xs" aria-hidden="true"><use href="#i-left"/></svg>Revert hunk</span>',
             '<span class="pd-hb" aria-disabled="true" style="opacity:.45">%sRevert hunk</span>' % svg('i-left', 'ic xs'))
    st = rep(st, '<div class="d2"><div class="hh2 pd-hh">', '<div class="d2" style="position:relative"><div class="pd-tip" style="right:10px;top:30px;z-index:3">Staged: unstage it in your Git tool first</div><div class="hh2 pd-hh">')
    s = add_section(s, 'hunk-actions', 'hunk-revert-staged', st)
    return s


# ---------------------------------------------------------------- the batched send (item 10)
def batch(s):
    def conf(x, expanded=False):
        msg = ('<div class="pd-pre" style="margin-top:6px"><b>Review comments on fix/login (2)</b>\nauth/redirect.ts:15: Does inside() reject //evil.com?\nauth/redirect.test.ts:8: Add a case for ./settings.</div>' if expanded else '')
        ex = ('<div style="display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--t2)"><svg class="ic xs" aria-hidden="true"><use href="#%s"/></svg>The exact message the engine receives</div>%s' % ('i-down' if expanded else 'i-right', msg))
        grp1 = ('<div class="pd-fld" style="gap:6px"><span>2 comments in 2 files</span>'
                '<div class="pd-li"><b style="font-weight:500;color:var(--t1)">auth/redirect.ts <span class="t3" style="font-weight:400">· 1 comment</span></b><div><span class="mono">auth/redirect.ts:15</span> Does inside() reject //evil.com?</div></div>'
                '<div class="pd-li"><b style="font-weight:500;color:var(--t1)">auth/redirect.test.ts <span class="t3" style="font-weight:400">· 1 comment</span></b><div><span class="mono">auth/redirect.test.ts:8</span> Add a case for ./settings.</div></div></div>')
        d = ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Send 2 comments to the engine?" style="width:500px"><h4>Send 2 comments to the engine?</h4>'
             '<p>They go together as one message, so the agent can fix everything in a single pass and reply once.</p>%s%s'
             '<div class="pd-lockrow"><svg class="ic xs" aria-hidden="true"><use href="#i-shield"/></svg><span>Each comment is sent with the lines it is on. Secrets in those lines are hidden first.</span></div>'
             '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Send 2 comments</span></div></div></div>' % (grp1, ex))
        return re.sub(r'<div class="scrim">.*?</div></div></div></main>', lambda m: d + '</main>', x, count=1, flags=re.S)
    s = edit(s, 'review-comments-send-confirm', lambda x: add_desc(conf(x), 'The dialog says “N comments in M files”, groups them by file with each comment’s file:line and text, and has one Send button. The exact message the engine receives is under an expander (open in review-comments-send-confirm-message).'))
    ex = conf(clone(s, 'review-comments-send-confirm', 'review-comments-send-confirm-message', 'Review and comments: the exact message', 'Under “The exact message the engine receives” the dialog shows the one message as the engine gets it: a heading with the count, then each comment as file:line and its text, in the order they were written. Nothing else is added.'), expanded=True)
    return add_section(s, 'review-comments-send-confirm', 'review-comments-send-confirm-message', ex)


# ---------------------------------------------------------------- profiles (item 11) and permission names
def profiles(s):
    s = s.replace('Auto-accept edits', 'Auto edits')
    s = s.replace('<b>Fast</b></span><span>Codex</span><span>Builder</span><span>Auto edits</span><span>Full</span>', '<b>Fast</b></span><span>Codex</span><span>Builder</span><span>Auto</span><span>On</span>')
    s = s.replace('<b>Read-only audit</b></span><span>Claude Code</span><span>Lead</span><span>Supervised</span><span>Off</span>', '<b>Hands-off</b></span><span>Claude Code</span><span>Lead</span><span>Full access</span><span>Full</span>')
    s = s.replace('<span>Builder</span><span>Auto edits</span><span>Full</span>', '<span>Builder</span><span>Auto</span><span>On</span>')
    s = s.replace('Codex · Builder · Auto edits · Autopilot Full', 'Codex · Builder · Auto · Autopilot On')
    s = s.replace('Claude Code · Lead · Supervised · Autopilot Off', 'Claude Code · Lead · Full access · Autopilot Full')
    s = s.replace('Read-only audit', 'Hands-off')
    for k in ('Hands-off', 'Auto edits'):
        assert k in s
    s = edit(s, 'profile-list', lambda x: add_desc(x, 'There are four permission modes: Supervised, Auto edits, Auto and Full access. There is no read-only mode. The sample profiles are Careful (Supervised), Fast (Auto) and Hands-off (Full access).'))
    return s


def apply(s):
    s = profiles(s)
    s = crew_dialogs(s)
    s = fullscreen(s)
    s = redaction(s)
    s = editor(s)
    s = hunks(s)
    s = batch(s)
    return s
