"""Keep the published page head: after `python3 kit/crew.py`, put main's head (everything before <div class="wrap">) back in front of the rebuilt body.
usage: python3 kit/crew_keep_head.py <path to the previous crew-designs.html>
The rebuilt body (header, contents list, sections, note, script) is kept; the head (styles) is the previous file's, so a rebuild never drags newer Engineer styles into the Crew page."""
import sys
K = '<div class="wrap">'
prev = open(sys.argv[1], encoding="utf-8").read()
out = "artifacts/crew-designs.html"
new = open(out, encoding="utf-8").read()
open(out, "w", encoding="utf-8").write(prev[:prev.index(K)] + new[new.index(K):])
print("head kept from", sys.argv[1])
