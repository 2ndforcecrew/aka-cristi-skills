/* AKA.CRISTI Motion Archive — harvest batch 2026-12-25 (demos 124–133).
   Inspiration references (effect & structure only, original code):
   Motion in Design, Hover States, Scrolltide Components / Shaders,
   Landing Love, Awwwards, CTA Gallery. No paid prompts/source copied. */
(function () {
  'use strict';
  var REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };

  function rafLoop(el, fn) {
    var raf = 0, alive = true;
    var tick = function (t) {
      if (!alive) return;
      raf = requestAnimationFrame(tick);
      if (!el.isConnected) return;
      var r = el.getBoundingClientRect();
      if (r.bottom < -80 || r.top > innerHeight + 80) return;
      fn(t);
    };
    raf = requestAnimationFrame(tick);
    return function () { alive = false; cancelAnimationFrame(raf); };
  }
  function pointer(el, ac) {
    var p = { x: .5, y: .5, px: 0, py: 0, inside: false, down: false, vx: 0, vy: 0 };
    var set = function (e) {
      var r = el.getBoundingClientRect();
      var nx = e.clientX - r.left, ny = e.clientY - r.top;
      p.vx = nx - p.px; p.vy = ny - p.py;
      p.px = nx; p.py = ny;
      p.x = clamp(p.px / r.width, 0, 1); p.y = clamp(p.py / r.height, 0, 1);
    };
    el.addEventListener('pointermove', set, { signal: ac.signal });
    el.addEventListener('pointerenter', function (e) { p.inside = true; set(e); }, { signal: ac.signal });
    el.addEventListener('pointerleave', function () { p.inside = false; p.down = false; }, { signal: ac.signal });
    el.addEventListener('pointerdown', function (e) { p.down = true; p.inside = true; set(e); }, { signal: ac.signal });
    addEventListener('pointerup', function () { p.down = false; }, { signal: ac.signal });
    return p;
  }
  function mixHex(a, b, k) {
    var pa = [1, 3, 5].map(function (i) { return parseInt(a.substr(i, 2), 16); });
    var pb = [1, 3, 5].map(function (i) { return parseInt(b.substr(i, 2), 16); });
    return 'rgb(' + pa.map(function (v, i) { return Math.round(v + (pb[i] - v) * k); }).join(',') + ')';
  }

  var inits = {
    /* 124 — chromatic split: RGB layers separate with pointer velocity */
    h124: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var rL = el.querySelector('.h124-r'), cL = el.querySelector('.h124-c');
      var ox = 0, oy = 0;
      var draw = function (t) {
        var tx = p.inside ? clamp(p.vx * .9, -26, 26) + (p.x - .5) * 18 : Math.sin(t * .0011) * 10;
        var ty = p.inside ? clamp(p.vy * .7, -14, 14) : Math.cos(t * .0013) * 5;
        ox += (tx - ox) * .12; oy += (ty - oy) * .12;
        p.vx *= .82; p.vy *= .82;
        rL.style.transform = 'translate(' + ox + 'px,' + oy + 'px)';
        cL.style.transform = 'translate(' + (-ox) + 'px,' + (-oy) + 'px)';
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 125 — glass loupe: drag a lens that magnifies the grid scene 1.6x */
    h125: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var lens = el.querySelector('.h125-lens'), inner = el.querySelector('.h125-lens-inner');
      var pos = { x: .62, y: .52 }, cur = { x: .62, y: .52 };
      el.addEventListener('keydown', function (e) {
        var s = .06;
        if (e.key === 'ArrowLeft') pos.x = clamp(pos.x - s, .08, .92);
        if (e.key === 'ArrowRight') pos.x = clamp(pos.x + s, .08, .92);
        if (e.key === 'ArrowUp') pos.y = clamp(pos.y - s, .12, .88);
        if (e.key === 'ArrowDown') pos.y = clamp(pos.y + s, .12, .88);
        if (e.key.indexOf('Arrow') === 0) e.preventDefault();
      }, { signal: ac.signal });
      var draw = function (t) {
        if (p.inside) { pos.x = p.x; pos.y = p.y; }
        else if (!REDUCED) { pos.x = .5 + Math.sin(t * .00045) * .3; pos.y = .52 + Math.cos(t * .0006) * .22; }
        cur.x += (pos.x - cur.x) * .16; cur.y += (pos.y - cur.y) * .16;
        var r = el.getBoundingClientRect(), R = 84, mag = 1.6;
        var cx = cur.x * r.width, cy = cur.y * r.height;
        lens.style.left = cx + 'px'; lens.style.top = cy + 'px';
        inner.style.width = r.width + 'px'; inner.style.height = r.height + 'px';
        inner.style.transform = 'translate(' + (R - cx * mag) + 'px,' + (R - cy * mag) + 'px) scale(' + mag + ')';
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 126 — fireflies: swarm wanders, gathers to pointer, blinks */
    h126: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var flies = [];
      for (var i = 0; i < 70; i++) flies.push({ x: Math.random(), y: Math.random(), vx: 0, vy: 0, ph: Math.random() * 7, sp: .4 + Math.random() });
      var draw = function (t) {
        var r = el.getBoundingClientRect(), W = r.width, H = r.height;
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        ctx.clearRect(0, 0, W, H);
        var fx = p.inside ? p.px : (Math.sin(t * .0004) * .32 + .5) * W;
        var fy = p.inside ? p.py : (Math.cos(t * .00055) * .28 + .5) * H;
        flies.forEach(function (f) {
          var x = f.x * W, y = f.y * H;
          var dx = fx - x, dy = fy - y, dist = Math.hypot(dx, dy) || 1;
          var pull = dist > 90 ? .012 : -.02;
          f.vx += dx / dist * pull * f.sp + Math.sin(t * .001 * f.sp + f.ph) * .012;
          f.vy += dy / dist * pull * f.sp + Math.cos(t * .0012 * f.sp + f.ph) * .012;
          f.vx *= .94; f.vy *= .94;
          f.x = clamp(f.x + f.vx / W, .02, .98); f.y = clamp(f.y + f.vy / H, .04, .96);
          var glow = .25 + Math.max(0, Math.sin(t * .002 * f.sp + f.ph)) * .75;
          ctx.fillStyle = 'rgba(220,255,170,' + glow + ')';
          ctx.shadowColor = 'rgba(190,255,140,.9)'; ctx.shadowBlur = 14 * glow;
          ctx.beginPath(); ctx.arc(f.x * W, f.y * H, 2.2 + glow * 1.8, 0, 7); ctx.fill();
        });
        ctx.shadowBlur = 0;
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 127 — vertical film strip: drag/wheel with inertia, frames loop */
    h127: function (el) {
      var ac = new AbortController();
      var frames = [].slice.call(el.querySelectorAll('.h127-frame'));
      var state = el.querySelector('.h127-state');
      var pos = 0, vel = REDUCED ? 0 : .35, dragging = false, lastY = 0;
      var FH = 146, total = FH * frames.length;
      el.addEventListener('pointerdown', function (e) { dragging = true; lastY = e.clientY; el.setPointerCapture(e.pointerId); }, { signal: ac.signal });
      el.addEventListener('pointermove', function (e) {
        if (!dragging) return;
        var dy = e.clientY - lastY; lastY = e.clientY;
        pos += dy; vel = dy;
      }, { signal: ac.signal });
      el.addEventListener('pointerup', function () { dragging = false; }, { signal: ac.signal });
      el.addEventListener('wheel', function (e) { e.preventDefault(); vel -= e.deltaY * .04; }, { signal: ac.signal, passive: false });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowDown') { vel -= 7; e.preventDefault(); }
        if (e.key === 'ArrowUp') { vel += 7; e.preventDefault(); }
      }, { signal: ac.signal });
      var draw = function () {
        if (!dragging) { pos += vel; vel *= .94; if (!REDUCED && Math.abs(vel) < .3) vel += (.3 - vel) * .01; }
        var H = el.getBoundingClientRect().height;
        frames.forEach(function (f, i) {
          var y = ((i * FH + pos) % total + total) % total - FH;
          var centre = 1 - Math.min(1, Math.abs(y + FH / 2 - H / 2) / (H / 2));
          f.style.transform = 'translateY(' + y + 'px) scale(' + (.94 + centre * .06) + ')';
          f.style.opacity = .45 + centre * .55;
        });
        var idx = ((Math.round(-pos / FH) % frames.length) + frames.length) % frames.length;
        state.textContent = 'FRAME 0' + (idx + 1) + ' / 0' + frames.length + ' · DRAG';
      };
      if (REDUCED) { draw(); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 128 — holographic foil card: tilt + rainbow sheen follows pointer */
    h128: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var card = el.querySelector('.h128-card'), sheen = el.querySelector('.h128-sheen');
      var rx = 0, ry = 0;
      var draw = function (t) {
        var tx = p.inside ? (p.y - .5) * -18 : Math.sin(t * .0008) * 6;
        var ty = p.inside ? (p.x - .5) * 22 : Math.cos(t * .0006) * 8;
        rx += (tx - rx) * .1; ry += (ty - ry) * .1;
        card.style.transform = 'rotateX(' + rx + 'deg) rotateY(' + ry + 'deg)';
        sheen.style.transform = 'translateX(' + (ry * 2.4) + '%) translateY(' + (rx * 1.6) + '%)';
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 129 — bloom password: petals open as password strength grows (demo only) */
    h129: function (el) {
      var ac = new AbortController();
      var input = el.querySelector('input'), show = el.querySelector('.h129-show');
      var petals = [].slice.call(el.querySelectorAll('.h129-petal'));
      var state = el.querySelector('.h129-state');
      var names = ['还没开始', '嫩芽', '含苞', '半开', '盛开', '满园春色'];
      var render = function () {
        var v = input.value, score = 0;
        if (v.length >= 6) score++;
        if (v.length >= 10) score++;
        if (/[a-z]/.test(v) && /[A-Z]/.test(v)) score++;
        if (/\d/.test(v)) score++;
        if (/[^A-Za-z0-9]/.test(v)) score++;
        petals.forEach(function (pt, i) {
          var open = i < score ? 1 : .18;
          pt.style.transform = 'translate(-50%,-92%) rotate(' + (i * 72) + 'deg) scale(' + (.72 + open * .55) + ')';
          pt.style.opacity = .25 + open * .75;
        });
        state.textContent = v ? '强度：' + names[score] + '（' + score + ' / 5）' : '输入密码，花会慢慢开';
      };
      input.addEventListener('input', render, { signal: ac.signal });
      show.addEventListener('click', function () {
        var reveal = input.type === 'password';
        input.type = reveal ? 'text' : 'password';
        show.textContent = reveal ? '隐藏' : '显示';
        input.focus();
      }, { signal: ac.signal });
      render();
      return function () { ac.abort(); };
    },

    /* 130 — color wash: wheel/drag/keys wash through four colour chapters */
    h130: function (el) {
      var ac = new AbortController();
      var word = el.querySelector('.h130-word'), sub = el.querySelector('.h130-sub');
      var dots = [].slice.call(el.querySelectorAll('.h130-dots i'));
      var chapters = [
        { w: '清晨', s: '第一章 · 光线先到，故事后到', a: '#274156', b: '#0e1a24' },
        { w: '正午', s: '第二章 · 把主体推到画面中央', a: '#177245', b: '#0d3d24' },
        { w: '黄昏', s: '第三章 · 颜色开始讲情绪', a: '#c96a2b', b: '#5c2a10' },
        { w: '夜里', s: '第四章 · 留一盏灯给标题', a: '#3d2b5c', b: '#150f26' }
      ];
      var pos = 0, target = 0, dragging = false, lastY = 0;
      var go = function (d) { target = clamp(target + d, 0, chapters.length - 1); };
      el.addEventListener('wheel', function (e) { e.preventDefault(); go(e.deltaY > 0 ? .14 : -.14); }, { signal: ac.signal, passive: false });
      el.addEventListener('pointerdown', function (e) { dragging = true; lastY = e.clientY; el.setPointerCapture(e.pointerId); }, { signal: ac.signal });
      el.addEventListener('pointermove', function (e) {
        if (!dragging) return;
        go((lastY - e.clientY) / 220); lastY = e.clientY;
      }, { signal: ac.signal });
      el.addEventListener('pointerup', function () { dragging = false; target = Math.round(target); }, { signal: ac.signal });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') { go(1); e.preventDefault(); }
        if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') { go(-1); e.preventDefault(); }
      }, { signal: ac.signal });
      var draw = function () {
        pos += (target - pos) * (REDUCED ? 1 : .09);
        var i = clamp(Math.floor(pos), 0, chapters.length - 2), k = clamp(pos - i, 0, 1);
        var A = chapters[i], B = chapters[i + 1];
        el.style.background = 'linear-gradient(160deg,' + mixHex(A.a, B.a, k) + ',' + mixHex(A.b, B.b, k) + ')';
        var near = k < .5 ? A : B;
        word.textContent = near.w; sub.textContent = near.s;
        var shift = (k < .5 ? -k : 1 - k) * 46;
        word.style.transform = 'translateY(' + shift + 'px)';
        word.style.opacity = 1 - Math.abs(k - .5) * .9;
        dots.forEach(function (d, di) { d.classList.toggle('on', di === Math.round(pos)); });
      };
      if (REDUCED) { draw(); var iv = setInterval(draw, 120); return function () { clearInterval(iv); ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 131 — throw card stack: drag & fling cards away, stack advances */
    h131: function (el) {
      var ac = new AbortController();
      var cards = [].slice.call(el.querySelectorAll('.h131-card'));
      var state = el.querySelector('.h131-state'), reset = el.querySelector('.h131-reset');
      var order = cards.map(function (_, i) { return i; });
      var drag = null, flying = [];
      var layout = function () {
        order.forEach(function (ci, depth) {
          var c = cards[ci];
          if (drag && drag.ci === ci) return;
          c.style.zIndex = 10 - depth;
          c.style.transform = 'translate(-50%,-50%) translateY(' + depth * 14 + 'px) scale(' + (1 - depth * .05) + ') rotate(' + (depth % 2 ? 2.4 : -2.4) * Math.min(depth, 2) + 'deg)';
          c.style.opacity = depth > 3 ? 0 : 1;
        });
        state.textContent = order.length ? '还剩 ' + order.length + ' 张 · 拖走最上面那张' : '全部看完，点重新洗牌';
      };
      var fling = function (ci, dir, vx) {
        order = order.filter(function (x) { return x !== ci; });
        flying.push({ ci: ci, x: dir * 60, y: -30, vx: vx || dir * 16, vy: -7, rot: dir * 8, vr: dir * 1.6 });
        layout();
      };
      cards.forEach(function (c, ci) {
        c.addEventListener('pointerdown', function (e) {
          if (order[0] !== ci) return;
          drag = { ci: ci, sx: e.clientX, sy: e.clientY, dx: 0, dy: 0, vx: 0, lx: e.clientX };
          c.setPointerCapture(e.pointerId);
        }, { signal: ac.signal });
        c.addEventListener('pointermove', function (e) {
          if (!drag || drag.ci !== ci) return;
          drag.vx = e.clientX - drag.lx; drag.lx = e.clientX;
          drag.dx = e.clientX - drag.sx; drag.dy = e.clientY - drag.sy;
          c.style.transform = 'translate(-50%,-50%) translate(' + drag.dx + 'px,' + drag.dy + 'px) rotate(' + drag.dx * .06 + 'deg)';
        }, { signal: ac.signal });
        c.addEventListener('pointerup', function () {
          if (!drag || drag.ci !== ci) return;
          var d = drag; drag = null;
          if (Math.abs(d.dx) > 90 || Math.abs(d.vx) > 9) fling(ci, d.dx >= 0 ? 1 : -1, clamp(d.vx, -22, 22));
          else layout();
        }, { signal: ac.signal });
      });
      el.addEventListener('keydown', function (e) {
        if (!order.length) return;
        if (e.key === 'ArrowRight') { fling(order[0], 1); e.preventDefault(); }
        if (e.key === 'ArrowLeft') { fling(order[0], -1); e.preventDefault(); }
      }, { signal: ac.signal });
      reset.addEventListener('click', function () {
        order = cards.map(function (_, i) { return i; });
        flying = []; layout();
      }, { signal: ac.signal });
      var draw = function () {
        flying = flying.filter(function (f) { return Math.abs(f.x) < 900; });
        flying.forEach(function (f) {
          f.x += f.vx; f.y += f.vy; f.vy += .55; f.rot += f.vr;
          var c = cards[f.ci];
          c.style.zIndex = 20;
          c.style.transform = 'translate(-50%,-50%) translate(' + f.x + 'px,' + f.y + 'px) rotate(' + f.rot + 'deg)';
        });
      };
      layout();
      if (REDUCED) return function () { ac.abort(); };
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 132 — gravity ball pit: button drops bouncing balls that pile up */
    h132: function (el) {
      var ac = new AbortController();
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var btn = el.querySelector('.h132-btn');
      var balls = [], colors = ['#e4572e', '#c9a24b', '#9fd8ae', '#7ab8d9', '#f2a7b8'];
      var drop = function (cx, n) {
        var r = el.getBoundingClientRect();
        for (var i = 0; i < n; i++) {
          balls.push({ x: (cx || r.width / 2) + (Math.random() - .5) * 220, y: 175 + Math.random() * 50,
            vx: (Math.random() - .5) * 5, vy: Math.random() * 2, rad: 11 + Math.random() * 13,
            c: colors[Math.floor(Math.random() * colors.length)] });
        }
        if (balls.length > 110) balls.splice(0, balls.length - 110);
      };
      btn.addEventListener('click', function () { drop(null, REDUCED ? 0 : 14); if (REDUCED) draw(); }, { signal: ac.signal });
      cv.addEventListener('pointerdown', function (e) {
        var r = el.getBoundingClientRect();
        drop(e.clientX - r.left, 5);
      }, { signal: ac.signal });
      var draw = function () {
        var r = el.getBoundingClientRect(), W = r.width, H = r.height;
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        ctx.clearRect(0, 0, W, H);
        balls.forEach(function (b) {
          if (!REDUCED) {
            b.vy += .42; b.x += b.vx; b.y += b.vy;
            if (b.y > H - b.rad) { b.y = H - b.rad; b.vy *= -.62; b.vx *= .9; if (Math.abs(b.vy) < 1.1) b.vy = 0; }
            if (b.x < b.rad || b.x > W - b.rad) { b.x = clamp(b.x, b.rad, W - b.rad); b.vx *= -.8; }
          }
          ctx.fillStyle = b.c;
          ctx.beginPath(); ctx.arc(b.x, b.y, b.rad, 0, 7); ctx.fill();
          ctx.fillStyle = 'rgba(255,255,255,.5)';
          ctx.beginPath(); ctx.arc(b.x - b.rad * .32, b.y - b.rad * .36, b.rad * .26, 0, 7); ctx.fill();
        });
      };
      drop(null, 18);
      if (REDUCED) { balls.forEach(function (b) { b.y = el.getBoundingClientRect().height - b.rad; }); draw(); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 133 — rain on glass: drops streak down bokeh city, click splashes */
    h133: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var drops = [], splashes = [];
      for (var i = 0; i < 46; i++) drops.push({ x: Math.random(), y: Math.random(), v: .0012 + Math.random() * .0035, wob: Math.random() * 7, len: 16 + Math.random() * 42 });
      el.addEventListener('pointerdown', function () { splashes.push({ x: p.px, y: p.py, r: 6, a: .85 }); }, { signal: ac.signal });
      var draw = function (t) {
        var r = el.getBoundingClientRect(), W = r.width, H = r.height;
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        ctx.clearRect(0, 0, W, H);
        drops.forEach(function (d) {
          if (!REDUCED) { d.y += d.v; if (d.y > 1.05) { d.y = -.05; d.x = Math.random(); } }
          var x = d.x * W + Math.sin(t * .001 + d.wob) * 3, y = d.y * H;
          var grad = ctx.createLinearGradient(x, y - d.len, x, y);
          grad.addColorStop(0, 'rgba(210,235,255,0)');
          grad.addColorStop(1, 'rgba(210,235,255,.75)');
          ctx.strokeStyle = grad; ctx.lineWidth = 2.4; ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(x, y - d.len); ctx.lineTo(x, y); ctx.stroke();
          ctx.fillStyle = 'rgba(230,245,255,.9)';
          ctx.beginPath(); ctx.arc(x, y, 3, 0, 7); ctx.fill();
        });
        splashes = splashes.filter(function (s) { return s.a > .03; });
        splashes.forEach(function (s) {
          if (!REDUCED) { s.r += 2.2; s.a *= .94; }
          ctx.strokeStyle = 'rgba(220,240,255,' + s.a + ')'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 7); ctx.stroke();
        });
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    }
  };

  var prevInit = window.initMotionDemos;
  var scopeCleanups = new WeakMap();
  window.initMotionDemos = function (scope) {
    if (prevInit) prevInit(scope);
    if (!scope) return;
    var prev = scopeCleanups.get(scope);
    if (prev) prev.forEach(function (fn) { try { fn(); } catch (e) { /* gone */ } });
    var cleanups = [];
    scope.querySelectorAll('[data-motion]').forEach(function (el) {
      var init = inits[el.dataset.motion];
      if (!init) return;
      try {
        var cleanup = init(el);
        if (typeof cleanup === 'function') cleanups.push(cleanup);
      } catch (err) { el.classList.add('stage-error'); }
    });
    scopeCleanups.set(scope, cleanups);
  };

  var petals = '';
  for (var pi = 0; pi < 5; pi++) petals += '<i class="h129-petal"></i>';
  var filmFrames = [['01 开场', '光先进来', '#274156'], ['02 人物', '脸不能漂移', '#177245'], ['03 场景', '层次要分明', '#c96a2b'], ['04 动作', '跟手才有生命', '#8a3a34'], ['05 转场', '衔接要有剧情', '#3d2b5c'], ['06 收尾', '验证完才交付', '#e4572e']]
    .map(function (f) { return '<div class="h127-frame" style="background:linear-gradient(150deg,' + f[2] + ',#0a0a0a)"><b>' + f[0] + '</b><span>' + f[1] + '</span></div>'; }).join('');
  var throwCards = [['摄影', '时装大片 · 人物锁定', '#e4572e'], ['品牌', 'Logo 全案 · 设计系统', '#c9a24b'], ['动效', '网站交互 · 物理缓动', '#177245'], ['代码', '自动化 · 可验证交付', '#274156'], ['电商', '转化增长 · 真实数据', '#8a3a34']]
    .map(function (c) { return '<div class="h131-card" style="background:linear-gradient(155deg,' + c[2] + ',#0a0a0a)"><b>' + c[0] + '</b><span>' + c[1] + '</span></div>'; }).join('');

  demos.push(
    {
      id: '124', title: 'Chromatic Split Type', category: 'type', tag: 'TYPE / RGB SPLIT', source: 'Motion in Design',
      desc: '色差分离字：指针越快，红青两层字错位越远，停下慢慢合拢。',
      effect: '灵感来源：Motion in Design 的色差/故障排版细节。原创实现：红、青两层同字以 screen 混合，偏移量由指针速度与位置驱动并弹簧衰减，静置时缓慢呼吸错位；适合音乐/潮流品牌大标题。',
      preview: '<div class="stage h124" data-motion="h124"><span class="h-tag">CHROMATIC / 124</span>' +
        '<div class="h124-word" aria-label="色差"><span class="h124-layer h124-r" aria-hidden="true">SPLIT</span>' +
        '<span class="h124-layer h124-c" aria-hidden="true">SPLIT</span><span class="h124-main">SPLIT</span></div>' +
        '<p>快速横扫指针，看字裂开</p></div>',
      code: '// Layer offset follows pointer velocity, springs back.\\nox += (clamp(vx*.9,-26,26) - ox) * .12;'
    },
    {
      id: '125', title: 'Glass Loupe Lens', category: 'hover', tag: 'LENS / MAGNIFY', source: 'Hover States',
      desc: '玻璃放大镜：镜片跟随指针，镜内网格与大字放大 1.6 倍。',
      effect: '灵感来源：Hover States 收录的放大镜/透镜悬停站。原创实现：圆形镜片内放一份同场景副本，按 1.6 倍缩放并反向平移对齐，弹簧跟随指针，方向键也可移动；适合作品细节/材质查看。',
      preview: '<div class="stage h125" data-motion="h125" tabindex="0" role="region" aria-label="玻璃放大镜，移动指针或用方向键查看细节">' +
        '<span class="h-tag">LOUPE / 125</span>' +
        '<div class="h125-scene"><b>细节<br>决定质感</b><span>把镜片移到字上看</span></div>' +
        '<div class="h125-lens"><div class="h125-lens-inner"><b>细节<br>决定质感</b><span>把镜片移到字上看</span></div></div></div>',
      code: '// Lens inner copy scales 1.6x, counter-translated to align.\\ninner.transform = translate(R - cx*1.6, R - cy*1.6) scale(1.6);'
    },
    {
      id: '126', title: 'Firefly Swarm Field', category: 'depth', tag: 'SWARM / GLOW', source: 'Scrolltide Shaders',
      desc: '萤火虫群：70 只光点游荡闪烁，指针一到就聚拢过来。',
      effect: '灵感来源：Scrolltide Shaders 的粒子群/萤火背景。原创实现：Canvas 每只萤火带相位闪烁与游荡噪声，远处被指针吸引、近处避让形成光环，静置时光源自动巡游；适合夜景/户外品牌首屏。',
      preview: '<div class="stage h126" data-motion="h126"><canvas aria-label="萤火虫群，移动指针吸引光点"></canvas>' +
        '<span class="h-tag">FIREFLIES / 126</span><b>它们会跟你走</b><span class="stage-hint">GUIDE THE SWARM</span></div>',
      code: '// Attract beyond 90px, repel inside — a living halo.\\npull = dist > 90 ? .012 : -.02;'
    },
    {
      id: '127', title: 'Vertical Film Strip', category: 'scroll', tag: 'FILM / SCRUB', source: 'Landing Love',
      desc: '竖版胶片条：拖动或滚动，六格画面带惯性循环放映。',
      effect: '灵感来源：Landing Love 收录的影视/摄影站胶片条。原创实现：带齿孔边框的竖胶片，拖拽/滚轮/方向键驱动位置与惯性，画面循环卷动、居中格放大变亮；适合视频作品/拍摄花絮段。',
      preview: '<div class="stage h127" data-motion="h127" tabindex="0" role="region" aria-label="竖版胶片条，拖动或滚动或用方向键放映">' +
        '<span class="h-tag">FILM / 127</span><div class="h127-strip">' + filmFrames + '</div>' +
        '<span class="h127-state">FRAME 01 / 06 · DRAG</span></div>',
      code: '// Position wraps modulo strip height; centre frame brightens.\\ny = ((i*FH + pos) % total + total) % total - FH;'
    },
    {
      id: '128', title: 'Holographic Foil Card', category: 'depth', tag: 'CARD / FOIL', source: 'Awwwards',
      desc: '全息箔卡：卡片随指针倾斜，彩虹光泽在卡面流动。',
      effect: '灵感来源：Awwwards 金融/会员卡站的全息箔面。原创实现：3D 倾斜跟随指针，彩虹渐变光泽层以 screen 混合反向流动，静置时缓慢摇摆；适合会员卡/支付/高端身份卡展示。',
      preview: '<div class="stage h128" data-motion="h128"><span class="h-tag">FOIL / 128</span>' +
        '<div class="h128-card"><div class="h128-sheen"></div><b>AKA.CRISTI</b><span>MEMBER · MOTION ARCHIVE</span>' +
        '<i class="h128-chip"></i><span class="h128-num">•••• 2026</span></div>' +
        '<span class="stage-hint">TILT THE CARD</span></div>',
      code: '// Tilt from pointer; sheen counter-flows across the foil.\\ncard.rotateY = (p.x - .5) * 22;'
    },
    {
      id: '129', title: 'Bloom Password Field', category: 'hover', tag: 'FORM / BLOOM', source: 'CTA Gallery',
      desc: '开花密码框：密码越强，五片花瓣开得越盛（纯演示不存）。',
      effect: '灵感来源：CTA Gallery 的表单微反馈形态。原创实现：按长度/大小写/数字/符号五档评分，花瓣逐片展开放大，文案同步强度，显示/隐藏可切换；适合注册表单的温柔反馈，演示不保存任何输入。',
      preview: '<div class="stage h129" data-motion="h129"><span class="h-tag">BLOOM / 129</span>' +
        '<div class="h129-flower" aria-hidden="true">' + petals + '<i class="h129-core"></i></div>' +
        '<div class="h129-field"><input type="password" autocomplete="off" placeholder="试着输入一个强密码" aria-label="演示密码输入，不会保存">' +
        '<button type="button" class="h129-show">显示</button></div>' +
        '<span class="h129-state">输入密码，花会慢慢开</span></div>',
      code: '// Five strength checks open five petals one by one.\\npetal.scale = .45 + (i < score ? 1 : .18) * .65;'
    },
    {
      id: '130', title: 'Color Wash Scroll Panels', category: 'scroll', tag: 'SCROLL / WASH', source: 'Scrolltide Components',
      desc: '色彩章节：滚动时整屏颜色像水洗一样过渡到下一章。',
      effect: '灵感来源：Scrolltide Components 的全屏色章滚动段。原创实现：滚轮/拖拽/方向键推进四章，背景双色在章节间插值水洗，大字升降淡入淡出，圆点指示进度；适合品牌故事/服务章节叙事。',
      preview: '<div class="stage h130" data-motion="h130" tabindex="0" role="region" aria-label="色彩章节，滚动或拖拽或用方向键切换章节">' +
        '<span class="h-tag">WASH / 130</span><div class="h130-word">清晨</div>' +
        '<p class="h130-sub">第一章 · 光线先到，故事后到</p>' +
        '<div class="h130-dots"><i class="on"></i><i></i><i></i><i></i></div>' +
        '<span class="stage-hint">SCROLL THE CHAPTERS</span></div>',
      code: '// Background colours interpolate between chapters.\\nbg = linear-gradient(mix(A.a,B.a,k), mix(A.b,B.b,k));'
    },
    {
      id: '131', title: 'Throw Card Stack', category: 'depth', tag: 'CARDS / THROW', source: 'Scrolltide Components',
      desc: '甩卡堆：拖走最上面那张卡，下一张自动顶上来。',
      effect: '灵感来源：Scrolltide Components 的可甩卡组形态。原创实现：五张服务卡叠放微旋转，拖拽跟手倾斜，松手超阈值带重力飞出，未超阈值弹回，方向键也可甩卡，可重新洗牌；适合服务/作品快速浏览。',
      preview: '<div class="stage h131" data-motion="h131" tabindex="0" role="region" aria-label="甩卡堆，拖走最上面那张卡或用左右方向键">' +
        '<span class="h-tag">THROW / 131</span>' + throwCards +
        '<span class="h131-state">还剩 5 张 · 拖走最上面那张</span>' +
        '<button type="button" class="h131-reset">重新洗牌</button></div>',
      code: '// Release past 90px flings the card with gravity.\\nif (|dx| > 90) fling(card, sign(dx));'
    },
    {
      id: '132', title: 'Gravity Ball Pit CTA', category: 'hover', tag: 'CTA / GRAVITY', source: 'CTA Gallery',
      desc: '重力球池 CTA：点按钮掉下一把彩球，弹跳堆在底部。',
      effect: '灵感来源：CTA Gallery 的物理型按钮反馈。原创实现：Canvas 彩球带重力、地面反弹衰减与墙壁碰撞，点击画布任意位置也能掉球，上限 110 个自动回收；适合活动/抽奖/庆祝型主 CTA。',
      preview: '<div class="stage h132" data-motion="h132"><canvas aria-label="重力球池，点击任意位置掉球"></canvas>' +
        '<span class="h-tag">BALL PIT / 132</span><b>点一下，掉一把球。</b>' +
        '<button type="button" class="h132-btn">再来一把 ↓</button></div>',
      code: '// Balls fall, bounce with damping, pile at the floor.\\nb.vy += .42; if (b.y > H - rad) b.vy *= -.62;'
    },
    {
      id: '133', title: 'Rain on Glass', category: 'loop', tag: 'RAIN / BOKEH', source: 'Scrolltide Shaders',
      desc: '雨打玻璃：雨滴在城市光斑前滑落，点击溅起水花。',
      effect: '灵感来源：Scrolltide Shaders 的雨幕/玻璃类背景。原创实现：Canvas 46 条雨痕带渐变拖尾与水滴头，在 CSS 光斑城市夜景前滑落摇摆，点击溅起扩散水圈；适合摄影/夜景/情绪品牌首屏。',
      preview: '<div class="stage h133" data-motion="h133"><canvas aria-label="雨打玻璃，点击溅起水花"></canvas>' +
        '<span class="h-tag">RAIN / 133</span><b>窗外在下雨</b><span class="stage-hint">CLICK FOR SPLASH</span></div>',
      code: '// Streaks fall with gradient trails over bokeh.\\nd.y += d.v; trail = gradient(transparent -> .75);'
    }
  );

  updateCounts();
  renderDemos();
})();
