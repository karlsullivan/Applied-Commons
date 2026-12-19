(function () {
  var box = document.getElementById("q"), out = document.getElementById("results");
  var kind = document.getElementById("kind");
  var params = new URLSearchParams(location.search);
  var index = window.AC_INDEX || [], groups = [], order = ["Needs and maps", "Capabilities", "Technologies", "Designs and engineering", "Components and materials", "Publications and methods", "Productive systems", "Research catalogue"], PER_GROUP = 12;
  index.forEach(function (d) { if (d.g && groups.indexOf(d.g) < 0) groups.push(d.g); });
  order.filter(function (g) { return groups.indexOf(g) >= 0; }).forEach(function (g) {
    var o = document.createElement("option"); o.value = g; o.textContent = g; kind.appendChild(o);
  });
  function words(s) { return s.toLowerCase().split(/\s+/).filter(Boolean); }
  function run() {
    var q = words(box.value), only = kind.value; out.innerHTML = "";
    if (!q.length) return;
    var hits = index.map(function (d) {
      if (only && d.g !== only) return null;
      var hay = (d.t + " " + d.s + " " + d.k + " " + (d.a || "")).toLowerCase(), score = 0;
      for (var i = 0; i < q.length; i++) {
        if (hay.indexOf(q[i]) < 0) return null;
        score += d.t.toLowerCase().indexOf(q[i]) >= 0 ? 3 : 1;
      }
      return [score, d];
    }).filter(Boolean).sort(function (a, b) {
      return (order.indexOf(a[1].g) - order.indexOf(b[1].g)) || (b[0] - a[0]);
    });
    var n = document.createElement("li"); n.className = "muted";
    n.textContent = hits.length + (hits.length === 1 ? " result" : " results"); out.appendChild(n);
    // Grouped by kind, technologies and capabilities first; a long group
    // shows its best matches and a link to the rest.
    var seen = {};
    hits.forEach(function (h) {
      var g = h[1].g;
      seen[g] = (seen[g] || 0) + 1;
      if (seen[g] === 1 && !only) {
        var total = hits.filter(function (x) { return x[1].g === g; }).length;
        var hd = document.createElement("li"); hd.className = "group"; hd.textContent = g + " ";
        var c = document.createElement("span"); c.className = "muted"; c.textContent = total;
        hd.appendChild(c); out.appendChild(hd);
        if (total > PER_GROUP) {
          var more = document.createElement("a"); more.href = "#"; more.className = "more-link";
          more.textContent = "Show all " + total;
          more.addEventListener("click", function (ev) { ev.preventDefault(); kind.value = g; run(); });
          hd.appendChild(document.createTextNode(" · ")); hd.appendChild(more);
        }
      }
      if (!only && seen[g] > PER_GROUP) return;
      var li = document.createElement("li"), a = document.createElement("a");
      a.href = h[1].u; a.textContent = h[1].t; li.appendChild(a);
      var k = document.createElement("span"); k.className = "muted"; k.textContent = " (" + h[1].k + ")";
      li.appendChild(k);
      var s = document.createElement("div"); s.className = "snippet"; s.textContent = h[1].s;
      li.appendChild(s); out.appendChild(li);
    });
  }
  box.value = params.get("q") || ""; kind.value = params.get("type") || "";
  box.addEventListener("input", run); kind.addEventListener("change", run); run();
})();
