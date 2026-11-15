"""Engineer Designs, Part A of the unfinished rows: MCP app access approvals (mcpaccess-*), per-provider states (provider-*),
ACP preview protocol (acp-*), provider install and Update all (install-*, updateall-*), orchestrator summaries (summary-*).
Idempotent: does nothing if mcpaccess-allow is already present. Run from the repo root."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parity_a_lib import Tpl, PA_CSS, ic, chip, tile, section_of
import parity_a_chat, parity_a_settings

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="mcpaccess-allow"' in s:
    sys.exit(0)

CSS = PA_CSS + """.pa-wrap{position:relative;flex:1;min-height:0;display:flex;flex-direction:column}
"""
s = s.replace('</style>', CSS + '</style>', 1)
if 'id="i-minus"' not in s:
    s = s.replace('<symbol id="i-plus"', '<symbol id="i-minus" viewBox="0 0 24 24"><path d="M6 12h12"/></symbol>\n<symbol id="i-plus"', 1)

T = Tpl(s)
chat_frames = parity_a_chat.frames(T)
set_frames = parity_a_settings.frames(T)


def sid(h):
    return re.search(r'<section id="([^"]+)"', h).group(1)


def title(h):
    return re.search(r'<h2>(.*?)</h2>', h, re.S).group(1)


mcp = [h for h in chat_frames if sid(h).startswith('mcpaccess-')]
summ = [h for h in chat_frames if sid(h).startswith('summary-')]

# provider picker: engine picker popover over a thread, with states
POP = ('<div class="menu mpick" role="dialog" aria-label="Choose an engine and model" style="width:400px;left:96px;bottom:100px">'
       '<div class="mps">%s<span>Search engines and models</span></div>'
       '<div class="mpl top" style="height:430px">'
       '<div class="mph">Claude Code</div><div class="mpr on"><span class="mtx"><b>Opus 5.5</b><small>Ready</small></span>%s</div>'
       '<div class="mph">Codex</div><div class="mpr"><span class="mtx"><b>GPT-5.5</b><small>Ready · update available</small></span></div>'
       '<div class="mph">OpenCode</div><div class="mpr"><span class="mtx"><b>DeepSeek V4</b><small>Ready · Preview protocol</small></span><span class="st beta">Preview</span></div>'
       '<div class="mph">Gemini CLI</div><div class="mpr" style="opacity:.62"><span class="mtx"><b>Signed out</b><small>Sign in to see its models</small></span></div>'
       '<div class="mph">Cursor</div><div class="mpr"><span class="mtx"><b>Auto</b><small>Not verified on a real install</small></span><span class="st">Not verified</span></div>'
       '<div class="mph">fx</div><div class="mpr"><span class="mtx"><b>Default</b><small>Unmanaged · its Auto mode writes without asking</small></span><span class="st">Unmanaged</span></div>'
       '</div></div>' % (ic('i-search'), ic('i-check')))
picker = T.chat('provider-picker', 'Engine picker: every engine with its state',
                'The picker lists the engines that can run a turn. A state shows beside the engine, in the same words as Settings: Not verified, Unmanaged, Preview protocol. Signed-out engines are listed but cannot be chosen until signed in, and say why. Engines that are not found, cannot start or are not built do not appear.',
                '<div class="you">Run the tests.</div><div class="say">Pick the engine for this thread.</div>',
                status='<i class="spin" aria-label="Working"></i>Working · 8s', after_comp=POP)
picker_n = T.chat('provider-picker-narrow', 'Engine picker in a narrow window',
                  'At 640 px the picker is 320 px wide: states move under the name and the Preview, Not verified and Unmanaged labels wrap, never truncate.',
                  '<div class="you">Run the tests.</div><div class="say">Pick the engine for this thread.</div>',
                  status='<i class="spin" aria-label="Working"></i>Working · 8s', after_comp=POP.replace('width:400px;left:96px', 'width:320px;left:24px'),
                  collapsed=True, width=640)

order_settings = [h for h in set_frames]
prov_group = [h for h in order_settings if sid(h).startswith(('provider-', 'acp-', 'install-', 'updateall-'))]
prov_group = prov_group + [picker, picker_n]
RANK = {'provider': 0, 'acp': 1, 'install': 2, 'updateall': 3}
prov_group = [h for _, _, h in sorted((RANK[sid(h).split('-')[0]], i, h) for i, h in enumerate(prov_group))]


def insert_after(s, anchor_id, htmls):
    a = s.index('<section id="%s"' % anchor_id)
    b = s.index('</section>', a) + 10
    return s[:b] + ''.join(htmls) + s[b:]


def nav_after(s, anchor_id, htmls):
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor_id), s)
    links = ''.join('<a href="#%s">%s</a>' % (sid(h), title(h)) for h in htmls)
    return s[:m.end()] + links + s[m.end():]


s = insert_after(s, 'approval', mcp)
s = nav_after(s, 'approval', mcp)
s = insert_after(s, 'tc-group-counts', summ)
s = nav_after(s, 'tc-group-counts', summ)
s = insert_after(s, 's-x-provider-add', prov_group)
s = nav_after(s, 's-x-provider-add', prov_group)

n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w').write(s)
print('sections', n, 'new', len(mcp) + len(summ) + len(prov_group))
