#!/usr/bin/env python3
"""Default branch recovery in the Classes panel, Engineering issue #604 (2026-11-19): one PROPOSED frame, classes-pinned-ref-blocked, drawn by Luan (luannn010, designs PR #329).
His branch edited artifacts/crew-designs.html by hand; crew.py rebuilds that file from its sources, so his markup is kept in kit/crew_pinned_ref_recovery_604.html and his
page CSS in kit/crew_pinned_ref_recovery_604.css (both exactly as he drew them, only his inline <style> moved into the .css file, selectors unchanged), and added here:
CSS appended to the page CSS, the section inserted after classes-narrow in its group.

Reviewed against the app code (read only, orbyn-engineering origin/main): crates/orbyn-core/src/crew/classes/pin.rs (decide, missing_reason, rewritten_reason,
crew_pinned_ref_view / _confirm / _reset), crates/orbyn-core/src/crew/classes/api.rs (the block is one `notes` entry), crates/orbyn-contracts/src/classes.rs
(CrewPinnedRefView), web/src/features/crew/autopilot/approvals/PathClasses.tsx (draws no `notes` and calls no pinned-ref route), EngineTiers.tsx and RemoveLane.tsx
(the "Only a person on this computer can ..." line for a remote viewer). Fixes applied on top of his markup (each asserted by count):
  1. the whole frame is Planned (the panel has no block, no refs and no action yet): "(Planned)" in the title, a Planned pill on the block, the description says so;
  2. the class cards show the engines the file allows (as classes-narrow and the code do), not "No engine": the panel's rows come from the file, only the block says every engine is blocked;
  3. each block carries the service's own sentence "Every engine is blocked until a person confirms or resets the remembered default branch.";
  4. the remote viewer's line uses the app's wording "Only a person on this computer can ...";
  5. a new excerpt for a remembered remote-tracking ref that is gone while the checkout has a local branch (the view's missing=true with a current ref): Confirm this commit and Forget it;
  6. the note says where that state is drawn and that Test a path names the same rule;
  7. the pending labels "Confirming..." and "Forgetting..." are not dimmed (they are the text that says what is happening; the inert Forget it beside Confirming... stays dimmed).
  8. the phone-width window is 1040 px tall (970 clipped the last card once the service's sentence was added);
Executed by crew.py (exec in its namespace, after fix_crew_escapes_20.py, before build()). Idempotent: skipped when classes-pinned-ref-blocked is already in SECTIONS.
"""
import re as _re_pr

