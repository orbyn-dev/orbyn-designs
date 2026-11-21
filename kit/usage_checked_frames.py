"""Usage limit readouts: the "Checked N min ago" label, its refreshing state and its failed state (Engineer, Beta): 19 new frames, prefix usage-checked-.

Code decides (orbyn-engineering origin/main, read only): web/src/lib/limitsStore.ts (one 5-minute window per engine instance, an automatic check inside it is answered from memory,
a person's refresh goes out at once; a failed automatic check keeps the last good answer, a failed manual one reports its error; `limitsAge(key)` is the age of the last good answer and
is not shown anywhere yet), web/src/lib/format.ts `agoWords` ("just now", "2 min ago", "3 hr ago", "1 d ago": how stale a list is; the pull request toolbar footer reads "Updated 2 min ago"),
features/usage/UsagePage.tsx (Refresh limits icon button in the page bar, disabled with a spinning icon while it runs), features/thread/composer/ComposerExtras.tsx InlineLimits
(the /usage-limits panel: "Usage limits", Close, "Checking limits...", lines "<label>: N% used, resets in 38 min."), features/thread/details/DetailsRows.tsx (the Limits row, "5h 62% left").
Issue #989 (J19): the label has no frame and no text in the app yet.
Frames come back as (id, title, label, description, body) tuples for the section builder.
"""
import re


