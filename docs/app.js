(function () {
  "use strict";
  var $ = function (s) { return document.querySelector(s); }, S, F, N, cur = 0, timer = null, mx = 1;
  var hc = $("#heat"), g = hc.getContext("2d"), lc = $("#lad"), l = lc.getContext("2d");
  var pr = function (n) { return n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
  function bins() { return 2 * S.half; }
  function cell(q, side, a) { var v = Math.min(1, Math.sqrt(q / mx)); if (!q) return null; return side ? "rgba(53,215,255," + (.08 + v * .92) * a + ")" : "rgba(255,178,62," + (.08 + v * .92) * a + ")"; }
  function drawHeat() {
    var W = hc.width, H = hc.height, B = bins(), cw = W / N, ch = H / B, fade = $("#fade").checked;
    g.fillStyle = "#04060a"; g.fillRect(0, 0, W, H);
    for (var i = 0; i < N; i++) {
      var a = fade ? (i > cur ? 0 : Math.max(.18, 1 - (cur - i) / 90)) : 1; if (i > cur && fade) continue;
      var f = F[i];
      for (var k = 0; k < B; k++) { var qb = f.bid[k], qa = f.ask[k]; var c = cell(qb, 1, a) || cell(qa, 0, a); if (c) { g.fillStyle = c; g.fillRect(Math.floor(i * cw), Math.floor(H - (k + 1) * ch), Math.ceil(cw) + 1, Math.ceil(ch)); } }
    }
    var lo = S.base - S.half * S.step; g.strokeStyle = "rgba(255,255,255,.85)"; g.lineWidth = 1.5; g.beginPath();
    for (i = 0; i < N; i++) { if (fade && i > cur) break; var y = H - ((F[i].mid - lo) / S.step) * ch; i ? g.lineTo(i * cw + cw / 2, y) : g.moveTo(cw / 2, y); } g.stroke();
    g.strokeStyle = "rgba(255,255,255,.4)"; g.setLineDash([4, 4]); g.beginPath(); g.moveTo(cur * cw + cw / 2, 0); g.lineTo(cur * cw + cw / 2, H); g.stroke(); g.setLineDash([]);
    g.fillStyle = "rgba(255,255,255,.55)"; g.font = "11px Martian Mono, monospace"; [0, .25, .5, .75, 1].forEach(function (p) { var k = Math.round(p * (B - 1)); g.fillText(pr(lo + k * S.step + S.step / 2).replace(/\.00$/, ""), 6, H - k * ch - 4 - (p === 0 ? 0 : 0)); });
  }
  function drawLadder() {
    var W = lc.width, H = lc.height, B = bins(), ch = H / B, f = F[cur], lo = S.base - S.half * S.step; l.fillStyle = "#04060a"; l.fillRect(0, 0, W, H);
    for (var k = 0; k < B; k++) { var q = f.bid[k] || f.ask[k], side = f.bid[k] ? 1 : 0; if (!q) continue; var w = Math.min(1, Math.sqrt(q / mx)) * (W - 70); l.fillStyle = side ? "rgba(53,215,255,.85)" : "rgba(255,178,62,.85)"; l.fillRect(64, H - (k + 1) * ch, w, Math.max(1, ch - 1)); }
    l.fillStyle = "rgba(255,255,255,.6)"; l.font = "10px Martian Mono, monospace"; l.fillText("size", 64, 11);
    var y = H - ((f.mid - lo) / S.step) * ch; l.strokeStyle = "#fff"; l.beginPath(); l.moveTo(0, y); l.lineTo(W, y); l.stroke();
  }
  function readout() {
    var f = F[cur], bid = f.bid.reduce(function (a, b) { return a + b; }, 0), ask = f.ask.reduce(function (a, b) { return a + b; }, 0);
    $("#read").innerHTML = [["Time", f.t.toFixed(1) + " s"], ["Mid", "$" + pr(f.mid)], ["Best bid / ask", pr(f.bb) + " / " + pr(f.ba)], ["Spread", "$" + pr(f.ba - f.bb)], ["Bid size in view", bid.toFixed(2) + " BTC"], ["Ask size in view", ask.toFixed(2) + " BTC"], ["Last update id", f.u]].map(function (x) { return "<div><small>" + x[0] + "</small><b>" + x[1] + "</b></div>"; }).join("");
  }
  function show(i) { cur = Math.max(0, Math.min(N - 1, i)); $("#scrub").value = cur; drawHeat(); drawLadder(); readout(); }
  function toggle() { if (timer) { clearInterval(timer); timer = null; $("#play").textContent = "Play"; return; } if (cur >= N - 1) cur = 0; $("#play").textContent = "Pause"; timer = setInterval(function () { if (cur >= N - 1) { toggle(); return; } show(cur + 1); }, 90); }
  fetch("data/session.json").then(function (r) { return r.json(); }).then(function (d) {
    S = d; F = d.frames; N = F.length; $("#scrub").max = N - 1; var all = []; F.forEach(function (f) { f.bid.concat(f.ask).forEach(function (q) { if (q) all.push(q); }); }); all.sort(function (a, b) { return a - b; }); mx = all[Math.floor(all.length * .97)] || 1;
    $("#eyebrow").textContent = d.venue + " · " + d.symbol + " · recorded " + d.started + " · " + (F[N - 1].t - F[0].t).toFixed(0) + " s";
    $("#gapnote").textContent = "In this recorded session: " + d.events + " updates received, " + d.gaps + " gaps, " + d.resyncs + " resyncs, " + d.dropped + " stale updates dropped after the snapshot. A clean run proves the happy path only.";
    $("#src").textContent = "Stream " + d.stream + " plus " + d.rest + " from " + d.venue + ". One 80-second recording sampled twice a second; it is a sample, not a market study.";
    $("#scrub").oninput = function () { if (timer) toggle(); show(+this.value); }; $("#play").onclick = toggle; $("#fade").onchange = function () { drawHeat(); };
    hc.addEventListener("click", function (e) { var b = hc.getBoundingClientRect(); show(Math.floor((e.clientX - b.left) / b.width * N)); FX.ripple(hc.parentNode, e.clientX, e.clientY, "#35d7ff"); hc.parentNode.style.position = "relative"; });
    show(FX.reduced() ? N - 1 : 40);
  });
  FX.followLabel("#heat", "scrub");
})();
