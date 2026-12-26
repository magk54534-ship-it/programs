// Snow that falls, lands on glass cards/header/hero, and piles up on the ground.
(function () {
  "use strict";
  var canvas = document.getElementById("snow");
  if (!canvas) return;
  var ctx = canvas.getContext("2d");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var toggle = document.getElementById("snow-toggle");
  var on = !reduce;
  var W = 0, H = 0, DPR = 1;
  var COL = 5;                 // ground heightmap column width (px)
  var pile = [];               // snow height per column
  var flakes = [];
  var ledges = [];             // {el, top, left, right} card/header/hero tops
  var wind = 0, mouseX = -9999, lastMouseX = null;
  var last = performance.now(), ledgeTimer = 0;

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 1.6);
    W = window.innerWidth; H = window.innerHeight;
    canvas.width = W * DPR; canvas.height = H * DPR;
    canvas.style.width = W + "px"; canvas.style.height = H + "px";
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    var n = Math.ceil(W / COL) + 1, old = pile;
    pile = new Array(n).fill(0);
    for (var i = 0; i < Math.min(n, old.length); i++) pile[i] = old[i];
  }

  function collectLedges() {
    ledges = [];
    var els = document.querySelectorAll("header, .hero, .card, .ad, #guide, #faq, footer");
    els.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.bottom < 40 || r.top > H - 30 || r.width < 60) return;
      ledges.push({ el: el, top: r.top, left: r.left + 8, right: r.right - 8 });
    });
  }

  function spawn(anywhere) {
    return {
      x: Math.random() * W,
      y: anywhere ? Math.random() * H : -8 - Math.random() * 30,
      r: 1 + Math.random() * 2.8,
      vy: 34 + Math.random() * 72,
      sway: Math.random() * Math.PI * 2,
      swayAmp: 8 + Math.random() * 26,
      o: 0.55 + Math.random() * 0.45
    };
  }

  function targetCount() { return Math.round(Math.min(190, Math.max(70, W / 8))); }

  function addPile(x, amt) {
    var i = Math.max(0, Math.min(pile.length - 1, Math.floor(x / COL)));
    pile[i] = Math.min(86, pile[i] + amt);
    if (pile[i - 1] !== undefined) pile[i - 1] = Math.min(86, pile[i - 1] + amt * 0.45);
    if (pile[i + 1] !== undefined) pile[i + 1] = Math.min(86, pile[i + 1] + amt * 0.45);
  }

  function bumpLedge(l, amt) {
    var cur = parseFloat(l.el.style.getPropertyValue("--snow")) || 0;
    l.el.style.setProperty("--snow", Math.min(1, cur + amt).toFixed(3));
  }

  function drawGround(t) {
    var max = 0;
    for (var i = 0; i < pile.length; i++) if (pile[i] > max) max = pile[i];
    if (max < 0.6) return;
    ctx.beginPath();
    ctx.moveTo(-4, H + 4);
    for (var x = 0; x < pile.length; x++) ctx.lineTo(x * COL, H - pile[x]);
    ctx.lineTo(W + 4, H + 4);
    ctx.closePath();
    var g = ctx.createLinearGradient(0, H - max - 14, 0, H);
    g.addColorStop(0, "rgba(255,255,255,0.98)");
    g.addColorStop(0.35, "rgba(238,247,255,0.96)");
    g.addColorStop(1, "rgba(186,218,252,0.94)");
    ctx.fillStyle = g;
    ctx.shadowColor = "rgba(160,205,255,0.85)";
    ctx.shadowBlur = 16;
    ctx.fill();
    ctx.shadowBlur = 0;
    // sparkles on the pile surface
    ctx.fillStyle = "rgba(255,255,255,0.95)";
    for (var s = 0; s < 42; s++) {
      var sx = ((s * 173.3 + Math.floor(t / 700) * 61.7) % W + W) % W;
      var si = Math.min(pile.length - 1, Math.floor(sx / COL));
      if (pile[si] > 5) ctx.fillRect(sx, H - pile[si] + 2 + (s % 5), 1.6, 1.6);
    }
  }

  function frame(now) {
    var dt = Math.min(0.05, (now - last) / 1000); last = now;
    ledgeTimer -= dt;
    if (ledgeTimer <= 0) { collectLedges(); ledgeTimer = 0.45; }
    wind *= Math.pow(0.25, dt); // mouse wind decays

    if (on) {
      while (flakes.length < targetCount()) flakes.push(spawn(flakes.length === 0));
    }

    ctx.clearRect(0, 0, W, H);

    for (var i = flakes.length - 1; i >= 0; i--) {
      var f = flakes[i];
      var prevY = f.y;
      f.sway += dt * (0.7 + f.r * 0.25);
      f.y += f.vy * dt;
      f.x += (Math.sin(f.sway) * f.swayAmp + wind) * dt;
      if (f.x < -12) f.x = W + 10;
      if (f.x > W + 12) f.x = -10;

      var landed = false;
      // land on card / header / hero tops
      for (var j = 0; j < ledges.length; j++) {
        var l = ledges[j];
        if (f.x >= l.left && f.x <= l.right && prevY < l.top - 2 && f.y >= l.top - 2 && l.top > 46) {
          bumpLedge(l, 0.012 + f.r * 0.006);
          landed = true; break;
        }
      }
      // land on the ground pile
      if (!landed) {
        var ci = Math.max(0, Math.min(pile.length - 1, Math.floor(f.x / COL)));
        if (f.y >= H - pile[ci] - 1) { addPile(f.x, 0.30 + f.r * 0.22); landed = true; }
      }
      if (landed || f.y > H + 12) {
        if (on) flakes[i] = spawn(false); else flakes.splice(i, 1);
        continue;
      }
      ctx.beginPath();
      ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(255,255,255," + f.o.toFixed(2) + ")";
      ctx.shadowColor = "rgba(210,235,255,0.9)";
      ctx.shadowBlur = f.r > 2.4 ? 7 : 0;
      ctx.fill();
      ctx.shadowBlur = 0;
    }

    // gentle smoothing + very slow melt so piles look like drifts, not spikes
    for (var k = 1; k < pile.length - 1; k++) {
      pile[k] += ((pile[k - 1] + pile[k + 1]) / 2 - pile[k]) * Math.min(1, dt * 1.6);
      pile[k] = Math.max(0, pile[k] - dt * (on ? 0.05 : 7));
    }
    drawGround(now);
    requestAnimationFrame(frame);
  }

  window.addEventListener("resize", resize);
  window.addEventListener("scroll", collectLedges, { passive: true });
  window.addEventListener("pointermove", function (e) {
    if (lastMouseX !== null) wind = Math.max(-130, Math.min(130, wind + (e.clientX - lastMouseX) * 2.4));
    lastMouseX = e.clientX; mouseX = e.clientX;
  }, { passive: true });
  // click shakes snow off the clicked card
  document.addEventListener("click", function (e) {
    var card = e.target.closest && e.target.closest(".card,.hero,header");
    if (card && !e.target.closest("a,button,input")) card.style.setProperty("--snow", "0");
  });

  function syncToggle() {
    if (toggle) toggle.textContent = on ? "❄ 눈 끄기" : "❄ 눈 켜기";
  }
  if (toggle) toggle.addEventListener("click", function () {
    on = !on;
    if (!on) document.querySelectorAll("header,.hero,.card").forEach(function (el) { el.style.setProperty("--snow", "0"); });
    syncToggle();
  });

  resize(); collectLedges(); syncToggle();
  // a little snow already settled on load
  document.querySelectorAll("header,.hero").forEach(function (el) { el.style.setProperty("--snow", "0.35"); });
  requestAnimationFrame(frame);
})();
