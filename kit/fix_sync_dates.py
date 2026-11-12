"""Weekdays that were wrong for 2026 (3 Nov is a Tuesday, 5 May a Tuesday, 7 Nov and 14 Nov Saturdays)."""
FIX = {'notes': [('Mon 5 May', 'Tue 5 May'), ('Mon 3 Nov', 'Tue 3 Nov'), ('Friday 14 Nov', 'Saturday 14 Nov')],
       'account': [('Fri 7 Nov', 'Sat 7 Nov')]}
for f, pairs in FIX.items():
    p = 'artifacts/%s-designs.html' % f
    s = open(p, encoding='utf-8').read(); o = s
    for a, b in pairs:
        s = s.replace(a, b)
    if s != o:
        open(p, 'w', encoding='utf-8').write(s); print('changed', p)
