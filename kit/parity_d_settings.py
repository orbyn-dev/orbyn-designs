"""Part D: Settings › Secrets (redact-settings-*) and Settings › Crew execution profiles (profile-*). add_nav(s) adds the two Settings categories to every
Settings frame; build(B, s) -> list of (id, nav label, html). Classes start with pd-."""
import re
from parity_d_lib import *  # noqa: F401,F403
from parity_d_term import narrowize, dlg, composer_with
from parity_a_lib import Tpl, back_ph, list_ph, srow, grp  # noqa: E402

NAV_PAT = re.compile(r'(<div class="nav(?: on)?" style="height:28px">Scheduled tasks</div>)')
NAV_NEW = '<div class="nav" style="height:28px">Crew</div><div class="nav" style="height:28px">Secrets</div>'


def add_nav(s):
    if '>Secrets</div>' in s and 'height:28px">Crew</div>' in s:
        return s, 0
    s2, n = NAV_PAT.subn(lambda m: m.group(1) + NAV_NEW, s)
    return s2, n


APP_PAT = re.compile(r'<div class="app uni has-side"((?: data-th="[a-z]+")?)(?: style="([^"]*)")?>')
NAV_H = 756  # two more categories need 56 px more window height than the 700 px default


def fit_nav_heights(s):
    """Settings frames that carry the category list get a window tall enough for the two new categories."""
    n = 0
    for m in list(re.finditer(r'<section id="[^"]+">.*?</section>', s, re.S)):
        pass
    out, pos = [], 0
    for m in re.finditer(r'<section id="[^"]+">.*?</section>', s, re.S):
        sec = m.group(0)
        if NAV_PAT.search(sec):
            a = APP_PAT.search(sec)
            if a:
                dth, st = a.group(1), a.group(2)
                if st is None:
                    new = '<div class="app uni has-side"%s style="height:%dpx">' % (dth, NAV_H)
                else:
                    h = re.search(r'height:(\d+)px', st)
                    if h and int(h.group(1)) < NAV_H:
                        new = '<div class="app uni has-side"%s style="%s">' % (dth, st.replace(h.group(0), 'height:%dpx' % NAV_H))
                    elif not h:
                        new = '<div class="app uni has-side"%s style="%s;height:%dpx">' % (dth, st.rstrip(';'), NAV_H)
                    else:
                        new = None
                if new:
                    sec = sec[:a.start()] + new + sec[a.end():]
                    n += 1
        out.append(s[pos:m.start()]); out.append(sec); pos = m.end()
    out.append(s[pos:])
    return ''.join(out), n


def tgl(on=True):
    return '<span class="tgl%s" role="switch" aria-checked="%s"></span>' % (' on' if on else '', 'true' if on else 'false')


def tall(t, h=880):
    return APP_PAT.sub(lambda m: '<div class="app uni has-side"%s style="height:%dpx">' % (m.group(1), h), t, count=1)


def tin(t, mono=False, w=None, bad=False, ph=False):
    cls = 'tin%s%s%s' % (' mono' if mono else '', ' pd-bad' if bad else '', ' ph' if ph else '')
    return '<span class="%s"%s>%s</span>' % (cls, (' style="width:%s"' % w) if w else '', t)


def sel(t, w=None):
    return '<span class="sel"%s>%s%s</span>' % ((' style="min-width:%s;justify-content:space-between"' % w) if w else '', t, ic('i-down'))


def seg3(opts, on):
    return '<span class="pd-seg3" role="group">%s</span>' % ''.join('<span class="%s">%s</span>' % ('on' if o == on else '', o) for o in opts)


def fld(label, ctl, small='', err=''):
    return '<div class="pd-fld"><span>%s</span>%s%s%s</div>' % (label, ctl, ('<small>%s</small>' % small) if small else '', ('<small class="pd-err">%s</small>' % err) if err else '')


# ------------------------------------------------------------------ profiles
PROFILES = [('Careful', 'Claude Code', 'Lead', 'Supervised', 'On', True), ('Fast', 'Codex', 'Builder', 'Auto-accept edits', 'Full', False),
            ('Read-only audit', 'Claude Code', 'Lead', 'Supervised', 'Off', False)]
