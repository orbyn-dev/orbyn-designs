"""Orbyn Crew part 18: approving a held command needs “Confirm it’s you” (six frames).

Executed by crew.py (exec in its namespace) AFTER fix_crew_final_pass_5.py and before build(), so the new frames are copied from the final, patched guard-held frame
(its shell, header usage line, tabs, approval log and rows) and only the drawer, the dialog and the counts change. Nothing existing is touched; the six sections are added after
the Approvals group (add_in). Idempotent: crew.py rewrites the page. No new CSS: it reuses .fdr, .fbx, .fkv, .t12cmd, .apchip, .cwov and the Engineer “Confirm it’s you” dialog classes
(.dlg, .pd-fld, .tin, .ac-err, .ac-sub, .acts), which are already in the page head.

What the six frames say (decided with Engineering 2 and Products Research):
  A held command is a worker’s command the guard holds for the person (the card says “Held for you”). The card has three buttons in its footer: Approve once (primary), Deny, Dismiss.
  Approve once needs a person-presence proof: the existing “Confirm it’s you” dialog (same wording as acct-reauth), which names the worker, the target and the exact command, asks for the account password and has Cancel and Approve once.
  Deny and Dismiss have no password step. Held requests live in memory only: the card says so in one muted line. Nothing here mentions the one-time nonce or the time limit.
Colour rules: ink for the interface, amber only for Needs you (the open card), red only for the field that failed; expired and already decided are neutral.
"""

_G18 = "18. Approvals"
_T18 = next(s for g, i, t, d, s in SECTIONS if i == "guard-held")
_USAGE18 = "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m"
assert _USAGE18 in _T18 and '<div class="fdr"' in _T18 and "</main>" in _T18
_CMD18 = 'psql "$PROD_DATABASE_URL" -c "DELETE FROM orders WHERE is_test = true"'
_ASK18 = [("Asked by", "Codex · GPT-5.5"), ("Target", "prod-db-1 · remote database · guarded")]
_RESTART18 = '<p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Held requests are cleared if Orbyn restarts.</p>'
_WHY18 = ('<div class="fbx"><h6>Why it is held</h6><p>This command deletes data in a production-linked target. Under On and Off a guarded command waits for you, '
          'and nothing runs until you approve it.</p></div>')
_APPROVE18 = btn("Approve once")
_DENY18 = btn("Deny", "ghost")
_DISMISS18 = btn("Dismiss", "ghost")


def _card18(state_html, kv, middle, actions, note=True):
    body = kvbox(kv) + f'<div class="t12cmd">{_CMD18}</div>' + middle + (_RESTART18 if note else "") + RUNAS_UI
    return ap_drawer("Delete test orders in prod-db-1", state_html, body, actions)


def _dialog18(field_html, extra="", acts=None):
    acts = acts or '<span class="ghost">Cancel</span><span class="btn dis">Approve once</span>'
    inner = ('<div class="dlg" role="dialog" aria-label="Confirm it’s you" style="width:480px"><h4>Confirm it’s you</h4><p>Enter your password to continue.</p>'
             + kvbox(_ASK18) + f'<div class="t12cmd">{_CMD18}</div>' + extra + field_html
             + '<div class="ac-sub">This confirms one action.</div><div class="acts">' + acts + '</div></div>')
    # centred on the area left of the 420 px drawer, so the card (and its three buttons) stays readable behind the scrim
    return f'<div class="cwov"><div style="margin-right:420px">{inner}</div></div>'


_HELD_CHIPS = chip("Held for you", "am") + chip("Guard", "dim")
_KV_HELD = _ASK18 + [("Autopilot", "On: the guard holds this command for you"), ("Waiting since", "15:02")]
_CARD_HELD = _card18(_HELD_CHIPS, _KV_HELD, _WHY18, _APPROVE18 + _DENY18 + _DISMISS18)


def _frame18(drawer, dialog="", chip_row0=None, second_key=None, n=4):
    s = _T18
    a = s.index('<div class="fdr"')
    b = s.index("</main>", a)
    s = s[:a] + drawer + dialog + s[b:]
    if chip_row0 is not None:
        k = s.index('<span class="apchip am">Held for you</span>')            # the first one is the row; the legend further down keeps its own
        s = s[:k] + chip_row0 + s[k + len('<span class="apchip am">Held for you</span>'):]
    if second_key is not None:
        old = "<small style=color:var(--t3)>The decision is yours</small>"
        assert old in s
        s = s.replace(old, f"<small style=color:var(--t3)>{second_key}</small>", 1)
    if n != 4:
        for a_, b_ in (("Inbox · 4", f"Inbox · {n}"), ("Needs you · 4", f"Needs you · {n}")):
            assert a_ in s
            s = s.replace(a_, b_, 1)
    return s


