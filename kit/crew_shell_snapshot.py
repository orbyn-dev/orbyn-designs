#!/usr/bin/env python3
"""Crew shell snapshot: copies the two parts of artifacts/engineer-designs.html that Crew builds on into
kit/crew_shell_pinned.html, so a Crew rebuild never depends on a moving Engineer file.

kit/crew.py reads the shell (title row, sidebar, thread column) from the section id="shell-console" and the theme script
from the end of the page. Nothing else of the Engineer file is used: the page head is kit/crew_head_pinned.html.

Resync Crew with the Engineer shell (after an Engineer PR changed the sidebar, the composer or the title row):
  python3 kit/crew_shell_snapshot.py [--ref <git ref>]   # default: the working-tree artifacts/engineer-designs.html
  python3 kit/crew.py                                    # rebuilds artifacts/crew-designs.html
Both steps are idempotent: a second run writes the same bytes.
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = "artifacts/engineer-designs.html"
OUT = os.path.join(HERE, "crew_shell_pinned.html")

ref = sys.argv[sys.argv.index("--ref") + 1] if "--ref" in sys.argv else None
if ref:
    eng = subprocess.check_output(["git", "-C", ROOT, "show", "%s:%s" % (ref, SRC)]).decode("utf-8")
    at = subprocess.check_output(["git", "-C", ROOT, "log", "-1", "--format=%h", ref, "--", SRC]).decode().strip()
else:
    eng = open(os.path.join(ROOT, SRC), encoding="utf-8").read()
    at = subprocess.check_output(["git", "-C", ROOT, "log", "-1", "--format=%h", "--", SRC]).decode().strip()

m = re.search(r'<section id="shell-console">.*?</section>', eng, re.S)
if m is None or eng.rfind("<script>") < 0:
    sys.exit("shell-console section or theme script not found")
out = ("<!-- Crew shell snapshot of %s as of %s: section shell-console and the theme script. Written by kit/crew_shell_snapshot.py. -->\n"
       % (SRC, at) + m.group(0) + "\n" + eng[eng.rfind("<script>"):])
open(OUT, "w", encoding="utf-8").write(out)
print("wrote", OUT, len(out), "bytes from", SRC, "at", at)
