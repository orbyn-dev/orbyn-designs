# Study (Planned) frames for Orbyn Notes Designs.
# Executed inside kit/notes.py (see the exec call there): it uses that module's helpers
# (win, ph, sb, ib, chip, status, btn, ghost, field, kv, srow, tgl, phone, phones, dlgrid,
# bare, settings, seg, sel, note_ed, editor_win, nrow, trow_d ...).

PLN = status("Planned", "planned", False)


def hd(title, sub="", acts=""):
    return ph(title, sub, PLN + acts)


def st_win(body, title="Study", sub="", acts="", on="study", style="", crumb=None):
    return win(crumb or title, hd(title, sub, acts) + body, app="Orbyn Notes", sidebar=sb(on), style=style)


def cmp_win(inner, crumb="Study · Biology: chapter 5", w=760, h=560):
    return win(crumb, inner, app="Orbyn Notes", style="width:" + str(w) + "px;height:" + str(h) + "px")


def center(inner, w=480):
    return ('<div style="flex:1;display:grid;place-items:center;background:var(--main);padding:12px">'
            '<div style="width:' + str(w) + 'px;max-width:100%;display:flex;flex-direction:column;align-items:center;gap:14px">' + inner + '</div></div>')


def note_cap(txt):
    return '<span class="cap">' + txt + '</span>'


def kb(k):
    return '<i class="kb">' + k + '</i>'


GRADES = [("Again", "10 min", "1"), ("Hard", "2 d", "2"), ("Good", "4 d", "3"), ("Easy", "9 d", "4")]


def grades(cols=4, picked=None):
    cells = ""
    for n, d, k in GRADES:
        extra = ' style="box-shadow:inset 0 0 0 1.5px var(--t1)"' if picked == n else ""
        cells += '<span' + extra + '>' + n + '<small>' + d + '</small>' + kb(k) + '</span>'
    return '<div class="rate" style="margin-top:12px;grid-template-columns:repeat(' + str(cols) + ',1fr)">' + cells + '</div>'


def rev_top(n, of, extra=""):
    pct = int(n * 100 / of)
    return ('<div style="display:flex;align-items:center;gap:12px;padding:16px 24px"><div class="prog" style="flex:1" aria-label="Card ' + str(n) + ' of ' + str(of) + '">'
            '<i style="width:' + str(pct) + '%"></i></div><span class="t3">' + str(n) + ' of ' + str(of) + '</span>' + extra + PLN + ib("x", "End session") + '</div>')


Q_KREBS = "Which molecule carries electrons from the Krebs cycle to the electron transport chain?"
A_KREBS = "NADH and FADH2"
DECK = "Biology: chapter 5"

# ---------- Study home and decks ----------


def trow_d(n, src, cards, due, last):
    return ('<div class="tr" style="grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) 80px 90px 110px"><span style="color:var(--t1)">' + n + '</span><span class="t3">' + src + '</span><span class="t3">' + str(cards) + '</span>'
            '<span>' + (status(due + " due", "info", False) if due != "0" else status("Nothing due", "neutral", False)) + '</span><span class="t3">' + last + '</span></div>')



def deck_rows():
    return (trow_d(DECK, "Note · " + DECK, 24, "7", "Yesterday")
            + trow_d("Exam study plan", "Note · Exam study plan", 18, "5", "Today")
            + trow_d("Portuguese basics", "Note · Pastel de nata, Lisbon", 40, "0", "5 Nov")
            + trow_d("Spring launch FAQ", "Note · Spring launch checklist", 12, "0", "2 Nov"))


DECK_HEAD = ('<div class="tr h" style="grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) 80px 90px 110px"><span>Deck</span><span>Made from</span><span>Cards</span><span>Due</span><span>Last studied</span></div>')


def fc_bars(vals, h=84, labels=True, today=0):
    mx = max(vals)
    cols = ""
    for i, v in enumerate(vals):
        bh = max(4, int(v * h / mx))
        col = "var(--t1)" if i == today else "var(--t3)"
        lab = "Today" if i == 0 else str(7 + i)
        cols += ('<div style="flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:4px;height:' + str(h + 36) + 'px">'
                 '<span class="t3" style="font-size:11px">' + str(v) + '</span><div style="width:100%;max-width:26px;height:' + str(bh) + 'px;border-radius:5px;background:' + col + '"></div>'
                 + ('<span class="cap">' + lab + '</span>' if labels else '') + '</div>')
    return '<div role="img" aria-label="Reviews due over the next 14 days" style="display:flex;gap:6px;align-items:flex-end">' + cols + '</div>'


FC14 = [12, 9, 14, 8, 11, 6, 10, 13, 7, 9, 12, 8, 6, 10]

home_body = ('<div class="pad"><div class="grid3">'
             '<div class="stat"><small>Due today</small><b>12</b></div><div class="stat"><small>Reviewed this week</small><b>86</b></div><div class="stat"><small>Remembered</small><b>91%</b></div></div>'
             '<div class="tbl" style="margin-top:8px">' + DECK_HEAD + deck_rows() + '</div>'
             '<div class="card" style="margin-top:12px;gap:8px"><div style="display:flex;align-items:center"><b style="font-weight:500;color:var(--t1)">Next 7 days</b>'
             '<span class="t3" style="margin-left:auto">Streak 5 days</span></div>' + fc_bars(FC14[:7], h=44) + '</div></div>')
st_home = st_win(home_body, "Study", "12 cards due today", ghost("New deck", "plus") + btn("Study 12 cards", "play"))

st_home_empty = st_win('<div class="empty"><span class="icb fill" style="width:40px;height:40px;border-radius:12px">' + ic("cards", sm=False) + '</span>'
                       '<h4>Make your first card from a note</h4>'
                       '<p style="max-width:460px">Select words in any note and choose Make a card. Cards come back just before you would forget them, so there is nothing to catch up on.</p>'
                       '<div style="display:flex;gap:6px">' + btn("Open a note", "note") + ghost("Import from Anki or CSV", "download") + '</div></div>',
                       "Study", "No decks yet")


