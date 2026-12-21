/* AKA.CRISTI Motion Archive — harvest batch 2026-12-22 (demos 114–123).
   Inspiration references (effect & structure only, original code):
   Scrolltide Shaders / Components, Hover States, CTA Gallery, Awwwards,
   Landing Love, Motion in Design. No paid prompts/source copied. */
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
    var p = { x: .5, y: .5, px: 0, py: 0, inside: false, down: false };
    var set = function (e) {
      var r = el.getBoundingClientRect();
      p.px = e.clientX - r.left; p.py = e.clientY - r.top;
      p.x = clamp(p.px / r.width, 0, 1); p.y = clamp(p.py / r.height, 0, 1);
    };
    el.addEventListener('pointermove', set, { signal: ac.signal });
    el.addEventListener('pointerenter', function (e) { p.inside = true; set(e); }, { signal: ac.signal });
    el.addEventListener('pointerleave', function () { p.inside = false; p.down = false; }, { signal: ac.signal });
    el.addEventListener('pointerdown', function (e) { p.down = true; p.inside = true; set(e); }, { signal: ac.signal });
    addEventListener('pointerup', function () { p.down = false; }, { signal: ac.signal });
    return p;
  }

  var inits = {
    /* 114 — dot matrix: dots repel from pointer and spring home */
    h114: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var dots = [], cols = 26, rows = 15;
      for (var i = 0; i < cols * rows; i++) dots.push({ ox: 0, oy: 0, x: 0, y: 0, vx: 0, vy: 0 });
      var draw = function (t) {
        var r = el.getBoundingClientRect(), W = r.width, H = r.height;
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        var fx = p.inside ? p.px : (Math.sin(t * .0005) * .35 + .5) * W;
        var fy = p.inside ? p.py : (Math.cos(t * .0007) * .3 + .5) * H;
        ctx.clearRect(0, 0, W, H);
        dots.forEach(function (d, i) {
          d.ox = (i % cols) / (cols - 1) * (W - 80) + 40;
          d.oy = Math.floor(i / cols) / (rows - 1) * (H - 110) + 60;
          if (!d.x) { d.x = d.ox; d.y = d.oy; }
          var dx = d.x - fx, dy = d.y - fy, dist = Math.hypot(dx, dy) || 1;
          if (dist < 120) { var f = (120 - dist) / 120 * 2.6; d.vx += dx / dist * f; d.vy += dy / dist * f; }
          d.vx += (d.ox - d.x) * .045; d.vy += (d.oy - d.y) * .045;
          d.vx *= .86; d.vy *= .86; d.x += d.vx; d.y += d.vy;
          var hot = clamp(1 - dist / 160, 0, 1);
          ctx.fillStyle = hot > .55 ? '#e4572e' : 'rgba(159,216,174,' + (.35 + hot * .6) + ')';
          ctx.beginPath(); ctx.arc(d.x, d.y, 2.4 + hot * 3.4, 0, 7); ctx.fill();
        });
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 115 — variable weight: letters thicken near pointer */
    h115: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var letters = [].slice.call(el.querySelectorAll('.h115-letter'));
      var draw = function (t) {
        letters.forEach(function (L, i) {
          var cx = (i + .5) / letters.length;
          var focus = p.inside ? p.x : .5 + Math.sin(t * .0009) * .38;
          var k = Math.max(0, 1 - Math.abs(cx - focus) * 3.2);
          var w = Math.round(300 + k * 560);
          L.style.fontVariationSettings = "'wght' " + w;
          L.style.fontWeight = w;
          L.style.transform = 'translateY(' + (-k * 8) + 'px)';
          L.style.color = k > .72 ? '#e4572e' : '#0a0a0a';
        });
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 116 — ink ripples: click drops expanding rings, idle auto-drops */
    h116: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var rings = [], lastAuto = 0;
      var drop = function (x, y) { rings.push({ x: x, y: y, r: 4, a: .9 }); if (rings.length > 14) rings.shift(); };
      el.addEventListener('pointerdown', function () { drop(p.px, p.py); }, { signal: ac.signal });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { var r = el.getBoundingClientRect(); drop(r.width / 2, r.height / 2); }
      }, { signal: ac.signal });
      var draw = function (t) {
        var r = el.getBoundingClientRect(), W = r.width, H = r.height;
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        if (!REDUCED && t - lastAuto > 1600) { lastAuto = t; drop(W * (.25 + Math.random() * .5), H * (.3 + Math.random() * .4)); }
        ctx.clearRect(0, 0, W, H);
        rings = rings.filter(function (g) { return g.a > .02; });
        rings.forEach(function (g) {
          g.r += REDUCED ? 0 : 2.6; g.a *= .985;
          [0, 26, 52].forEach(function (off, i) {
            ctx.strokeStyle = 'rgba(207,224,212,' + (g.a * (1 - i * .3)) + ')';
            ctx.lineWidth = 2.4 - i * .6;
            ctx.beginPath(); ctx.arc(g.x, g.y, g.r + off, 0, 7); ctx.stroke();
          });
          ctx.fillStyle = 'rgba(228,87,46,' + g.a + ')';
          ctx.beginPath(); ctx.arc(g.x, g.y, 4, 0, 7); ctx.fill();
        });
      };
      if (REDUCED) { var r0 = el.getBoundingClientRect(); drop(r0.width / 2, r0.height / 2); draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 117 — billing toggle: thumb slides, price counts between plans */
    h117: function (el) {
      var ac = new AbortController();
      var opts = [].slice.call(el.querySelectorAll('.h117-opt'));
      var amount = el.querySelector('.h117-amount'), per = el.querySelector('.h117-per'),
          save = el.querySelector('.h117-save');
      var plans = [{ v: 49, per: '/ 月', save: '按月付，随时取消' }, { v: 39, per: '/ 月 · 年付', save: '年付省 20%，一次付清' }];
      var cur = 49, target = 49, yearly = false;
      var set = function (i) {
        yearly = i === 1;
        el.classList.toggle('yearly', yearly);
        opts.forEach(function (o, j) { o.setAttribute('aria-pressed', String(i === j)); });
        target = plans[i].v; per.textContent = plans[i].per; save.textContent = plans[i].save;
        if (REDUCED) { cur = target; amount.textContent = '$' + cur; }
      };
      opts.forEach(function (o, i) { o.addEventListener('click', function () { set(i); }, { signal: ac.signal }); });
      if (REDUCED) return function () { ac.abort(); };
      var stop = rafLoop(el, function () {
        cur += (target - cur) * .12;
        if (Math.abs(target - cur) < .05) cur = target;
        amount.textContent = '$' + Math.round(cur);
        var k = Math.abs(target - cur) / 10;
        amount.style.transform = 'scale(' + (1 + k * .14) + ')';
      });
      return function () { stop(); ac.abort(); };
    },

    /* 118 — card fan: hover/click spreads five cards like a hand */
    h118: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cards = [].slice.call(el.querySelectorAll('.h118-card'));
      var open = 0, pinned = false;
      el.addEventListener('click', function () { pinned = !pinned; }, { signal: ac.signal });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') pinned = !pinned;
      }, { signal: ac.signal });
      var draw = function () {
        cards.forEach(function (c, i) {
          var mid = i - (cards.length - 1) / 2;
          var rot = mid * 9 * open, x = mid * 27 * open, y = Math.abs(mid) * 10 * open;
          c.style.transform = 'translate(' + x + 'px,' + y + 'px) rotate(' + rot + 'deg)';
          c.style.zIndex = i;
        });
      };
      if (REDUCED) { open = 1; draw(); return function () { ac.abort(); }; }
      var stop = rafLoop(el, function (t) {
        var target = (p.inside || pinned) ? 1 : .22 + Math.sin(t * .001) * .08;
        open += (target - open) * .07;
        draw();
      });
      return function () { stop(); ac.abort(); };
    },

    /* 119 — waveform scrub: drag playhead, bars light up played */
    h119: function (el) {
      var ac = new AbortController();
      var wave = el.querySelector('.h119-wave'), bars = [].slice.call(el.querySelectorAll('.h119-bar'));
      var time = el.querySelector('.h119-time'), state = el.querySelector('.h119-state');
      var pos = .32, playing = true, scrubbing = false;
      var fmt = function (s) { return Math.floor(s / 60) + ':' + ('0' + Math.floor(s % 60)).slice(-2); };
      var draw = function (t) {
        bars.forEach(function (b, i) {
          var k = i / bars.length;
          var base = .25 + Math.abs(Math.sin(i * 1.7) * .5 + Math.sin(i * .43) * .25);
          var pulse = playing && !REDUCED ? Math.sin(t * .006 + i * .8) * .12 : 0;
          b.style.height = clamp((base + pulse) * 100, 8, 100) + '%';
          b.classList.toggle('played', k <= pos);
        });
        time.textContent = fmt(pos * 214) + ' / 3:34';
        state.textContent = scrubbing ? '擦洗中…' : playing ? '▶ 播放中 · 拖动擦洗' : '⏸ 已暂停 · 点击波形继续';
      };
      var seek = function (e) {
        var r = wave.getBoundingClientRect();
        pos = clamp((e.clientX - r.left) / r.width, 0, 1);
      };
      wave.addEventListener('pointerdown', function (e) { scrubbing = true; wave.setPointerCapture(e.pointerId); seek(e); }, { signal: ac.signal });
      wave.addEventListener('pointermove', function (e) { if (scrubbing) seek(e); }, { signal: ac.signal });
      wave.addEventListener('pointerup', function () { scrubbing = false; playing = true; }, { signal: ac.signal });
      wave.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') pos = clamp(pos + .04, 0, 1);
        if (e.key === 'ArrowLeft') pos = clamp(pos - .04, 0, 1);
        if (e.key === ' ') { playing = !playing; e.preventDefault(); }
      }, { signal: ac.signal });
      if (REDUCED) { playing = false; draw(0); return function () { ac.abort(); }; }
      var last = 0;
      var stop = rafLoop(el, function (t) {
        if (playing && !scrubbing && last) pos = (pos + (t - last) / 214000) % 1;
        last = t; draw(t);
      });
      return function () { stop(); ac.abort(); };
    },

    /* 120 — topographic contours bulge toward pointer */
    h120: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var draw = function (t) {
        var r = el.getBoundingClientRect(), W = r.width, H = r.height;
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        var fx = p.inside ? p.px : (Math.sin(t * .0004) * .3 + .55) * W;
        var fy = p.inside ? p.py : (Math.cos(t * .00055) * .25 + .5) * H;
        ctx.clearRect(0, 0, W, H);
        for (var ring = 1; ring <= 11; ring++) {
          ctx.strokeStyle = ring % 4 === 0 ? 'rgba(228,87,46,.8)' : 'rgba(10,10,10,.42)';
          ctx.lineWidth = ring % 4 === 0 ? 2.2 : 1.4;
          ctx.beginPath();
          for (var a = 0; a <= Math.PI * 2 + .1; a += .08) {
            var wob = Math.sin(a * 3 + ring * 1.3 + t * .0003) * 9 + Math.cos(a * 5 - ring) * 5;
            var rad = ring * Math.min(W, H) * .052 + wob;
            var x = fx + Math.cos(a) * rad * 1.35, y = fy + Math.sin(a) * rad;
            if (a === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
        ctx.fillStyle = '#e4572e';
        ctx.beginPath(); ctx.arc(fx, fy, 5, 0, 7); ctx.fill();
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 121 — sticky stack: wheel/drag advances cards that pile up */
    h121: function (el) {
      var ac = new AbortController();
      var cards = [].slice.call(el.querySelectorAll('.h121-card'));
      var dots = [].slice.call(el.querySelectorAll('.h121-dots i'));
      var prog = 0, target = 0, dragging = false, startY = 0, startT = 0;
      var draw = function () {
        cards.forEach(function (c, i) {
          var local = clamp(prog - i + 1, 0, 1); /* 1 once this card has landed */
          var buried = clamp(prog - i, 0, 1);    /* covered by next card */
          var y = (1 - local) * 118;
          var s = 1 - buried * .07;
          c.style.transform = 'translateY(' + y + '%) scale(' + s + ')';
          c.style.filter = 'brightness(' + (1 - buried * .35) + ')';
          c.style.zIndex = i;
        });
        var cur = clamp(Math.round(prog), 0, cards.length - 1);
        dots.forEach(function (d, i) { d.classList.toggle('on', i === cur); });
      };
      el.addEventListener('wheel', function (e) {
        target = clamp(target + e.deltaY * .0016, 0, cards.length - 1);
      }, { signal: ac.signal, passive: true });
      el.addEventListener('pointerdown', function (e) { dragging = true; startY = e.clientY; startT = target; }, { signal: ac.signal });
      el.addEventListener('pointermove', function (e) {
        if (dragging) target = clamp(startT + (startY - e.clientY) / 160, 0, cards.length - 1);
      }, { signal: ac.signal });
      addEventListener('pointerup', function () { dragging = false; target = Math.round(target); }, { signal: ac.signal });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') target = clamp(Math.round(target) + 1, 0, cards.length - 1);
        if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') target = clamp(Math.round(target) - 1, 0, cards.length - 1);
      }, { signal: ac.signal });
      if (REDUCED) { prog = target = 1; draw(); return function () { ac.abort(); }; }
      var stop = rafLoop(el, function () { prog += (target - prog) * .09; draw(); });
      return function () { stop(); ac.abort(); };
    },

    /* 122 — confetti burst CTA with gravity particles */
    h122: function (el) {
      var ac = new AbortController();
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var btn = el.querySelector('.h122-btn'), state = el.querySelector('.h122-state');
      var parts = [], colors = ['#e4572e', '#c9a24b', '#9fd8ae', '#f5f5f0', '#7ab8e0'], bursts = 0;
      var burst = function () {
        var r = el.getBoundingClientRect(), b = btn.getBoundingClientRect();
        var cx = b.left - r.left + b.width / 2, cy = b.top - r.top + b.height / 2;
        for (var i = 0; i < 90; i++) {
          var a = Math.random() * Math.PI * 2, sp = 2 + Math.random() * 7;
          parts.push({ x: cx, y: cy, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 4,
                       s: 4 + Math.random() * 7, rot: Math.random() * 7, vr: (Math.random() - .5) * .4,
                       c: colors[i % colors.length], life: 1 });
        }
        bursts++;
        state.textContent = '已庆祝 × ' + bursts + ' — 再点一次';
      };
      btn.addEventListener('click', burst, { signal: ac.signal });
      if (REDUCED) { state.textContent = '点击按钮（已降级：无粒子动画）'; return function () { ac.abort(); }; }
      var stop = rafLoop(el, function () {
        var r = el.getBoundingClientRect(), W = r.width, H = r.height;
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        ctx.clearRect(0, 0, W, H);
        parts = parts.filter(function (q) { return q.life > 0 && q.y < H + 30; });
        parts.forEach(function (q) {
          q.vy += .22; q.vx *= .985; q.x += q.vx; q.y += q.vy; q.rot += q.vr; q.life -= .008;
          ctx.save(); ctx.translate(q.x, q.y); ctx.rotate(q.rot);
          ctx.globalAlpha = clamp(q.life, 0, 1); ctx.fillStyle = q.c;
          ctx.fillRect(-q.s / 2, -q.s / 4, q.s, q.s / 2); ctx.restore();
        });
        ctx.globalAlpha = 1;
      });
      return function () { stop(); ac.abort(); };
    },

    /* 123 — day/night arc: slider moves sun, sky grades through the day */
    h123: function (el) {
      var ac = new AbortController();
      var sun = el.querySelector('.h123-sun'), range = el.querySelector('.h123-range'),
          time = el.querySelector('.h123-time'), phase = el.querySelector('.h123-phase');
      var stops = [
        { t: 0, sky: ['#0b1026', '#1c2b4a'], sun: '#f5f5f0', name: '深夜' },
        { t: .28, sky: ['#3a4a7a', '#e88a5a'], sun: '#ffd9a0', name: '清晨' },
        { t: .5, sky: ['#7ab8e0', '#cfe8f5'], sun: '#fff3c4', name: '正午' },
        { t: .74, sky: ['#e88a5a', '#8a3a34'], sun: '#ffb37a', name: '黄昏' },
        { t: 1, sky: ['#0b1026', '#1c2b4a'], sun: '#f5f5f0', name: '深夜' }
      ];
      var mix = function (a, b, k) {
        var pa = [1, 3, 5].map(function (i) { return parseInt(a.substr(i, 2), 16); });
        var pb = [1, 3, 5].map(function (i) { return parseInt(b.substr(i, 2), 16); });
        return 'rgb(' + pa.map(function (v, i) { return Math.round(v + (pb[i] - v) * k); }).join(',') + ')';
      };
      var draw = function () {
        var v = range.value / 1000;
        var seg = stops[0], next = stops[stops.length - 1];
        for (var i = 0; i < stops.length - 1; i++) {
          if (v >= stops[i].t && v <= stops[i + 1].t) { seg = stops[i]; next = stops[i + 1]; break; }
        }
        var k = (v - seg.t) / Math.max(.001, next.t - seg.t);
        el.style.background = 'linear-gradient(180deg,' + mix(seg.sky[0], next.sky[0], k) + ',' + mix(seg.sky[1], next.sky[1], k) + ')';
        var ang = Math.PI * (1 - v);
        sun.style.left = (50 + Math.cos(ang) * 38) + '%';
        sun.style.top = (74 - Math.sin(ang) * 52) + '%';
        sun.style.background = mix(seg.sun, next.sun, k);
        sun.style.boxShadow = '0 0 44px 12px ' + mix(seg.sun, next.sun, k);
        var mins = Math.round(v * 1440);
        time.textContent = ('0' + Math.floor(mins / 60) % 24).slice(-2) + ':' + ('0' + mins % 60).slice(-2);
        phase.textContent = k < .5 ? seg.name : next.name;
      };
      range.addEventListener('input', draw, { signal: ac.signal });
      draw();
      return function () { ac.abort(); };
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

  var bars = '';
  for (var bi = 0; bi < 56; bi++) bars += '<i class="h119-bar"></i>';

  demos.push(
    {
      id: '114', title: 'Dot Matrix Repel Field', category: 'depth', tag: 'FIELD / DOTS', source: 'Scrolltide Shaders',
      desc: '点阵力场：390 个点被指针推开，松开弹簧弹回原位。',
      effect: '灵感来源：Scrolltide Shaders 的点阵场类背景。原创实现：Canvas 26×15 点阵，每点带速度与弹簧回位，指针 120px 内斥力推开、近处变橙放大；静置时力场中心自动巡游。',
      preview: '<div class="stage h114" data-motion="h114"><canvas aria-label="点阵力场，移动指针推开圆点"></canvas>' +
        '<span class="h-tag">DOT FIELD / 114</span><b>推开它，它会回来</b><span class="stage-hint">MOVE THROUGH</span></div>',
      code: '// Repel inside 120px, spring home with damping.\nd.vx += (d.ox - d.x) * .045; d.vx *= .86;'
    },
    {
      id: '115', title: 'Variable Weight Type', category: 'type', tag: 'TYPE / WEIGHT', source: 'Hover States',
      desc: '可变字重：指针扫过，字母逐个变粗、抬起、染橙。',
      effect: '灵感来源：Hover States 收录的可变字体悬停排版。原创实现：每字母按到指针横向距离映射 font-variation-settings 字重 300–860 并抬升，静置时焦点自动来回扫；适合首屏大标题。',
      preview: '<div class="stage h115" data-motion="h115"><span class="h-tag">VARIABLE / 115</span>' +
        '<div class="h115-word" aria-label="重量">' +
        'WEIGHT'.split('').map(function (c) { return '<span class="h115-letter">' + c + '</span>'; }).join('') +
        '</div><p>横扫指针，感受字重</p></div>',
      code: '// Letter weight maps from distance to pointer focus.\nwght = 300 + max(0, 1 - |cx - focus| * 3.2) * 560;'
    },
    {
      id: '116', title: 'Ink Ripple Field', category: 'hover', tag: 'INK / RIPPLE', source: 'Motion in Design',
      desc: '墨滴涟漪：点击水面，涟漪一圈圈扩散淡去。',
      effect: '灵感来源：Motion in Design 的水面反馈细节。原创实现：Canvas 点击落墨，三层同心环以不同透明度扩散衰减，静置时自动滴落；适合摄影/茶饮类品牌首屏的安静互动。',
      preview: '<div class="stage h116" data-motion="h116" tabindex="0" role="button" aria-label="墨滴涟漪，点击水面落墨">' +
        '<canvas></canvas><span class="h-tag">INK / 116</span><b>点一下水面</b><span class="stage-hint">CLICK THE WATER</span></div>',
      code: '// Each drop spawns 3 rings expanding with alpha decay.\ng.r += 2.6; g.a *= .985;'
    },
    {
      id: '117', title: 'Billing Toggle Morph', category: 'hover', tag: 'CTA / PRICING', source: 'CTA Gallery',
      desc: '计费切换：月付/年付滑块滑动，价格数字滚动变形。',
      effect: '灵感来源：CTA Gallery 的定价切换形态。原创实现：滑块弹性滑动，价格以缓动计数在 $49 与 $39 间滚动并轻微缩放，省钱文案同步；适合 SaaS/服务定价区。',
      preview: '<div class="stage h117" data-motion="h117"><span class="h-tag">PRICING / 117</span>' +
        '<div class="h117-toggle" role="group" aria-label="计费周期"><span class="h117-thumb"></span>' +
        '<button type="button" class="h117-opt" aria-pressed="true">按月付</button>' +
        '<button type="button" class="h117-opt" aria-pressed="false">按年付</button></div>' +
        '<div class="h117-price"><span class="h117-amount">$49</span><span class="h117-per">/ 月</span></div>' +
        '<span class="h117-save">按月付，随时取消</span></div>',
      code: '// Price eases between plans while the thumb slides.\ncur += (target - cur) * .12;'
    },
    {
      id: '118', title: 'Card Fan Spread', category: 'depth', tag: 'CARDS / FAN', source: 'Awwwards',
      desc: '扇形卡组：悬停时五张卡像扑克牌一样展开成扇。',
      effect: '灵感来源：Awwwards 作品集站的扇形卡组悬停。原创实现：五张服务卡以底部为轴心，悬停/点击按序号展开旋转与横移，静置微呼吸；适合服务/作品分类入口。',
      preview: '<div class="stage h118" data-motion="h118" tabindex="0" role="button" aria-label="扇形卡组，悬停或点击展开">' +
        '<span class="h-tag">FAN / 118</span><div class="h118-fan">' +
        [['摄影', '时装大片'], ['品牌', 'Logo 全案'], ['动效', '网站交互'], ['代码', '自动化'], ['电商', '转化增长']]
          .map(function (c, i) { return '<div class="h118-card h118-c' + i + '"><b>' + c[0] + '</b><span>' + c[1] + '</span></div>'; }).join('') +
        '</div><span class="stage-hint">HOVER TO FAN</span></div>',
      code: '// Cards rotate around a bottom pivot, spread by index.\nrot = (i - 2) * 11 * open;'
    },
    {
      id: '119', title: 'Waveform Scrub Player', category: 'scroll', tag: 'AUDIO / SCRUB', source: 'Landing Love',
      desc: '波形播放器：拖动擦洗进度，已播波形变橙，时间同步。',
      effect: '灵感来源：Landing Love 收录的音频品牌站波形播放器。原创实现：56 根波形条播放时律动、已播段变橙，拖拽/方向键擦洗进度，空格暂停；适合播客/音乐/视频作品页。',
      preview: '<div class="stage h119" data-motion="h119"><span class="h-tag">WAVEFORM / 119</span>' +
        '<b>深海电台 · 第 12 期</b>' +
        '<div class="h119-wave" tabindex="0" role="slider" aria-label="播放进度，拖动或用方向键擦洗，空格暂停">' + bars + '</div>' +
        '<div class="h119-meta"><span class="h119-time">1:08 / 3:34</span><span class="h119-state">▶ 播放中 · 拖动擦洗</span></div></div>',
      code: '// Bars before playhead turn orange; drag scrubs position.\nb.classList.toggle("played", i / bars.length <= pos);'
    },
    {
      id: '120', title: 'Topographic Contour Field', category: 'depth', tag: 'FIELD / CONTOUR', source: 'Scrolltide Shaders',
      desc: '等高线场：地形等高线以指针为峰，层层环绕呼吸。',
      effect: '灵感来源：Scrolltide Shaders 的等高线/地形类背景。原创实现：Canvas 十一圈带噪声扰动的等高线以指针为中心环绕，每四圈一根橙色主线，静置时峰顶自动漂移；适合户外/地理/数据品牌背景。',
      preview: '<div class="stage h120" data-motion="h120"><canvas aria-label="等高线地形场，移动指针移动峰顶"></canvas>' +
        '<span class="h-tag">CONTOUR / 120</span><b>峰顶跟着你</b><span class="stage-hint">MOVE THE PEAK</span></div>',
      code: '// Noisy rings centred on pointer; every 4th ring is accent.\nrad = ring * min(W,H) * .052 + sin(a*3 + ring) * 9;'
    },
    {
      id: '121', title: 'Sticky Stack Sections', category: 'scroll', tag: 'SCROLL / STACK', source: 'Scrolltide Components',
      desc: '粘性堆叠段：滚动时新卡盖上来，旧卡缩小变暗垫底。',
      effect: '灵感来源：Scrolltide Components 的 sticky stack 段落形态。原创实现：四张全幅卡，滚轮/拖拽/方向键推进，入场卡从下方升起覆盖、被盖卡缩放变暗，右侧圆点指示进度；适合服务流程/案例叙事段。',
      preview: '<div class="stage h121" data-motion="h121" tabindex="0" role="region" aria-label="粘性堆叠段，滚动或拖拽或用方向键推进">' +
        '<span class="h-tag">STACK / 121</span>' +
        [['01 策划', '先定目标，再谈画面'], ['02 拍摄', '光线与人物锁定'], ['03 后期', '逐帧核对，不漂移'], ['04 交付', '验证完才算完成']]
          .map(function (c, i) { return '<div class="h121-card h121-c' + i + '"><b>' + c[0] + '</b><p>' + c[1] + '</p></div>'; }).join('') +
        '<div class="h121-dots"><i class="on"></i><i></i><i></i><i></i></div>' +
        '<span class="stage-hint">SCROLL / DRAG</span></div>',
      code: '// Incoming card rises over; buried card scales + dims.\nscale = 1 - buried * .07; brightness = 1 - buried * .35;'
    },
    {
      id: '122', title: 'Confetti Burst CTA', category: 'hover', tag: 'CTA / BURST', source: 'CTA Gallery',
      desc: '彩纸爆发 CTA：点击按钮，90 片彩纸带重力炸开飘落。',
      effect: '灵感来源：CTA Gallery 的庆祝型按钮反馈。原创实现：Canvas 粒子从按钮中心爆发，带重力、旋转与衰减，计数庆祝次数；适合下单成功/订阅完成时刻。',
      preview: '<div class="stage h122" data-motion="h122"><canvas></canvas>' +
        '<span class="h-tag">CELEBRATE / 122</span><b>成了，就庆祝一下。</b>' +
        '<button type="button" class="h122-btn">完成订单 ✓</button>' +
        '<span class="h122-state">点击按钮庆祝</span></div>',
      code: '// 90 particles burst from button centre with gravity.\nq.vy += .22; q.x += q.vx; q.y += q.vy;'
    },
    {
      id: '123', title: 'Day Night Arc Slider', category: 'scroll', tag: 'TIME / ARC', source: 'Hover States',
      desc: '昼夜弧线：拖动滑杆，太阳走过一天，天空逐段变色。',
      effect: '灵感来源：Hover States 收录的时间感知界面。原创实现：滑杆 0–24 小时映射太阳弧线位置，天空在深夜/清晨/正午/黄昏五档间插值变色，时钟与时段名同步；适合摄影档期/营业时间可视化。',
      preview: '<div class="stage h123" data-motion="h123"><span class="h-tag">DAY ARC / 123</span>' +
        '<div class="h123-sun"></div><div class="h123-horizon"></div>' +
        '<div class="h123-copy"><span class="h123-time">12:00</span><span class="h123-phase">正午</span></div>' +
        '<input class="h123-range" type="range" min="0" max="1000" value="500" aria-label="一天中的时间"></div>',
      code: '// Slider maps to sun arc + interpolated sky stops.\nang = PI * (1 - v); left = 50 + cos(ang) * 38;'
    }
  );

  updateCounts();
  renderDemos();
})();
