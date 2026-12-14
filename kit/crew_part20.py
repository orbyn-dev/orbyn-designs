"""Orbyn Crew part 20: approving once needs the desktop app (2026-11-13).

Executed by crew.py (exec in its namespace) AFTER crew_part19.py and before build(), so it works on the final, patched SECTIONS. Idempotent: crew.py rewrites the page, and every edit asserts
that the text it replaces is there. No new CSS (the published page head is kept): everything uses classes that are already in it, plus inline styles for the OS dialog.

Decided by Products Research (relayed by Engineering 2): Approve once on a held command no longer asks for the account password. It needs the Orbyn desktop app: pressing it opens a NATIVE
dialog drawn by the operating system (not the web view) and only after "Approve once" there does the approval go through (one time, for that command and thread).
  approval-confirm          the held card with the native dialog over it (macOS look): title, the exact command, Worker, Task, one sentence, two buttons, Cancel the default.
  approval-browser          NEW: the held card in a plain browser tab: Approve once is not offered; "Approving once needs the Orbyn desktop app."; Deny and Dismiss still work.
  approval-refused-presence NEW: after the click the approval is refused: "Orbyn couldn’t confirm it was you. Try again from the desktop app." The card stays held.
  approval-decided          now shows "Approved by you at 15:20." (the Denied variant is described); approval-expired is unchanged.
  RETIRED: approval-confirm-wrong, approval-confirm-network, approval-confirm-noaccount (they belonged to the password flow).
Also (guard facts confirmed by Engineering 2 for v1):
  - guard-settings no longer says a repo can add destructive patterns: the detection is built in and a file in the repo can’t add, remove or loosen it; only this device’s prod_targets and
    safe_targets lists change what counts as production-linked.
  - kubectl delete, terraform destroy and helm uninstall are ALWAYS DENIED, never held for approval: they are removed from the guard’s examples and added to the always-denied list
    (autopilot-setting, autopilot-on, autopilot-off, autopilot-hard-denied; the collapsed list in autopilot-per-crew says 10 actions).
Wording rules: no "secure", "tamper-proof" or OS-level presence claim anywhere; the dialog has no time limit; Workers run as you, with your machine’s permissions.
"""
import re

_G20 = "18. Approvals"


def _p20_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("crew_part20: no section " + id_)


def _p20_sub(id_, old, new, where="s", count=1):
    i = _p20_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert old in txt, ("crew_part20", id_, where, old[:110])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


# ---------------------------------------------------------------- retire the password flow
_RETIRED20 = ("approval-confirm-wrong", "approval-confirm-network", "approval-confirm-noaccount")
for _r in _RETIRED20:
    del SECTIONS[_p20_idx(_r)]

# ---------------------------------------------------------------- 1. the native dialog
_SYS20 = "-apple-system,BlinkMacSystemFont,'SF Pro Text','Segoe UI',system-ui,sans-serif"
_MONO20 = "ui-monospace,'SF Mono',Menlo,Consolas,monospace"
_ICON20 = ('<svg viewBox="0 0 56 56" width="56" height="56" aria-hidden="true"><rect width="56" height="56" rx="13" fill="#161616"/>'
           '<rect x=".5" y=".5" width="55" height="55" rx="12.5" fill="none" stroke="rgba(255,255,255,.22)"/><circle cx="28" cy="28" r="11.5" fill="none" stroke="#fff" stroke-width="4.5"/></svg>')
_BTN20 = ("display:inline-flex;align-items:center;justify-content:center;height:26px;padding:0 16px;border-radius:6px;font-size:13px;line-height:1;"
          "white-space:nowrap;box-sizing:border-box")


def _native20():
    box = (f'<div role="alertdialog" aria-label="Approve this command once?" style="width:460px;box-sizing:border-box;padding:22px 22px 18px;border-radius:14px;'
           f'background:var(--main);color:var(--t1);box-shadow:0 24px 70px rgba(0,0,0,.38),0 0 0 .5px rgba(127,127,127,.5);font-family:{_SYS20};'
           f'display:grid;grid-template-columns:56px minmax(0,1fr);gap:0 16px">'
           f'<div>{_ICON20}</div><div style="min-width:0">'
           '<div style="font-size:13px;font-weight:700;line-height:1.3">Approve this command once?</div>'
           f'<div style="font-family:{_MONO20};font-size:11.5px;line-height:1.5;padding:8px 10px;margin-top:10px;border-radius:7px;background:rgba(127,127,127,.16);color:var(--t1);overflow-wrap:break-word">{_CMD18}</div>'
           '<div style="margin-top:10px;font-size:12px;line-height:1.5;color:var(--t2)">Worker: Codex · GPT-5.5<br>Task: Delete test orders in prod-db-1</div>'
           '<div style="margin-top:10px;font-size:12px;line-height:1.5;color:var(--t1)">This approves this one command. It cannot be reused.</div>'
           f'<div style="display:flex;justify-content:flex-end;gap:10px;margin-top:18px"><span style="{_BTN20};background:rgba(127,127,127,.22);color:var(--t1)">Approve once</span>'
           f'<span style="{_BTN20};background:#0b63ce;color:#fff;font-weight:500">Cancel</span></div></div></div>')
    # centred on the area left of the 420 px drawer, so the card (and its three buttons) stays readable behind the scrim
    return f'<div class="cwov"><div style="margin-right:420px">{box}</div></div>'


