"""Helpers for Part F (Engineer Designs): the Run page for a PR (W11). Used by fix_parity_part_f.py.
All colours are tokens. Every class added here starts with pf-. Do not use the bare classes l, f, sw, sel, tx, th, wrap, fail, ed for new styling."""
import re

PF_CSS = """
/* Part F: Run page for a PR (W11) */
.pf-hd{display:flex;align-items:center;gap:10px 14px;flex-wrap:wrap;min-width:0}
.pf-hd .pf-t{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1 1 260px}
.pf-hd .pf-t b{font-size:14px;font-weight:500;color:var(--t1)}
.pf-hd .pf-t small{font-size:12px;color:var(--t3);line-height:1.4}
.pf-hd .pf-r{display:flex;align-items:center;gap:8px;margin-left:auto;flex-wrap:wrap;justify-content:flex-end}
.pf-priv{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--t3);white-space:nowrap}
.pf-priv .ic{color:var(--t3)}
.pf-sec{background:var(--raise);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:8px;min-width:0}
.pf-sec>.pf-sh{display:flex;align-items:center;gap:8px;min-width:0}
.pf-sec>.pf-sh b{font-weight:500;color:var(--t1);font-size:13px}
.pf-sec>.pf-sh .pf-n{color:var(--t3);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.pf-sec>.pf-sh .pf-r{margin-left:auto;display:flex;gap:6px;align-items:center;flex:none}
.pf-sec .pf-more{color:var(--t2);font-size:12.5px;text-decoration:underline;text-underline-offset:2px}
.pf-q{border-radius:10px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);padding:9px 12px;color:var(--t1);font-size:13px;line-height:1.55;white-space:pre-wrap;word-break:break-word}
.pf-mask{display:inline-block;background:var(--sel);color:var(--t2);border-radius:4px;padding:0 5px;letter-spacing:1px;box-shadow:inset 0 0 0 1px var(--line);font:12px var(--mono)}
.pf-steps{display:flex;flex-direction:column;margin:0;padding:0;list-style:none}
.pf-step{display:grid;grid-template-columns:22px minmax(0,1fr) auto 18px;gap:8px;align-items:center;min-height:30px;border-top:1px solid var(--line);font-size:12.5px;color:var(--t1)}
.pf-step:first-child{border-top:0}
.pf-step .pf-i{color:var(--t3);font-size:12px;text-align:right}
.pf-step .pf-w{color:var(--t3);font-size:12px;white-space:nowrap}
.pf-step .ic{color:var(--t3)}
.pf-step.pf-cur .ic{color:var(--t1)}
.pf-tbl{display:grid;gap:0;font-size:12.5px;min-width:0}
.pf-tbl>div{padding:6px 8px 6px 0;border-top:1px solid var(--line);color:var(--t1);min-width:0;display:flex;flex-direction:column;justify-content:center;gap:1px}
.pf-tbl>div.pf-h{border-top:0;color:var(--t3);font-size:11.5px;padding-top:0}
.pf-tbl small{color:var(--t3);font-size:11.5px;line-height:1.4;display:block}
.pf-tbl code{font:11.5px var(--mono);color:var(--t1)}
.pf-chk{display:grid;grid-template-columns:18px minmax(0,1fr) auto;gap:8px;align-items:start;padding:7px 0;border-top:1px solid var(--line)}
.pf-chk:first-child{border-top:0}
.pf-chk .ic{margin-top:2px;color:var(--t3)}
.pf-chk b{font-weight:500;color:var(--t1);font-size:12.5px}
.pf-chk small{display:block;color:var(--t3);font-size:12px;line-height:1.45}
.pf-chk .pf-p{color:var(--t2);font-size:12px;line-height:1.45}
.pf-chk .pf-p i{font-style:normal;color:var(--t3)}
.pf-chk .pf-e{color:var(--t3);font:11.5px var(--mono);white-space:nowrap}
.pf-fnd{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 10px;padding:8px 0;border-top:1px solid var(--line);align-items:start}
.pf-fnd:first-child{border-top:0}
.pf-fnd b{font-weight:500;color:var(--t1);font-size:12.5px}
.pf-fnd small{display:block;color:var(--t3);font-size:12px;line-height:1.45}
.pf-fnd .pf-pth{font:11.5px var(--mono);color:var(--t2)}
.pf-files{display:flex;flex-direction:column}
.pf-file{display:flex;align-items:center;gap:8px;height:28px;color:var(--t2);font-size:12.5px;min-width:0}
.pf-file .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-family:var(--mono);font-size:12px}
.pf-file .num{color:var(--t1);font-size:12px;white-space:nowrap}
.pf-file .num i{font-style:normal;color:var(--t3)}
.pf-proof{display:flex;flex-direction:column;gap:8px}
.pf-kv{display:grid;grid-template-columns:70px minmax(0,1fr);gap:4px 10px;font-size:12px;color:var(--t3)}
.pf-kv b{font-weight:400;color:var(--t1);overflow-wrap:anywhere}
.pf-kv code{font:11px var(--mono);color:var(--t1);overflow-wrap:anywhere}
.pf-cmd{display:flex;align-items:flex-start;gap:8px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);border-radius:9px;padding:7px 9px;font:11.5px/1.5 var(--mono);color:var(--t1);overflow-wrap:anywhere}
.pf-cmd span{flex:1;min-width:0}
.pf-cmd .icb{flex:none}
.pf-note{display:flex;gap:8px;align-items:flex-start;font-size:12px;color:var(--t3);line-height:1.45}
.pf-note .ic{flex:none;margin-top:2px}
.pf-list{margin:0;padding:0 0 0 16px;color:var(--t2);font-size:12.5px;line-height:1.5}
.pf-ban{display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:var(--raise);color:var(--t1);font-size:12.5px;line-height:1.45;margin:0 28px 10px}
.pf-ban .ic{flex:none;color:var(--t3)}
.pf-ban.pf-err{background:var(--red-bg)}
.pf-ban.pf-err .ic{color:var(--red)}
.pf-ban .pf-r{margin-left:auto;display:flex;gap:6px;flex:none;align-items:center}
.pf-ban a,.pf-ban .pf-lnk{color:var(--t1);text-decoration:underline;text-underline-offset:2px}
.pf-pop{position:absolute;right:28px;top:196px;width:380px;background:var(--main);border-radius:12px;padding:12px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;flex-direction:column;gap:8px;z-index:6}
.app[data-th="dark"] .pf-pop,.app[data-th="dim"] .pf-pop{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.pf-pop h6{margin:0;font-size:13px;font-weight:500;color:var(--t1)}
.pf-pop p{margin:0;font-size:12px;color:var(--t3);line-height:1.45}
.pf-opt{display:grid;grid-template-columns:18px minmax(0,1fr) auto;gap:8px;align-items:start;padding:5px 0;font-size:12.5px;color:var(--t1)}
.pf-opt .pf-cb{width:16px;height:16px;border-radius:5px;box-shadow:inset 0 0 0 1.5px var(--line2);display:inline-grid;place-items:center;color:var(--btnt);margin-top:1px}
.pf-opt .pf-cb.on{background:var(--btn);box-shadow:none}
.pf-opt .pf-cb.lk{background:var(--sel);box-shadow:none;color:var(--t3)}
.pf-opt small{display:block;color:var(--t3);font-size:12px;line-height:1.4}
.pf-opt .pf-sz{color:var(--t3);font-size:11.5px;white-space:nowrap}
.pf-pop .pf-foot{display:flex;gap:6px;justify-content:flex-end;align-items:center;border-top:1px solid var(--line);padding-top:10px;margin-top:2px}
.pf-prev{display:grid;grid-template-columns:minmax(0,1fr) 230px;gap:14px;min-width:0}
.pf-mini{border-radius:10px;background:var(--raise);padding:10px;display:flex;flex-direction:column;gap:6px;min-width:0}
.pf-mini .pf-ml{height:8px;border-radius:4px;background:var(--sel)}
.pf-mini .pf-mh{font-size:11px;color:var(--t2);font-weight:500}
.pf-mini .pf-mp{font-size:10.5px;color:var(--t3)}
.pf-chip2{font-family:var(--sans);display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 8px;border-radius:999px;background:var(--raise);color:var(--t2);font-size:11.5px;white-space:nowrap}
.pf-sk{display:block;height:10px;border-radius:5px;background:var(--sel)}
.pf-doc{display:flex !important;flex-direction:column;background:var(--main);color:var(--t1)}
.pf-doc .pf-url{height:40px;flex:none;display:flex;align-items:center;gap:10px;padding:0 16px;border-bottom:1px solid var(--line);background:var(--bg)}
.pf-doc .pf-url .pf-u{flex:1;max-width:520px;height:26px;border-radius:8px;background:var(--raise);display:flex;align-items:center;padding:0 10px;font-size:12px;color:var(--t2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pf-doc .pf-pg{width:100%;max-width:760px;margin:0 auto;padding:28px 28px 32px;display:flex;flex-direction:column;gap:14px;box-sizing:border-box}
.pf-doc .pf-pg h1{margin:0;font-size:21px;font-weight:500;letter-spacing:-.015em;color:var(--t1)}
.pf-doc .pf-pg .pf-meta{font-size:12.5px;color:var(--t3);line-height:1.5}
.pf-doc .pf-foot2{font-size:12px;color:var(--t3);border-top:1px solid var(--line);padding-top:12px;line-height:1.5}
.pf-nar .pf-hd .pf-r{margin-left:0;width:100%;justify-content:flex-start}
.pf-nar .pf-pop{width:auto;left:16px;right:16px}
.pf-nar .pf-prev{grid-template-columns:minmax(0,1fr)}
.dlg .ac-sub{color:var(--t3)}
.app .dlg .ac-sub{color:var(--t3)}
"""

