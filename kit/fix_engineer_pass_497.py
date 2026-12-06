#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 497: align artifacts/engineer-designs-2.html (t3gap-repos-new-thread-branch)
with Lead / Eng 1 feedback on #2929:
  - Replace the single shared base-branch input with per-repository base-branch
    <select> dropdowns in NewThreadDialog (both stages).
  - Align inline branch-name validation error copy from 409 invalid to
    400 CoreError::Invalid (docs/multi-repo.md:376).
  - Append Pass 497 note to <p>.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

TARGET_ID = "t3gap-repos-new-thread-branch"
PIN = "Pass 497 (align #2929 with per-repo base-branch selects and 400 CoreError::Invalid per Lead/Eng 1)."


class Bal(HTMLParser):
    V = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
    return s.replace(a, b)


def rep_all(s, a, b, expected):
    assert s.count(a) == expected, ("mismatch", a[:90], s.count(a), expected)
    return s.replace(a, b)


def sec(t, i):
    marker = '<section id="%s">' % i
    assert t.count(marker) == 1, (i, t.count(marker))
    start = t.index(marker)
    depth = 0
    for m in re.finditer(r"<section\b[^>]*>|</section>", t[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return t[start : start + m.end()]
    raise AssertionError((i, "unclosed section"))


def edit_doc(t, i, fn):
    o = sec(t, i)
    s = fn(o)
    assert bal(s) == 0, i
    return rep(t, o, s)


def ic(name, cls="ic sm", extra=""):
    attr = f" {extra}" if extra else ""
    return f'<svg class="{cls}" aria-hidden="true"{attr}><use href="#{name}"/></svg>'


def checkbox_checked():
    chk = ic("i-check2", "ic sm", 'style="width:12px;height:12px"')
    return (
        '<span style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;'
        f'background:var(--t1);color:var(--main);">{chk}</span>'
    )


def build_old_repo_list():
    items = []
    for name in ["orbyn-engineering", "orbyn-planner", "orbyn-docs"]:
        items.append(
            '<div role="menuitemcheckbox" aria-checked="true" '
            'style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid var(--line)">'
            f"{checkbox_checked()}"
            f'<span style="display:flex;align-items:baseline;gap:8px;min-width:0"><b style="font-weight:500;color:var(--t1)">{name}</b></span>'
            "</div>"
        )
    return f'<div>{"".join(items)}</div>'


def build_new_repo_list():
    repos = [
        ("orbyn-engineering", "Default (main)"),
        ("orbyn-planner", "feat/calendar"),
        ("orbyn-docs", "Default (main)"),
    ]
    header = (
        '<div style="display:flex;align-items:center;justify-content:space-between;'
        'padding-bottom:4px;font-size:11.5px;color:var(--t3)">'
        "<span>Repository</span><span>Base branch</span>"
        "</div>"
    )
    items = []
    for name, base_branch in repos:
        chk = ic("i-check2", "ic sm", 'style="width:12px;height:12px"')
        chk_box = (
            f'<span role="checkbox" aria-checked="true" aria-label="Include {name}" '
            'style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;'
            f'background:var(--t1);color:var(--main);">{chk}</span>'
        )
        sel = (
            f'<span class="sel" role="combobox" aria-label="Base branch for {name}" aria-expanded="false" '
            'style="height:26px;font-size:12px;border:1px solid var(--line2);flex:none">'
            f'{ic("i-branch")}<span>{base_branch}</span>{ic("i-down")}'
            "</span>"
        )
        items.append(
            '<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid var(--line)">'
            f"{chk_box}"
            '<span style="display:flex;align-items:baseline;gap:8px;min-width:0;flex:1">'
            f'<b style="font-weight:500;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{name}</b>'
            "</span>"
            f"{sel}"
            "</div>"
        )
    return f'<div>{header}{"".join(items)}</div>'


OLD_P = (
    "<p>Planned (#2929): multi-repo <code>NewThreadDialog</code> (<code>t3gap-repos-new-thread</code>) with the optional "
    "<code>Branch name</code> field (<code>StartThreadInput.branch_name</code>, placeholder “Leave blank to generate one name”, "
    "helper “Same branch name is cut across every chosen repository”, and an inline <code>409 invalid</code> error state when "
    "already used in a chosen repository), repository checklist with <code>Select all</code> / <code>Select none</code>, and "
    "optional base branch. Names, paths and branches in the frame are samples. Pass 492 (#2929).</p>"
)

NEW_P = (
    "<p>Planned (#2929): multi-repo <code>NewThreadDialog</code> (<code>t3gap-repos-new-thread</code>) with the optional shared "
    "<code>Branch name</code> field (<code>StartThreadInput.branch_name</code>, placeholder “Leave blank to generate one name”, "
    "helper “Same branch name is cut across every chosen repository”, and an inline <code>400 CoreError::Invalid</code> error "
    "state per <code>docs/multi-repo.md:376</code> when a branch name is invalid or already used in a chosen repository), "
    "repository checklist with <code>Select all</code> / <code>Select none</code>, and per-repository base-branch "
    "<code>&lt;select&gt;</code> dropdowns (replacing the single shared base-branch input). "
    f"Names, paths and branches in the frame are samples. Pass 492 (#2929). {PIN}</p>"
)

OLD_SHARED_BASE = (
    '<div class="fld"><label>Start from this branch where a repository has it</label>'
    '<div class="inp"><span class="fph">Each repository’s default branch</span></div></div>'
)

OLD_STAGE2_CAP = '<div class="cap">Inline <code>409 invalid</code> error · branch name already used in a chosen repository</div>'
NEW_STAGE2_CAP = '<div class="cap">Inline <code>400 CoreError::Invalid</code> error · branch name invalid or already used in a chosen repository</div>'

OLD_STAGE2_ERR = (
    '<p class="sc-err" role="alert">Branch “fix/login” is already used in orbyn-planner (409 invalid). '
    "Choose another name or leave blank; nothing was created.</p>"
)
NEW_STAGE2_ERR = (
    '<p class="sc-err" role="alert">Branch “fix/login” is already used in orbyn-planner (400 CoreError::Invalid). '
    "Choose another name or leave blank; nothing was created.</p>"
)


def update_section(s):
    assert '<h2>New thread: pick repositories and branch name<span class="sbb-label">Planned</span></h2>' in s
    s = rep(s, OLD_P, NEW_P)
    s = rep_all(s, build_old_repo_list(), build_new_repo_list(), 2)
    s = rep_all(s, OLD_SHARED_BASE, "", 2)
    s = rep(s, OLD_STAGE2_CAP, NEW_STAGE2_CAP)
    s = rep(s, OLD_STAGE2_ERR, NEW_STAGE2_ERR)

    assert "409" not in s, "unexpected 409 remaining in section"
    assert "Start from this branch" not in s, "unexpected shared base branch remaining in section"
    assert s.count("400 CoreError::Invalid") == 4, s.count("400 CoreError::Invalid")
    assert s.count('aria-label="Base branch for ') == 6, s.count('aria-label="Base branch for ')
    return s


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN in t2:
        print("Pass 497: already applied (0 changes)")
        sys.exit(0)

    t2 = edit_doc(t2, TARGET_ID, update_section)

    assert t2.count(PIN) == 1, (PIN, t2.count(PIN))

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate section ids"
    assert bal(t2) == 0, ("document tag imbalance", bal(t2))

    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print(f"Pass 497 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
