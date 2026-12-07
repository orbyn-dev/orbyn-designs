#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 593: Orbyn Compute Scion Source-Plane UI Sketches.
Adds 3 Planned frames to artifacts/compute-designs.html before #compute-responsive-mobile:
  1. #compute-job-snapshot-lineage (Jobs · Snapshot lineage & cache layers)
  2. #compute-bisect-timeline (Jobs · Fleet bisect timeline)
  3. #compute-telemetry-cache-layers (This Machine · Cache layer hit rate)
Plus matching <nav class="toc"> links and updated #compute-tokens-and-icons footer count.
Idempotent; supports --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMP_PATH = os.path.join(ROOT, "artifacts", "compute-designs.html")
DRY = "--dry-run" in sys.argv
MAX_BYTES = 16_600_000

NEW_SECTION_IDS = (
    "compute-job-snapshot-lineage",
    "compute-bisect-timeline",
    "compute-telemetry-cache-layers",
)


class Bal(HTMLParser):
    V = {
        "area", "base", "br", "col", "embed", "hr", "img",
        "input", "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def rep_if(s, old, new, expected_count=1):
    """Idempotent exact-count string replacement."""
    if old not in s:
        assert new in s, ("missing both old and new", old[:90])
        return s
    cnt = s.count(old)
    assert cnt == expected_count, ("count mismatch", old[:90], cnt, expected_count)
    return s.replace(old, new)


def insert_before_if_missing(s, marker, anchor, block):
    """Idempotent exact-string insertion right before anchor."""
    if marker in s:
        assert s.count(marker) == 1, ("duplicate marker", marker)
        return s
    cnt = s.count(anchor)
    assert cnt == 1, ("anchor count mismatch", anchor[:90], cnt)
    return s.replace(anchor, block + anchor, 1)


def extract_section(src, sid):
    marker = f'<section id="{sid}">'
    assert src.count(marker) == 1, (sid, src.count(marker))
    start = src.index(marker)
    depth = 0
    for m in re.finditer(r"<section\b[^>]*>|</section>", src[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return src[start : start + m.end()]
    raise AssertionError(f"unclosed section {sid}")


def check_html_file(label, out):
    assert len(out.encode("utf-8")) < MAX_BYTES, f"{label}: exceeded size guard: {len(out)}"
    assert ("/Users/" + "anhdang") not in out, f"{label}: personal path detected"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', out)
    dupes = [i for i in set(all_ids) if all_ids.count(i) > 1]
    assert not dupes, f"{label}: duplicate section IDs: {dupes}"
    for sid in all_ids:
        sec_html = extract_section(out, sid)
        b = bal(sec_html)
        assert b == 0, (label, sid, "unbalanced HTML", b)
    full_b = bal(out)
    assert full_b == 0, (label, "unbalanced full HTML", full_b)
    return all_ids


CSS_OLD = (
    ".c584-safe-bar{background:var(--main);border-top:1px solid var(--line);"
    "padding:10px 12px 18px;display:flex;align-items:center;gap:8px}\n</style>"
)
CSS_NEW = (
    ".c584-safe-bar{background:var(--main);border-top:1px solid var(--line);"
    "padding:10px 12px 18px;display:flex;align-items:center;gap:8px}\n"
    "/* Pass 593: Compute Scion source-plane sketches */\n"
    ".dot.ink{background:var(--t1)}\n"
    ".dot.run{background:var(--t1);box-shadow:0 0 0 3px color-mix(in srgb,var(--t1) 18%,transparent)}\n"
    ".c593-grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}\n"
    ".c593-snap-card{gap:10px}\n"
    ".c593-lineage{display:flex;align-items:center;gap:8px;flex-wrap:wrap}\n"
    ".c593-snap-pill{display:inline-flex;align-items:center;height:24px;padding:0 9px;border-radius:7px;background:var(--main);border:1px solid var(--line2);font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t2)}\n"
    ".c593-snap-pill.on{color:var(--t1);font-weight:500;border-color:var(--t3)}\n"
    ".c593-arrow{color:var(--t3);font-family:var(--mono);font-size:12px}\n"
    ".c593-files-count{margin-left:auto;font-family:var(--mono);font-variant-ligatures:none;font-size:12px;color:var(--t2);font-variant-numeric:tabular-nums}\n"
    ".c593-eff-row{display:flex;align-items:center;gap:12px}\n"
    ".c593-segbar{flex:1;height:6px;border-radius:999px;background:var(--line);overflow:hidden;display:flex;gap:1px}\n"
    ".c593-segbar .s1{background:var(--t1);height:100%}\n"
    ".c593-segbar .s2{background:var(--t3);height:100%}\n"
    ".c593-segbar .s3{background:var(--t4);height:100%}\n"
    ".c593-layer-pills{display:flex;align-items:center;gap:8px;flex-wrap:wrap}\n"
    ".c593-layer-pill{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 9px;border-radius:999px;background:var(--main);border:1px solid var(--line2);font-size:11.5px;color:var(--t2)}\n"
    ".c593-layer-pill b{font-weight:500;color:var(--t1);font-family:var(--mono);font-variant-numeric:tabular-nums}\n"
    ".c593-ldot{width:6px;height:6px;border-radius:50%;flex:none}\n"
    ".c593-ldot.l1{background:var(--t1)}.c593-ldot.l2{background:var(--t3)}.c593-ldot.l3{background:var(--t4)}\n"
    ".c593-rail{position:relative;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;padding:8px 4px 2px}\n"
    ".c593-rail::before{content:\"\";position:absolute;left:7%;right:7%;top:17px;height:1px;background:var(--line2);z-index:0}\n"
    ".c593-node{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;gap:5px;min-width:0;text-align:center}\n"
    ".c593-ndot{width:11px;height:11px;border-radius:50%;background:var(--t2);border:2px solid var(--main);box-shadow:0 0 0 1px var(--line2)}\n"
    ".c593-ndot.run{background:var(--t1);box-shadow:0 0 0 3px color-mix(in srgb,var(--t1) 20%,transparent)}\n"
    ".c593-ndot.bad{background:var(--red);box-shadow:0 0 0 1px var(--red)}\n"
    ".c593-ndot.first-bad{width:13px;height:13px;background:var(--red);box-shadow:0 0 0 4px var(--red-bg),0 0 0 1px var(--red)}\n"
    ".c593-nsha{font-family:var(--mono);font-variant-ligatures:none;font-size:11px;color:var(--t2)}\n"
    ".c593-nsha.bad{color:var(--red);font-weight:500}\n"
    ".c593-ntag{font-size:10.5px;color:var(--t3);white-space:nowrap}\n"
    ".c593-ntag.bad{color:var(--red);font-weight:500}\n"
    ".c593-lanes{display:flex;flex-direction:column;gap:0}\n"
    ".c593-lane{display:grid;grid-template-columns:196px minmax(0,1fr);align-items:center;gap:14px;padding:10px 0;border-top:1px solid var(--line)}\n"
    ".c593-lane:last-child{border-bottom:1px solid var(--line)}\n"
    ".c593-machine{display:flex;flex-direction:column;gap:2px;min-width:0}\n"
    ".c593-machine b{font-family:var(--mono);font-variant-ligatures:none;font-size:12.5px;font-weight:500;color:var(--t1)}\n"
    ".c593-machine small{font-size:11.5px;color:var(--t3)}\n"
    ".c593-probes{display:flex;align-items:center;gap:8px;flex-wrap:wrap}\n"
    ".c593-probe{display:inline-flex;align-items:center;gap:7px;height:28px;padding:0 10px;border-radius:8px;background:var(--main);border:1px solid var(--line2);font-size:12px;color:var(--t2)}\n"
    ".c593-probe.bad{border-color:var(--red);background:var(--red-bg);color:var(--t1)}\n"
    ".c593-handoff{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 14px;border-radius:12px;background:var(--raise);border:1px solid var(--line2)}\n"
    ".c593-handoff-left{display:flex;align-items:center;gap:10px;min-width:0;flex-wrap:wrap}\n"
    "</style>"
)

TOC_OLD = (
    '        <a href="#compute-web-dashboard">Web Dashboard</a>\n'
    '        <a href="#compute-responsive-mobile">Responsive · 768 to 390</a>'
)
TOC_NEW = (
    '        <a href="#compute-web-dashboard">Web Dashboard</a>\n'
    '        <a href="#compute-job-snapshot-lineage">Jobs · Snapshot lineage</a>\n'
    '        <a href="#compute-bisect-timeline">Jobs · Fleet bisect</a>\n'
    '        <a href="#compute-telemetry-cache-layers">This Machine · Cache layers</a>\n'
    '        <a href="#compute-responsive-mobile">Responsive · 768 to 390</a>'
)

FRAMES_ANCHOR = (
    '  <p class="group-h">Responsive &amp; Mobile Matrix</p>\n\n'
    '  <section id="compute-responsive-mobile">'
)

FRAMES_HTML = """  <p class="group-h">Scion Source-Plane (Planned)</p>

  <section id="compute-job-snapshot-lineage">
    <h2>Jobs · Snapshot lineage &amp; cache layers<span class="pill planned">Planned</span></h2>
    <p>Source Snapshot card inside JobsView detail pane: lineage chain, transfer efficiency bar, and monochrome cache layer attribution.</p>
    <div class="stage">
      <div class="app">
        <div class="tb overlay"><div class="lights"><i></i><i></i><i></i></div><span class="tbi"><svg class="ic"><use href="#i-sidebar"/></svg></span></div>
        <aside class="side">
          <div class="search"><svg class="ic sm"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>
          <div class="side-nav"><div class="nav"><svg class="ic"><use href="#i-cpu"/></svg><span class="lbl">Fleet</span></div><div class="nav"><svg class="ic"><use href="#i-laptop"/></svg><span class="lbl">This Machine</span></div><div class="nav on"><svg class="ic"><use href="#i-term"/></svg><span class="lbl">Jobs &amp; Logs</span><span class="n">4</span></div></div>
          <div class="nav bottom"><svg class="ic"><use href="#i-gear"/></svg><span class="lbl">Settings</span></div>
        </aside>
        <main class="sheet">
          <div class="ph">
            <h3>Jobs &amp; Logs</h3>
            <span class="pillx on mono">4a91f20c</span>
            <div class="acts">
              <span class="ghost">Priority<svg class="ic sm t3"><use href="#i-down"/></svg></span>
              <span class="danger"><svg class="ic sm"><use href="#i-stop"/></svg>Cancel</span>
              <span class="btn"><svg class="ic sm"><use href="#i-download"/></svg>Download All</span>
            </div>
          </div>
          <div class="queue-bar">
            <div class="queue-bar-stats">
              <span class="pillx on"><i class="dot run"></i>Active</span>
              <span class="mono t2">2 / 32 queued</span>
              <span class="mono t3">6 / 16 slots</span>
            </div>
            <span class="mono t3">source-plane · scion</span>
          </div>
          <div class="split">
            <div class="l">
              <div class="job-item on">
                <div class="job-item-top"><span class="mono">4a91f20c</span><div class="job-item-badges"><span class="pillx amber">Urgent</span><span class="pillx on">Running</span></div></div>
                <div style="display:flex;justify-content:space-between;font-size:12px" class="t3"><span>fanout · rust:1.86-slim</span><span class="mono">3/4 shards</span></div>
              </div>
              <div class="job-item">
                <div class="job-item-top"><span class="mono">9c20e11b</span><div class="job-item-badges"><span class="pillx">Background</span><span class="pillx">Done</span></div></div>
                <div style="display:flex;justify-content:space-between;font-size:12px" class="t3"><span>single · python:3.12-slim</span><span class="mono">1/1 shards</span></div>
              </div>
              <div class="job-item">
                <div class="job-item-top"><span class="mono">7f12b8a0</span><div class="job-item-badges"><span class="pillx">Background</span><span class="pillx">Done</span></div></div>
                <div style="display:flex;justify-content:space-between;font-size:12px" class="t3"><span>dag · pytorch-cuda</span><span class="mono">4/4 shards</span></div>
              </div>
              <div class="job-item">
                <div class="job-item-top"><span class="mono">2e84d019</span><div class="job-item-badges"><span class="pillx">Background</span><span class="pillx red">Failed</span></div></div>
                <div style="display:flex;justify-content:space-between;font-size:12px" class="t3"><span>single · node:22-alpine</span><span class="mono">0/1 shards</span></div>
              </div>
            </div>
            <div class="r">
              <div style="display:flex;align-items:center;gap:10px">
                <b class="mono" style="font-size:15px">Job 4a91f20c</b>
                <span class="pillx on"><i class="dot run"></i>Running</span>
                <span class="mono t3" style="margin-left:auto">3/4 shards · rust:1.86-slim</span>
              </div>
              <div class="card c593-snap-card">
                <div class="card-h">
                  <h4>Source Snapshot</h4>
                  <span class="mono t3">BLAKE3 · cas_v2</span>
                </div>
                <div class="c593-lineage">
                  <span class="c593-snap-pill">snap_8a4f2c</span>
                  <span class="c593-arrow" aria-hidden="true">→</span>
                  <span class="c593-snap-pill on">snap_9d1e04</span>
                  <span class="c593-files-count">14 changed files</span>
                </div>
                <div class="c593-eff-row">
                  <div class="c593-segbar" aria-label="Cache layer transfer breakdown">
                    <i class="s1" style="width:74%"></i>
                    <i class="s2" style="width:21%"></i>
                    <i class="s3" style="width:5%"></i>
                  </div>
                  <span class="mono t2" style="white-space:nowrap">18.4 MiB transferred · 1.42 GiB saved (98.7% hit)</span>
                </div>
                <div class="c593-layer-pills">
                  <span class="c593-layer-pill"><span class="c593-ldot l1"></span>This machine <b>74%</b></span>
                  <span class="c593-layer-pill"><span class="c593-ldot l2"></span>LAN peer (mac-studio) <b>21%</b></span>
                  <span class="c593-layer-pill"><span class="c593-ldot l3"></span>Hub <b>5%</b></span>
                </div>
              </div>
              <table class="data-table shards-table">
                <thead><tr><th>Shard</th><th>Node</th><th>State</th><th class="col-right">Duration</th></tr></thead>
                <tbody>
                  <tr class="data-row"><td class="mono">shard-0</td><td>mac-studio</td><td><span class="pillx">Completed</span></td><td class="col-right mono">4.2 s</td></tr>
                  <tr class="data-row"><td class="mono">shard-1</td><td>linux-gpu-01</td><td><span class="pillx">Completed</span></td><td class="col-right mono">3.8 s</td></tr>
                  <tr class="data-row"><td class="mono">shard-2</td><td>mac-local</td><td><span class="pillx on"><i class="dot run"></i>Running</span></td><td class="col-right mono">2.1 s</td></tr>
                </tbody>
              </table>
              <div>
                <div class="bh"><b>Decrypted Output Logs</b><span class="mono">Slice 1 · &lt;= 64 KiB · XChaCha20-Poly1305</span></div>
                <pre class="term">[shard-0] hydrated snap_9d1e04 (74% local CAS, 21% mac-studio, 5% hub)
[shard-0] running 42 tests ... ok (4.21s)</pre>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  </section>

  <section id="compute-bisect-timeline">
    <h2>Jobs · Fleet bisect timeline<span class="pill planned">Planned</span></h2>
    <p>Full-width fluid parallel bisect view across 3 machines, highlighting first bad commit e4b91a2 and handing off revert creation to Orbyn Engineering.</p>
    <div class="stage">
      <div class="app">
        <div class="tb overlay"><div class="lights"><i></i><i></i><i></i></div><span class="tbi"><svg class="ic"><use href="#i-sidebar"/></svg></span></div>
        <aside class="side">
          <div class="search"><svg class="ic sm"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>
          <div class="side-nav"><div class="nav"><svg class="ic"><use href="#i-cpu"/></svg><span class="lbl">Fleet</span></div><div class="nav"><svg class="ic"><use href="#i-laptop"/></svg><span class="lbl">This Machine</span></div><div class="nav on"><svg class="ic"><use href="#i-term"/></svg><span class="lbl">Jobs &amp; Logs</span><span class="n">4</span></div></div>
          <div class="nav bottom"><svg class="ic"><use href="#i-gear"/></svg><span class="lbl">Settings</span></div>
        </aside>
        <main class="sheet">
          <div class="ph">
            <h3>Fleet Bisect</h3>
            <span class="pillx on mono">auth::redirect::preserves_next</span>
            <div class="acts">
              <span class="danger"><svg class="ic sm"><use href="#i-stop"/></svg>Stop</span>
              <span class="ghost"><svg class="ic sm"><use href="#i-refresh"/></svg>Re-run</span>
              <span class="btn">Suggest revert ↗</span>
            </div>
          </div>
          <div class="queue-bar">
            <div class="queue-bar-stats">
              <span class="pillx red"><i class="dot red"></i>Isolated</span>
              <span class="mono t1">128 commits · 7 probes · 3 machines · 41s</span>
            </div>
            <span class="mono t3">a10c4f8 .. f92d0b1</span>
          </div>
          <div class="pad">
            <div class="card">
              <div class="card-h">
                <h4>Commit Rail</h4>
                <span class="mono t3">First bad commit e4b91a2 · auth::redirect::preserves_next</span>
              </div>
              <div class="c593-rail">
                <div class="c593-node"><span class="c593-ndot"></span><span class="c593-nsha">a10c4f8</span><span class="c593-ntag">good</span></div>
                <div class="c593-node"><span class="c593-ndot"></span><span class="c593-nsha">b42e810</span><span class="c593-ntag">good</span></div>
                <div class="c593-node"><span class="c593-ndot"></span><span class="c593-nsha">c79a03d</span><span class="c593-ntag">good</span></div>
                <div class="c593-node"><span class="c593-ndot run"></span><span class="c593-nsha">d18f52b</span><span class="c593-ntag">running</span></div>
                <div class="c593-node"><span class="c593-ndot first-bad"></span><span class="c593-nsha bad">e4b91a2</span><span class="c593-ntag bad">first bad</span></div>
                <div class="c593-node"><span class="c593-ndot bad"></span><span class="c593-nsha bad">f03c918</span><span class="c593-ntag bad">bad</span></div>
                <div class="c593-node"><span class="c593-ndot bad"></span><span class="c593-nsha bad">f92d0b1</span><span class="c593-ntag bad">bad</span></div>
              </div>
            </div>
            <div class="card">
              <div class="card-h">
                <h4>Parallel Probe Lanes</h4>
                <span class="mono t3">3 machines · cargo test auth::redirect::preserves_next</span>
              </div>
              <div class="c593-lanes">
                <div class="c593-lane">
                  <div class="c593-machine"><b>mac-local</b><small>Apple M4 Max · 2 probes</small></div>
                  <div class="c593-probes">
                    <span class="c593-probe"><i class="dot ink"></i><span class="mono">a10c4f8</span><span class="t3">good · 4.1s</span></span>
                    <span class="c593-probe"><i class="dot run"></i><span class="mono">d18f52b</span><span class="t2">running</span></span>
                  </div>
                </div>
                <div class="c593-lane">
                  <div class="c593-machine"><b>workstation-gpu</b><small>Ryzen 9 · 2 probes</small></div>
                  <div class="c593-probes">
                    <span class="c593-probe"><i class="dot ink"></i><span class="mono">b42e810</span><span class="t3">good · 3.8s</span></span>
                    <span class="c593-probe bad"><i class="dot red"></i><span class="mono">e4b91a2</span><span style="color:var(--red);font-weight:500">first bad</span><span class="mono t2">auth::redirect::preserves_next · 5.2s</span></span>
                  </div>
                </div>
                <div class="c593-lane">
                  <div class="c593-machine"><b>linux-ci-02</b><small>EPYC 9354 · 3 probes</small></div>
                  <div class="c593-probes">
                    <span class="c593-probe"><i class="dot ink"></i><span class="mono">c79a03d</span><span class="t3">good · 4.4s</span></span>
                    <span class="c593-probe"><i class="dot red"></i><span class="mono">f03c918</span><span class="t3">bad · 4.9s</span></span>
                    <span class="c593-probe"><i class="dot red"></i><span class="mono">f92d0b1</span><span class="t3">bad · 4.7s</span></span>
                  </div>
                </div>
              </div>
            </div>
            <div class="c593-handoff">
              <div class="c593-handoff-left">
                <span class="dot red"></span>
                <b class="mono" style="font-size:13px">First bad commit · e4b91a2</b>
                <span class="mono t3">auth::redirect::preserves_next</span>
              </div>
              <span class="btn">Suggest revert in Orbyn Engineering ↗</span>
            </div>
          </div>
        </main>
      </div>
    </div>
  </section>

  <section id="compute-telemetry-cache-layers">
    <h2>This Machine · Cache layer hit rate<span class="pill planned">Planned</span></h2>
    <p>Extends This Machine telemetry with 3 compact 120×28 SVG &lt;Sparkline&gt; cards for local CAS, LAN peer cache, and Hub fallback.</p>
    <div class="stage">
      <div class="app">
        <div class="tb overlay"><div class="lights"><i></i><i></i><i></i></div><span class="tbi"><svg class="ic"><use href="#i-sidebar"/></svg></span></div>
        <aside class="side">
          <div class="search"><svg class="ic sm"><use href="#i-search"/></svg>Quick jump<kbd>⌘K</kbd></div>
          <div class="side-nav"><div class="nav"><svg class="ic"><use href="#i-cpu"/></svg><span class="lbl">Fleet</span></div><div class="nav on"><svg class="ic"><use href="#i-laptop"/></svg><span class="lbl">This Machine</span><span class="dot ink" style="margin-left:auto"></span></div><div class="nav"><svg class="ic"><use href="#i-term"/></svg><span class="lbl">Jobs &amp; Logs</span></div></div>
          <div class="nav bottom"><svg class="ic"><use href="#i-gear"/></svg><span class="lbl">Settings</span></div>
        </aside>
        <main class="sheet">
          <div class="ph">
            <h3>This Machine</h3>
            <span class="pillx on">Ready</span>
            <span class="pillx amber">Quiet</span>
            <div class="acts"><span class="ghost"><svg class="ic sm"><use href="#i-pause"/></svg>Pause</span><span class="ghost">Drain</span><span class="btn"><svg class="ic sm"><use href="#i-play"/></svg>Resume</span></div>
          </div>
          <div class="pad">
            <div class="grid4">
              <div class="tele-card">
                <div class="tele-head"><span>CPU Usage</span><svg class="ic sm"><use href="#i-cpu"/></svg></div>
                <div class="tele-val">24.2%</div>
                <div class="meter"><i style="width:24%"></i></div>
                <svg class="sparkline sparkline-accent" viewBox="0 0 120 28" preserveAspectRatio="none"><path d="M0,22 L20,19 L40,20 L60,12 L80,15 L100,10 L120,14 L120,28 L0,28 Z" fill="currentColor" fill-opacity="0.14"/><path d="M0,22 L20,19 L40,20 L60,12 L80,15 L100,10 L120,14" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
                <div class="tele-sub">12 / 14 cores free</div>
              </div>
              <div class="tele-card">
                <div class="tele-head"><span>Memory</span><svg class="ic sm"><use href="#i-activity"/></svg></div>
                <div class="tele-val">18.2 / 48.0 GiB</div>
                <div class="meter"><i style="width:38%"></i></div>
                <svg class="sparkline" viewBox="0 0 120 28" preserveAspectRatio="none"><path d="M0,18 L24,18 L48,16 L72,17 L96,15 L120,16 L120,28 L0,28 Z" fill="currentColor" fill-opacity="0.12"/><path d="M0,18 L24,18 L48,16 L72,17 L96,15 L120,16" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
                <div class="tele-sub">29.8 GiB free budget</div>
              </div>
              <div class="tele-card">
                <div class="tele-head"><span>GPU</span><span class="pillx on">Unified</span></div>
                <div class="tele-val">31.0%</div>
                <div class="meter"><i style="width:31%"></i></div>
                <svg class="sparkline sparkline-amber" viewBox="0 0 120 28" preserveAspectRatio="none"><path d="M0,24 L24,22 L48,14 L72,18 L96,11 L120,15 L120,28 L0,28 Z" fill="currentColor" fill-opacity="0.14"/><path d="M0,24 L24,22 L48,14 L72,18 L96,11 L120,15" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
                <div class="tele-sub">Apple M4 Max · 36 GiB Unified</div>
              </div>
              <div class="tele-card">
                <div class="tele-head"><span>Active Leases</span><span class="pillx on">Ready</span></div>
                <div class="tele-val">2</div>
                <div class="tele-sub" style="margin-top:6px">lease-81a4 · shard-0 (cargo)</div>
                <div class="tele-sub">lease-81b0 · shard-2 (pytest)</div>
                <div class="tele-sub" style="margin-top:auto">Max concurrent: 8</div>
              </div>
            </div>
            <div>
              <div class="bh"><b>Source Cache Layer Hit Rate</b><span class="mono">2 s window · 1.44 GiB hydrated</span></div>
              <div class="c593-grid3">
                <div class="tele-card">
                  <div class="tele-head"><span>This Machine CAS</span><svg class="ic sm"><use href="#i-files"/></svg></div>
                  <div class="tele-val">78%</div>
                  <div class="meter"><i style="width:78%"></i></div>
                  <svg class="sparkline sparkline-accent" viewBox="0 0 120 28" preserveAspectRatio="none"><path d="M0,16 L20,14 L40,12 L60,10 L80,9 L100,8 L120,7 L120,28 L0,28 Z" fill="currentColor" fill-opacity="0.14"/><path d="M0,16 L20,14 L40,12 L60,10 L80,9 L100,8 L120,7" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
                  <div class="tele-sub">1.12 GiB served</div>
                </div>
                <div class="tele-card">
                  <div class="tele-head"><span>LAN Peer Cache</span><span class="pillx">mDNS</span></div>
                  <div class="tele-val">17%</div>
                  <div class="meter"><i style="width:17%"></i></div>
                  <svg class="sparkline" viewBox="0 0 120 28" preserveAspectRatio="none"><path d="M0,20 L20,18 L40,21 L60,17 L80,19 L100,16 L120,17 L120,28 L0,28 Z" fill="currentColor" fill-opacity="0.12"/><path d="M0,20 L20,18 L40,21 L60,17 L80,19 L100,16 L120,17" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
                  <div class="tele-sub">244 MiB · 2 peers</div>
                </div>
                <div class="tele-card">
                  <div class="tele-head"><span>Hub Cache</span><span class="pillx amber">Fallback spike</span></div>
                  <div class="tele-val">5%</div>
                  <div class="meter"><i style="width:5%;background:var(--amber)"></i></div>
                  <svg class="sparkline sparkline-amber" viewBox="0 0 120 28" preserveAspectRatio="none"><path d="M0,25 L20,24 L40,25 L60,10 L80,22 L100,24 L120,24 L120,28 L0,28 Z" fill="currentColor" fill-opacity="0.14"/><path d="M0,25 L20,24 L40,25 L60,10 L80,22 L100,24 L120,24" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
                  <div class="tele-sub">72 MiB · 0 misses</div>
                </div>
              </div>
            </div>
            <div class="grid2">
              <div class="card">
                <div class="card-h"><h4>Local Source CAS</h4><span class="mono t3">BLAKE3 · 4.8 / 20.0 GiB</span></div>
                <div class="kv"><span>Hydrated objects</span><b class="mono">1,482 blobs</b></div>
                <div class="kv"><span>Eviction floor</span><b class="mono">25.0 GiB free</b></div>
              </div>
              <div class="card">
                <div class="card-h"><h4>LAN Peer Mesh</h4><span class="mono t3">2 peers reachable</span></div>
                <div class="kv"><span class="mono">mac-studio</span><b class="mono">0.4 ms · 192 MiB</b></div>
                <div class="kv"><span class="mono">workstation-gpu</span><b class="mono">0.9 ms · 52 MiB</b></div>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  </section>

"""
FOOTER_OLD = (
    "<p class=\"note\">Sample telemetry, fleet nodes, and job payloads. "
    "All 14 Orbyn Compute frames tagged Beta and synchronized with "
    "desktop/src/ and assets/compute-logo/.</p>"
)
FOOTER_NEW = (
    "<p class=\"note\">Sample telemetry, fleet nodes, and job payloads. "
    "14 Beta + 3 Planned source-plane frames synchronized with "
    "desktop/src/ and assets/compute-logo/.</p>"
)


def apply_patches(src):
    out = src
    out = rep_if(out, CSS_OLD, CSS_NEW)
    out = rep_if(out, TOC_OLD, TOC_NEW)
    out = insert_before_if_missing(
        out,
        'id="compute-job-snapshot-lineage"',
        FRAMES_ANCHOR,
        FRAMES_HTML,
    )
    out = rep_if(out, FOOTER_OLD, FOOTER_NEW)
    return out


def main():
    with open(CMP_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    out = apply_patches(src)
    all_ids = check_html_file("compute-designs.html", out)
    for sid in NEW_SECTION_IDS:
        assert sid in all_ids, f"missing expected section id: {sid}"

    changed = out != src
    if DRY:
        print(
            f"[dry-run] compute-designs.html: changed={changed}, "
            f"sections={len(all_ids)}, bytes={len(out.encode('utf-8'))}"
        )
        return

    if changed:
        with open(CMP_PATH, "w", encoding="utf-8") as f:
            f.write(out)
        print(
            f"[applied] compute-designs.html: sections={len(all_ids)}, "
            f"bytes={len(out.encode('utf-8'))}"
        )
    else:
        print(
            f"[unchanged] compute-designs.html: sections={len(all_ids)}, "
            f"bytes={len(out.encode('utf-8'))}"
        )


if __name__ == "__main__":
    main()
