/* AKA.CRISTI Motion Archive — harvest batch 2026-12-19 (demos 104–113).
   Inspiration references (effect & structure only, original code):
   Hover States, CTA Gallery, Scrolltide Shaders, Motion in Design,
   Landing Love. No paid prompts/source copied. */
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
    var p = { x: .5, y: .5, px: 0, py: 0, vx: 0, inside: false, down: false };
    var set = function (e) {
      var r = el.getBoundingClientRect();
      var nx = e.clientX - r.left, ny = e.clientY - r.top;
      p.vx = nx - p.px; p.px = nx; p.py = ny;
      p.x = clamp(nx / r.width, 0, 1); p.y = clamp(ny / r.height, 0, 1);
    };
    el.addEventListener('pointermove', set, { signal: ac.signal });
    el.addEventListener('pointerenter', function (e) { p.inside = true; set(e); }, { signal: ac.signal });
    el.addEventListener('pointerleave', function () { p.inside = false; p.down = false; }, { signal: ac.signal });
    el.addEventListener('pointerdown', function (e) { p.down = true; p.inside = true; set(e); }, { signal: ac.signal });
    addEventListener('pointerup', function () { p.down = false; }, { signal: ac.signal });
    return p;
  }

  var inits = {
    /* 104 — mechanical dial: drag to tick through projects, snaps with spring */
    h104: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var dial = el.querySelector('.h104-dial'), name = el.querySelector('.h104-name'),
          idx = el.querySelector('.h104-idx');
      var projects = ['石与光', '霓虹雨夜', '巴黎清晨', '极光档案', '风的排版', '深海电台'];
      var step = 360 / projects.length, angle = 0, vel = 0, dragging = false, lastA = 0, cur = -1;
      var centerAngle = function () {
        var r = dial.getBoundingClientRect();
        return Math.atan2(p.py - (r.top - el.getBoundingClientRect().top + r.height / 2),
                          p.px - (r.left - el.getBoundingClientRect().left + r.width / 2)) * 180 / Math.PI;
      };
      el.addEventListener('pointerdown', function () { dragging = true; lastA = centerAngle(); }, { signal: ac.signal });
      addEventListener('pointerup', function () { dragging = false; }, { signal: ac.signal });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') vel += 4;
        if (e.key === 'ArrowLeft') vel -= 4;
      }, { signal: ac.signal });
      var draw = function () {
        dial.style.transform = 'rotate(' + angle + 'deg)';
        var i = ((Math.round(-angle / step) % projects.length) + projects.length) % projects.length;
        if (i !== cur) { cur = i; name.textContent = projects[i]; idx.textContent = '0' + (i + 1) + ' / 0' + projects.length; }
      };
      if (REDUCED) { draw(); return function () { ac.abort(); }; }
      var stop = rafLoop(el, function () {
        if (dragging) {
          var a = centerAngle(), d = a - lastA;
          if (d > 180) d -= 360; if (d < -180) d += 360;
          angle += d; vel = d; lastA = a;
        } else {
          angle += vel; vel *= .94;
          if (Math.abs(vel) < 1.2) {
            var snap = Math.round(angle / step) * step;
            angle += (snap - angle) * .14;
          }
        }
        draw();
      });
      return function () { stop(); ac.abort(); };
    },

    /* 105 — cairn: stacked stones sway as one spring column, click restacks */
    h105: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var stones = [].slice.call(el.querySelectorAll('.h105-stone'));
      var lean = 0, vel = 0, seed = 0;
      var widths = [.72, .58, .64, .44, .34];
      var layout = function () {
        stones.forEach(function (s, i) {
          var w = widths[(i + seed) % widths.length];
          s.style.width = (w * 100) + '%';
          s.style.marginLeft = ((1 - w) / 2 * 100 + Math.sin(seed * 2 + i * 1.7) * 3) + '%';
        });
      };
      layout();
      el.addEventListener('click', function () { seed++; layout(); vel += 2.4; }, { signal: ac.signal });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { seed++; layout(); }
      }, { signal: ac.signal });
      if (REDUCED) return function () { ac.abort(); };
      var stop = rafLoop(el, function (t) {
        var target = p.inside ? (p.x - .5) * 10 : Math.sin(t * .0006) * 2.2;
        vel += (target - lean) * .03; vel *= .9; lean += vel;
        stones.forEach(function (s, i) {
          var k = (i + 1) / stones.length;
          s.style.transform = 'translateX(' + (lean * k * k * 6) + 'px) rotate(' + (lean * k * .55) + 'deg)';
        });
      });
      return function () { stop(); ac.abort(); };
    },

    /* 106 — node web: hover a node, its connections light up */
    h106: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var label = el.querySelector('.h106-label');
      var names = ['摄影', '品牌', '动效', '代码', '电商', 'AI', '排版', '视频'];
      var nodes = names.map(function (n, i) {
        var a = i / names.length * Math.PI * 2;
        return { n: n, x: .5 + Math.cos(a) * .34, y: .5 + Math.sin(a) * .34, ph: i * 1.3 };
      });
      nodes.push({ n: 'AKA.CRISTI', x: .5, y: .5, ph: 0 });
      var edges = [];
      for (var i = 0; i < 8; i++) { edges.push([i, 8]); edges.push([i, (i + 1) % 8]); edges.push([i, (i + 3) % 8]); }
      var draw = function (t) {
        var r = el.getBoundingClientRect(), W = r.width, H = r.height;
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        var pos = nodes.map(function (nd) {
          return { x: (nd.x + Math.sin(t * .0004 + nd.ph) * .012) * W,
                   y: (nd.y + Math.cos(t * .0005 + nd.ph) * .012) * H };
        });
        var hot = -1, best = 1e9;
        if (p.inside) pos.forEach(function (q, i) {
          var d = (q.x - p.px) * (q.x - p.px) + (q.y - p.py) * (q.y - p.py);
          if (d < best) { best = d; hot = i; }
        });
        ctx.clearRect(0, 0, W, H);
        edges.forEach(function (e) {
          var on = hot >= 0 && (e[0] === hot || e[1] === hot);
          ctx.strokeStyle = on ? 'rgba(228,87,46,.95)' : 'rgba(245,245,240,.22)';
          ctx.lineWidth = on ? 2.4 : 1.2;
          ctx.beginPath(); ctx.moveTo(pos[e[0]].x, pos[e[0]].y); ctx.lineTo(pos[e[1]].x, pos[e[1]].y); ctx.stroke();
        });
        pos.forEach(function (q, i) {
          var on = i === hot;
          ctx.fillStyle = on ? '#e4572e' : '#f5f5f0';
          ctx.beginPath(); ctx.arc(q.x, q.y, on ? 9 : (i === 8 ? 7 : 5), 0, 7); ctx.fill();
          ctx.fillStyle = on ? '#ffffff' : 'rgba(245,245,240,.75)';
          ctx.font = '700 16px Manrope, sans-serif'; ctx.textAlign = 'center';
          ctx.fillText(nodes[i].n, q.x, q.y - 16);
        });
        label.textContent = hot >= 0 ? nodes[hot].n + ' — 已连接' : '移动指针探索关系网';
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 107 — wind type: letters lean with pointer wind, idle breeze */
    h107: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var letters = [].slice.call(el.querySelectorAll('.h107-letter'));
      var wind = 0;
      if (REDUCED) return function () { ac.abort(); };
      var stop = rafLoop(el, function (t) {
        var target = p.inside ? clamp(p.vx * 1.4, -26, 26) : Math.sin(t * .0008) * 7;
        p.vx *= .82;
        wind += (target - wind) * .06;
        letters.forEach(function (L, i) {
          var sway = Math.sin(t * .002 + i * .55) * (2 + Math.abs(wind) * .22);
          L.style.transform = 'rotate(' + (wind * .5 + sway) + 'deg) skewX(' + (-wind * .55) + 'deg) translateY(' + Math.abs(Math.sin(t * .002 + i * .55)) * -4 + 'px)';
        });
      });
      return function () { stop(); ac.abort(); };
    },

    /* 108 — contact sheet ripple: wave spreads from pointer across grid */
    h108: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cells = [].slice.call(el.querySelectorAll('.h108-cell'));
      if (REDUCED) return function () { ac.abort(); };
      var stop = rafLoop(el, function (t) {
        var r = el.getBoundingClientRect();
        var cx = p.inside ? p.x : .5 + Math.cos(t * .0005) * .3;
        var cy = p.inside ? p.y : .5 + Math.sin(t * .0007) * .3;
        cells.forEach(function (c, i) {
          var gx = (i % 6) / 5, gy = Math.floor(i / 6) / 3;
          var d = Math.hypot(gx - cx, (gy - cy) * (r.height / r.width));
          var wave = Math.max(0, 1 - d * 2.6);
          var s = 1 + wave * .34;
          c.style.transform = 'scale(' + s + ')';
          c.style.filter = 'saturate(' + (.35 + wave * 1.5) + ') brightness(' + (.8 + wave * .45) + ')';
          c.style.zIndex = wave > .4 ? 2 : 1;
        });
      });
      return function () { stop(); ac.abort(); };
    },

    /* 109 — page scales back to reveal the layer behind */
    h109: function (el) {
      var ac = new AbortController();
      var page = el.querySelector('.h109-page'), btn = el.querySelector('.h109-toggle');
      var open = false;
      var set = function (v) {
        open = v;
        el.classList.toggle('open', open);
        btn.setAttribute('aria-expanded', String(open));
        btn.textContent = open ? '收起 ✕' : '菜单 ☰';
      };
      btn.addEventListener('click', function () { set(!open); }, { signal: ac.signal });
      el.querySelectorAll('.h109-link').forEach(function (a) {
        a.addEventListener('click', function () { set(false); }, { signal: ac.signal });
      });
      return function () { ac.abort(); };
    },

    /* 110 — pixel mosaic resolves near pointer, auto-sweeps when idle */
    h110: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
      var scene = function (x, y, W, H) {
        var sun = Math.hypot(x - W * .72, y - H * .3);
        if (sun < H * .17) return '#e4572e';
        var ridge = H * (.62 + Math.sin(x / W * 9) * .06);
        if (y > ridge) return y > H * .82 ? '#0d3d24' : '#177245';
        var t = y / H;
        return t < .45 ? '#274156' : '#31536e';
      };
      var draw = function (t) {
        var r = el.getBoundingClientRect(), W = Math.round(r.width), H = Math.round(r.height);
        if (cv.width !== W) { cv.width = W; cv.height = H; }
        var fx = p.inside ? p.px : (Math.sin(t * .00045) * .5 + .5) * W;
        var fy = p.inside ? p.py : H * .5;
        for (var y = 0; y < H; y += 8) for (var x = 0; x < W; x += 8) {
          var d = Math.hypot(x - fx, y - fy);
          var block = d < 90 ? 8 : d < 190 ? 24 : 48;
          if (x % block || y % block) continue;
          ctx.fillStyle = scene(x + block / 2, y + block / 2, W, H);
          ctx.fillRect(x, y, block, block);
        }
      };
      if (REDUCED) { draw(0); return function () { ac.abort(); }; }
      var stop = rafLoop(el, draw);
      return function () { stop(); ac.abort(); };
    },

    /* 111 — split-flap board flips through words */
    h111: function (el) {
      var ac = new AbortController();
      var cells = [].slice.call(el.querySelectorAll('.h111-cell'));
      var words = ['MOTION ', 'DESIGN ', 'AKA.CRI', 'FASHION', 'STUDIO '];
      var pool = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ.';
      var wi = 0, timers = [];
      var flipTo = function (word) {
        cells.forEach(function (c, i) {
          var target = word[i] || ' ', flips = 6 + i * 3, n = 0;
          var tick = function () {
            n++;
            c.textContent = n >= flips ? target : pool[Math.floor(Math.random() * pool.length)];
            c.classList.remove('flip'); void c.offsetWidth; c.classList.add('flip');
            if (n < flips) timers.push(setTimeout(tick, 55));
          };
          timers.push(setTimeout(tick, i * 70));
        });
      };
      var next = function () { wi = (wi + 1) % words.length; flipTo(words[wi]); };
      el.addEventListener('click', next, { signal: ac.signal });
      el.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') next(); }, { signal: ac.signal });
      if (!REDUCED) timers.push(setTimeout(function auto() { next(); timers.push(setTimeout(auto, 3400)); }, 3400));
      return function () { timers.forEach(clearTimeout); ac.abort(); };
    },

    /* 112 — elastic bottom sheet with rubber-band snap points */
    h112: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var sheet = el.querySelector('.h112-sheet');
      var snaps = [.18, .52, .86], pos = .52, vel = 0, target = .52, dragging = false, startY = 0, startPos = 0;
      sheet.addEventListener('pointerdown', function (e) {
        dragging = true; startY = e.clientY; startPos = pos; sheet.setPointerCapture(e.pointerId);
      }, { signal: ac.signal });
      sheet.addEventListener('pointermove', function (e) {
        if (!dragging) return;
        var h = el.getBoundingClientRect().height;
        var raw = startPos - (e.clientY - startY) / h;
        pos = raw < snaps[0] ? snaps[0] + (raw - snaps[0]) * .32
            : raw > snaps[2] ? snaps[2] + (raw - snaps[2]) * .32 : raw;
      }, { signal: ac.signal });
      var release = function () {
        if (!dragging) return; dragging = false;
        target = snaps.reduce(function (a, b) { return Math.abs(b - pos) < Math.abs(a - pos) ? b : a; });
      };
      sheet.addEventListener('pointerup', release, { signal: ac.signal });
      sheet.addEventListener('pointercancel', release, { signal: ac.signal });
      sheet.addEventListener('keydown', function (e) {
        var i = snaps.indexOf(target);
        if (e.key === 'ArrowUp') target = snaps[Math.min(2, i + 1)];
        if (e.key === 'ArrowDown') target = snaps[Math.max(0, i - 1)];
      }, { signal: ac.signal });
      var draw = function () { sheet.style.height = (pos * 100) + '%'; };
      if (REDUCED) { draw(); return function () { ac.abort(); }; }
      var stop = rafLoop(el, function () {
        if (!dragging) { vel += (target - pos) * .09; vel *= .74; pos += vel; }
        draw();
      });
      return function () { stop(); ac.abort(); };
    },

    /* 113 — border beam travels around the CTA, hover speeds it up */
    h113: function (el) {
      var ac = new AbortController(), p = pointer(el, ac);
      var btn = el.querySelector('.h113-btn'), state = el.querySelector('.h113-state');
      var angle = 0, speed = .7;
      btn.addEventListener('click', function () {
        state.textContent = '已点击 — 光束加速一圈';
        speed = 7;
      }, { signal: ac.signal });
      if (REDUCED) { btn.style.setProperty('--beam', '40deg'); return function () { ac.abort(); }; }
      var stop = rafLoop(el, function () {
        var target = p.inside ? 3.2 : .7;
        speed += (target - speed) * .05;
        angle = (angle + speed) % 360;
        btn.style.setProperty('--beam', angle + 'deg');
      });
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

  var tickMarks = '';
  for (var ti = 0; ti < 36; ti++) tickMarks += '<i style="transform:rotate(' + ti * 10 + 'deg)"></i>';
  var sheetCells = '';
  for (var ci = 0; ci < 24; ci++) sheetCells += '<span class="h108-cell h108-c' + (ci % 6) + '"></span>';

  demos.push(
    {
      id: '104', title: 'Dial Tick Selector', category: 'hover', tag: 'DIAL / TICK', source: 'Hover States',
      desc: '机械拨盘：拖动旋转，刻度逐格咔哒归位，项目名随之切换。',
      effect: '灵感来源：Hover States 收录的拨盘式项目导航（anygivenmoment）。原创实现：36 刻度圆盘拖拽跟手旋转，松手惯性衰减后弹簧吸附到最近项目格，名称与序号同步；方向键可拨。',
      preview: '<div class="stage h104" data-motion="h104" tabindex="0" role="region" aria-label="机械拨盘选择器，拖动或用方向键拨动">' +
        '<div class="h104-copy"><span>DIAL / 104</span><b class="h104-name">石与光</b><span class="h104-idx">01 / 06</span></div>' +
        '<div class="h104-dialwrap"><div class="h104-dial">' + tickMarks + '<em></em></div><span class="h104-pointer"></span></div>' +
        '<span class="stage-hint">DRAG THE DIAL</span></div>',
      code: '// Drag rotates; release decays then spring-snaps to nearest tick.\nif (Math.abs(vel) < 1.2) angle += (snap - angle) * 0.14;'
    },
    {
      id: '105', title: 'Cairn Stone Stack', category: 'depth', tag: 'STACK / BALANCE', source: 'Hover States',
      desc: '叠石塔：五块石头成柱，指针靠近整柱摇晃，点击重新叠。',
      effect: '灵感来源：Hover States 收录的叠石（cairn）版式作品集。原创实现：五块不规则圆角石按种子宽度错位叠放，整柱以弹簧物理随指针倾斜、越靠顶晃得越多；点击换一种叠法。',
      preview: '<div class="stage h105" data-motion="h105" tabindex="0" role="button" aria-label="叠石塔，点击重新叠石">' +
        '<div class="h105-copy"><span>CAIRN / 105</span><b>平衡是动态的</b></div>' +
        '<div class="h105-stack"><i class="h105-stone h105-s5"></i><i class="h105-stone h105-s4"></i>' +
        '<i class="h105-stone h105-s3"></i><i class="h105-stone h105-s2"></i><i class="h105-stone h105-s1"></i></div>' +
        '<div class="h105-ground"></div><span class="stage-hint">CLICK TO RESTACK</span></div>',
      code: '// Whole column leans on one spring; top stones sway most.\ns.style.transform = `translateX(${lean*k*k*6}px) rotate(${lean*k*.55}deg)`;'
    },
    {
      id: '106', title: 'Node Web Hover', category: 'hover', tag: 'GRAPH / HOVER', source: 'Hover States',
      desc: '关系网：悬停任一节点，它的连线全部点亮，隐藏关系浮现。',
      effect: '灵感来源：Hover States 收录的节点关系网作品集。原创实现：Canvas 九节点（八个能力 + 中心品牌）漂浮呼吸，指针最近节点高亮、其全部连线变橙加粗，标签同步报出连接状态。',
      preview: '<div class="stage h106" data-motion="h106"><canvas aria-label="能力关系网，移动指针点亮节点连线"></canvas>' +
        '<span class="h106-label">移动指针探索关系网</span></div>',
      code: '// Nearest node to pointer lights all of its edges.\nvar on = e[0] === hot || e[1] === hot;'
    },
    {
      id: '107', title: 'Wind Type Field', category: 'type', tag: 'TYPE / WIND', source: 'Hover States',
      desc: '风的排版：指针划过带起阵风，字母被吹斜、摇摆、回正。',
      effect: '灵感来源：Hover States 收录的实时风速活字排版。原创实现：指针横向速度转成风力，每字母按相位错开摇摆 + skew 倾斜，静置时微风呼吸；适合首屏大标题加生命感。',
      preview: '<div class="stage h107" data-motion="h107"><span class="h107-tag">WIND / 107</span>' +
        '<div class="h107-word" aria-label="风起">' +
        '风起时'.split('').map(function (c) { return '<span class="h107-letter">' + c + '</span>'; }).join('') +
        '</div><p>划过这里，带起一阵风</p></div>',
      code: '// Pointer velocity becomes wind; letters skew + sway per phase.\nwind += (clamp(p.vx*1.4,-26,26) - wind) * 0.06;'
    },
    {
      id: '108', title: 'Contact Sheet Ripple', category: 'hover', tag: 'GRID / RIPPLE', source: 'Hover States',
      desc: '接触印相涟漪：指针所到之处，照片格放大、变鲜活，波纹扩散。',
      effect: '灵感来源：Hover States 收录的 contact sheet 式作品集行悬停涟漪。原创实现：6×4 色块网格按到指针的距离衰减放大与增饱和，静置时波源自动巡游；适合摄影作品墙。',
      preview: '<div class="stage h108" data-motion="h108"><div class="h108-grid">' + sheetCells + '</div>' +
        '<span class="h108-tag">CONTACT SHEET / 108</span></div>',
      code: '// Wave = distance falloff from pointer across the grid.\nvar wave = Math.max(0, 1 - d * 2.6); scale = 1 + wave * .34;'
    },
    {
      id: '109', title: 'Page Scale Reveal', category: 'depth', tag: 'PAGE / REVEAL', source: 'Hover States',
      desc: '页面缩退：点菜单，整页缩小圆角后退，露出背后的导航层。',
      effect: '灵感来源：Hover States 收录的整页缩放露出背后层的商店站。原创实现：前景页以弹性曲线 scale 到 0.82 并圆角、投影加深，背后导航层同时淡入上浮；点任一链接收回。',
      preview: '<div class="stage h109" data-motion="h109">' +
        '<nav class="h109-back" aria-label="背后导航"><span>AKA.CRISTI</span>' +
        '<button type="button" class="h109-link">作品</button><button type="button" class="h109-link">服务</button>' +
        '<button type="button" class="h109-link">关于</button></nav>' +
        '<div class="h109-page"><span>PAGE / 109</span><b>整页后退一步</b><p>菜单藏在页面背后</p>' +
        '<button type="button" class="h109-toggle" aria-expanded="false">菜单 ☰</button></div></div>',
      code: '// Front page scales back with an elastic curve, revealing nav.\n.open .page { transform: scale(.82) translateX(16%); border-radius: 26px; }'
    },
    {
      id: '110', title: 'Pixel Mosaic Resolve', category: 'depth', tag: 'SHADER / MOSAIC', source: 'Scrolltide Shaders',
      desc: '像素马赛克：画面远处粗块、指针附近逐级解析成清晰风景。',
      effect: '灵感来源：Scrolltide Shaders 的像素化类背景。原创实现：Canvas 程序化风景（落日、山脊、草地）按到指针距离分三档块大小绘制，近处 8px 清晰、远处 48px 粗块；静置时解析点自动扫过。',
      preview: '<div class="stage h110" data-motion="h110"><canvas aria-label="像素马赛克风景，移动指针解析画面"></canvas>' +
        '<span class="h110-tag">MOSAIC / 110</span><span class="stage-hint">MOVE TO RESOLVE</span></div>',
      code: '// Block size grows with distance from the pointer.\nvar block = d < 90 ? 8 : d < 190 ? 24 : 48;'
    },
    {
      id: '111', title: 'Split-Flap Board', category: 'type', tag: 'TYPE / FLAP', source: 'Motion in Design',
      desc: '机场翻牌屏：每格字符哗啦啦翻动，逐格停在目标词上。',
      effect: '灵感来源：Motion in Design 的机械翻牌反馈。原创实现：七格字符各翻随机字母、翻数逐格递增后停在目标词，带翻牌倾斜动画；自动轮换，点击立即下一词。',
      preview: '<div class="stage h111" data-motion="h111" tabindex="0" role="button" aria-label="翻牌屏，点击翻到下一个词">' +
        '<span class="h111-tag">DEPARTURES / 111</span><div class="h111-board">' +
        'MOTION '.split('').map(function (c) { return '<span class="h111-cell">' + c + '</span>'; }).join('') +
        '</div><p>点击翻牌</p></div>',
      code: '// Each cell flips random glyphs, more flips per column, then lands.\nvar flips = 6 + i * 3;'
    },
    {
      id: '112', title: 'Elastic Bottom Sheet', category: 'scroll', tag: 'SHEET / DRAG', source: 'Landing Love',
      desc: '弹性底部抽屉：拖拽跟手、越界橡皮筋、松手吸附三档高度。',
      effect: '灵感来源：Landing Love 收录的移动端底部抽屉形态。原创实现：抽屉拖拽跟手，超出上下限按 0.32 阻尼拉伸，松手弹簧吸附到最近档位；把手键盘上下键可调档。',
      preview: '<div class="stage h112" data-motion="h112"><div class="h112-map"><span>SHEET / 112</span><b>拖我上去</b></div>' +
        '<div class="h112-sheet" tabindex="0" role="slider" aria-label="底部抽屉，拖拽或用上下方向键调高度">' +
        '<i class="h112-grab"></i><b>AKA.CRISTI 工作室</b><p>时装摄影 · 品牌设计 · 动效网站</p>' +
        '<p class="h112-row"><span>评分</span><strong>4.9</strong></p>' +
        '<p class="h112-row"><span>档期</span><strong>开放预约</strong></p></div></div>',
      code: '// Rubber-band beyond limits, spring-snap to nearest detent.\npos = raw > max ? max + (raw - max) * .32 : raw;'
    },
    {
      id: '113', title: 'Border Beam CTA', category: 'hover', tag: 'CTA / BEAM', source: 'CTA Gallery',
      desc: '光束描边 CTA：一束光沿按钮边框巡游，悬停加速、点击爆发。',
      effect: '灵感来源：CTA Gallery 的描边光效按钮形态。原创实现：conic-gradient 光束角由 JS 驱动沿圆角边框巡游，悬停加速并泛光，点击瞬间冲刺一圈；适合暗色首屏主 CTA。',
      preview: '<div class="stage h113" data-motion="h113"><div class="h113-copy"><span>CTA / 113</span><b>让按钮发光。</b></div>' +
        '<button type="button" class="h113-btn"><em>开始合作 →</em></button>' +
        '<span class="h113-state">悬停加速光束</span></div>',
      code: '// Conic beam angle driven per-frame; hover raises angular speed.\nbtn.style.setProperty("--beam", angle + "deg");'
    }
  );

  updateCounts();
  renderDemos();
})();
