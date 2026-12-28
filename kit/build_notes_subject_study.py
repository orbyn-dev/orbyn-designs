#!/usr/bin/env python3
"""Build artifacts/notes-subject-study.html: the Planned Study screens for one subject or all of them.

Shares the shell and components of kit/build_notes_subjects.py.

Usage: python3 kit/build_notes_subject_study.py
Run it again after notes-designs.html changes.
"""
import os
import re

import notes_subject_study_builder as builder
import notes_subject_study_exam as exam
import notes_subject_study_home as home
import notes_subject_study_take as take
import notes_subjects_create as create
import notes_subjects_graph as graph
import notes_subjects_space as space
from notes_subjects_lib import CSS, EXTRA_ICONS, ROOT, base_parts, esc

OUT = os.path.join(ROOT, "artifacts", "notes-subject-study.html")
SHARED = [graph, create, space]
GROUPS = [("Study home", home), ("Quiz builder", builder), ("Taking a quiz", take), ("Flashcards and mock exam", exam)]


def main():
    fonts, base_css, symbols, script = base_parts()
    css = [CSS] + [m.CSS for m in SHARED]
    body, toc = [], []
    for group, module in GROUPS:
        css.append(module.CSS)
        body.append(f'<p class="group-h">{group}</p>')
        for section in module.frames():
            fid, title = re.match(r'<section id="([^"]+)"><h2>(.*?)</h2>', section).groups()
            toc.append(f'<a href="#{fid}">{title}</a>')
            body.append(section)
    page = "\n".join([
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>Orbyn Notes · Subject study</title>\n{fonts}",
        f"<style>{base_css}</style>",
        f"<style>{''.join(css)}</style>\n</head>\n<body>",
        f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{symbols}{EXTRA_ICONS}</svg>',
        '<div class="wrap">\n<header><div><h1>Subject study</h1>',
        f'<p class="lede">{esc("Planned, not built. Study for one subject: today, quizzes built from your own material and mock exams. Sample data is fictional and no AI runs here.")}</p>',
        f'<nav class="toc" aria-label="Screens">{"".join(toc)}</nav></div>',
        '<div class="seg"><span>Theme</span><div role="group" aria-label="Theme" id="th"><button type="button" data-v="light">Light</button>'
        '<button type="button" data-v="dark">Dark</button><button type="button" data-v="dim">Dim</button></div></div></header>',
        *body,
        '<p class="note">Desktop windows are drawn 1160px wide, phones 390 by 780. Card review and its four grades stay as drawn in Orbyn Notes Designs.</p>\n</div>',
        script, "</body>\n</html>\n"])
    for bad in ("localhost", "/Users/", "H:\\", "claude.ai/artifact"):
        assert bad not in page, f"page contains {bad!r}"
    open(OUT, "w", encoding="utf-8", newline="\n").write(page)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {sum(s.startswith('<section') for s in body)} frames, {len(page.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
