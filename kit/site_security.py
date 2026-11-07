from kit import *

ROWS = [
 ("Who holds the keys", f"Your trusted devices. A recovery copy in Orbyn’s key service, kept in hardware security modules, is {status('Planned','planned',False)}", "Only your trusted devices"),
 ("Can Orbyn read your data?", f"Not today: the key service is not built, so Orbyn holds no copy of your keys. When Standard’s recovery copy ships, Orbyn will technically be able to read your data, for account recovery and server features such as reminder email, and staff access will need approval and be logged. {status('Planned','planned',False)}", 'No<sup><a href="#sec-backups">1</a></sup>'),
 ("You lose every device", f"Recover with your email, a trusted phone number and a waiting period. Account recovery is {status('Planned','planned',False)}", "Your recovery key or a recovery contact. Without them, the data is lost."),
 ("Adding a device", "Sign in, then approve with a code on a trusted device", "The same. The keys come from a trusted device, your recovery key or a recovery contact."),
 ("On the web", "Works after sign-in", "Off by default. Each sign-in is approved on a trusted device and lasts one hour."),
 ("Reminders", f"On the device today. Server push and email reminders are {status('Planned','planned',False)}", f"On the device. Phone push, which says only when, is {status('Planned','planned',False)}"),
 ("Search", "On the device", "On the device"),
 ("Shared lists and projects", "Standard", "End-to-end when everyone sharing uses Advanced"),
 ("Calendars other apps use", "Standard", "Standard, so calendar apps and invitations keep working"),
]
SEES = ["Your email address", "Your devices", "Record ids and versions", "Record sizes", "When records change", "Which push provider your phone uses (Apple or Google), and when a wake-up is sent", "That an account was deleted, and on what day, for 400 days"]
STEPS = [
 ("Saved on the device", "A new task is saved in the device’s own database at once, so it works with no signal."),
 ("Encrypted before it leaves", "The device encrypts the record with its own key before uploading it."),
 ("Stored as ciphertext", "The server keeps a new encrypted version and tells your other devices something changed, without saying what."),
 ("Decrypted on your devices", "Each device fetches the change and decrypts it. If two devices edited the same thing, they merge field by field."),
]
ENGINE = [
 ("Device side", "Encryption, keychain, sync client and planner rules", "MIT or Apache-2.0", "Anyone can read and audit the code that encrypts your data."),
 ("Server side", "Record store, key service, accounts and push", "AGPL-3.0", "Self-hosting stays free; a company running it as a service must publish its changes."),
]

def table():
    head = '<div class="sec-row sec-head"><span></span><span>Standard <span class="t4">(default)</span></span><span>Advanced</span></div>'
    rows = "".join(f'<div class="sec-row"><b>{a}</b><span>{b}</span><span>{c}</span></div>' for a, b, c in ROWS)
    note = '<p id="sec-backups" class="sec-limit"><sup>1</sup> Switching from Standard to Advanced deletes Orbyn’s copy of your keys at once. Server backups made before the switch may keep a copy until the keys are rotated, which is Planned. An account that starts on Advanced never had a server copy.</p>'
    return f'<div class="sec-table">{head}{rows}</div>{note}'

def flow():
    dev = "".join(f'<div class="sec-dev">{ic(i)}<b>{n}</b><small>Keeps everything · works offline</small></div>' for i, n in [("phone","Phone"),("laptop","Computer"),("globe","Browser")])
    return f'''<div class="sec-flow"><div class="sec-devs">{dev}</div>
<div class="sec-arrow"><span class="mono t3">encrypted records only</span></div>
<div class="sec-srv">{ic("lock")}<div><b>Orbyn servers</b><small>Store encrypted records and wake your devices when something changes</small></div></div></div>'''