_i = _p20_idx("approval-confirm")
SECTIONS[_i] = (_G20, "approval-confirm", "Approve once: the system dialog",
                "A command the guard holds for you appears as a card with the status “Held for you” (amber, because it waits for you). The card’s three buttons sit in its footer, left to right: Approve once (the primary button), Deny and Dismiss. "
                "Deny says no to the worker; Dismiss closes the request and nothing runs; neither has a confirmation step. Approve once runs the command on your machine, so in the Orbyn desktop app it opens a dialog drawn by the operating system, not by Orbyn’s screens: "
                "the OS draws it, Windows and Linux look different, and its text and its two buttons are the part Orbyn writes. It reads “Approve this command once?”, shows the exact command in a monospace box, the worker and the task, and says "
                "“This approves this one command. It cannot be reused.” The buttons are Approve once and Cancel, and Cancel is the default button, so Return and Esc close the dialog and nothing runs. The approval goes through when Approve once is pressed there. "
                "The dialog says nothing about time. Held requests are kept in memory, and the card says they are cleared if Orbyn restarts. Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
                _frame18(_CARD_HELD, _native20()))

# ---------------------------------------------------------------- 2. a plain browser tab: Approve once is not offered
_s = _frame18(_card18(_HELD_CHIPS, _KV_HELD,
                      f'<div class="fbx"><div style="display:flex;gap:8px;align-items:flex-start;color:var(--t1)">{ic("info")}<span>Approving once needs the Orbyn desktop app.</span></div>'
                      '<p style="margin:6px 0 0 22px;color:var(--t3)">Deny and Dismiss still work here.</p></div>',
                      _DENY18 + _DISMISS18))
_tb_old = _s[_s.index('<div class="tb">'):_s.index('<div class="ebody"')]
_tab = ('<span style="display:inline-flex;align-items:center;gap:6px;height:28px;padding:0 12px;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12.5px;white-space:nowrap">'
        'Orbyn Engineering · Crew</span>'
        '<span class="urlb" style="margin:0 4px;max-width:520px"><span class="mono">localhost:5391/crew/inbox</span></span>')
_tb_new = ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div><span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
           '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span>' + _tab + '</div>')
_s = _s.replace(_tb_old, _tb_new, 1)
SECTIONS.insert(_p20_idx("approval-confirm") + 1, (_G20, "approval-browser", "Approve once in a browser tab",
    "Orbyn can also be opened in a plain browser tab. There, a held command shows the same card, but Approve once is not offered: the card says “Approving once needs the Orbyn desktop app.” and keeps Deny and Dismiss, which need no approval step and act at once. "
    "Nothing failed and nothing is hidden: the command stays held until it is answered in the desktop app or denied or dismissed here. The page around the card is the browser’s, with its tab and address bar, and Orbyn’s own title bar is not there. "
    "Held requests are kept in memory and are cleared if Orbyn restarts. Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.", _s))

# ---------------------------------------------------------------- 3. refused after the click (presence_required)
_REFUSED = (f'<div class="fbx"><div style="display:flex;gap:8px;align-items:flex-start;color:var(--t1)">{ic("info")}<span>Orbyn couldn’t confirm it was you. Try again from the desktop app.</span></div>'
            '<p style="margin:6px 0 0 22px;color:var(--t3)">Nothing ran. The command is still held.</p></div>')
SECTIONS.insert(_p20_idx("approval-browser") + 1, (_G20, "approval-refused-presence", "Approve once: refused",
    "If the approval comes back without the person’s confirmation from the desktop app (the system dialog was not answered with Approve once, or the request did not come from the desktop app), Orbyn refuses it and the card says so in neutral ink: "
    "“Orbyn couldn’t confirm it was you. Try again from the desktop app.” Nothing ran, the card stays “Held for you”, and Approve once, Deny and Dismiss are all available again. Nothing is red: nothing is broken, and the command is still waiting for you. "
    "Held requests are kept in memory and are cleared if Orbyn restarts. Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
    _frame18(_card18(_HELD_CHIPS, _KV_HELD, _REFUSED, _APPROVE18 + _DENY18 + _DISMISS18))))