if not any(_s[1] == "classes-pinned-ref-blocked" for _s in SECTIONS):
    _pr_css = open(os.path.join(HERE, "crew_pinned_ref_recovery_604.css"), encoding="utf-8").read()
    _pr_html = open(os.path.join(HERE, "crew_pinned_ref_recovery_604.html"), encoding="utf-8").read()
    _pr_m = _re_pr.fullmatch(r'<section id="([^"]+)"><h2>(.*?)</h2><p>(.*?)</p>(.*?)</section>\n?', _pr_html, _re_pr.S)
    assert _pr_m and _pr_m.group(1) == "classes-pinned-ref-blocked"
    _pr_id, _pr_t, _pr_d, _pr_s = _pr_m.groups()

    def _pr_sub(text, old, new, count):
        assert text.count(old) == count, (old[:70], text.count(old), count)
        return text.replace(old, new)

    # 1. Planned
    _pr_t = _pr_sub(_pr_t, "Path classes: default branch changed", "Path classes: default branch changed (Planned)", 1)
    _pr_d = _pr_sub(_pr_d, "Proposed for #604. The Classes panel shows the Core reason", "Planned, proposed for #604: the panel draws no block, no refs and no action today (it reads no notes and calls no pinned-ref route yet). When it does, the Classes panel shows the Core reason", 1)
    _pr_d = _pr_sub(_pr_d, "Only the local connection can confirm a displayed current commit or forget the memory.", "Only a person on this computer can confirm a displayed current commit or forget the memory.", 1)
    assert _pr_s.count('<div class="pin-block"><b>default branch changed</b>') == 7
    # only the first block (the panel itself) carries the pill; the excerpts are the same block in other states
    _pr_s = _pr_s.replace('<div class="pin-block"><b>default branch changed</b>', '<div class="pin-block"><b>default branch changed<span class="cwpv" title="Planned: the panel does not draw the default-branch block yet">Planned</span></b>', 1)
    # 2. the cards show what the file allows
    _pr_s = _pr_sub(_pr_s, "<b>auth-paths</b><span class=\"t12gl\"><span>**/auth/**</span><span>**/keys/**</span></span><span>Allowed: No engine</span>", "<b>auth-paths</b><span class=\"t12gl\"><span>**/auth/**</span><span>**/keys/**</span></span><span>Allowed: claude</span>", 1)
    _pr_s = _pr_sub(_pr_s, "<b>billing</b><span class=\"t12gl\"><span>**/billing/**</span></span><span>Allowed: No engine</span>", "<b>billing</b><span class=\"t12gl\"><span>**/billing/**</span></span><span>Allowed: codex</span>", 1)
    _pr_s = _pr_sub(_pr_s, "<b>docs</b><span class=\"t12gl\"><span>docs/**</span><span>*.md</span></span><span>Allowed: No engine</span>", "<b>docs</b><span class=\"t12gl\"><span>docs/**</span><span>*.md</span></span><span>Allowed: claude, codex, opencode</span>", 1)
    _pr_s = _pr_sub(_pr_s, "<span>Any path not matched above</span><span>Allowed: No engine</span>", "<span>Any path not matched above</span><span>Allowed: Any signed-in engine</span>", 1)
    # 3. the service's own sentence under each reason
    _pr_every = '<p class="pin-every">Every engine is blocked until a person confirms or resets the remembered default branch.</p>'
    _pr_s, _pr_n = _re_pr.subn(r'(<div class="pin-block"><b>default branch changed(?:<span class="cwpv"[^>]*>Planned</span>)?</b><p>[^<]*</p>)', lambda m: m.group(1) + _pr_every, _pr_s)
    assert _pr_n == 7, _pr_n
    # 4. a remote viewer
    _pr_s = _pr_sub(_pr_s, "Change the remembered default branch on the local connection.", "Only a person on this computer can confirm or forget the remembered default branch.", 1)
    # 5. missing, with a local branch to confirm
    _pr_first = '<div><p class="pin-caption">Default branch missing · No current candidate</p>'
    assert _pr_s.count(_pr_first) == 1
    _pr_cand = (
        '<div><p class="pin-caption">Default branch missing · Local branch candidate</p><div class="app"><div class="pin-block"><b>default branch changed</b>'
        '<p>Orbyn remembered the default branch origin/main at aaaaaaaaaaaa. It is gone now, so this task may not read HEAD alone: fetch it again, or ask a person to reset the remembered default branch.</p>'
        + _pr_every +
        '<dl class="pin-facts"><dt>Remembered ref</dt><dd><code>origin/main</code></dd><dt>Remembered commit</dt><dd><code>aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa</code></dd>'
        '<dt>Current ref</dt><dd><code>main</code></dd><dt>Current commit</dt><dd><code>cccccccccccccccccccccccccccccccccccccccc</code></dd></dl>'
        '<div class="pin-actions"><button type="button" class="btn">Confirm this commit</button><button type="button" class="ghost">Forget it</button></div>'
        '<p class="pin-helper">The next start reads the default branch the checkout has then.</p></div></div></div>\n')
    _pr_at = _pr_s.index(_pr_first)
    _pr_end = _pr_s.index('</div></div></div>\n', _pr_at) + len('</div></div></div>\n')
    _pr_s = _pr_s[:_pr_end] + _pr_cand + _pr_s[_pr_end:]
    # 6. the note
    _pr_s = _pr_sub(_pr_s, "If a remote-tracking branch disappeared but the checkout has a current local candidate, show that candidate and both local actions.", "A remote-tracking branch that disappeared while the checkout has a local branch is drawn in the second excerpt: it shows that candidate and both local actions, because the view still offers a commit to confirm. With no ref at all only Forget it is offered. Test a path names the same rule in its route card; that card is not drawn here.", 1)

    # 7. the pending label stays readable
    _pr_s = _pr_sub(_pr_s, '<button type="button" class="ghost" disabled>Forgetting…</button>', '<button type="button" class="ghost" disabled aria-busy="true" style="opacity:1">Forgetting…</button>', 1)

    _pr_s = _pr_sub(_pr_s, '<button type="button" class="btn" disabled>Confirming…</button>', '<button type="button" class="btn" disabled aria-busy="true" style="opacity:1">Confirming…</button>', 1)

    CSS = CSS + _pr_css + "\n#classes-pinned-ref-blocked .pin-every{margin:4px 0 8px;color:var(--t2)}\n@media(max-width:460px){#classes-pinned-ref-blocked .pin-primary{height:1040px!important}}\n"
    _pr_at = [_s[1] for _s in SECTIONS].index("classes-narrow")
    SECTIONS.insert(_pr_at + 1, (SECTIONS[_pr_at][0], _pr_id, _pr_t, _pr_d, _pr_s))
