"""Engineering bot motion specifications and frames (Pass 618).

Reaction specs live in tokens/orbyn-native-feel-tokens.json under motion.botReactions.
The existing bot identities, shapes, colours and eyes stay unchanged: reactions move
only the eyes, the head and an optional smile inside a fixed face slot.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[2]
SPECS = json.loads((ROOT / "tokens/orbyn-native-feel-tokens.json").read_text())["motion"]["botReactions"]
ORDER = ("assigned", "reading", "building", "waiting", "handoff", "verified", "failure")

EXAMPLES = {
    "sidepanel": ("Sidebar", "narrow-chat"),
    "sidetabs": ("Editor tabs", "code-split"),
    "termdrawer": ("Checkout terminal", "code-terminal"),
    "send": ("First send", "chat-solo"),
    "stream": ("Streaming response", "chat-live"),
    "steps": ("Active work", "chat-restored"),
    "approval": ("Scope and consent", "chat-approval"),
    "question": ("Waiting for you", "crew-waiting"),
    "plan": ("Plan progress", "chat-plan"),
    "subagents": ("Worker handoff", "crew-handoff"),
    "composer": ("Queue and Stop", "chat-live"),
    "threadswitch": ("Return to a chat", "warm"),
    "toolcalls": ("Grouped evidence", "crew-activity"),
    "hunk": ("Diff", "work-diff"),
    "review": ("Verified result", "crew-verified"),
}


def example(key):
    title, target = EXAMPLES[key]
    note = "Use Replay and Reduce motion in the Engineering gallery."
    return key, title, note, f"""<a href="engineer-designs.html#{target}">Open {title} in Engineering →</a>"""


MOTION_CSS = """
/* Pass 619 · Bot reactions: transform and opacity only, inside fixed face slots. */
.app .face .eyes{transform-box:fill-box;transform-origin:center}
.app .face .mouth{opacity:0}
.app .face .halo{opacity:1}
.app .expressive{--rx-amp:1.45}
.app .motion-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:12px 0}
.app .motion-card{border:1px solid var(--line);border-radius:14px;padding:14px;background:var(--side);display:flex;flex-direction:column;align-items:center;gap:7px;text-align:center;min-width:0}
.app .motion-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;justify-content:center;min-height:76px}
.app .face-slot{width:76px;height:76px;display:grid;place-items:center;border-radius:18px;background:var(--raise);border:1px solid var(--line);overflow:hidden;flex:none}
.app .motion-card b{font-size:13px;font-weight:600}
.app .motion-card small{color:var(--sub);font-size:12px;line-height:1.45;overflow-wrap:anywhere}
.app .motion-ms{font-variant-numeric:tabular-nums;font-weight:600;color:var(--ink);font-size:12px}
.app .motion-tag{font-size:11px;font-weight:650;padding:1px 7px;border-radius:6px;background:var(--raise);color:var(--sub);border:1px solid var(--line);white-space:nowrap}
.app .motion-tag.live{color:var(--blue);border-color:transparent}
.app .motion-arrow{color:var(--sub);font-size:18px;line-height:1}
.app .motion-stack{display:flex;flex-direction:column;align-items:center;gap:2px}
.app .motion-stack .motion-arrow{font-size:14px}
.app .motion-spec{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px 18px;padding:10px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:8px 0}
.app .motion-spec div{min-width:0}
.app .motion-spec small{display:block;color:var(--sub);font-size:10px;text-transform:uppercase;letter-spacing:.05em;font-weight:650}
.app .motion-spec b{display:block;font-weight:500;font-size:13px;line-height:1.45;overflow-wrap:anywhere;margin-top:2px}
.app .motion-load{display:flex;flex-wrap:wrap;gap:6px;padding:10px;border:1px solid var(--line);border-radius:12px;background:var(--side);margin:8px 0}
.app .motion-load .face-slot{width:44px;height:44px;border-radius:12px;background:var(--main);border-color:var(--line)}
.app .motion-small{display:flex;flex-wrap:wrap;gap:14px;align-items:center;margin:8px 0;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--side)}
.app .motion-small .mini{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--sub)}
/* Assigned: eyes brighten, quick lift and eager nod, 320 ms, once per new assignment. */
.app .face.rx-assigned{animation:rx-assigned var(--react-assigned) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-assigned .eyes{animation:rx-assigned-eyes var(--react-assigned) cubic-bezier(.22,1,.36,1) both}
@keyframes rx-assigned{0%,100%{transform:none}38%{transform:translateY(calc(-3px * var(--rx-amp,1)))}74%{transform:translateY(1px) rotate(3deg)}}
@keyframes rx-assigned-eyes{0%,100%{transform:scale(1)}42%{transform:scale(calc(1 + .12 * var(--rx-amp,1))) translateY(-1px)}}
/* Reading or searching: 2 degree lean (4 degree expressive) and two eye scans, 600 ms, settle. */
.app .face.rx-reading{--rx-lean:2deg;--rx-shift:2px;animation:rx-reading var(--react-reading) cubic-bezier(.4,0,.2,1) both}
.app .expressive .face.rx-reading{--rx-lean:4deg}
.app .face.rx-reading .eyes{animation:rx-reading-eyes var(--react-reading) cubic-bezier(.4,0,.2,1) both}
@keyframes rx-reading{0%,100%{transform:none}40%,72%{transform:rotate(var(--rx-lean,2deg)) translateX(var(--rx-shift,2px))}}
@keyframes rx-reading-eyes{0%,100%{transform:none}15%{transform:translateX(2.4px)}30%{transform:translateX(-2.4px)}45%{transform:translateX(2.4px)}60%{transform:translateX(-2.4px)}76%{transform:translateX(-1px) scaleY(.78)}}
/* Building or testing: two small concentrating dips, 480 ms, meaningful phase change only. */
.app .face.rx-building{animation:rx-building var(--react-building) cubic-bezier(.4,0,.2,1) both}
.app .face.rx-building .eyes{animation:rx-building-eyes var(--react-building) cubic-bezier(.4,0,.2,1) both}
@keyframes rx-building{0%,100%{transform:none}22%,62%{transform:translateY(calc(2px * var(--rx-amp,1)))}42%,82%{transform:translateY(0)}}
@keyframes rx-building-eyes{0%,100%{transform:none}22%,62%{transform:scaleY(.82)}42%,82%{transform:scaleY(1)}}
/* Waiting for a person: durable attentive pose (eyes raised 2 px and widened) plus one 2.5 px glance. */
.app .face.rx-waiting{animation:rx-waiting var(--react-waiting) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-waiting .eyes{animation:rx-waiting-eyes var(--react-waiting) cubic-bezier(.22,1,.36,1) both}
@keyframes rx-waiting{0%,100%{transform:none}45%{transform:translateY(calc(-1px * var(--rx-amp,1)))}}
@keyframes rx-waiting-eyes{0%,100%{transform:translateY(-2px) scaleY(1.18)}45%{transform:translateY(calc(-2px - 2.5px * var(--rx-amp,1))) scaleY(1.18)}}
/* Handoff: sender glances to recipient, recipient perks up, 420 ms, both faces visible. */
.app .face.rx-handoff-send{animation:rx-handoff-send var(--react-handoff) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-handoff-send .eyes{animation:rx-handoff-send-eyes var(--react-handoff) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-handoff-send-down{animation:rx-handoff-send-down var(--react-handoff) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-handoff-send-down .eyes{animation:rx-handoff-send-down-eyes var(--react-handoff) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-handoff-receive{animation:rx-handoff-receive var(--react-handoff) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-handoff-receive .eyes{animation:rx-handoff-receive-eyes var(--react-handoff) cubic-bezier(.22,1,.36,1) both}
@keyframes rx-handoff-send{0%,100%{transform:none}40%,65%{transform:rotate(calc(2deg * var(--rx-amp,1))) translateX(calc(1.5px * var(--rx-amp,1)))}}
@keyframes rx-handoff-send-eyes{0%,100%{transform:none}40%,65%{transform:translateX(2.6px)}}
@keyframes rx-handoff-send-down{0%,100%{transform:none}40%,65%{transform:translateY(calc(2px * var(--rx-amp,1)))}}
@keyframes rx-handoff-send-down-eyes{0%,100%{transform:none}40%,65%{transform:translateY(2.6px)}}
@keyframes rx-handoff-receive{0%,38%,100%{transform:none}62%,76%{transform:translateY(calc(-2px * var(--rx-amp,1))) scale(1.03)}}
@keyframes rx-handoff-receive-eyes{0%,38%,100%{transform:scale(1)}62%,76%{transform:scale(1.14)}}
/* Verified success: one small hop with smiling eyes, 450 ms, once per verified result. */
.app .face.rx-verified{animation:rx-verified var(--react-verified) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-verified .eyes{animation:rx-verified-eyes var(--react-verified) cubic-bezier(.22,1,.36,1) both}
.app .face.rx-verified .mouth{animation:rx-verified-smile var(--react-verified) ease-out both}
@keyframes rx-verified{0%,100%{transform:none}38%{transform:translateY(calc(-4px * var(--rx-amp,1)))}66%{transform:translateY(0)}}
@keyframes rx-verified-eyes{0%,100%{transform:none}28%,72%{transform:scaleY(.5) translateY(1px)}}
@keyframes rx-verified-smile{0%,18%{opacity:0}32%,78%{opacity:1}100%{opacity:0}}
/* Failure, quota or lost connection: settle quietly, one 2 px settle, specific recovery action. */
.app .face.rx-failure{animation:rx-failure var(--react-failure) ease-out both}
@keyframes rx-failure{0%{transform:translateY(-2px)}100%{transform:none}}
/* Static alternatives for reduced motion and Off; they never animate. */
.app .face.alt-bright .eyes{transform:scale(1.14)}
.app .face.alt-lean{transform:rotate(4deg) translateX(2px)}
.app .face.alt-dip .eyes{transform:translateY(1px) scaleY(.8)}
.app .face.alt-glance .eyes{transform:translateY(-4.5px) scaleY(1.18)}
.app .face.alt-smile .eyes{transform:scaleY(.5) translateY(1px)}
.app .face.alt-smile .mouth{opacity:1}
/* Expressive only: one halo opacity step 1 -> 0.55 -> 1. None on failure. */
@keyframes rx-halo{0%,100%{opacity:1}45%{opacity:.55}}
.app .expressive .face.rx-assigned .halo{animation:rx-halo var(--react-assigned) cubic-bezier(.22,1,.36,1) both}
.app .expressive .face.rx-reading .halo{animation:rx-halo var(--react-reading) cubic-bezier(.4,0,.2,1) both}
.app .expressive .face.rx-building .halo{animation:rx-halo var(--react-building) cubic-bezier(.4,0,.2,1) both}
.app .expressive .face.rx-waiting .halo{animation:rx-halo var(--react-waiting) cubic-bezier(.22,1,.36,1) both}
.app .expressive .face.rx-handoff-receive .halo{animation:rx-halo var(--react-handoff) cubic-bezier(.22,1,.36,1) both}
.app .expressive .face.rx-verified .halo{animation:rx-halo var(--react-verified) cubic-bezier(.22,1,.36,1) both}
"""


def bot_motion_frames(add, link, face, controls):
    def slot(role, motion, size=48, smile=False, halo=False, failed=False):
        return f"""<div class="face-slot">{face(role, motion, size, smile=smile, halo=halo, failed=failed)}</div>"""

    def card(tag, label, inner, timing, note, *, expressive=False, live=False):
        cls = "motion-card expressive" if expressive else "motion-card"
        tag_cls = "motion-tag live" if live else "motion-tag"
        return (f"""<div class="{cls}"><span class="{tag_cls}">{tag}</span><div class="motion-row">{inner}</div>"""
                f"""<b>{label}</b><span class="motion-ms">{timing}</span><small>{note}</small></div>""")

    def stage(key, title, note, content):
        body = ("""<div class="workarea"><div class="bar"><span class="sub wide">Crew　 /　 Bot motion</span><strong>""" + title
                + """</strong><span class="grow"></span>""" + link("Motion spec", "bot-motion-spec") + link("Motion controls", "bot-motion-controls")
                + """</div><div class="scroll"><div class="measure form page-wide">""" + content + """</div></div></div>""")
        add("Bot motion", key, title, note, body)

    def reaction_page(key, title, note, spec_key, cards_html, event_html=""):
        s = SPECS[spec_key]
        spec = ("""<div class="motion-spec">"""
                + f"""<div><small>Trigger</small><b>{s["trigger"]}</b></div>"""
                + f"""<div><small>Timing</small><b>{s["durationMs"]} ms · {s["easingName"]}</b><b>{s["easing"]}</b></div>"""
                + f"""<div><small>Subtle</small><b>{s["subtle"]}</b></div>"""
                + f"""<div><small>Expressive</small><b>{s["expressive"]}</b></div>"""
                + f"""<div><small>Expressive halo</small><b>{s["haloStep"]}</b></div>"""
                + f"""<div><small>Bounds</small><b>{s["bounds"]}</b></div>"""
                + f"""<div><small>Guard</small><b>{s["guard"]}</b></div>"""
                + f"""<div><small>Dedupe</small><b>{s["dedupe"]}</b></div>"""
                + f"""<div><small>Reduced motion</small><b>{s["reducedMotion"]}</b></div>"""
                + f"""<div><small>Static alternative</small><b>{s["staticAlternative"]}</b></div>"""
                + """</div>""")
        content = (
            f"""<div class="summary-strip"><span>Reaction <b>{s["label"]}</b></span><span>Duration <b>{s["durationMs"]} ms</b></span><span>Easing <b>{s["easingName"]}</b></span><span>Properties <b>transform, opacity</b></span></div>"""
            + """<div class="motion-grid">""" + cards_html + """</div>"""
            + ("""<h3 class="provider-h">In context</h3>""" + event_html if event_html else "")
            + spec
            + """<div class="callout"><b>How to read this frame</b><p>The live cards play the reaction once; use Replay to restart it. Reduce motion, the operating system preference, or the Off mode leaves every face still and uses the reduced-motion card. Faces (and their optional halo) stay inside fixed 72 px slots: no ancestor transform, no layout shift, no scrolling into view. Halo animation is opacity-only in Expressive; Subtle keeps the halo still. Dedupe is event + attempt; reconnect, virtualization, replay and history reload never re-trigger a consumed event.</p></div>"""
        )
        stage(key, title, note, content)

    # ---------------------------------------------------------------- Assigned
    assigned_cards = (
        card("Proposed · Subtle", "Assigned", slot("builder", "rx-assigned", 48, halo=True), "320 ms · snappy", "Eyes widen, 3 px lift and one eager nod.", live=True)
        + card("Proposed · Expressive", "Assigned · expressive", slot("builder", "rx-assigned", 48, halo=True), "320 ms · snappy", "5 px lift, nod and one halo opacity step (1 → 0.55 → 1).", expressive=True)
        + card("Reduced motion · Off", "Assigned · static", slot("builder", "alt-bright", 48, halo=True), "No animation", "Widened eyes, a static halo and a checked assignment row carry the event.")
    )
    assigned_event = """<div class="notice-row ok"><span class="notice-icon" aria-hidden="true">✓</span><div class="notice-body"><b>U2 · Builder assigned Shared controls</b><small>New assignment at 10:43 · attempt 2. The reaction plays once when the assignment is confirmed, never on initial paint, reconnect or history reload.</small></div></div>"""
    reaction_page("bot-motion-assigned", "Bot motion · Assigned",
        """Assigned a task: eyes brighten, a quick lift and an eager nod in 320 ms, once per new assignment. Expressive adds one halo opacity step (1 → 0.55 → 1, no loop). Reduced motion uses a static bright-eyed pose and the assignment row. Preserves each bot’s own shape, colour and eyes.""", "assigned", assigned_cards, assigned_event)

    # ---------------------------------------------------------------- Reading or searching
    reading_cards = (
        card("Proposed · Subtle", "Reading", slot("researcher", "rx-reading", 48, halo=True), "600 ms · standard", "Head leans 2 degrees and shifts 2 px toward the work; eyes scan twice, then settle.", live=True)
        + card("Proposed · Expressive", "Reading · expressive", slot("researcher", "rx-reading", 48, halo=True), "600 ms · standard", "Head leans 4 degrees with one halo opacity step; still only two eye scans.", expressive=True)
        + card("Reduced motion · Off", "Reading · static", slot("researcher", "alt-lean", 48, halo=True), "No animation", "Static 4-degree lean (expressive pose) with eyes on the work row; the Read/Search row names the activity.")
    )
    reading_event = """<div class="notice-row"><span class="notice-icon" aria-hidden="true">⌕</span><div class="notice-body"><b>Read 2 files · searched 1 pattern · 4 calls</b><small>Compare ESLint conventions · 10:41. One reaction for the read/search phase, then a settled focused pose; each tool event does not restart it.</small></div></div>"""
    reaction_page("bot-motion-reading", "Bot motion · Reading or searching",
        """Reading or searching: head leans 2 degrees (4 degrees expressive) and shifts 2 px toward the work while eyes scan twice in 600 ms, then settle. Expressive adds one halo opacity step. One reaction per read/search phase; tool events never restart it. Static 4-degree lean for reduced motion.""", "reading", reading_cards, reading_event)

    # ---------------------------------------------------------------- Building or testing
    building_cards = (
        card("Proposed · Subtle", "Building / testing", slot("builder", "rx-building", 48, halo=True), "480 ms · standard", "Two small 2 px dips, eyes narrow slightly.", live=True)
        + card("Proposed · Expressive", "Building · expressive", slot("builder", "rx-building", 48, halo=True), "480 ms · standard", "Two 3 px dips with one halo opacity step (1 → 0.55 → 1); no loop.", expressive=True)
        + card("Reduced motion · Off", "Building · static", slot("builder", "alt-dip", 48, halo=True), "No animation", "Static narrowed eyes and the phase row (Building, Running tests).")
    )
    building_event = """<div class="notice-row"><span class="notice-icon" aria-hidden="true">▸</span><div class="notice-body"><b>Running keyboard fixture · candidate e421c7</b><small>Phase changed from editing to testing at 10:41. Existing progress text and the working state continue independently; a second file write does not replay the dips.</small></div></div>"""
    reaction_page("bot-motion-building", "Bot motion · Building or testing",
        """Building or testing: two small concentrating dips in 480 ms, only on a meaningful phase change such as edit to build or test. Progress text animates independently; no restart per command or file write.""", "building", building_cards, building_event)

    # ---------------------------------------------------------------- Waiting for a person
    waiting_cards = (
        card("Proposed · Subtle", "Waiting", slot("reviewer", "waiting rx-waiting", 48, halo=True), "350 ms · snappy", "One curious 2.5 px upward glance from the attentive pose (eyes raised 2 px and widened); the waiting pose stays.", live=True)
        + card("Proposed · Expressive", "Waiting · expressive", slot("reviewer", "waiting rx-waiting", 48, halo=True), "350 ms · snappy", "Glance with a 1 px head lift and one halo opacity step (1 → 0.55 → 1).", expressive=True)
        + card("Reduced motion · Off", "Waiting · static", slot("reviewer", "alt-glance", 48, halo=True), "No animation", "Static attentive glance (eyes raised 4.5 px) with the approval and action visible.")
    )
    waiting_event = """<div class="notice-row attention"><span class="notice-icon" aria-hidden="true">?</span><div class="notice-body"><b>Allow the test run? · QA wants to run npm test in Atlas</b><small>Approval appears at 10:33; the glance plays once, then no repeated nudging. Keep the approval and both actions visible until resolved.</small><div class="controls"><a href="#crew-direct-empty">Deny</a><a class="primary" href="#crew-direct-empty">Allow once</a></div></div></div>"""
    reaction_page("bot-motion-waiting", "Bot motion · Waiting for a person",
        """Waiting for a person: the durable attentive pose raises and widens the eyes 2 px; one curious glance adds 2.5 px upward in 350 ms when an approval or question appears. Expressive adds a 1 px head lift and one halo opacity step. Keep the approval and action visible; no repeated nudging or looping glance. Reduced motion holds a static attentive glance (eyes raised 4.5 px).""", "waiting", waiting_cards, waiting_event)

    # ---------------------------------------------------------------- Handoff
    def pair(send_motion, receive_motion):
        return slot("builder", send_motion, 44, halo=True) + """<span class="motion-arrow" aria-hidden="true">→</span>""" + slot("reviewer", receive_motion, 44, halo=True)
    def stack(send_motion, receive_motion):
        return ("""<div class="motion-stack">""" + slot("builder", send_motion, 44, halo=True)
                + """<span class="motion-arrow" aria-hidden="true">↓</span>""" + slot("reviewer", receive_motion, 44, halo=True) + """</div>""")
    handoff_cards = (
        card("Proposed · Subtle · lane", "Handoff", pair("rx-handoff-send", "rx-handoff-receive"), "420 ms · snappy", "Sender glances right toward the recipient; recipient lifts 2 px and perks up.", live=True)
        + card("Proposed · Subtle · strip", "Handoff in the vertical strip", stack("rx-handoff-send-down", "rx-handoff-receive"), "420 ms · snappy", "Sender glances down toward the recipient row (2.6 px); recipient lifts 2 px and perks up.")
        + card("Proposed · Expressive · lane", "Handoff · expressive", pair("rx-handoff-send", "rx-handoff-receive"), "420 ms · snappy", "Sender leans 2 degrees; recipient lifts 3 px with one halo opacity step (recipient only).", expressive=True)
        + card("Reduced motion · Off", "Handoff · static", pair("", ""), "No animation", "Static sender and recipient plus the handoff row naming both roles and the direction.")
    )
    handoff_event = """<div class="notice-row"><span class="notice-icon" aria-hidden="true">→</span><div class="notice-body"><b>Handoff · Builder → Reviewer · 10:41</b><small>Builder sent two files for review. In a lane the sender glances right toward the recipient; in the vertical thread strip the glance moves down toward the recipient row. The paired gesture plays only when both faces are visible; layout and scroll position are preserved, and no face is scrolled into view.</small></div></div>"""
    reaction_page("bot-motion-handoff", "Bot motion · Handoff",
        """Handoff: the sender glances toward the recipient and the recipient perks up in 420 ms, only when both faces are visible. Direction follows the layout: right in a lane, down in the vertical thread strip. Expressive adds one halo opacity step on the recipient only. Preserve layout and scroll; one paired gesture per transfer. Static faces plus a handoff row for reduced motion.""", "handoff", handoff_cards, handoff_event)

    # ---------------------------------------------------------------- Verified success
    verified_cards = (
        card("Proposed · Subtle", "Verified", slot("qa", "rx-verified", 48, True, halo=True), "450 ms · snappy", "One 4 px hop with smiling eyes and a smile arc.", live=True)
        + card("Proposed · Expressive", "Verified · expressive", slot("qa", "rx-verified", 48, True, halo=True), "450 ms · snappy", "One 6 px hop, smiling eyes, smile arc and one halo opacity step (1 → 0.55 → 1).", expressive=True)
        + card("Reduced motion · Off", "Verified · static", slot("qa", "alt-smile", 48, True, halo=True), "No animation", "Static smiling eyes and smile with the verified check name and revision.")
    )
    verified_event = """<div class="notice-row ok"><span class="notice-icon" aria-hidden="true">✓</span><div class="notice-body"><b>Verified · Keyboard check passed for e421c7</b><small>12 assertions · 10:41. The hop plays once per verified result. A completed checklist alone does not trigger it; failed, stale or unverified results never celebrate.</small></div></div>"""
    reaction_page("bot-motion-verified", "Bot motion · Verified success",
        """Verified success: one small hop with smiling eyes in 450 ms, once per verified result. Expressive adds one halo opacity step. Checklist completion alone is insufficient; failed, stale or unverified results never celebrate. Static smiling pose for reduced motion; compact icons use a static check mark.""", "verified", verified_cards, verified_event)

    # ---------------------------------------------------------------- Failure, quota or lost connection
    failure_cards = (
        card("Proposed · Subtle", "Failure / quota", slot("builder", "rx-failure", 48, halo=True, failed=True), "180 ms · gentle settle", "Quiet 2 px settle. The durable failed face keeps its X eyes; no extra pose.", live=True)
        + card("Proposed · Expressive", "Failure · expressive", slot("builder", "rx-failure", 48, halo=True, failed=True), "180 ms · gentle settle", "Same quiet settle; face and halo stay still (no halo step, no bounce, shake or flash).", expressive=True)
        + card("Reduced motion · Off", "Failure · static", slot("builder", "failed", 48, halo=True, failed=True), "No animation", "Durable X-eyed face stays still; the failure text and recovery action carry the event.")
    )
    failure_event = ("""<div class="notice-row bad"><span class="notice-icon" aria-hidden="true">!</span><div class="notice-body"><b>Sonnet 4.6 · Usage limit reached</b><small>Try again at 10:40 or choose another model. One quiet settle, then no celebration, flashing or exaggerated distress. Keep the specific recovery action visible until resolved.</small><div class="controls"><a href="#chief-settings">Change model</a><a href="#usage-limits">Usage</a><a class="primary" href="#chat-restored">Retry at 10:40</a></div></div></div>"""
                     + """<div class="notice-row warn"><span class="notice-icon" aria-hidden="true">!</span><div class="notice-body"><b>Lost connection · Project Crew</b><small>A stale session keeps its last-known face (not X-eyed) and settles once; the connection row and its action carry recovery.</small><div class="controls"><a href="#crew-team-offline">Offline state</a><a href="#crew-team-disconnected">Disconnected state</a></div></div></div>""")
    reaction_page("bot-motion-failure", "Bot motion · Failure or quota",
        """Failure, quota or lost connection: settle quietly in 180 ms and show a specific recovery action. The durable face does not change: an X-eyed failed face for a failed bot, or the last-known face for a stale session; no expressive halo step. No celebration, flashing or exaggerated distress; no looping failure performance. Reduced motion keeps the durable face still with the recovery text.""", "failure", failure_cards, failure_event)
    # ---------------------------------------------------------------- Motion controls and identities
    identities = [("chief", "Chief of Staff", "Coordinates assignments"), ("builder", "Builder", "Implements changes"),
                  ("designer", "Designer", "Checks interaction and layout"), ("reviewer", "Reviewer", "Reviews the diff"),
                  ("qa", "QA", "Verifies the change"), ("researcher", "Researcher", "Finds supporting evidence")]
    roster = "".join(card("Identity kept", name, slot(role, "", 40, halo=True), duty, "Shape, colour, eyes, halo and personality unchanged; reactions move only the eyes, head, halo and an optional smile.") for role, name, duty in identities)
    role_cycle = [r for r, _, _ in identities]
    load_motions = ["type", "scan", "inspect", "waiting", "type", "scan", "inspect", "rx-building", "type", "waiting"]
    load = "".join(slot(role_cycle[i % 6], load_motions[i % len(load_motions)], 28, halo=True) for i in range(20))
    small_icons = "".join(f"""<span class="mini">{face(role, "", size, halo=(size == 24))} <span>{name}</span></span>""" for size in (16, 24) for role, name in [("chief", "Chief"), ("builder", "Builder"), ("reviewer", "Reviewer"), ("qa", "QA")])
    mode_rows = [
        ("""<b>Subtle</b><small>Default</small>""", """Eye micro-motion and a small head move; amplitude 1. The halo stays still.""" , """All seven reactions, once per event. No loops."""),
        ("""<b>Expressive</b><small>More personality</small>""", """Amplitude 1.45× and one halo opacity step (1 → 0.55 → 1) where the face has a halo; none on failure.""" , """Same triggers, guards and reduced-motion behaviour."""),
        ("""<b>Off</b><small>Still</small>""", """No animation at all. Status text, icons and the static alternative carry the event.""" , """Persistent across sessions; never overrides reduced motion."""),
    ]
    controls_content = (
        """<div class="history-boundary"><div class="task-meta"><h3>Bot face animations</h3><span class="pill good">Subtle</span></div><p>Choose how much personality bots show while they work. Always respects your system Reduced Motion setting.</p><div class="recipient-switch" role="radiogroup" aria-label="Bot face animations"><span class="recipient-label">Motion</span><button role="radio" aria-checked="true">Subtle</button><button role="radio" aria-checked="false">Expressive</button><button role="radio" aria-checked="false">Off</button><span class="route-hint">Subtle: eye and head micro-motion. Expressive: larger amplitude with a halo step. Off: no animation.</span></div></div>"""
        + """<h3 class="provider-h">Each bot keeps its identity</h3>"""
        + """<div class="motion-grid">""" + roster + """</div>"""
        + """<h3 class="provider-h">Twenty faces under synthetic load</h3>"""
        + """<p class="provider-sub">A Crew view can show twenty live faces at once. Only transform and opacity animate, inside fixed slots; the reaction moves the eyes, head and halo, never the row. Timers stop in hidden panes and offscreen rows, and nothing runs for a face that is not visible.</p>"""
        + """<div class="motion-load" role="img" aria-label="Twenty bot faces in fixed slots">""" + load + """</div>"""
        + """<h3 class="provider-h">Small icons stay still</h3>"""
        + """<div class="motion-small">""" + small_icons + """</div>"""
        + """<p class="provider-sub">Compact faces at 16 and 24 px stay static with a durable expression and text. Motion is allowed at 28 px and above; a selected face at 28 px or larger can move. Status pills show text with a static check or dot for reduced motion.</p>"""
        + """<h3 class="provider-h">Three modes</h3>"""
        + """<table class="data-table"><thead><tr><th scope="col">Mode</th><th scope="col">What moves</th><th scope="col">When</th></tr></thead><tbody>""" + "".join("""<tr><td>""" + a + """</td><td>""" + b + """</td><td>""" + c + """</td></tr>""" for a, b, c in mode_rows) + """</tbody></table>"""
        + """<div class="callout warn"><b>Reduced motion wins</b><p>System reduced motion, the gallery’s Reduce motion control and Off all disable every reaction. The static alternative stays visible: widened eyes for assigned, a 4-degree lean for reading, narrowed eyes for building, an attentive glance for waiting (eyes raised 4.5 px), static faces with a handoff row, smiling eyes and smile for verified. Failure keeps its durable X-eyed face with the recovery text; a lost-connection row keeps its last-known face with the connection action.</p></div>"""
        + """<div class="callout"><b>Durable poses and halo</b><ul class="key-list"><li>Waiting: the durable attentive pose raises and widens the eyes 2 px; the glance adds 2.5 px upward. Static alternative holds the glance at 4.5 px.</li><li>Failed: durable X-eyed face; the failure static alternative keeps it. A stale lost-connection session keeps its last-known face (not X-eyed).</li><li>Reading: 2-degree subtle lean and 2 px shift; 4-degree expressive lean. Static alternative is the expressive 4-degree lean.</li><li>Expressive halo: one opacity step 1 → 0.55 → 1 on assigned, reading, building, waiting, handoff-recipient and verified; none on failure or the handoff sender.</li></ul></div>"""
        + """<div class="callout"><b>Validation before sign-off</b><ul class="key-list"><li>20 simultaneous faces under synthetic load; zero layout shifts from any reaction; no hidden animation work when panes, tabs or rows are hidden.</li><li>Reduced motion, Subtle, Expressive and Off each checked on all seven triggers.</li><li>One reaction per event + attempt across reconnect, virtualization, replay and history reload.</li><li>No sound; no looping reactions; no celebration for failed, stale or unverified results.</li><li>Before and after performance figures on the same machine, plus short recordings for approval.</li></ul></div>"""
        + controls(("Reaction specs", "bot-motion-spec", "primary"), ("Assigned", "bot-motion-assigned"), ("Team offline", "crew-team-offline"))
    )
    stage("bot-motion-controls", "Bot face animations",
        """Subtle, Expressive and Off; reduced motion wins. Identities, faces, colours, halos and personalities are preserved; Pass 619 reconciles expressive halo, the waiting durable pose, the failure static alternative and reading lean. Twenty faces under synthetic load, static small icons, and validation checks for load, layout shift and hidden work.""", controls_content)

    # ---------------------------------------------------------------- Full motion specification
    spec_rows = "".join(
        f"""<tr><td><b>{SPECS[k]["label"]}</b></td><td>{SPECS[k]["trigger"]}</td><td><b>{SPECS[k]["durationMs"]} ms</b><small>{SPECS[k]["easingName"]} · {SPECS[k]["easing"]}</small></td><td>{SPECS[k]["guard"]} <b>Dedupe:</b> {SPECS[k]["dedupe"]}</td><td>{SPECS[k]["reducedMotion"]}</td></tr>"""
        for k in ORDER)
    current_rows = [
        ("""<b>focus</b> one-shot""", """320 ms""", """reading 600 ms + building 480 ms + assigned 320 ms""", """Reading/searching leans 2 degrees (4 degrees expressive) and scans twice then settles; building/testing dips twice on phase change; assigned lifts and nods once per new assignment."""),
        ("""<b>look-up</b>""", """One-shot, 700 ms timer""", """waiting 350 ms""", """One upward glance from the attentive pose (eyes raised 2 px) when an approval or question appears; approval and action stay visible; no repeated nudging."""),
        ("""<b>send / receive</b>""", """360 ms""", """handoff 420 ms""", """Paired sender glance and recipient perk-up only when both faces are visible; direction follows layout (right in a lane, down in the vertical strip); layout and scroll preserved."""),
        ("""<b>success</b>""", """180 ms nod and smile""", """verified 450 ms""", """One hop with smiling eyes once per verified result; expressive adds one halo opacity step; checklist completion alone is insufficient; failed, stale and unverified results never celebrate."""),
        ("""<b>failed settle</b>""", """180 ms""", """failure 180 ms""", """Durable face stays (X-eyed failed face, or last-known face for a stale session); quiet settle only; no bounce, flash, distress or halo step; the specific recovery action carries the message."""),
        ("""<b>New</b>""", """—""", """assigned 320 ms""", """One reaction when an assignment is confirmed; never on initial paint, reconnect or history reload."""),
    ]
    current_table = "".join("""<tr><td>""" + a + """</td><td>""" + b + """</td><td>""" + c + """</td><td>""" + d + """</td></tr>""" for a, b, c, d in current_rows)
    spec_content = (
        """<p class="provider-sub">Bot reactions at Pass 619. Specs are recorded in tokens/orbyn-native-feel-tokens.json under motion.botReactions; the timings below replace the current one-shot durations where they differ. Existing durable states (thinking, working, compacting, waiting, failed) remain the base pose.</p>"""
        + """<div class="callout"><b>Pass 619 reconciliation</b><ul class="key-list"><li><b>Reading:</b> 2-degree subtle / 4-degree expressive lean and 2 px shift; bounds, frame cards and CSS agree.</li><li><b>Expressive halo:</b> one opacity step 1 → 0.55 → 1 on assigned, reading, building, waiting, handoff-recipient and verified; none on failure or the handoff sender.</li><li><b>Waiting durable pose:</b> eyes raised and widened 2 px; the glance adds 2.5 px; static glance 4.5 px.</li><li><b>Failure:</b> durable X-eyed face stays; a lost-connection row keeps its last-known face and the Team connection row carries recovery.</li><li><b>Handoff:</b> right in a horizontal lane, down in the vertical thread strip.</li><li><b>Team tab lost connection:</b> new frames crew-team-offline and crew-team-disconnected cover copy, action and motion.</li></ul></div>"""
        + """<h3 class="provider-h">Triggers, timing, bounds and guards</h3>"""
        + """<div class="table-wrap"><table class="data-table"><thead><tr><th scope="col">Reaction</th><th scope="col">Trigger</th><th scope="col">Timing</th><th scope="col">Guard and dedupe</th><th scope="col">Reduced motion</th></tr></thead><tbody>""" + spec_rows + """</tbody></table></div>"""
        + """<h3 class="provider-h">Current app reactions to proposed reactions</h3>"""
        + """<div class="table-wrap"><table class="data-table"><thead><tr><th scope="col">Current</th><th scope="col">Now</th><th scope="col">Proposed</th><th scope="col">Change</th></tr></thead><tbody>""" + current_table + """</tbody></table></div>"""
        + """<div class="callout"><b>Shared rules for every reaction</b><ul class="key-list"><li>Event-driven only: one reaction per event + attempt. A consumed key never replays through reconnect, virtualization or history reload; the consumed set is capped.</li><li>Transform and opacity only, inside fixed bounds; no ancestor transform and zero layout shift. No sound.</li><li>Subtle, Expressive and Off; reduced motion wins over all three. Small icons and compact faces stay still with static alternatives.</li><li>Expressive halo is one opacity step on the halo element, never on the face or layout; handoff directs the glance by layout (right in a lane, down in the vertical strip).</li><li>Stop timers in hidden panes and offscreen rows; no hidden animation work. 20 simultaneous faces are tested under synthetic load.</li><li>Never celebrate a failed, stale or unverified result; never nudge repeatedly while waiting for a person; never restart reading per tool event.</li><li>Preserve each bot’s existing shape, colour, eyes, halo and personality; a reaction is additive, never a replacement identity.</li><li>Use Replay to review a reaction. The existing crew-motion frames (crew-handoff, crew-waiting, crew-quota, crew-verified) remain the durable-state illustrations; crew-team-offline and crew-team-disconnected cover the Team-tab lost-connection state.</li></ul></div>"""
        + controls(("Motion controls", "bot-motion-controls", "primary"), ("Handoff", "bot-motion-handoff"), ("Failure", "bot-motion-failure"), ("Team offline", "crew-team-offline"))
    )
    stage("bot-motion-spec", "Bot motion specification",
        """Complete motion spec: triggers, timings, easing, bounds, guards, dedupe by event and attempt, reduced-motion alternatives and the mapping from the current app reactions. Pass 619 reconciles reading, expressive halo, waiting, failure, handoff direction and Team-tab connection states.""", spec_content)


def motion_css():
    return MOTION_CSS
