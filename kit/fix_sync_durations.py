"""Durations: "1 h" / "30 min" for event lengths and relative times in Planner, Notes and Account; compact 1h/3h/4.2s only for thread ages and run times (Engineering, Studio). Rule is stated in Components, time-duration."""
import glob
for p in ['artifacts/planner-designs.html'] + glob.glob('kit/planner*.py'):
    s = open(p, encoding='utf-8').read(); o = s
    s = s.replace('Refreshed 1h ago', 'Refreshed 1 h ago')
    if s != o:
        open(p, 'w', encoding='utf-8').write(s); print('changed', p)
