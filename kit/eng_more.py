"""Builds out/eng_more.json and out/eng_more.html: more Engineering side panel, thread, terminal and phone states."""
import json
from eng_more_lib import *
import eng_more_a as A
import eng_more_b as Bm

groups = [("Side panel, every state", A.S), ("Threads, every state", Bm.T), ("Terminal, every state", Bm.X), ("Phone, more", Bm.P)]
ids = [s[0] for _, ss in groups for s in ss]
assert len(ids) == len(set(ids)), "duplicate ids"
assert not (set(ids) & EXISTING_IDS), set(ids) & EXISTING_IDS
assert all(i.startswith("x-") for i in ids)
for _, ss in groups:
    for s in ss:
        assert len(s[3]) > 200, s[0]

body = "".join('<p class="group-h">%s</p>' % g + "".join(section(*s) for s in ss) for g, ss in groups)
toc = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for g, ss in groups for s in ss)
count = len(ids)
json.dump({"body": body, "toc": toc, "count": count, "css": EXTRA}, open(ROOT + "/out/eng_more.json", "w"))
open(ROOT + "/out/eng_more.html", "w", encoding="utf-8").write("<!doctype html><meta charset=\"utf-8\">" + page("Engineering states, more", "Side panel tabs, threads, terminal and phone: every remaining state.", groups,
                                                  "Preview only. Sample data.", extra_css=EXTRA))
print("ok", count)
for _, ss in groups:
    print(_, len(ss))