COLS = 'grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) 62px minmax(0,1.2fr) 66px 28px'


def ptable(rows=PROFILES, bad=None, narrow=False):
    h = '<div class="pd-trow h" style="%s"><span>Name</span><span>Engine</span><span>Tier</span><span>Permissions</span><span>Autopilot</span><span></span></div>' % COLS
    for name, eng, tier, perm, ap, dflt in rows:
        nm = '<b>%s</b>' % name + (' <span class="st beta" style="height:18px;padding:0 7px;font-size:11px;margin-left:6px">Default</span>' if dflt else '')
        e = eng
        if bad and name == bad:
            e = '%s<small>Not signed in</small><small><u>Sign in</u></small>' % eng
        h += ('<div class="pd-trow" style="%s"><span>%s</span><span>%s</span><span>%s</span><span>%s</span><span>%s</span><span>%s</span></div>'
              % (COLS, nm, e, tier, perm, ap, icb('i-more', 'Profile menu')))
    return h


def crew_page(table, extra_top='', intro=True, foot=True):
    h = list_ph('Crew', '<span class="st beta" style="margin-left:10px">Preview</span>')
    body = '<div class="pad" style="gap:0px">' + extra_top
    body += grp('Execution profiles')
    if intro:
        body += '<div class="t3" style="font-size:12.5px;padding:0 0 10px;line-height:1.5">A profile is a named preset: the engine, the model tier, the permission mode and the Autopilot mode. Pick one for a thread or for a crew.</div>'
    body += table
    if foot:
        body += '<div style="display:flex;gap:6px;padding:12px 0"><span class="btn">%sAdd profile</span></div>' % ic('i-plus')
    body += grp('Tiers, limits and digest')
    for lab, small in (('Engine tiers', '3 engines mapped to a tier'), ('Limits', '3 exchanges between two members · 30 posts per member per run'), ('Budget', 'Set when a crew starts · default 1M tokens or $10'), ('Daily digest', '17:00 local time · notification on')):
        body += srow(lab, small, ic('i-right'))
    return h + body + '</div>'