# ---------------------------------------------------------------- 4. already decided: the approved state (the denied variant is described)
_i = _p20_idx("approval-decided")
_CARD_DEC2 = _card18(chip("Already decided", "dim") + chip("Guard", "dim"), _ASK18 + [("Waiting since", "15:02"), ("Decided", "15:20 · Approved by you on this device")],
                     f'<div class="fbx"><div style="display:flex;gap:8px;align-items:flex-start;color:var(--t1)">{ic("info")}<span>Already decided.</span></div>'
                     '<p style="margin:6px 0 0 22px;color:var(--t3)">Approved by you at 15:20.</p></div>', btn("Close", "ghost"))
SECTIONS[_i] = (_G20, "approval-decided", "A held request that was already decided",
                "If a held request was answered before your answer arrived (from another window, or by you a moment ago), pressing a button shows “Already decided.” with who answered and what, in neutral ink, and keeps a Close button. "
                "Here it was approved: “Approved by you at 15:20.” The other outcome reads the same way, for example “Denied by you on this device at 15:20.” Your answer is not applied twice. The row’s Result column (behind the card in this frame) carries the decision, "
                "and the Needs you count drops by one. Held requests are kept in memory and are cleared if Orbyn restarts. Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
                _frame18(_CARD_DEC2, chip_row0=chip("Approved by you", "ok"), second_key="Answered by you", n=3))

# approval-expired: the retired password flow was the only thing its description pointed at
_p20_sub("approval-expired", "or press Approve once as it lapses, the card says", "or answer it as it lapses, the card says", where="d")

# ---------------------------------------------------------------- 5. the guard: facts for v1
# a) a repo file can’t add, remove or loosen what counts as destructive
_p20_sub("guard-settings", "The destructive categories are examples; the list isn’t complete, and a repo can add patterns.",
         "What counts as destructive is built into Orbyn: a file in the repo can’t add to it, remove from it or loosen it. This device’s two lists are what change what counts as production-linked. "
         "kubectl delete, terraform destroy and helm uninstall are never held for approval: they are on the always-denied list.", where="d")
_p20_sub("guard-settings", '<div class="fbx"><h6>What counts as destructive</h6><p>A built-in list by category, plus patterns a repo can add in .orbyn/crew.json. These are examples; the list isn’t complete. Orbyn checks the command, not the worker’s description of it.</p></div>',
         '<div class="fbx"><h6>What counts as destructive</h6><p>A list built into Orbyn, by category. A file in the repo can’t add to it, remove from it or loosen it; this device’s lists above are what change what counts as production-linked. '
         'Orbyn checks the command, not the worker’s description of it.</p></div>')
_DEST20 = ('<div class="t12tb" style="grid-template-columns:minmax(0,.8fr) minmax(0,1.6fr)"><div class="h">Category</div><div class="h">Held for you, for example</div>'
           '<div><b>Data</b></div><div>DROP, TRUNCATE, DELETE without a WHERE</div>'
           '<div><b>Cloud</b></div><div>Deleting or terminating a bucket, a volume, an instance or a snapshot with a cloud command</div>'
           '<div><b>Containers</b></div><div>docker rm or prune against a remote context</div>'
           '<div><b>Files</b></div><div>rm -r</div>'
           '<div><b>Git</b></div><div>A force push, or a branch delete, to a remote that isn’t local</div></div>'
           '<div class="fbx"><h6>Never approvable</h6><p>kubectl delete, terraform destroy and helm uninstall are always denied, in every mode. They are on the always-denied list in Autopilot, not here.</p></div>')
_p20_sub("guard-settings", DEST_CATS, _DEST20)

# b) the always-denied list gets its eleventh row: infrastructure teardown
_LI20 = lambda t: f'<li style="display:flex;gap:8px;align-items:flex-start">{ic("lock")}<span>{t}</span></li>'
_INFRA20 = "Infrastructure teardown: kubectl delete, terraform destroy, helm uninstall"
for _id in ("autopilot-setting", "autopilot-on", "autopilot-off", "autopilot-hard-denied"):
    _p20_sub(_id, _LI20("Production deploys"), _LI20("Production deploys") + _LI20(_INFRA20))
_p20_sub("autopilot-per-crew", "9 actions · 1 Planned", "10 actions · 1 Planned")
_p20_sub("autopilot-hard-denied", "the denial shows in the approval log and as a Needs you item that doesn’t block anything.",
         "the denial shows in the approval log and as a Needs you item that doesn’t block anything. Infrastructure teardown (kubectl delete, terraform destroy, helm uninstall) is on the list, so the guard never holds it for approval: it is denied.", where="d")

assert not any(i in _RETIRED20 for g, i, t, d, s in SECTIONS), "a retired approval frame is still there"
assert not any("a repo can add patterns" in s or "patterns a repo can add" in s or "a repo can add patterns" in d for g, i, t, d, s in SECTIONS), "a frame still says a repo can add patterns"
assert not any(("terraform destroy" in s and i == "guard-settings" and "Held for you, for example" in s and "Cloud and infrastructure" in s) for g, i, t, d, s in SECTIONS)
