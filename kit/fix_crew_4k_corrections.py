"""Crew 4k corrections (2026-11-12), approved by Products Research. Executed by crew.py after fix_crew_autopilot_pass.py (it reuses sub()).
Idempotent: crew.py rewrites the page, and every edit asserts that the text it replaces is there. Frame ids are unchanged.

- merge queue (mergequeue-main, -forecast, -removed, -empty, -narrow-panel): per-engine units only, no dollar figures. The only dollar figure on those frames was
  the header usage line (Codex $3.20 of $10); it now shows each engine in its own unit: Claude Code in tokens, Codex as its weekly limit (the frames of Usage > Limits say 62% used).
- risk-reasons: the tier rule no longer says a kind of change "always" counts as High. It reads "High unless the changes are in a path class marked Low".
"""

OLD_USAGE = "Claude Code 412k of 1M tokens · Codex $3.20 of $10 · 2h 14m"
NEW_USAGE = "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m"
for _id in ("mergequeue-main", "mergequeue-forecast", "mergequeue-removed", "mergequeue-empty", "mergequeue-narrow-panel"):
    _i = _sec(_id)
    _s = SECTIONS[_i][4]
    if OLD_USAGE in _s:
        sub(_id, OLD_USAGE, NEW_USAGE, count=5)
sub("mergequeue-main", "Nothing here waits for a person under Full.",
    "Nothing here waits for a person under Full. The usage line above shows each engine in its own unit, and no dollar figure appears on this page.", where="d")

sub("risk-reasons", "large diffs always count as High. Any other file in an auth path only raises the score.",
    "large diffs count as High unless the changes are in a path class marked Low in .orbyn/crew.json. Any other file in an auth path only raises the score.")
sub("risk-reasons", "Every task has a risk tier, Low, Medium or High, and always shows the reasons",
    "Every task has a risk tier, Low, Medium or High, and shows the reasons", where="d")
