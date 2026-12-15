(() => {
  const root = document.documentElement;
  const frames = [...document.querySelectorAll("main > section")];
  const picker = document.querySelector("#frame");
  const theme = document.querySelector("#theme");
  const reduce = document.querySelector("#reduce");
  const replay = document.querySelector("#replay");
  const rail = document.querySelector(".toc");
  const links = [...rail.querySelectorAll("a")];
  let current;
  function display() {
    const id = location.hash.slice(1);
    const match = frames.find(frame => frame.id === id);
    if (!match && id && document.body.dataset.subset) {
      location.replace("engineer-designs.html#" + encodeURIComponent(id));
      return;
    }
    current = match || frames[0];
    for (const frame of frames) frame.hidden = frame !== current;
    picker.value = current.id;
    for (const link of links) link.setAttribute("aria-current", String(link.hash === "#" + current.id));
    const active = rail.querySelector('[aria-current="true"]');
    if (active) rail.scrollTop = active.offsetTop - rail.clientHeight / 2;
    document.title = current.querySelector("h2").textContent + " · Orbyn Engineering";
    window.scrollTo(0, 0);
  }
  picker.onchange = () => { location.hash = picker.value; };
  theme.onchange = () => {
    root.dataset.theme = theme.value;
    for (const app of document.querySelectorAll(".app")) app.dataset.th = theme.value;
  };
  reduce.onchange = () => root.classList.toggle("still", reduce.checked);
  replay.onclick = () => {
    for (const animation of current.getAnimations({subtree: true})) {
      animation.currentTime = 0;
      animation.play();
    }
  };
  document.addEventListener("visibilitychange", () => {
    root.classList.toggle("paused", document.hidden);
  });
  const alerts = document.querySelector(".device-alerts");
  if (alerts) {
    const master = alerts.querySelector("label input");
    const [blocked, off] = alerts.querySelectorAll('[role="status"] span');
    master.onchange = () => {
      alerts.querySelector("label span").textContent = master.checked ? "On" : "Off";
      blocked.hidden = !master.checked;
      off.hidden = master.checked;
      for (const trigger of alerts.querySelectorAll("li input")) trigger.disabled = !master.checked;
    };
  }
  const menu = document.querySelector(".thread-menu");
  const activity = document.querySelector(".thread-activity");
  const tools = document.querySelector(".thread-tools");
  if (menu && activity) {
    const tabs = activity.querySelectorAll("[data-view]");
    function select(view) {
      for (const tab of tabs) tab.setAttribute("aria-pressed", String(tab.dataset.view === view || (view === "side" && tab.dataset.view === "linked")));
      for (const pane of activity.querySelectorAll("[data-content]")) pane.hidden = pane.dataset.content !== view;
    }
    menu.querySelector("[data-thread-details]").onclick = () => {
      menu.open = false;
      tools.hidden = true;
      activity.hidden = false;
      select("details");
      activity.querySelector('[data-view="details"]').focus();
    };
    for (const tab of tabs) tab.onclick = () => select(tab.dataset.view);
    const linked = activity.querySelector("[data-side-link]");
    function openSideChat() {
      activity.querySelector("[data-empty-family]").hidden = true;
      linked.hidden = false;
      select("side");
      activity.querySelector("textarea").focus();
    }
    activity.querySelector("[data-side-chat]").onclick = openSideChat;
    const parent = menu.closest(".workarea");
    const standalone = activity.nextElementSibling;
    linked.querySelector("button").onclick = () => {
      activity.hidden = parent.hidden = true;
      standalone.hidden = false;
      standalone.querySelector("textarea").focus();
    };
    for (const view of [activity, standalone]) {
      const confirm = view.querySelector("dialog");
      const leave = deleted => {
        if (deleted || view === activity) {
          activity.querySelector("[data-empty-family]").hidden = false;
          linked.hidden = true;
          for (const area of [activity, standalone]) area.querySelector("textarea").value = "";
        }
        standalone.hidden = activity.hidden = true;
        parent.hidden = false;
        menu.querySelector("summary").focus();
      };
      view.querySelector("[data-close-side]").onclick = () => leave(false);
      view.querySelector("[data-delete-side]").onclick = () => {
        confirm.returnValue = "";
        confirm.showModal();
      };
      confirm.onclose = () => { if (confirm.returnValue === "delete") leave(true); };
    }
    const close = () => {
      menu.open = false;
      activity.hidden = true;
      menu.querySelector("summary").focus();
    };
    activity.querySelector("[data-close-activity]").onclick = close;
    document.addEventListener("keydown", event => {
      if (event.key === "Escape" && !activity.querySelector("dialog[open]") && current.contains(menu) && (menu.open || !activity.hidden)) close();
    });
  }
  if (tools) {
    const trigger = document.querySelector("[data-tools]");
    const report = tools.querySelector("[data-report]");
    const library = tools.querySelector("[data-library]");
    const shelf = tools.querySelector("[data-shelf]");
    const search = shelf.querySelector("input");
    const notice = shelf.querySelector("[role=status]");
    const scopes = shelf.querySelectorAll("[data-scope]");
    let origin = "repo";
    function filter() {
      const query = search.value.trim().toLowerCase();
      let count = 0;
      for (const group of shelf.querySelectorAll("div[data-origin]")) {
        for (const row of group.querySelectorAll(".line")) {
          row.hidden = !row.textContent.toLowerCase().includes(query);
        }
        const matches = group.querySelectorAll(".line:not([hidden])").length;
        const title = group.querySelector("[data-kind]");
        title.textContent = title.dataset.kind + " · " + matches;
        group.hidden = group.dataset.origin !== origin || !matches;
        if (!group.hidden) count += matches;
      }
      notice.textContent = query && !count ? "0 items match “" + search.value.trim() + "”" : "";
    }
    function choose(scope) {
      origin = scope;
      for (const tab of scopes) tab.setAttribute("aria-pressed", String(tab.dataset.scope === scope));
      for (const note of shelf.querySelectorAll("small[data-origin]")) note.hidden = note.dataset.origin !== scope;
      filter();
    }
    trigger.onclick = () => {
      menu.open = false;
      activity.hidden = true;
      tools.hidden = false;
      library.focus();
    };
    const closeTools = () => { tools.hidden = true; trigger.focus(); };
    tools.querySelector("[data-close-tools]").onclick = closeTools;
    library.onclick = () => {
      report.hidden = !report.hidden;
      shelf.hidden = !report.hidden;
      library.textContent = shelf.hidden ? "Library" : "← Back to Tools";
      library.setAttribute("aria-label", shelf.hidden ? "Library" : "Back to Tools");
    };
    for (const tab of scopes) tab.onclick = () => choose(tab.dataset.scope);
    search.oninput = filter;
    const [preview, create] = shelf.querySelectorAll("dialog");
    function show(dialog) {
      dialog.returnValue = "";
      dialog.showModal();
    }
    shelf.querySelector("[data-import]").onclick = () => show(preview);
    shelf.querySelector("[data-new]").onclick = () => show(create);
    shelf.querySelector("[data-export]").onclick = () => {
      notice.textContent = "Exported library to JSON (env sets include key names only, never values).";
    };
    function addItem(index, name, message) {
      const groups = shelf.querySelectorAll('div[data-origin="personal"]');
      const row = groups[index].querySelector(".line").cloneNode(true);
      row.querySelector("b").textContent = name;
      row.querySelector("small").textContent = index === 2 ? "No variables" : "No description · no parameters";
      groups[index].append(row);
      scopes[1].textContent = "Personal · " + shelf.querySelectorAll('[data-origin="personal"] .line').length;
      search.value = "";
      choose("personal");
      notice.textContent = message;
    }
    preview.onclose = () => {
      if (preview.returnValue === "import") addItem(1, "Review a migration", "Imported 1 item to Personal.");
    };
    create.onclose = () => {
      const name = create.querySelector("input").value.trim();
      if (create.returnValue === "save" && name) addItem(create.querySelector("select").selectedIndex, name, "Saved " + name + " to Personal.");
      create.querySelector("form").reset();
    };
    tools.onkeydown = event => {
      if (event.key !== "Escape" || tools.querySelector("dialog[open]")) return;
      if (event.target === search && search.value) {
        event.preventDefault();
        search.value = "";
        filter();
      } else closeTools();
    };
  }
  const options = document.querySelector("#term-options");
  if (options) {
    const terminal = options.closest(".terminal");
    const trigger = terminal.querySelector("[popovertarget]");
    const watch = options.querySelector("button");
    const add = terminal.querySelector("[data-selection]");
    const output = terminal.querySelector("pre");
    options.onbeforetoggle = event => {
      if (event.newState !== "open") return;
      const rect = trigger.getBoundingClientRect();
      options.style.left = Math.max(8, rect.right - 152) + "px";
      options.style.top = Math.max(8, rect.top - 52) + "px";
    };
    options.ontoggle = () => { if (options.matches(":popover-open")) watch.focus(); };
    watch.onclick = () => {
      watch.setAttribute("aria-checked", String(watch.getAttribute("aria-checked") !== "true"));
      options.hidePopover();
      trigger.focus();
    };
    document.addEventListener("selectionchange", () => {
      const selection = window.getSelection();
      add.disabled = !selection || selection.isCollapsed || !output.contains(selection.anchorNode) || !output.contains(selection.focusNode);
    });
    const notice = document.createElement("div");
    notice.setAttribute("role", "status");
    notice.className = "selection-notice";
    terminal.closest(".app").append(notice);
    let dismiss;
    add.onmousedown = event => event.preventDefault();
    add.onclick = () => {
      const composer = document.querySelector("#chat-live .composer-box");
      if (!composer || add.disabled) return;
      const chip = document.createElement("button");
      chip.textContent = "Terminal selection ×";
      chip.title = window.getSelection().toString();
      chip.onclick = () => chip.remove();
      composer.prepend(chip);
      window.getSelection().removeAllRanges();
      notice.textContent = "Selection added to your message";
      clearTimeout(dismiss);
      dismiss = setTimeout(() => { notice.textContent = ""; }, 3000);
    };
  }
  const emptyChat = document.querySelector("#chat-empty");
  if (emptyChat) {
    emptyChat.querySelector("[data-project-chat]").onclick = event => {
      event.preventDefault();
      emptyChat.querySelector(".drawer-open [data-drawer]")?.click();
      emptyChat.querySelector(".composer-box textarea").focus();
    };
  }
  const disk = document.querySelector(".disk-floor");
  if (disk) {
    const input = disk.querySelector("input");
    const save = disk.querySelector("button");
    const status = disk.querySelector("output");
    let saved = input.valueAsNumber;
    input.oninput = () => {
      input.setAttribute("aria-invalid", String(!input.validity.valid));
      save.disabled = !input.validity.valid || input.valueAsNumber === saved;
      status.textContent = "";
    };
    disk.onsubmit = event => {
      event.preventDefault();
      if (save.disabled) return;
      saved = input.valueAsNumber;
      save.disabled = true;
      status.textContent = "Saved";
    };
  }
  const toolbar = document.querySelector(".device-toolbar");
  if (toolbar) {
    const device = toolbar.querySelector("select");
    const [width, height] = toolbar.querySelectorAll("input");
    const [lock, rotate] = toolbar.querySelectorAll("button");
    let size = [393, 852];
    let ratio;
    function resize(next) {
      size = next;
      [width.value, height.value] = size;
      const custom = device.querySelector('[value="custom"]');
      custom.hidden = [...device.options].some(option => option.value === size.join());
      device.value = custom.hidden ? size.join() : "custom";
      if (ratio) ratio = size[0] / size[1];
    }
    device.onchange = () => {
      const fit = device.value === "fit";
      for (const control of [width, height, lock, rotate]) control.disabled = fit;
      if (fit) device.querySelector('[value="custom"]').hidden = true;
      if (!fit && device.value !== "custom") resize(device.value.split(",").map(Number));
    };
    lock.onclick = () => {
      ratio = ratio ? null : size[0] / size[1];
      lock.setAttribute("aria-pressed", String(!!ratio));
    };
    rotate.onclick = () => resize([size[1], size[0]]);
    for (const axis of [width, height]) axis.onchange = () => {
      const next = [Number(width.value), Number(height.value)];
      if (ratio && axis === width) next[1] = Math.round(next[0] / ratio);
      if (ratio && axis === height) next[0] = Math.round(next[1] * ratio);
      resize(next.every(n => Number.isInteger(n) && n >= 100 && n <= 4096) ? next : size);
    };
  }
  const inspect = document.querySelector("[data-inspect]");
  if (inspect) inspect.onclick = () => {
    const settings = inspect.closest(".body");
    const workspace = document.createElement("div");
    workspace.className = "body inspecting";
    workspace.append(settings.querySelector("template").content.cloneNode(true));
    for (const link of workspace.querySelectorAll("a, summary")) link.tabIndex = -1;
    settings.replaceWith(workspace);
    const cancel = workspace.querySelector(".inspect-tip button");
    cancel.focus();
    const finish = result => {
      workspace.replaceWith(settings);
      settings.querySelector('[role="status"]').textContent = result || "Nothing picked. The colours are as they were.";
      inspect.focus();
      document.removeEventListener("keydown", escape);
      window.removeEventListener("hashchange", leave);
    };
    const leave = () => finish();
    const escape = event => { if (event.key === "Escape") leave(); };
    document.addEventListener("keydown", escape);
    window.addEventListener("hashchange", leave);
    workspace.onclick = event => {
      event.preventDefault();
      if (event.target === cancel) leave();
      else if (!event.target.closest(".inspect-tip")) finish(event.target.closest("aside") ? "Window · --color-sidebar" : "Window · --color-background");
    };
  };
  const access = document.querySelector("#preferences-access");
  if (access) {
    const select = key => {
      for (const tab of access.querySelectorAll("[data-access]")) tab.setAttribute("aria-pressed", String(tab.dataset.access === key));
      for (const pane of access.querySelectorAll("[data-access-pane]")) pane.hidden = pane.dataset.accessPane !== key;
    };
    document.addEventListener("click", event => {
      const tab = event.target.closest("[data-access]");
      if (tab) select(tab.dataset.access);
      else if (event.target.closest('a[href="#preferences-access"]')) select("0");
      else return;
      access.querySelector(".drawer-open [data-drawer]")?.click();
    });
  }
  const lessons = document.querySelector(".lesson-filters");
  if (lessons) {
    const draft = document.querySelector("[data-lesson-draft]");
    const empty = document.querySelector("[data-lessons-empty]");
    const add = lessons.querySelector("[data-add-lesson]");
    const filters = lessons.querySelectorAll("[aria-pressed]");
    for (const tab of filters) tab.onclick = () => {
      for (const item of filters) item.setAttribute("aria-pressed", String(item === tab));
      empty.textContent = tab === filters[0] ? "Nothing learned yet" : "No hidden lessons";
    };
    add.onclick = () => {
      draft.hidden = false;
      empty.hidden = lessons.hidden = true;
      draft.querySelector("textarea").focus();
    };
    draft.querySelector("button").onclick = () => {
      draft.hidden = true;
      draft.querySelector("textarea").value = "";
      empty.hidden = lessons.hidden = false;
      add.focus();
    };
  }
  function setupExplorer(files) {
    const samples = files.querySelector("[data-samples]");
    const folder = files.querySelector(".sample-folder");
    const filter = folder.querySelector("input");
    const entries = folder.querySelector("[data-entries]");
    const more = folder.querySelector("[data-more]");
    const total = folder.querySelector("[data-total]");
    const names = Array.from({length: 1206}, (_, i) => "case-" + String(i + 1).padStart(4, "0") + ".ts");
    function appendPage(reset) {
      if (reset) entries.replaceChildren();
      const matches = names.filter(name => name.includes(filter.value.trim().toLowerCase()));
      const limit = Math.min(matches.length, 1000);
      const start = entries.childElementCount;
      for (const name of matches.slice(start, Math.min(start + 200, limit))) {
        const row = document.createElement("button");
        row.className = "nested file";
        row.title = "fixtures/" + name;
        row.textContent = name;
        row.onclick = () => files.closest(".tree").querySelector("[role=status]").textContent = row.title;
        entries.append(row);
      }
      const remaining = limit - entries.childElementCount;
      more.hidden = !remaining;
      more.textContent = "Show " + remaining + " more";
      total.textContent = !matches.length ? "No files here" : !remaining && matches.length > limit ? limit.toLocaleString("en-US") + " of " + matches.length.toLocaleString("en-US") + " shown" : "";
      if (!reset) entries.children[start]?.focus();
    }
    filter.oninput = () => appendPage(true);
    more.onclick = () => appendPage(false);
    samples.onclick = () => {
      folder.hidden = !folder.hidden;
      samples.setAttribute("aria-expanded", String(!folder.hidden));
      samples.textContent = (folder.hidden ? "›" : "⌄") + "　fixtures";
      if (!folder.hidden && !entries.childElementCount) appendPage(true);
    };
    for (const group of files.querySelectorAll("[data-folder]")) group.onclick = event => {
      event.preventDefault();
      const expanded = group.getAttribute("aria-expanded") !== "true";
      group.setAttribute("aria-expanded", String(expanded));
      if (group.dataset.folder) group.textContent = (expanded ? "⌄" : "›") + "　" + group.dataset.folder.slice(0, -1);
      for (const item of files.querySelectorAll("[data-path]")) {
        const parent = [...files.querySelectorAll("[data-folder]")].find(row => row.dataset.folder && item.dataset.path.startsWith(row.dataset.folder));
        item.hidden = parent?.getAttribute("aria-expanded") === "false";
      }
      files.classList.toggle("root-closed", files.firstElementChild.getAttribute("aria-expanded") === "false");
    };
    files.onkeydown = event => {
      const row = event.target;
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const rows = [...files.querySelectorAll("[data-path],[aria-expanded],[data-entries] button")].filter(el => el.getClientRects().length);
      const index = rows.indexOf(row);
      if (index < 0) return;
      const expanded = row.getAttribute("aria-expanded");
      let target;
      switch (event.key) {
        case "ArrowDown": target = rows[index + 1]; break;
        case "ArrowUp": target = rows[index - 1]; break;
        case "Home": target = rows[0]; break;
        case "End": target = rows.at(-1); break;
        case "ArrowRight":
          if (expanded === "false") row.click();
          else if (expanded && (row === samples || rows[index + 1]?.dataset.path?.startsWith(row.dataset.folder) || row === rows[0])) target = rows[index + 1];
          break;
        case "ArrowLeft":
          if (expanded === "true") row.click();
          else target = folder.contains(row) ? samples : rows.find(el => el.dataset.folder && row.dataset.path?.startsWith(el.dataset.folder)) || rows[0];
          break;
        default: return;
      }
      event.preventDefault();
      target?.focus();
    };
  }
  const tree = document.querySelector("#code-editor .tree");
  if (tree) {
    const files = tree.querySelector(".checkout-files");
    setupExplorer(files);
    const jump = document.querySelector(".source-jump");
    if (jump) jump.onclick = event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      location.hash = "code-editor";
      display();
      const app = tree.closest(".app");
      app.querySelector(".drawer-open [data-drawer]")?.click();
      const text = app.querySelector("pre[contenteditable]");
      text.focus();
      const line = text.children[Number(jump.dataset.line) - 1];
      if (!line) return;
      const walker = document.createTreeWalker(line, NodeFilter.SHOW_TEXT);
      let offset = Number(jump.dataset.column) - 1;
      while (walker.nextNode()) {
        const node = walker.currentNode;
        if (offset <= node.length) {
          window.getSelection().collapse(node, offset);
          break;
        }
        offset -= node.length;
      }
    };
    const file = tree.querySelector("[data-movable]");
    const dialog = tree.querySelector("dialog");
    const input = dialog.querySelector("input");
    const status = tree.querySelector("[role=status]");
    const editor = tree.closest(".app");
    tree.querySelector("[data-dirty]").onclick = event => {
      event.preventDefault();
      editor.querySelector(".drawer-open [data-drawer]")?.click();
      editor.querySelector("pre[contenteditable]").focus();
    };
    const chat = editor.querySelector('.title a[href="#chat-live"]');
    const draft = document.querySelector("#chat-live .composer-box");
    const matches = () => draft && draft.closest(".app").dataset.checkout === editor.dataset.checkout;
    const actions = tree.querySelector(".file-actions");
    let selected;
    let source;
    let path = file.dataset.path;
    function attach(row) {
      if (!matches()) return;
      const name = row.dataset.path;
      const chip = document.createElement("button");
      chip.textContent = name + " ×";
      chip.setAttribute("aria-label", "Remove " + name);
      chip.onclick = () => { chip.remove(); draft.querySelector("textarea").focus(); };
      draft.querySelector("textarea").before(chip);
      location.hash = chat.hash;
      requestAnimationFrame(() => draft.querySelector("textarea").focus());
    }
    tree.oncontextmenu = event => {
      const row = event.target.closest("[data-path]");
      if (!row) return;
      event.preventDefault();
      selected = row;
      for (const action of actions.querySelectorAll("button")) action.disabled = !matches();
      actions.showPopover();
      const bounds = row.getBoundingClientRect();
      actions.style.left = Math.min(event.clientX || bounds.left, innerWidth - actions.offsetWidth - 8) + "px";
      actions.style.top = Math.min(event.clientY || bounds.bottom, innerHeight - actions.offsetHeight - 8) + "px";
      actions.querySelector("button").focus();
    };
    actions.querySelector("[data-outside]").onclick = () => {
      actions.hidePopover();
      status.textContent = "Preview · Open " + selected.dataset.path + " in the preferred editor";
      selected.focus();
    };
    actions.querySelector("[data-add-chat]").onclick = () => {
      actions.hidePopover();
      attach(selected);
    };
    chat.ondragover = event => {
      if (!source || !matches() || event.dataTransfer.types.includes("Files")) return;
      event.preventDefault();
      event.dataTransfer.dropEffect = "copy";
      chat.classList.add("active");
    };
    chat.ondragleave = () => chat.classList.remove("active");
    chat.ondrop = event => {
      event.preventDefault();
      chat.classList.remove("active");
      if (source && !event.dataTransfer.types.includes("Files")) attach(source);
      source = null;
    };
    function move(folder, name) {
      if (!folder || !name) return;
      path = folder.dataset.folder + name;
      file.dataset.path = path;
      file.textContent = name;
      file.classList.toggle("file", !!folder.dataset.folder);
      if (folder.getAttribute("aria-expanded") === "false") folder.click();
      file.hidden = false;
      if (folder.dataset.folder) folder.after(file);
      else files.append(file);
      status.textContent = path;
    }
    tree.querySelector("[data-move]").onclick = () => {
      dialog.returnValue = "";
      input.value = path;
      dialog.showModal();
    };
    tree.ondragstart = event => {
      source = event.target.closest("[data-path]");
      status.textContent = "";
      if (!source) event.preventDefault();
    };
    tree.ondragend = () => { source = null; chat.classList.remove("active"); };
    for (const folder of tree.querySelectorAll("[data-folder]")) {
      folder.ondragover = event => {
        event.preventDefault();
        event.dataTransfer.dropEffect = source ? "move" : "none";
        if (source) folder.classList.add("active");
      };
      folder.ondragleave = () => folder.classList.remove("active");
      folder.ondrop = event => {
        event.preventDefault();
        folder.classList.remove("active");
        if (source?.hasAttribute("data-dirty")) status.textContent = "Save or close the edited files first.";
        if (source === file && !event.dataTransfer.types.includes("Files") && folder.dataset.folder + file.textContent !== path) {
          move(folder, file.textContent);
        }
        source = null;
      };
    }
    dialog.onclose = () => {
      if (dialog.returnValue !== "move") return;
      const target = input.value.trim();
      const parent = target.slice(0, target.lastIndexOf("/") + 1);
      const folder = [...tree.querySelectorAll("[data-folder]")].find(item => item.dataset.folder === parent);
      move(folder, target.slice(parent.length));
    };
  }
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) entry.target.classList.toggle("paused", !entry.isIntersecting);
  });
  document.querySelectorAll(".face, .boot").forEach(el => observer.observe(el));
  document.addEventListener("click", event => {
    const toggle = event.target.closest("[data-drawer]");
    if (toggle) {
      const app = toggle.closest(".app");
      const open = app.classList.toggle("drawer-open");
      toggle.setAttribute("aria-expanded", String(open));
    }
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && !current.querySelector(":popover-open, dialog[open]")) current.querySelector(".drawer-open [data-drawer]")?.click();
  });
  window.addEventListener("hashchange", display);
  display();
})();
