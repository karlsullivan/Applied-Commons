(function () {
  var d = document;
  // The menu button on narrow screens.
  var btn = d.querySelector(".menu-btn"), nav = d.getElementById("mainnav");
  if (btn && nav) btn.addEventListener("click", function () {
    var open = btn.getAttribute("aria-expanded") === "true";
    btn.setAttribute("aria-expanded", String(!open)); nav.classList.toggle("open", !open);
  });
  // Opening a closed detail that a link points into.
  function reveal() {
    var id = decodeURIComponent(location.hash.slice(1)); if (!id) return;
    var t = d.getElementById(id); if (!t) return;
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
