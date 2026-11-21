#!/usr/bin/env python3
"""Rule notes in the Classes panel, Engineering issue #457 (2026-11-21): three PROPOSED frames, classes-rule-notes, classes-rule-notes-narrow and classes-rule-notes-truncated,
drawn by Luan (luannn010, designs PR #351). His branch edited artifacts/crew-designs.html by hand; crew.py rebuilds that file from its sources, so his markup is kept in
kit/crew_rule_notes_457.html exactly as he drew it (it had no page CSS: every style was inline) and these additions are made here: CSS in kit/crew_rule_notes_457.css (for the
excerpts only), the three sections inserted after classes-narrow in its group.

Reviewed against the app code (read only): orbyn-engineering#837 (branch fix/autopilot-host-diagnostics, open; main has no Rule notes): crates/orbyn-core/src/crew/autopilot/hosts.rs
(allowed_host_notes), classes/file.rs (parse: notes about unread keys, sorted, then the host notes), web/.../approvals/PathClasses.tsx (RuleNotes, the filter, the order in Loaded),
autopilot.css (.ap-rule-notes). Fixes applied on top of his markup (each asserted by count):
  1. the frames are Planned (main's panel draws no Rule notes; #837 builds them): "(Planned)" in each title, a Planned pill on each Rule notes heading, the descriptions say so;
  2. the description of the cap said "the future host diagnostic helper has its own cap": the helper exists in #837 (16 plus its own summary, which counts as a note); the panel shows the first 16
     notes it receives, in the service's order, and its own sentence; said so, with where the list sits (after the default-branch block and the problems banner, before the table);
  3. three states the code has and he did not draw, as excerpts: Check again while the view is read (disabled, the notes stay: disabled={read.refreshing}), a note about an unread key
     (the service quotes the key name, cut at 80 characters) before a host note, and an allowed_hosts value of the wrong type (the whole list is refused: no configured hosts are allowed);
  4. the banner's line height and word wrapping follow .ap-rule-notes (1.45; overflow-wrap:anywhere on the whole body, not only the list).
Executed by crew.py (exec in its namespace, after fix_crew_pinned_ref_recovery.py, before build()). Idempotent: skipped when classes-rule-notes is already in SECTIONS.
"""
import re as _re_rn

