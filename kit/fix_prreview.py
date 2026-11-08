"""Engineer Designs: Request changes, rate-limited filters, stale head on merge (Orbyn Engineering 2, 2026-11-08).
1  Request changes flow on the pull request page: pr-review-open / -filled / -busy / -done / -error / -own.
2  Rate-limited filter state on the list: pr-tb-filter-rate-limited (no Retry, paused chips, reset time).
3  Stale head on merge: pr-detail-merge-stale (and the same text in pr-detail-merge-dialog's note).
Runs after fix_prpages, on the final HTML. Idempotent: every step checks for its own marker first."""
import re

from fix_dialogs import _ic, _p_append, _sec
from fix_gaps import _clone, _count_screens, _match_end
from fix_term import _toc

MERGE_NOTE = '<span class="t3" style="font-size:12px;margin-top:6px">Merge needs an approval.</span>'
SPIN = '<i class="spin" style="width:13px;height:13px;border-color:rgba(127,127,127,.4);border-top-color:currentColor" aria-label="Working"></i>'
NOTE_TEXT = "Should this reject //evil.com? The check also accepts //evil.com/x."
CARD_STYLE = "gap:8px;margin-top:10px"

STALE_NOTE = ("If the head commit changed after the person opened the page, Merge fails with an inline notice in the dialog: "
              "“This pull request changed. A new commit was added after you opened this page. Review it again before merging.” "
              "Reload (primary) reloads the page and closes the dialog; Cancel only closes it; the Merge button is gone in that state (pr-detail-merge-stale).")


def _after_sec(e, sid, html):
    m = _sec(e, sid)
    return e[: m.end()] + html + e[m.end():]


def _textarea(text="", dim=False):
    st = "height:auto;min-height:84px;align-items:flex-start;padding-top:10px;border-radius:9px"
    if dim:
        st += ";opacity:.55"
    inner = ('<span style="color:var(--t1)">%s</span>' % text) if text else '<span class="ph">What needs to change?</span>'
    return '<div class="field tarea" style="%s">%s</div>' % (st, inner)


def _card(kind):
    hint = '<span class="t3" style="font-size:12px">Your note is sent to the author.</span>'
    acts = '<div style="display:flex;gap:8px;justify-content:flex-end">%s%s</div>'
    cancel = '<span class="ghost">Cancel</span>'
    if kind == "open":
        body = _textarea() + hint + acts % (cancel, '<span class="btn dis">Request changes</span>')
    elif kind == "filled":
        body = _textarea(NOTE_TEXT) + hint + acts % (cancel, '<span class="btn">Request changes</span>')
    elif kind == "busy":
        body = _textarea(NOTE_TEXT, dim=True) + hint + acts % ('<span class="ghost dis">Cancel</span>', '<span class="btn" style="gap:8px">%sRequesting…</span>' % SPIN)
    elif kind == "error":
        body = (_textarea(NOTE_TEXT) +
                '<span style="font-size:12px;color:var(--red);display:inline-flex;gap:6px;align-items:center">%s'
                'Couldn’t submit the review. Nothing was sent. Try again.</span>' % _ic("alert") +
                acts % (cancel, '<span class="btn">%s Try again</span>' % _ic("refresh")))
    else:  # own
        body = (_textarea(dim=True) +
                '<span class="t2" style="font-size:12px;display:inline-flex;gap:6px;align-items:center">%s'
                'You can’t request changes on your own pull request.</span>' % _ic("lock") +
                acts % ('<span class="ghost">Cancel</span>', '<span class="btn dis">Request changes</span>'))
    return '<div class="card" style="%s"><b style="font-weight:500">Request changes</b>%s</div>' % (CARD_STYLE, body)


PIN_RE = re.compile(r'<div class="pin" style="margin:0 28px 10px;max-width:none">.*?</div>', re.S)


def _collapse_checks(s):
    """Checks collapse to one line so the review card fits the frame (as in pr-detail-cards)."""
    a = s.find('<div class="card" style="gap:2px"><div class="kv"><span>Checks</span>')
    if a < 0:
        return s
    b = _match_end(s, a)
    return s[:a] + '<div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b>Passed</b></div></div>' + s[b:]


