"""Same concept, same name: Notes Settings "Sync and devices" becomes "Sync"; devices and protection are managed once, in Account › Devices and Protection."""
import re
p = 'artifacts/notes-designs.html'
s = open(p, encoding='utf-8').read(); o = s
s = s.replace('Settings: Sync and devices', 'Settings: Sync')
s = s.replace('</use></svg>Sync and devices</div>', '</use></svg>Sync</div>')
s = s.replace('#i-refresh"/></svg>Sync and devices</div>', '#i-refresh"/></svg>Sync</div>')
m = re.search(r'<section[^>]*\bid="settings-sync"[^>]*>.*?</section>', s, re.S)
t = m.group(0); n = t
n = n.replace('<h2>Settings: Sync and devices</h2>', '<h2>Settings: Sync</h2>').replace('<h2>Settings: Sync and devices', '<h2>Settings: Sync')
n = n.replace('<h3>Sync and devices</h3>', '<h3>Sync</h3>')
n = n.replace('Devices, their state and the protection level.', 'Sync state and what waits to sync. Devices and the protection level are managed once, in your Orbyn account (Account › Devices and Protection), so this page links there instead of repeating them.')
a = n.find('<div class="tbl"')
b = n.find('<div class="srow"><div class="lab2"><b>Sync on mobile data')
if a >= 0 and b > a:
    n = n[:a] + '<div class="srow"><div class="lab2"><b>Devices</b><small>3 devices: This Mac, Sam’s iPhone, Web · Safari</small></div><span class="ghost">Open account</span></div>' + n[b:]
n = n.replace('<span class="ghost">Change</span></div></div></main>', '<span class="ghost">Open account</span></div></div></main>')
s = s.replace(t, n)
if s != o:
    open(p, 'w', encoding='utf-8').write(s); print('changed', p)
