"""Planner Designs: Settings > Tags copy matches the code.
Delete hides a tag (tasks keep it underneath); Restore puts it back on its tasks; purged after 30 days.
Idempotent. Run from the repo root."""
import re, sys
P = 'artifacts/planner-designs.html'
s = open(P).read()
if 'Deleting a tag hides it. You can restore it for 30 days.' in s:
    sys.exit(0)
OLD = 'Deleting a tag takes it off its tasks. The tasks stay.'
NEW = 'Deleting a tag hides it. You can restore it for 30 days.'
s = s.replace(OLD, NEW)
LINE = '<span class="t3" style="font-size:12.5px">Restoring a tag puts it back on its tasks. Deleted tags are kept for 30 days.</span>'
for sid in ('p-set-tags', 'p-set-tags-restored'):
    a = s.index('<section id="%s"' % sid)
    b = s.index('</section>', a)
    seg = s[a:b]
    k = seg.rindex('Restore</span></b></div></div>') + len('Restore</span></b></div></div>')
    seg = seg[:k] + LINE + seg[k:]
    s = s[:a] + seg + s[b:]
s = s.replace('Delete takes the tag off its tasks and keeps the tasks; it asks nothing more because nothing is lost.',
              'Delete only hides the tag; its tasks keep it underneath and nothing is lost, so it asks nothing more. After 30 days a deleted tag is removed for good and its tasks lose it.')
s = s.replace('Restore brings one back to the list.', 'Restore brings one back to the list and puts it back on the same tasks.')
open(P, 'w').write(s)
