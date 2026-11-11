"""Engineer Designs, Part F: the Run page for a PR (W11), frames runpage-*. Used by fix_parity_part_f.py."""
from parity_f_lib import *  # noqa: F401,F403


def dlg(title, body, acts, w=480, p=''):
    return ('<div class="scrim"><div class="dlg" role="dialog" aria-label="%s" style="width:%dpx"><h4>%s</h4>%s%s<div class="acts">%s</div></div></div>'
            % (title, w, title, ('<p>%s</p>' % p) if p else '', body, acts))


def build(s):
    W = Win(s)
    out = []

    def add(i, title, desc, html):
        out.append((i, title, sec(i, title, desc, html)))

    full_left = prompt_sec() + plan_sec() + route_sec() + checks_sec() + findings_sec() + diff_sec()
    full_right = proof_card() + notverified_card() + local_card()

    # 1 default
    add('runpage', 'Run page: a pull request made by a crew',
        'A pull request that an Orbyn run made has a Run tab after Checks. It is one page for that task: the prompt, the plan, the route, the checks, the findings and the diff, beside the signed proof. '
        'It is generated on this device from the run’s own records and stays private to this device. Save as file and Copy PR comment are the only ways it leaves; Orbyn uploads nothing in the beta. A hosted or shared link is Planned. The Run tab appears only on pull requests that an Orbyn run made, on the device that ran it. '
        'The signed proof is Planned: its card is an example. Engines, times and counts are sample data.',
        W.full(run_main(full_left, full_right), h=1540))

    # 2 long plan
    long_plan = [("Read auth/redirect.ts and its callers", "Claude Code"), ("Map every place that builds a login URL", "Claude Code"),
                 ("Use next when it points inside the app", "Claude Code"), ("Send anything else to /", "Claude Code"),
                 ("Cover next=//evil.com and next=https://evil.com", "Claude Code"), ("Add tests for the redirect", "Codex"),
                 ("Add a test for an encoded next", "Codex"), ("Run lint and unit tests", "Claude Code")]
    add('runpage-plan-long', 'Run page: a long plan',
        'A plan with many steps shows the first eight and “Show all 14 steps”. Each step keeps its owner and state, so a long plan is a list you can scan, not a wall. Opening it shows the rest in the same list; the page never scrolls sideways.',
        W.full(run_main(prompt_sec() + plan_sec(long_plan, more='Show all 14 steps', total=14) + route_sec(), proof_card() + notverified_card() + local_card()), h=920))

    # 3 findings and checks in detail
    add('runpage-findings', 'Run page: checks and findings in detail',
        'Each check shows its command, exit code, duration and commit, and one line on what it proves. Each finding shows where it is, who found it, its claim and evidence, and how it ended: confirmed and fixed, or dropped by the Finding check. '
        'Only confirmed findings block; model reviews are advisory, and the page says so.',
        W.full(run_main(checks_sec() + findings_sec(), proof_card(cmd=False) + notverified_card(('The mobile app’s redirect: no check covers it.', 'Behaviour in browsers older than the supported list.'))), h=790))

    # 4 verify
    ver = ('<div class="pf-cmd" style="margin:2px 0 8px"><span>orbyn verify https://github.com/orbyn-dev/<wbr>orbyn-engineering/<wbr>pull/142</span><span class="icb" role="button" aria-label="Copy the command">%s</span></div>' % svg('i-copy')
           + '<div class="pf-sec" style="margin-bottom:8px"><div class="pf-sh"><b>Result</b><span class="pf-r">%s</span></div>' % '<span class="st planned">Planned</span>'
           + '<div class="pf-kv"><span>Signature</span><b>Valid · key <code>7F3A…C21E</code></b><span>Commit</span><b>a41c9e2 matches the head of the pull request</b>'
             '<span>Statement</span><b><code>https://orbyn.dev/crew-result/v0</code></b><span>Checks</span><b>3 run · 3 passed</b><span>Reviewers</span><b>Codex, OpenCode · a different vendor from the author</b></div></div>'
           + '<div class="pf-note">%s<span>Planned: verifying is not in the beta, so this dialog shows an example. Verifying will check that the proof was signed by this device’s key and that it describes this commit. It will not run the checks again.</span></div>' % svg('i-info'))
    add('runpage-verify', 'Run page: verify the signed proof',
        'Planned: the signed proof and `orbyn verify` are not in the beta; the run page, its checks and its findings are real. When it ships, verify opens a dialog with the command anyone can run and the result of running it here: the signature, the commit it covers, the statement type, the checks and the reviewers by vendor. It will say what verifying means and what it doesn’t: it does not run the checks again. '
        '“Verify from file” checks an offline copy. The command and the result shown are examples.',
        W.full(run_main(full_left, full_right), h=1540, dialog=dlg('Verify this proof (Planned)', ver, '<span class="ghost">Verify from file…</span><span class="btn">Done</span>', w=600)))

    # 5 save / copy menu
    def opt(on, title, small, sz='', lock=False, planned=False):
        if planned:
            cb = '<span class="pf-cb">%s</span>' % ''
        else:
            cb = '<span class="pf-cb lk">%s</span>' % svg('i-lock', 'ic sm') if lock else ('<span class="pf-cb on">%s</span>' % svg('i-check', 'ic sm') if on else '<span class="pf-cb"></span>')
        pl = '<span class="st planned">Planned</span>' if planned else ''
        return '<div class="pf-opt%s">%s<div>%s%s<small>%s</small></div><span class="pf-sz">%s</span></div>' % (' pf-dis' if planned else '', cb, title, pl, small, sz)
    pop = ('<div class="pf-pop" role="dialog" aria-label="Save this run"><h6>Save or copy this run</h6>'
           '<p>Nothing has left this device and Orbyn uploads nothing. Choose what a reader will see; Save as file and Copy PR comment use the same choices.</p>'
           + opt(True, 'Result', 'Always included.', '1 KB', lock=True)
           + opt(True, 'Plan', '6 steps with their owners.', '2 KB') + opt(True, 'Route', 'Which engine did what, and why.', '1 KB')
           + opt(True, 'Checks', 'Commands, exit codes and durations.', '3 KB') + opt(True, 'Findings', 'Confirmed and dropped, with evidence.', '3 KB')
           + opt(False, 'Diff', 'Off. It is already in the pull request.', '9 KB') + opt(False, 'Prompt', 'Off. It can hold private context.', '1 KB')
           + opt(True, 'Secrets hidden', 'Locked on: anything that looks like a key or a token is hidden in everything saved or copied, and this cannot be turned off.', '1 value', lock=True)
           + opt(False, 'Share a link', 'A hosted page anyone can open.', '', planned=True)
           + '<div class="pf-note" style="margin-top:2px"><span class="ghost sm">Preview what is saved or copied</span></div>'
           + '<div class="pf-foot"><span class="ghost">Cancel</span><span class="ghost">%s Copy PR comment</span><span class="btn">%s Save as file</span></div></div>' % (svg('i-copy'), svg('i-download')))
    add('runpage-publish-menu', 'Run page: save or copy, choose what is included',
        'Save as file and Copy PR comment are the two actions. Either opens this panel. Nothing is uploaded: Orbyn sends nothing to an outside service in the beta. The result is always included. The plan, route, checks and findings are on; the diff (already in the pull request) and the prompt (it can hold private context) are off. '
        'Secrets are hidden in every section and that is locked on, with its reason. A hosted or shared link is shown only as Planned. (The frame id keeps its earlier name.)',
        W.full(run_main(full_left, full_right, pub='open'), h=1540, popover=pop))

    # 6 preview
    mini = ('<div class="pf-mini"><span class="pf-mh">Login redirect crew · Passed</span><span class="pf-mp">Result</span><span class="pf-ml" style="width:86%"></span><span class="pf-ml" style="width:70%"></span>'
            '<span class="pf-mh" style="margin-top:4px">Plan</span><span class="pf-ml" style="width:78%"></span><span class="pf-ml" style="width:64%"></span><span class="pf-ml" style="width:72%"></span>'
            '<span class="pf-mh" style="margin-top:4px">Checks</span><span class="pf-ml" style="width:80%"></span><span class="pf-ml" style="width:60%"></span></div>')
    md = ('<div class="pf-md">**Login redirect crew · Passed** (Orbyn Crew, Sat 7 Nov 2026, 14:58)\n'
          'Checks: lint ✓ · unit ✓ · e2e ✓\n'
          'Findings: 2 (1 confirmed and fixed, 1 dropped)\n'
          'Not verified: the mobile app’s redirect.\n'
          'Run page: ~/Documents/orbyn-runs/login-redirect-142.html</div>')
    prev = ('<div class="pf-prev"><div style="display:flex;flex-direction:column;gap:8px">'
            '<div class="pf-tbl" style="grid-template-columns:minmax(0,1fr) 70px"><div class="pf-h">What is saved or copied</div><div class="pf-h">Size</div>'
            '<div>Result</div><div>1 KB</div><div>Plan, 6 steps</div><div>2 KB</div><div>Route, 3 tasks</div><div>1 KB</div><div>Checks, 3</div><div>3 KB</div><div>Findings, 2</div><div>3 KB</div>'
            '<div><b style="font-weight:500">Not included</b><small>Diff, prompt</small></div><div>—</div></div>'
            '<div class="pf-note">%s<span><b style="font-weight:500;color:var(--t1)">1 value hidden:</b> a token in a check’s output. It is replaced by ●●●●●●●● in the file and in the comment. This is always on.</span></div>' % svg('i-shield')
            + '</div><div style="display:flex;flex-direction:column;gap:8px"><b style="font-weight:500;font-size:12px">The comment, as Markdown</b>' + md + mini + '</div></div>'
            + '<div class="pf-note">%s<span>Save as file writes one static page to a place you choose. Copy PR comment puts the Markdown above on the clipboard; you paste it into the pull request yourself. Neither sends anything anywhere.</span></div>' % svg('i-info'))
    add('runpage-publish-preview', 'Run page: preview what is saved or copied',
        'Before anything is written or copied the preview shows exactly what it contains, section by section with sizes, what is left out, how many values were hidden and why, and the Markdown that Copy PR comment will put on the clipboard. '
        'Back returns to the choices. Nothing is sent anywhere. (The frame id keeps its earlier name.)',
        W.full(run_main(full_left, full_right, pub='open'), h=1540, dialog=dlg('Preview: what is saved or copied', prev, '<span class="ghost">Back</span><span class="ghost">%s Copy PR comment</span><span class="btn">%s Save as file…</span>' % (svg('i-copy'), svg('i-download')), w=700)))

    # 7 saved
    ban = banner('Saved to ~/Documents/orbyn-runs/login-redirect-142.html on Sat 7 Nov 2026, 15:02. It is one static page; open it in a browser or attach it wherever you like. Plan, route, checks and findings are included.', '',
                 '<span class="ghost sm">%s Copy the path</span>' % svg('i-copy'), icon='i-check')
    add('runpage-published', 'Run page: saved',
        'After saving, the header says so and shows where the file is, with Show in Finder and Copy the path. The page itself does not change. Anything that was left out is still only on this device. Nothing was uploaded. '
        'If the run changes later, the saved file stays as it was until you save again. (The frame id keeps its earlier name.)',
        W.full(run_main(full_left, full_right, pub='saved', banner_html='<div style="height:0"></div>' + ban), h=1605))

    # 7b copied
    banc = banner('Copied to the clipboard on Sat 7 Nov 2026, 15:03. Paste it into a comment on pull request #142 yourself. Result, plan, route, checks and findings are in it; one value was hidden.', '',
                  '<span class="ghost sm">Copy again</span>', icon='i-check')
    add('runpage-copied', 'Run page: copied',
        'After Copy PR comment the header says so. Orbyn does not post it: the person pastes it into the pull request, so nothing is sent and nothing can be posted to the wrong place. The Markdown is a short summary, the check results and a path to the saved page if there is one.',
        W.full(run_main(full_left, full_right, pub='copied', banner_html='<div style="height:0"></div>' + banc), h=1605))

    # 8 save error
    ban = banner('Couldn’t save the file. Nothing was written. The folder isn’t writable (~/Documents/orbyn-runs: permission denied). Choose another place, or copy the PR comment instead.', 'pf-err',
                 '<span class="ghost sm">Copy the error</span><span class="btn sm">Choose another place</span>', icon='i-alert')
    add('runpage-publish-error', 'Run page: saving failed',
        'When the file can’t be written the page says what happened in plain words and that nothing was written, with the reason the system gave and a way forward. The page stays private to this device. Red is only for the failure. (The frame id keeps its earlier name.)',
        W.full(run_main(full_left, full_right, pub='error', banner_html=ban), h=1605))

    # 10 no run
    summ = ('<div class="card"><div style="display:flex;align-items:center"><b style="font-weight:500">Summary</b></div><span class="t2">Bump the date library to 4.2 and update the two call sites that used the removed option.</span></div>'
            '<div class="card" style="gap:0"><div class="kv"><b style="font-weight:500;color:var(--t1)">Files changed</b><span>+14 <span style="color:var(--t3)">−6</span></span></div></div>')
    side = ('<div class="card" style="gap:2px"><div class="kv"><span>Status</span><b>Open</b></div><div class="kv"><span>Review</span><b>None yet</b></div><div class="kv"><span>Checks</span><b>Passed</b></div></div>'
            '<div class="pf-note" style="margin-top:10px">%s<span>This pull request wasn’t made by an Orbyn run, so it has no Run tab.</span></div>' % svg('i-info'))
    main = (head('Bump the date library to 4.2', num='139') + '<div style="height:10px"></div>' + tabs(run_on=False, run_tab=False).replace('<span class="tab2">Summary</span>', '<span class="tab2 on">Summary</span>') + cols(summ, side))
    add('runpage-none', 'Run page: a pull request that no run made',
        'A pull request that someone else opened, or that Orbyn didn’t make, has no Run tab at all: there is no run page to show, and the tab bar is the one it already had. A quiet line on the Summary tab says why, so its absence isn’t a mystery.',
        W.full(main))

    # 11 other device
    st_ = ('<div class="cwstate" style="margin:56px auto 0;max-width:520px;display:flex;flex-direction:column;gap:8px;align-items:center;text-align:center;color:var(--t3)">'
           '<b style="font-weight:500;color:var(--t1);font-size:14px">This run is on Anh’s MacBook</b>'
           '<span style="font-size:12.5px;line-height:1.5">Orbyn made this pull request on another device. A run page is made on the device that ran the crew and stays there. Open this pull request on that device, or ask whoever ran it to save the page or copy the PR comment.</span>'
           '<div style="display:flex;gap:6px;margin-top:4px"><span class="ghost">Copy the pull request link</span></div></div>')
    add('runpage-other-device', 'Run page: the run is on another device',
        'The Run tab is there because Orbyn made this pull request, but the run’s records live on the device that ran it. This device says so, names that device, and says what can be done. It does not show a half page.',
        W.full(head() + tabs(run_on=True) + st_))

    # 12 loading
    sk = ('<div class="pf-sec"><div class="pf-sh"><span class="pf-sk" style="width:90px"></span></div><span class="pf-sk" style="width:92%"></span><span class="pf-sk" style="width:76%"></span><span class="pf-sk" style="width:84%"></span></div>')
    hdr = ('<div class="pf-hd"><div class="pf-t"><span class="pf-sk" style="width:200px;height:13px"></span><span class="pf-sk" style="width:340px;margin-top:6px"></span></div></div>')
    add('runpage-loading', 'Run page: loading the run',
        'The tab opens at once. If reading the run’s records takes longer than 400 ms the page shows the shape of what is coming, and nothing before that so a quick read doesn’t flash. Labels that are always the same stay; the proof card says it is being checked.',
        W.full(head() + tabs(run_on=True) + '<div style="padding:14px 28px 12px">' + hdr + '</div>' + cols(sk + sk + sk + sk, '<div class="pf-sec"><div class="pf-sh"><b>Signed proof</b><span class="pf-r">' + st('info', 'Checking…') + '</span></div><span class="pf-sk" style="width:88%"></span><span class="pf-sk" style="width:70%"></span></div>')))

    # 13 failed
    bf = banner('A check failed, so Crew did not pass this run. The pull request is open. The failing check is first in Checks, and what was not verified is listed.', 'pf-err', '<span class="ghost sm">Open the failing check</span>', icon='i-alert')
    add('runpage-failed', 'Run page: the run failed',
        'A run that did not pass says so first, in the header and in a banner, with the failing check at the top of Checks and the list of what was not verified. The signed proof is Planned. Saving or copying a failed run is still your choice; the page makes the result plain so nobody reads it as a pass.',
        W.full(run_main(prompt_sec() + checks_sec(failed=True) + findings_sec() + plan_sec() + route_sec() + diff_sec(),
                        proof_card(state='bad') + notverified_card(('Login returning to the page people came from: the e2e check failed.', 'The mobile app’s redirect: no check covers it.')) + local_card(), banner_html=bf, failed=True), h=1605))

    # 14 stale
    bs = banner('This pull request has new commits since this run. The proof covers a41c9e2; the pull request is now at e7d03bb. The checks below are from the earlier commit.', '',
                '<span class="ghost sm">Run the checks again</span>', icon='i-info')
    add('runpage-stale', 'Run page: the proof is stale',
        'When the pull request moves on after the run, the page keeps what the run did but marks the proof Stale and names both commits. Nothing is hidden and nothing is re-labelled as passed. “Run the checks again” starts the checks on the new commit and replaces the proof when they finish.',
        W.full(run_main(prompt_sec() + plan_sec() + checks_sec(stale=True) + findings_sec(False) + diff_sec(), proof_card(state='stale') + notverified_card(('Anything changed in e7d03bb: no check has run on it.', 'The mobile app’s redirect: no check covers it.')) + local_card(), banner_html=bs, status=st('', 'Passed on a41c9e2')), h=1315))

    # 15 narrow
    more = ('<div class="pf-sec"><div class="pf-sh"><b>More sections</b></div><div class="pf-tbl" style="grid-template-columns:minmax(0,1fr) auto">'
            '<div>Route<small>3 tasks, chosen by Crew</small></div><div>%s</div><div>Diff<small>3 files · +39 −4</small></div><div>%s</div></div></div>' % (svg('i-down'), svg('i-down')))
    nl = (prompt_sec(note='Your words, one value hidden.') + plan_sec(PLAN6[:4], more='Show all 6', total=6) + checks_sec(detail=False) + proof_card(cmd=False) + findings_sec(False) + more)
    nmain = head('Return to the page people came from', short=True) + tabs(run_on=True) + '<div style="padding:12px 16px 4px">' + run_header(sub='Claude Code lead · 3 workers · Sat 7 Nov 2026, 14:58') + '</div><div style="padding:8px 16px 24px;display:flex;flex-direction:column;gap:12px">' + nl + '</div>'
    add('runpage-narrow', 'Run page: narrow window (640 px)',
        'Below about 900 px the page is one column: the header with Save as file and Copy PR comment on their own line, then Prompt, Plan, Checks, the signed proof and Findings. Route and Diff are under “More sections”. The sidebar is behind the toggle. Nothing scrolls sideways.',
        W.narrow(nmain, h=1320, w=640))

    # 16 static page
    page = ('<div class="app pf-doc" style="width:1000px;height:auto;min-height:900px"><div class="pf-url"><span class="pf-u">file:///Users/riley/Documents/orbyn-runs/login-redirect-142.html</span></div>'
            '<div class="pf-pg"><h1>Login redirect crew %s</h1><div class="pf-meta">Return to the page people came from · pull request #142 · orbyn-engineering<br>Made by Orbyn Crew on Sat 7 Nov 2026, 14:58 · lead Claude Code · 3 workers · 2 h 14 min</div>'
            % st('ok', 'Passed') + proof_card() + plan_sec() + checks_sec(detail=False) + findings_sec(False) + notverified_card()
            + '<div class="pf-foot2">This page was generated on the device that ran the crew and saved by its owner. It is a snapshot: it does not update. The signed proof is Planned; the card above is an example of what it will show.</div></div></div>')
    add('runpage-static', 'Run page: the saved page itself',
        'What a reader opens: one static page with no Orbyn app around it. It carries the result, the proof card (Planned), the sections the owner chose, and what was not verified. It says it is a snapshot made on the device that ran the crew. '
        'It is plain content with no scripts and no account needed to read it. Only the sections chosen when it was saved are in it. (The frame id keeps its earlier name.)',
        '<div class="stage">%s</div>' % page)

    return out