# ------------------------------------------------------------------ small pieces


def svg(i, cls='ic sm', style=''):
    return '<svg class="%s" aria-hidden="true"%s><use href="#%s"/></svg>' % (cls, (' style="%s"' % style) if style else '', i)


def st(kind, text, dot=True):
    d = '<i class="sd"></i>' if dot else ''
    return '<span class="st %s">%s%s</span>' % (kind, d, text)


def section_of(s, sid):
    a = s.index('<section id="%s"' % sid)
    return s[a:s.index('</section>', a) + 10]


def h2(html):
    return re.search(r'<h2>(.*?)</h2>', html, re.S).group(1)


def insert_after(s, anchor_id, items):
    """items: list of (id, title, section_html). Adds the sections after anchor_id and the TOC links after its link."""
    a = s.index('<section id="%s"' % anchor_id)
    b = s.index('</section>', a) + 10
    s = s[:b] + ''.join(h for _, _, h in items) + s[b:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor_id), s)
    links = ''.join('<a href="#%s">%s</a>' % (i, t) for i, t, _ in items)
    return s[:m.end()] + links + s[m.end():]


def sec(i, title, desc, stage_html):
    return '<section id="%s"><h2>%s</h2><p>%s</p>%s</section>\n' % (i, title, desc, stage_html)