def skel_rows(n=4):
    return "".join('<div class="skelrow"><span class="skel" style="width:' + w + '%"></span><span class="skel" style="width:' + v + '%"></span></div>' for w, v in [("40", "60"), ("55", "35"), ("30", "50"), ("48", "28")][:n])


st_home_loading = st_win('<div class="pad"><div class="grid3"><div class="stat"><span class="skel" style="width:60%"></span></div><div class="stat"><span class="skel" style="width:50%"></span></div>'
                         '<div class="stat"><span class="skel" style="width:40%"></span></div></div><div style="margin-top:8px">' + skel_rows() + '</div>'
                         '<p class="cap" style="margin-top:10px">Shown only if loading takes longer than 400 ms. Static, no shimmer.</p></div>', "Study", "Loading decks")

st_home_error = st_win('<div class="pad"><div class="banner err">' + ic("alert", style="color:var(--red)") + '<span><b style="font-weight:500;color:var(--red)">Couldn’t load your decks.</b> '
                       'Your cards are safe on this device.</span><div class="end">' + ghost("Try again", kind="ghost sm") + '</div></div></div>', "Study", "")

st_home_offline = st_win('<div class="pad"><div class="banner">' + ic("cloudoff") + '<span>You’re offline. Reviews are saved on this device and sync when you’re back.</span></div>'
                         '<div class="tbl" style="margin-top:8px">' + DECK_HEAD + deck_rows() + '</div></div>', "Study", "12 cards due today",
                         btn("Study 12 cards", "play"))

# phone: home, deck, progress, review


def tab_study(on="Study"):
    return tab5(on)


def phone_deck_row(n, d, due):
    return ('<div class="noteli"><b>' + n + '</b><small>' + d + '</small>' + ('<span style="margin-top:4px">' + status(str(due) + " due", "info", False) + '</span>' if due else '') + '</div>')


ph_home = phone("Study", "12 cards due today " + PLN,
                '<span class="btn lg" style="justify-content:center">' + ic("play") + 'Study 12 cards</span>'
                '<div class="grid3" style="margin:12px 0;grid-template-columns:repeat(3,1fr)"><div class="stat"><small>Reviewed</small><b>86</b></div><div class="stat"><small>Kept</small><b>91%</b></div><div class="stat"><small>Streak</small><b style="color:var(--t3)">5 d</b></div></div>'
                + phone_deck_row(DECK, "24 cards · studied yesterday", 7) + phone_deck_row("Exam study plan", "18 cards · studied today", 5)
                + phone_deck_row("Portuguese basics", "40 cards", 0) + phone_deck_row("Spring launch FAQ", "12 cards", 0), tabbar=tab_study())
ph_home_off = phone("Study", "Offline " + PLN, '<div class="banner" style="margin-bottom:8px">' + ic("cloudoff") + '<span>You’re offline. Reviews are saved on this device and sync when you’re back.</span></div>'
                    + phone_deck_row(DECK, "24 cards", 7) + phone_deck_row("Exam study plan", "18 cards", 5), tabbar=tab_study())
st_home_phone = phones(ph_home, ph_home_off)

CARD_ROWS = [("Which molecule carries electrons…", "Basic", "Today", DECK), ("Where does glycolysis take place?", "Basic", "Tomorrow", DECK),
             ("Net ATP from glycolysis per glucose", "Reversed", "In 4 days", DECK), ("The [...] is the final electron acceptor", "Fill in the blank", "In 9 days", DECK),
             ("Why does fermentation regenerate NAD+?", "Basic", "In 12 days", DECK)]
