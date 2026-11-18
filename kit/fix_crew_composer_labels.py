"""Composer control labels (2026-11-18, pass 15, Crew side). Executed by crew.py (exec in its namespace, after fix_crew_pass_14a.py, before build());
reuses _cs_sub (fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and how many copies of it
there are, so a second run writes the same bytes.

Ruling (Products Research, final): the app's .composer-control (web/src/styles/model-picker.css, read only, origin/main) is color var(--color-muted) at full opacity;
opacity 0.6 applies only to :disabled. In ComposerBar.tsx the model picker, the effort trigger and the access button are disabled={busy}, and busy is
thread.active_run !== null (Composer.tsx), and the run state awaiting_approval is an active run (generated/RunState.ts). So pickers are disabled while the thread is running or
waiting, and full colour on an idle thread.
Every Crew frame with a composer draws the thread of a turn in progress (Working, or Waiting for you under an approval), so its 43 composers (129 pickers) are drawn at .6 and
that is right: 28 end in Stop, 15 (the tag-* frames) hold a draft with a Send button on a Working thread. None is idle, so none is changed; this script asserts it (an idle
thread with .6 pickers fails the build). Service-down frames are not Crew frames. The frames stay at .6 on purpose.

C  contract-changed listed 3 consumers; contract-consumers lists 4 (codex's redirect tests, the web client, the docs example, the mobile app). The Who is affected list now has
   the same four, in the same order and with the same names; the window is 800 px tall so the fourth row is not cut off. The docs example is a stale check like the other two;
   the mobile app stays "Unverified, not told".
"""
_CL15 = {"composer": [], "consumers": []}
_CL15_DIM = '<span class="pick" style="opacity:.6">'
_CL15_RUNNING = re.compile(r"(Working|Running|Waiting for you|Needs you|Waiting \u00b7|Compacting)")

# ---- every composer drawn at .6 is on a running or waiting thread (disabled in the app), so none is un-dimmed
_n_comp = _n_lab = _n_stop = 0
for _g, _i, _t, _d, _s in SECTIONS:
    if _CL15_DIM not in _s:
        continue
    assert _CL15_RUNNING.search(re.sub(r"<[^>]+>", "|", _s)), ("fix_crew_composer_labels", "pickers at .6 on an idle thread", _i)
    _n_comp += _s.count('<div class="ecomp')
    _n_lab += _s.count(_CL15_DIM)
    _n_stop += _s.count('aria-label="Stop"')
    _CL15["composer"].append(_i)
assert (len(_CL15["composer"]), _n_comp, _n_lab, _n_stop) == (43, 43, 129, 28), ("fix_crew_composer_labels", len(_CL15["composer"]), _n_comp, _n_lab, _n_stop)

# ---- C. contract-changed lists the four consumers of contract-consumers, in the same order
_CL15_DOCS = ('<div class="clm"><span class="cmi cold"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg></span><div class="cmt"><b>The docs example matches the contract.</b>'
              '<span class="cme">Contract check · ran on v1 · now stale</span><span class="cmn ">Generated for “Update docs/login.md”. Its worker was told at 14:51.</span></div>'
              '<div class="cms"><span class="st neutral"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>Stale</span></div>'
              '<span class="cmp"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></div>')
_CL15_MOBILE = '<div class="clm cunv"><span class="cmi cunv"></span><div class="cmt"><b>The mobile app reads next from another field.</b>'
_cs_sub("contract-changed", "<span>3 consumers · told automatically at 14:51</span>", "<span>4 consumers · told automatically at 14:51</span>")
_cs_sub("contract-changed", _CL15_MOBILE, _CL15_DOCS + _CL15_MOBILE)
# the fourth row makes the list one row taller (81 px): the window is 800 px tall, as other Crew frames that need more room are (780 to 860)
_cs_sub("contract-changed", '<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:800px">')
_CL15["consumers"].append("contract-changed")
assert [_b for _b in re.findall(r"<b>([^<]*)</b><span class=\"cm[en]", _tb_get("contract-changed", "s"))] == \
       [_b for _b in re.findall(r"<b>([^<]*)</b><span class=\"cm[en]", _tb_get("contract-consumers", "s"))]   # same names, same order

print("composer labels 15: composers at .6 kept", _n_comp, "(", _n_lab, "pickers; Stop", _n_stop, "), un-dimmed 0; contract-changed consumers:", len(_CL15["consumers"]))
