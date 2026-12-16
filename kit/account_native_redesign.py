#!/usr/bin/env python3
"""Sync Account designs to the native redesign (U7).

1. Retire the older pre-journey Account portal frames that the interactive journey replaced,
   from artifacts/account-designs.html and its table of contents. Data protection and Turn on
   Advanced protection stay: the orbyn.dev previews are built from them.
2. Refresh the interactive journey to the shipped native Account shell and primitives:
   224px sidebar with the account identity, Delete account in the nav, native 32px buttons and
   24px page headings, and the page titles/copy from the app.
3. Update the page lede and briefs/account-journey.md to say what is current.

Run from the repository root: python3 kit/account_native_redesign.py
Idempotent: a second run reports nothing to change.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "artifacts", "account-designs.html")
BRIEF = os.path.join(ROOT, "briefs", "account-journey.md")

RETIRED = [
    "overview", "devices", "remove-device",
    "ar-reauth", "ar-reauth-checking", "ar-reauth-wrong-password", "ar-reauth-throttled",
    "ar-reauth-network", "ar-reauth-before-2fa-off",
    "ar-2fa-off", "ar-2fa-setup", "ar-2fa-setup-wrong-code", "ar-2fa-setup-expired",
    "ar-2fa-recovery-codes", "ar-2fa-on", "ar-2fa-turn-off", "ar-2fa-narrow",
    "ar-reauth-before-remove-device", "ar-reauth-before-signout-everywhere", "approve-sign-in",
    "recovery", "recover", "connected", "grant",
    "billing", "payment-failed", "family", "account-states",
]

LEDE_OLD = "The surfaces every Orbyn app shares: account.orbyn.dev (devices, protection, recovery, connected apps and billing), the connected-app consent screen and the Orbyn launcher. Same tokens and components as the Planner and Engineer designs."
LEDE_NEW = "The surfaces every Orbyn app shares: account.orbyn.dev (overview, devices, linked apps, protection and deletion), the connected-app consent screen and the Orbyn launcher. Same tokens and components as the Planner and Engineer designs. The interactive journey is the current Account portal design; the detailed reference groups below cover forms, emails and edge states."

REPLACEMENTS = [
    # Native button geometry and page heading, matching app.css (32px buttons, 24px headings).
    ("#journey button{appearance:none;display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:9px 14px;min-height:40px;border:1px solid var(--line2);border-radius:10px;color:var(--t1);background:transparent;cursor:pointer;font-weight:500;max-width:100%;white-space:normal}",
     "#journey button{appearance:none;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:0 14px;min-height:32px;border:1px solid var(--line2);border-radius:9px;color:var(--t1);background:transparent;cursor:pointer;font-size:13px;font-weight:500;max-width:100%;white-space:nowrap}"),
    ("#journey h3{font-size:26px;", "#journey h3{font-size:24px;"),
    ("#journey .jshell{display:grid;grid-template-columns:minmax(210px,24%) minmax(0,1fr);min-height:548px}", "#journey .jshell{display:grid;grid-template-columns:224px minmax(0,1fr);min-height:548px}"),
    ("#journey nav{padding:28px 16px;display:flex;flex-direction:column;gap:5px;border-right:1px solid var(--line);background:var(--bg)}", "#journey nav{padding:12px 10px;display:flex;flex-direction:column;gap:1px;border-right:1px solid var(--line);background:var(--bg)}"),
    ("#journey nav button{border:none;justify-content:flex-start;font-weight:400;gap:12px;text-align:left;color:var(--t2)}", "#journey nav button{border:none;justify-content:flex-start;font-weight:400;gap:10px;text-align:left;color:var(--t2);min-height:30px;padding:0 8px;border-radius:8px}"),
    ("#journey nav [aria-current]{background:var(--sel);color:var(--t1);font-weight:500}",
     "#journey nav [aria-current]{background:var(--sel);color:var(--t1);font-weight:500}\n#journey .jid{display:flex;align-items:center;gap:10px;padding:8px 8px 12px;min-width:0}\n#journey .jav{display:inline-grid;place-items:center;width:28px;height:28px;flex:none;border-radius:999px;background:var(--raise);color:var(--t2);font-size:12px;font-weight:500}\n#journey .jid div{display:flex;flex-direction:column;line-height:1.3;min-width:0}\n#journey .jid b{font-size:13px;font-weight:500;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n#journey .jid small{font-size:11.5px;color:var(--t2)}\n#journey nav [data-next=\"signout\"]{margin-top:auto;border-top:1px solid var(--line);border-radius:0;padding-top:6px}"),
    # Journey: Delete account in the nav, account identity in the sidebar (the shipped shell).
    ("const links={home:['home','Overview'],devices:['laptop','Devices'],apps:['grid','Linked apps'],security:['shield','Protection'],signout:['left','Sign out']}",
     "const links={home:['home','Overview'],devices:['laptop','Devices'],apps:['grid','Linked apps'],security:['shield','Protection'],delete:['alert','Delete account'],signout:['left','Sign out']}"),
    ("${nav?'<nav aria-label=\"Account\">'+Object.entries(links)",
     "${nav?'<nav aria-label=\"Account\"><div class=\"jid\"><span class=\"jav\" aria-hidden=\"true\">S</span><div><b>'+account+'</b><small>Orbyn account</small></div></div>'+Object.entries(links)"),
    # Page titles and copy from the shipped app.
    ("home:['Your account',account,", "home:['Account',account,"),
    ("devices:['Devices and sessions',", "devices:['Devices',"),
    ("security:['Protection','Manage sign-in and access to encrypted data.',", "security:['Protection','Applies to every Orbyn app',"),
    ("delete:['Delete your account?','Deletion affects every app after seven days. Confirm your identity to schedule it. You can cancel during that time.','','Confirm identity','reauth','Cancel','security'],",
     "delete:['Delete account','Applies to every Orbyn app','<p>Deletion affects every app after seven days. Confirm your identity to schedule it. You can cancel during that time.</p>','Confirm identity','reauth','Cancel','security'],"),
]

BRIEF_NOTE = (
    "\n\nThe interactive journey above is the current Account portal design after the native redesign "
    "(semantic tokens, native dialogs and buttons, a 224 px sidebar with the account identity, and Delete "
    "account in the navigation). The older standalone portal frames — old Overview, Devices, Remove a "
    "device, re-auth and Two-factor standalone states, Connected apps, Plan and billing, Family and "
    "account-states — are retired. Data protection and Turn on Advanced protection remain because the "
    "orbyn.dev previews are built from them."
)

def main():
    changed = []
    t = open(ART, encoding="utf-8").read()
    orig = t

    # 1a. TOC links for retired frames
    i = t.find('<nav class="toc"')
    j = t.find("</nav>", i)
    if i < 0 or j < 0:
        sys.exit("TOC not found")
    toc = t[i:j]
    toc_new = toc
    for sid in RETIRED:
        toc_new = re.sub(r'<a href="#' + re.escape(sid) + r'">.*?</a>', "", toc_new)
    if toc_new != toc:
        t = t[:i] + toc_new + t[j:]
        changed.append("toc: %d links removed" % (toc.count('<a href="#') - toc_new.count('<a href="#')))
    # 1b. section bodies
    removed_sections = 0
    for sid in RETIRED:
        m = re.search(r'<section id="' + re.escape(sid) + r'"[^>]*>', t)
        if not m:
            continue
        e = t.find("</section>", m.start())
        if e < 0:
            sys.exit("unclosed section " + sid)
        e += len("</section>")
        # take the following newline with it
        while e < len(t) and t[e] in "\r\n":
            e += 1
        t = t[:m.start()] + t[e:]
        removed_sections += 1
    if removed_sections:
        changed.append("sections removed: %d" % removed_sections)

    # 2. Lede
    if LEDE_OLD in t:
        t = t.replace(LEDE_OLD, LEDE_NEW, 1)
        changed.append("lede updated")

    # 3. Journey refreshes (assert each applied once)
    for old, new in REPLACEMENTS:
        if new in t:
            continue  # already applied
        if old not in t:
            sys.exit("replacement target missing: " + old[:70])
        t = t.replace(old, new, 1)
        changed.append("journey: " + old[:48])

    if t != orig:
        open(ART, "w", encoding="utf-8").write(t)

    # 4. Brief note
    b = open(BRIEF, encoding="utf-8").read()
    if "older standalone portal frames" not in b:
        open(BRIEF, "w", encoding="utf-8").write(b.rstrip() + "\n" + BRIEF_NOTE + "\n")
        changed.append("brief updated")

    if not changed:
        print("nothing to change (already synced)")
    else:
        print("\n".join(changed))

if __name__ == "__main__":
    main()
