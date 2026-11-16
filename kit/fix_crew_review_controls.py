#!/usr/bin/env python3
"""Crew review controls for Engineering issue #450 (2026-11-16): two PROPOSED frames drawn by Luan (luannn010, designs PR #290):
lane-remove-reason (remove a required lane, a person with a reason, never a locked lane) and settings-acp-tier-editor (map engine to tier in Settings, CoreConfig::crew_tiers).
His branch edited artifacts/crew-designs.html by hand; crew.py rebuilds that file from its sources, so his markup is kept verbatim in kit/crew_review_controls_450.html and
kit/crew_review_controls_450.css and added here: CSS appended to the page CSS, the two sections inserted before join-remote, in the group of settings-crew.
Executed by crew.py (exec in its namespace, after fix_crew_approval_card.py, before build()). Idempotent: skipped when lane-remove-reason is already in SECTIONS.
"""
import re as _re_rc

if not any(_s[1] == "lane-remove-reason" for _s in SECTIONS):
    _rc_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else HERE
    _rc_css = open(os.path.join(HERE, "crew_review_controls_450.css"), encoding="utf-8").read()
    _rc_html = open(os.path.join(HERE, "crew_review_controls_450.html"), encoding="utf-8").read()
    CSS = CSS + _rc_css
    _rc_new = []
    for _m in _re_rc.finditer(r'<section id="([^"]+)"><h2>(.*?)</h2><p>(.*?)</p>(.*?)</section>(?=\n<section id=|\n*$)', _rc_html, _re_rc.S):
        _rc_new.append(_m.groups())
    assert [_x[0] for _x in _rc_new] == ["lane-remove-reason", "settings-acp-tier-editor"], [_x[0] for _x in _rc_new]
    _rc_at = [_s[1] for _s in SECTIONS].index("join-remote")
    _rc_group = SECTIONS[_rc_at - 1][0]
    for _k, (_id, _t, _d, _st) in enumerate(_rc_new):
        SECTIONS.insert(_rc_at + _k, (_rc_group, _id, _t, _d, _st))
