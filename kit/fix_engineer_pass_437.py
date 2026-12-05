#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 437 (app origin/main b28cac03): welcome-agents-none final: title Connect an agent, vendor names as links to the vendor pages the installer already keeps (no Example label), Skip for now. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 437 (app origin/main b28cac03).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 437: already applied'); sys.exit(0)
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,tg,a):
        if tg not in s.V: s.st.append(tg)
    def handle_endtag(s,tg):
        if tg in s.V: return
        if s.st and s.st[-1]==tg: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',a[:90]); return s.replace(a,b)
m=re.search(r'<section id="welcome-agents-none">.*?</section>',t,re.S); s=o=m.group(0)
s=rep(s,'<h4 style="font-size:22px">Your agents</h4>','<h4 style="font-size:22px">Connect an agent</h4>')
s=rep(s,'<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="ghost sm">Claude Code · claude.com</span><span class="ghost sm">Codex · openai.com</span><span class="ghost sm">OpenCode · opencode.ai</span></div>','<div style="display:flex;gap:8px;flex-wrap:wrap"><a class="ghost sm" href="https://code.claude.com/docs/en/setup" target="_blank" rel="noreferrer noopener" style="text-decoration:none">Claude Code · code.claude.com</a><a class="ghost sm" href="https://learn.chatgpt.com/docs/codex/cli" target="_blank" rel="noreferrer noopener" style="text-decoration:none">Codex · learn.chatgpt.com</a><a class="ghost sm" href="https://opencode.ai" target="_blank" rel="noreferrer noopener" style="text-decoration:none">OpenCode · opencode.ai</a></div>')
s=rep(s,'<span class="st "><i class="sd"></i>Example</span>','')
s=rep(s,'<span class="ghost">Skip</span>','<span class="ghost">Skip for now</span>')
a=s.index(' If no agent is found'); b=s.index('</p>')
s=s[:a]+' If no agent is found the step says so plainly and offers each vendor’s own install page as a real link (an a element with its href, opening in a new tab; elsewhere on this page a link inside a mock is a bare a without href, but this one points at an address the installer already keeps, so it is a working link) beside its domain: Claude Code · code.claude.com, Codex · learn.chatgpt.com, OpenCode · opencode.ai. The addresses are not new: they are the vendor pages the installer already keeps (crates/orbyn-core/src/agents/engines/vendor_pages.rs, PAGES; the service sends the one for an engine as vendor_page {url, domain} on its installs read, and Settings › Providers draws it in InstallPanel.tsx VendorInstall), so the step reuses that source and adds none; an engine missing from that list has no link. Orbyn installs nothing itself. It still lets the person continue and add one later in Settings › Providers. The title and the Skip for now button are the built wizard’s own. '+PIN+s[b:]
assert bal(s)==0; t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 437 applied')
