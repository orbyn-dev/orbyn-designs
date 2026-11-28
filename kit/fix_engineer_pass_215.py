#!/usr/bin/env python3
"""Engineer, pass 215: the first five provider design gaps from audit/lowest-parity-families-2026-11-30.md ("Frames to draw", Providers first).

Read against the app (origin/main a59e27761, via git fetch and git show only; see audit/pass-215-provider-gaps.md for every claim, test title and verdict).

  engineer-designs.html, 19 new frames, each drawn from the component and named in the caption:
    I9  Codex feedback form (ProviderParts.tsx FeedbackAction, ConfirmDialog): s-x-provider-feedback, -logs, -sending, -failed, -sent.
    I40 model refresh on the provider page (ProviderDetail.tsx Models, modelStore.ts): s-x-provider-models-refreshing, -refresh-failed, -refresh-failed-empty, -refreshed.
    I41 composer provider-status banner (ComposerExtras.tsx ComposerBanners): composer-provider-banner-problem, -missing, -signed-out, -updating, -recovered.
    I15 the $ menu (MentionMenu.tsx, suggestions.ts, conversation/composer.rs): composer-skill-menu, -claude, -picked.
    I42 per-project provider switch (ProviderTable.tsx, useDraftModelDefaults.ts): provider-in-use-project-off, engine-picker-new-thread-project-off.
  9 existing frames corrected: the Claude Code page drew a Send feedback row; the app offers it on Codex only (hasFeedback). The row is removed from
    s-x-provider-detail, s-x-provider-detail-update and the claude-path-settings-{sdk,cli,host-restarting,host-unavailable,host-mismatch} frames; the two narrow
    claude-path frames only had the sentence in their caption. Captions say so.

Idempotent: does nothing once the pin "Pass 215 (app origin/main a59e27761)" is in engineer-designs.html. --out-eng PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed and new sections identical; ids of existing sections and their order stable; the new sections sit after their closest sibling and have table of contents entries."""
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
PIN = 'Pass 215 (app origin/main a59e27761)'
if PIN in E:
    print('already applied: nothing to do')
    sys.exit(0)


def sub1(s, old, new):
    assert s.count(old) == 1, (old[:100], s.count(old))
    return s.replace(old, new)


S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S)}
TOC = re.search(r'<nav class="toc".*?</nav>', E, re.S).group(0)


# ------------------------------------------------------------------------------------------------ small pieces
def ic(name, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, name)


def section(sid, title, label, caption, stage):
    caption = caption.rstrip()
    if not caption.endswith('.'):
        caption += '.'
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s %s.</p>%s</section>' % (sid, title, label, caption, PIN, stage)


NEW = {}      # id -> (title, html)
ORDER = []    # (sibling id, [new ids])


def add(sid, title, label, caption, stage):
    assert sid not in S and sid not in NEW, sid
    NEW[sid] = (title, section(sid, title, label, caption.rstrip(), stage))


# ------------------------------------------------------------------------------------------------ the Settings shell (Codex page frames)
DET = S['s-x-provider-detail']
SET_PRE = DET[DET.index('<div class="stage">'):DET.index('<div class="r">')]
assert SET_PRE.count('<div class="app uni has-side" style="height:784px">') == 1
PH_BACK = ('<div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px">' + ic('left') + 'Providers</span>'
           '<h3 style="font-size:18px">Codex</h3><div class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">' + ic('x', 'ic') + '</span></div></div>')


def srow(title, small=None, right='', style=''):
    return ('<div class="srow"%s><div class="lab2"><b>%s</b>%s</div>%s</div>'
            % (' style="%s"' % style if style else '', title, '<small>%s</small>' % small if small else '', right))


def model_row(name, on=True):
    return '<div class="srow" style="min-height:40px;padding:4px 0"><div class="lab2"><b>%s</b></div><span class="tgl%s"></span></div>' % (name, ' on' if on else '')


def refresh_button(busy=False):
    if busy:
        return '<span class="ghost sm dis" role="button" aria-busy="true" aria-disabled="true" aria-label="Refresh Codex models"><i class="spin" aria-label="Working"></i>Refresh models</span>'
    return '<span class="ghost sm" role="button" aria-label="Refresh Codex models">Refresh models</span>'


def models_block(rows, banner=None, busy=False):
    out = '<div class="grp" style="padding:18px 0 4px">Models</div>'
    if banner:
        out += '<div class="banner warn" role="status" style="margin:0 0 6px"><div>%s</div></div>' % banner
    out += ''.join(model_row(n, on) for n, on in rows)
    out += '<div style="display:flex;gap:6px;padding:10px 0 0"><span class="ghost sm">' + ic('plus') + 'Add custom model</span>' + refresh_button(busy) + '</div>'
    return out


FEEDBACK_ROW = srow('Send feedback', 'About this provider in Orbyn', '<span class="ghost sm" role="button" aria-label="Send feedback">Open</span>', 'margin-top:12px')
RECEIPT = '<div class="banner" role="status" style="margin-top:8px"><div>Feedback sent to OpenAI through Codex. Report 0194f3a2-7c1d-7e5b-9a4e-3b6d8f10c2e7.</div></div>'
MODELS = [('GPT-5.2 Codex', True), ('GPT-5.2 Codex Mini', True)]


