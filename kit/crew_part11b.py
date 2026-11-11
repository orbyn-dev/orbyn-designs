# Slice 2B follow-ups (Products Research answers, Crew frames). Executed by crew.py after crew_part11.py, before crew_part12.py.
# 1. “Workers run as you, with your machine’s permissions.” is real UI text INSIDE the app card on route-card, proof-pr, proof-verify,
#    lane-anatomy and report-proof (it was a caption under the frame; a caption doesn’t ship). crew-decisions is a design-notes page: it keeps a note.
# 2. Reviewer lane wording: “Reviews in a read-only checkout and is given no write tools.”
# 3. Autopilot “Always denied” panel: “Checked by Orbyn’s code before any model sees the request.”; the credential-reads row is Planned and design-time.
# 4. autopilot-off: the “Off: agents will ask you” box is neutral (amber means Needs you only; this is a mode description).
import re as _re

FU = []   # ids changed by this section

RUNAS_UI = (f'<p class="t11n" style="margin:2px 0 0;display:flex;gap:6px;align-items:flex-start;color:var(--t3);font-size:12px;line-height:1.45">'
            f'{ic("info")}<span>{RUNAS}</span></p>')


def _drop_cap(s):
    return _re.sub(r'<div class="cwrunas"[^>]*>.*?</div>', "", s, flags=_re.S)


def _ins_before(s, marker, text, last=True):
    k = s.rfind(marker) if last else s.find(marker)
    if k < 0:
        raise SystemExit("crew_part11b: marker not found: " + marker[:60])
    return s[:k] + text + s[k:]


def _ins_after(s, marker, text):
    k = s.find(marker)
    if k < 0:
        raise SystemExit("crew_part11b: marker not found: " + marker[:60])
    k += len(marker)
    return s[:k] + text + s[k:]


NOTE_DESC = " Workers run as you, with your machine’s permissions: it is a line inside the app card, next to the Preview label (the product shows it there, not outside the frame)."


def _fix_desc(d):
    return d.replace(" The Preview label stays. In Preview the worker runs as you, with your machine’s permissions; only the answer key is kept out of the worker’s tools.", NOTE_DESC)


# route-card: after the action row, inside the page
patch("route-card", lambda s: _ins_before(_drop_cap(s), '</div></main></div></div></div>', f'<div style="padding:0 20px 14px">{RUNAS_UI}</div>'), _fix_desc)
# proof-pr: inside the Proof from Crew card, under its disclaimer
patch("proof-pr", lambda s: _ins_after(_drop_cap(s), 'it says what it did not cover.</span>', RUNAS_UI), _fix_desc)
# proof-verify: in the dialog, before its buttons
patch("proof-verify", lambda s: _ins_before(_drop_cap(s), '<div class="ra"><span class="ghost">Copy the command</span>', RUNAS_UI), _fix_desc)
# lane-anatomy: in the drawer, after its closing explanation
patch("lane-anatomy", lambda s: _ins_after(_drop_cap(s), 'The dropped one was ruled out by the Finding check.</p>', RUNAS_UI), _fix_desc)
# report-proof: in the drawer, before its actions
patch("report-proof", lambda s: _ins_before(_drop_cap(s), '<div class="da"><span class="btn">', '<div style="padding:0 16px 10px">' + RUNAS_UI + '</div>'), _fix_desc)
# report-proof: the drawer gains one line, so the window is 28px taller and nothing in the drawer is clipped
patch("report-proof", lambda s: s.replace('<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:870px">', 1).replace('<span class="ghost" style="height:26px;font-size:12px;width:max-content">Open the full log', '<span class="ghost" style="height:26px;font-size:12px;width:max-content;flex:none">Open the full log', 1), None)
FU += ["crew-decisions", "route-card", "proof-pr", "proof-verify", "lane-anatomy", "report-proof"]