class Win:
    """Title bar and sidebar taken from the Pull requests detail frame, so every Run page frame shares the exact shell."""

    def __init__(self, s):
        x = section_of(s, 'pr-detail-cards')
        i = x.index('<div class="stage">')
        k = x.index('<main')
        self.pre = x[i + len('<div class="stage">'):k]   # <div class="app uni has-side"> ... </aside>
        self.ph_cards = x

    def full(self, main, h=None, w=None, popover='', dialog=''):
        style = ''
        if h or w:
            style = ' style="%s%s"' % ('height:%dpx;' % h if h else '', 'width:%dpx;' % w if w else '')
        pre = self.pre.replace('<div class="app uni has-side">', '<div class="app uni has-side"%s>' % style, 1)
        return '<div class="stage">%s<main class="emain "><div class="ecol">%s</div>%s%s</main></div></div></div>' % (pre, main, popover, dialog)

    def narrow(self, main, h=720, w=640, popover='', dialog=''):
        pre = self.pre
        pre = pre.replace('<div class="app uni has-side">', '<div class="app uni has-side collapsed pf-nar" style="width:%dpx;height:%dpx">' % (w, h), 1)
        pre = pre.replace('aria-label="Hide sidebar"', 'aria-label="Show sidebar"', 1)
        pre = pre.replace('grid-template-columns:224px minmax(0,1fr)', 'grid-template-columns:minmax(0,1fr)', 1)
        a = pre.index('<aside class="side">')
        pre = pre[:a] + pre[pre.index('</aside>', a) + 8:]
        return '<div class="stage">%s<main class="emain "><div class="ecol">%s</div>%s%s</main></div></div></div>' % (pre, main, popover, dialog)