def codex_page(models, tail='', dialog=''):
    rows = (srow('Version', '0.166.0', '<span class="ghost sm">Check for update</span>')
            + srow('Login', 'Signed in as sam@example.com')
            + srow('Location', None, '<span class="tin mono" style="width:250px">/usr/local/bin/codex</span>')
            + models + tail)
    r = '<div class="r">' + PH_BACK + '<div class="pad" style="gap:0px">' + rows + '</div></div>'
    return SET_PRE + r + '</div></div></main></div>' + dialog + '</div></div>'


# ------------------------------------------------------------------------------------------------ I9: the feedback form
def dlg(text='', logs=False, busy=False, failed=None):
    field = ('<div style="display:flex;flex-direction:column;gap:4px"><span class="t3" style="font-size:12px;font-weight:500">What went wrong? (optional)</span>'
             '<div class="field" role="textbox" aria-multiline="true" aria-label="What went wrong? (optional)" style="display:block;height:94px;align-items:flex-start;padding:8px 12px;'
             'border-radius:9px;color:var(--t1);font-size:13px;line-height:19px;overflow:hidden"><div style="min-height:19px">%s</div></div></div>' % (text or '&nbsp;'))
    sw = ('<div class="chk" style="min-height:30px"><span class="tgl%s" role="switch" aria-checked="%s" aria-label="Include Codex logs"></span>'
          '<span style="color:var(--t1);font-size:13px">Include Codex logs</span></div>' % (' on' if logs else '', 'true' if logs else 'false'))
    note = '<p style="font-size:12px">Codex logs can include prompts, file paths and command output.</p>' if logs else ''
    alert = '<div class="banner warn" role="alert"><div>%s</div></div>' % failed if failed else ''
    if busy:
        acts = ('<div class="acts"><span class="ghost" aria-disabled="true" style="opacity:.55">Cancel</span><span class="btn" role="button" aria-busy="true"><i class="spin" aria-label="Working" '
                'style="margin-right:6px;border-color:color-mix(in srgb,var(--btnt) 35%,transparent);border-top-color:var(--btnt)"></i>Send feedback</span></div>')
    else:
        acts = '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Send feedback</span></div>'
    return ('<div class="scrim"><div class="dlg" role="dialog" aria-label="Send feedback to Codex?" style="width:460px"><h4>Send feedback to Codex?</h4>'
            '<p style="font-size:12.5px">This report goes to OpenAI through Codex, using the Codex login on this machine.</p>' + field + sw + note + alert + acts + '</div></div>')


PF = 'ProviderFeedback.test.tsx'
REASON = 'The first tool call never finishes and the thread keeps saying Working.'
FB_COMMON = ('Send feedback is on Codex’s page only (hasFeedback in ProviderParts.tsx: the engine id codex, or an instance of Codex; every other page has no such row, '
             + PF + ' “offers the action only where the route exists”, and the service answers 422 unsupported for any other engine, crates/orbynd/tests/engines.rs '
             'codex_feedback_uses_the_engines_own_upload_route). ')
FB_SEND = ('What is sent: the trimmed reason (none when empty), the log choice and no thread; the service passes it to Codex’s own feedback route as classification “bug”, includeLogs and reason, '
           'using the Codex login on this machine, and answers with the report id. ')
FB_FORM = ('The dialog is the app’s confirm dialog (ConfirmDialog, keepOpen): the title “Send feedback to Codex?”, one sentence, the text box “What went wrong? (optional)”, the switch “Include Codex logs” '
           '(off by default) and Cancel and Send feedback in a footer. It has a footer, so it has no Close button and a tap on the backdrop closes nothing; Escape and Cancel close it. ')
FB_PAGE = ('The page behind is Codex’s own with the rows these frames need: Version, Login, Location, Models and Send feedback; the Code mode setting, Native sessions and the engine host card, '
           'which the page also draws, are left out. Codex is a native engine, so there is no Remove row. The version, account, model names and the report id are samples.')

add('s-x-provider-feedback', 'Settings · Providers: Codex, Send feedback', 'Beta',
    'Beta. Pressing Open on the Send feedback row opens the form. ' + FB_COMMON + FB_FORM + FB_SEND
    + 'Web test: ' + PF + ' “sends the written reason and the chosen log setting” (the sentence “goes to OpenAI through Codex”, the switch “Include Codex logs” not checked, the label “What went wrong? (optional)”). '
    'Real service: web/e2e/real/provider-feedback.spec.ts “cancel sends nothing; explicit send preserves the default privacy choice and shows the real receipt”. Not drawn: a narrow window (no width test). ' + FB_PAGE,
    codex_page(models_block(MODELS), FEEDBACK_ROW, dlg()))

add('s-x-provider-feedback-logs', 'Settings · Providers: Codex, Send feedback with logs', 'Beta',
    'Beta. With a reason typed and “Include Codex logs” on, the form adds one muted line, “Codex logs can include prompts, file paths and command output.” Logs go only after this explicit choice '
    '(the default is off; the spec checks the upload carries includeLogs true only then). The reason is trimmed before it is sent. Web test: ' + PF + ' “sends the written reason and the chosen log setting” '
    '(types a reason with spaces round it, turns the switch on, and the write is POST /api/engines/codex/feedback with reason “it broke”, include_logs true and thread_id null). '
    'Real service: provider-feedback.spec.ts “logs are attached only after explicit opt-in through the real service” (checks the line). ' + FB_PAGE,
    codex_page(models_block(MODELS), FEEDBACK_ROW, dlg(REASON, True)))