# crew-decisions: a design-notes page, so the line stays a note there (no change to its markup), described as a note
# the note goes inside the page’s card (Honesty rules), not under the frame
patch("crew-decisions", lambda s: _ins_after(_drop_cap(s), 'and blue appears while work runs.</li>', '<li>Workers run as you, with your machine’s permissions.</li>'), lambda d: d)

# 2. reviewer lane wording
LANE_LINE = "Reviews in a read-only checkout and is given no write tools."
_pairs = [
    ("Write access: it is given no write tools; it reads and reports", LANE_LINE),
    ("with a read-only checkout, and nothing it does appears in the author’s thread", "it reviews in a read-only checkout and is given no write tools, and nothing it does appears in the author’s thread"),
    ("A lane is its own run on a read-only checkout, and it gets the diff", "A lane is its own run: it reviews in a read-only checkout and is given no write tools, and it gets the diff"),
    ("Each review lane is its own run on a read-only checkout, given the diff", "Each review lane is its own run that reviews in a read-only checkout and is given no write tools, given the diff"),
    ("as its own run on a read-only checkout", "as its own run that reviews in a read-only checkout and is given no write tools"),
    ("It runs on a read-only checkout and is given the diff", "It reviews in a read-only checkout, is given no write tools, and is given the diff"),
]
for _i, (g, i_, t, d, s) in enumerate(SECTIONS):
    nd, ns = d, s
    for a, b in _pairs:
        nd, ns = nd.replace(a, b), ns.replace(a, b)
    if (nd, ns) != (d, s):
        SECTIONS[_i] = (g, i_, t, nd, ns)
        FU.append(i_)

# lane-security: the reviewer wording as a line under the author/security pair
_SEC = 'the Security review never ran inside Claude Code.'
for _i, (g, i_, t, d, s) in enumerate(SECTIONS):
    if i_ == "lane-security" and _SEC in s and 'is given no write tools.' not in s:
        SECTIONS[_i] = (g, i_, t, d, s.replace(_SEC, _SEC + ' Reviews in a read-only checkout and is given no write tools.', 1))
        FU.append(i_)

# 3. Autopilot “Always denied” panel
_CBC_OLD = "These limits are checked by code, not by a model, so an instruction hidden in a page or a file does not change them."
_CBC_NEW = "Checked by Orbyn’s code before any model sees the request, so an instruction hidden in a page or a file does not change them."
_CRED_OLD = f'<li style="display:flex;gap:8px;align-items:flex-start">{ic("lock")}<span>Reading or sending secrets and credentials</span></li>'
_CRED_NEW = (f'<li style="display:flex;gap:8px;align-items:flex-start">{ic("lock")}<span>Reading or sending secrets and credentials <span class="st planned">Planned</span>'
             '<span style="display:block;color:var(--t3);font-size:12px;margin-top:2px">Design-time: the product doesn’t show this row until it is enforced.</span></span></li>')
for _i, (g, i_, t, d, s) in enumerate(SECTIONS):
    if _CBC_OLD in s or _CRED_OLD in s or "10 actions" in s:
        ns = s.replace(_CBC_OLD, _CBC_NEW).replace(_CRED_OLD, _CRED_NEW).replace("10 actions</span>", "9 actions · 1 Planned</span>")
        nd = d
        if i_ in ("autopilot-hard-denied",):
            nd = d + " Reading or sending secrets and credentials is not enforced yet, so its row is marked Planned and is design-time only: the product doesn’t show it until it is enforced."
        SECTIONS[_i] = (g, i_, t, nd, ns)
        FU.append(i_)

# 4. autopilot-off: a mode description, so neutral
patch("autopilot-off", lambda s: s.replace('<div class="fbx amber"><h6>Off: agents will ask you</h6>', '<div class="fbx"><h6>Off: agents will ask you</h6>'),
      lambda d: d + " The “agents will ask you” box is neutral: it describes the mode. Amber is for items that need you.")
FU.append("autopilot-off")
FU = sorted(set(FU))