def _review_frame(e, base, new, h2, p, kind, after):
    s = _clone(e, base, new, h2, p)
    assert MERGE_NOTE in s, "merge row note not found in %s" % base
    if kind in ("open", "filled", "busy", "error", "own"):
        s = _collapse_checks(s)
    if kind in ("open", "filled", "busy", "error"):
        s = s.replace('<span class="ghost">Request changes</span>',
                      '<span class="ghost" style="background:var(--sel)">Request changes</span>', 1)
        k = s.index(MERGE_NOTE) + len(MERGE_NOTE)
        s = s[:k] + _card(kind) + s[k:]
    elif kind == "own":
        banner = ('<div style="padding:0 28px 10px"><div class="banner">%s<span>You opened this pull request.</span>'
                  '<span style="margin-left:auto;display:flex;gap:6px"><span class="ghost dis">Approve</span>'
                  '<span class="ghost" style="background:var(--sel)">Request changes</span></span></div></div>' % _ic("pr"))
        s = PIN_RE.sub(lambda m: banner, s, count=1)
        k = s.index(MERGE_NOTE) + len(MERGE_NOTE)
        s = s[:k] + _card("own") + s[k:]
    else:  # done
        s = PIN_RE.sub(lambda m: "", s, count=1)
        s = s.replace('<span class="pillx ">Open</span></span>',
                      '<span class="pillx ">Open</span><span class="pillx amber" style="margin-left:8px">Changes requested</span></span>', 1)
        entry = ('<div class="card"><b style="font-weight:500;font-size:12.5px">You requested changes · just now</b>'
                 '<span class="t2">%s</span></div>' % NOTE_TEXT)
        k = s.index('<div class="card" style="gap:0"><div class="kv"><b style="font-weight:500;color:var(--t1)">Files changed')
        s = s[:k] + entry + s[k:]
        s = s.replace('<b style="color:var(--amber-text)">Requested from you</b>', '<b style="color:var(--amber-text)">Changes requested by you</b>', 1)
        s = s.replace('<div style="display:flex;gap:6px;margin-top:10px;opacity:.4">', '<div style="display:flex;gap:6px;margin-top:10px">', 1)
        s = s.replace("Merge needs an approval.", "You requested changes.", 1)
    return _after_sec(e, after, s), s


def _review(e):
    if 'id="pr-review-open"' in e:
        return e
    specs = [
        ("open", "pr-review-open", "Detail: request changes",
         "Request changes opens a review card under the merge row (it does not just open the Conversation tab). A textarea (required, “What needs to change?”), the hint “Your note is sent to the author.”, Cancel and Request changes, which stays disabled until there is text. Escape closes the card; with text in it Escape first asks to discard. Comment and Approve are separate, existing actions."),
        ("filled", "pr-review-filled", "Detail: request changes, note written",
         "With a note typed, Request changes is enabled. The note is kept if the card is closed by mistake and reopened in the same visit."),
        ("busy", "pr-review-busy", "Detail: request changes, sending",
         "The button shows a spinner and “Requesting…”. The textarea and Cancel are disabled until the answer comes. With reduced motion the spinner is a still ring."),
        ("done", "pr-review-done", "Detail: changes requested",
         "The card becomes a timeline entry, “You requested changes · just now”, with the note. The title row shows a “Changes requested” label in amber text. Merge stays enabled and the merge row says “You requested changes.” No banner is needed."),
        ("error", "pr-review-error", "Detail: request changes, couldn’t send",
         "“Couldn’t submit the review. Nothing was sent. Try again.” in red under the note, which is kept. Try again re-sends the same note."),
        ("own", "pr-review-own", "Detail: request changes on your own pull request",
         "You can’t request changes on a pull request you opened: the card says so and Request changes is disabled; Approve is disabled too."),
    ]
    prev = "pr-detail-changes"
    frames = {}
    for kind, new, h2, p in specs:
        e, frames[new] = _review_frame(e, "pr-detail-review", new, h2, p, kind, prev)
        prev = new
    prev = "pr-detail-changes"
    for kind, new, h2, p in specs:
        e = _toc(e, prev, new, h2)
        prev = new
    e = _p_append(e, "pr-detail-review", "Request changes opens the review card (pr-review-open) instead of only switching to the Conversation tab.")
    return e