add('s-x-provider-feedback-sending', 'Settings · Providers: Codex, Send feedback sending', 'Beta',
    'Beta. While the report is on its way the Send feedback button is busy (a spinner) and disabled, Cancel is disabled and Escape does nothing, so the report cannot be sent twice or the dialog closed '
    'on it. Web test: ' + PF + ' “blocks duplicate sends and closing while the report is pending” (the button is disabled, Cancel is disabled, a second click sends nothing, one write in all, and the dialog '
    'closes when the answer arrives). The spinner is the shared button’s (Button busy in controls.tsx); the text box and the switch are not disabled in the code, so they are drawn as they were. ' + FB_PAGE,
    codex_page(models_block(MODELS), FEEDBACK_ROW, dlg(REASON, False, True)))

add('s-x-provider-feedback-failed', 'Settings · Providers: Codex, Send feedback failed', 'Beta',
    'Beta. A refused or failed send keeps the dialog open with the person’s text and switch as they were, and says why in a warning banner above the buttons; Send feedback is enabled again, so the person '
    'can press it again, and nothing is sent on its own. The sentence is the service’s own; “Codex refused the report.” is the sentence of the web test, a sample here. The confirm dialog also has a line of its own '
    'for an error it catches; this form catches its own failure, so only the banner shows. Web test: ' + PF + ' “keeps the dialog open and reports a failed send” (422 unsupported with the '
    'sentence, the alert is in the dialog, the dialog stays). Real service: provider-feedback.spec.ts “a protocol failure reaches the dialog and an explicit retry preserves the draft and recovers” '
    '(a 502 engine_unavailable, the reason kept, one upload per press, none retried by itself). ' + FB_PAGE,
    codex_page(models_block(MODELS), FEEDBACK_ROW, dlg(REASON, False, False, 'Codex refused the report.')))

add('s-x-provider-feedback-sent', 'Settings · Providers: Codex, Send feedback sent', 'Beta',
    'Beta. When the service answers, the dialog closes, the text is cleared and a line sits under the Send feedback row: “Feedback sent to OpenAI through Codex. Report” and the id Codex returned. '
    'It is a status line (role status), not a toast, and stays on the page until the person leaves it. Web tests: ' + PF + ' “sends the written reason and the chosen log setting” '
    '(the status has the returned report id) and “blocks duplicate sends and closing while the report is pending” (the dialog is gone, one write). Real service: provider-feedback.spec.ts '
    '(“Report fake-feedback-1” is the protocol double’s id; a real one is Codex’s thread id, drawn here as a sample UUID). ' + FB_PAGE,
    codex_page(models_block(MODELS), FEEDBACK_ROW + RECEIPT))

ORDER.append(('s-x-provider-detail-update', ['s-x-provider-feedback', 's-x-provider-feedback-logs', 's-x-provider-feedback-sending', 's-x-provider-feedback-failed', 's-x-provider-feedback-sent']))

# ------------------------------------------------------------------------------------------------ I40: model refresh
PM = 'ProviderDetail.tsx'
MS = 'modelStore.test.ts'
RF_SPEC = 'web/e2e/real/provider-model-refresh.spec.ts'
RF_TITLE = '“model refresh retains the real service’s good list after discovery failure and recovers”'
RF_TAIL = ('The Refresh models button is the second of two small buttons under the list, beside Add custom model (' + PM + ' Models); its label for assistive tools is “Refresh Codex models”, and it asks the service for a '
           'forced read of that engine’s list (GET /api/engines/codex/models?refresh=true), never for the other engines’. Not to be confused with Check for update on the Version row, which re-reads versions and sign-ins '
           '(api.refreshEngines in the same file). ')
RF_LIMIT = ('Sample values: the model names, the version and the sentence. No unit test asserts the banner’s words (' + MS + ' tests the store: errors, loading and the forced read); '
            'the words are asserted by the real-service spec ' + RF_SPEC + ', a Playwright spec against the service and a protocol double. The Codex page’s Code mode setting, Native sessions and engine host rows are left out.')
ERR = 'The engine did not list its models in time.'

add('s-x-provider-models-refreshing', 'Settings · Providers: Codex, refreshing the models', 'Beta',
    'Beta. While a forced read runs the Refresh models button shows its spinner and is disabled, the list on the page stays as it was, and any earlier failure banner is gone (a load clears the error when it starts). '
    + RF_TAIL + 'Web test: ' + MS + ' “waits for a forced reload instead of making it lose its turn, so loading returns to false” (loading is true while the forced read is open, and false when it ends); the '
    'button’s busy state is read from the code (Button busy) and no DOM test presses it. ' + RF_LIMIT,
    codex_page(models_block(MODELS, busy=True), FEEDBACK_ROW))