# ------------------------------------------------------------------ the PR page pieces
TABS = ('<div class="tabs2"><span class="tab2">Summary</span><span class="tab2">Guide</span><span class="tab2">Conversation · 3</span>'
        '<span class="tab2">Files changed · 3</span><span class="tab2">Checks · 4</span><span class="tab2%s">Run</span></div>')


def tabs(run_on=True, run_tab=True):
    t = TABS % (' on' if run_on else '')
    if not run_tab:
        t = t.replace('<span class="tab2">Run</span>', '').replace('<span class="tab2 on">Run</span>', '')
        t = t.replace('Files changed · 3', 'Files changed · 2')
    return t


def head(title='Return to the page people came from', state='Open', sub_extra='', short=False, num='142'):
    sub = '#%s' % num if short else '#%s · orbyn-engineering' % num
    return ('<div class="ph bar"><h3>%s</h3><span class="sub">%s <span class="pillx ">%s</span>%s</span>'
            '<div class="acts">%s<span class="icb" role="button" aria-label="More actions">%s</span></div></div>'
            % (title, sub, state, sub_extra, '' if short else '<span class="ghost">Open on GitHub</span>', svg('i-more')))


def banner(text, kind='', actions='', icon='i-info'):
    ic = svg(icon, style='color:var(--red)') if kind == 'pf-err' else svg(icon)
    return '<div class="pf-ban %s">%s<span>%s</span><span class="pf-r">%s</span></div>' % (kind, ic, text, actions)


MASK = '<span class="pf-mask">●●●●●●●●</span>'

PROMPT = ('Login sends people to /home. Make it return them to the page they came from when next points inside the app, and to / otherwise. '
          'Add tests. Don’t touch the session code. Use the staging token %s for the e2e run only.' % MASK)


def step(n, text, who, icon='i-check2', cur=False):
    return '<li class="pf-step%s"><span class="pf-i">%s</span><span>%s</span><span class="pf-w">%s</span>%s</li>' % (' pf-cur' if cur else '', n, text, who, svg(icon))


PLAN6 = [("Read auth/redirect.ts and its callers", "Claude Code"), ("Use next when it points inside the app", "Claude Code"),
         ("Send anything else to /", "Claude Code"), ("Add tests for the redirect", "Codex"),
         ("Run the checks on macOS and Linux", "Claude Code"), ("Review the diff for open redirects", "OpenCode")]


def plan_sec(rows=PLAN6, more=None, total=None):
    items = ''.join(step(i + 1, t, w) for i, (t, w) in enumerate(rows))
    mo = '<span class="pf-more">%s</span>' % more if more else ''
    return ('<div class="pf-sec" id="pf-plan"><div class="pf-sh"><b>Plan</b><span class="pf-n">%d steps · all done</span><span class="pf-r">%s</span></div><ol class="pf-steps">%s</ol></div>'
            % (total or len(rows), mo, items))


def prompt_sec(text=PROMPT, note='Your words. One value was hidden because it looked like a key.'):
    return ('<div class="pf-sec"><div class="pf-sh"><b>Prompt</b><span class="pf-n">%s</span></div><div class="pf-q">%s</div></div>' % (note, text))


def route_sec():
    rows = [("Implement", "Claude Code · Sonnet 5.5 · Medium", "Installed, signed in, can edit code in auth/. No verified results yet · using defaults."),
            ("Tests", "Codex · GPT-5.5 · Medium", "Installed, signed in, a different engine from the author of the change."),
            ("Review", "OpenCode · DeepSeek V4 · High", "A third vendor for the review, read-only checkout.")]
    cells = '<div class="pf-h">Task</div><div class="pf-h">Engine</div><div class="pf-h">Why</div>'
    for a, b, c in rows:
        cells += '<div><b style="font-weight:500">%s</b></div><div>%s</div><div><small style="font-size:12px">%s</small></div>' % (a, b, c)
    return ('<div class="pf-sec"><div class="pf-sh"><b>Route</b><span class="pf-n">3 tasks · chosen by Crew, none by you</span></div>'
            '<div class="pf-tbl" style="grid-template-columns:90px minmax(0,1.1fr) minmax(0,1.5fr)">%s</div></div>' % cells)


