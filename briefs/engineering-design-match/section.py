"""Print one screen's <section> HTML from the Engineer Designs source: python3 section.py <id> [more ids]."""
import re, sys, pathlib
src = (pathlib.Path(__file__).resolve().parents[2] / "artifacts" / "native-gpui-designs.html").read_text()
for sid in sys.argv[1:]:
    m = re.search(r'<section[^>]*id="%s"' % re.escape(sid), src)
    if not m:
        print(f"!! no section {sid}"); continue
    start, depth, i = m.start(), 0, m.start()
    for t in re.finditer(r'<(/?)section\b', src[start:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            end = start + t.end() + src[start + t.end():].find('>') + 1
            break
    print(f"===== {sid} =====\n" + src[start:end])