add('s-x-provider-models-refresh-failed', 'Settings · Providers: Codex, the refresh failed and the last list stays', 'Beta',
    'Beta. When the forced read fails the list the page already had stays, a warning line sits above it, “Couldn\'t refresh models.” then the service’s own sentence, then “Showing the last available list.”, and the '
    'button works again, so the person can try again. The service keeps its last good list under the failure, and a refresh answer that lost every model never replaces it (that is the nearest the app has to a partial refresh: '
    'there is no separate state for it). ' + RF_TAIL + 'Evidence: ' + RF_SPEC + ' ' + RF_TITLE + ' (the status says “Showing the last available list.”, Fake Big stays on the page, the button is enabled, the service’s reply carries '
    'both the error and the old models); service test refresh_reads_again_and_a_failure_keeps_the_last_good_list (crates/orbyn-core/src/agents/engines/tests.rs). “The engine did not list its models in time.” is the service’s '
    'sentence for a read that timed out (engines/mod.rs); a failed read says its own. The line is a status (role status), not an alert. ' + RF_LIMIT,
    codex_page(models_block(MODELS, "Couldn't refresh models. " + ERR + ' Showing the last available list.'), FEEDBACK_ROW))

add('s-x-provider-models-refresh-failed-empty', 'Settings · Providers: Codex, the refresh failed and there is no list', 'Beta',
    'Beta. When the first read has failed and the page holds no list, the same line ends “Try refreshing again.” instead, and the group has no model rows. Add custom model and Refresh models stay. '
    + RF_TAIL + 'Evidence: ' + RF_SPEC + ' ' + RF_TITLE + ' (it opens Codex with discovery failing and expects the status to contain “Try refreshing again.”); ' + MS + ' “keeps a failed read\'s error and reads again on the next open”. '
    'Opening the page again reads once more by itself; this frame is the state until it answers. ' + RF_LIMIT,
    codex_page(models_block([], "Couldn't refresh models. " + ERR + ' Try refreshing again.'), FEEDBACK_ROW))

add('s-x-provider-models-refreshed', 'Settings · Providers: Codex, the refresh worked', 'Beta',
    'Beta. A good answer replaces the list and clears the line, so nothing says it recovered: the failure line is simply gone, the button is enabled and the rows are the service’s new list (a newer model has '
    'appeared here as a sample). The person’s own hidden and reordered models and the custom ones are applied to the new list as before. ' + RF_TAIL + 'Evidence: ' + RF_SPEC + ' ' + RF_TITLE + ' (after the file is removed '
    'and Refresh models is pressed the status count is 0 and Fake Big is visible); ' + MS + ' “asks for a fresh list on reload and shows what the service answers” (a forced read replaces the list). ' + RF_LIMIT,
    codex_page(models_block([('GPT-5.3 Codex', True), ('GPT-5.2 Codex', True), ('GPT-5.2 Codex Mini', True)]), FEEDBACK_ROW))

ORDER.append(('s-x-provider-feedback-sent', ['s-x-provider-models-refreshing', 's-x-provider-models-refresh-failed', 's-x-provider-models-refresh-failed-empty', 's-x-provider-models-refreshed']))

# ------------------------------------------------------------------------------------------------ the thread shell (composer frames)
BAN = S['banners']
TH_PRE = BAN[BAN.index('<div class="stage">'):BAN.index('<main')]
WORKING = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
TH_PRE = sub1(TH_PRE, WORKING, '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">now</span></div>')   # the open thread is idle here
TH_HEAD = ('<div class="ph bar"><h3>Fix login redirect</h3><span class="sub"><span class="hm">' + ic('branch') + 'fix/login</span></span><div class="acts">'
           '<span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details">' + ic('info') + 'Details</span>'
           '<span class="icb" role="button" aria-label="Terminal">' + ic('term') + '</span><span class="icb" role="button" aria-label="Show side panel">' + ic('panel') + '</span></div></div>')
TH_TL = ('<div class="tl"><div class="col"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div>'
         '<div style="color:var(--t2)">It sends everyone to /home because the redirect target is read after the session is created. I changed the order and added a test.</div></div></div>')


def composer(text_html, banner='', menu='', pick='GPT-5.2 Codex'):
    return (banner + '<div class="ecomp">' + menu + '<span class="txt">' + text_html + '</span><div class="r"><span class="icb">' + ic('clip', 'ic') + '</span>'
            '<span class="pick">' + pick + ic('down') + '</span><span class="pick">' + ic('sparkle') + 'High</span><span class="pick">' + ic('shield') + 'Supervised</span>'
            '<span class="send">' + ic('up', 'ic') + '</span></div></div>')


def thread(inner):
    return TH_PRE + '<main class="emain "><div class="ecol">' + TH_HEAD + TH_TL + inner + '</div></main></div></div></div>'


def banner(text):
    return ('<p class="composer-banner" role="status" style="display:flex;align-items:center;gap:6px;margin:0 28px 4px;max-width:660px;padding:6px 10px;color:var(--amber-text);font-size:12.5px">'
            + ic('alert') + text + '</p>')


