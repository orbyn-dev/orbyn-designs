#!/usr/bin/env python3
"""After a crew.py rebuild: keep the published page head (tokens, shared CSS) and add only the new rule(s) from this PR.
Usage: keep_main_head.py <main-file> <built-file> <css-to-append>"""
import sys
main, built, css = sys.argv[1], sys.argv[2], sys.argv[3]
m = open(main, encoding="utf-8").read()
b = open(built, encoding="utf-8").read()
cut_m = m.index('<div class="wrap">')
cut_b = b.index('<div class="wrap">')
head = m[:cut_m]
k = head.rindex("</style>")
if css not in head:
    head = head[:k] + css + head[k:]
open(built, "w", encoding="utf-8").write(head + b[cut_b:])
print("head kept from main; appended" if css else "head kept from main")
