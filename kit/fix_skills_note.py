"""Engineer Designs: t-skills-no-match records the category rule (Orbyn Engineering 2 question, 2026-11-08).
Text only. Idempotent: does nothing if the rule is already there. Run from the repo root."""
import sys
P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'keeps the category' in s:
    sys.exit(0)
old = 'Clear search puts the whole library back.</p>'
new = ('Clear search puts the whole library back. With a category selected the line reads “No skills match “{query}” in {Category}”. '
       'Clear search clears only the text and keeps the category. A category with no skills and no query reads “No skills in {Category}” with no button.</p>')
a = s.index('<section id="t-skills-no-match"')
i = s.index(old, a)
s = s[:i] + new + s[i+len(old):]
open(P, 'w').write(s)
