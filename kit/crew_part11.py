# Copy rule: workers run as you (Products Research, Preview).
# Crew workers run as the same OS user as Orbyn, so Preview only promises that the answer key is kept out of the worker's tools.
# - say "not given to the worker" / "kept from the worker's tools"; never "can't see", "isolated", "sandboxed", "can't cheat", "tamper-proof"
# - where a trust or isolation message is shown, keep the Preview label and add ONE plain line.
RUNAS = "Workers run as you, with your machine’s permissions."
COPY_RULE_CHANGED = []


def _rewrite_all(pairs):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        nd, ns = d, s
        for a, b in pairs:
            nd = nd.replace(a, b)
            ns = ns.replace(a, b)
        if (nd, ns) != (d, s):
            SECTIONS[i] = (g, i_, t, nd, ns)
            COPY_RULE_CHANGED.append(i_)


_rewrite_all([
    ("Only Orbyn’s code writes this; a worker can’t.", "Only Orbyn’s code writes this; the worker’s tools are not given a way to write it."),
    ("What it was never given", "What it was not given"),
    ("Write access: it reads and reports, never edits, posts or merges", "Write access: it is given no write tools; it reads and reports"),
    ("and what it never was given (the author’s transcript or verdict, any write access)", "and what it was not given (the author’s transcript or verdict, any write tools)"),
    ("(and that it was never given the author’s transcript)", "(and that it was not given the author’s transcript)"),
    ("never the author’s transcript", "not the author’s transcript"),
    ("Read only in this mode: it can’t edit files", "Read only in this mode: it is not given edit tools"),
    ("so an instruction hidden in a page or a file can’t lift them", "so an instruction hidden in a page or a file does not change them"),
])


def _before_last(s, marker, text):
    k = s.rfind(marker)
    return s if k < 0 else s[:k] + text + s[k:]


_LINE_IN = f'<p style="margin:2px 0 0;font-size:11.5px;color:var(--t3)">{RUNAS}</p>'
for _id in ("crew-budget-start", "crew-budget-none-dialog", "crew-budget-from-settings", "crew-start-independent", "crew-start-redaction-off",
            "crew-start-prefilled", "crew-start-profile-invalid", "crew-budget-set-table"):
    try:
        patch(_id, lambda s: _before_last(s, '<div class="ra">', _LINE_IN), lambda d: d + " Workers run as you, with your machine’s permissions (stated once in the dialog).")
        COPY_RULE_CHANGED.append(_id)
    except SystemExit:
        pass

_LINE_CAP = f'<div class="cwrunas" style="margin:8px 0 0 24px;font-size:12px;opacity:.7">{RUNAS}</div>'
for _id in ("route-card", "proof-pr", "proof-verify", "lane-anatomy", "report-proof", "crew-decisions"):
    try:
        patch(_id, lambda s: s + _LINE_CAP, lambda d: d + " The Preview label stays. In Preview the worker runs as you, with your machine’s permissions; only the answer key is kept out of the worker’s tools.")
        COPY_RULE_CHANGED.append(_id)
    except SystemExit:
        pass
