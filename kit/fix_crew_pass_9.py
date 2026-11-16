"""Crew by-eye pass 9 (seed 20261117): the one non-background Crew defect found in the sample, fixed from the code.
Executed by crew.py (exec in its namespace, before build()); reuses _cs_sub. Idempotent: crew.py rebuilds the page from its sources and the edit asserts the text it replaces.

E. flow-empty-tasks: the sidebar Crew count read 4 beside "Needs you 0" and "0 tasks"; the count is the Needs you count (no item here), so it is not drawn.
The background-* and needsyou-background defects found by eye are fixed by #301 (kit/fix_crew_background_route.py), not here.
"""
_P9 = {}


# ---- E. flow-empty-tasks: no Needs you item, so no count
_cs_sub("flow-empty-tasks", '<span class="cwpv">Preview</span><span class="n">4</span></div>', '<span class="cwpv">Preview</span></div>')
_P9["E"] = ["flow-empty-tasks"]