def report(mode="final"):
    return (f'<div class="sec-sec"><h5>Report a security issue</h5><p>Found something that could put people’s data at risk? Please tell us privately before sharing it anywhere else.</p>'
            f'<div class="sec-card" style="flex-direction:row;align-items:center;gap:14px">{ic("shield", sm=False)}<div style="display:flex;flex-direction:column;gap:4px;flex:1;min-width:0">'
            f'<span class="t2">Email the details. Only the maintainers read this inbox.</span><span class="mono t1" style="font-size:12.5px">hello@orbyn.dev</span></div>{ghost("Copy address", "copy")}</div>'
            f'<span class="t3" style="font-size:12.5px">For a problem in the code, you can also <span class="link">report it privately on GitHub</span>.</span></div>')

def body(phone=False, rmode="github"):
    steps = "".join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in STEPS)
    sees = "".join(f'<li>{ic("eye")}{s}</li>' for s in SEES)
    eng = "".join(f'<div class="sec-card"><b>{a}</b><span class="t3">{b}</span><span class="mono" style="font-size:11.5px">{c}</span><span class="t2">{d}</span></div>' for a, b, c, d in ENGINE)
    return f'''<div class="sec-page{" ph" if phone else ""}">
<div class="sec-hero">{status("Building","info")}<h4>How Orbyn protects your data</h4><p>This is how Orbyn is being built. Nothing has launched yet, and details may change before it does.</p></div>
<div class="sec-sec"><h5>Every device keeps everything</h5><p>Each phone, computer and browser keeps a full copy and works offline. Changes reach your other devices as soon as they’re online. You can export everything at any time.</p>{flow()}</div>
<div class="sec-sec"><h5>Encrypted on your device before upload</h5><p>Under both protection levels, records are encrypted before they leave your device.</p><ol class="sec-steps">{steps}</ol></div>
<div class="sec-sec"><h5>Standard or Advanced protection</h5><p>Every account has one of two levels. Sync and the apps work the same in both; what changes is who can hold the keys. Advanced will be in every paid plan.</p>{table()}</div>
<div class="sec-sec"><h5>Recovery key and recovery contacts</h5><div class="sec-two"><div class="sec-card"><b>{ic("key")} Recovery key</b><span class="t2">A long code only you keep. With Advanced, it is one of the only ways back in if you lose every device.</span></div><div class="sec-card"><b>{ic("users")} Recovery contact</b><span class="t2">Someone you trust can confirm it’s you. They can’t see your data.</span></div></div><p class="t3" style="font-size:12.5px">Turning on Advanced needs a recovery key or a recovery contact first. Orbyn then deletes its copy of your keys.</p></div>
<div class="sec-sec"><h5>What Orbyn can always see</h5><p>Under both levels, the servers need a little information to sync and run your account:</p><ul class="sec-sees">{sees}</ul><p class="t3" style="font-size:12.5px">Never the content of your tasks, notes, films or code under Advanced. Wake-ups carry no content: Apple or Google learns only that a wake-up went to a device, and when, never what changed. After an account is deleted, Orbyn keeps a record that it was deleted and the day. That record holds no email and no content, and nothing in it names you.</p></div>
<div class="sec-sec"><h5>An engine you can audit</h5><p>The engine under every Orbyn app is being built in the open, so the privacy claims can be checked rather than trusted.</p><div class="sec-two">{eng}</div><p class="t3" style="font-size:12.5px">Licences as planned; the licence files land in the repository before release.</p></div>
{report(rmode)}
</div>'''