# ------------------------------------------------------------------------------------------------ I41: the composer provider-status banner
CH = 'ComposerHealth.test.tsx'
CH_T = '“follows reported failures and recovery without treating unknown login as signed out”'
CH_SPEC = 'web/e2e/real/provider-health.spec.ts'
CH_COMMON = ('The banner is ComposerBanners (ComposerExtras.tsx): one line of warning-coloured text with a triangle icon, above the composer box and below the thread’s cards; it has no background and no button, and it never '
             'disables the composer (the draft stays editable). It follows the engine the thread runs on and shows one sentence, in this order: not installed, else a reported problem, else signed out, '
             'else updating. Check again is not in the banner: it is on Settings › Providers (the spec presses it there, then returns). Web test: ' + CH + ' (' + CH_T + '). Real service: ' + CH_SPEC
             + ' “the composer follows provider health reports and recovery” (a Codex thread, status fixtures through orbynd; no real login is probed). The engine here is Codex; the sentence carries its name. ')

add('composer-provider-banner-problem', 'Composer: the provider reports a problem', 'Beta',
    'Beta. When the engine’s status carries a problem the line reads the engine’s name, a colon and the service’s own sentence; “This engine did not respond.” is the sentence of both tests, a sample here. ' + CH_COMMON
    + 'The test asserts “Codex: This engine did not respond.” and the spec the same text, with an unsent draft kept in the box.',
    thread(composer('Keep this unsent draft', banner('Codex: This engine did not respond.'))))

add('composer-provider-banner-missing', 'Composer: the provider is not installed', 'Beta',
    'Beta. An engine whose program is not found reads “Codex isn\'t installed on this machine.”, even when the same status also says signed out or carries a problem (not installed wins). ' + CH_COMMON
    + 'The test asserts the words “isn\'t installed”; the spec asserts them too.',
    thread(composer('Keep this unsent draft', banner("Codex isn't installed on this machine."))))

add('composer-provider-banner-signed-out', 'Composer: the provider is signed out', 'Beta',
    'Beta. A signed-out engine reads “Codex is signed out. Sign in from its own terminal.” There is no sign-in button here: the sign-in command is on the provider’s page (the Login row). ' + CH_COMMON
    + 'The test asserts “is signed out”; the spec asserts it too.',
    thread(composer('Keep this unsent draft', banner('Codex is signed out. Sign in from its own terminal.'))))

add('composer-provider-banner-updating', 'Composer: the provider is updating', 'Beta',
    'Beta. While the engine is being updated the line reads “Codex is updating. Wait for the update to finish.” The composer itself is not locked by the line. ' + CH_COMMON
    + 'The test asserts “is updating”; the spec asserts it too.',
    thread(composer('Keep this unsent draft', banner('Codex is updating. Wait for the update to finish.'))))

add('composer-provider-banner-recovered', 'Composer: the provider is healthy again', 'Beta',
    'Beta. When the status is healthy again the line is gone and nothing replaces it: no “recovered” message, and the unsent draft is still in the box (the spec fills the box, runs every state and expects the same text at the end). '
    'An authentication the service reports as unknown also shows no banner: only signed out does (the test asserts it). The status is read again from the engine list, which Check again on '
    'Settings › Providers refreshes, so this is the composer of composer-provider-banner-problem after a re-check. ' + CH_COMMON,
    thread(composer('Keep this unsent draft')))

ORDER.append(('banners', ['composer-provider-banner-problem', 'composer-provider-banner-missing', 'composer-provider-banner-signed-out', 'composer-provider-banner-updating', 'composer-provider-banner-recovered']))

# ------------------------------------------------------------------------------------------------ I15: the $ menu
def mention_menu(names, active=0):
    rows = ''.join('<div class="mi%s" role="option" aria-selected="%s"><span class="mono" style="font-size:12px;color:var(--t1)">$%s</span></div>'
                   % (' on' if i == active else '', 'true' if i == active else 'false', n) for i, n in enumerate(names))
    return '<div class="menu" role="listbox" aria-label="Suggestions" style="left:8px;right:8px;bottom:calc(100% + 6px);width:auto">' + rows + '</div>'


DOL = 'Composer.test.tsx'
DOL_SPEC = 'web/e2e/real/claude-skills.spec.ts'
DOL_COMMON = ('The menu is MentionMenu (MentionMenu.tsx): a list of names with a $ in front, in the service’s order, at most six rows (MENU_ROWS), one highlighted; Enter or Tab puts “$name ” in the draft and closes it. '
              'It is one flat list: the app draws no heading, no source label and no description for $ (the Files and Skills headings of the older composer frame are not in the app). The source shows only in a name: a plugin '
              'skill is “plugin:skill”. The service lists the library skills the engine can take first, then, for Claude only, the Claude CLI’s own skills from its config folder, the checkout’s .claude/skills and its enabled plugins '
              '(conversation/composer.rs, mentions); the match is a case-insensitive “contains” on the name. When nothing matches there is no menu and no empty message: the menu is drawn only when it has rows, so there is no empty or no-match '
              'frame. Evidence: ' + DOL + ' “completes a $ skill from the keyboard”; ' + DOL_SPEC + ' “the $ menu offers config, checkout and plugin skills”; crates/orbynd/tests/composer.rs '
              'claude_skills_come_from_config_the_checkout_and_enabled_plugins.')

