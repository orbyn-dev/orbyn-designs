"""Crew: no dollar figures anywhere (2026-11-12), approved by Products Research. Executed by crew.py after crew_part16.py (it reuses SECTIONS).
Idempotent: crew.py rewrites the page. Frame ids are unchanged. After this step no section holds a "$" followed by a digit (asserted below).

Every figure is in the engine's own unit and never added into one number:
- Claude Code and OpenCode: tokens (unchanged).
- Codex: tokens for a task, a budget or a total; its weekly limit (62% used, as on Usage > Limits) on the header usage line, where only Codex reports a window.
The token amounts below replace the old dollar amounts at about 88k tokens per old dollar, so the Sample stories still add up (the 52k-token change is still 52k).
Everything stays Sample data.
"""
import re as _re

HDR_OLD = "Codex $3.20 of $10"
HDR_NEW = "Codex 62% of its weekly limit"

# exact text replaced everywhere (stage and description), in this order
_DOLLAR_SUBS = [
    (HDR_OLD, HDR_NEW),
    ("Codex $0.45 of $10", HDR_NEW),                                   # crew-map-one: same header line, same window
    ("Codex $10 of $10", "Codex 800k of 800k"),                       # crew-budget-exhausted
    ("Claude Code 412k tokens · Codex $3.20 · OpenCode 19k tokens", "Claude Code 412k tokens · Codex 280k tokens · OpenCode 19k tokens"),
    ("Claude Code 1M tokens · Codex $10", "Claude Code 1M tokens · Codex 800k tokens"),
    ("Claude Code 300k tokens · Codex $3", "Claude Code 300k tokens · Codex 250k tokens"),
    ("Claude Code 412k tokens, Codex $3.20.", "Claude Code 412k tokens, Codex 62% of its weekly limit."),
    ("Counted in cost", "Counted in tokens"),
    ('<span class="t8mono">$10.00</span>', '<span class="t8mono">800,000 tokens</span>'),
    ('<span class="t9in">$20.00<span class="u">cost</span></span>', '<span class="t9in">1,600,000<span class="u">tokens</span></span>'),
    ("1 High · 5 Medium · 3 Low · $5.84 · 3 h 40 min of agent time", "1 High · 5 Medium · 3 Low · 3 h 40 min of agent time"),
    ("$0.61 · 22 min · 52k tokens", "22 min · 52k tokens"),
    ("median 22 min · $0.84", "median 22 min · 71k tokens"),
    ("median 31 min · $0.71", "median 31 min · 60k tokens"),
    ("9 min faster, $0.13 more", "9 min faster, 11k tokens more"),
    ("12 changes · $1.89 together", "12 changes · 160k tokens together"),
    ("About $0.20 · 6 min", "About 17k tokens · 6 min"),
    ("about $0.35 · 9 min", "about 30k tokens · 9 min"),
    ("<div>$0.61</div>", "<div>54k tokens</div>"),
    ("<div>$0.64</div>", "<div>56k tokens</div>"),
    ("$1.84 · 41 min", "156k tokens · 41 min"),
    ("$0.61 · 22 min", "52k tokens · 22 min"),
    ("$0.38 · 14 min", "32k tokens · 14 min"),
    ("<b>$38.20</b>", "<b>3.4M tokens</b>"),
    ("<b>$6.10</b>", "<b>540k tokens</b>"),
    ("Codex $38.20", "Codex 3.4M tokens"),
    ("Codex $6.10", "Codex 540k tokens"),
    ("Codex $4.30", "Codex 380k tokens"),
    ("Codex $48.60", "Codex 4.3M tokens"),
    ("$0.56 together", "50k tokens together"),
    ("tokens and dollars are never combined into one figure", "one engine’s units are never combined with another’s into one figure"),
    ("Tokens and dollars are never added together.", "Each engine stays in its own row and is never added into one figure."),
    ("median 41 min · $1.62", "median 41 min · 143k tokens"),
]
_GENERIC = []


def _tok(m):
    v = float(m.group(1)) * 88          # thousands of tokens
    out = f"{max(1, round(v))}k tokens" if v < 1000 else f"{v / 1000:.1f}M tokens"
    _GENERIC.append((m.group(0), out))
    return out


_N0 = sum(len(_re.findall(r"\$\s?\d", g + t + d + s)) for g, i, t, d, s in SECTIONS)
_CHANGED_NO_DOLLARS = []
for _k, (_g, _id, _t, _d, _s) in enumerate(list(SECTIONS)):
    _s2, _d2 = _s, _d
    for _a, _b in _DOLLAR_SUBS:
        _s2 = _s2.replace(_a, _b)
        _d2 = _d2.replace(_a, _b)
    # a lone dollar cell left in a cost row (batch rows, one-off cells): converted at the same rate, ~88k tokens per old dollar
    _s2 = _re.sub(r"\$(\d+(?:\.\d+)?)\b", _tok, _s2)
    if (_s2, _d2) != (_s, _d):
        SECTIONS[_k] = (_g, _id, _t, _d2, _s2)
        _CHANGED_NO_DOLLARS.append(_id)
_LEFT = [(i, _re.findall(r".{30}\$\s?\d[\d,.]*.{20}", _re.sub(r"<[^>]+>", " ", t + d + s))[:2]) for g, i, t, d, s in SECTIONS if _re.search(r"\$\s?\d", t + d + s)]
print("no-dollars: before", _N0, "after", sum(len(_re.findall(r"\$\s?\d", g + t + d + s)) for g, i, t, d, s in SECTIONS), "in", len(_CHANGED_NO_DOLLARS), "sections")
print("no-dollars: converted at the generic rate:", _GENERIC)
assert not _LEFT, _LEFT
