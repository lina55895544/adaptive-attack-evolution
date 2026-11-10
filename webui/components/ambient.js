/*
 * Ambient background for Adaptive Attack Evolution.
 * Dark: original deep-space look. Light: clean icy blue / cyan, very soft.
 */
(function () {
  function start() {
    var canvas = document.getElementById("aae-bg");
    if (!canvas) {
      window.__aaeTries = (window.__aaeTries || 0) + 1;
      if (window.__aaeTries < 60) setTimeout(start, 100);
      return;
    }

    window.__aaeTries = 0;
    var hero = canvas.getAttribute("data-hero") === "1";
    var isLight = canvas.getAttribute("data-mode") === "light";
    var palette = JSON.parse(canvas.getAttribute("data-palette") || "[]");
    var base = palette[0] || "#3B4A66";
    var cyan = palette[1] || "#22D3EE";
    var violet = palette[2] || "#8B5CF6";
    var blue = palette[3] || "#60A5FA";
    var magenta = "#D946EF";
     if (isLight) {
      base = "#A9B8D0";
      blue = "#5B86D9";
      cyan = "#4DA3BA";
      violet = "#8F82D6";
      magenta = "#B98AC4";
    }

    var reduce = window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var token = Math.random();
    window.__aaeToken = token;

    var ctx = canvas.getContext("2d");
    var w = 0, h = 0, dpr = 1;
    var squares = [], streaks = [], grid = null;
    var pointerX = 0, pointerY = 0, scrollY = 0;
    var lastT = 0, nextStreak = 0;

    function rand(a, b) { return a + Math.random() * (b - a); }
    function gaussian() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    function hexAlpha(hex, a) {
      var n = parseInt(hex.slice(1), 16);
      return "rgba(" + ((n >> 16) & 255) + "," + ((n >> 8) & 255) + "," + (n & 255) + "," + a + ")";
    }

    function buildGrid() {
      grid = document.createElement("canvas");
      grid.width = Math.ceil(w * dpr);
      grid.height = Math.ceil(h * dpr);
      var g = grid.getContext("2d");
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      g.strokeStyle = isLight ? "rgba(59,111,212,0.06)" : "rgba(148,163,184,0.045)";
      g.lineWidth = 1;
      g.beginPath();
      for (var x = 0; x <= w; x += 64) {
        g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h);
      }
      for (var y = 0; y <= h; y += 64) {
        g.moveTo(0, y + 0.5); g.lineTo(w, y + 0.5);
      }
      g.stroke();
    }

    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = canvas.clientWidth; h = canvas.clientHeight;
      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      buildGrid();
      var count = Math.max(60, Math.min(hero ? 340 : 200,
        Math.floor(w * h / (hero ? 6500 : 12000))));
      if (isLight) count = Math.floor(count * 0.7);
      squares = [];
      var cx = w * 0.56, cy = h * 0.42;
      var spread = Math.min(w, h) * 0.24;
      for (var i = 0; i < count; i++) {
        var clustered = Math.random() < 0.6;
        var x = clustered ? cx + gaussian() * spread : rand(0, w);
        var y = clustered ? cy + gaussian() * spread : rand(0, h);
        var roll = Math.random(), color;
        if (isLight) {
          color = roll < 0.40 ? base : roll < 0.65 ? blue :
            roll < 0.85 ? cyan : roll < 0.97 ? violet : magenta;
        } else {
          color = roll < 0.72 ? base : roll < 0.86 ? blue :
            roll < 0.96 ? cyan : violet;
        }
        squares.push({ x: x, y: y, vx: rand(-4, 4), vy: rand(-4, 4),
          size: rand(1.6, 3.4), phase: rand(0, Math.PI * 2),
          speed: rand(0.25, 0.9), depth: rand(0.3, 1), color: color });
      }
    }

    function spawnStreak() {
      var horizontal = Math.random() < 0.6, len = rand(60, 150);
      streaks.push({ x: rand(0, w), y: rand(0, h),
        dx: horizontal ? 1 : 0, dy: horizontal ? 0 : 1,
        len: len, speed: rand(120, 260), life: 1,
        color: Math.random() < 0.65 ? cyan : (isLight ? blue : violet) });
    }

       function drawLightAtmosphere(t) {
      var time = t * 0.00016;
      var sources = [
              { x: 0.15 + Math.sin(time) * 0.12, y: 0.22 + Math.cos(time * 0.8) * 0.10,
          color: blue, alpha: hero ? 0.08 : 0.05, radius: 0.62 },
        { x: 0.84 + Math.cos(time * 0.75) * 0.10, y: 0.28 + Math.sin(time * 0.9) * 0.10,
          color: cyan, alpha: hero ? 0.07 : 0.045, radius: 0.56 },
        { x: 0.50 + Math.sin(time * 0.6 + 2) * 0.16, y: 0.82 + Math.cos(time * 0.7) * 0.08,
          color: magenta, alpha: hero ? 0.05 : 0.03, radius: 0.58 }
      ];
      sources.forEach(function (s) {
        var cx = w * s.x, cy = h * s.y;
        var r = Math.min(w, h) * s.radius;
        var glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
        glow.addColorStop(0, hexAlpha(s.color, s.alpha));
        glow.addColorStop(0.55, hexAlpha(s.color, s.alpha * 0.35));
        glow.addColorStop(1, hexAlpha(s.color, 0));
        ctx.fillStyle = glow; ctx.fillRect(0, 0, w, h);
      });

      // Light mode only: thin lines between nearby particles (network feel).
      var maxD = 120, maxD2 = maxD * maxD;
      ctx.lineWidth = 1;
      for (var i = 0; i < squares.length; i++) {
        var a = squares[i];
        for (var j = i + 1; j < squares.length; j++) {
          var b = squares[j];
          var dx = a.x - b.x, dy = a.y - b.y, d2 = dx * dx + dy * dy;
          if (d2 < maxD2) {
            ctx.strokeStyle = hexAlpha(blue, 0.11 * (1 - d2 / maxD2));
            ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
          }
        }
      }
    }

    function drawDarkAtmosphere() {
      var cx = w * 0.56, cy = h * 0.42;
      var r = Math.min(w, h) * (hero ? 0.6 : 0.45);
      var glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
      glow.addColorStop(0, hexAlpha(violet, hero ? 0.16 : 0.07));
      glow.addColorStop(1, hexAlpha(violet, 0));
      ctx.fillStyle = glow; ctx.fillRect(0, 0, w, h);
    }

    function step(t) {
      var dt = lastT ? Math.min(0.1, (t - lastT) / 1000) : 0;
      lastT = t;
      if (canvas.clientWidth !== w || canvas.clientHeight !== h) size();
      ctx.clearRect(0, 0, w, h);
      ctx.drawImage(grid, -pointerX * 6, -scrollY * 0.08 - pointerY * 6, w, h);
      if (isLight) drawLightAtmosphere(t); else drawDarkAtmosphere();

      for (var i = 0; i < squares.length; i++) {
        var p = squares[i];
        if (!reduce) {
          p.x += p.vx * dt * p.depth; p.y += p.vy * dt * p.depth;
          if (p.x < -10) p.x = w + 10; else if (p.x > w + 10) p.x = -10;
          if (p.y < -10) p.y = h + 10; else if (p.y > h + 10) p.y = -10;
        }
        var px = p.x + pointerX * 10 * p.depth;
        var py = p.y - scrollY * 0.15 * p.depth + pointerY * 10 * p.depth;
        var wave = reduce ? 0.5 : 0.5 + 0.5 * Math.sin(t * 0.001 * p.speed + p.phase);
        var alpha = (0.3 + 0.6 * wave) * (hero ? 1 : 0.8);
        ctx.globalAlpha = isLight ? alpha * 0.7 : alpha;
        ctx.fillStyle = p.color;
        ctx.fillRect(px, py, p.size, p.size);
      }
      ctx.globalAlpha = 1;

      if (!reduce) {
        if (t >= nextStreak) { spawnStreak(); nextStreak = t + rand(1800, 3800); }
        for (var s = streaks.length - 1; s >= 0; s--) {
          var k = streaks[s];
          k.x += k.dx * k.speed * dt; k.y += k.dy * k.speed * dt;
          k.life -= dt * 0.35;
          if (k.life <= 0 || k.x > w + k.len || k.y > h + k.len) {
            streaks.splice(s, 1); continue;
          }
          var tail = ctx.createLinearGradient(k.x - k.dx * k.len,
            k.y - k.dy * k.len, k.x, k.y);
          var streakAlpha = isLight ? 0.28 : 0.5;
          tail.addColorStop(0, hexAlpha(k.color, 0));
          tail.addColorStop(1, hexAlpha(k.color, streakAlpha * k.life));
          ctx.strokeStyle = tail; ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(k.x - k.dx * k.len, k.y - k.dy * k.len);
          ctx.lineTo(k.x, k.y); ctx.stroke();
        }
      }
    }

    function onScroll() {
      var y = window.scrollY || 0;
      var main = document.querySelector('[data-testid="stMain"]');
      if (main) y = Math.max(y, main.scrollTop || 0);
      scrollY = y;
      var current = document.getElementById("aae-hero");
      if (current && !reduce) current.style.setProperty("--p", Math.min(1, y / 420).toFixed(3));
    }
    function onPointer(e) {
      pointerX = (e.clientX / Math.max(w, 1) - 0.5) * 2;
      pointerY = (e.clientY / Math.max(h, 1) - 0.5) * 2;
    }
    if (window.__aaeOnPointer) window.removeEventListener("pointermove", window.__aaeOnPointer);
    window.__aaeOnPointer = onPointer;
    window.addEventListener("pointermove", onPointer);

    size(); onScroll(); step(performance.now());
    if (reduce) return;
    var timer = setInterval(function () {
      if (window.__aaeToken !== token || !canvas.isConnected) {
        clearInterval(timer); return;
      }
      onScroll(); step(performance.now());
    }, 40);
  }
  start();
})()