if not any(_s[1] == "classes-rule-notes" for _s in SECTIONS):
    _rn_css = open(os.path.join(HERE, "crew_rule_notes_457.css"), encoding="utf-8").read()
    _rn_html = open(os.path.join(HERE, "crew_rule_notes_457.html"), encoding="utf-8").read()
    _rn_new = [list(_m.groups()) for _m in _re_rn.finditer(r'<section id="([^"]+)"><h2>(.*?)</h2><p>(.*?)</p>(.*?)</section>\n', _rn_html, _re_rn.S)]
    assert [_x[0] for _x in _rn_new] == ["classes-rule-notes", "classes-rule-notes-narrow", "classes-rule-notes-truncated"], [_x[0] for _x in _rn_new]

    def _rn_sub(text, old, new, count):
        assert text.count(old) == count, (old[:70], text.count(old), count)
        return text.replace(old, new)

    _rn_pill = '<span class="cwpv" title="Planned: the Classes panel draws no Rule notes yet">Planned</span>'
    _rn_head = '<b style="font-weight:500">Rule notes</b>'
    _rn_cap_old = "The future host diagnostic helper has its own separate cap; no combined total is claimed."
    _rn_cap_new = ("The service caps its own host notes at 16 and adds one omission note of its own; the panel counts every note it receives, shows the first 16 in the service’s order "
                   "(notes about keys this version does not read first, then host notes) and then its own sentence, so no combined total is claimed. "
                   "The working-copy note and the default-branch note are not in this list. The list sits below those two and below the class problems banner, above the class table.")
    _rn_extra = (" Four excerpts below draw states beyond the examples: Check again while the view is read (the button is disabled and the notes stay), a note about a key this version does not read "
                 "(it quotes the key name, cut at 80 characters, never a host value) and an allowed_hosts value of the wrong type (the whole list is refused, so no configured hosts are allowed).")
    _rn_wide_open = '<aside class="t12ban" aria-label="Rule notes" style="background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line);align-items:flex-start"><div style="min-width:0;flex:1"><b style="font-weight:500">Rule notes</b>'
    _rn_narrow_open = '<aside class="t12ban" aria-label="Rule notes" style="background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line);align-items:flex-start;flex-direction:column"><div style="min-width:0;flex:1"><b style="font-weight:500">Rule notes</b>'
    _rn_wide_new = '<aside class="t12ban" aria-label="Rule notes" style="background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line);align-items:flex-start;line-height:1.45"><div style="min-width:0;flex:1;overflow-wrap:anywhere"><b style="font-weight:500">Rule notes</b>' + _rn_pill
    _rn_narrow_new = '<aside class="t12ban" aria-label="Rule notes" style="background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line);align-items:flex-start;flex-direction:column;line-height:1.45"><div style="min-width:0;flex:1;overflow-wrap:anywhere"><b style="font-weight:500">Rule notes</b>' + _rn_pill

    def _rn_banner(notes, disabled=False):
        _lis = "".join("<li>" + _n + "</li>" for _n in notes)
        return (_rn_wide_new + '<p style="margin:4px 0 8px">These notes do not block engines. Existing path-class and host rules still apply.</p><ul style="margin:0;padding-left:18px">' + _lis + '</ul>'
                '<p style="margin:8px 0 0">Edit .orbyn/crew.json in your editor and commit the change, then Check again.</p></div><span class="acts"><button type="button" class="ghost"'
                + (' disabled' if disabled else '') + '>Check again</button></span></aside>')

    _rn_inv = "allowed_hosts[2] is not a valid host entry and is ignored."
    _rn_ex = [
        ("Check again while the view is read · the notes stay", _rn_banner(["allowed_hosts[1] is not a valid host entry and is ignored.", "allowed_hosts[2] uses a wildcard with a one-label base. It remains allowed for the base host and all descendants. No public-suffix check is performed."], True)),
        ("A key this version does not read · listed first", _rn_banner(["`allowed_host` is not read by this version and is ignored", _rn_inv])),
        ("allowed_hosts is not a list", _rn_banner(["allowed_hosts must be an array of strings; no configured hosts are allowed."])),
        ("An entry is not text", _rn_banner(["allowed_hosts[1] must be a string; no configured hosts are allowed."])),
    ]
    _rn_variants = '<div class="rn-variants" aria-label="State excerpts">' + "".join('<div><p class="rn-caption">' + _c + '</p><div class="app">' + _b + '</div></div>' for _c, _b in _rn_ex) + '</div>\n'

    for _x in _rn_new:
        _id = _x[0]
        _x[1] = _rn_sub(_x[1], "(Proposed)", "(Planned)", 1)
        if _id == "classes-rule-notes-narrow":
            _x[2] = _rn_sub(_x[2], "Pending owner approval. The same", "Planned, drawn for #457 and built in orbyn-engineering#837 (open). The same", 1)
            _x[3] = _rn_sub(_x[3], _rn_narrow_open, _rn_narrow_new, 1)
        else:
            _x[2] = _rn_sub(_x[2], "Pending owner approval for #457. Rule notes are", "Planned, drawn for #457 and built in orbyn-engineering#837 (open): the Classes panel draws no Rule notes today. Rule notes are", 1)
            _x[2] = _rn_sub(_x[2], _rn_cap_old, _rn_cap_new, 1)
            _x[3] = _rn_sub(_x[3], _rn_wide_open, _rn_wide_new, 1)
        assert _x[3].count(_rn_pill) == 1 and _x[3].count("<aside") == 1
    _rn_first = _rn_new[0]
    assert _rn_first[2].endswith("Sample diagnostics are synthetic.") and _rn_first[3].endswith("</main></div></div></div>")
    _rn_first[2] += _rn_extra
    _rn_first[3] += "\n" + _rn_variants

    CSS = CSS + _rn_css
    _rn_at = [_s[1] for _s in SECTIONS].index("classes-narrow")
    for _k, (_id, _t, _d, _st) in enumerate(_rn_new):
        SECTIONS.insert(_rn_at + 1 + _k, (SECTIONS[_rn_at][0], _id, _t, _d, _st))