def _rate_limited(e):
    if 'id="pr-tb-filter-rate-limited"' in e:
        return e
    s = _clone(e, "pr-tb-filter-failed", "pr-tb-filter-rate-limited", "Toolbar: filters paused by a rate limit",
               "When the forge’s rate limit pauses the reviewer or check filters, the list shows every row unfiltered, like the failed state, with a neutral banner and no Retry: Retry cannot help before the limit resets. "
               "The banner names the forge and the reset time when it is known (“They resume at 14:05.”), otherwise “They resume soon.” "
               "Chips that need the details stay in place but look paused: a pause icon, muted text and a “Paused” tooltip; chips that don’t need details keep working. "
               "After the reset the banner goes away by itself and the filters apply again.")
    chip_old = re.search(r'<span class="fchip" style="color:var\(--t2\)">.*?Needs my review<span class="icb"[^>]*>.*?</span></span>', s, re.S)
    assert chip_old, "filter chip not found"
    paused = ('<span style="position:relative;display:inline-flex"><span class="fchip" style="color:var(--t3)" title="Paused">'
              '<span style="display:inline-flex;color:var(--t3)">%s</span>Needs my review'
              '<span class="icb" role="button" aria-label="Remove filter Needs my review">%s</span></span>'
              '<div class="tip" role="tooltip" style="left:0;top:30px">Paused</div></span>'
              '<span class="fchip">Label: bug<span class="icb" role="button" aria-label="Remove filter Label: bug">%s</span></span>'
              % (_ic("pause"), _ic("x"), _ic("x")))
    s = s[:chip_old.start()] + paused + s[chip_old.end():]
    banner = ('<div class="banner">%s<span>GitHub is limiting requests, so the reviewer and check filters are paused. They resume at 14:05.</span></div>'
              % _ic("clock"))
    s, n = re.subn(r'<div style="padding:0 28px 10px"><div class="banner ">.*?</div></div>',
                   lambda m: '<div style="padding:24px 28px 10px">' + banner + '</div>', s, count=1, flags=re.S)
    assert n == 1, "banner not found"
    s = s.replace("Filters · 1", "Filters · 2", 1)
    e = _after_sec(e, "pr-tb-filter-failed", s)
    return _toc(e, "pr-tb-filter-failed", "pr-tb-filter-rate-limited", "Toolbar: filters paused by a rate limit")


def _stale(e):
    if 'id="pr-detail-merge-stale"' in e:
        return e
    s = _clone(e, "pr-detail-merge-dialog", "pr-detail-merge-stale", "Detail: merge, the pull request changed",
               "The head commit changed after the person opened the page, so Merge failed its head check. The dialog shows an inline notice instead of the form: "
               "“This pull request changed. A new commit was added after you opened this page. Review it again before merging.” "
               "Reload (primary) reloads the page and closes the dialog. Cancel only closes it. The Merge button is gone in this state.")
    dlg = ('<div class="scrim"><div class="dlg" style="width:470px"><h4>Merge pull request</h4>'
           '<div class="banner" style="align-items:flex-start"><span style="color:var(--amber-text);display:inline-flex;margin-top:1px">%s</span>'
           '<span><b style="font-weight:500">This pull request changed</b><br>'
           '<span class="t2">A new commit was added after you opened this page. Review it again before merging.</span></span></div>'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn" style="gap:6px">%s Reload</span></div></div></div>'
           % (_ic("alert"), _ic("refresh")))
    s, n = re.subn(r'<div class="scrim">.*?</main>', lambda m: dlg + "</main>", s, count=1, flags=re.S)
    assert n == 1, "scrim not found"
    e = _after_sec(e, "pr-detail-merge-dialog", s)
    e = _toc(e, "pr-detail-merge-dialog", "pr-detail-merge-stale", "Detail: merge, the pull request changed")
    return _p_append(e, "pr-detail-merge-dialog", STALE_NOTE)


RATE_NOTE = "The time is an estimate from the pause. If the forge is still limiting when it passes, the banner stays and shows the next check time (see pr-tb-filter-still-limited)."
MENU_NOTE = "Request changes is not in this menu: the review button is its only entry."


def _still_limited(e):
    """2026-11-08 (Engineering 2): the estimate has passed and the forge still limits; and no Request changes in the ··· menu."""
    if 'id="pr-tb-filter-still-limited"' not in e:
        s = _clone(e, "pr-tb-filter-rate-limited", "pr-tb-filter-still-limited", "Toolbar: filters still paused after the estimated time",
                   "The reset time in the banner is an estimate from the service’s pause. If the time passes and the forge is still limiting, the banner stays and its line becomes "
                   "“Still limited. Checking again at 14:07.” There is no Retry button: the next check is automatic. The chips stay paused. "
                   "When a check succeeds the banner goes away by itself and the filters apply again.")
        old = "GitHub is limiting requests, so the reviewer and check filters are paused. They resume at 14:05."
        assert old in s, "banner text not found"
        s = s.replace(old, "GitHub is still limiting requests, so the reviewer and check filters stay paused. Still limited. Checking again at 14:07.", 1)
        e = _after_sec(e, "pr-tb-filter-rate-limited", s)
        e = _toc(e, "pr-tb-filter-rate-limited", "pr-tb-filter-still-limited", "Toolbar: filters still paused after the estimated time")
    if RATE_NOTE not in e:
        e = _p_append(e, "pr-tb-filter-rate-limited", RATE_NOTE)
    if MENU_NOTE not in e:
        e = _p_append(e, "pr-detail-menu", MENU_NOTE)
    return e


def fix(e):
    e = _review(e)
    e = _rate_limited(e)
    e = _stale(e)
    e = _still_limited(e)
    return _count_screens(e)


if __name__ == "__main__":
    import sys
    path = sys.argv[1]
    html = open(path, encoding="utf-8").read()
    out = fix(html)
    open(path, "w", encoding="utf-8").write(out)
    print("sections:", out.count("<section id="))
