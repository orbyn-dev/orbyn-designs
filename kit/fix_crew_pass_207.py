"""Crew pass 207: the Run page draws the four new page checks (preview, accessibility audit, performance budget, visual compare), each as pass, fail and skipped.

App read at origin/main 9938b23bb (git show only, the app checkout never moved; tests read, not run). See audit/pass-207-run-page-checks.md for what the service and the web say per kind.

What this pass adds (five new frames, after proof-narrow-window; nothing else changes):
  pagecheck-preview, pagecheck-a11y, pagecheck-performance, pagecheck-visual   one frame per kind, three runs stacked (pass, fail, skipped)
  pagecheck-narrow-window                                                       the four kinds at 640 px, one state each
  Every one is Planned: the web draws no evidence for these kinds (FlowRunCheck carries no URL status, violation, measured value or image), and the service runs none of the four yet.

One reconciliation, so a rebuild equals main: pass 203 removed one sentence from crew-ledger-redaction-locked by patching the BUILT crew-designs.html
(kit/fix_engineer_pass_203.py), but crew.py's source still held it, so every rebuild brought it back. This pass removes it in the source; the section is then
byte-identical to main.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 207 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_207.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP207

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK207 = 'Pass 207 note.'
_SHA207 = '9938b23bb'
_PRE207 = list(SECTIONS)
_IDS207 = [s[1] for s in _PRE207]
_AFTER207 = 'proof-narrow-window'
_NEW207 = ['pagecheck-preview', 'pagecheck-a11y', 'pagecheck-performance', 'pagecheck-visual', 'pagecheck-narrow-window']


class _Bal207(_HP207):
    VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'rect', 'line', 'use', 'polyline', 'polygon', 'ellipse'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.bad = 0

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.bad += 1


def _balance207(html):
    p = _Bal207()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx207(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass207: frame not found once', i, len(hits))
    return hits[0]


# ---------------------------------------------------------------- the service's own sentences (crates/orbyn-core/src/crew/checks.rs, ACCEPTED_LIMITS)
# The skipped row is "<kind>: not run by this version. <sentence>" (checks.rs skipped()), cut by the service at 200 characters.
_LIMIT207 = {
    'preview': "A preview needs the app's browser engine, which lives in app/transport, and a decision on who serves the page and what counts as a console error.",
    'visual_compare': "A visual compare needs that browser engine and a decision on the baseline frame, its tolerance and where the image is kept.",
    'accessibility_audit': "An accessibility audit needs a rendered page and a decision on which accessibility bar counts as passing.",
    'performance_budget': "A performance budget needs a rendered page and a decision on the metric, how it is measured and its maximum.",
}
_SKIPLABEL207 = {k: '%s: not run by this version. %s' % (k, v) for k, v in _LIMIT207.items()}
for _k_, _v_ in _SKIPLABEL207.items():
    assert len(_v_) <= 200, ('pass207: skipped label over the service cut', _k_, len(_v_))

_COMMIT207 = 'a41c9e2'


# ---------------------------------------------------------------- pieces
def _ic207(name, color=None):
    st = ' style="color:%s"' % color if color else ''
    return '<svg class="ic sm" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (st, name)


_MONO207 = 'font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px'


def _bars207(widths):
    return ''.join('<i style="display:block;height:6px;border-radius:3px;background:var(--sel);width:%s"></i>' % w for w in widths)


def _shot207(label, kind='page'):
    """A wireframe of a page, 16 by 10 like the 1280 by 800 capture. kind: page, current, diff, diffnone."""
    if kind == 'diff':
        inner = ('<i style="display:block;height:6px;border-radius:3px;background:var(--red);opacity:.65;width:34%"></i>'
                 '<i style="display:block;height:6px;border-radius:3px;background:var(--sel);width:60%"></i>'
                 '<i style="display:block;height:22px;border-radius:4px;background:var(--red);opacity:.65;width:48%;margin-top:4px"></i>')
    elif kind == 'diffnone':
        inner = _bars207(['0'])
    elif kind == 'current':
        inner = (_bars207(['52%', '60%']) + '<i style="display:block;height:22px;border-radius:4px;background:var(--sel);width:48%;margin:4px 0 0 14px"></i>')
    else:
        inner = (_bars207(['34%', '60%']) + '<i style="display:block;height:22px;border-radius:4px;background:var(--sel);width:48%;margin-top:4px"></i>')
    return ('<div role="img" aria-label="%s" style="aspect-ratio:16/10;width:100%%;border-radius:6px;background:var(--bg);'
            'box-shadow:inset 0 0 0 1px var(--line2);padding:8px;display:flex;flex-direction:column;gap:5px;box-sizing:border-box;overflow:hidden">%s</div>' % (label, inner))


def _fig207(caption, label, kind='page'):
    return ('<div style="flex:1 1 140px;max-width:210px;min-width:0;display:flex;flex-direction:column;gap:4px">%s'
            '<span style="font-size:12px;color:var(--t3)">%s</span></div>' % (_shot207(label, kind), caption))


def _keep207():
    return ('<div class="pf-note">%s<span>Kept on this device for you. The worker never receives it.</span>'
            '<span class="pf-r" style="margin-left:auto"><span class="ghost sm">Open image</span></span></div>' % _ic207('lock'))


def _evbox207(inner):
    return ('<div style="margin:2px 0 0 26px;padding:10px 12px;border-radius:10px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);'
            'display:flex;flex-direction:column;gap:9px;min-width:0">%s</div>' % inner)


def _line207(name, value, mono=False):
    v = '<span style="%s">%s</span>' % (_MONO207, value) if mono else value
    return ('<div style="display:flex;gap:10px;font-size:12.5px;line-height:1.45;min-width:0"><span style="color:var(--t3);flex:none;width:58px">%s</span>'
            '<span style="color:var(--t1);min-width:0;overflow-wrap:anywhere">%s</span></div>' % (name, v))


def _row207(outcome, label, facts, proves):
    icon = {'pass': _ic207('check2'), 'fail': _ic207('x', 'var(--red)'), 'skipped': _ic207('minus')}[outcome]
    return ('<div class="pf-chk">%s<div><b>%s</b> <small style="display:inline"><span style="%s;overflow-wrap:anywhere">%s</span></small>'
            '<small>%s</small><div class="pf-p"><i>Proves:</i> %s</div></div></div>' % (icon, outcome, _MONO207, label, facts, proves))


def _facts207(duration):
    return 'no exit code · %s · commit %s' % (duration, _COMMIT207)


def _card207(chip, summary, row, evidence='', notverified=None):
    nv = ''
    if notverified:
        nv = ('<div style="border-top:1px solid var(--line);padding-top:8px;display:flex;flex-direction:column;gap:4px">'
              '<b style="font-weight:500;color:var(--t1);font-size:13px">Not verified</b>'
              '<span style="font-size:12.5px;color:var(--t2);overflow-wrap:anywhere">%s</span></div>' % notverified)
    return ('<div class="pf-sec"><div class="pf-sh"><b>Checks</b><span class="pf-n">%s</span><span class="pf-r"><span class="pf-chip2">%s</span>'
            '<span class="st planned"><i class="sd"></i>Planned</span></span></div>%s%s%s</div>' % (summary, chip, row, evidence, nv))


# ---------------------------------------------------------------- the four kinds, three states each
def _preview207(state):
    url = 'http://127.0.0.1:5173/'
    proves = 'The login page loads with no console errors.'
    if state == 'pass':
        row = _row207('pass', 'preview: chk-preview', _facts207('6 s'), proves)
        ev = _evbox207(
            _line207('Page', url, True) + _line207('Status', 'Loaded · answered 200 · no console errors')
            + '<div style="display:flex;gap:10px;flex-wrap:wrap">' + _fig207('Screenshot · 1280 by 800', 'Screenshot of the login page, sample') + '</div>' + _keep207())
        return _card207('Passed run', '1 of 1 passed', row, ev)
    if state == 'fail':
        row = _row207('fail', 'preview: chk-preview', _facts207('9 s'), proves)
        ev = _evbox207(
            _line207('Page', url, True) + _line207('Status', 'Loaded · answered 200 · 2 console errors')
            + _line207('Console', 'Uncaught TypeError: Cannot read properties of undefined (reading ‘map’)<br>Failed to load resource: the server responded with a status of 404', True)
            + '<div style="display:flex;gap:10px;flex-wrap:wrap">' + _fig207('Screenshot · 1280 by 800', 'Screenshot of the login page, sample') + '</div>' + _keep207())
        return _card207('Failed run', '0 of 1 passed', row, ev)
    row = _row207('skipped', _SKIPLABEL207['preview'], _facts207('0 ms'), proves)
    return _card207('Skipped run', '0 of 1 passed', row, '', _SKIPLABEL207['preview'])


def _a11y207(state):
    proves = 'The login page has no accessibility violations.'
    if state == 'pass':
        row = _row207('pass', 'accessibility_audit: chk-a11y', _facts207('7 s'), proves)
        ev = _evbox207(_line207('Page', 'http://127.0.0.1:5173/', True) + _line207('Result', '0 violations'))
        return _card207('Passed run', '1 of 1 passed', row, ev)
    if state == 'fail':
        row = _row207('fail', 'accessibility_audit: chk-a11y', _facts207('8 s'), proves)
        viol = ('<div style="display:flex;flex-direction:column">'
                '<div style="display:grid;grid-template-columns:minmax(0,1.1fr) 74px 74px minmax(0,1.2fr);gap:4px 10px;font-size:12.5px;align-items:baseline">'
                '<span style="color:var(--t3);font-size:12px">Rule</span><span style="color:var(--t3);font-size:12px">Impact</span><span style="color:var(--t3);font-size:12px">Elements</span><span style="color:var(--t3);font-size:12px">First element</span>'
                '<span style="%s">color-contrast</span><span>serious</span><span>3</span><span style="%s;overflow-wrap:anywhere">.login-hint</span>'
                '<span style="%s">label</span><span>critical</span><span>1</span><span style="%s;overflow-wrap:anywhere">input#email</span>'
                '<span style="%s">image-alt</span><span>moderate</span><span>2</span><span style="%s;overflow-wrap:anywhere">img.logo</span>'
                '</div></div>') % ((_MONO207,) * 6)
        ev = _evbox207(_line207('Page', 'http://127.0.0.1:5173/', True) + _line207('Result', '3 violations in 6 elements') + viol
                       + '<div style="display:flex;gap:10px;flex-wrap:wrap">' + _fig207('Screenshot · 1280 by 800, when the check asks for one', 'Screenshot of the login page, sample') + '</div>' + _keep207())
        return _card207('Failed run', '0 of 1 passed', row, ev)
    row = _row207('skipped', _SKIPLABEL207['accessibility_audit'], _facts207('0 ms'), proves)
    return _card207('Skipped run', '0 of 1 passed', row, '', _SKIPLABEL207['accessibility_audit'])


def _gauge207(value, limit, axis=3500):
    lim = limit * 100.0 / axis
    val = min(value, axis) * 100.0 / axis
    base = min(val, lim)
    over = max(0.0, val - lim)
    over_html = ('<i style="position:absolute;left:%.2f%%;top:0;bottom:0;width:%.2f%%;background:var(--red)"></i>' % (lim, over)) if over else ''
    return ('<div style="position:relative;height:10px;border-radius:5px;background:var(--sel);margin:3px 0 4px" role="img" aria-label="Measured %d against a limit of %d">'
            '<i style="position:absolute;left:0;top:0;bottom:0;width:%.2f%%;border-radius:5px 0 0 5px;background:var(--t2)"></i>%s'
            '<i style="position:absolute;left:%.2f%%;top:-3px;bottom:-3px;width:2px;background:var(--t1)"></i></div>' % (value, limit, base, over_html, lim))


def _perf207(state):
    proves = 'The login page’s largest paint stays under the limit.'
    metric = '<span style="%s">lcp_ms</span>' % _MONO207
    if state == 'pass':
        row = _row207('pass', 'performance_budget: chk-perf', _facts207('11 s'), proves)
        ev = _evbox207('<div style="display:flex;justify-content:space-between;gap:4px 12px;flex-wrap:wrap;font-size:12.5px"><span>%s measured <b style="font-weight:500">1840</b></span>'
                       '<span style="color:var(--t3)">limit 2500 · 660 under</span></div>%s' % (metric, _gauge207(1840, 2500)))
        return _card207('Passed run', '1 of 1 passed', row, ev)
    if state == 'fail':
        row = _row207('fail', 'performance_budget: chk-perf', _facts207('11 s'), proves)
        ev = _evbox207('<div style="display:flex;justify-content:space-between;gap:4px 12px;flex-wrap:wrap;font-size:12.5px"><span>%s measured <b style="font-weight:500;color:var(--red)">3180</b></span>'
                       '<span style="color:var(--t3)">limit 2500 · 680 over</span></div>%s' % (metric, _gauge207(3180, 2500)))
        return _card207('Failed run', '0 of 1 passed', row, ev)
    row = _row207('skipped', _SKIPLABEL207['performance_budget'], _facts207('0 ms'), proves)
    return _card207('Skipped run', '0 of 1 passed', row, '', _SKIPLABEL207['performance_budget'])


def _visual207(state):
    proves = 'The login page matches the design frame login-page.'
    figs = lambda diff: ('<div style="display:flex;gap:10px;flex-wrap:wrap">' + _fig207('Baseline · login-page', 'Baseline: the design frame login-page, sample')
                         + _fig207('Current · 1280 by 800', 'Current screenshot of the login page, sample', 'current') + diff + '</div>')
    if state == 'pass':
        row = _row207('pass', 'visual_compare: chk-visual', _facts207('8 s'), proves)
        ev = _evbox207(_line207('Frame', 'login-page', True) + _line207('Result', 'Difference 6 per mille · tolerance 20 per mille')
                       + figs(_fig207('Difference · none above the tolerance', 'Difference image: nothing above the tolerance, sample', 'diffnone')) + _keep207())
        return _card207('Passed run', '1 of 1 passed', row, ev)
    if state == 'fail':
        row = _row207('fail', 'visual_compare: chk-visual', _facts207('8 s'), proves)
        ev = _evbox207(_line207('Frame', 'login-page', True) + _line207('Result', 'Difference 38 per mille · tolerance 20 per mille · 18 over')
                       + figs(_fig207('Difference · changed areas in red', 'Difference image: two changed areas, sample', 'diff')) + _keep207())
        return _card207('Failed run', '0 of 1 passed', row, ev)
    row = _row207('skipped', _SKIPLABEL207['visual_compare'], _facts207('0 ms'), proves)
    return _card207('Skipped run', '0 of 1 passed', row, '', _SKIPLABEL207['visual_compare'])


_H207 = {'preview': 1270, 'a11y': 1150, 'performance': 840, 'visual': 1230}
_KINDS207 = {'preview': _preview207, 'a11y': _a11y207, 'performance': _perf207, 'visual': _visual207}


# ---------------------------------------------------------------- the window (the Run tab of a pull request that a crew made, as the runpage frames)
def _window207(cards, narrow, height):
    tb = ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div><span class="tbi" aria-label="%s"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
          '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
          '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span></div>' % 'Show sidebar')
    if narrow:
        ph = ('<div class="ph bar"><h3>Return to the page people came from</h3><span class="sub">#142 <span class="pillx ">Open</span></span>'
              '<div class="acts"><span class="icb" role="button" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></div></div>')
        pad = '12px 16px 20px'
        style = 'width:640px;height:%dpx' % height
        cls = 'app uni has-side collapsed pf-nar'
    else:
        ph = ('<div class="ph bar"><h3>Return to the page people came from</h3><span class="sub">#142 · orbyn-engineering <span class="pillx ">Open</span></span>'
              '<div class="acts"><span class="ghost">Open on GitHub</span><span class="icb" role="button" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></div></div>')
        pad = '14px 28px 24px'
        style = 'height:%dpx' % height
        cls = 'app uni has-side collapsed'
    tabs = ('<div class="tabs2"><span class="tab2">Summary</span><span class="tab2">Guide</span><span class="tab2">Conversation · 3</span>'
            '<span class="tab2">Files changed · 3</span><span class="tab2">Checks · 4</span><span class="tab2 on">Run</span></div>')
    note = ('<div class="pf-note">%s<span>Sample data. %s</span></div>' % (_ic207('info'), 'Each card is the Checks section of one run page.' if narrow
            else 'Three runs of one check, stacked to compare. Each card is the Checks section of one run page.'))
    body = '<div style="padding:%s;display:flex;flex-direction:column;gap:12px">%s%s</div>' % (pad, note, ''.join(cards))
    return ('<div class="stage"><div class="%s" style="%s">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain" style="grid-template-columns:minmax(0,1fr)">'
            '<div class="ecol" style="overflow:auto">%s%s%s</div></main></div></div></div>' % (cls, style, tb, ph, tabs, body))


# ---------------------------------------------------------------- captions (plain text: no angle brackets, no em dashes)
_PLANNED207 = (
    'Planned. The service is built and tested only for the skipped state of this kind (crates/orbyn-core/src/crew/tests/unrun_kinds.rs: '
    '“every_kind_this_version_does_not_run_records_the_limit_it_waits_on” and “the_documented_limits_are_the_ones_a_skip_reports”); the web does not draw it yet, so it is Planned. '
    'The pass and fail states are not built anywhere: run_check_with in crates/orbyn-core/src/crew/checks.rs gives %s no runner, so it reports skipped on every device, even one that has the desktop browser '
    '(only screenshot_only has a runner behind the browser host: crates/orbyn-core/src/crew/browser.rs, tests/page_host.rs). '
    'The Run page draws a check as one row from the run read: the outcome word, the label, exit code, duration, what it proves and the commit (web/src/features/crew/runpage/RunPage.tsx; RunPage.test.tsx “uses the run read for the prompt, checks, not-verified lines, commit and pull request” asserts a pass row and a fail row). '
    'That row is the top of each card here. The evidence under it (%s) is Planned: FlowRunCheck (web/src/generated/FlowRunCheck.ts) carries no such field, and no test names a skipped row or a page kind.')

_WORDS207 = (
    'The skipped row says what the service records, word for word: its label is the kind, “not run by this version.” and the kind’s accepted limit (checks.rs skipped() and ACCEPTED_LIMITS, cut by the service at 200 characters; this one is %d), '
    'and the same line is listed under Not verified. The sentence “no browser on this device” is not in the service: no kind has it. The nearest is screenshot_only’s “this device offers none”, '
    'and the four sentences here are about the decision each kind still waits on, not about a missing browser. The words are the service’s own and may change when the kind gets a runner; the picture follows them then.')

_PERSON207 = (
    'The screenshot is for you only: the service keeps the image in the run’s evidence folder on this device and its path and bytes never reach the worker or the lead (crates/orbyn-core/src/crew/browser.rs). '
    'No route serves the image yet, so “Open image” is a drawn wish, not a read. ')

_END207 = ' Sample data: the page, the numbers and the times are examples. App read at origin/main ' + _SHA207 + ' (git show only; tests read, not run). ' + _MARK207


def _desc207(kind):
    if kind == 'preview':
        return (_PLANNED207 % ('a preview', 'the page address and how it answered, the console errors and the screenshot')
                + ' Preview: PageParams in crates/orbyn-contracts/src/crew/check.rs is a loopback url and an optional screenshot, and its comment says a page that must load, and a preview also requires no console errors. '
                'The card shows that: the address, how it answered, the console errors and the screenshot. Failed: the page answered but logged errors. A page that answers outside 200 to 299 fails, as screenshot_only does (“GET url answered 404.”), '
                'and a browser that cannot load the page or send an image is an error, not a fail (tests/page_host.rs); that outcome is not drawn here. '
                'What “start” means is not decided: the service’s own sentence says who serves the page is still a decision, so the card shows the address and the answer, not a started server. '
                + _PERSON207 + _WORDS207 % len(_SKIPLABEL207['preview']) + _END207)
    if kind == 'a11y':
        return (_PLANNED207 % ('an accessibility audit', 'the violation list and the screenshot')
                + ' Accessibility audit: AccessibilityAudit reads the same PageParams (a loopback url and an optional screenshot). Failed: a list of violations, each with a rule, an impact, how many elements and the first element. '
                'The service has not chosen the audit tool or the bar: its sentence says which accessibility bar counts as passing is still a decision, so the rule names and the impact words in the picture (color-contrast, label, image-alt; serious, critical, moderate) are examples, and the card says “violations” without naming a bar. '
                + _PERSON207 + 'The screenshot is drawn only when the check asked for one. ' + _WORDS207 % len(_SKIPLABEL207['accessibility_audit']) + _END207)
    if kind == 'performance':
        return (_PLANNED207 % ('a performance budget', 'the measured value against its limit')
                + ' Performance budget: BudgetParams is a metric name and a maximum, nothing else. The card shows the metric as the contract names it (lcp_ms is the service tests’ own example), the measured value, the limit, and the gap in words and on a bar, so the failing state does not depend on colour. '
                'The contract has no unit and no page address, so the card shows no unit and does not say which page was measured; both are open until the kind has a runner. The service’s sentence says the metric, how it is measured and its maximum are still decisions. '
                'No image is part of this kind, so there is nothing kept for you to open. ' + _WORDS207 % len(_SKIPLABEL207['performance_budget']) + _END207)
    return (_PLANNED207 % ('a visual compare', 'the baseline, the current screenshot, the difference and the numbers')
            + ' Visual compare: VisualParams is a frame name and tolerance_permille (0 to 1000), so the card shows the frame, the difference and the tolerance in per mille, the contract’s own unit, with the baseline, the current screenshot and the difference side by side. '
            'What the difference measures (share of pixels, say) is not written in the contract; the service’s sentence says the baseline frame, its tolerance and where the image is kept are still decisions. '
            + _PERSON207 + 'The baseline is a design frame and the current image is the page screenshot; the difference image is drawn from the two. Where the baseline image is kept is still a decision, so the card does not say. '
            + _WORDS207 % len(_SKIPLABEL207['visual_compare']) + _END207)


_DESC_NARROW207 = (
    'Planned. The four new page kinds in a narrow window (640 px, the width of the runpage-narrow frame of the Engineer designs): one column, each Checks card full width, one state each (Preview skipped, Accessibility audit failed, Performance budget failed, Visual compare failed). '
    'The three evidence pictures wrap under each other and the screenshots stack; nothing scrolls sideways. The card header keeps its Planned mark and the run chip. '
    'The service and the web say the same as in the four frames above: the service is built and tested only for the skipped state (unrun_kinds.rs), the web draws only the row at the top of each card, and the evidence is Planned. '
    'The screenshot is for you only and the worker never receives it (browser.rs). The words in the skipped row are the service’s own; there is no “no browser on this device” sentence in the service.'
    + _END207)

_TITLES207 = {
    'pagecheck-preview': 'Run page: Preview check, passed, failed and skipped (Planned)',
    'pagecheck-a11y': 'Run page: Accessibility audit check, passed, failed and skipped (Planned)',
    'pagecheck-performance': 'Run page: Performance budget check, passed, failed and skipped (Planned)',
    'pagecheck-visual': 'Run page: Visual compare check, passed, failed and skipped (Planned)',
    'pagecheck-narrow-window': 'Run page: page checks in a narrow window (640 px) (Planned)',
}

_REVEAL207 = ' Reveal exists where a value was shown on your own computer, in the terminal block, and it stays local.'


def _make207():
    out = []
    for key, fn in _KINDS207.items():
        pic = _window207([fn('pass'), fn('fail'), fn('skip')], False, _H207[key])
        out.append(('pagecheck-' + key, pic, _desc207(key)))
    narrow = _window207([_KINDS207['preview']('skip'), _KINDS207['a11y']('fail'), _KINDS207['performance']('fail'), _KINDS207['visual']('fail')], True, 1580)
    out.append(('pagecheck-narrow-window', narrow, _DESC_NARROW207))
    return out


def _apply207():
    assert _AFTER207 in _IDS207 and not any(i in _IDS207 for i in _NEW207)
    # reconcile: pass 203's patch of the built file, made in the source
    k = _idx207('crew-ledger-redaction-locked')
    g, kid, t, d, s = SECTIONS[k]
    assert s.count(_REVEAL207) + d.count(_REVEAL207) == 1, ('pass207: reveal sentence count', s.count(_REVEAL207), d.count(_REVEAL207))
    SECTIONS[k] = (g, kid, t, d.replace(_REVEAL207, ''), s.replace(_REVEAL207, ''))
    ka = _idx207(_AFTER207)
    group = SECTIONS[ka][0]
    new = _make207()
    for i, pic, desc in new:
        assert _balance207(pic) == (0, 0), ('pass207: html.parser balance', i, _balance207(pic))
        assert '<' not in desc and '>' not in desc and '—' not in desc, ('pass207: caption text', i)
        assert desc.count(_MARK207) == 1 and desc.startswith('Planned.')
    for n, (i, pic, desc) in enumerate(new):
        SECTIONS.insert(ka + 1 + n, (group, i, _TITLES207[i], desc, pic))
    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS207[:ka + 1] + _NEW207 + _IDS207[ka + 1:] and len(SECTIONS) == len(_PRE207) + 5, 'pass207: ids or order'
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE207:
        if old[1] != 'crew-ledger-redaction-locked':
            assert by[old[1]] == old, ('pass207: another section changed', old[1])
    print('crew pass 207: %d page-check frames added (all Planned), 1 source reconciliation; %d screens, ids stable' % (len(new), len(SECTIONS)))


if any(_MARK207 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 207: already applied, nothing to do')
else:
    _apply207()