def build(B, s):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    T = Tpl(s)

    def ST(sid, title, para, right, nav_on='Crew', narrow=False, over='', h=None):
        t = T.settings(sid, title, para, right, nav_on=nav_on, width=(640 if narrow else None), over=over)
        return tall(t, h) if (h and not narrow) else t

    # ---- Secrets (W4)
    FORMATS = [('AWS access key', 'AKIA••••••••••••••••', True), ('AWS secret key', '40 characters after an access key', True), ('GitHub token', 'ghp_•••••••••••••', True),
               ('Slack token', 'xoxb-•••••••••', True), ('Private key block', '-----BEGIN … PRIVATE KEY-----', True), ('JSON Web Token', 'eyJ•••••.•••••.•••••', True),
               ('Environment values named like a secret', 'KEY, TOKEN, SECRET, PASSWORD', True)]
    sec_rows = ''.join(srow(n, '<span class="pd-ex">%s</span>' % e, tgl(on)) for n, e, on in FORMATS)
    own = ('<div class="pd-trow h" style="grid-template-columns:minmax(0,1fr) minmax(0,1.4fr) 100px 28px"><span>Name</span><span>Pattern</span><span>Applies to</span><span></span></div>'
           '<div class="pd-trow" style="grid-template-columns:minmax(0,1fr) minmax(0,1.4fr) 100px 28px"><span><b>Stripe live key</b></span><span class="pd-ex">sk_live_[A-Za-z0-9]{24}</span><span>Anywhere</span><span>%s</span></div>'
           '<div class="pd-trow" style="grid-template-columns:minmax(0,1fr) minmax(0,1.4fr) 100px 28px"><span><b>Internal host</b></span><span class="pd-ex">*.corp.example.com</span><span>Anywhere</span><span>%s</span></div>'
           % (icb('i-more', 'Pattern menu'), icb('i-more', 'Pattern menu')))
    sec_right = (list_ph('Secrets') + '<div class="pad" style="gap:0px"><div class="t3" style="font-size:12.5px;line-height:1.5;padding-bottom:6px">Orbyn hides values that look like secrets before they are shown on screen, copied into a message or stored. Reveal shows a value on that screen only.</div>'
                 + grp('Where values are hidden')
                 + srow('Terminal blocks', 'Replaced by a grey mask. Reveal here shows the value on this screen only.', tgl(True))
                 + srow('What agents read', 'A hidden value is replaced by a label such as [hidden: AWS secret key].', tgl(True))
                 + srow('Crew ledger', 'Crew never stores a secret, so this cannot be turned off.', '<span class="pd-lockrow">%sAlways on</span>' % ic('i-lock', 'ic xs'))
                 + grp('Recognised formats') + sec_rows
                 + grp('Your patterns') + own + '<div style="padding:12px 0"><span class="btn">%sAdd pattern</span></div></div>' % ic('i-plus'))
    add('redact-settings', 'Settings › Secrets', ST(
        'redact-settings', 'Settings › Secrets',
        'Settings › Secrets lists where values are hidden (terminal blocks, what agents read, the Crew ledger), the formats Orbyn recognises, and the person’s own patterns. Two of them can be turned off, which is a visible, deliberate step; the Crew ledger cannot, because Crew’s rule is that no object holds a secret. '
        'Each recognised format can be turned off alone and shows what it looks like. Patterns are kept on this computer and are not shared with the repository. This is W4.',
        sec_right, nav_on='Secrets', h=1000))

    def pat_dialog(result, name='Stripe live key', pat='sk_live_[A-Za-z0-9]{24}', bad=False, warn='', mode='Regular expression', sample='STRIPE_KEY=sk_live_4eC39HqLyjWDarjtT1zdp7dc'):
        b = (fld('Name', tin(name)) +
             fld('Pattern', '<div style="display:flex;gap:8px;align-items:center">%s%s</div>' % (tin(pat, mono=True, w='100%', bad=bad), ''), err=('This isn’t a valid pattern: the group opened at position 8 is not closed.' if bad else '')) +
             '<div class="pd-grid2"><div class="pd-fld"><span>Pattern type</span>%s</div><div class="pd-fld"><span>Applies to</span>%s</div></div>' % (seg3(['Text', 'Regular expression'], mode), seg3(['Anywhere', 'Environment values'], 'Anywhere')) +
             fld('Try it on some text', tin(sample, mono=True, w='100%')) + result + (warn or ''))
        return b

    ok_res = ('<div class="pd-pre"><b>Matched 1 value</b><span>STRIPE_KEY=<span class="pd-mask">••••••••••••••••••••••••</span></span></div>')
    add('redact-pattern-add', 'Secrets: add a pattern', ST(
        'redact-pattern-add', 'Secrets: add a pattern', 'Add pattern takes a name, a pattern (plain text or a regular expression) and where it applies. Try it on some text shows what would be hidden before anything is saved, using the same mask as the terminal. Save is enabled once the pattern matches the sample.',
        sec_right, nav_on='Secrets', h=1000,
        over=dlg('Add a pattern', pat_dialog(ok_res), '<span class="ghost">Cancel</span><span class="btn">Add pattern</span>', w=500)))

    add('redact-pattern-error', 'Secrets: invalid pattern', ST(
        'redact-pattern-error', 'Secrets: an invalid pattern', 'A pattern that is not a valid regular expression is not saved. The message says where it is wrong in plain words, the field keeps its text, and Add pattern stays disabled. Red marks the field that failed.',
        sec_right, nav_on='Secrets', h=1000,
        over=dlg('Add a pattern', pat_dialog('<div class="pd-pre"><b>Nothing to test yet</b>Fix the pattern to see what it would hide.</div>', pat='sk_live_([A-Za-z0-9]{24}', bad=True),
                 '<span class="ghost">Cancel</span><span class="btn dis">Add pattern</span>', w=500)))

    broad = ('<div class="banner" style="margin:6px 0">%s<div><b style="font-weight:500">This pattern is very broad.</b> It would hide 38 of the last 40 lines of terminal output. Check the pattern, or add it anyway.</div></div>' % ic('i-info'))
    add('redact-pattern-broad', 'Secrets: a pattern that hides too much', ST(
        'redact-pattern-broad', 'Secrets: a pattern that hides too much', 'Orbyn tests a new pattern against the last 200 lines of the thread’s terminal output. A pattern that would hide nearly everything gets a note with the numbers; the person can still add it, because a broad pattern may be what they mean.',
        sec_right, nav_on='Secrets', h=1000,
        over=dlg('Add a pattern', pat_dialog('<div class="pd-pre"><b>Matched 38 of 40 lines</b>The last 40 lines of this terminal</div>', name='Everything', pat='.*', sample='npm run build', warn=broad),
                 '<span class="ghost">Cancel</span><span class="btn">Add anyway</span>', w=500)))

    off_d = dlg('Turn off Slack tokens?', '', '<span class="ghost">Cancel</span><span class="btn">Turn off</span>', w=440,
                sub='Values that look like Slack tokens will be shown in terminal blocks and may be included in what agents read. You can turn this back on at any time. Values already hidden stay hidden.')
    add('redact-builtin-off', 'Secrets: turning off a format', ST(
        'redact-builtin-off', 'Secrets: turning off a recognised format', 'Turning off a recognised format asks once and says what changes in words: the values are shown and may reach an agent. The default button is Cancel. Crew keeps its own rule whatever this page says, so nothing here can put a secret into the ledger.',
        sec_right, nav_on='Secrets', h=1000, over=off_d))

    sec_n = (list_ph('Secrets') + '<div class="pad" style="gap:0px">' + grp('Where values are hidden')
             + srow('Terminal blocks', 'Replaced by a grey mask.', tgl(True)) + srow('What agents read', 'Replaced by a label.', tgl(True))
             + srow('Crew ledger', 'Cannot be turned off.', '<span class="pd-lockrow">%sAlways on</span>' % ic('i-lock', 'ic xs'))
             + grp('Recognised formats') + sec_rows[:sec_rows.index('<div class="srow">', sec_rows.index('Slack'))] + '</div>')
    add('redact-settings-narrow', 'Secrets: narrow window', ST(
        'redact-settings-narrow', 'Settings › Secrets in a narrow window', 'In a narrow window the category list folds away, as in every Settings page, and the page is one column. Rows keep their switch at the right; the example text under a format is cut with an ellipsis.',
        sec_n, nav_on='Secrets', narrow=True))

    # ---- Profiles (W8)
    add('profile-list', 'Settings › Crew: execution profiles', ST(
        'profile-list', 'Settings › Crew: execution profiles',
        'Settings › Crew lists the execution profiles: named presets of engine, model tier, permission mode and Autopilot mode. The Default profile is used for a new thread or crew that does not pick one. Each row’s menu has Edit, Duplicate, Make default and Delete. '
        'The permission modes are the ones the composer offers (Supervised, Auto-accept edits, Auto, Full access); Autopilot is Off, On or Full, as in Crew. Tiers, limits, budget and the daily digest are on the same page below (drawn in Crew Designs). This is W8.',
        crew_page(ptable()), h=800))

    ed = (back_ph('Crew', 'Edit profile · Careful') + '<div class="pad" style="gap:16px">'
          + fld('Name', tin('Careful', w='100%')) +
          '<div class="pd-grid2">%s%s</div>' % (fld('Engine', sel('Claude Code', '100%') + '', small='Signed in'),
                                                  fld('Model tier', seg3(['Lead', 'Builder', 'Scout'], 'Lead'), small='The tier maps to a model in Engine tiers.')) +
          '<div class="pd-grid2">%s%s</div>' % (fld('Permission mode', sel('Supervised', '100%'), small='Ask before commands and file changes.'),
                                                 fld('Autopilot', seg3(['Off', 'On', 'Full'], 'On'), small='High risk waits for you before merging.')) +
          '<div class="srow"><div class="lab2"><b>Use for new threads</b><small>This is the Default profile.</small></div>%s</div>' % tgl(True)
          + '<div style="display:flex;gap:6px;align-items:center"><span style="color:var(--red)">Delete…</span><span style="flex:1"></span><span class="ghost">Cancel</span><span class="btn">Save</span></div></div>')
    add('profile-editor', 'Settings › Crew: edit a profile', ST(
        'profile-editor', 'Settings › Crew: edit a profile', 'A profile has a name, an engine, a model tier, a permission mode and an Autopilot mode. The tier, not a model name, is chosen here; Engine tiers says which model each engine uses for each tier. Use for new threads makes this the Default. Delete is at the bottom left and asks before it deletes.',
        ed, h=800))

    ed_dup = ed.replace(fld('Name', tin('Careful', w='100%')), fld('Name', tin('Fast', w='100%', bad=True), err='A profile called Fast already exists. Choose another name.'))
    ed_dup = ed_dup.replace('Edit profile · Careful', 'New profile').replace('<span class="btn">Save</span>', '<span class="btn dis">Save</span>')
    add('profile-duplicate', 'Settings › Crew: duplicate name', ST(
        'profile-duplicate', 'Settings › Crew: a name already used', 'Names are unique. A name that is already used shows the message under the field, keeps what was typed and leaves Save disabled. Names are compared without regard to capital letters.',
        ed_dup, h=800))

    add('profile-none', 'Settings › Crew: no profiles', ST(
        'profile-none', 'Settings › Crew: no profiles yet', 'With no profile, threads use the engine’s own settings, as today. The empty state says so and offers three starting points the person can edit: Careful, Fast and Read-only audit. Nothing is created until one is chosen.',
        crew_page('<div class="pd-empty" style="padding:24px 0">%s<b>No profiles yet</b><span>Threads use each engine’s own settings. Add a profile to reuse a set of choices.</span>'
                  '<div style="display:flex;gap:6px;flex-wrap:wrap;justify-content:center;margin-top:6px"><span class="ghost">Start from Careful</span><span class="ghost">Start from Fast</span><span class="ghost">Start from Read-only audit</span></div></div>' % ic('i-sliders', 'ic big'),
                  intro=True, foot=False), h=800))

    inv_rows = [r for r in PROFILES]
    add('profile-invalid', 'Settings › Crew: a profile that can’t be used', ST(
        'profile-invalid', 'Settings › Crew: a profile that can’t be used',
        'A profile whose engine is not installed or not signed in stays in the list and says why on its row, with the fix beside it. A thread or crew that picks it is told, and asked to choose another profile or engine; Orbyn never swaps the engine silently. Nothing here is red, because nothing has failed.',
        crew_page(ptable(bad='Fast'), extra_top='<div class="banner" style="margin:0 0 8px">%s<div>1 profile can’t be used until Codex is signed in. Threads that pick it ask you to choose another.</div></div>' % ic('i-info')), h=800))

    dd = dlg('Delete “Careful”?', '', '<span class="ghost">Cancel</span><span class="danger">Delete profile</span>', w=460,
             sub='2 threads and 1 crew use this profile. They keep the choices they started with. New threads and crews can’t pick it, and the Default moves to Fast.')
    add('profile-in-use', 'Settings › Crew: deleting a profile in use', ST(
        'profile-in-use', 'Settings › Crew: deleting a profile that is in use', 'Deleting a profile that threads or a crew use says how many, and what happens: running work keeps the choices it started with, and the Default moves to the next profile. The default button is Cancel; the red button is the destructive one.',
        crew_page(ptable()), over=dd, h=800))

    add('profile-narrow', 'Settings › Crew: narrow window', ST(
        'profile-narrow', 'Settings › Crew in a narrow window', 'In a narrow window the profile table becomes a list: the name and Default mark on the top line and the engine, tier, permission mode and Autopilot mode on a second line in grey, with the menu at the right.',
        (list_ph('Crew') + '<div class="pad" style="gap:0px">' + grp('Execution profiles') + ''.join(
            '<div class="pd-trow" style="grid-template-columns:minmax(0,1fr) 28px;min-height:56px"><span><b>%s</b>%s<small>%s · %s · %s · Autopilot %s</small></span><span>%s</span></div>'
            % (n, ' <span class="st beta" style="height:18px;padding:0 7px;font-size:11px;margin-left:6px">Default</span>' if d else '', e, t, p, a, icb('i-more', 'Profile menu')) for n, e, t, p, a, d in PROFILES)
         + '<div style="padding:12px 0"><span class="btn">%sAdd profile</span></div></div>' % ic('i-plus')), narrow=True))

    # ---- profile pickers
    PICK = lambda items: ('<div class="menu" role="menu" aria-label="Profile" style="left:28px;bottom:94px;width:360px;position:absolute;padding:6px">%s</div>' % items)
    rows = ''
    for n, e, t, p, a, d in PROFILES:
        rows += ('<div class="pd-pick%s" role="menuitem">%s<span class="pd-pt"><b>%s</b>%s<small>%s · %s · %s · Autopilot %s</small></span>%s</div>'
                 % (' on' if n == 'Careful' else '', ic('i-sliders'), n, ' <span class="t3" style="font-weight:400">Default</span>' if d else '', e, t, p, a, ic('i-check') if n == 'Careful' else ''))
    rows += '<div class="msep"></div><div class="pd-pick">%s<span class="pd-pt">Manage profiles…</span></div>' % ic('i-gear')
    rows += '<div class="pd-pick" style="color:var(--t3);font-size:11.5px;line-height:1.4;min-height:0"><span class="pd-pt">Choosing a profile sets the engine, tier and permission mode for this thread. You can still change each one.</span></div>'
    comp = B.ecomp.replace('<span class="pick">Opus 5.5', '<span class="pick on">%sCareful%s</span><span class="pick">Opus 5.5' % (ic('i-sliders'), ic('i-down')), 1)
    TLP = thread(you('Audit the redirect code for open redirects.'), say('I’ll read the code and report what I find without changing anything.'))
    ph = ph_variant(B.ph, False, False)
    SIDE = left_bar(project_tree('', False, True))
    add('profile-picker-composer', 'Composer: profile picker', frame(B, 'profile-picker-composer', 'Composer: choosing a profile',
        'The composer has a profile picker beside the engine pick. The menu lists the profiles with their engine, tier, permission mode and Autopilot mode, marks the current one and links to Manage profiles. Choosing a profile sets the engine, model tier and permission mode for this thread, and the picks beside it show the result; '
        'changing one of them afterwards is allowed and the picker then reads “Careful · edited”. A thread without a profile shows “No profile”.',
        SIDE, '', PICK(rows), ph=ph, tl=TLP, ecomp=comp))

    body_c = (fld('Goal', '<div class="tin" style="height:auto;min-height:48px;white-space:normal;align-items:flex-start;padding:8px 10px">Fix the failing end-to-end login test and prove the fix with checks.</div>') +
              '<div class="pd-grid2">%s%s</div>' % (fld('Profile for the lead', sel('Careful', '100%'), small='Claude Code · Lead tier'), fld('Profile for workers', sel('Fast', '100%'), small='Codex · Builder tier')) +
              fld('Budget', '<div style="display:flex;gap:8px;align-items:center">%s<span class="t3" style="font-size:12px">Default from Settings › Crew</span></div>' % tin('1M tokens or $10', w='170px')))
    add('profile-picker-crew', 'Crew: profile for a crew', frame(B, 'profile-picker-crew', 'Crew: choosing profiles when a crew starts',
        'Starting a crew asks for the goal, a profile for the lead, a profile for the workers, and the budget (set when the crew starts, with a default from Settings › Crew). A worker can still be given a different profile on its brief (a Taskboard card’s Reassign engine menu). '
        'Preview, like Crew. This dialog follows the budget dialog drawn in Crew Designs (crew-budget-start); see the questions on the PR.',
        SIDE, '', dlg('Start a crew', body_c, '<span class="ghost">Cancel</span><span class="btn">Start crew</span>', w=520,
                      sub='The lead splits the goal into briefs and routes them. You can change a profile for one brief later.'),
        ph=ph, tl=TLP, ecomp=B.ecomp))
    return out