add('composer-skill-menu', 'Composer: the $ menu', 'Beta',
    'Beta. Typing $ opens the list of skills the thread can use. With nothing after the $ every skill matches, so the first six of the service’s list show, the library skills first. The names here are sample library skills '
    'and their order is a sample (the order is the service’s). ' + DOL_COMMON + ' The web test types $ar and picks one; nothing asserts the bare $, the six-row cap or the order.',
    thread(composer('use <span class="code">$</span>', menu=mention_menu(['architect', 'arena', 'automate-me', 'figure-it-out', 'how', 'interrogate']))))

add('composer-skill-menu-claude', 'Composer: the $ menu on a Claude thread', 'Beta',
    'Beta. On a Claude thread the Claude CLI’s own skills join the list: the service finds them in its config folder (config-skill), the checkout’s .claude/skills (project-skill) and an enabled plugin (shown as demo:plugin-skill), '
    'and they are all that matches “skill” (the Rust test expects exactly config-skill, demo:plugin-skill and project-skill for q=skill). Nothing says which source a name came from. '
    'The names are the fixtures of the tests. ' + DOL_COMMON + ' The thread is a Claude thread, so the model pill says Opus 5.5.',
    thread(composer('use <span class="code">$skill</span>', menu=mention_menu(['config-skill', 'demo:plugin-skill', 'project-skill']), pick='Opus 5.5')))

add('composer-skill-picked', 'Composer: a $ skill picked', 'Beta',
    'Beta. After Enter the name is in the draft, “$demo:plugin-skill ” with a space after it, the menu is closed and nothing was sent (a pick never starts a run). The spec types “$demo:plugin”, sees the option “$demo:plugin-skill” '
    'and presses Enter. The name stays text in the draft: it is not a chip, as a picked file is not. Evidence: ' + DOL + ' “completes a $ skill from the keyboard” (the draft reads “use $architect ” and no run started); '
    + DOL_SPEC + ' “the $ menu offers config, checkout and plugin skills”.',
    thread(composer('use <span class="code">$demo:plugin-skill</span>&nbsp;', pick='Opus 5.5')))

ORDER.append(('composer-menus-engine', ['composer-skill-menu', 'composer-skill-menu-claude', 'composer-skill-picked']))

# ------------------------------------------------------------------------------------------------ I42: the per-project switch
PL = S['provider-list']
rows = re.findall(r'<div class="tr" style="[^"]*">(?:(?!<div).)*?</div>', PL, re.S)
codex = [r for r in rows if '>Codex</b>' in r]
assert len(codex) == 1 and codex[0].count('<span class="tgl on"></span>') == 1, len(codex)
codex_on = codex[0]
codex_off = codex_on.replace('<span class="tgl on"></span>', '<span class="tgl"></span>')
assert PL.count(codex_on) == 1
found_head = '<div class="grp" style="padding:18px 0 4px">Found on this computer</div>'
assert PL.count(found_head) == 1
SCOPEBAR = ('<div class="scopebar" style="position:relative;z-index:5">Applying settings for <span style="position:relative;display:inline-block"><span class="sel">orbyn-engineering' + ic('down')
            + '</span></span> on <span style="position:relative;display:inline-block"><span class="sel">This Mac' + ic('down') + '</span></span></div>')
pl = PL.replace(codex_on, '')
pl = pl.replace(found_head, found_head + codex_off)
assert pl.count('>Codex</b>') == 1
PAD = '<div class="pad" style="gap:0px">'
assert pl.count(PAD) == 1
pl = pl.replace(PAD, PAD + SCOPEBAR)
pl_stage = pl[pl.index('<div class="stage">'):pl.rindex('</section>')]

PS = 'ProviderStates.test.tsx'
PI = 'ProviderInstances.test.tsx'
PROJ_SPEC = 'web/e2e/real/settings-project-bindings.spec.ts'
PROJ_TITLE = '“a provider turned off for one project is refused there and inherits again”'
add('provider-in-use-project-off', 'Settings · Providers: Codex switched off for this project', 'Beta',
    'Beta. The In use switch writes the setting “Providers in use” (disabled_engines) for the project chosen in the bar at the top, “Applying settings for orbyn-engineering”, and for that project only: with All projects chosen it writes the '
    'default for every project, and a project can differ from it (the small layers button beside In use lists where the value comes from). Switched off, an engine leaves In use and sits under Found on this computer with its switch off; '
    'its row, version and status are unchanged, and the person can switch it on again. The other projects still have Codex. The switch waits while the setting is being read or written, and a '
    'failed write says why under the table with Reload. Evidence: ' + PI + ' “turns a provider in use on or off for the scope, through the providers-in-use preference”; ClaudePathRows.test.tsx “still turns the Claude engine off from the chosen row\'s switch”; '
    + PS + ' “groups the list under the frame\'s headings by the in-use switch, in one table with one set of column headers”; ' + PROJ_SPEC + ' ' + PROJ_TITLE + '. '
    'Not drawn: the Mixed state of the switch when All projects is chosen and the projects differ (the code draws a mixed switch and no test names it), and a narrow table. '
    'The frame is provider-list with the project bar added and the Codex row moved and switched off',
    pl_stage)

