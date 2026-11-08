"""Engineer Designs: Skills library uses the real six categories, clamps card descriptions to two lines,
adds t-skills-empty and t-skills-no-match (Orbyn Engineering 2 review of the Skills page, 2026-11-08).
Categories and descriptions come from skills/catalog.json and each SKILL.md in orbyn-engineering.
Idempotent: does nothing if t-skills-empty is already present. Run from the repo root."""
import re, sys
P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="t-skills-empty"' in s:
    sys.exit(0)

CATS = ["Workflow and planning", "Engineering practice", "Fullstack contracts and delivery",
        "Product design", "Social content and visuals", "Artifact investigation and REA maintenance"]
CARDS = [  # name, category, description (SKILL.md frontmatter), chip
 ("orbyn-workflow", "Workflow and planning", "Route engineering work through investigation, design, implementation and verification, including open-source contribution intake and bounded PR feedback/CI iteration. Follow the consuming project's instructions.", None),
 ("architect", "Engineering practice", "Design data shapes, interfaces, ownership, statecharts and module boundaries for substantive features or refactors; use for lifecycle rules, code organization, vertical modules and shared-code extraction.", None),
 ("tdd", "Engineering practice", "Design focused contract tests, failing-before regressions or verification of critical properties; use for requested TDD, model checking and verification drift, with practical boundaries and explicit evidence limits.", None),
 ("orbyn-security-audit", "Fullstack contracts and delivery", "Threat-model a design or sensitive feature, or run an explicitly requested local source audit, read-only, with path:line evidence and independent validation; also verify a patched finding.", None),
 ("stack-diagram", "Product design", "Turn a described stack into an architecture diagram as self-contained HTML, PNG or TSX, with grouped nodes and three edge kinds. Use architect for system design and state or lifecycle diagrams.", None),
 ("reflect", "Workflow and planning", "Remember, find, classify, correct or forget explicitly authorized local engineering memory; reflect on current-task evidence and propose bounded improvements to existing skill owners.", None),
 ("orbyn-ui-design", "Product design", "Design, implement, or review product UI and UX across web, desktop, and mobile: task flows, concise copy, responsive layouts, overlays, and AI interactions. Use for visible product flows; not backend-only work.", None),
 ("planner-release", None, "This project’s release checklist: version bump, changelog, tag and the checks to run before publishing.", "project"),
 ("orbyn-upstream-review", "Workflow and planning", "Review freshness and changes in external skills, source code or research references; keep downloads in ignored orbyn-references, compare pinned revisions and selectively adapt existing owners.", "update"),
]
TDD_FULL = CARDS[2][2]

def chip(kind):
    if kind == "project": return '<span class="st beta">Project</span>'
    if kind == "update": return '<span class="st info"><i class="sd"></i>Update ready</span>'
    return '<span class="st neutral">Built in</span>'
def card(n, cat, d, kind):
    meta = '<div style="margin-top:auto;display:flex;gap:6px;align-items:center">%s%s</div>' % (
        chip(kind), '<span class="t3" style="font-size:11.5px">%s</span>' % cat if cat else '')
    return '<div class="skc"><b>%s</b><span class="skd">%s</span>%s</div>' % (n, d.replace("'", "’"), meta)

# CSS: two-line clamp
s = s.replace('.skc b{', '.skc .skd{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}\n.skc b{', 1)

a = s.index('<section id="t-skills"'); b = s.index('</section>', a) + 10
sec = s[a:b]
pills = '<span class="pill on">All</span>' + ''.join('<span class="pill">%s</span>' % c for c in CATS)
SEARCH = '<span class="pill" style="margin-left:auto"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>Search skills</span>'
FILT = '<div class="filters" style="flex-wrap:wrap;row-gap:6px">%s%s</div>'
new = re.sub(r'<div class="filters">.*?</div><div class="pad"', lambda m: (FILT % (pills, SEARCH)) + '<div class="pad"', sec, count=1, flags=re.S)
new = re.sub(r'<div class="skl">.*?</div></div></div></div></main>',
             lambda m: '<div class="skl">' + ''.join(card(*c) for c in CARDS) + '</div></div></main>', new, count=1, flags=re.S)
