(function () {
  var d = document;
  var finder = d.querySelector(".finder");
  if (finder) {
    var grid = finder.querySelector(".build-options");
    var options = Array.from(grid.children);
    var boxes = Array.from(finder.querySelectorAll("fieldset input"));
    var released = d.getElementById("released-only");
    var more = finder.querySelector(".kit-more");
    var reset = d.getElementById("clear-kit");
    var query = new URLSearchParams(location.search);
    var kit = query.getAll("have");
    boxes.forEach(function (b) { b.checked = kit.includes(b.value); });
    released.checked = query.get("released") === "1";
    var expanded = query.get("all") === "1";
    function renderKit(save) {
      var selected = boxes.filter(function (b) { return b.checked; }).map(function (b) { return b.value; });
      var ranked = options.map(function (card) {
        var items = card.dataset.kit.split("|");
        var found = items.filter(function (name) { return selected.includes(name); });
        var other = items.filter(function (name) { return !selected.includes(name); });
        return {card: card, found: found, other: other};
      }).filter(function (r) {
        return (!released.checked || Number(r.card.dataset.stage) >= 2) && (!selected.length || r.found.length);
      });
      if (selected.length) ranked.sort(function (x, y) {
        return y.found.length - x.found.length ||
          Number(y.card.dataset.stage) - Number(x.card.dataset.stage) || x.other.length - y.other.length;
      });
      options.forEach(function (card) { card.hidden = true; });
      ranked.forEach(function (r, i) {
        var info = r.card.querySelector(".comparison");
        info.textContent = "";
        if (selected.length) {
          var line = d.createElement("p");
          line.textContent = r.found.length + " of " + selected.length + " selected: " + r.found.join(", ");
          info.appendChild(line);
          if (r.other.length) {
            var rest = d.createElement("p");
            rest.textContent = "Also check: " + r.other.join(", ");
            info.appendChild(rest);
          }
        }
        grid.appendChild(r.card);
        r.card.hidden = !expanded && i >= 3;
      });
      var n = ranked.length;
      finder.querySelector(".kit-count").textContent = !n
        ? "No designs match these choices. Clear a filter or browse all designs."
        : (expanded || n <= 3 ? n : "Showing 3 of " + n) + (n === 1 ? " design" : " designs")
          + (selected.length ? " with items on your list" : "");
      more.hidden = n <= 3;
      more.textContent = expanded ? "Show fewer" : "Show all " + n + " designs";
      reset.disabled = !selected.length && !released.checked;
      if (save) {
        query.delete("have");
        selected.forEach(function (name) { query.append("have", name); });
        if (released.checked) query.set("released", "1"); else query.delete("released");
        if (expanded) query.set("all", "1"); else query.delete("all");
        try {
          history.replaceState(null, "", location.pathname + (query.toString() ? "?" + query : "") + "#finder");
        } catch (err) { /* Some offline browsers disallow changes to file URLs. */ }
      }
    }
    finder.addEventListener("change", function () { expanded = false; renderKit(true); });
    reset.addEventListener("click", function () {
      boxes.forEach(function (b) { b.checked = false; });
      released.checked = expanded = false;
      renderKit(true);
      boxes[0].focus({preventScroll: true});
    });
    more.addEventListener("click", function () {
      expanded = !expanded;
      renderKit(true);
      if (expanded) grid.querySelectorAll("article:not([hidden]) a.build-name")[3].focus();
      else finder.scrollIntoView();
    });
    renderKit(false);
    finder.classList.add("interactive");
  }
  var route = d.querySelector(".build-path");
  if (route) {
    var stages = Array.from(route.querySelectorAll(".path-step"));
    var links = Array.from(route.querySelectorAll("nav ol a"));
    var stagePicker = d.createElement("select");
    stagePicker.setAttribute("aria-label", "Go to stage");
    stages.forEach(function (s, i) {
      stagePicker.add(new Option((i + 1) + ". " + s.querySelector("h2").textContent, s.id));
    });
    stagePicker.addEventListener("change", function () { location.hash = stagePicker.value; });
    route.querySelector("nav").appendChild(stagePicker);
    function selectStage() {
      var index = stages.findIndex(function (s) { return "#" + s.id === location.hash; });
      if (index < 0) {
        if (route.classList.contains("guided") && location.hash && location.hash !== "#establishment-sequence") return;
        index = 0;
      }
      stages.forEach(function (s, i) {
        s.hidden = i !== index;
        if (i === index) links[i].setAttribute("aria-current", "step");
        else links[i].removeAttribute("aria-current");
      });
      stagePicker.selectedIndex = index;
      route.classList.add("guided");
    }
    window.addEventListener("hashchange", selectStage);
    selectStage();
  }
  // The menu button on narrow screens.
  var btn = d.querySelector(".menu-btn"), nav = d.getElementById("mainnav");
  if (btn && nav) btn.addEventListener("click", function () {
    var open = btn.getAttribute("aria-expanded") === "true";
    btn.setAttribute("aria-expanded", String(!open)); nav.classList.toggle("open", !open);
  });

(function () {
  const nav = document.querySelector(".work-views");
  if (!nav) return;
  const d = document, one = s => d.querySelector(s), all = s => Array.from(d.querySelectorAll(s));
  const byId = id => d.getElementById(id);
  const make = (tag, text, cls) => {
    const el = d.createElement(tag);
    if (text) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  };
  const button = (text, fn) => {
    const el = make("button", text, "btn");
    el.type = "button";
    el.addEventListener("click", fn);
    return el;
  };
  const link = (text, id) => {
    const el = make("a", text);
    el.href = "#" + id;
    return el;
  };
  const ready = nav.dataset.ready === "1";
  const key = "ac:workshop:1:" + nav.dataset.pack + ":" + nav.dataset.revision;
  const product = byId("overview");
  const main = one(".main-col");
  const assembly = one("#assembly + .docs");
  if (assembly && typeof HTMLDialogElement !== "undefined" && HTMLDialogElement.prototype.showModal) {
    const viewer = make("dialog", "", "drawing-viewer");
    viewer.setAttribute("aria-label","Assembly drawing");
    const title = make("strong");
    const picture = make("img");
    const frame = make("div","","drawing-frame");
    const zoom = button("Zoom in", () => {
      const enlarged = picture.classList.toggle("enlarged");
      zoom.textContent = enlarged ? "Fit drawing" : "Zoom in";
    });
    const toolbar = make("div","","drawing-toolbar");
    toolbar.append(title,zoom,button("Close",()=>viewer.close()));
    frame.append(picture);
    viewer.append(toolbar,frame);
    d.body.append(viewer);
    for (const a of assembly.querySelectorAll(".step-fig .fig-open")) {
      const image = a.querySelector("img");
      a.append(make("span","Expand drawing","expand-label"));
      a.addEventListener("click", event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        title.textContent = picture.alt = image.alt;
        picture.src = a.href;
        picture.classList.remove("enlarged");
        zoom.textContent = "Zoom in";
        viewer.showModal();
        frame.scrollTo(0,0);
      });
    }
  }
  const sections = all(".main-col > section");
  const status = make("p", "", "work-storage");
  status.setAttribute("role", "status");
  let data = {}, saved = true;
  try {
    const old = JSON.parse(localStorage.getItem(key) || "{}");
    if (old && typeof old === "object" && !Array.isArray(old)) data = old;
    if (ready) localStorage.setItem(key, JSON.stringify(data));
  } catch (_) { saved = false; }
  const updates = [];
  function update() {
    for (const fn of updates) fn();
    status.textContent = saved ? "Progress stays in this browser for this revision." :
      "Storage unavailable. Changes last only until this page closes.";
  }
  function save(name, value) {
    data[name] = value;
    try { localStorage.setItem(key, JSON.stringify(data)); }
    catch (_) { saved = false; }
    update();
  }
  function field(name, label, type) {
    const el = make("input");
    el.type = type;
    el.setAttribute("aria-label", label);
    if (type === "checkbox") el.checked = data[name] === true;
    else el.value = data[name] || "";
    el.addEventListener(type === "checkbox" ? "change" : "input",
      () => save(name, type === "checkbox" ? el.checked : el.value));
    return el;
  }
  const before = make("section", "", "preflight");
  const start = make("h2", "Before you start");
  start.id = "prepare";
  before.append(start);
  const schedule = one(".facts.strip");
  if (schedule) {
    for (const row of schedule.children) {
      if (["Build time","Assistance"].includes(row.firstElementChild.textContent)) {
        const p = make("p");
        p.append(make("strong", row.firstElementChild.textContent + " "), row.lastElementChild.textContent);
        before.append(p);
      }
    }
  }
  if (assembly) {
    for (const header of assembly.querySelectorAll("h4")) {
      if (!/^(Skills needed|Before you start)$/i.test(header.textContent.trim())) continue;
      let part = header.nextElementSibling;
      if (!/^Before/i.test(header.textContent)) before.append(header);
      else header.remove();
      while (part && !/^H[1-4]$/.test(part.tagName)) {
        const next = part.nextElementSibling;
        before.append(part);
        part = next;
      }
    }
  }
  if (byId("safety")) before.append(link("Read the safety assessment →", "safety"));
  if (ready) before.append(status);
  else before.append(make("strong", "Review only. This revision is not released for building."));
  main.insertBefore(before, sections[0]);
  sections.unshift(before);
  const sidebar = all(".localnav ol, .onpage ol");
  sidebar.forEach(list => {
    const li = make("li");
    li.append(link("Before you start", "prepare"));
    list.prepend(li);
  });
  const build = new Set(["prepare","what-you-need","materials-and-cutting-list","construction",
                         "commissioning","operation-and-maintenance"]);
  const engineering = new Set(["calculations","revision-history-and-evidence"]);
  const viewOf = id => build.has(id) ? "build" : engineering.has(id) ? "engineering" : "overview";
  const compact = make("div", "", "work-heading");
  compact.append(make("h1", one(".product-head h1").textContent),
                 make("span", nav.dataset.pack + " · Revision " + nav.dataset.revision));
  product.prepend(compact);
  const tools = make("div", "", "work-tools");
  const shortLinks = [
    ["prepare","Start"], ["tools","Tools"], ["bill-of-materials","Shopping"],
    ["cut-list","Cut list"], ["assembly","Assembly"], ["commissioning","Tests"], ["safety","Safety"]
  ];
  shortLinks.forEach(([id,label]) => { if (byId(id)) tools.append(link(label, id)); });
  nav.append(tools);
  const summary = make("div", "", "work-summary");
  const summaryText = make("strong");
  summary.append(summaryText);
  if (ready || assembly) {
    const resume = link("Start assembly →","assembly");
    if (assembly) summary.append(resume);
    const checks = ready ? all(".shopping tbody tr") : [];
    checks.forEach((row, i) => {
      const cell = row.cells[0];
      const have = field("item-"+i, "Have " + cell.textContent, "checkbox");
      const label = make("label", "", "shop-item");
      label.append(have);
      while (cell.firstChild) label.append(cell.firstChild);
      cell.append(label);
    });
    if (checks.length) {
      const count = make("span");
      const missing = make("input");
      missing.type = "checkbox";
      const filter = make("label");
      filter.append(missing, " Show only items still needed");
      const shop = make("div", "", "shop-tools");
      shop.append(count, filter);
      one(".shopping").prepend(shop);
      missing.onchange = update;
      updates.push(() => {
        let n = 0;
        checks.forEach((row,i) => {
          const have = data["item-"+i] === true;
          if (have) n++;
          row.hidden = missing.checked && have;
          row.classList.toggle("in-stock", have);
        });
        count.textContent = n + " of " + checks.length + " items on hand";
      });
    }
    const stepsHeading = assembly && Array.from(assembly.querySelectorAll("h4"))
      .find(h => h.textContent.trim().toLowerCase() === "steps");
    const list = stepsHeading && stepsHeading.nextElementSibling;
    const steps = list && list.tagName === "OL" ? Array.from(list.children) : [];
    if (steps.length) {
      // Keep preparation visible while making the first step reachable above long parts lists.
      for (const heading of assembly.querySelectorAll("h4")) {
        if (heading === stepsHeading) break;
        const table = heading.nextElementSibling;
        if (!/^Parts(?: \(per pair\))?$/i.test(heading.textContent.trim()) ||
            !table?.matches(".scroll") || !table.querySelector("table")) continue;
        const details = make("details");
        const summary = make("summary", heading.textContent.trim() + " · View table");
        heading.replaceWith(details);
        details.append(summary, table);
      }
      list.classList.add("assembly-list");
      const picker = make("select");
      picker.setAttribute("aria-label","Assembly step");
      const prev = button("← Previous", () => go(current - 1));
      const next = button("Next →", () => go(current + 1));
      const controls = make("div","","assembly-controls");
      controls.append(prev,picker,next);
      const showAll = field("show-all","Show all steps","checkbox");
      const toggle = make("label");
      toggle.append(showAll," Show all steps");
      const count = make("strong");
      const bar = make("div","","shop-tools");
      bar.append(count,toggle);
      const quality = Array.from(assembly.querySelectorAll("h4")).find(h => /^(Quality control|Inspection points)/i.test(h.textContent));
      if (quality) {
        quality.id = "quality-checks";
        bar.append(link("Quality checks",quality.id));
      }
      stepsHeading.after(bar,controls);
      let current = 0;
      function go(i) {
        location.hash = "build-step-" + (i+1);
      }
      picker.onchange = () => go(picker.selectedIndex);
      steps.forEach((li,i) => {
        const n = i+1;
        li.value = n;
        li.id = "build-step-" + n;
        const title = li.querySelector("strong");
        const drawing = li.querySelector(":scope > .step-fig");
        const details = li.querySelector(".guide-details");
        if (title && title.parentElement === li && drawing && details && !title.classList.contains("instruction-title")) {
          title.after(drawing,details);
          title.classList.add("instruction-title");
        }
        picker.add(new Option(n + ". " + (title ? title.textContent : "Step " + n)));
        const label = make("label","","done-step");
        label.append(field("done-"+i, "Step " + n + " complete","checkbox")," Step " + n + " complete");
        if (!li.querySelector(".step-check") && quality && quality.nextElementSibling) {
          const notes = Array.from(assembly.querySelectorAll("ul > li")).filter(item => {
            const m = item.textContent.match(/^After steps? ([\d, and]+):/i);
            return m && m[1].match(/\d+/g)?.includes(String(n));
          });
          notes.forEach(item => li.append(make("p",item.textContent,"step-check")));
        }
        if (ready) li.append(label);
        const footer = make("div","","step-footer");
        if (i) footer.append(link("← Previous","build-step-"+i));
        if (n < steps.length) footer.append(link("Next step →","build-step-"+(n+1)));
        li.append(footer);
      });
      const firstOpen = () => steps.findIndex((_,i) => data["done-"+i] !== true);
      current = Math.max(0, firstOpen());
      function selectStep() {
        const m = location.hash.match(/^#build-step-(\d+)$/);
        if (m && steps[Number(m[1])-1]) current = Number(m[1])-1;
        if (location.hash === "#assembly") current = Math.max(0, firstOpen());
        update();
      }
      updates.push(() => {
        const n = steps.filter((_,i) => data["done-"+i] === true).length;
        const open = firstOpen();
        count.textContent = summaryText.textContent = ready ? n + " of " + steps.length + " assembly steps complete" :
          "Review only · " + steps.length + " draft steps";
        resume.href = open < 0 && byId("commissioning") ? "#commissioning" : "#assembly";
        resume.textContent = open < 0 && byId("commissioning") ? "Review acceptance tests →" :
          n && open >= 0 ? "Resume at step " + (open+1) + " →" : "Open assembly →";
        controls.hidden = showAll.checked;
        picker.selectedIndex = current;
        prev.disabled = current === 0;
        next.disabled = current === steps.length-1;
        steps.forEach((li,i) => { li.hidden = !showAll.checked && current !== i; });
      });
      window.addEventListener("hashchange",selectStep);
      selectStep();
    }
    if (ready && summary.childElementCount > 1) before.prepend(summary);
    const tests = one(".my-tests");
    if (tests) {
      const values = [];
      for (const row of tests.querySelectorAll("tbody tr")) {
        const name = row.cells[0].textContent;
        const td = row.insertCell();
        td.dataset.label = "My record";
        const notes = make("textarea");
        notes.placeholder = "Measurement, units and observations";
        notes.setAttribute("aria-label",name+" measurement and observations");
        notes.value = data["notes-"+name] || "";
        notes.oninput = () => save("notes-"+name,notes.value);
        const result = make("select");
        result.setAttribute("aria-label",name+" result");
        ["Not tested","Pass","Fail"].forEach(v => result.add(new Option(v,v)));
        result.value = data["result-"+name] || "Not tested";
        result.onchange = () => save("result-"+name,result.value);
        td.append(notes,result);
        values.push({name,limit:row.cells[1].textContent,notes,result});
      }
      tests.querySelector("thead tr").append(make("th","My record"));
      tests.append(button("Download my notes", () => {
        const file = {pack:nav.dataset.pack, revision:nav.dataset.revision,
          tests:values.map(v=>({test:v.name,limit:v.limit,observations:v.notes.value,result:v.result.value}))};
        const el = make("a");
        el.href = URL.createObjectURL(new Blob([JSON.stringify(file,null,2)],{type:"application/json"}));
        el.download = file.pack+"-"+file.revision+"-my-tests.json";
        el.click();
        setTimeout(()=>URL.revokeObjectURL(el.href),1000);
      }));
    }
  }
  const cuts = byId("cut-list");
  if (cuts) {
    const details = cuts.querySelector("details");
    details.open = true;
    cuts.prepend(button("Print cut list", () => {
      details.open = true;
      d.body.classList.add("printing-cuts");
      window.print();
    }));
    window.addEventListener("afterprint",()=>d.body.classList.remove("printing-cuts"));
  }
  function activate() {
    const id = location.hash.slice(1);
    const target = byId(id);
    const section = target && target.closest(".main-col > section");
    const view = id === "build" || id === "engineering" ? id :
      section ? viewOf(section.querySelector("h2").id) : "overview";
    nav.dataset.view = view;
    nav.querySelectorAll(":scope > a").forEach(el=>{
      if (el.hash === "#"+view) el.setAttribute("aria-current","page");
      else el.removeAttribute("aria-current");
    });
    compact.hidden = view === "overview";
    product.querySelector(".product-head").hidden = !compact.hidden;
    tools.hidden = view !== "build";
    sections.forEach(s => {
      const k = s.querySelector("h2").id;
      s.hidden = k !== "downloads" && viewOf(k) !== view;
      sidebar.forEach(list => {
        const el = list.querySelector('a[href="#'+k+'"]');
        if (el) el.parentElement.hidden = s.hidden;
      });
    });
    if (view === "build" && byId("commissioning")) {
      const doc = byId("commissioning").nextElementSibling;
      if (doc && doc.tagName === "DETAILS") doc.open = true;
    }
  }
  const jumps = one(".pack-jumps");
  for (const a of jumps.querySelectorAll("a")) {
    if (/offline|build next|downloads/i.test(a.textContent)) nav.insertBefore(a.cloneNode(true), tools);
  }
  jumps.hidden = true;
  nav.hidden = false;
  d.body.classList.add("workshop");
  window.addEventListener("hashchange",activate);
  activate();
  update();
})();

  // Opening a closed detail that a link points into.
  function reveal() {
    var id = decodeURIComponent(location.hash.slice(1)); if (!id) return;
    var t = d.getElementById(id); if (!t) return;
    if (t.tagName === "DETAILS") t.open = true;
    if (t.classList.contains("path-step")) {
      t.focus({preventScroll:true});
      if (window.innerWidth > 800) t = route.querySelector(".path-layout");
    }
    for (var n = t; n; n = n.parentElement) if (n.tagName === "DETAILS") n.open = true;
    t.scrollIntoView();
  }
  window.addEventListener("hashchange", reveal); reveal();
  // A catalogue page of entries: narrow it to those holding every word typed.
  var find = d.querySelector("[data-find]");
  if (find) {
    var rows = [].slice.call(d.querySelectorAll(".entry, .entry-link, .main-col table.list tbody tr"));
    var hays = rows.map(function (r) { return r.textContent.toLowerCase(); });
    var shown = d.createElement("span"); shown.className = "muted"; find.parentNode.appendChild(shown);
    var secs = [].slice.call(d.querySelectorAll(".main-col section"));
    find.addEventListener("input", function () {
      var words = find.value.toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      rows.forEach(function (r, i) {
        r.hidden = !words.every(function (w) { return hays[i].indexOf(w) >= 0; });
        if (!r.hidden) n++;
      });
      // A section whose rows are all filtered out goes too; one without rows stays.
      secs.forEach(function (s) {
        var mine = rows.filter(function (r) { return s.contains(r); });
        s.hidden = words.length > 0 && mine.length > 0 && mine.every(function (r) { return r.hidden; });
      });
      shown.textContent = words.length ? " " + n + " of " + rows.length : "";
    });
  }
  // A directory (presentation simplification 2026-12-18): text search and
  // filters. An item matches a filter when the filter's value is one of its
  // space-separated values; a family shows when it or one of its kinds
  // matches, and opens for a kind. Filters can come from the address
  // (?domain=energy&need=water&q=pump).
  var cat = d.querySelector("[data-catalogue]");
  if (cat) {
    var items = [].slice.call(cat.querySelectorAll("[data-item]"));
    var q = d.getElementById("cat-q"), count = d.getElementById("cat-count");
    var sels = [].slice.call(d.querySelectorAll("[data-filter]"));
    var noun = (cat.getAttribute("data-catalogue") || "item|items").split("|");
    var params = new URLSearchParams(location.search);
    sels.forEach(function (s) { var v = params.get(s.getAttribute("data-filter")); if (v) s.value = v; });
    if (q && params.get("q")) q.value = params.get("q");
    function own(it, words) {
      var hay = it.getAttribute("data-text") || "", ok = words.every(function (w) { return hay.indexOf(w) >= 0; });
      sels.forEach(function (s) {
        if (!s.value) return;
        var have = " " + (it.getAttribute("data-" + s.getAttribute("data-filter")) || "") + " ";
        if (have.indexOf(" " + s.value + " ") < 0) ok = false;
      });
      return ok;
    }
    function run() {
      var words = (q && q.value || "").toLowerCase().split(/\s+/).filter(Boolean);
      var active = words.length > 0 || sels.some(function (s) { return !!s.value; });
      var hit = items.map(function (it) { return own(it, words); }), shown = 0;
      function kids(it) { return [].slice.call(it.querySelectorAll("[data-item]")); }
      function anyHit(list) { return list.some(function (k) { return hit[items.indexOf(k)]; }); }
      items.forEach(function (it, i) {
        var up = false;
        for (var p = it.parentElement; p && p !== cat; p = p.parentElement)
          if (p.hasAttribute("data-item") && hit[items.indexOf(p)]) up = true;
        it.hidden = !(hit[i] || up || anyHit(kids(it)));
        if (hit[i]) shown++;
        var det = it.querySelector("details");
        if (det && det.parentElement === it && active) det.open = anyHit(kids(it));
      });
      [].slice.call(cat.querySelectorAll("[data-section]")).forEach(function (g) {
        g.hidden = !g.querySelector("[data-item]:not([hidden])");
      });
      if (count) count.textContent = (active ? shown : items.length) + " " + (shown === 1 && active ? noun[0] : noun[1]);
      if (cat.classList.contains("design-directory")) {
        cat.classList.toggle("filtering", active);
        if (active && !shown) count.textContent = "No matching designs. Try fewer words or change the release status.";
      }
    }
    if (q) q.addEventListener("input", run);
    sels.forEach(function (s) { s.addEventListener("change", run); });
    [].slice.call(d.querySelectorAll("[data-view]")).forEach(function (b) {
      b.addEventListener("click", function () {
        cat.classList.toggle("as-list", b.getAttribute("data-view") === "list");
        [].slice.call(d.querySelectorAll("[data-view]")).forEach(function (o) { o.setAttribute("aria-pressed", String(o === b)); });
      });
    });
    run();
  }
})();