NT = S['engine-picker-new-thread']
NT_STAGE = NT[NT.index('<div class="stage">'):NT.rindex('</section>')]
ERR_LINE = ('<p class="field-error composer-error" role="alert" style="margin:0 28px 6px;max-width:660px;padding:0 10px;color:var(--red);font-size:12.5px">'
            'The selected default provider is unavailable for this project. Choose another model. <span class="ghost sm" role="button" style="margin-left:6px">Retry</span></p>')
old_comp = re.search(r'<div class="ecomp">.*?</div></div>(?=<div style="display:flex;gap:8px;align-items:center;justify-content:flex-end)', NT_STAGE, re.S)
assert old_comp is not None
new_comp = ('<div class="ecomp"><span class="phd">Ask anything. @ files, $ skills, / commands</span><div class="r"><span class="icb">' + ic('clip', 'ic') + '</span>'
            '<span class="pick">Opus 5.5' + ic('down') + '</span><span class="send" aria-disabled="true" style="opacity:.4">' + ic('up', 'ic') + '</span></div></div>')
nt = NT_STAGE.replace(old_comp.group(0), ERR_LINE + new_comp)
um = re.search(r'<div style="display:flex;gap:8px;align-items:center;justify-content:flex-end;padding:2px 22px 10px;font-size:12px">.*?</div>(?=</div></main>)', nt, re.S)
assert um is not None
nt = nt.replace(um.group(0), '')     # the Unmanaged row belongs to the frame this one was copied from
assert 'Unmanaged' not in nt and 'Kiro' not in nt and nt.count('Opus 5.5') == 1
UD = 'useDraftModelDefaults.test.tsx'
add('engine-picker-new-thread-project-off', 'New thread: the project’s default provider is switched off', 'Beta',
    'Beta. A project can name a default provider and then switch it off in Settings › Providers (provider-in-use-project-off). The new-thread screen does not pick another provider for the person: it says so in a line above the '
    'composer, “The selected default provider is unavailable for this project. Choose another model.” with Retry (reads the settings again), and Send stays disabled until a model is chosen. The model pill lists only the providers the '
    'project has not switched off (Codex is not in it) and shows the first of them with its default model; choosing a model clears the line. The service refuses a thread on a switched-off provider as well '
    '(“Codex is turned off for this project.”, preferences.rs check_engine_enabled; ' + PROJ_SPEC + ' ' + PROJ_TITLE + ' expects the 400 and the words “turned off for this project”). Evidence: ' + UD
    + ' “does not silently substitute another provider when a configured default is disabled or missing” (the engine is none, the error says unavailable, the list holds only the other provider, and choosing one clears the error). '
    'That test is of the hook DraftView uses, not of the picture: the line and the pill are read from DraftView/index.tsx. The pill label “Opus 5.5” is a sample. Not drawn: the model picker open (see engine-picker-open-states) and a narrow window',
    nt)

ORDER.append(('provider-list-more', ['provider-in-use-project-off']))
ORDER.append(('engine-picker-new-thread', ['engine-picker-new-thread-project-off']))

# ------------------------------------------------------------------------------------------------ the existing frames that drew Send feedback on a Claude Code page
FB_ROW_RE = re.compile(r'<div class="srow"( style="margin-top:12px")?><div class="lab2"><b>Send feedback</b><small>About this provider in Orbyn</small></div><span class="ghost sm">Open</span></div>')
FIX_NOTE = (' Pass 215: Send feedback is on Codex’s page only (hasFeedback in ProviderParts.tsx; ProviderFeedback.test.tsx “offers the action only where the route exists”), so this page no longer draws the row; '
            'the form is s-x-provider-feedback.')
CHANGED = {}
for sid in ['s-x-provider-detail', 's-x-provider-detail-update', 'claude-path-settings-sdk', 'claude-path-settings-cli',
            'claude-path-settings-host-restarting', 'claude-path-settings-host-unavailable', 'claude-path-settings-host-mismatch']:
    s = S[sid]
    m = FB_ROW_RE.findall(s)
    assert len(m) == 1, (sid, len(m))
    had_margin = bool(m[0])
    s = FB_ROW_RE.sub('', s)
    if had_margin:
        s = sub1(s, '<div class="srow"><div class="lab2"><b>Remove</b>', '<div class="srow" style="margin-top:12px"><div class="lab2"><b>Remove</b>')
    cap = re.search(r'<p>.*?</p>', s, re.S)
    p = cap.group(0)
    if sid == 's-x-provider-detail':
        p = sub1(p, ', Send feedback, and Remove at the end in red.', ', and Remove at the end in red.')
    p = p.replace('The Models, Send feedback and Remove rows are unchanged.', 'The Models and Remove rows are unchanged.')
    p = p[:-len('</p>')] + FIX_NOTE + ' ' + PIN + '.</p>'
    CHANGED[sid] = s[:cap.start()] + p + s[cap.end():]
for sid in ['claude-path-settings-sdk-narrow', 'claude-path-settings-cli-narrow']:
    s = S[sid]
    assert not FB_ROW_RE.search(s), sid
    cap = re.search(r'<p>.*?</p>', s, re.S)
    p = sub1(cap.group(0), 'The Models, Send feedback and Remove rows are unchanged.', 'The Models and Remove rows are unchanged.')
    p = p[:-len('</p>')] + FIX_NOTE + ' ' + PIN + '.</p>'
    CHANGED[sid] = s[:cap.start()] + p + s[cap.end():]
