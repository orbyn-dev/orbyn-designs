"""Preview blocks for the orbyn.dev design: iframes of out/previews/*.html, plus the
review-page script that syncs theme and motion into them."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(os.path.dirname(HERE), "out", "previews_meta.json")))

LAZY_NOTE = ("Previews are iframes with loading=\"lazy\" and a fixed aspect-ratio box, so nothing shifts as they load. "
             "Only the home hero is eager. Budget: largest contentful paint under 2.5 s, one app's CSS per preview file.")
HERO_NOTE = ("The hero previews are loading=\"eager\" inside one fixed aspect-ratio box (no layout shift); every other preview on the page is lazy. "
             "Budget: largest contentful paint under 2.5 s on a mid-range phone. Screens are early designs and may change.")


def ratio(stem):
    m = META[stem]
    return m["w"], m["h"] + m["gut"]


def pv(stem, title=None, eager=False, cls="", style="", walk=False):
    w, h = ratio(stem)
    t = (title or META[stem]["title"]).replace('"', "&quot;")
    ld = "eager" if eager else "lazy"
    return (f'<div class="pvb {cls}{" pvw" if META[stem].get("walk") else ""}" style="aspect-ratio:{w}/{h};{style}">'
            f'<iframe class="pvf" src="previews/{stem}.html" loading="{ld}" title="{t}" tabindex="-1"></iframe></div>')


def fig(stem, cap, head=None, **kw):
    h = f"<b>{head}</b> " if head else ""
    return f'<figure class="pvfig">{pv(stem, **kw)}<figcaption>{h}{cap}</figcaption></figure>'


def hero():
    """Product line on one account: Notes (back) and the Planner task panel with its linked note,
    with small Studio and Engineering tiles bleeding off the foot."""
    def box(stem, l, t, w, z):
        return f'<div class="pvh" style="left:{l}%;top:{t}%;width:{w}%;z-index:{z}">{pv(stem, eager=True)}</div>'
    return ('<div class="pvhero" role="group" aria-label="Orbyn Planner, Notes, Studio and Engineering on one account">'
            + box("notes-editor", 0, 7.5, 57.5, 1) + box("planner-task-notes", 38.5, 0, 61.5, 3)
            + box("studio-editor", 9, 66, 29, 4) + box("eng-gate", 60, 70, 27, 4) + '</div>')


APPKEYS = {
    "pl": dict(hero="planner-today", strip=[("planner-task-notes", "A task with its linked notes."), ("planner-week", "Week view with your other calendars."), ("planner-board", "Boards for projects.")],
               gal=[("planner-today", "Today", "Events and tasks, in order."), ("planner-board", "Board", "Projects as columns."),
                    ("planner-week", "Calendar week", "Events, overlaps and what is due."), ("planner-task-notes", "Task and notes", "A task panel with linked notes."),
                    ("planner-booking", "Booking", "Pages that read only your busy times.")],
               phones=[("planner-phone-week", "Week"), ("planner-phone-task", "Task")], walk="walk-planner-quick-add",
               walkcap="Quick add: type “dentist friday 3pm” and it lands on your calendar."),
    "no": dict(hero="notes-editor", strip=[("notes-linked-task", "A note linked to a Planner task."), ("notes-study", "Study sessions from your notes."), ("notes-journal", "A private daily Journal.")],
               gal=[("notes-editor", "Editor", "Headings, to-dos and links to tasks."), ("notes-linked-task", "Linked task", "The task shows the note it links."),
                    ("notes-study", "Study session", "Flashcards, reviewed on a schedule."), ("notes-journal", "Journal", "A private page for each day."),
                    ("notes-journal-month", "Journal month", "A bar per day, for any number of habits."), ("notes-journal-web-lock", "Locked Journal", "On the web it opens with a Journal passcode.")],
               phones=[("notes-phone", "Notes")], walk="walk-notes-link-task", walkcap="Link a note to a task: type [[ and pick it."),
    "st": dict(hero="studio-editor", strip=[("studio-storyboard", "A storyboard you approve."), ("studio-editor", "Canvas and timeline."), ("studio-export-queue", "Exports run on your Mac.")],
               gal=[("studio-storyboard", "Storyboard", "Scenes proposed; nothing renders until you approve."), ("studio-editor", "Canvas and timeline", "Edit lines and timing."),
                    ("studio-export-queue", "Export queue", "Renders while you keep editing."), ("studio-feed-preview", "Feed preview", "See a post in the feed. You publish.")],
               phones=[("studio-phone-queue", "Export queue")], walk="walk-studio-lyric-video", walkcap="From a prompt and a song to an exported lyric video."),
    "en": dict(hero="eng-console", strip=[("eng-console", "A thread with a side panel."), ("eng-memory", "One memory for your agents."), ("eng-gate", "A review gate before each commit.")],
               gal=[("eng-console", "Console thread", "An agent at work; it asks before it acts."), ("eng-diff", "Side panel diff", "Changes beside the conversation."),
                    ("eng-memory", "Memory", "Lessons you approve, kept for any agent."), ("eng-gate", "Review gate", "Findings ranked before a commit."),
                    ("eng-tool-calls", "Tool calls", "Every command and edit, in rows.")],
               phones=[("eng-phone", "Thread")], walk="walk-eng-approve-gate", walkcap="Approve a command, then read the review gate’s findings."),
}


def strip(k, names):
    a = APPKEYS[k]
    items = "".join(f'<figure class="pvfig">{pv(s)}<figcaption>{c}</figcaption></figure>' for s, c in a["strip"])
    return (f'<div class="pvstrip"><div class="pvsh">{names["icon"]}<b>{names["name"]}</b>{names["status"]}</div>'
            f'<div class="pvgrid g3">{items}</div></div>')


def gallery(k):
    a = APPKEYS[k]
    items = "".join(f'<figure class="pvfig">{pv(s)}<figcaption><b>{h}</b> {c}</figcaption></figure>' for s, h, c in a["gal"])
    ph = "".join(f'<figure class="pvfig ph">{pv(s, style="max-width:230px;margin:0 auto")}<figcaption><b>Phone</b> {h}</figcaption></figure>' for s, h in a["phones"])
    return f'<div class="pvgal"><div class="pvgrid g3">{items}</div><div class="pvphones">{ph}</div></div>'


def walk(k):
    a = APPKEYS[k]
    return f'<figure class="pvfig pvwalk">{pv(a["walk"])}<figcaption><b>Walkthrough</b> {a["walkcap"]}</figcaption></figure>'


def heading(t, sub=""):
    s = f'<span class="t3">{sub}</span>' if sub else ""
    return f'<div class="pvh2"><b>{t}</b>{s}</div>'


CSS = """
.pvb{position:relative;width:100%;min-width:0;contain:layout paint;border-radius:10px}
.pvb iframe{position:absolute;left:0;top:0;width:100%;height:100%;border:0;background:transparent;color-scheme:light dark}
.pvhero{position:relative;margin:6px 40px 0;aspect-ratio:1080/560;overflow:hidden;border-radius:16px}
.pvh{position:absolute}
.pvh iframe{filter:drop-shadow(0 16px 30px rgba(0,0,0,.2))}
.pvgrid{display:grid;gap:18px 16px}.pvgrid.g3{grid-template-columns:repeat(3,minmax(0,1fr))}.pvgrid.g2{grid-template-columns:repeat(2,minmax(0,1fr))}
.pvfig{margin:0;display:flex;flex-direction:column;gap:6px;min-width:0}
.pvfig figcaption{font-size:12.5px;line-height:1.45;color:var(--t3)}.pvfig figcaption b{font-weight:500;color:var(--t1)}
.pvstrip{padding:0 40px;display:flex;flex-direction:column;gap:10px}
.pvsh{display:flex;align-items:center;gap:8px;color:var(--t1);font-size:14px}.pvsh b{font-weight:500}
.pvblk{padding:0 40px;display:flex;flex-direction:column;gap:12px}
.pvh2{display:flex;align-items:baseline;gap:10px;color:var(--t1);font-size:18px;font-weight:500;letter-spacing:-.01em}.pvh2 .t3{font-size:12.5px;font-weight:400}
.pvgal{display:grid;grid-template-columns:minmax(0,1fr) 250px;gap:22px;align-items:start}
.pvphones{display:flex;flex-direction:column;gap:14px}
.pvhdr{display:grid;grid-template-columns:340px minmax(0,1fr);gap:28px;padding:30px 40px 18px;align-items:center}
.app.tab .pvhero{margin:6px 24px 0}
.app.tab .pvblk,.app.tab .pvstrip{padding:0 24px}
.app.tab .pvgrid.g3{grid-template-columns:repeat(2,minmax(0,1fr))}
.app.tab .pvgal{grid-template-columns:minmax(0,1fr)}.app.tab .pvphones{flex-direction:row;justify-content:center}.app.tab .pvphones .pvfig{width:230px}
.app.tab .pvhdr{grid-template-columns:minmax(0,1fr);padding:30px 24px 14px}
.phone .pvstack{display:flex;flex-direction:column;gap:14px;padding:6px}
.phone .pvstack .pvfig.ph .pvb{max-width:250px;margin:0 auto}
.pvopen{font-size:12px;color:var(--t4);text-align:center;padding:2px 0}
.pvdimwrap{position:relative;flex:1;min-height:700px;overflow:hidden}
.pvsheet{position:absolute;left:0;right:0;bottom:0;height:62%;background:var(--main);border-radius:18px 18px 0 0;box-shadow:0 -10px 30px rgba(0,0,0,.25),0 0 0 1px var(--line2);display:flex;flex-direction:column;overflow:hidden}
.pvsh2{display:flex;align-items:center;gap:8px;padding:14px 12px 8px;position:relative;color:var(--t1)}.pvsh2 b{font-weight:500}.pvsh2 .icb{margin-left:auto}
.pvgrab{position:absolute;left:50%;top:5px;width:36px;height:4px;border-radius:2px;background:var(--line2);transform:translateX(-50%)}
.pvscroll{flex:1;overflow:auto;padding:0 10px}.pvscroll .pvb{flex:none}
.pvnote{padding:0 40px;font-size:12px;color:var(--t4)}
html.rm .app:has(.pvw){height:auto!important}html.rm .app:has(.pvw) .site2{overflow:visible}
@media (prefers-reduced-motion:reduce){.app:has(.pvw){height:auto!important}.app:has(.pvw) .site2{overflow:visible}}
"""

# Review-page script: sync Light/Dark/Dim and Motion into every preview iframe; size reduced-motion sequences.
JS = """<script>
(function(){
  var reduce=false;
  function cur(){var a=document.querySelector('.app[data-th]');return a?a.dataset.th:'light'}
  function all(){return document.querySelectorAll('iframe.pvf')}
  function send(f,m){try{f.contentWindow.postMessage(m,'*')}catch(e){}}
  function theme(v){all().forEach(function(f){send(f,{type:'orbyn-theme',value:v})})}
  function motion(){all().forEach(function(f){if(f.closest('.pvw'))send(f,{type:'orbyn-motion',reduce:reduce})})}
  var th=document.getElementById('th');
  if(th)th.addEventListener('click',function(e){var b=e.target.closest('button');if(b)theme(b.dataset.v)});
  document.addEventListener('load',function(e){var f=e.target;if(f&&f.tagName==='IFRAME'&&f.classList.contains('pvf')){send(f,{type:'orbyn-theme',value:cur()});if(f.closest('.pvw')&&reduce)send(f,{type:'orbyn-motion',reduce:true})}},true);
  var mo=document.getElementById('mo');
  if(mo)mo.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;reduce=b.dataset.m==='reduce';
    mo.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});
    document.documentElement.classList.toggle('rm',reduce);motion()});
  addEventListener('message',function(e){var d=e.data;if(!d||d.type!=='orbyn-height')return;
    all().forEach(function(f){if(f.contentWindow!==e.source)return;var b=f.closest('.pvb');if(!b)return;
      if(d.value>0){b.style.aspectRatio='auto';b.style.height=d.value+'px'}else{b.style.height='';b.style.aspectRatio=b.dataset.ar||''}})});
  all().forEach(function(f){var b=f.closest('.pvb');if(b)b.dataset.ar=b.style.aspectRatio});
})();
</script>"""

MOTION_SEG = ('<div class="seg"><span>Motion</span><div role="group" aria-label="Motion" id="mo">'
              '<button type="button" data-m="on" aria-pressed="true">On</button><button type="button" data-m="reduce" aria-pressed="false">Reduced</button></div></div>')