deck_tbl = ('<div class="tbl" style="margin-top:6px"><div class="tr h" style="grid-template-columns:minmax(0,1.6fr) 130px 100px minmax(0,1fr)"><span>Card</span><span>Type</span><span>Due</span><span>From</span></div>'
            + "".join('<div class="tr" style="grid-template-columns:minmax(0,1.6fr) 130px 100px minmax(0,1fr)"><span style="color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + a + '</span><span class="t3">' + b + '</span><span class="t3">' + c + '</span><span class="t3">Note · ' + d + '</span></div>' for a, b, c, d in CARD_ROWS)
            + '</div>')
st_deck = st_win('<div class="pad">' + pills(["All 24", "Due 7", "New 3", "Learned 14"]) + deck_tbl
                 + '<div class="card" style="margin-top:12px;gap:4px"><span class="t3">Made from</span><span style="color:var(--t1)">Note · ' + DECK + '</span><span class="cap">Cards link back to the passage they came from.</span></div></div>',
                 DECK, "24 cards · 7 due", ghost("Add card", "plus") + ghost("Import", "download") + ghost("Export", "up") + btn("Study 7 cards", "play"), crumb="Study · " + DECK)
st_deck_empty = st_win('<div class="empty"><span class="icb fill" style="width:40px;height:40px;border-radius:12px">' + ic("cards", sm=False) + '</span><h4>No cards in this deck yet</h4>'
                       '<p style="max-width:440px">Select words in the note and choose Make a card, or add one by hand.</p>'
                       '<div style="display:flex;gap:6px">' + btn("Open the note", "note") + ghost("Add card", "plus") + '</div></div>', DECK, "0 cards", crumb="Study · " + DECK)
ph_deck = phone(back="Study", body='<div style="display:flex;flex-direction:column;gap:10px"><b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">' + DECK + '</b>'
                '<span class="t3">24 cards · 7 due</span><span class="btn lg" style="justify-content:center">' + ic("play") + 'Study 7 cards</span>'
                + pills(["All", "Due", "New"]) + "".join('<div class="noteli"><b>' + a + '</b><small>' + b + ' · ' + c + '</small></div>' for a, b, c, d in CARD_ROWS[:4])
                + '</div>', head_acts=PLN + ib("more", "Deck menu"), tabbar=tab_study())
ph_deck_empty = phone(back="Study", body='<div class="lockc" style="margin-top:80px"><span class="icb fill" style="width:44px;height:44px;border-radius:14px">' + ic("cards", sm=False) + '</span><b>No cards in this deck yet</b>'
                      '<p>Select words in the note and choose Make a card.</p>' + btn("Open the note", "note") + '</div>', head_acts=PLN + ib("more", "Deck menu"), tabbar=tab_study())
st_deck_phone = phones(ph_deck, ph_deck_empty)

# ---------- Review ----------
CARD_CAP = '<span class="cap">' + DECK + '</span>'
st_review_front = cmp_win(rev_top(4, 12) + center('<div class="flash2" style="width:100%">' + CARD_CAP + '<div class="q">' + Q_KREBS + '</div>'
                          '<span style="margin-top:14px">' + btn("Show answer", kind="btn lg") + '</span><span class="cap">Space</span></div>', 520))
back_card = ('<div class="flash2" style="width:100%">' + CARD_CAP + '<div class="t3" style="font-size:13px">' + Q_KREBS + '</div><div style="height:1px;background:var(--line2);width:100%"></div>'
             '<div class="a" style="font-size:18px;color:var(--t1)">' + A_KREBS + '</div>' + grades() + '<span class="cap">Press 1, 2, 3 or 4. The date under each button is the next review.</span></div>')
st_review_back = cmp_win(rev_top(4, 12) + center(back_card, 560))
undo_toast = ('<div class="toast" role="status" style="right:auto;left:50%;transform:translateX(-50%);bottom:24px"><span>Graded Good · next review in 4 days</span><span class="ta">' + ghost("Undo", kind="ghost sm") + '<span class="cap">⌘Z</span></span></div>')
st_review_undo = win("Study · " + DECK, rev_top(5, 12) + center('<div class="flash2" style="width:100%">' + CARD_CAP + '<div class="q">Where does glycolysis take place?</div><span style="margin-top:14px">' + btn("Show answer", kind="btn lg") + '</span><span class="cap">Space</span></div>', 520)
                     + undo_toast, app="Orbyn Notes", style="width:760px;height:560px")
st_review_done = cmp_win(center('<div style="width:100%;display:flex;flex-direction:column;gap:14px"><div style="display:flex;gap:8px">' + status("Done for today", "ok") + PLN + '</div>'
                                '<b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">12 cards reviewed</b>'
                                '<p class="t3" style="margin:0">That is everything due. Nothing is waiting for you.</p>'
                                '<div class="card"><span class="t3">Next review</span><span style="color:var(--t1)">Tomorrow, 09:00 · 5 cards</span></div>'
                                '<div style="display:flex;gap:6px">' + btn("Done") + ghost("Study more") + '</div>'
                                '<span class="cap">Study more shows cards that are not due yet. It never changes your schedule beyond normal grading.</span></div>', 420))
st_review_offline = cmp_win(rev_top(4, 12, '<span class="status">' + ic("cloudoff") + 'Saved on this device</span>') + center(back_card, 560))
ph_rev_front = phone(back="Study", body='<div style="display:flex;align-items:center;gap:10px;padding-bottom:12px"><div class="prog" style="flex:1" aria-label="Card 4 of 12"><i style="width:33%"></i></div><span class="t3">4 of 12</span></div>'
                     '<div class="flash2" style="width:100%;padding:36px 20px">' + CARD_CAP + '<div class="q" style="font-size:18px">Where does glycolysis take place?</div></div>'
                     '<div style="margin-top:16px;display:flex;justify-content:center">' + btn("Show answer", kind="btn lg") + '</div>', head_acts=PLN + ib("x", "End session"))
ph_rev_back = phone(back="Study", body='<div style="display:flex;align-items:center;gap:10px;padding-bottom:12px"><div class="prog" style="flex:1"><i style="width:33%"></i></div><span class="t3">4 of 12</span></div>'
                    '<div class="flash2" style="width:100%;padding:28px 20px">' + CARD_CAP + '<div class="t3" style="font-size:13px">Where does glycolysis take place?</div><div style="height:1px;background:var(--line2);width:100%"></div>'
                    '<div class="a" style="font-size:17px;color:var(--t1)">In the cytoplasm</div></div>' + grades(2), head_acts=PLN + ib("x", "End session"))
ph_rev_undo = phone(back="Study", body='<div style="display:flex;align-items:center;gap:10px;padding-bottom:12px"><div class="prog" style="flex:1"><i style="width:42%"></i></div><span class="t3">5 of 12</span></div>'
                    '<div class="flash2" style="width:100%;padding:36px 20px">' + CARD_CAP + '<div class="q" style="font-size:18px">How many net ATP does glycolysis make per glucose?</div></div>'
                    '<div style="margin-top:16px;display:flex;justify-content:center">' + btn("Show answer", kind="btn lg") + '</div>'
                    '<div class="toast static" role="status" style="margin-top:18px;justify-content:space-between"><span>Graded Good</span><span class="ta">' + ghost("Undo", kind="ghost sm") + '</span></div>', head_acts=PLN + ib("x", "End session"))
st_review_phone = phones(ph_rev_front, ph_rev_back, ph_rev_undo)

# ---------- Card types ----------


def face(label, text, strong=False):
    return ('<div class="flash2" style="width:100%;padding:22px 20px;gap:8px"><span class="cap">' + label + '</span>'
            '<div class="' + ("a" if strong else "q") + '" style="font-size:' + ("17px" if strong else "15px") + ';color:var(--t1)">' + text + '</div></div>')


def two_up(l, r, lab_l, lab_r):
    return ('<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;align-items:start;background:var(--bg);padding:24px;border-radius:12px">'
            '<div style="display:flex;flex-direction:column;gap:8px"><span class="cap">' + lab_l + '</span>' + l + '</div><div style="display:flex;flex-direction:column;gap:8px"><span class="cap">' + lab_r + '</span>' + r + '</div></div>')


def types_head(t):
    return '<div style="display:flex;gap:10px;align-items:center;margin-bottom:12px">' + PLN + '<b style="font-weight:500;color:var(--t1)">' + t + '</b></div>'


st_card_basic = bare(types_head("Basic card") + two_up(face("Front", Q_KREBS), face("Back", A_KREBS, True), "Question", "Answer")
                     + '<p class="t3" style="margin:12px 0 0">One question, one answer. Reviewed once.</p>')
st_card_reversed = bare(types_head("Reversed card") + two_up(face("Card 1 · front", "Glycolysis"), face("Card 1 · back", "Breaks glucose into two pyruvate", True), "Card 1 of 2", "")
                        + '<div style="height:14px"></div>' + two_up(face("Card 2 · front", "Breaks glucose into two pyruvate"), face("Card 2 · back", "Glycolysis", True), "Card 2 of 2", "")
                        + '<p class="t3" style="margin:12px 0 0">One entry is reviewed in both directions, as two cards with their own schedules. The deck counts them as 2 cards.</p>')
cloze_src = 'The Krebs cycle runs in the <mark class="hl">mitochondrial matrix</mark>. It passes electrons to NADH and FADH2.'
cloze_front = '<div class="flash2" style="width:100%;padding:22px 20px"><span class="cap">Front</span><div style="font-size:15px;color:var(--t1);line-height:1.6">The Krebs cycle runs in the <span style="display:inline-block;min-width:96px;border-bottom:2px solid var(--t3);color:var(--t3)">[...]</span>. It passes electrons to NADH and FADH2.</div></div>'
cloze_back = '<div class="flash2" style="width:100%;padding:22px 20px"><span class="cap">Back</span><div style="font-size:15px;color:var(--t1);line-height:1.6">The Krebs cycle runs in the <b style="font-weight:600;border-bottom:2px solid var(--t1)">mitochondrial matrix</b>. It passes electrons to NADH and FADH2.</div></div>'
st_card_cloze = bare(types_head("Fill in the blank") + '<div class="card" style="gap:6px;margin-bottom:14px"><span class="cap">Made by selecting words in a note</span><div style="color:var(--t2);line-height:1.6">' + cloze_src + '</div></div>'
                     + two_up(cloze_front, cloze_back, "In review: the blank shows [...]", "After Show answer") + '<p class="t3" style="margin:12px 0 0">Select more than one place to make several blanks. Each blank becomes its own card.</p>')
card_editor_dlg = ('<div class="dlg" style="width:520px"><div style="display:flex;align-items:center;gap:8px"><h4 style="margin:0">Edit card</h4>' + PLN + '</div>'
                   '<div class="fld"><label>Type</label>' + seg(["Basic", "Reversed", "Fill in the blank"], "Basic") + '</div>'
                   + field("Front", Q_KREBS) + field("Back", A_KREBS)
                   + '<div class="fld"><label>Deck</label><div class="inp"><span class="v">' + DECK + '</span><span style="margin-left:auto">' + ic("down") + '</span></div></div>'
                   + field("Tags", "krebs, respiration")
                   + '<div class="card" style="gap:6px"><span class="t3">From</span><div style="display:flex;align-items:center;gap:8px;color:var(--t1)">' + ic("note") + DECK + '<span style="margin-left:auto">' + ghost("Open in note", "right", kind="ghost sm") + '</span></div></div>'
                   '<div class="acts">' + ghost("Cancel") + btn("Save card") + '</div></div>')
st_card_editor = dlgrid(card_editor_dlg, h=700)
st_card_occlusion = bare('<div style="display:grid;place-items:center;padding:60px 0"><div class="lockc"><span class="icb fill" style="width:44px;height:44px;border-radius:14px">' + ic("image", sm=False) + '</span>'
                         '<div>' + PLN + '</div><b>Image occlusion is Planned for later</b><p>Hide parts of a picture and reveal them one by one. It has no design yet and comes after the card types on this page.</p></div></div>')

# ---------- Make cards while writing ----------
ED_P1 = "Cellular respiration releases energy from glucose in three stages: glycolysis, the Krebs cycle and the electron transport chain."


def bio_ed(sel_html, extra_inside_sel="", after=""):
    return ('<div class="ed"><h4>' + DECK + '</h4><div class="meta"><span class="pv"><span class="sw" style="background:' + STUDY[1] + '"></span>study</span><span>·</span><span>Edited today, 09:41</span></div>'
            '<p>' + ED_P1 + '</p><h5>Krebs cycle</h5>'
            '<p>The Krebs cycle runs in the mitochondrial matrix. It passes electrons to ' + sel_html + ', which carry them to the electron transport chain.</p>'
            '<p>Glycolysis happens earlier, in the cytoplasm, and makes 2 net ATP per glucose.</p>' + after + '</div>')


def sel_span(inner, pop=""):
    return '<span style="position:relative"><mark class="hl">' + A_KREBS + '</mark>' + inner + '</span>'


mk_tool = ('<span class="menu" style="left:-4px;bottom:calc(100% + 10px);flex-direction:row;align-items:center;gap:2px;padding:4px">'
           + ib("text", "Bold") + ib("link", "Link") + '<span style="width:1px;height:18px;background:var(--line2);margin:0 4px"></span>'
           '<span class="mi on" style="gap:7px">' + ic("cards") + 'Make a card</span></span>')
st_make_toolbar = editor_win(bio_ed(sel_span(mk_tool)), crumb=DECK, hx=PLN)
mk_pop = ('<span class="dlg" style="position:absolute;left:-4px;top:calc(100% + 10px);width:360px;z-index:6;font-size:12.5px;gap:10px;padding:16px">'
          '<span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1);font-size:14px">Make a card</b>' + PLN + '</span>'
          + seg(["Basic", "Reversed", "Fill in the blank"], "Fill in the blank").replace('class="segx"', 'class="segx" style="display:flex"')
          + '<span class="sel" style="width:100%;justify-content:space-between"><span>Deck · ' + DECK + '</span>' + ic("down") + '</span>'
          '<span class="card" style="gap:4px;font-size:12.5px"><span class="cap">Preview</span><span style="color:var(--t1);line-height:1.6">It passes electrons to <span style="border-bottom:2px solid var(--t3);color:var(--t3)">[...]</span>, which carry them to the electron transport chain.</span></span>'
          '<span class="t3">Linked to this note, so you can jump back to the passage.</span>'
          '<span class="acts">' + ghost("Cancel") + btn("Add card") + '</span></span>')
st_make_popover = editor_win(bio_ed(sel_span(mk_pop)), crumb=DECK, hx=PLN)
added_span = '<span style="border-bottom:1.5px dotted var(--t3)">' + A_KREBS + '</span>'
added_toast = ('<div class="toast" role="status"><span>Card added to ' + DECK + '</span><span class="ta">' + ghost("Undo", kind="ghost sm") + ghost("Open card", kind="ghost sm") + '</span></div>')
st_make_added = editor_win(bio_ed(added_span), crumb=DECK, overlay=added_toast, hx=PLN)
src_bar = ('<div class="banner" style="margin:6px 22px 4px">' + ic("cards") + '<span>From the card “Which molecule carries electrons…”. The passage is highlighted.</span><div class="end">' + ghost("Back to the card", "left", kind="ghost sm") + '</div></div>')
st_jump_source = editor_win(src_bar + bio_ed('<mark class="hl">' + A_KREBS + '</mark>'), crumb=DECK, hx=PLN)
ph_mk_body = ('<div style="display:flex;flex-direction:column;height:100%"><div style="display:flex;flex-direction:column;gap:10px;line-height:1.6;color:var(--t2)">'
              '<b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">' + DECK + '</b><span>The Krebs cycle runs in the mitochondrial matrix. It passes electrons to <mark class="hl">' + A_KREBS + '</mark>, which carry them on.</span></div>'
              '<div style="margin-top:auto"><div class="dlg" style="width:auto;border-radius:16px 16px 0 0;margin:0 -16px;padding:16px;gap:10px"><div style="display:flex;align-items:center;gap:8px"><b style="font-weight:500;color:var(--t1)">Make a card</b>' + PLN + '</div>'
              + seg(["Basic", "Reversed", "Blank"], "Basic") + '<span class="sel" style="width:100%;justify-content:space-between"><span>' + DECK + '</span>' + ic("down") + '</span>'
              '<div class="acts" style="flex-direction:column-reverse;align-items:stretch">' + ghost("Cancel", kind="ghost lg") + btn("Add card", kind="btn lg", style="justify-content:center") + '</div></div></div></div>')
ph_mk_tool = ('<div style="display:flex;flex-direction:column;height:100%"><div style="display:flex;flex-direction:column;gap:10px;line-height:1.6;color:var(--t2)">'
              '<b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">' + DECK + '</b><span>The Krebs cycle runs in the mitochondrial matrix. It passes electrons to <mark class="hl">' + A_KREBS + '</mark>, which carry them on.</span></div>'
              '<div class="ktool" role="toolbar" aria-label="Selection" style="margin-top:auto">' + ib("text", "Bold") + ib("link", "Link") + '<span class="mi on" style="gap:7px;margin-left:auto">' + ic("cards") + 'Make a card</span></div></div>')
st_make_phone = phones(phone(back="Notes", body=ph_mk_tool, head_acts=SAVED + PLN), phone(back="Notes", body=ph_mk_body, head_acts=SAVED + PLN))

# ---------- Planner link ----------
pl_rows = "".join('<div class="trow" style="grid-template-columns:22px minmax(0,1fr) 110px 70px"><span class="check' + (" done" if d else "") + '"></span><span class="tt">' + t + '</span><span class="tag"><span class="sw" style="background:' + c + '"></span>' + p + '</span><span class="due">' + du + '</span></div>'
                  for t, p, c, du, d in [("Study 12 cards", "Study", "#16a34a", "Today", False), ("Send launch announcement draft", "Spring launch", "#f97316", "Mon", False), ("Book hostel in Alfama", "Trips", "#3b82f6", "Fri", False)])
st_task_panel = ('<aside class="panel" style="width:380px" aria-label="Task"><div class="ptabs"><b style="font-weight:500;color:var(--t1);padding:0 4px">Task</b><span class="end">' + ib("x", "Close panel") + '</span></div>'
                 '<div class="pbody" style="padding:0 14px;gap:10px"><div style="font-size:16px;color:var(--t1);font-weight:500">Study 12 cards</div>' + kv("Due", "Today, 09:00") + kv("Made by", "Orbyn Notes · Study") + kv("Repeat", "Every day")
                 + '<div class="card" style="gap:6px"><div style="display:flex;align-items:center;gap:8px;color:var(--t1);font-weight:500">' + ic("cards") + 'Study · ' + DECK + ' and 1 more</div>'
                 '<span class="t3">The number updates as cards come due. The task is done when the session is done.</span><div style="display:flex;gap:6px;margin-top:4px">' + ghost("Open Study", "right", kind="ghost sm") + '</div></div>'
                 '<div class="cap">One task a day, not one per card. Planner shows the title and the link; the cards stay in Orbyn Notes.</div></div></aside>')
st_planner_task = win("Tasks", ph("Tasks", "3 open", PLN) + '<div class="ws" style="flex:1"><div class="pad" style="padding-top:8px">' + pl_rows + '</div>' + st_task_panel + '</div>', app="Orbyn Planner", sidebar=pl_side)
st_planner_settings = settings("Study",
                               '<div style="margin-bottom:8px">' + PLN + '</div>' + srow("Add a daily Study task to Planner", "One task, “Study N cards”, while cards are due. " + "Planned", tgl(True))
                               + srow("Task time", "When the task is due in Planner", sel("09:00", 100))
                               + srow("Only when cards are due", "No task on days with nothing due", tgl(True))
                               + srow("Spread cards before an exam", "Uses the exam date you set on a deck in Planner", tgl(True))
                               + srow("New cards per day", "", sel("10", 100)) + srow("Reviews per day", "", sel("100", 100)), h=700)
exam_dlg = ('<div class="dlg" style="width:520px"><div style="display:flex;align-items:center;gap:8px"><h4 style="margin:0">Deck settings · Exam study plan</h4>' + PLN + '</div>'
            + srow("Exam date", "Set on the Planner event “Biology exam”. Change it there.", '<span class="sel">12 Dec</span>' + ghost("Open in Planner", "right", kind="ghost sm"))
            + '<div class="card" style="gap:10px"><b style="font-weight:500;color:var(--t1)">About 18 cards a day until 12 Dec</b>' + fc_bars([18, 18, 17, 18, 18, 18, 17, 18], h=40, labels=False) + '<span class="cap">Cards are spread across the days before the exam. A missed day is picked up quietly the next day.</span></div>'
            + srow("Most new cards a day", "", sel("20", 100)) + srow("Most reviews a day", "", sel("120", 100))
            + '<div class="acts">' + ghost("Cancel") + btn("Save") + '</div></div>')
st_exam_spread = dlgrid(exam_dlg, h=640)

# ---------- Quiet progress ----------
st_progress_menu = '<span class="menu" style="left:0;top:calc(100% + 6px);width:170px"><span class="mi">' + ic("eye") + 'Hide streak</span></span>'
st_progress_body = ('<div class="pad"><div class="grid3"><div class="stat"><small>Remembered, last 30 days</small><b>91%</b></div><div class="stat"><small>Reviews this month</small><b>312</b></div><div class="stat"><small>Cards</small><b>94</b></div></div>'
                    '<div class="card" style="margin-top:12px;gap:10px"><div style="display:flex;align-items:center"><b style="font-weight:500;color:var(--t1)">Due in the next 14 days</b><span class="t3" style="margin-left:auto">Today is the stronger bar</span></div>' + fc_bars(FC14, h=80) + '</div>'
                    '<div class="card" style="margin-top:12px;gap:8px"><div style="display:flex;align-items:center"><b style="font-weight:500;color:var(--t1)">Remembered</b><span class="t3" style="margin-left:auto">Good and Easy answers</span></div>'
                    '<div class="meter"><i style="width:91%"></i></div><span class="t3">91% over the last 30 days</span></div>'
                    '<div style="display:flex;align-items:center;gap:8px;margin-top:14px"><span class="t3">Streak 5 days</span><span style="position:relative">' + ib("more", "Streak menu") + st_progress_menu + '</span></div>'
                    '<p class="cap">No badges and no rankings. The streak is plain text; hide it here or in Settings.</p></div>')
st_progress = st_win(st_progress_body, "Progress", "Study", ghost("Last 30 days", "down"), crumb="Study · Progress")
ph_progress = phone(back="Study", body='<div style="display:flex;flex-direction:column;gap:10px"><b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">Progress</b>'
                    '<div class="grid3" style="grid-template-columns:repeat(2,1fr)"><div class="stat"><small>Remembered</small><b>91%</b></div><div class="stat"><small>Reviews</small><b>312</b></div></div>'
                    '<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">Due in the next 14 days</b>' + fc_bars(FC14[:14], h=60, labels=False) + '<span class="cap">Today is the stronger bar</span></div>'
                    '<span class="t3">Streak 5 days</span></div>', head_acts=PLN, tabbar=tab_study())
st_progress_phone = phones(ph_progress)

# ---------- Import, export, sharing ----------
imp1 = ('<div class="dlg" style="width:340px"><div style="display:flex;align-items:center;gap:8px"><h4 style="margin:0">Import cards</h4>' + PLN + '</div>'
        '<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b>Anki deck (.apkg)</b><small>Cards, notes and review history come with it.</small></div></div>'
        '<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>CSV file</b><small>One card per row. You choose which column is which.</small></div></div>'
        '<div class="acts">' + ghost("Cancel") + btn("Choose file") + '</div></div>')
imp2 = ('<div class="dlg" style="width:360px"><h4>Match the columns</h4><p>orbyn-biology.csv · 38 rows</p>'
        '<div class="tbl"><div class="tr h" style="grid-template-columns:1fr 1fr"><span>Column</span><span>Use as</span></div>'
        '<div class="tr" style="grid-template-columns:1fr 1fr"><span>question</span><span class="sel">Front</span></div><div class="tr" style="grid-template-columns:1fr 1fr"><span>answer</span><span class="sel">Back</span></div>'
        '<div class="tr" style="grid-template-columns:1fr 1fr"><span>topic</span><span class="sel">Tags</span></div></div>'
        '<div class="card" style="gap:4px"><span class="cap">Preview · row 1</span><span style="color:var(--t1)">What is the Krebs cycle’s output?</span><span class="t3">3 NADH, 1 FADH2, 1 ATP</span></div>'
        '<div class="acts">' + ghost("Back") + btn("Import 38 cards") + '</div></div>')
imp3 = ('<div class="dlg" style="width:340px"><h4>Imported 38 cards</h4><div>' + status("Done", "ok") + '</div>'
        + kv("Cards", "38") + kv("New deck", "Biology CSV") + kv("Skipped", "2") + '<p>2 rows had an empty front or back and were skipped.</p><div class="acts">' + ghost("Show skipped") + btn("Open deck") + '</div></div>')
st_import = dlgrid(imp1, imp2, imp3, h=520)
st_import_error = dlgrid('<div class="dlg" style="width:420px"><div style="display:flex;align-items:center;gap:8px"><h4 style="margin:0">Import cards</h4>' + PLN + '</div>'
                         '<div class="banner err" style="align-items:flex-start">' + ic("alert", style="color:var(--red);margin-top:2px") + '<span><b style="font-weight:500;color:var(--red)">Couldn’t read this file.</b> Nothing was imported.</span></div>'
                         '<p>It may not be an Anki deck or a CSV file, or it may be damaged. Your cards were not changed.</p><div class="acts">' + ghost("Cancel") + btn("Choose another file") + '</div></div>', h=360)
exp_dlg = ('<div class="dlg" style="width:440px"><div style="display:flex;align-items:center;gap:8px"><h4 style="margin:0">Export “' + DECK + '”</h4>' + PLN + '</div>'
           '<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b>CSV</b><small>Front, back and tags. Scheduling is not included, so cards start fresh elsewhere.</small></div></div>'
           '<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>Anki deck (.apkg)</b><small>Keeps review history and due dates.</small></div></div>'
           '<p class="cap" style="margin:0">The file is not encrypted. Keep it somewhere safe.</p><div class="acts">' + ghost("Cancel") + btn("Export", "download") + '</div></div>')
st_export = dlgrid(exp_dlg, h=420)
shared_dlg = ('<div class="dlg" style="width:440px"><div style="display:flex;align-items:center;gap:8px"><h4 style="margin:0">Share “' + DECK + '”</h4>' + PLN + '</div>'
              '<p>Sharing decks is Planned until sharing exists. Until then, export a copy and send it yourself.</p><div class="acts">' + ghost("Export a copy", "download") + '<span class="btn dis">' + ic("share") + 'Share deck</span></div></div>')
st_shared_planned = dlgrid(shared_dlg, h=320)
ph_imp = phone(back="Study", body='<div style="display:flex;flex-direction:column;gap:10px"><b style="font-size:22px;font-weight:500;color:var(--t1);letter-spacing:-.02em">Import cards</b>'
               '<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b>Anki deck (.apkg)</b><small>Cards and history come with it.</small></div></div>'
               '<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>CSV file</b><small>Choose which column is which.</small></div></div>'
               + btn("Choose file", kind="btn lg", style="justify-content:center") + '<div class="banner err" style="align-items:flex-start;margin-top:8px">' + ic("alert", style="color:var(--red);margin-top:2px")
               + '<span><b style="font-weight:500;color:var(--red)">Couldn’t read this file.</b> Nothing was imported.</span></div></div>', head_acts=PLN)
st_import_phone = phones(ph_imp)

# ---------- Cards from your own agent ----------
agent_consent = ('<div class="dlg" style="width:480px"><div style="display:flex;align-items:center;gap:8px"><h4 style="margin:0">Let your agent make cards?</h4>' + PLN + '</div>'
                 '<div class="scope2"><span>' + ic("eye") + '</span><div><b>Read “' + DECK + '”</b><small>Only this note. Nothing else in your library.</small></div></div>'
                 '<div class="scope2"><span>' + ic("cards") + '</span><div><b>Write to the deck “' + DECK + '”</b><small>Cards wait for your review. Nothing is added until you keep it.</small></div></div>'
                 '<div class="scope2"><span>' + ic("lock") + '</span><div><b>Can’t delete anything</b><small>It can only propose new cards.</small></div></div>'
                 '<p class="t3">Runs on your own agent account. Orbyn doesn’t pay for or see the model calls.</p>'
                 '<div class="acts">' + ghost("Not now") + btn("Allow") + '</div></div>')
st_agent_consent = dlgrid(agent_consent, h=560)
st_agent_working = st_win('<div class="pad"><div class="banner info">' + '<i class="spin"></i><span>Your agent is reading “' + DECK + '”. This can take a minute. Nothing is added until you review it.</span><div class="end">' + ghost("Cancel", kind="ghost sm") + '</div></div>'
                          '<div style="margin-top:8px">' + skel_rows(3) + '</div></div>', "Make cards with your agent", DECK, crumb="Study · Make cards")
AG = [("Which molecule carries electrons from the Krebs cycle to the electron transport chain?", "NADH and FADH2", "kept", "paragraph 2"),
      ("Where does glycolysis take place?", "In the cytoplasm", "kept", "paragraph 3"),
      ("What is the final electron acceptor in aerobic respiration?", "Oxygen", "pend", "paragraph 4"),
      ("Krebs cycle location", "Mitochondrial matrix", "gone", "paragraph 2")]


def agcard(q, a, k, src):
    if k == "kept":
        lead, acts = '<span class="check done" aria-label="Kept"></span>', status("Kept", "ok", False) + ghost("Edit", kind="ghost sm")
    elif k == "gone":
        lead, acts = '<span class="check" aria-label="Discarded"></span>', status("Discarded", "planned", False) + ghost("Undo", kind="ghost sm")
    else:
        lead, acts = '<span class="check" aria-label="Not reviewed"></span>', ghost("Discard", kind="ghost sm") + ghost("Edit", kind="ghost sm") + btn("Keep", kind="btn sm")
    return ('<div class="sug' + (" skip" if k == "gone" else "") + '"><span style="margin-top:2px">' + lead + '</span><div><div class="q">' + q + '</div><div class="a">' + a + '</div>'
            '<div style="margin-top:4px">' + ghost("From " + src, "note", kind="ghost sm") + '</div></div><div class="acts">' + acts + '</div></div>')


st_agent_review = st_win('<div class="pad"><div class="banner">' + ic("info") + 'Nothing is added to your deck until you keep it. Discarded cards are thrown away.<div class="end">' + ghost("Discard all", kind="ghost sm") + ghost("Keep all", kind="ghost sm") + '</div></div>'
                         + "".join(agcard(*c) for c in AG)
                         + '<div style="display:flex;align-items:center;gap:12px;padding-top:6px"><span class="t3">2 kept · 1 discarded · 2 left to review</span><span style="margin-left:auto">' + btn("Add 2 cards") + '</span></div></div>',
                         "Cards from your agent", "5 proposed · " + DECK, ghost("Close"), crumb="Study · Review proposed cards")
st_agent_error = st_win('<div class="pad"><div class="banner err">' + ic("alert", style="color:var(--red)") + '<span><b style="font-weight:500;color:var(--red)">Your agent didn’t answer.</b> Nothing was added.</span><div class="end">' + ghost("Cancel", kind="ghost sm") + btn("Try again", kind="btn sm") + '</div></div></div>',
                        "Make cards with your agent", DECK, crumb="Study · Make cards")
ph_ag = phone(back="Study", body='<div style="display:flex;flex-direction:column;gap:10px"><b style="font-size:20px;font-weight:500;color:var(--t1);letter-spacing:-.02em">Cards from your agent</b><span class="t3">5 proposed · ' + DECK + '</span>'
              '<div class="banner" style="align-items:flex-start">' + ic("info") + '<span>Nothing is added until you keep it.</span></div>'
              + "".join('<div class="card" style="gap:6px"><span style="color:var(--t1);font-weight:500">' + q + '</span><span class="t3">' + a + '</span><div style="display:flex;gap:6px;margin-top:4px">' + ghost("Discard", kind="ghost sm") + ghost("Edit", kind="ghost sm") + btn("Keep", kind="btn sm") + '</div></div>' for q, a, k, s in AG[2:4])
              + btn("Add 2 cards", kind="btn lg", style="justify-content:center") + '</div>', head_acts=PLN)
st_agent_review_phone = phones(ph_ag)

# ---------- Motion ----------
MOT = [("Card flip", "Opacity and scale .98 to 1: a 2D swap, no rotation", "fast 150 ms, exit 105 ms; ease-out cubic-bezier(.2,.8,.2,1)", "Plain cross-fade, no scale"),
       ("Grade button press", "Background colour and scale .97 on press; focus draws a ring", "fast 150 ms; cubic-bezier(.4,0,.2,1)", "Colour and ring only, no scale"),
       ("Card leaves to the next one", "The graded card fades out; the next card swaps in with the flip", "base 200 ms, exit 140 ms; ease-out", "Cross-fade, nothing moves"),
       ("Undo toast", "Opacity and translateY 12 px to 0; leaves after 5 s, paused on hover", "base 200 ms, exit 140 ms; ease-out", "Fades and stacks without moving"),
       ("Make-a-card selection mark", "The dotted underline fades in under the selected words", "fast 150 ms; ease-out", "Appears with no fade"),
       ("Make-a-card pop-over", "Opacity, translateY 8 px to 0 and scale .98 to 1", "base 200 ms, exit 140 ms; ease-out", "Fades in place"),
       ("Skeleton and spinner", "Shown only if loading passes 400 ms, then cross-fade to content", "wait 400 ms, fast 150 ms; spinner loops linear 900 ms", "Static ring and static skeleton"),
       ("Done for today", "Status label cross-fades in; nothing counts up", "fast 150 ms", "Appears with no fade")]
st_motion = bare(types_head("Study motion") + '<div class="tbl"><div class="tr h" style="grid-template-columns:200px minmax(0,1.6fr) minmax(0,1.3fr) minmax(0,1fr)"><span>Interaction</span><span>Movement</span><span>Tokens</span><span>Reduced motion</span></div>'
                 + "".join('<div class="tr" style="grid-template-columns:200px minmax(0,1.6fr) minmax(0,1.3fr) minmax(0,1fr)"><span style="color:var(--t1)">' + a + '</span><span class="t2">' + b + '</span><span class="t3">' + c + '</span><span class="t3">' + d + '</span></div>' for a, b, c, d in MOT)
                 + '</div><p class="t3" style="margin:12px 0 0">Every value comes from Motion Designs (tokens, Study card flip, Button states, Toasts, Skeleton to content, Spinner, Modal and scrim). No timers are shown anywhere in Study, and there is no movement that counts down or pressures.</p>')

# ---------- Study settings (rewritten) ----------
set_study = settings("Study",
                     '<div style="margin-bottom:8px">' + PLN + '</div>' + srow("New cards per day", "", sel("10", 100)) + srow("Reviews per day", "", sel("100", 100))
                     + srow("Daily reminder", "At the time you choose", sel("09:00", 100))
                     + srow("Day starts at", "Reviews after midnight count for the day before", sel("04:00", 100))
                     + srow("Show next review on answer buttons", "Again, Hard, Good and Easy each show the next date", tgl(True))
                     + srow("Show streak", "Plain text on the Progress page. Easy to hide.", tgl(True))
                     + srow("Add a daily Study task to Planner", "One task, “Study N cards”. " + "Planned", tgl(False))
                     + srow("Suggest cards when I finish a note", "You keep or discard each card before it is saved", tgl(False))
                     + srow("Let my agent make cards", "Uses your own agent account. Planned", ghost("Set up", kind="ghost sm")), h=700)