CSS = """
.sec-page{padding:8px 40px 36px;display:flex;flex-direction:column;gap:30px;max-width:900px}
.sec-hero{display:flex;flex-direction:column;gap:10px;align-items:flex-start;padding-top:20px}
.sec-hero h4{margin:0;font-size:38px;font-weight:500;letter-spacing:-.03em;color:var(--t1);line-height:1.1}
.sec-hero p{margin:0;color:var(--t3);font-size:15px;max-width:56ch}
.sec-sec{display:flex;flex-direction:column;gap:10px}
.sec-sec h5{margin:0;font-size:19px;font-weight:500;letter-spacing:-.01em;color:var(--t1)}
.sec-sec>p{margin:0;color:var(--t2);font-size:13.5px;line-height:1.6;max-width:68ch}
.sec-flow{display:flex;flex-direction:column;align-items:stretch;gap:8px;background:var(--main);border-radius:14px;padding:14px}
.sec-devs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.sec-dev{display:flex;flex-direction:column;gap:2px;background:var(--raise);border-radius:10px;padding:10px 12px;color:var(--t1)}
.sec-dev b{font-weight:500}.sec-dev small{color:var(--t3);font-size:11.5px}
.sec-arrow{display:flex;justify-content:center;position:relative;height:26px;align-items:center}
.sec-arrow::before{content:"";position:absolute;left:50%;top:0;bottom:0;border-left:1.5px dashed var(--line2)}
.sec-arrow span{background:var(--main);padding:0 8px;position:relative;font-size:11px}
.sec-srv{display:flex;gap:10px;align-items:center;background:var(--raise);border-radius:10px;padding:10px 12px;color:var(--t1)}
.sec-srv b{font-weight:500;display:block}.sec-srv small{color:var(--t3);font-size:11.5px}
.sec-steps{margin:0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;counter-reset:s}
.sec-steps li{background:var(--main);border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:4px;counter-increment:s;font-size:12.5px;color:var(--t2);line-height:1.5}
.sec-steps li::before{content:counter(s);font-family:var(--mono);font-size:11px;color:var(--t4)}
.sec-steps b{font-weight:500;color:var(--t1)}
.sec-limit{margin:10px 0 0;font-size:12.5px;line-height:1.6;color:var(--t2);max-width:68ch;background:var(--main);border-radius:12px;padding:10px 14px}.sec-limit sup{color:var(--t3)}.sec-row sup a{color:var(--t3);text-decoration:none}
.sec-table{background:var(--main);border-radius:14px;padding:4px 14px;font-size:12.5px}
.sec-row{display:grid;grid-template-columns:180px minmax(0,1fr) minmax(0,1fr);gap:16px;padding:9px 0;border-top:1px solid var(--line);color:var(--t2);line-height:1.5}
.sec-row:first-child{border-top:0}.sec-row b{font-weight:500;color:var(--t1)}
.sec-head{color:var(--t3);font-size:11.5px;font-weight:500}
.sec-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.sec-card{background:var(--main);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:6px;font-size:12.5px;line-height:1.5}
.sec-card b{font-weight:500;color:var(--t1);display:flex;gap:7px;align-items:center}
.sec-sees{margin:0;padding:0;list-style:none;display:flex;flex-wrap:wrap;gap:8px}
.sec-sees li{display:inline-flex;gap:7px;align-items:flex-start;min-height:30px;padding:6px 12px;border-radius:16px;background:var(--main);color:var(--t1);font-size:12.5px;line-height:1.4;max-width:100%}
.sec-sees li .ic{margin-top:2px}
.sec-page.ph{padding:6px 4px 24px;gap:22px}
.sec-page.ph .sec-hero h4{font-size:26px}.sec-page.ph .sec-hero p{font-size:13.5px}
.sec-page.ph .sec-devs,.sec-page.ph .sec-steps,.sec-page.ph .sec-two{grid-template-columns:minmax(0,1fr)}
.sec-page.ph .sec-sees{flex-direction:column;align-items:stretch}
.sec-page.ph .sec-row{grid-template-columns:minmax(0,1fr);gap:2px}
.sec-page.ph .sec-row span:nth-child(2)::before{content:"Standard · ";color:var(--t4)}
.sec-page.ph .sec-row span:nth-child(3)::before{content:"Advanced · ";color:var(--t4)}
.sec-page.ph .sec-head{display:none}
.phone.tallph{height:auto}
"""