def checks_sec(detail=True, stale=False, failed=False):
    def row(ok, name, cmd, exit_, dur, proves=None):
        ic = svg('i-check2') if ok == 'ok' else (svg('i-x', style='color:var(--red)') if ok == 'bad' else svg('i-clock'))
        p = ('<div class="pf-p"><i>Proves:</i> %s</div>' % proves) if proves and detail else ''
        chip = ' <span class="pf-chip2">Stale</span>' if stale else ''
        return ('<div class="pf-chk">%s<div><b>%s</b><small><span style="font-family:var(--mono);font-size:11.5px">%s</span></small>%s</div>'
                '<span class="pf-e">exit %s · %s%s</span></div>' % (ic, name, cmd, p, exit_, dur, chip))
    lint = row('ok', 'lint', 'pnpm lint', 0, '4 s', 'The changed files follow the style rules.')
    unit = row('ok', 'unit', 'pnpm test auth', 0, '22 s', 'next=//evil.com is rejected and next=/billing is kept.')
    if failed:
        e2e = row('bad', 'e2e (macOS)', 'pnpm test:e2e --project=macos', 1, '1 min 48 s', 'Login returns to the page people came from.')
        rows = e2e + lint + unit
    else:
        e2e = row('ok', 'e2e (macOS)', 'pnpm test:e2e --project=macos', 0, '1 min 48 s', 'Login returns to the page people came from.')
        rows = lint + unit + e2e
    n = '3 checks · 2 passed · 1 failed' if failed else ('3 checks · 3 passed on a41c9e2, not run on e7d03bb' if stale else '3 checks · 3 passed')
    tail = '' if stale else ' · commit a41c9e2'
    return ('<div class="pf-sec"><div class="pf-sh"><b>Checks</b><span class="pf-n">%s%s</span></div>%s</div>' % (n, tail, rows))


def findings_sec(expanded=True):
    f1 = ('<div class="pf-fnd"><div><b>next accepts //host as a path</b><small><span class="pf-pth">auth/redirect.ts:18</span> · Security review · Codex</small>%s</div>%s</div>'
          % ('<small>Claim: //evil.com starts with a slash and passes the check. Evidence: the unit test failed before the fix. Fixed in a41c9e2.</small>' if expanded else '',
             st('ok', 'Confirmed · fixed')))
    f2 = ('<div class="pf-fnd"><div><b>The full next value is logged</b><small><span class="pf-pth">auth/redirect.ts:31</span> · Correctness review · OpenCode</small>%s</div>%s</div>'
          % ('<small>Dropped by the Finding check: the value is a path, not a secret, and the log line is already redacted.</small>' if expanded else '',
             st('', 'Dropped')))
    return ('<div class="pf-sec"><div class="pf-sh"><b>Findings</b><span class="pf-n">2 findings · 1 confirmed and fixed · 1 dropped</span></div>%s%s'
            '<div class="pf-note">%s<span>Only confirmed findings block. Model reviews are advisory.</span></div></div>' % (f1, f2, svg('i-info')))


def diff_sec():
    files = [('auth/redirect.ts', '+12', '−3'), ('auth/redirect.test.ts', '+24', '−0'), ('docs/login.md', '+3', '−1')]
    rows = ''.join('<div class="pf-file">%s<span class="nm">%s</span><span class="num">%s <i>%s</i></span></div>' % (svg('i-diff'), n, a, b) for n, a, b in files)
    return ('<div class="pf-sec"><div class="pf-sh"><b>Diff</b><span class="pf-n">3 files · +39 −4</span><span class="pf-r"><span class="ghost sm">Open in Changes</span></span></div>'
            '<div class="pf-files">%s</div></div>' % rows)


