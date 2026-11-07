"""Shared helpers for previews.py: read a published design page, pull out section
windows, the page CSS and only the icon symbols a window uses. Never redraws a screen:
window markup is copied byte for byte from the source page."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PUB = os.path.join(ROOT, "pub")
OUT = os.path.join(ROOT, "out")

PAGES = {
    "planner": "orbyn-planner-designs.html",
    "notes": "notes.html",
    "studio": "studio.html",
    "eng": "orbyn-engineer-designs.html",
    "account": "account.html",
}
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap">')

_cache = {}


def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s*\n\s*", " ", css)
    css = re.sub(r"\s{2,}", " ", css)
    css = re.sub(r"\s*([{};])\s*", r"\1", css)
    return css.strip()


class Page:
    def __init__(self, key):
        self.key = key
        s = open(os.path.join(PUB, PAGES[key]), encoding="utf-8").read()
        self.src = s
        blocks = re.findall(r"<style[^>]*>(.*?)</style>", s, re.S)
        seen, out = set(), []
        for b in blocks:  # dedupe identical style blocks
            m = minify(b)
            if m not in seen:
                seen.add(m)
                out.append(m)
        self.css = "".join(out)
        self.symbols = {}
        for m in re.finditer(r'<symbol id="([^"]+)".*?</symbol>', s, re.S):
            self.symbols.setdefault(m.group(1), m.group(0))
        self.sections = {m.group(1): m.group(2) for m in re.finditer(r'<section id="([^"]+)">(.*?)</section>', s, re.S)}

    def section_meta(self, sid):
        sec = self.sections[sid]
        h = re.search(r"<h2>(.*?)</h2>", sec, re.S)
        p = re.search(r"</h2><p>(.*?)</p>", sec, re.S)
        return (h.group(1) if h else sid), (p.group(1) if p else "")

    def windows(self, sid):
        return find_windows(self.sections[sid])

    def sprite(self, markup):
        ids = sorted(set(re.findall(r'href="#(i-[^"]+)"', markup)))
        syms, missing = [], []
        for i in ids:
            (syms if i in self.symbols else missing).append(self.symbols.get(i, i))
        return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + "".join(s for s in syms if s.startswith("<")) + "</svg>"), [m for m in missing if not m.startswith("<")]


def get_page(key):
    if key not in _cache:
        _cache[key] = Page(key)
    return _cache[key]


def find_windows(sec):
    """Top-level .app / .phone elements of a section, balanced-div extracted."""
    out, pos = [], 0
    start_re = re.compile(r'<div class="(?:app|phone)\b[^"]*"[^>]*>')
    tok = re.compile(r"<div\b|</div>")
    while True:
        m = start_re.search(sec, pos)
        if not m:
            break
        depth, i = 0, m.start()
        for t in tok.finditer(sec, m.start()):
            depth += 1 if t.group(0) != "</div>" else -1
            if depth == 0:
                i = t.end()
                break
        out.append(sec[m.start():i])
        pos = i
    return out


def native_size(win):
    m = re.match(r'<div class="([^"]*)"(?: style="([^"]*)")?', win)
    cls, st = m.group(1), m.group(2) or ""
    w, h = (390, 780) if "phone" in cls.split() else (1160, 700)
    mw, mh = re.search(r"(?:^|;)\s*width:\s*(\d+)px", st), re.search(r"(?:^|;)\s*height:\s*(\d+)px", st)
    if mw:
        w = int(mw.group(1))
    if mh:
        h = int(mh.group(1))
    return w + 2, h + 2, ("phone" in cls.split())  # + the 1px border of the content-box window


def _split_top(s, ch):
    out, depth, cur, q = [], 0, "", None
    for c in s:
        if q:
            cur += c
            if c == q:
                q = None
            continue
        if c in "\"'":
            q = c; cur += c; continue
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        if c == ch and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += c
    out.append(cur)
    return out


def _blocks(css):
    """Yield (prelude, body) pairs of top-level rules; body None for ';' statements."""
    i, n = 0, len(css)
    while i < n:
        j = i; depth = 0; q = None
        while j < n:
            c = css[j]
            if q:
                if c == q: q = None
            elif c in "\"'": q = c
            elif c == "{" : break
            elif c == ";" and depth == 0: break
            j += 1
        if j >= n:
            break
        if css[j] == ";":
            yield css[i:j + 1], None
            i = j + 1
            continue
        d, k, q = 1, j + 1, None
        while k < n and d:
            c = css[k]
            if q:
                if c == q: q = None
            elif c in "\"'": q = c
            elif c == "{": d += 1
            elif c == "}": d -= 1
            k += 1
        yield css[i:j], css[j + 1:k - 1]
        i = k


def purge(css, markup):
    """Drop rules whose class or id selectors do not occur in the markup. Conservative:
    attribute selectors on class, @keyframes, @font-face and anything unrecognised are kept."""
    classes = set()
    for m in re.finditer(r'''class=["']([^"']*)["']''', markup):
        classes.update(m.group(1).split())
    ids = set(re.findall(r'''\bid=["']([^"']+)["']''', markup))

    def sel_ok(sel):
        if "[class" in sel or "[id" in sel:
            return True
        bare = re.sub(r"\[[^\]]*\]|\([^)]*\)|\"[^\"]*\"|'[^']*'", "", sel)
        for c in re.findall(r"\.(-?[A-Za-z_][\w-]*)", bare):
            if c not in classes:
                return False
        for c in re.findall(r"#(-?[A-Za-z_][\w-]*)", bare):
            if c not in ids:
                return False
        return True

    def run(text):
        out = []
        for pre, body in _blocks(text):
            pre = pre.strip()
            if body is None:
                out.append(pre); continue
            if pre.startswith("@media") or pre.startswith("@supports") or pre.startswith("@layer"):
                inner = run(body)
                if inner:
                    out.append(pre + "{" + inner + "}")
            elif pre.startswith("@"):
                out.append(pre + "{" + body + "}")
            else:
                keep = [s.strip() for s in _split_top(pre, ",") if sel_ok(s)]
                if keep:
                    out.append(",".join(keep) + "{" + body + "}")
        return "".join(out)
    return run(css)
