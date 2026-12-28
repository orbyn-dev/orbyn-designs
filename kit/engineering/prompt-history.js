// Gallery-only interaction. Each frame has a fixed set of fictional prompts.
let promptSource;
window.addEventListener("hashchange", () => {
  if (!/^#ux-(composer-menu|prompt-history)(-narrow)?$/.test(location.hash)) promptSource = undefined;
});
document.addEventListener("click", event => {
  const trigger = event.target.closest(".ux-pill-btn[href^='#ux-composer-menu']");
  if (trigger) promptSource = trigger.closest(".ux-composer").querySelector("textarea");
});
for (const picker of document.querySelectorAll(".prompt-history")) {
  const field = picker.querySelector("input");
  const rows = [...picker.querySelectorAll('[role=option]')];
  const insert = picker.querySelector("button");
  const close = picker.querySelector(".close-search");
  let active;
  function select(row) {
    active = row;
    for (const option of rows) option.setAttribute("aria-selected", String(option === row));
    if (row) field.setAttribute("aria-activedescendant", row.id);
    else field.removeAttribute("aria-activedescendant");
    insert.disabled = !row;
    picker.querySelector("[role=status]").hidden = !!row;
  }
  function filter() {
    const query = field.value.trim().toLowerCase();
    for (const row of rows) row.hidden = !row.textContent.toLowerCase().includes(query);
    select(rows.find(row => !row.hidden));
  }
  for (const row of rows) row.onclick = () => select(row);
  field.oninput = filter;
  field.onkeydown = event => {
    if (event.isComposing) return;
    if (event.key === "Enter") {
      event.preventDefault();
      insert.click();
    }
    if (!["ArrowUp", "ArrowDown"].includes(event.key) || !active) return;
    event.preventDefault();
    const matches = rows.filter(row => !row.hidden);
    const index = matches.indexOf(active) + (event.key === "ArrowDown" ? 1 : -1);
    select(matches[index] || active);
    active.scrollIntoView({block:"nearest"});
  };
  const app = picker.closest(".app");
  const draft = app.querySelector(".ux-composer textarea");
  const frame = app.closest("section");
  let source;
  const activate = () => {
    if (location.hash !== "#" + frame.id) return;
    source = promptSource || document.querySelector(close.hash + " .ux-composer textarea");
    promptSource = undefined;
    draft.value = source.value;
    field.value = field.defaultValue;
    filter();
    draft.setSelectionRange(source.selectionStart, source.selectionEnd, source.selectionDirection);
    field.focus({preventScroll:true});
  };
  window.addEventListener("hashchange", activate);
  activate();
  function returnToDraft(text) {
    if (source.value === draft.value) {
      source.setSelectionRange(draft.selectionStart, draft.selectionEnd, draft.selectionDirection);
      if (text) source.setRangeText(text, draft.selectionStart, draft.selectionEnd, "end");
    }
    window.addEventListener("hashchange", () => source.focus({preventScroll:true}), {once:true});
    location.hash = source.closest("section").id;
  }
  app.addEventListener("click", event => {
    if (!picker.contains(event.target)) {
      event.preventDefault();
      returnToDraft("");
    }
  }, true);
  picker.onkeydown = event => {
    if (event.key === "Escape" && event.isComposing) event.stopPropagation();
    if (event.key !== "Tab") return;
    const last = insert.disabled ? field : insert;
    if ((event.shiftKey && event.target === close) || (!event.shiftKey && event.target === last)) {
      event.preventDefault();
      (event.shiftKey ? last : close).focus();
    }
  };
  close.onclick = event => { event.preventDefault(); returnToDraft(""); };
  insert.onclick = () => { if (active) returnToDraft(active.textContent); };
  filter();
}
