(function () {
  // Relevance first (editorial redevelopment 2026-12-18, section 21): an
  // exact title, then an exact alias, then a strong title match, then a match
  // anywhere; canonical records before the library, the library before
  // reference designs.
  var CANON = ["need", "capability map", "technical domain", "capability", "technology", "engineering pack", "productive system"], LIB = ["publication", "standard", "engineering method", "technical reference"], SYN = {"backup power": "battery storage", "band saw": "woodworking tools", "bandsaw": "woodworking tools", "blacksmith": "blacksmithing", "blueprints": "engineering pack", "build pack": "engineering pack", "carpentry": "woodworking", "chicken": "poultry", "chicken coop": "poultry house", "chicken tractor": "mobile poultry housing", "chickens": "poultry", "dust collection": "dust extraction", "dust collector": "dust extraction", "forge": "blacksmithing", "freezer": "refrigeration", "fridge": "refrigeration", "greenhouse": "protected cultivation", "hen house": "poultry house", "hens": "poultry", "hydraulic cylinder": "hydraulic power", "hydraulics": "hydraulic power", "joinery": "woodworking", "machine shop": "machining", "means of production": "productive systems", "metal shop": "metalworking workshop", "plans": "engineering pack", "polytunnel": "high tunnel", "power cut": "battery storage", "pv": "photovoltaic", "sawmill": "sawmilling", "solar panel": "photovoltaic", "solar panels": "photovoltaic", "table saw": "woodworking tools", "tablesaw": "woodworking tools", "toilet": "latrine", "welder": "welding", "wood shop": "woodworking workshop", "woodshop": "woodworking workshop", "woodwork": "woodworking"};
  function stem(w) {
    if (w.length > 4 && /(ch|sh|x|ss)es$/.test(w)) return w.slice(0, -2);
    return w.length > 3 && /s$/.test(w) && !/ss$/.test(w) ? w.slice(0, -1) : w;
  }
  function words(s) { return String(s || "").toLowerCase().split(/[^a-z0-9\u00c0-\u024f]+/).filter(Boolean); }
  // Everyday words for the catalogue's terms: a query is also tried with each
  // of its words, or the whole of it, replaced by what the catalogue calls it.
  function variants(query) {
    var q = words(query), whole = q.join(" "), out = [];
    if (SYN[whole]) out.push(SYN[whole]);
    q.forEach(function (w, i) {
      if (SYN[w]) out.push(q.slice(0, i).concat([SYN[w]], q.slice(i + 1)).join(" "));
    });
    return out;
  }
  function score(d, query) {
    var best = score1(d, query);
    variants(query).forEach(function (v) { best = Math.max(best, score1(d, v) - 1); });
    return best;
  }
  function score1(d, query) {
    var q = words(query), hay = [d.t, d.s, d.k, d.a, d.r].join(" ").toLowerCase();
    if (!q.length || q.some(function (w) { return hay.indexOf(w) < 0; })) return 0;
    // A title's words, and its words without a bracketed gloss: "Aquaponics (fish and
    // plants in one recirculating system)" is an exact match for aquaponics.
    var qw = q.map(stem), tw = words(d.t).map(stem), phrase = qw.join(" "), s;
    var tb = words(d.t.replace(/\([^)]*\)/g, " ")).map(stem);
    if (tw.join(" ") === phrase || tb.join(" ") === phrase) s = 100;
    else if (String(d.a || "").split(";").some(function (x) { return words(x).map(stem).join(" ") === phrase; })) s = 80;
    else if (qw.every(function (w) { return tw.some(function (t) { return t.indexOf(w) === 0; }); }))
      s = 60 - Math.min(10, Math.max(0, tb.length - qw.length)) + (tw.join(" ").indexOf(phrase) >= 0 ? 5 : 0);
    else if (q.every(function (w) { return d.t.toLowerCase().indexOf(w) >= 0; })) s = 45;
    else s = 20;
    return s + (CANON.indexOf(d.k) >= 0 ? 8 : LIB.indexOf(d.k) >= 0 ? 4 : 2);
  }
  window.AC_SCORE = score;
  var box = document.getElementById("q"), out = document.getElementById("results");
  var kind = document.getElementById("kind");
  if (!box) return;
  var params = new URLSearchParams(location.search);
  var index = window.AC_INDEX || [], groups = [], order = ["Needs and maps", "Capabilities", "Technologies", "Applied Commons engineering", "Productive systems", "Library", "Reference designs"], PER_GROUP = 12;
  index.forEach(function (d) { if (d.g && groups.indexOf(d.g) < 0) groups.push(d.g); });
  order.filter(function (g) { return groups.indexOf(g) >= 0; }).forEach(function (g) {
    var o = document.createElement("option"); o.value = g; o.textContent = g; kind.appendChild(o);
  });
  var BEST = 45, full = false;
  function show(g) { kind.value = g; full = false; run(); }
  function item(h) {
    var li = document.createElement("li"), a = document.createElement("a");
    a.href = h[1].u; a.textContent = h[1].t; li.appendChild(a);
    var k = document.createElement("span"); k.className = "muted"; k.textContent = " (" + h[1].k + ")";
    li.appendChild(k);
    var s = document.createElement("div"); s.className = "snippet"; s.textContent = h[1].s;
    li.appendChild(s); out.appendChild(li);
  }
  function head(text, n, onmore, more) {
    var hd = document.createElement("li"); hd.className = "group"; hd.textContent = text + " ";
    var c = document.createElement("span"); c.className = "muted"; c.textContent = n;
    hd.appendChild(c); out.appendChild(hd);
    if (onmore) {
      var m = document.createElement("a"); m.href = "#"; m.className = "more-link"; m.textContent = more;
      m.addEventListener("click", function (ev) { ev.preventDefault(); onmore(); });
      hd.appendChild(document.createTextNode(" · ")); hd.appendChild(m);
    }
  }
  function run() {
    var only = kind.value; out.innerHTML = "";
    if (!words(box.value).length) return;
    var hits = index.map(function (d) {
      if (only && d.g !== only) return null;
      var s = score(d, box.value);
      return s ? [s, d] : null;
    }).filter(Boolean).sort(function (a, b) { return b[0] - a[0]; });
    var n = document.createElement("li"); n.className = "muted";
    n.textContent = hits.length + (hits.length === 1 ? " result" : " results"); out.appendChild(n);
    if (only) { hits.forEach(item); return; }
    // The title matches in order of relevance, each with its kind; then the
    // records that only mention the words, by kind.
    var best = hits.filter(function (h) { return h[0] >= BEST; });
    var rest = hits.filter(function (h) { return h[0] < BEST; });
    if (best.length) {
      head("Best matches", best.length, best.length > 2 * PER_GROUP && !full ? function () { full = true; run(); } : null,
           "Show all " + best.length);
      best.slice(0, full ? best.length : 2 * PER_GROUP).forEach(item);
    }
    order.forEach(function (g) {
      var mine = rest.filter(function (x) { return x[1].g === g; });
      if (!mine.length) return;
      head("Also mentioned: " + g, mine.length, mine.length > PER_GROUP ? function () { show(g); } : null,
           "Show all " + mine.length);
      mine.slice(0, PER_GROUP).forEach(item);
    });
  }
  box.value = params.get("q") || ""; kind.value = params.get("type") || "";
  box.addEventListener("input", function () { full = false; run(); });
  kind.addEventListener("change", function () { full = false; run(); }); run();
})();
