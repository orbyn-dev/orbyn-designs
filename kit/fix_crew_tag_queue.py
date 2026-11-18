"""Crew composer shows Queue on a busy thread (2026-11-19, pass 21). Executed by crew.py (exec in its namespace, after fix_crew_capacity_gaps.py, before build());
reuses _cs_sub (fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and how many copies of it there are.

Ruling (Products Research): in ComposerBar.tsx (origin/main, web/src/features/thread/composer/) the submit button is the same .send-btn with the same ArrowUp icon whether or not the thread
has a run in progress; only its accessible name changes: aria-label = serviceDown ? "Send, unavailable" : busy ? "Queue" : "Send", with busy = thread.active_run !== null. So the look is not
changed, the name is (as for hunk-send-chip, kit/fix_engineer_found_18.py). Every Crew composer that holds a draft with the plain arrow button (15, the tag-* frames) is on a Working thread
(pickers at .6), so each gets role="button" aria-label="Queue" and a decorative icon. The 29 Stop buttons are untouched. No Crew frame draws the arrow on an idle thread, so none stays Send.
"""
_TQ_OLD = '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>'
_TQ_NEW = '<span class="send" role="button" aria-label="Queue"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>'
_TQ_ID = []
_TQ_BUSY = re.compile(r"(Working|Running|Waiting for you|Needs you|Waiting ·|Compacting)")
for _g, _i, _t, _d, _s in list(SECTIONS):
    if _TQ_OLD not in _s:
        continue
    assert _s.count(_TQ_OLD) == 1 and _s.count('class="ecomp') == 1, ("fix_crew_tag_queue", _i)
    assert _TQ_BUSY.search(re.sub(r"<[^>]+>", "|", _s)) and '<span class="pick" style="opacity:.6">' in _s, ("fix_crew_tag_queue", "plain send on an idle thread", _i)
    _cs_sub(_i, _TQ_OLD, _TQ_NEW)
    _TQ_ID.append(_i)
assert len(_TQ_ID) == 15 and all(_i.startswith("tag-") for _i in _TQ_ID), ("fix_crew_tag_queue", len(_TQ_ID))
assert not any(_TQ_OLD in _s for _g, _i, _t, _d, _s in SECTIONS)
_cs_sub("tag-suggest", "so the composer has no tagging.", "so the composer has no tagging. The thread is Working, so the arrow button of this composer, and of every tag-* frame, is named Queue: the draft waits and goes out when the run ends (ComposerBar.tsx).", where="d")
print("tag queue 21: Send -> Queue on", len(_TQ_ID), "busy composers; Stop untouched; idle Send left 0")