def proof_card(state='ok', cmd=True):
    chip = '<span class="st planned">Planned</span>'
    kv = ('<div class="pf-kv"><span>Signed by</span><b>This device · key <code>7F3A…C21E</code></b>'
          '<span>Statement</span><b><code>https://orbyn.dev/crew-result/v0</code></b>'
          '<span>Commit</span><b><code>a41c9e2</code>%s</b>'
          '<span>Signed</span><b>Sat 7 Nov 2026, 14:58</b></div>' % (' <span class="t3">· the PR now has e7d03bb</span>' if state == 'stale' else ''))
    c = ('<div class="pf-cmd"><span>orbyn verify https://github.com/orbyn-dev/<wbr>orbyn-engineering/<wbr>pull/142</span><span class="icb" role="button" aria-label="Copy the command" title="Copy the command">%s</span></div>'
         '<div class="pf-note"><span class="pf-chip2">Example</span><span>Planned: verifying is not in the beta. This is how anyone will check it.</span></div>' % svg('i-copy')) if cmd else ''
    return ('<div class="pf-sec"><div class="pf-sh"><b>Signed proof</b><span class="pf-r">%s</span></div>'
            '<div class="pf-note">%s<span>Planned: signing the result is not in the beta. The values below are an example of what it will show.</span></div>%s%s</div>' % (chip, svg('i-info'), kv, c))


def notverified_card(items=('The mobile app’s redirect: no check covers it.',)):
    li = ''.join('<li>%s</li>' % i for i in items)
    return '<div class="pf-sec"><div class="pf-sh"><b>Not verified</b><span class="pf-n">%d</span></div><ul class="pf-list">%s</ul></div>' % (len(items), li)


def local_card():
    return ('<div class="pf-sec"><div class="pf-sh"><b>This page</b></div><div class="pf-note">%s<span>Generated on this device from the run’s own records. Nothing leaves it unless you save it or copy it.</span></div></div>' % svg('i-lock'))


def run_header(status=None, pub='private', title='Login redirect crew', sub='Lead: Claude Code · Opus 5.5 · High · 3 workers · Sat 7 Nov 2026, 14:58 · 2 h 14 min', failed=False):
    status = status or (st('err', 'Failed') if failed else st('ok', 'Passed'))
    save = '<span class="btn%s">%s Save as file</span>'
    cp = '<span class="ghost%s">%s Copy PR comment</span>'
    if pub in ('private', 'error'):
        right = '<span class="pf-priv">%s Private to this device</span>' % svg('i-lock') + save % ('', svg('i-download')) + cp % ('', svg('i-copy'))
    elif pub == 'open':
        right = '<span class="pf-priv">%s Private to this device</span>' % svg('i-lock') + save % (' on', svg('i-download')) + cp % ('', svg('i-copy'))
    elif pub == 'saved':
        right = '<span class="pf-priv">%s Saved</span><span class="ghost">Show in Finder</span>' % svg('i-check') + cp % ('', svg('i-copy'))
    elif pub == 'copied':
        right = '<span class="pf-priv">%s Copied</span>' % svg('i-check') + save % ('', svg('i-download')) + cp % ('', svg('i-copy'))
    else:
        right = ''
    return ('<div class="pf-hd"><div class="pf-t"><b>%s %s</b><small>%s</small></div><span class="pf-r">%s</span></div>' % (title, status, sub, right))


def cols(left, right):
    return '<div class="cols"><div class="blk" style="gap:12px">%s</div><div class="blk" style="gap:12px">%s</div></div>' % (left, right)


def run_main(left, right, run_tab=True, banner_html='', hdr=None, pub='private', status=None, failed=False):
    hdr = hdr if hdr is not None else run_header(pub=pub, status=status, failed=failed)
    pad = '<div style="padding:14px 28px 12px">%s</div>' % hdr
    return head() + banner_html + tabs(run_on=True, run_tab=run_tab) + pad + cols(left, right)


# CSS added after the first Part F release (save/copy instead of publish, crew-run marker). Added once, marker first line.
PF_CSS2 = """
/* pf2: save as file and copy PR comment */
.pf-md{font-family:var(--mono);font-size:11.5px;line-height:1.55;background:var(--sel);border-radius:8px;padding:10px 12px;color:var(--t2);white-space:pre-wrap;overflow-wrap:anywhere}
.pf-opt.pf-dis{opacity:1}.pf-opt.pf-dis small{color:var(--t3)}
.pf-opt .st.planned{margin-left:6px}
.pf-crewrun{display:inline-flex;align-items:center;gap:4px;margin-left:8px;font-size:11.5px;color:var(--t3);white-space:nowrap;flex:none}
.pf-crewrun .ic{width:12px;height:12px}
.pf-crewrun.pf-first{margin-left:0;margin-right:8px}
"""