def build(src):
    def sec(i):
        m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), src, re.S)
        assert m, i
        return m.group(0)

    def sub(text, old, new, count=1):
        assert text.count(old) == count, (old[:80], text.count(old))
        return text.replace(old, new)

    def ic(n, c='ic sm', style=''):
        return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (c, (' style="%s"' % style) if style else '', n)

    out = []

    def add(sid, title, desc, body):
        out.append((sid, title, 'Beta', desc, body))

    # ------------------------------------------------------------ the pieces
    AGE = {'fresh': 'Checked just now', 'minutes': 'Checked 5 min ago', 'old': 'Checked 3 hr ago', 'failed': 'Checked 12 min ago'}

    def label(state):
        if state == 'refreshing':
            return '<span class="upd" role="status">Checking…</span>'
        return '<span class="upd">%s</span>' % AGE[state]

    def refresh(state, name='Refresh limits'):
        if state == 'refreshing':
            return ('<span class="icb" role="button" aria-label="%s" aria-disabled="true"><i class="spin" aria-hidden="true" style="width:13px;height:13px;border-width:2px;border-color:var(--line2);border-top-color:var(--t1)"></i></span>' % name)
        if state == 'failed':
            return '<span class="icb on" role="button" aria-label="Try again" title="Try again">%s</span>' % ic('refresh')
        return '<span class="icb" role="button" aria-label="%s" title="%s">%s</span>' % (name, name, ic('refresh'))

    # ------------------------------------------------------------ the Usage page
    def page_body(narrow, state):
        t = sec('usage-claude-windows-narrow' if narrow else 'usage-claude-windows-near')
        t = t[t.index('<div class="stage">'):]
        t = t[:t.rindex('</section>')]
        t = sub(t, '<div class="acts"></div>', '<div class="acts">%s%s</div>' % (label(state), refresh(state)))
        if not narrow:
            t = sub(t, 'width:93%', 'width:41%')
            t = sub(t, '93% used', '41% used')
            t = sub(t, '<span class="st "><i class="sd"></i>Near the limit</span>', '')
        if state == 'failed':
            note = ('<div class="banner err" role="alert" style="margin:10px 0 0">%s<div>Couldn’t check limits. Showing the answer from 12 min ago.</div>'
                    '<div class="end"><span class="ghost sm" role="button">Try again</span></div></div>' % ic('alert', 'ic sm', 'flex:none;color:var(--red)'))
            t = sub(t, '<div class="pad" style="padding-top:0">', '<div class="pad" style="padding-top:0">' + note)
        return t

    # ------------------------------------------------------------ the /usage-limits panel above the composer
    def panel_body(narrow, state):
        t = sec('provider-picker-narrow' if narrow else 'provider-picker')
        a = t.index('<div class="stage">')
        i = t.index('<div class="tl">')
        e = t.index('<div class="ecomp">')
        m = t.index('<div class="menu mpick"')
        head, comp = t[a:i], t[e:m]
        assert t.endswith('</div></div></main></div></div></div></section>')
        tail = '</div></main></div></div></div>'
        comp = sub(comp, 'Opus 5.5<svg', 'GPT-5.5<svg')
        tl = '<div class="tl"><div class="col"><div class="you">/usage-limits</div></div></div>'
        lines = ('<div style="color:var(--t1)">5h: 38%% used, resets in %s.</div><div style="color:var(--t1)">Weekly: 12%% used, resets in 6 days.</div>'
                 % ('1 hr' if state in ('old', 'failed') else '38 min'))
        fail = ''
        if state == 'failed':
            fail = ('<div role="alert" style="display:flex;align-items:center;gap:8px;margin-top:6px;padding:7px 10px;border-radius:8px;background:var(--red-bg);color:var(--t1)">'
                    '%s<span style="flex:1;min-width:0">Couldn’t check limits. Showing the answer from 12 min ago.</span><span class="ghost sm" role="button">Try again</span></div>'
                    % ic('alert', 'ic sm', 'flex:none;color:var(--red)'))
        panel = ('<div class="composer-panel" role="region" aria-label="Usage limits" style="margin:0 28px 8px;max-width:660px;padding:8px 12px;border:1px solid var(--line2);border-radius:10px;'
                 'background:var(--raise);font-size:12.5px;display:flex;flex-direction:column;gap:4px;flex:none">'
                 '<div style="display:flex;align-items:center;gap:8px"><strong style="font-weight:500;color:var(--t1);margin-right:auto">Usage limits</strong>%s%s'
                 '<span class="icb" role="button" aria-label="Close usage limits" title="Close usage limits">%s</span></div>%s%s</div>'
                 % (label(state), refresh(state), ic('x'), lines, fail))
        return head + tl + panel + comp + tail

    # ------------------------------------------------------------ the details popover Limits row
    def row_body(state):
        t = sec('thread-details-limit-near')
        t = t[t.index('<div class="stage">'):t.rindex('</section>')]
        old = ('<span class="dv"><span class="row1"><span class="t2">5h 18% left</span> <span class="t4">·</span> <span class="t2">Weekly 88% left</span></span></span></div>')
        assert t.count(old) == 1
        small = '<small>%s</small>' % ('Checking…' if state == 'refreshing' else AGE[state])
        if state == 'failed':
            small = '<small style="color:var(--red)">Couldn’t check limits</small>' + small
        new = ('<span class="dv"><span class="row1"><span class="t2">5h 62%% left</span> <span class="t4">·</span> <span class="t2">Weekly 88%% left</span></span>%s</span>%s</div>'
               % (small, refresh(state)))
        return t.replace(old, new)

    SRC = (' Sample: the percentages and times are examples. Code decides: limitsStore.ts keeps one answer per engine for five minutes; agoWords words the age (“just now”, “N min ago”, “N hr ago”).')

    # ---- Usage page, wide
    PW = {
        'fresh': ('Usage, Limits: checked just now',
                  'Beta. The Limits tab with the new label beside Refresh limits in the page bar. Right after an answer arrives it reads “Checked just now”; the label is the age of the last good answer, in the same words as the '
                  'pull request list’s “Updated 2 min ago”.' + SRC),
        'minutes': ('Usage, Limits: checked 5 min ago',
                    'Beta. The same page a few minutes later. The label counts up with the clock; it does not poll. Inside five minutes an automatic check is answered from memory, so opening the page again does not ask the engine; '
                    'at five minutes the next automatic check does, and a person can press Refresh limits at any time.' + SRC),
        'old': ('Usage, Limits: checked hours ago',
                'Beta. A page left open, or an engine that kept failing in the background: the label keeps counting (“3 hr ago”, then “1 d ago”) and the figures stay as they were. Nothing turns amber or red; '
                'the age is the whole warning, and Refresh limits is the way to ask again.' + SRC),
        'refreshing': ('Usage, Limits: checking again',
                       'Beta. After Refresh limits is pressed the label reads “Checking…”, the button is disabled and shows a spinner, and the rows stay on screen with the last good answer (the app reads the page again '
                       'in place; the rows do not blank). The newest request wins if two are on their way.' + SRC),
        'failed': ('Usage, Limits: the check failed, last answer kept',
                   'Beta. A manual check failed. The last good answer stays, the label keeps its age (“Checked 12 min ago”), and a red line says so with Try again; the refresh button is selected as the other way to retry. '
                   'After a failure automatic checks wait 30 seconds before asking again, so the line does not come back by itself. A failure with no earlier answer is the existing “Couldn’t load limits” error.' + SRC),
    }
    for st, (title, desc) in PW.items():
        add('usage-checked-page-' + st, title, desc, page_body(False, st))
    NW = {'minutes': ('Usage, Limits: checked 5 min ago, narrow window',
                      'Beta. In a 640 px window the label and the button stay in the page bar; the rows keep their layout.' + SRC),
          'failed': ('Usage, Limits: the check failed, narrow window',
                     'Beta. In a 640 px window the failure line still fits on one line with Try again on its right (it wraps to two lines only in a narrower one); the label keeps its age in the page bar.' + SRC)}
    for st, (title, desc) in NW.items():
        add('usage-checked-page-%s-narrow' % st, title, desc, page_body(True, st))

    # ---- composer panel
    PP = {
        'fresh': ('Composer panel: usage limits, checked just now',
                  'Beta. The /usage-limits panel above the composer on a Codex thread. The header gets the age of the answer and a Refresh limits button beside Close. The lines are the app’s own (“5h: 38% used, resets in 38 min.”). '
                  'The panel has no refresh control in the app today (Usage has one): this one is new.' + SRC),
        'minutes': ('Composer panel: usage limits, checked 5 min ago',
                    'Beta. Opening /usage-limits inside the five-minute window shows the remembered answer at once and says how old it is; it does not ask the engine.' + SRC),
        'old': ('Composer panel: usage limits, checked hours ago',
                'Beta. A panel kept open for hours: the same lines and a label that reads “Checked 3 hr ago”. Nothing else changes colour.' + SRC),
        'refreshing': ('Composer panel: checking again',
                       'Beta. Refresh limits pressed: “Checking…”, a disabled button with a spinner, and the earlier lines stay (today the panel replaces them with “Checking limits...”; this keeps them).' + SRC),
        'failed': ('Composer panel: the check failed, last answer kept',
                   'Beta. A failed manual check keeps the last lines and the age, adds a red line “Couldn’t check limits. Showing the answer from 12 min ago.” and Try again.' + SRC),
    }
    for st, (title, desc) in PP.items():
        add('usage-checked-panel-' + st, title, desc, panel_body(False, st))
    NP = {'minutes': ('Composer panel: usage limits, checked 5 min ago, narrow window', 'Beta. In a 640 px window the header keeps the title, the age and the two buttons on one line.' + SRC),
          'failed': ('Composer panel: the check failed, narrow window', 'Beta. In a 640 px window the failure line still fits on one line with Try again on its right (it wraps to two lines only in a narrower one).' + SRC)}
    for st, (title, desc) in NP.items():
        add('usage-checked-panel-%s-narrow' % st, title, desc, panel_body(True, st))

    # ---- details row
    PR = {
        'fresh': ('Details popover: Limits row, checked just now',
                  'Beta. The Limits row of the Details popover on a Codex thread. A quiet second line under the figures gives the age, and a Refresh limits button sits at the end of the row. The row has no refresh control in the app today: this one is new.' + SRC),
        'minutes': ('Details popover: Limits row, checked 5 min ago', 'Beta. The second line counts up: “Checked 5 min ago”. Opening Details inside five minutes reads the remembered answer.' + SRC),
        'old': ('Details popover: Limits row, checked hours ago', 'Beta. “Checked 3 hr ago”: same ink, same figures.' + SRC),
        'refreshing': ('Details popover: Limits row, checking again', 'Beta. “Checking…” in place of the age, the button disabled with a spinner; the figures stay.' + SRC),
        'failed': ('Details popover: Limits row, the check failed, last answer kept',
                   'Beta. The figures stay, a red line says “Couldn’t check limits”, the age keeps counting, and the refresh button is selected and named Try again. The row has no room for a text button in the 392 px popover.' + SRC),
    }
    for st, (title, desc) in PR.items():
        add('usage-checked-row-' + st, title, desc, row_body(st))
    return out