assert len(CHANGED) == 9, len(CHANGED)

# ------------------------------------------------------------------------------------------------ assemble
out_e = E
for sid, new in CHANGED.items():
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out_e, re.S)
    out_e = out_e[:m.start()] + new + out_e[m.end():]
toc = TOC
for sib, ids in ORDER:
    html = ''.join(NEW[i][1] for i in ids)
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sib), out_e, re.S)
    out_e = out_e[:m.end()] + html + out_e[m.end():]
    link = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(sib), toc)
    assert link, sib
    toc = toc[:link.end()] + ''.join('<a href="#%s">%s</a>' % (i, NEW[i][0]) for i in ids) + toc[link.end():]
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
assert len(NEW) == 19, len(NEW)
assert sorted(set(b) - set(a)) == sorted(NEW) and set(a) <= set(b)
assert [i for i in b if i in a] == list(a), 'order of existing sections changed'
assert sorted(i for i in a if a[i] != b[i]) == sorted(CHANGED)
assert outside(E) == outside(out_e), 'bytes outside the changed and new sections differ'
new_toc = re.search(r'<nav class="toc".*?</nav>', out_e, re.S).group(0)
assert re.sub(r'<a href="#(%s)">[^<]*</a>' % '|'.join(re.escape(i) for i in NEW), '', new_toc) == TOC, 'the table of contents changed beyond the new entries'
for sib, ids in ORDER:
    keys = list(b)
    assert keys[keys.index(sib) + 1:keys.index(sib) + 1 + len(ids)] == ids, sib
for i in NEW:
    assert imbalance(b[i]) == (0, 0), i
    assert new_toc.count('<a href="#%s">' % i) == 1, i
    assert re.findall(r'sbb-label">([^<]*)', b[i]) == ['Beta'], i
    assert re.search(r'<p>.*?</p>', b[i], re.S).group(0).count(PIN) == 1, i
    assert b[i].count('<div class="stage">') == 1 and b[i].count('class="app ') == 1, i
for i in CHANGED:
    assert imbalance(b[i]) == (0, 0), i
    assert 'Send feedback</b>' not in b[i], i
    assert re.search(r'<p>.*?</p>', b[i], re.S).group(0).count(PIN) == 1, i
assert b['s-x-provider-feedback'].count('role="dialog" aria-label="Send feedback to Codex?"') == 1 and 'aria-checked="false" aria-label="Include Codex logs"' in b['s-x-provider-feedback']
assert 'aria-checked="true" aria-label="Include Codex logs"' in b['s-x-provider-feedback-logs'] and 'Codex logs can include' in b['s-x-provider-feedback-logs']
assert 'aria-busy="true"' in b['s-x-provider-feedback-sending'] and 'aria-disabled="true"' in b['s-x-provider-feedback-sending']
assert 'role="alert"' in b['s-x-provider-feedback-failed'] and 'Codex refused the report.' in b['s-x-provider-feedback-failed']
assert 'Feedback sent to OpenAI through Codex. Report ' in b['s-x-provider-feedback-sent'] and 'role="dialog"' not in b['s-x-provider-feedback-sent']
assert 'aria-busy="true"' in b['s-x-provider-models-refreshing'] and 'Couldn\'t refresh models' not in b['s-x-provider-models-refreshing']
assert 'Showing the last available list.' in b['s-x-provider-models-refresh-failed'] and 'Try refreshing again.' in b['s-x-provider-models-refresh-failed-empty']
assert b['s-x-provider-models-refresh-failed-empty'].count('min-height:40px') == 0
assert 'Couldn\'t refresh models' not in b['s-x-provider-models-refreshed'] and 'GPT-5.3 Codex' in b['s-x-provider-models-refreshed']
for i, words in {'composer-provider-banner-problem': 'Codex: This engine did not respond.', 'composer-provider-banner-missing': "Codex isn't installed on this machine.",
                 'composer-provider-banner-signed-out': 'Codex is signed out. Sign in from its own terminal.', 'composer-provider-banner-updating': 'Codex is updating. Wait for the update to finish.'}.items():
    assert b[i].count('class="composer-banner"') == 1 and words in b[i], i
assert 'class="composer-banner"' not in re.sub(r'<p>.*?</p>', '', b['composer-provider-banner-recovered'], flags=re.S) and 'Keep this unsent draft' in b['composer-provider-banner-recovered']
assert b['composer-skill-menu'].count('role="option"') == 6 and b['composer-skill-menu-claude'].count('role="option"') == 3 and 'role="listbox"' not in b['composer-skill-picked']
pl_i = re.sub(r'<p>.*?</p>', '', b['provider-in-use-project-off'], flags=re.S)
assert pl_i.count('Applying settings for') == 1 and pl_i.index('>In use</div>') < pl_i.index('>Found on this computer</div>') < pl_i.index('>Codex</b>')
assert 'The selected default provider is unavailable for this project. Choose another model.' in b['engine-picker-new-thread-project-off']

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out_e)
print('new (%d): %s' % (len(NEW), ', '.join(NEW)))
print('changed (%d): %s' % (len(CHANGED), ', '.join(CHANGED)))
