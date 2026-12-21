/* AKA.CRISTI Motion Archive — harvest batch 2026-12-16 (demos 94–103).
   Inspiration references (effect & structure only, original code):
   Hover States, Awwwards, CTA Gallery, Scrolltide Components/Shaders,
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
    /* 94 — white band splits the scene open, width follows pointer */
    h94: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var band = el.querySelector('.h94-band');
      var w = 0, v = 0;
      el.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') { p.x = clamp(p.x + .12, 0, 1); p.inside = true; }
        if (e.key === 'ArrowLeft') { p.x = clamp(p.x - .12, 0, 1); p.inside = true; }
      }, { signal: ac.signal });
      if (REDUCED) { band.style.width = '46%'; return function () { ac.abort(); }; }
      var stop = rafLoop(el, function (t) {
        var target = p.inside ? 14 + p.x * 52 : 30 + Math.sin(t * .0007) * 16;
        v += (target - w) * .09; v *= .76; w += v;
        band.style.width = clamp(w, 0, 72) + '%';
      });
      return function () { stop(); ac.abort(); };
    },

    /* 95 — diamond trail + context label follows with lag */
    h95: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var label = el.querySelector('.h95-label');
      var targets = [].slice.call(el.querySelectorAll('.h95-target'));
      var diamonds = [].slice.call(el.querySelectorAll('.h95-diamond'));
      var pts = diamonds.map(function () { return { x: -40, y: -40 }; });
      var lx = -80, ly = -80;
      targets.forEach(function (b) {
        var on = function () {
          targets.forEach(function (x) { x.classList.toggle('on', x === b); });
          label.textContent = b.dataset.label;
        };
        b.addEventListener('pointerenter', on, { signal: ac.signal });
        b.addEventListener('focus', on, { signal: ac.signal });
        b.addEventListener('click', on, { signal: ac.signal });
      });
      if (REDUCED) {
        label.style.transform = 'translate(18px,16px)';
        diamonds.forEach(function (d) { d.style.display = 'none'; });
        return function () { ac.abort(); };
      }
      var stop = rafLoop(el, function () {
        var r = el.getBoundingClientRect();
        var tx = p.inside ? p.px : r.width / 2, ty = p.inside ? p.py : r.height / 2;
        var px = tx, py = ty;
        pts.forEach(function (pt, i) {
          pt.x += (px - pt.x) * .34; pt.y += (py - pt.y) * .34;
          var s = 1 - i * .16;
          diamonds[i].style.transform = 'translate(' + (pt.x - 7) + 'px,' + (pt.y - 7) + 'px) rotate(45deg) scale(' + s + ')';
          diamonds[i].style.opacity = String(1 - i * .18);
          px = pt.x; py = pt.y;
        });
        lx += (tx + 18 - lx) * .14; ly += (ty + 16 - ly) * .14;
        label.style.transform = 'translate(' + lx + 'px,' + ly + 'px)';
      });
      return function () { stop(); ac.abort(); };
    },

    /* 96 — horizontal work track, drag/wheel scrub with inertia */
    h96: function (el) {
      var ac = new AbortController();
      var track = el.querySelector('.h96-track');
      var bar = el.querySelector('.h96-bar i');
      var circles = [].slice.call(el.querySelectorAll('.h96-panel i'));
      var x = 0, v = 0, dragging = false, lastX = 0;
      var max = function () { return Math.max(0, track.scrollWidth - el.clientWidth); };
      el.addEventListener('pointerdown', function (e) {
        dragging = true; lastX = e.clientX; v = 0;
        el.setPointerCapture(e.pointerId);
      }, { signal: ac.signal });
      el.addEventListener('pointermove', function (e) {
        if (!dragging) return;
        var d = e.clientX - lastX; lastX = e.clientX;
        x = clamp(x - d, -60, max() + 60); v = -d;
      }, { signal: ac.signal });
      var release = function () { dragging = false; };
      el.addEventListener('pointerup', release, { signal: ac.signal });
      el.addEventListener('pointercancel', release, { signal: ac.signal });
      el.addEventListener('wheel', function (e) {
        if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { e.preventDefault(); v += e.deltaX * .06; }
      }, { signal: ac.signal, passive: false });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') v += 14;
        if (e.key === 'ArrowLeft') v -= 14;
      }, { signal: ac.signal });
      var draw = function () {
        track.style.transform = 'translateX(' + (-x) + 'px)';
        bar.style.width = (max() ? clamp(x / max(), 0, 1) * 100 : 0) + '%';
        circles.forEach(function (c, i) {
          c.style.transform = 'translateX(' + (x * .08 * (i % 2 ? -1 : 1)) + 'px)';
        });
      };
      if (REDUCED) { x = max() * .35; draw(); return function () { ac.abort(); }; }
      var stop = rafLoop(el, function (t) {
        if (!dragging) {
          x += v; v *= .92;
          var m = max();
          if (x < 0) x += (0 - x) * .12;
          if (x > m) x += (m - x) * .12;
          if (Math.abs(v) < .05 && x >= 0 && x <= m) x += Math.sin(t * .0004) * .12;
        }
        draw();
      });
      return function () { stop(); ac.abort(); };
    },

    /* 97 — hold to confirm: fill while held, decay on release */
    h97: function (el) {
      var ac = new AbortController();
      var btn = el.querySelector('.h97-btn');
      var fill = el.querySelector('.h97-fill');
      var word = el.querySelector('.h97-btn em');
      var state = el.querySelector('.h97-state');
      var prog = 0, holding = false, done = false, doneAt = 0, pressAt = 0;
      var start = function (e) { pressAt = performance.now(); if (!done) { holding = true; if (e) e.preventDefault(); } };
      var end = function () { holding = false; };
      btn.addEventListener('pointerdown', start, { signal: ac.signal });
      addEventListener('pointerup', end, { signal: ac.signal });
      btn.addEventListener('pointerleave', end, { signal: ac.signal });
      btn.addEventListener('keydown', function (e) {
        if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) start(e);
      }, { signal: ac.signal });
      btn.addEventListener('keyup', function (e) {
        if (e.key === ' ' || e.key === 'Enter') end();
      }, { signal: ac.signal });
      btn.addEventListener('click', function () {
        /* The release that completes the hold also fires click; ignore it. */
        if (done && pressAt > doneAt) {
          done = false; prog = 0; word.textContent = '按住确认 →'; state.textContent = 'HOLD TO CONFIRM'; draw();
        }
      }, { signal: ac.signal });
      var draw = function () {
        fill.style.transform = 'scaleX(' + prog + ')';
        if (!done) state.textContent = holding ? '确认中 ' + Math.round(prog * 100) + '%' : 'HOLD TO CONFIRM';
      };
      if (REDUCED) {
        btn.addEventListener('click', function () {
          done = !done; prog = done ? 1 : 0;
          word.textContent = done ? '已确认 ✓' : '按住确认 →';
          state.textContent = done ? 'CONFIRMED' : 'HOLD TO CONFIRM';
          fill.style.transform = 'scaleX(' + prog + ')';
        }, { signal: ac.signal });
        return function () { ac.abort(); };
      }
      var lastT = 0;
      var stop = rafLoop(el, function (now) {
        var dt = lastT ? Math.min(now - lastT, 100) : 16;
        lastT = now;
        if (!done) {
          prog = clamp(prog + (holding ? dt / 1600 : -dt / 700), 0, 1);
          if (prog >= 1) {
            done = true; holding = false; doneAt = performance.now();
            word.textContent = '已确认 ✓';
            state.textContent = 'CONFIRMED — 点击重置';
          }
          draw();
        }
      });
      return function () { stop(); ac.abort(); };
    },

    /* 98 — aurora ribbons on canvas, pointer bends the field */
    h98: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var canvas = el.querySelector('canvas');
      var ctx = canvas.getContext('2d');
      var bend = 0;
      var draw = function (t) {
        var r = el.getBoundingClientRect();
        var dpr = Math.min(devicePixelRatio || 1, 2);
        var w = Math.max(2, Math.round(r.width)), h = Math.max(2, Math.round(r.height));
        if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
          canvas.width = w * dpr; canvas.height = h * dpr;
        }
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, w, h);
        var stars = 70;
        ctx.fillStyle = 'rgba(245,245,240,.7)';
        for (var s = 0; s < stars; s++) {
          var sx = (s * 137.5) % w, sy = (s * 89.3) % (h * .75);
          ctx.globalAlpha = .25 + ((s * 7) % 10) / 16;
          ctx.fillRect(sx, sy, 2, 2);
        }
        ctx.globalAlpha = 1;
        var ribbons = [
          ['rgba(23,220,150,.68)', .30, 46],
          ['rgba(64,140,240,.58)', .42, 60],
          ['rgba(228,87,46,.46)', .55, 74]
        ];
        ribbons.forEach(function (rb, ri) {
          ctx.beginPath();
          for (var x = -20; x <= w + 20; x += 14) {
            var u = x / w;
            var y = h * rb[1]
              + Math.sin(u * 5.2 + t * .0006 + ri * 1.7) * rb[2] * .55
              + Math.sin(u * 11 + t * .0011 + ri) * rb[2] * .22
              + bend * Math.sin(u * Math.PI) * 70;
            if (x === -20) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.lineTo(w + 20, h); ctx.lineTo(-20, h); ctx.closePath();
          var g = ctx.createLinearGradient(0, h * .15, 0, h);
          g.addColorStop(0, rb[0]); g.addColorStop(1, 'rgba(7,11,20,0)');
          ctx.fillStyle = g; ctx.fill();
        });
      };
      if (REDUCED) { draw(1200); return function () { ac.abort(); }; }
      var stop = rafLoop(el, function (t) {
        var target = p.inside ? (p.y - .5) * 1.6 : Math.sin(t * .0005) * .35;
        bend += (target - bend) * .05;
        draw(t);
      });
      return function () { stop(); ac.abort(); };
    },

    /* 99 — odometer digits roll with spring easing */
    h99: function (el) {
      var ac = new AbortController();
      var reels = [].slice.call(el.querySelectorAll('.h99-reel'));
      var value = 2026, shown = [2, 0, 2, 6], pos = [2, 0, 2, 6];
      var apply = function () {
        reels.forEach(function (reel, i) {
          reel.style.transform = 'translateY(' + (-pos[i] * 84) + 'px)';
        });
      };
      var setValue = function (next) {
        value = clamp(next, 0, 9999);
        var s = String(value).padStart(4, '0');
        shown = s.split('').map(Number);
        if (REDUCED) { pos = shown.slice(); apply(); }
      };
      el.querySelector('[data-step="137"]').addEventListener('click', function () { setValue(value + 137); }, { signal: ac.signal });
      el.querySelector('[data-step="-89"]').addEventListener('click', function () { setValue(value - 89); }, { signal: ac.signal });
      apply();
      if (REDUCED) return function () { ac.abort(); };
      var stop = rafLoop(el, function () {
        pos = pos.map(function (cur, i) {
          var target = shown[i];
          var d = target - cur;
          if (d > 5) d -= 10; if (d < -5) d += 10;
          var next = cur + d * .09;
          return ((next % 10) + 10) % 10;
        });
        apply();
      });
      return function () { stop(); ac.abort(); };
    },

    /* 100 — accordion strips expand on hover/focus/click */
    h100: function (el) {
      var ac = new AbortController();
      var strips = [].slice.call(el.querySelectorAll('.h100-strip'));
      var set = function (i) {
        strips.forEach(function (s, j) {
          s.classList.toggle('on', i === j);
          s.setAttribute('aria-expanded', String(i === j));
        });
      };
      strips.forEach(function (s, i) {
        s.addEventListener('pointerenter', function () { set(i); }, { signal: ac.signal });
        s.addEventListener('focus', function () { set(i); }, { signal: ac.signal });
        s.addEventListener('click', function () { set(i); }, { signal: ac.signal });
      });
      set(2);
      return function () { ac.abort(); };
    },

    /* 101 — before/after wipe, drag or arrow keys */
    h101: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var after = el.querySelector('.h101-after');
      var handle = el.querySelector('.h101-handle');
      var pos = .5, target = .5;
      el.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') target = clamp(target + .08, .04, .96);
        if (e.key === 'ArrowLeft') target = clamp(target - .08, .04, .96);
        el.setAttribute('aria-valuenow', String(Math.round(target * 100)));
      }, { signal: ac.signal });
      var draw = function () {
        after.style.clipPath = 'inset(0 0 0 ' + (pos * 100) + '%)';
        handle.style.left = (pos * 100) + '%';
      };
      draw();
      if (REDUCED) {
        el.addEventListener('pointermove', function () {
          if (p.down) { pos = target = clamp(p.x, .04, .96); draw(); }
        }, { signal: ac.signal });
        return function () { ac.abort(); };
      }
      var stop = rafLoop(el, function (t) {
        if (p.down) target = clamp(p.x, .04, .96);
        else if (!p.inside) target = .5 + Math.sin(t * .0006) * .22;
        pos += (target - pos) * .14;
        draw();
      });
      return function () { stop(); ac.abort(); };
    },

    /* 102 — gooey blobs merge into the CTA on hover */
    h102: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var blobs = [].slice.call(el.querySelectorAll('.h102-blob'));
      var btn = el.querySelector('.h102-btn');
      var spread = 0, pulse = 0;
      btn.addEventListener('click', function () { pulse = 1; }, { signal: ac.signal });
      var homes = blobs.map(function (_, i) {
        var a = (i / blobs.length) * Math.PI * 2;
        return { x: Math.cos(a) * 128, y: Math.sin(a) * 42, s: 34 + (i % 3) * 12 };
      });
      var draw = function (t) {
        blobs.forEach(function (b, i) {
          var home = homes[i];
          var wob = REDUCED ? 0 : Math.sin(t * .002 + i * 1.9) * 7;
          var x = home.x * spread, y = (home.y + wob) * spread;
          var size = home.s * (0.55 + spread * .45) * (1 + pulse * .5);
          b.style.width = size + 'px'; b.style.height = size + 'px';
          b.style.transform = 'translate(calc(-50% + ' + x + 'px), calc(-50% + ' + y + 'px))';
        });
      };
      if (REDUCED) { spread = .8; draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, function (t) {
        var target = p.inside ? 1 : .28;
        spread += (target - spread) * .07;
        pulse *= .92;
        draw(t);
      });
      return function () { stop(); ac.abort(); };
    },

    /* 103 — draggable 3D cube with inertia */
    h103: function (el) {
      var ac = new AbortController();
      var cube = el.querySelector('.h103-cube');
      var rx = -18, ry = 32, vx = 0, vy = .35, dragging = false, lx = 0, ly = 0;
      el.addEventListener('pointerdown', function (e) {
        dragging = true; lx = e.clientX; ly = e.clientY; vx = vy = 0;
        el.setPointerCapture(e.pointerId);
      }, { signal: ac.signal });
      el.addEventListener('pointermove', function (e) {
        if (!dragging) return;
        var dx = e.clientX - lx, dy = e.clientY - ly;
        lx = e.clientX; ly = e.clientY;
        ry += dx * .45; rx = clamp(rx - dy * .45, -80, 80);
        vy = dx * .45; vx = -dy * .45;
      }, { signal: ac.signal });
      var release = function () { dragging = false; };
      el.addEventListener('pointerup', release, { signal: ac.signal });
      el.addEventListener('pointercancel', release, { signal: ac.signal });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') vy += 2.4;
        if (e.key === 'ArrowLeft') vy -= 2.4;
        if (e.key === 'ArrowUp') vx -= 2.4;
        if (e.key === 'ArrowDown') vx += 2.4;
      }, { signal: ac.signal });
      var draw = function () {
        cube.style.transform = 'rotateX(' + rx + 'deg) rotateY(' + ry + 'deg)';
      };
      draw();
      if (REDUCED) {
        var stopKeys = rafLoop(el, function () {
          ry += vy; rx = clamp(rx + vx, -80, 80); vx *= .8; vy *= .8; draw();
        });
        return function () { stopKeys(); ac.abort(); };
      }
      var stop = rafLoop(el, function () {
        if (!dragging) {
          ry += vy; rx = clamp(rx + vx, -80, 80);
          vx *= .95; vy += (.35 - vy) * .012;
        }
        draw();
      });
      return function () { stop(); ac.abort(); };
    }
  };

  /* Chain onto the shared engine so filter/search/dialog re-renders work. */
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

  demos.push(
    {
      id: '94', title: 'Split Stripe Hover', category: 'hover', tag: 'HOVER / SPLIT', source: 'Hover States',
      desc: '全屏图被中央白带劈开：指针横移控制白带宽度，标题住在缝里。',
      effect: '灵感来源：Hover States 收录的建筑站中央白带劈图交互。原创实现：渐变建筑场景（拱门、落日、基线）为底，白色带以弹簧物理随指针位置张开收拢，带内标题与坐标常驻；静置时缓慢呼吸，键盘左右键可调。',
      preview: '<div class="stage h94" data-motion="h94" tabindex="0" role="region" aria-label="中央白带劈图悬停，移动指针或用左右方向键控制白带宽度">' +
        '<div class="h94-scene"><div class="h94-arch"></div><div class="h94-sun"></div></div>' +
        '<span class="h94-corner">AKA.CRISTI</span><span class="h94-corner h94-corner-r">ARCHITECTURE</span>' +
        '<div class="h94-band"><span>PROJECT 94</span><b>石 与 光</b><span>STONE / LIGHT — 2026</span></div>' +
        '<span class="stage-hint">MOVE ↔</span></div>',
      code: '// Band width is a damped spring toward pointer x.\nv += (target - w) * 0.045; v *= 0.82; w += v;'
    },
    {
      id: '95', title: 'Cursor Label Trail', category: 'hover', tag: 'CURSOR / TRAIL', source: 'Awwwards',
      desc: '菱形拖尾 + 语境标签光标：悬停不同目标，标签文案随之切换。',
      effect: '灵感来源：Awwwards 站点常见的语境光标与菱形拖尾。原创实现：五颗菱形逐级滞后追随指针，白色标签丸弹簧跟随并按悬停目标切换文案（查看 / 播放 / 打开）；目标按钮键盘聚焦同样切换，reduced-motion 时恢复系统光标。',
      preview: '<div class="stage h95" data-motion="h95">' +
        '<div class="h95-grid"></div>' +
        '<div class="h95-targets">' +
        '<button type="button" class="h95-target" data-label="VIEW →">WORK</button>' +
        '<button type="button" class="h95-target" data-label="PLAY ▶">FILM</button>' +
        '<button type="button" class="h95-target" data-label="OPEN ↗">STUDIO</button></div>' +
        '<i class="h95-diamond"></i><i class="h95-diamond"></i><i class="h95-diamond"></i><i class="h95-diamond"></i><i class="h95-diamond"></i>' +
        '<span class="h95-label">MOVE</span></div>',
      code: '// Chain of lagged points; label springs behind, text swaps per target.\npt.x += (prev.x - pt.x) * 0.34;'
    },
    {
      id: '96', title: 'Horizontal Work Track', category: 'scroll', tag: 'SCROLL / TRACK', source: 'Awwwards',
      desc: '横向作品轨道：拖拽或横向滚轮 scrub，松手带惯性，内层圆视差。',
      effect: '灵感来源：Awwwards 提名站的横向作品轨道。原创实现：五块作品面板横向排布，拖拽跟手、松手摩擦惯性、边缘橡皮筋回弹，面板内圆以不同系数反向视差，底部进度条同步；键盘左右键可推。',
      preview: '<div class="stage h96" data-motion="h96" tabindex="0" role="region" aria-label="横向作品轨道，拖拽或用左右方向键移动">' +
        '<div class="h96-track">' +
        '<article class="h96-panel h96-p1"><i></i><span>01 / EDITORIAL</span><b>FORM</b></article>' +
        '<article class="h96-panel h96-p2"><i></i><span>02 / MOTION</span><b>FEEL</b></article>' +
        '<article class="h96-panel h96-p3"><i></i><span>03 / SPATIAL</span><b>FLOW</b></article>' +
        '<article class="h96-panel h96-p4"><i></i><span>04 / BRAND</span><b>FOCUS</b></article>' +
        '<article class="h96-panel h96-p5"><i></i><span>05 / ARCHIVE</span><b>FIELD</b></article></div>' +
        '<div class="h96-bar"><i></i></div><span class="stage-hint">DRAG ↔</span></div>',
      code: '// Drag + friction inertia + rubber-band edges; inner circles parallax.\nx += v; v *= 0.92;'
    },
    {
      id: '97', title: 'Hold to Confirm CTA', category: 'hover', tag: 'CTA / HOLD', source: 'CTA Gallery',
      desc: '长按确认按钮：按住填充推进，松手回退，填满才算确认。',
      effect: '灵感来源：CTA Gallery 的 hold-to-confirm 形态。原创实现：按住时红色填充以固定速率推进并显示百分比，松手快速回退防误触，填满切换已确认态、点击重置；空格/回车长按等效，reduced-motion 时改为点击切换。',
      preview: '<div class="stage h97" data-motion="h97">' +
        '<div class="h97-copy"><span>CTA / 97</span><b>重要操作，<br>按住确认。</b></div>' +
        '<button type="button" class="h97-btn" aria-label="按住确认"><span class="h97-fill"></span><em>按住确认 →</em></button>' +
        '<span class="h97-state">HOLD TO CONFIRM</span></div>',
      code: '// Progress fills while held, decays on release; full = confirmed.\nprog = clamp(prog + (holding ? 0.011 : -0.02), 0, 1);'
    },
    {
      id: '98', title: 'Aurora Field', category: 'depth', tag: 'SHADER / AURORA', source: 'Scrolltide Shaders',
      desc: '极光光带场：三层光幕呼吸漂移，指针纵向移动把光幕压弯。',
      effect: '灵感来源：Scrolltide Shaders 的 aurora 类背景。原创实现：Canvas 三层正弦叠加光幕（绿/蓝/橙）带星尘层，指针纵向位置以弹簧弯曲光幕，静置时自动呼吸；标题压在前景。',
      preview: '<div class="stage h98" data-motion="h98"><canvas aria-label="极光光带，移动指针弯曲光幕"></canvas>' +
        '<div class="h98-copy"><span>AURORA / 98</span><b>光在呼吸</b></div>' +
        '<span class="stage-hint">MOVE ↕</span></div>',
      code: '// Layered sine ribbons; pointer y bends the field via a spring.\ny = base + sin(u*5.2 + t) * amp + bend * sin(u*PI) * 70;'
    },
    {
      id: '99', title: 'Odometer Number Roll', category: 'type', tag: 'TYPE / ODOMETER', source: 'Motion in Design',
      desc: '里程表数字：每位数字独立滚轮，增减时逐位滚动归位。',
      effect: '灵感来源：Motion in Design 的数字滚动反馈。原创实现：四位数字各一条 0–9 滚轮，点 +137 / −89 后每位按最短环形路径弹簧滚动（跨 9→0 不倒转长路），适合价格、计数与年份切换。',
      preview: '<div class="stage h99" data-motion="h99">' +
        '<span class="h99-label">COUNT / 99</span>' +
        '<div class="h99-digits">' +
        [0, 1, 2, 3].map(function () {
          return '<div class="h99-digit"><div class="h99-reel">' +
            '0123456789'.split('').map(function (d) { return '<span>' + d + '</span>'; }).join('') +
            '</div></div>';
        }).join('') +
        '</div><div class="h99-btns"><button type="button" data-step="-89">−89</button>' +
        '<button type="button" data-step="137">+137</button></div></div>',
      code: '// Per-digit reel, shortest circular path, spring settle.\nlet d = target - cur; if (d > 5) d -= 10; if (d < -5) d += 10;'
    },
    {
      id: '100', title: 'Accordion Image Strips', category: 'hover', tag: 'HOVER / STRIPS', source: 'Landing Love',
      desc: '手风琴图条：悬停哪条哪条展开，竖排标题转正并露出说明。',
      effect: '灵感来源：Landing Love 收录的手风琴图条画廊。原创实现：五条色块图条 flex 权重动画展开，展开条内圆放大、竖排标题转横排并淡入分类说明；悬停、聚焦、点击均可切换，aria-expanded 同步。',
      preview: '<div class="stage h100" data-motion="h100">' +
        '<button type="button" class="h100-strip h100-s1" aria-expanded="false"><i></i><b>EDITORIAL</b><span>01 / 杂志版式</span></button>' +
        '<button type="button" class="h100-strip h100-s2" aria-expanded="false"><i></i><b>MOTION</b><span>02 / 动态系统</span></button>' +
        '<button type="button" class="h100-strip h100-s3" aria-expanded="true"><i></i><b>SPATIAL</b><span>03 / 空间界面</span></button>' +
        '<button type="button" class="h100-strip h100-s4" aria-expanded="false"><i></i><b>BRAND</b><span>04 / 品牌识别</span></button>' +
        '<button type="button" class="h100-strip h100-s5" aria-expanded="false"><i></i><b>ARCHIVE</b><span>05 / 研究档案</span></button></div>',
      code: '// flex-grow transition expands the active strip; label rotates upright.\n.strip { flex: 1 1 0; transition: flex-grow .65s cubic-bezier(.22,1,.36,1); }'
    },
    {
      id: '101', title: 'Before After Wipe', category: 'hover', tag: 'COMPARE / WIPE', source: 'Hover States',
      desc: '修图前后对比：拖动手柄擦开灰阶层，露出彩色成品。',
      effect: '灵感来源：Hover States 的前后对比揭示交互。原创实现：同一场景灰阶/彩色双层叠合，彩色层 clip-path 随手柄位置擦开，手柄弹簧跟随拖拽，静置时自动巡游；键盘左右键可调，带 slider 语义。',
      preview: '<div class="stage h101" data-motion="h101" tabindex="0" role="slider" aria-label="修图前后对比" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50">' +
        '<div class="h101-layer h101-before"></div><div class="h101-layer h101-after"></div>' +
        '<span class="h101-tag h101-tag-l">BEFORE</span><span class="h101-tag h101-tag-r">AFTER</span>' +
        '<div class="h101-handle"><span class="h101-knob">↔</span></div></div>',
      code: '// clip-path wipe driven by a spring-smoothed handle position.\nafter.style.clipPath = `inset(0 0 0 ${pos * 100}%)`;'
    },
    {
      id: '102', title: 'Gooey Blob CTA', category: 'hover', tag: 'CTA / GOOEY', source: 'CTA Gallery',
      desc: '粘液团 CTA：悬停时小球从按钮里冒出、拉丝、融合。',
      effect: '灵感来源：CTA Gallery 的液态按钮形态。原创实现：SVG goo 滤镜（高斯模糊 + alpha 对比）让六颗小球与按钮本体粘连拉丝，悬停时弹簧散开冒泡、离开缩回，点击脉冲膨胀。',
      preview: '<div class="stage h102" data-motion="h102">' +
        '<div class="h102-copy"><span>CTA / 102</span><b>它会冒泡。</b></div>' +
        '<svg class="h102-filter" aria-hidden="true"><filter id="h102goo">' +
        '<feGaussianBlur in="SourceGraphic" stdDeviation="9" result="blur"/>' +
        '<feColorMatrix in="blur" mode="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 22 -10"/>' +
        '</filter></svg>' +
        '<div class="h102-wrap"><div class="h102-goo"><span class="h102-pill"></span>' +
        '<i class="h102-blob"></i><i class="h102-blob"></i><i class="h102-blob"></i>' +
        '<i class="h102-blob"></i><i class="h102-blob"></i><i class="h102-blob"></i></div>' +
        '<button type="button" class="h102-btn">开始合作 →</button></div></div>',
      code: '// SVG goo: blur + alpha contrast makes blobs merge and stretch.\nfilter: url(#h102goo); /* feGaussianBlur + feColorMatrix */'
    },
    {
      id: '103', title: 'Draggable 3D Cube', category: 'depth', tag: '3D / DRAG', source: 'Scrolltide Components',
      desc: '可拖拽 3D 立方体：六面各表一词，甩动带惯性并缓慢自转。',
      effect: '灵感来源：Scrolltide Components 的 3D 组件形态。原创实现：CSS preserve-3d 六面立方体（FORM/FEEL/FLOW/FOCUS/FIELD/FRAME），拖拽跟手旋转、松手惯性衰减回巡航自转，地面投影锚定空间；方向键可甩。',
      preview: '<div class="stage h103" data-motion="h103" tabindex="0" role="region" aria-label="可拖拽 3D 立方体，拖拽或用方向键旋转">' +
        '<div class="h103-shadow"></div><div class="h103-scene"><div class="h103-cube">' +
        '<div class="h103-face h103-f1"><b>FORM</b><span>01</span></div>' +
        '<div class="h103-face h103-f2"><b>FEEL</b><span>02</span></div>' +
        '<div class="h103-face h103-f3"><b>FLOW</b><span>03</span></div>' +
        '<div class="h103-face h103-f4"><b>FOCUS</b><span>04</span></div>' +
        '<div class="h103-face h103-f5"><b>FIELD</b><span>05</span></div>' +
        '<div class="h103-face h103-f6"><b>FRAME</b><span>06</span></div>' +
        '</div></div><span class="stage-hint">DRAG TO SPIN</span></div>',
      code: '// preserve-3d cube; drag velocity decays back to cruise spin.\nvy += (0.35 - vy) * 0.012; ry += vy;'
    }
  );

  updateCounts();
  renderDemos();
})();
