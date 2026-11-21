#!/usr/bin/env python3
"""Rule notes frames are built: orbyn-engineering#837 (nonblocking host rule diagnostics, Rule notes in the Classes panel) is merged (bbe96547). classes-rule-notes,
classes-rule-notes-narrow and classes-rule-notes-truncated go from Planned to built: " (Planned)" leaves the titles, the Planned pills leave the Rule notes headings
(the heading in each frame and in the four excerpts), the descriptions say Built in orbyn-engineering#837 instead of "built in #837 (open)" / "draws no Rule notes today".
Compared with the merged code first (read only, origin/main bbe96547: PathClasses.tsx RuleNotes and its place in Loaded, autopilot.css .ap-rule-notes, hosts.rs allowed_host_notes,
classes/file.rs parse): no string or layout difference, see audit/pass-30-rule-notes-notes.md.
Executed by crew.py (exec in its namespace, after fix_crew_rule_notes.py, before build()). Idempotent: skipped when no title still says (Planned); every replacement is asserted by
count. Only the three sections change.
"""
_rb_ids = ["classes-rule-notes", "classes-rule-notes-narrow", "classes-rule-notes-truncated"]
_rb_pill = '<span class="cwpv" title="Planned: the Classes panel draws no Rule notes yet">Planned</span>'
_rb_at = {_s[1]: _k for _k, _s in enumerate(SECTIONS) if _s[1] in _rb_ids}
assert sorted(_rb_at) == sorted(_rb_ids), _rb_at

if any("(Planned)" in SECTIONS[_rb_at[_i]][2] for _i in _rb_ids):
    def _rb_sub(text, old, new, count):
        assert text.count(old) == count, (old[:70], text.count(old), count)
        return text.replace(old, new)

    _rb_pills = {"classes-rule-notes": 5, "classes-rule-notes-narrow": 1, "classes-rule-notes-truncated": 1}
    for _i in _rb_ids:
        _g, _id, _t, _d, _b = SECTIONS[_rb_at[_i]]
        _t = _rb_sub(_t, " (Planned)", "", 1)
        if _i == "classes-rule-notes-narrow":
            _d = _rb_sub(_d, "Planned, drawn for #457 and built in orbyn-engineering#837 (open). The same", "Built in orbyn-engineering#837 (drawn for #457). The same", 1)
        else:
            _d = _rb_sub(_d, "Planned, drawn for #457 and built in orbyn-engineering#837 (open): the Classes panel draws no Rule notes today. Rule notes are",
                         "Built in orbyn-engineering#837 (drawn for #457). Rule notes are", 1)
        _b = _rb_sub(_b, _rb_pill, "", _rb_pills[_i])
        assert "Planned" not in _t + _d + _b and "(open)" not in _d
        SECTIONS[_rb_at[_i]] = (_g, _id, _t, _d, _b)
