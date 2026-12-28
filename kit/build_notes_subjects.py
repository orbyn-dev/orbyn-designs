#!/usr/bin/env python3
"""Build artifacts/notes-subjects.html: the Planned subject screens for Orbyn Notes.

Frames use the app tokens, components, icons and theme switch of artifacts/notes-designs.html.

Usage: python3 kit/build_notes_subjects.py
Run it again after notes-designs.html changes.
"""
import os
import re

import notes_subjects_create as create
import notes_subjects_graph as graph
import notes_subjects_note as note
import notes_subjects_space as space
from notes_subjects_lib import CSS, EXTRA_ICONS, ROOT, base_parts, esc

OUT = os.path.join(ROOT, "artifacts", "notes-subjects.html")
GROUPS = [("Graph", graph), ("Details and new subject", create), ("One subject", space), ("New note", note)]


def main():
    fonts, base_css, symbols, script = base_parts()
    css, body, toc = [CSS], [], []
    for group, module in GROUPS:
        css.append(module.CSS)
        body.append(f'<p class="group-h">{group}</p>')
        for section in module.frames():
            fid, title = re.match(r'<section id="([^"]+)"><h2>(.*?)</h2>', section).groups()
            toc.append(f'<a href="#{fid}">{title}</a>')
            body.append(section)
    page = "\n".join([
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>Orbyn Notes · Subjects</title>\n{fonts}",
        f"<style>{base_css}</style>",
        f"<style>{''.join(css)}</style>\n</head>\n<body>",
        f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{symbols}{EXTRA_ICONS}</svg>',
        '<div class="wrap">\n<header><div><h1>Notes subjects</h1>',
        f'<p class="lede">{esc("Planned, not built. A subject keeps its notes, PDFs, links and homework together inside a workspace. Sample data is fictional.")}</p>',
        f'<nav class="toc" aria-label="Screens">{"".join(toc)}</nav></div>',
        '<div class="seg"><span>Theme</span><div role="group" aria-label="Theme" id="th"><button type="button" data-v="light">Light</button>'
        '<button type="button" data-v="dark">Dark</button><button type="button" data-v="dim">Dim</button></div></div></header>',
        *body,
        '<p class="note">Desktop windows are drawn 1160px wide, phones 390 by 780. Subject colours are the existing tag tokens: '
        'Biology green, Maths blue, History purple. Amber stays for “needs you” and red for failures.</p>\n</div>',
        script, "</body>\n</html>\n"])
    for bad in ("localhost", "/Users/", "H:\\", "claude.ai/artifact"):
        assert bad not in page, f"page contains {bad!r}"
    open(OUT, "w", encoding="utf-8", newline="\n").write(page)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {sum(s.startswith('<section') for s in body)} frames, {len(page.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