new = new.replace('<p>The 39 built-in skills and this project’s own, with no setup.</p>',
  '<p>The 39 built-in skills and this project’s own, with no setup. Filters are the six categories the skills library itself defines; project skills have no category and show under All. Descriptions stop at two lines; the full text is on the skill’s own page.</p>', 1)
s = s[:a] + new + s[b:]

# empty library
def clone(sec_html, sid, title, para):
    x = re.sub(r'id="t-skills"', 'id="%s"' % sid, sec_html, count=1)
    x = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>%s</h2><p>%s</p>' % (title, para), x, count=1)
    return x
base = s[s.index('<section id="t-skills"'):s.index('</section>', s.index('<section id="t-skills"')) + 10]
base = base.replace('<span class="n">39</span>', '')
head_only = re.sub(r'<span class="sub">[^<]*</span>', '', base, count=1)
empty = clone(head_only, 't-skills-empty', 'Skills library · Empty',
  'No workspace is open, or the library returned no skills. The count, the category filters and the grid are hidden; the header stays so the page still reads as Skills.')
empty = re.sub(r'<div class="filters".*?</div><div class="pad" style="padding-top:0">.*?</div></main>',
  '<div class="pad"><div style="display:flex;flex-direction:column;align-items:flex-start;gap:8px;padding:40px 0"><span style="color:var(--t3)"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg></span><span class="t3">No skills in this workspace yet.</span></div></div></main>',
  empty, count=1, flags=re.S)
# no match
nm = clone(base, 't-skills-no-match', 'Skills library · No match',
  'A search that matches nothing keeps the filters and says what was searched, in the same pattern as No files match “migrations”. Clear search puts the whole library back.')
nm = nm.replace(SEARCH, '<span class="field" style="height:28px;border-radius:9px;gap:8px;width:220px;margin-left:auto;display:flex;align-items:center"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg><span class="mono" style="color:var(--t1)">migrations</span></span>', 1)
nm = re.sub(r'<div class="pad" style="padding-top:0">.*?</div></main>',
  '<div class="pad" style="padding-top:0"><div style="display:flex;flex-direction:column;align-items:flex-start;gap:8px;padding:40px 0"><span style="color:var(--t3)"><svg class="ic" aria-hidden="true"><use href="#i-search"/></svg></span><b style="font-weight:500;font-size:15px">No skills match “migrations”</b><span class="t3">Try a skill name or a word from what it does.</span><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg>Clear search</span></div></div></main>',
  nm, count=1, flags=re.S)
nm = nm.replace('39 built in · 2 from this project', '0 of 41', 1)
i = s.index('</section>', s.index('<section id="t-skills"')) + 10
s = s[:i] + empty + nm + s[i:]

# detail: full text, category in sub
s = re.sub(r'(<section id="t-skill".*?)Designs focused contract tests and failing-before regressions\. Used when you ask for TDD, model checking or verification drift\.',
           lambda m: m.group(1) + TDD_FULL.replace("'", "’"), s, count=1, flags=re.S)
s = s.replace('<span class="sub">Built in · v2026.11 · MIT</span>', '<span class="sub">Built in · Engineering practice · v2026.11 · MIT</span>', 1)
s = s.replace('<section id="t-skill"><h2>A skill in detail</h2><p>', '<section id="t-skill"><h2>A skill in detail</h2><p>The full description, never clamped. ', 1)

# TOC
s = s.replace('<a href="#t-skills">Skills library</a>', '<a href="#t-skills">Skills library</a><a href="#t-skills-empty">Skills library · Empty</a><a href="#t-skills-no-match">Skills library · No match</a>', 1)
n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w').write(s)
print('sections', n)
