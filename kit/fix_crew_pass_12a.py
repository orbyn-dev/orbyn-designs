"""Crew by-eye pass 12c (2026-11-18): Crew batch 4, the next 40 unseen frames of audit/rank-crew-10.json, opened in Light, Dark and Dim.
Executed by crew.py (exec in its namespace, after fix_crew_pass_11f.py, before build()); reuses _cs_sub (fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the page
from its sources and every edit asserts the text it replaces and how many copies of it there are, so a second run writes the same bytes.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering:
  web/src (no Start a crew dialog and no join-token dialog: grep of web/src/features and crates for "Start crew", "join token", "ORBYN_JOIN" finds only docs and the protocol spec)
  docs/crew.md ("After the beta: 4c remainder: signed attestation, orbyn verify, L0 join and A2A"; "Start a crew dialog: Profile, Budget and Autopilot mode (Full by default) in one dialog" is a design decision, not built)

S  the eight Start a crew dialog frames (crew-budget-start, crew-budget-from-settings, crew-budget-none-dialog, crew-budget-set-table, crew-start-independent,
   crew-start-prefilled, crew-start-profile-invalid, crew-start-redaction-off): the dialog (profile, Autopilot mode, per-engine budget) is not in the app, where the lead starts a
   crew with the crew_start tool; only the Preview pill was on its title. A Planned pill after it and a sentence in the description.
W  lease-expired: the description said the banner offers one action to renew; it has two buttons, Renew for 15 min and Release it.
X  lease-granted, lease-expired: in the lease banner the Planned pill sat about 5 px above the buttons beside it; centred.
T  the six join-token dialog frames (join-command, join-command-other, join-expired, join-revoke, join-used, join-waiting): L0 join is After the beta and Add member behind it is
   Planned, but the dialogs themselves had no mark (only the Level row of join-waiting). An After the beta pill after each dialog title and a sentence.
"""
_P12A = {}


def _p12a(item, *ids):
    lst = _P12A.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- S. the Start a crew dialog is Planned
_SD_TITLE = "Planned: the app has no Start a crew dialog yet; the lead starts a crew with the crew_start tool, so the profile, the Autopilot mode and the per-engine budget are chosen another way"
_SD_PILL = '<span class="cwpv" title="%s">Planned</span>' % _SD_TITLE
_SD_SENT = (" The dialog is Planned: the app has no Start a crew dialog yet (the lead starts a crew with the crew_start tool), so its profile, Autopilot mode and per-engine budget are a target.")
for _i, _t in (("crew-budget-start", "Start a crew"), ("crew-budget-from-settings", "Start a crew"), ("crew-budget-none-dialog", "Start a crew"),
               ("crew-budget-set-table", "Start a crew"), ("crew-start-independent", "Start a crew"), ("crew-start-prefilled", "Start a crew with this brief"),
               ("crew-start-profile-invalid", "Start a crew"), ("crew-start-redaction-off", "Start a crew")):
    _cs_sub(_i, "<h4>%s<span class=\"cwpv\">Preview</span></h4>" % _t, "<h4>%s<span class=\"cwpv\">Preview</span>%s</h4>" % (_t, _SD_PILL))
    _p12a("S", _i)
_cs_sub("crew-budget-start", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _SD_SENT, where="d")
_cs_sub("crew-budget-from-settings", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _SD_SENT, where="d")
_cs_sub("crew-budget-none-dialog", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _SD_SENT, where="d")
_cs_sub("crew-budget-set-table", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _SD_SENT, where="d")
_cs_sub("crew-start-independent", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _SD_SENT, where="d")
_cs_sub("crew-start-prefilled", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _SD_SENT, where="d")
_cs_sub("crew-start-profile-invalid", "so the tree carries a Planned pill.", "so the tree carries a Planned pill." + _SD_SENT, where="d")
_cs_sub("crew-start-redaction-off", "in Settings › Secrets the switch is saved and hiding what agents read is “Not applied yet”.",
        "in Settings › Secrets the switch is saved and hiding what agents read is “Not applied yet”." + _SD_SENT, where="d")

# ---- T. the join-token dialogs are After the beta
_JD_TITLE = "After the beta: joining a member by token (L0 join) is not built; Add member behind it is Planned"
_JD_PILL = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="%s">After the beta</span>' % _JD_TITLE
_JD_SENT = " The dialog is After the beta: L0 join is not built, so the token, the command and what happens when a harness uses it are a target."
for _i, _t in (("join-command", "Copy this command into the harness"), ("join-command-other", "Copy this into the harness’s MCP settings"),
               ("join-expired", "This join token expired"), ("join-revoke", "Revoke “Aider in my terminal”?"),
               ("join-used", "This join token was already used"), ("join-waiting", "Waiting for “Aider in my terminal”")):
    _cs_sub(_i, "<h4>%s</h4>" % _t, "<h4>%s%s</h4>" % (_t, _JD_PILL))
    _cs_sub(_i, "Add member is Planned: the app’s Crew header has no such button yet.",
            "Add member is Planned: the app’s Crew header has no such button yet." + _JD_SENT, where="d")
    _p12a("T", _i)

# ---- W. lease-expired: the description said one action, the banner has two
_cs_sub("lease-expired", "The banner says what will happen and offers one action to renew; it is amber because it needs a decision.",
        "The banner says what will happen and offers two actions, Renew for 15 min and Release it; it is amber because it needs a decision.", where="d")
_p12a("W", "lease-expired")

# ---- X. lease-granted, lease-expired: the Planned pill sat 5 px above the buttons in the banner; centred with them
for _i in ("lease-granted", "lease-expired"):
    _cs_sub(_i, '<span class="cwpv" style="height:16px;margin-left:0" title="Planned: the app draws a node’s lease as one line on the Map">Planned</span>',
            '<span class="cwpv" style="height:16px;margin-left:0;align-self:center" title="Planned: the app draws a node’s lease as one line on the Map">Planned</span>')
    _p12a("X", _i)

print("pass 12c:", {k: len(v) for k, v in _P12A.items()}, "frames:", sum(len(v) for v in _P12A.values()))