# 1. Approve once opens the dialog
add_in(_G18, "approval-confirm", "Approve once: confirm it’s you",
       "A command the guard holds for you appears as a card with the status “Held for you” (amber, because it waits for you). The card’s three buttons sit in its footer, left to right: Approve once (the primary button), Deny and Dismiss. "
       "Deny says no to the worker; Dismiss closes the request and nothing runs. Deny and Dismiss have no password step and act at once. Approve once runs the command on your machine, so it asks for a person-presence proof before it runs anything: "
       "the existing “Confirm it’s you” dialog opens over the card. It names the worker, the target and the exact command, asks for your account password and has two buttons, Cancel and Approve once. "
       "The password field has the keyboard focus; Approve once stays off until something is typed; the default button is Cancel, so Esc, and Enter on an empty field, close the dialog and nothing runs. "
       "Confirming is a full network sign-in to Orbyn and covers this one command (“This confirms one action.”). Held requests are kept in memory, and the card says they are cleared if Orbyn restarts. "
       "Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
       _frame18(_CARD_HELD, _dialog18('<div class="pd-fld"><span>Password</span><span class="tin" style="width:100%"></span></div>')))

# 2. wrong password
add_in(_G18, "approval-confirm-wrong", "Approve once: wrong password",
       "A wrong password is said under the field in the same words as everywhere else, and the field is cleared. Approve once stays off until something is typed, the command stays held, and nothing ran. Cancel closes the dialog and the card keeps its three buttons. "
       "Red marks the field that failed. Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
       _frame18(_CARD_HELD, _dialog18('<div class="pd-fld"><span>Password</span><span class="tin pd-bad" style="width:100%"></span><small class="pd-err">That isn’t your password. Check it and try again.</small></div>')))

# 3. network failure
add_in(_G18, "approval-confirm-network", "Approve once: Orbyn can’t be reached",
       "Confirming is a full network sign-in, so it fails when Orbyn can’t be reached. The dialog says so, says nothing was changed and that the request is still held, and offers Try again, which repeats the same sign-in with the password still typed. "
       "Cancel closes the dialog; the command stays held until you answer it. Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
       _frame18(_CARD_HELD, _dialog18('<div class="pd-fld"><span>Password</span><span class="tin" style="width:100%">••••••••••</span></div>',
                                      extra=f'<div class="ac-err" role="alert">{ic("alert")}<span>Couldn’t reach Orbyn. Check your connection and try again. Nothing was changed. The request is still held.</span></div>',
                                      acts='<span class="ghost">Cancel</span><span class="btn">Try again</span>')))

# 4. no signed-in account (a calm, complete state)
_NOACC = (f'<div class="fbx"><div style="display:flex;gap:8px;align-items:flex-start;color:var(--t1)">{ic("info")}<span>Approving needs a signed-in account.</span></div>'
          '<p style="margin:6px 0 8px 22px;color:var(--t3)">Deny and Dismiss still work without one.</p><div style="margin-left:22px"><span class="ghost">Sign in</span></div></div>')
_CARD_NOACC = _card18(_HELD_CHIPS, _KV_HELD, _NOACC, btn("Approve once", "btn", dis=True) + _DENY18 + _DISMISS18)
add_in(_G18, "approval-confirm-noaccount", "Approve once without a signed-in account",
       "Orbyn accounts are optional, and Approve once needs a signed-in one because it asks for the account password. Without one the card says so plainly: Approve once is off and the reason sits on the card, with a Sign in button. "
       "This is a normal state, not an error: nothing failed, the card is still “Held for you”, and Deny and Dismiss work as usual and need no password. The footer keeps the same three buttons in the same places. "
       "Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
       _frame18(_CARD_NOACC))

# 5. expired
_CARD_EXP = _card18(chip("Expired", "dim") + chip("Guard", "dim"), _ASK18 + [("Waiting since", "15:02")],
                    f'<div class="fbx"><div style="display:flex;gap:8px;align-items:flex-start;color:var(--t1)">{ic("info")}<span>This request expired. Nothing ran.</span></div></div>', btn("Close", "ghost"))
add_in(_G18, "approval-expired", "A held request that expired",
       "A held request that waited too long can no longer be answered. If you open it afterwards, or press Approve once as it lapses, the card says “This request expired. Nothing ran.” in neutral ink, and the card’s footer has a Close button. "
       "The row’s Result column (behind the card in this frame) says Expired, and the Needs you count drops by one. Nothing is red or amber: nobody failed and nothing waits for you. Held requests are kept in memory and are cleared if Orbyn restarts. "
       "Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
       _frame18(_CARD_EXP, chip_row0=chip("Expired", "dim"), second_key="Nobody answered", n=3))

# 6. already decided
_CARD_DEC = _card18(chip("Already decided", "dim") + chip("Guard", "dim"), _ASK18 + [("Waiting since", "15:02"), ("Decided", "15:20 · Denied by you on this device")],
                    f'<div class="fbx"><div style="display:flex;gap:8px;align-items:flex-start;color:var(--t1)">{ic("info")}<span>Already decided.</span></div>'
                    '<p style="margin:6px 0 0 22px;color:var(--t3)">Denied by you on this device at 15:20. Nothing ran.</p></div>', btn("Close", "ghost"))
add_in(_G18, "approval-decided", "A held request that was already decided",
       "If a held request was answered before your answer arrived (from another window, or by you a moment ago), pressing a button shows “Already decided.” with who answered and what, in neutral ink, and keeps only Close. "
       "Your answer is not applied twice and nothing ran because of it. The row’s Result column (behind the card in this frame) carries the decision, and the Needs you count drops by one. Held requests are kept in memory and are cleared if Orbyn restarts. "
       "Sample: commands, targets and engines are examples. Workers run as you, with your machine’s permissions.",
       _frame18(_CARD_DEC, chip_row0=chip("Denied by you", "no"), second_key="Answered by you", n=3))
