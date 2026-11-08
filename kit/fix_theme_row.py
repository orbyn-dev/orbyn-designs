"""The beta app has a theme control: the Settings > Planning Dark theme row is not Planned (undoes that part of fix_beta_alignment)."""
import sys
PLN = '<span class="st planned"><i class="sd"></i>Planned</span>'
p = 'artifacts/planner-designs.html'
s = open(p, encoding='utf-8').read()
o = s
s = s.replace('<span>Dark theme</span><b>Dark · Dim ' + PLN + '</b>', '<span>Dark theme</span><b>Dark · Dim</b>')
s = s.replace('Working days, Day starts, the Defaults group and the Dark or Dim choice are Planned: drawn here, hidden in the beta app.',
              'Working days, Day starts and the Defaults group are Planned: drawn here, hidden in the beta app. The theme control (Dark or Dim) is in the beta.')
if s != o:
    open(p, 'w', encoding='utf-8').write(s); print('changed')
else:
    print('no change')
