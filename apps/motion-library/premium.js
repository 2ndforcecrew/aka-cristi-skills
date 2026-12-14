/* AKA.CRISTI — premium motion prototypes 11–14 (upgraded) + Scrolltide-inspired
   originals 16–21 + the interaction engine for every demo on the page.
   All implementations are original; Scrolltide / CTA Gallery are inspiration
   references only — no third-party code is copied. */

demos.push(
{
  id: '11', title: 'Ribbon Text Drift', category: 'scroll', tag: 'SVG / SCROLL / VELOCITY',
  desc: '双层字带沿曲线漂移：指针改变波幅，滚动速度注入相位与动态模糊。',
  effect: '升级版：描边字带（背景层）与渐变实心字带（前景）交叉漂移，Bézier 路径控制点随指针纵向位置弹簧变形，页面滚动速度转化为字带相位推进与 motion blur。原创实现。',
  preview: `<div class="stage ribbon-stage" data-motion="ribbon">
    <svg class="ribbon-svg ribbon-back" viewBox="0 0 920 300" aria-hidden="true"><defs><path class="ribbon-path" d="M-40 150 C160 40 300 260 460 150 S760 40 960 150"/></defs><text><textPath class="ribbon-text">MOTION IS A LANGUAGE — MOTION IS A LANGUAGE — </textPath></text></svg>
    <svg class="ribbon-svg ribbon-front" viewBox="0 0 920 300" role="img" aria-label="沿曲线漂移的字带"><defs><linearGradient class="ribbon-grad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#177245"/><stop offset=".55" stop-color="#0a0a0a"/><stop offset="1" stop-color="#e4572e"/></linearGradient><path class="ribbon-path" d="M-40 150 C160 260 300 40 460 150 S760 260 960 150"/></defs><text><textPath class="ribbon-text">AKA.CRISTI — MOTION IS A LANGUAGE — AKA.CRISTI — </textPath></text></svg>
    <span class="stage-hint">SCROLL / MOVE POINTER</span>
  </div>`,
  code: '// Morph Bézier control points with a spring; scroll velocity\n// feeds phase + blur. textPath startOffset wraps modulo length.'
},
{
  id: '12', title: 'Magnetic Typography', category: 'hover', tag: 'POINTER / SPRING',
  desc: '逐字磁吸排版：每个字母是独立弹簧体，被指针吸引、带过冲回位。',
  effect: '升级版：点阵网格背景随指针漂移，幽灵描边层反向视差，前景字母逐字以阻尼弹簧追随吸引向量，靠近时放大变色；离开后过冲回位。触屏点按同样吸引。原创实现。',
  preview: `<div class="stage magnetic-stage" data-motion="magnetic">
    <div class="magnetic-ghost" aria-hidden="true">MOVE<br>THE TYPE.</div>
    <div class="magnetic-title" aria-label="MOVE THE TYPE.">MOVE<br>THE TYPE.</div>
    <span class="stage-hint">MOVE YOUR POINTER</span>
  </div>`,
  code: '// Per-letter spring: attraction force + return spring + damping.\nvx += (dx * pull - x * 0.06); vx *= 0.82; x += vx;'
},
{
  id: '13', title: 'Liquid Image Reveal', category: 'hover', tag: 'MASK / DISTORTION',
  desc: '液态透镜揭示：弹簧滞后的椭圆遮罩扫过风景层，边缘带位移扭曲。',
  effect: '升级版：灰阶风景 + 描边字（背景层）与彩色风景 + 实心字（前景层）叠合，前景只在跟随指针的液态椭圆内显形；遮罩带弹簧滞后、速度拉伸与呼吸 wobble，SVG displacement 制造流体边缘。无外部图片，纯渐变场景。原创实现。',
  preview: `<div class="stage liquid-stage" data-motion="liquid">
    <div class="liquid-scene liquid-back"><div class="liquid-sun"></div><div class="liquid-mtn"></div><b>FORM<br>FOLLOWS<br>FEELING.</b></div>
    <div class="liquid-scene liquid-front"><div class="liquid-sun"></div><div class="liquid-mtn"></div><b>FORM<br>FOLLOWS<br>FEELING.</b></div>
    <svg class="liquid-filter" aria-hidden="true"><filter><feTurbulence type="fractalNoise" baseFrequency=".018 .035" numOctaves="2" seed="8" result="noise"/><feDisplacementMap in="SourceGraphic" in2="noise" scale="14" xChannelSelector="R" yChannelSelector="G"/></filter></svg>
    <span class="stage-hint">REVEAL / MOVE</span>
  </div>`,
  code: '// Spring-lagged ellipse clip-path + SVG feDisplacementMap.\nclip-path: ellipse(rx ry at x y); // rx stretches with velocity'
},
{
  id: '14', title: 'Scroll Velocity Field', category: 'scroll', tag: 'SCROLL / FIELD',
  desc: '速度场排版：滚动或纵向拖拽扰动多层文字，错位、倾斜、模糊后弹簧回弹。',
  effect: '升级版：四层文字以不同系数响应同一速度值（位移方向交替、skew、blur、热度变色），速度带摩擦衰减；除页面滚动外，卡内纵向拖拽也能注入速度，触屏可用。原创实现。',
  preview: `<div class="stage velocity-stage" data-motion="velocity">
    <div class="velocity-rows"><span>VELOCITY</span><span class="v-outline">VELOCITY</span><span>VELOCITY</span><span class="v-faint">VELOCITY</span></div>
    <div class="velocity-readout"><span>FIELD</span><b>0 px/s</b></div>
    <span class="stage-hint">SCROLL / DRAG ↕</span>
  </div>`,
  code: '// One velocity value, per-layer coefficients, friction decay.\nvel *= 0.92; row.style.transform = translateX(vel * k) skewX(vel * 0.04)'
},
{
  id: '16', title: 'Coverflow Carousel', category: 'carousel', tag: 'CAROUSEL / 3D', source: 'Scrolltide Components',
  desc: '3D 封面流轮播：拖拽、按钮或方向键切换，卡片带透视旋转与弹簧吸附。',
  effect: '灵感来源：Scrolltide Components（轮播类组件形态）。原创实现：连续位置值驱动每张卡的 translateX / rotateY / translateZ / 透明度，拖拽松手弹簧吸附到最近一张；按钮与键盘方向键可达，标题与计数同步。',
  preview: `<div class="stage coverflow-stage" data-motion="coverflow" tabindex="0" role="region" aria-label="3D 封面流轮播，用左右方向键切换">
    <div class="cf-scene">
      <article class="cf-card cf-1"><span>01</span><b>FORM</b><i>◐</i></article>
      <article class="cf-card cf-2"><span>02</span><b>FEEL</b><i>◎</i></article>
      <article class="cf-card cf-3"><span>03</span><b>FLOW</b><i>≈</i></article>
      <article class="cf-card cf-4"><span>04</span><b>FOCUS</b><i>✦</i></article>
      <article class="cf-card cf-5"><span>05</span><b>FIELD</b><i>⬡</i></article>
    </div>
    <div class="cf-controls">
      <button type="button" class="stage-btn cf-prev" aria-label="上一张">←</button>
      <span class="cf-caption" aria-live="polite">FORM · 1 / 5</span>
      <button type="button" class="stage-btn cf-next" aria-label="下一张">→</button>
    </div>
  </div>`,
  code: '// Continuous position -> per-card 3D transform; spring snap.\nrotateY = clamp((i - pos) * -38, -55, 55) + "deg"'
},
{
  id: '17', title: 'Inertia Drag Carousel', category: 'carousel', tag: 'CAROUSEL / INERTIA', source: 'Scrolltide Components',
  desc: '拖拽惯性轮播：甩动带摩擦滑行，边缘橡皮筋阻力，慢速时吸附对齐。',
  effect: '灵感来源：Scrolltide Components（拖拽轮播形态）。原创实现：指针拖拽采样速度，松手后动量滑行 + 摩擦衰减，越界橡皮筋回弹，速度足够低时弹簧吸附到卡片边界；按钮与方向键同样可达，进度条同步。',
  preview: `<div class="stage inertia-stage" data-motion="inertia">
    <div class="inertia-viewport" tabindex="0" role="region" aria-label="拖拽惯性轮播，用左右方向键滚动">
      <div class="inertia-track">
        <article class="in-card in-1"><span>01</span><b>EDITORIAL</b></article>
        <article class="in-card in-2"><span>02</span><b>KINETIC</b></article>
        <article class="in-card in-3"><span>03</span><b>SPATIAL</b></article>
        <article class="in-card in-4"><span>04</span><b>LIQUID</b></article>
        <article class="in-card in-5"><span>05</span><b>ORBITAL</b></article>
        <article class="in-card in-6"><span>06</span><b>TACTILE</b></article>
      </div>
    </div>
    <div class="inertia-controls">
      <button type="button" class="stage-btn in-prev" aria-label="向左滚动">←</button>
      <div class="inertia-progress"><i></i></div>
      <button type="button" class="stage-btn in-next" aria-label="向右滚动">→</button>
    </div>
    <span class="stage-hint">DRAG &amp; THROW</span>
  </div>`,
  code: '// Momentum + friction + snap; rubber-band beyond bounds.\noffset += velocity; velocity *= 0.95; // then spring to snap point'
},
{
  id: '18', title: 'Fullscreen Ken Burns Carousel', category: 'carousel', tag: 'CAROUSEL / STACK', source: 'Scrolltide Components',
  desc: '纵向堆叠卡轮播：顶卡上滑飞出，后排卡逐层放大补位，带景深模糊。',
  effect: '灵感来源：Scrolltide Components（堆叠卡轮播形态）。原创实现：四张卡按深度缩放 / 下移 / 模糊堆叠，点击顶卡、上滑拖拽、按钮或方向键让顶卡旋转飞出并循环到队尾；圆点指示与计数同步。',
  preview: `<div class="stage stack-stage" data-motion="stack" tabindex="0" role="region" aria-label="纵向堆叠卡轮播，用上下方向键切换">
    <div class="stack-deck">
      <article class="stack-card st-1"><span>01 / IDENTITY</span><b>BRAND<br>SYSTEM</b><i>◐</i></article>
      <article class="stack-card st-2"><span>02 / MOTION</span><b>MOTION<br> LANGUAGE</b><i>◎</i></article>
      <article class="stack-card st-3"><span>03 / WEB</span><b>SPATIAL<br>WEB</b><i>⬡</i></article>
      <article class="stack-card st-4"><span>04 / FILM</span><b>CINEMATIC<br>STORY</b><i>✦</i></article>
    </div>
    <div class="stack-controls">
      <button type="button" class="stage-btn stack-prev" aria-label="上一张">↑</button>
      <span class="stack-dots"><i class="on"></i><i></i><i></i><i></i></span>
      <button type="button" class="stage-btn stack-next" aria-label="下一张">↓</button>
    </div>
  </div>`,
  code: '// Depth stack: scale/offset/blur per depth; top card flies out\n// and rejoins the back of the deck.'
},
{
  id: '19', title: 'Shader Hero Background', category: 'depth', tag: 'SHADER / WEBGL', source: 'Scrolltide Shaders',
  desc: 'WebGL 着色器首屏：fbm 噪声极光带随时间流动，指针搅动流场。',
  effect: '灵感来源：Scrolltide Shaders（着色器首屏背景形态）。原创 GLSL 实现：value-noise fbm 域扭曲生成流动色带，指针位置作为流场扰动源平滑注入；无 WebGL 时降级为 CSS 渐变，reduced-motion 时渲染单帧静态图，离屏暂停。',
  preview: `<div class="stage shader-stage" data-motion="shader">
    <canvas class="shader-canvas" aria-label="着色器极光背景，移动指针搅动流场"></canvas>
    <div class="shader-copy"><span>AKA.CRISTI — VOL. 01</span><b>SHADER<br>HERO</b></div>
    <span class="stage-hint">MOVE TO STIR</span>
  </div>`,
  code: '// Fragment shader: fbm domain warping + pointer uniform.\nfloat f = fbm(p + fbm(p + uPointer) + uTime * 0.05);'
},
{
  id: '20', title: 'Magnetic CTA', category: 'hover', tag: 'CTA / MAGNETIC', source: 'CTA Gallery',
  desc: '磁吸 CTA：按钮被指针吸住偏移，填充扫过、箭头滚动，点击涟漪确认。',
  effect: '灵感来源：CTA Gallery（按钮交互形态）。原创实现：主按钮以弹簧磁吸跟随指针（限幅），悬停时深色填充自左扫入、双箭头纵向滚动替换，点击产生涟漪并短暂切换确认文案；副链接下划线绘制。键盘焦点有明确描边。',
  preview: `<div class="stage cta-stage" data-motion="cta">
    <div class="cta-copy"><span>NEXT PROJECT?</span><b>LET’S BUILD<br>THE FEELING.</b></div>
    <div class="cta-actions">
      <button type="button" class="cta-primary"><span class="cta-fill"></span><span class="cta-label">START A PROJECT</span><span class="cta-arrows"><i>↗</i><i>↗</i></span></button>
      <button type="button" class="cta-secondary">View the archive</button>
    </div>
  </div>`,
  code: '// Magnetic spring (clamped) + fill sweep + arrow roll + ripple.\nx += (clamp(dx * 0.35, -18, 18) - x) * 0.18;'
},
{
  id: '21', title: 'Dot Globe', category: 'depth', tag: 'CANVAS / SPHERE', source: 'Scrolltide Components',
  desc: '点阵地球：斐波那契球面点云自转，拖拽甩动带惯性，城市点脉冲。',
  effect: '灵感来源：Scrolltide Components（光标跟随地球形态）。原创 canvas 实现：约 900 个斐波那契分布点正交投影，点大小与透明度随深度变化，背面点 faint 显示；拖拽改变角速度并惯性衰减回自转，指针悬停轻微倾斜轴向，三个城市点带脉冲环。',
  preview: `<div class="stage globe-stage" data-motion="globe">
    <canvas class="globe-canvas" aria-label="可拖拽旋转的点阵地球"></canvas>
    <div class="globe-readout"><span>GLOBE / 21</span><b>LON 000°</b></div>
    <span class="stage-hint">DRAG TO SPIN</span>
  </div>`,
  code: '// Fibonacci sphere points, orthographic projection, depth alpha.\nconst y = 1 - (i / (N - 1)) * 2; const r = Math.sqrt(1 - y * y);'
}
);

/* ---------------- interaction engine ---------------- */
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
let uidSeq = 0;

/* Shared page-scroll velocity: one global listener for the whole page. */
const scrollSubs = new Set();
let lastScrollY = scrollY;
addEventListener('scroll', () => {
  const y = scrollY, d = y - lastScrollY;
  lastScrollY = y;
  scrollSubs.forEach(fn => fn(d));
}, { passive: true });

/* One shared RAF dispatcher for every stage; each subscription pauses
   offscreen (IntersectionObserver) and dies with its element. */
const rafSubs = new Set();
let rafId = 0;
function rafTick(t) {
  rafId = requestAnimationFrame(rafTick);
  rafSubs.forEach(sub => {
    if (!sub.visible || !sub.el.isConnected) return;
    try { sub.fn(t); }
    catch { rafSubs.delete(sub); sub.el.classList.add('stage-error'); }
  });
}
function loop(el, fn) {
  const sub = { el, fn, visible: true };
  const io = new IntersectionObserver(es => { sub.visible = es[0].isIntersecting; }, { threshold: 0.02 });
  io.observe(el);
  rafSubs.add(sub);
  if (!rafId) rafId = requestAnimationFrame(rafTick);
  return () => { rafSubs.delete(sub); io.disconnect(); };
}
function onVisibleOnce(el, fn) {
  const io = new IntersectionObserver(es => {
    if (es[0].isIntersecting) { fn(); io.disconnect(); }
  }, { threshold: 0.35 });
  io.observe(el);
  return () => io.disconnect();
}
function pointer(el) {
  const p = { x: 0.5, y: 0.5, px: 0, py: 0, inside: false, down: false };
  const set = e => {
    const r = el.getBoundingClientRect();
    p.px = e.clientX - r.left; p.py = e.clientY - r.top;
    p.x = clamp(p.px / r.width, 0, 1); p.y = clamp(p.py / r.height, 0, 1);
  };
  el.addEventListener('pointermove', set);
  el.addEventListener('pointerenter', e => { p.inside = true; set(e); });
  el.addEventListener('pointerleave', () => { p.inside = false; p.down = false; });
  el.addEventListener('pointerdown', e => { p.down = true; p.inside = true; set(e); });
  el.addEventListener('pointerup', () => { p.down = false; });
  el.addEventListener('pointercancel', () => { p.down = false; });
  return p;
}
function fitCanvas(canvas) {
  const r = canvas.parentElement.getBoundingClientRect();
  const dpr = Math.min(devicePixelRatio || 1, 2);
  const w = Math.max(2, Math.round(r.width)), h = Math.max(2, Math.round(r.height));
  if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
    canvas.width = w * dpr; canvas.height = h * dpr;
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w, h };
}

/* ---------------- per-demo initialisers ---------------- */
const inits = {

kinetic(el) {
  const letters = [...el.querySelectorAll('.kinetic-word span')];
  const ghost = el.querySelector('.kinetic-ghost');
  const p = pointer(el);
  const state = letters.map(() => ({ y: 0, v: 0 }));
  if (REDUCED) return;
  return loop(el, t => {
    letters.forEach((s, i) => {
      const c = i / (letters.length - 1);
      const heat = p.inside ? Math.exp(-Math.pow(c - p.x, 2) / 0.045) : 0;
      const target = p.inside ? -36 * heat : Math.sin(t * 0.0022 + i * 0.75) * 9;
      const st = state[i];
      st.v += (target - st.y) * 0.14; st.v *= 0.76; st.y += st.v;
      s.style.transform = `translateY(${st.y.toFixed(1)}px) skewX(${clamp(st.v * 0.55, -14, 14).toFixed(1)}deg)`;
      const g = Math.round(heat * 100);
      s.style.color = heat > 0.04 ? `color-mix(in srgb, #177245 ${g}%, #0a0a0a)` : '';
    });
    ghost.style.transform = `translate(${(0.5 - (p.inside ? p.x : 0.5)) * 26}px, ${(0.5 - (p.inside ? p.y : 0.5)) * 12}px)`;
  });
},

reveal(el) {
  const art = el.querySelector('.reveal-art');
  const lines = [...el.querySelectorAll('.reveal-lines b')];
  const caption = el.querySelector('.reveal-caption');
  const page = el.querySelector('.reveal-page');
  const bar = el.querySelector('.reveal-progress i');
  let target = 0, prog = 0, timer = 0;
  const apply = () => {
    art.style.clipPath = `inset(0 0 ${((1 - prog) * 100).toFixed(1)}% 0 round 10px)`;
    art.style.transform = `scale(${1.14 - prog * 0.14})`;
    lines.forEach((b, i) => {
      const lp = clamp(prog * 1.5 - 0.25 - i * 0.22, 0, 1);
      b.style.transform = `translateY(${((1 - lp) * 112).toFixed(1)}%)`;
    });
    caption.style.opacity = clamp(prog * 2 - 0.9, 0, 1);
    page.style.transform = `scale(${0.965 + prog * 0.035})`;
    bar.style.width = (prog * 100).toFixed(1) + '%';
  };
  if (REDUCED) { prog = target = 1; apply(); return; }
  const cleanVisible = onVisibleOnce(el, () => { target = 1; });
  el.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch' && !e.buttons) return;
    const r = el.getBoundingClientRect();
    target = clamp((e.clientY - r.top) / r.height, 0, 1);
  });
  el.querySelector('.reveal-replay').addEventListener('click', () => {
    target = 0; clearTimeout(timer);
    timer = setTimeout(() => { target = 1; }, 420);
  });
  const stop = loop(el, () => { prog += (target - prog) * 0.085; apply(); });
  return () => { stop(); cleanVisible(); clearTimeout(timer); };
},

marquee(el) {
  const rows = [...el.querySelectorAll('.mq-row')].map(row => ({
    row, track: row.querySelector('.mq-track'), dir: +row.dataset.dir, pos: Math.random() * 200
  }));
  const p = pointer(el);
  let vel = 0, dragging = false, lastX = 0;
  if (REDUCED) { rows.forEach(r => r.track.style.transform = 'translateX(-12%)'); return; }
  el.addEventListener('pointerdown', e => { dragging = true; lastX = e.clientX; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', e => {
    if (!dragging) return;
    const dx = e.clientX - lastX; lastX = e.clientX;
    vel = dx * 0.9;
    rows.forEach(r => r.pos += dx * r.dir);
  });
  const end = () => { dragging = false; };
  el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  return loop(el, () => {
    if (!dragging) {
      const cruise = p.inside ? (p.x - 0.5) * 7 : 0.85;
      vel += (cruise - vel) * 0.045;
    }
    rows.forEach((r, i) => {
      r.pos += vel * (1 - i * 0.22);
      const half = r.track.scrollWidth / 2 || 1;
      const x = ((r.pos % half) + half) % half;
      r.track.style.transform = `translateX(${(r.dir > 0 ? x - half : -x).toFixed(1)}px)`;
    });
    const skew = clamp(vel * 0.55, -7, 7);
    el.style.setProperty('--mq-skew', skew.toFixed(2) + 'deg');
    el.style.setProperty('--mq-blur', clamp(Math.abs(vel) * 0.14 - 0.4, 0, 1.6).toFixed(2) + 'px');
  });
},

orbit(el) {
  const canvas = el.querySelector('.orbit-canvas');
  const readout = el.querySelector('.orbit-readout b');
  const stars = Array.from({ length: 70 }, () => ({ x: Math.random(), y: Math.random(), r: Math.random() * 1.4 + 0.4, tw: Math.random() * 6.28 }));
  const planets = [
    { rx: 0.30, speed: 1, size: 7, color: '#22c55e', angle: 0.6, trail: [] },
    { rx: 0.42, speed: 0.62, size: 9, color: '#e4572e', angle: 2.6, trail: [] },
    { rx: 0.54, speed: 0.4, size: 6, color: '#f5f5f0', angle: 4.4, trail: [] }
  ];
  let speed = 0.011, dragging = false, lastX = 0;
  el.addEventListener('pointerdown', e => { dragging = true; lastX = e.clientX; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', e => {
    if (!dragging) return;
    speed += (e.clientX - lastX) * 0.00012; lastX = e.clientX;
  });
  const end = () => { dragging = false; };
  el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  const draw = t => {
    const { ctx, w, h } = fitCanvas(canvas);
    ctx.clearRect(0, 0, w, h);
    const cx = w / 2, cy = h / 2, base = Math.min(w, h);
    stars.forEach(s => {
      ctx.globalAlpha = 0.25 + 0.35 * (0.5 + 0.5 * Math.sin(t * 0.001 + s.tw));
      ctx.fillStyle = '#f5f5f0';
      ctx.beginPath(); ctx.arc(s.x * w, s.y * h, s.r, 0, 6.29); ctx.fill();
    });
    ctx.globalAlpha = 1;
    const tilt = -0.32;
    planets.forEach(pl => {
      const rx = base * pl.rx, ry = rx * 0.42;
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt);
      ctx.strokeStyle = 'rgba(245,245,240,.28)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, 0, 6.29); ctx.stroke();
      const x = Math.cos(pl.angle) * rx, y = Math.sin(pl.angle) * ry;
      pl.trail.push([x, y]); if (pl.trail.length > 26) pl.trail.shift();
      pl.trail.forEach((pt, i) => {
        ctx.globalAlpha = (i / pl.trail.length) * 0.4;
        ctx.fillStyle = pl.color;
        ctx.beginPath(); ctx.arc(pt[0], pt[1], pl.size * (i / pl.trail.length) * 0.8, 0, 6.29); ctx.fill();
      });
      ctx.globalAlpha = 1;
      ctx.shadowColor = pl.color; ctx.shadowBlur = 16;
      ctx.fillStyle = pl.color;
      ctx.beginPath(); ctx.arc(x, y, pl.size, 0, 6.29); ctx.fill();
      ctx.restore();
    });
    const glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, base * 0.22);
    glow.addColorStop(0, 'rgba(255,214,150,.95)');
    glow.addColorStop(0.35, 'rgba(228,87,46,.55)');
    glow.addColorStop(1, 'rgba(228,87,46,0)');
    ctx.fillStyle = glow;
    ctx.beginPath(); ctx.arc(cx, cy, base * 0.22, 0, 6.29); ctx.fill();
    ctx.fillStyle = '#fff7e8';
    ctx.beginPath(); ctx.arc(cx, cy, base * 0.045, 0, 6.29); ctx.fill();
    const pct = Math.floor(((planets[0].angle / 6.283) % 1) * 100);
    readout.textContent = String(pct).padStart(2, '0') + '%';
  };
  if (REDUCED) { planets[0].angle = 4.5; draw(0); return; }
  return loop(el, t => {
    if (!dragging) speed += (0.011 - speed) * 0.012;
    speed = clamp(speed, -0.06, 0.06);
    planets.forEach(pl => pl.angle += speed * pl.speed);
    draw(t);
  });
},

bars(el) {
  const wrap = el.querySelector('.bars-wrap');
  const readout = el.querySelector('.bars-readout b');
  const N = 14;
  const bars = [];
  for (let i = 0; i < N; i++) {
    const bar = document.createElement('div');
    bar.className = 'eq-bar';
    bar.innerHTML = '<i class="eq-cap"></i><i class="eq-fill"></i>';
    wrap.appendChild(bar);
    bars.push({ fill: bar.querySelector('.eq-fill'), cap: bar.querySelector('.eq-cap'), h: 0.3, v: 0, peak: 0.3 });
  }
  const p = pointer(el);
  if (REDUCED) {
    bars.forEach((b, i) => { b.h = 0.35 + 0.4 * Math.abs(Math.sin(i * 0.8)); b.fill.style.height = b.h * 100 + '%'; b.cap.style.bottom = b.h * 100 + '%'; });
    readout.textContent = '-12 dB';
    return;
  }
  el.addEventListener('pointermove', e => {
    const r = el.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width;
    bars.forEach((b, i) => {
      const c = (i + 0.5) / N;
      b.v += Math.exp(-Math.pow(c - px, 2) / 0.008) * 0.045;
    });
  });
  return loop(el, t => {
    let max = 0;
    bars.forEach((b, i) => {
      const rest = 0.34 + 0.22 * Math.sin(t * 0.0024 + i * 0.65) + 0.1 * Math.sin(t * 0.0051 + i * 1.7);
      b.v += (rest - b.h) * 0.075; b.v *= 0.86; b.h += b.v;
      b.h = clamp(b.h, 0.05, 1);
      if (b.h > b.peak) b.peak = b.h; else b.peak = Math.max(b.h, b.peak - 0.0035);
      b.fill.style.height = (b.h * 100).toFixed(1) + '%';
      b.cap.style.bottom = `calc(${(b.peak * 100).toFixed(1)}% + 4px)`;
      max = Math.max(max, b.h);
    });
    readout.textContent = Math.round(-24 + max * 21) + ' dB';
  });
},

tilt(el) {
  const stack = el.querySelector('.tilt-stack');
  const main = el.querySelector('.tilt-main');
  const mid = el.querySelector('.tilt-mid');
  const p = pointer(el);
  let rx = 0, ry = 0, vx = 0, vy = 0;
  if (REDUCED) return;
  return loop(el, () => {
    const tx = p.inside ? -(p.y - 0.5) * 20 : 0;
    const ty = p.inside ? (p.x - 0.5) * 26 : 0;
    vx += (tx - rx) * 0.09; vx *= 0.78; rx += vx;
    vy += (ty - ry) * 0.09; vy *= 0.78; ry += vy;
    stack.style.transform = `perspective(950px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg)`;
    main.style.setProperty('--gx', ((p.inside ? p.x : 0.5) * 100) + '%');
    main.style.setProperty('--gy', ((p.inside ? p.y : 0.5) * 100) + '%');
    main.style.boxShadow = `${(-ry * 1.6).toFixed(0)}px ${(26 + rx * 1.4).toFixed(0)}px 55px rgba(10,10,10,.28)`;
    mid.style.transform = `translateZ(46px) translate(${(-ry * 0.35).toFixed(1)}px, ${(rx * 0.35).toFixed(1)}px)`;
  });
},

draw(el) {
  const path = el.querySelector('.draw-path');
  const tip = el.querySelector('.draw-tip');
  const halo = el.querySelector('.draw-tip-halo');
  const readout = el.querySelector('.draw-readout b');
  const len = path.getTotalLength();
  path.style.strokeDasharray = len;
  let target = 0, prog = 0;
  const apply = () => {
    path.style.strokeDashoffset = len * (1 - prog);
    const pt = path.getPointAtLength(len * clamp(prog, 0.001, 1));
    tip.setAttribute('cx', pt.x); tip.setAttribute('cy', pt.y);
    halo.setAttribute('cx', pt.x); halo.setAttribute('cy', pt.y);
    readout.textContent = Math.round(prog * 100) + '%';
  };
  if (REDUCED) { prog = target = 1; apply(); return; }
  const cleanVisible = onVisibleOnce(el, () => { target = 1; });
  el.addEventListener('pointermove', e => {
    const r = el.getBoundingClientRect();
    target = clamp((e.clientX - r.left) / r.width, 0, 1);
  });
  const stop = loop(el, () => { prog += (target - prog) * 0.07; apply(); });
  return () => { stop(); cleanVisible(); };
},

spot(el) {
  const canvas = el.querySelector('.spot-dust');
  const p = pointer(el);
  const dust = Array.from({ length: 46 }, () => ({ x: Math.random(), y: Math.random(), r: Math.random() * 1.8 + 0.6, s: Math.random() * 0.0006 + 0.0002, ph: Math.random() * 6.28 }));
  let x = 0.5, y = 0.5;
  const drawDust = (w, h, t) => {
    const { ctx } = fitCanvas(canvas);
    ctx.clearRect(0, 0, w, h);
    dust.forEach(d => {
      const dx = d.x + Math.sin(t * 0.0004 + d.ph) * 0.012;
      const dy = (d.y - t * d.s * 0.06) % 1;
      const dist = Math.hypot(dx - x, (dy < 0 ? dy + 1 : dy) - y);
      ctx.globalAlpha = clamp(0.85 - dist * 2.4, 0, 0.85);
      ctx.fillStyle = '#ffe9c4';
      ctx.beginPath(); ctx.arc(dx * w, (dy < 0 ? dy + 1 : dy) * h, d.r, 0, 6.29); ctx.fill();
    });
    ctx.globalAlpha = 1;
  };
  if (REDUCED) {
    el.style.setProperty('--x', '50%'); el.style.setProperty('--y', '50%'); el.style.setProperty('--r', '190px');
    const r = el.getBoundingClientRect(); drawDust(r.width, r.height, 0);
    return;
  }
  return loop(el, t => {
    const tx = p.inside ? p.x : 0.5, ty = p.inside ? p.y : 0.5;
    x += (tx - x) * 0.11; y += (ty - y) * 0.11;
    const r = el.getBoundingClientRect();
    el.style.setProperty('--x', (x * r.width).toFixed(0) + 'px');
    el.style.setProperty('--y', (y * r.height).toFixed(0) + 'px');
    el.style.setProperty('--r', (175 + Math.sin(t * 0.0016) * 22).toFixed(0) + 'px');
    drawDust(r.width, r.height, t);
  });
},

scramble(el) {
  const wordEl = el.querySelector('.scramble-word');
  const words = ['AKA', 'CRISTI', 'MOTION', 'DESIGN'];
  const pool = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#@/✦';
  let idx = 0, raf = 0, timer = 0, visible = true;
  const io = new IntersectionObserver(es => { visible = es[0].isIntersecting; }, { threshold: 0.1 });
  io.observe(el);
  const decode = word => {
    cancelAnimationFrame(raf);
    if (REDUCED) { wordEl.textContent = word; return; }
    const starts = [...word].map((_, i) => i * 5);
    const ends = starts.map(s => s + 12 + Math.random() * 14);
    let frame = 0;
    const tick = () => {
      if (!el.isConnected) return;
      let out = '', done = 0;
      for (let i = 0; i < word.length; i++) {
        if (frame >= ends[i]) { out += word[i]; done++; }
        else if (frame >= starts[i]) out += pool[Math.floor(Math.random() * pool.length)];
        else out += '·';
      }
      wordEl.textContent = out;
      frame++;
      if (done < word.length) raf = requestAnimationFrame(tick);
    };
    tick();
  };
  const next = () => { idx = (idx + 1) % words.length; decode(words[idx]); };
  el.querySelector('.scramble-next').addEventListener('click', next);
  el.addEventListener('pointerenter', () => { if (!REDUCED) decode(words[idx]); });
  if (!REDUCED) timer = setInterval(() => { if (visible && el.isConnected) next(); }, 3400);
  decode(words[0]);
  return () => { cancelAnimationFrame(raf); clearInterval(timer); io.disconnect(); };
},

mosaic(el) {
  const grid = el.querySelector('.mosaic-grid');
  const glyphs = ['◐', '◎', '✦', '⬡', '≈', '△', '○', '▦', '✳', '◑', '⬢', '✧'];
  const tiles = [];
  for (let i = 0; i < 12; i++) {
    const tile = document.createElement('div');
    tile.className = 'mosaic-tile mt-' + (i % 6);
    const r = Math.floor(i / 4), c = i % 4;
    tile.innerHTML = `<div class="mosaic-in" style="animation-delay:${(r + c) * 75}ms"><i>${glyphs[i]}</i><span>${String(i + 1).padStart(2, '0')}</span></div>`;
    grid.appendChild(tile);
    tiles.push(tile);
  }
  const play = () => {
    grid.classList.remove('in');
    void grid.offsetWidth;
    grid.classList.add('in');
  };
  if (REDUCED) { grid.classList.add('in'); return; }
  const cleanVisible = onVisibleOnce(el, play);
  el.querySelector('.mosaic-replay').addEventListener('click', play);
  el.addEventListener('pointermove', e => {
    tiles.forEach(tile => {
      const r = tile.getBoundingClientRect();
      const d = Math.hypot(e.clientX - (r.left + r.width / 2), e.clientY - (r.top + r.height / 2));
      const lift = clamp(1 - d / 190, 0, 1);
      tile.style.transform = `translateY(${(-lift * 10).toFixed(1)}px) scale(${(1 + lift * 0.07).toFixed(3)})`;
      tile.style.zIndex = lift > 0.4 ? 3 : 1;
    });
  });
  el.addEventListener('pointerleave', () => tiles.forEach(t => { t.style.transform = ''; }));
  return cleanVisible;
},

ribbon(el) {
  const layers = [...el.querySelectorAll('.ribbon-svg')].map((svg, li) => {
    const path = svg.querySelector('.ribbon-path');
    const text = svg.querySelector('.ribbon-text');
    const id = 'ribbon-' + (++uidSeq);
    path.id = id;
    text.setAttribute('href', '#' + id);
    const grad = svg.querySelector('.ribbon-grad');
    if (grad) { grad.id = id + '-g'; text.style.fill = `url(#${id}-g)`; }
    return { svg, path, text, li, phase: li * 14 };
  });
  const p = pointer(el);
  let amp = 95, vel = 0, blur = 0;
  const onScroll = d => { vel = clamp(vel + d * 0.55, -46, 46); };
  scrollSubs.add(onScroll);
  const render = () => {
    layers.forEach(L => {
      const a = L.li === 0 ? amp : -amp;
      L.path.setAttribute('d', `M-40 150 C160 ${150 - a} 300 ${150 + a} 460 150 S760 ${150 - a} 960 150`);
      L.text.setAttribute('startOffset', ((L.phase % 50) + 50) % 50 + '%');
      L.svg.style.filter = blur > 0.15 ? `blur(${blur.toFixed(2)}px)` : '';
    });
  };
  if (REDUCED) { render(); return () => scrollSubs.delete(onScroll); }
  const stop = loop(el, t => {
    const targetAmp = p.inside ? 40 + p.y * 130 : 95 + Math.sin(t * 0.0009) * 26;
    amp += (targetAmp - amp) * 0.06;
    vel *= 0.94;
    layers.forEach(L => { L.phase += 0.028 * (L.li === 0 ? -1 : 1) + vel * 0.012; });
    blur += (clamp(Math.abs(vel) * 0.09, 0, 3.2) - blur) * 0.12;
    render();
  });
  return () => { stop(); scrollSubs.delete(onScroll); };
},

magnetic(el) {
  const title = el.querySelector('.magnetic-title');
  const ghost = el.querySelector('.magnetic-ghost');
  const raw = title.innerHTML.replace(/<br\s*\/?>/gi, '\n').replace(/<[^>]*>/g, '');
  title.innerHTML = raw.split('').map(c =>
    c === '\n' ? '<br>' : c === ' ' ? '<span class="mag-space"> </span>' : `<span>${c}</span>`).join('');
  const letters = [...title.querySelectorAll('span:not(.mag-space)')].map(s => ({ s, x: 0, y: 0, vx: 0, vy: 0 }));
  const p = pointer(el);
  if (REDUCED) return;
  return loop(el, t => {
    const r = el.getBoundingClientRect();
    letters.forEach((L, i) => {
      let fx = -L.x * 0.055, fy = -L.y * 0.055;
      if (p.inside) {
        const b = L.s.getBoundingClientRect();
        const cx = b.left - r.left + b.width / 2 - L.x;
        const cy = b.top - r.top + b.height / 2 - L.y;
        const dx = p.px - cx, dy = p.py - cy;
        const d = Math.hypot(dx, dy) || 1;
        const pull = clamp(1 - d / 260, 0, 1) * 0.34;
        fx += dx * pull * 0.055; fy += dy * pull * 0.055;
        L.s.style.color = pull > 0.12 ? `color-mix(in srgb, #e4572e ${Math.round(pull * 220)}%, #0a0a0a)` : '';
      } else {
        fy += Math.sin(t * 0.002 + i * 0.6) * 0.05;
        L.s.style.color = '';
      }
      L.vx = (L.vx + fx) * 0.82; L.vy = (L.vy + fy) * 0.82;
      L.x += L.vx; L.y += L.vy;
      L.s.style.transform = `translate(${L.x.toFixed(1)}px, ${L.y.toFixed(1)}px)`;
    });
    ghost.style.transform = `translate(${((p.inside ? p.x : 0.5) - 0.5) * -22}px, ${((p.inside ? p.y : 0.5) - 0.5) * -14}px)`;
    el.style.backgroundPosition = `${(p.inside ? p.x : 0.5) * -18}px ${(p.inside ? p.y : 0.5) * -18}px`;
  });
},

liquid(el) {
  const front = el.querySelector('.liquid-front');
  const filter = el.querySelector('.liquid-filter filter');
  const fid = 'liquid-' + (++uidSeq);
  filter.id = fid;
  front.style.filter = `url(#${fid})`;
  const p = pointer(el);
  let x = 0.5, y = 0.5, vx = 0, vy = 0;
  if (REDUCED) {
    front.style.clipPath = 'ellipse(190px 150px at 50% 50%)';
    return;
  }
  return loop(el, t => {
    const tx = p.inside ? p.x : 0.5 + Math.sin(t * 0.0007) * 0.16;
    const ty = p.inside ? p.y : 0.5 + Math.cos(t * 0.0009) * 0.12;
    vx = (vx + (tx - x) * 0.055) * 0.8;
    vy = (vy + (ty - y) * 0.055) * 0.8;
    x += vx; y += vy;
    const r = el.getBoundingClientRect();
    const stretch = clamp(Math.hypot(vx, vy) * 900, 0, 70);
    const wobble = Math.sin(t * 0.004) * 9;
    const rx = 118 + stretch + wobble, ry = 96 + stretch * 0.4 - wobble;
    front.style.clipPath = `ellipse(${rx.toFixed(0)}px ${ry.toFixed(0)}px at ${(x * r.width).toFixed(0)}px ${(y * r.height).toFixed(0)}px)`;
  });
},

velocity(el) {
  const rows = [...el.querySelectorAll('.velocity-rows span')];
  const readout = el.querySelector('.velocity-readout b');
  let vel = 0, dragging = false, lastY = 0;
  const onScroll = d => { vel = clamp(vel + d * 1.15, -64, 64); };
  scrollSubs.add(onScroll);
  el.addEventListener('pointerdown', e => { dragging = true; lastY = e.clientY; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', e => {
    if (!dragging) return;
    vel = clamp(vel + (e.clientY - lastY) * 1.5, -64, 64);
    lastY = e.clientY;
  });
  const end = () => { dragging = false; };
  el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  if (REDUCED) return () => scrollSubs.delete(onScroll);
  const stop = loop(el, t => {
    vel *= 0.92;
    const idle = Math.sin(t * 0.0011) * 3;
    const v = vel + idle;
    rows.forEach((row, i) => {
      const k = [1, -0.65, 0.42, -0.28][i];
      row.style.transform = `translateX(${(v * k).toFixed(1)}px) skewX(${clamp(v * 0.09 * Math.sign(k), -7, 7).toFixed(2)}deg)`;
      row.style.filter = Math.abs(v) > 9 ? `blur(${clamp((Math.abs(v) - 9) * 0.05, 0, 2.4).toFixed(2)}px)` : '';
    });
    el.style.setProperty('--heat', clamp(Math.abs(vel) / 46, 0, 1).toFixed(2));
    readout.textContent = Math.round(Math.abs(vel) * 14) + ' px/s';
  });
  return () => { stop(); scrollSubs.delete(onScroll); };
},

transition(el) {
  const scenes = [...el.querySelectorAll('.trans-scene')];
  const dots = [...el.querySelectorAll('.trans-dots i')];
  let idx = 0, timer = 0, paused = false;
  const show = n => {
    idx = ((n % scenes.length) + scenes.length) % scenes.length;
    scenes.forEach((s, i) => s.classList.toggle('is-active', i === idx));
    dots.forEach((d, i) => d.classList.toggle('on', i === idx));
    el.classList.toggle('scene-b', idx === 1);
  };
  const restart = () => {
    clearInterval(timer);
    if (!REDUCED) timer = setInterval(() => { if (!paused && el.isConnected) show(idx + 1); }, 4200);
  };
  el.querySelector('.trans-next').addEventListener('click', () => { show(idx + 1); restart(); });
  el.addEventListener('pointerenter', () => { paused = true; });
  el.addEventListener('pointerleave', () => { paused = false; });
  el.addEventListener('focusin', () => { paused = true; });
  el.addEventListener('focusout', () => { paused = false; });
  show(0); restart();
  return () => clearInterval(timer);
},

coverflow(el) {
  const cards = [...el.querySelectorAll('.cf-card')];
  const caption = el.querySelector('.cf-caption');
  const names = cards.map(c => c.querySelector('b').textContent);
  let pos = 0, target = 0, vel = 0, dragging = false, lastX = 0, moved = 0;
  const render = () => {
    cards.forEach((card, i) => {
      const d = i - pos;
      const ad = Math.abs(d);
      card.style.transform =
        `translate(-50%, -50%) translateX(${(d * 57).toFixed(1)}%) rotateY(${clamp(d * -40, -58, 58).toFixed(1)}deg) translateZ(${(-ad * 130).toFixed(0)}px) scale(${(1 - Math.min(ad, 2) * 0.06).toFixed(3)})`;
      card.style.zIndex = 20 - Math.round(ad * 2);
      card.style.opacity = ad > 2.4 ? 0 : (1 - ad * 0.22).toFixed(2);
      card.style.filter = ad > 0.6 ? `brightness(${(1 - ad * 0.13).toFixed(2)})` : '';
    });
    const cur = clamp(Math.round(pos), 0, cards.length - 1);
    caption.textContent = names[cur] + ' · ' + (cur + 1) + ' / ' + cards.length;
  };
  const go = n => {
    target = clamp(n, 0, cards.length - 1);
    caption.textContent = names[target] + ' · ' + (target + 1) + ' / ' + cards.length;
    if (REDUCED) { pos = target; render(); }
  };
  el.querySelector('.cf-prev').addEventListener('click', () => go(Math.round(target) - 1));
  el.querySelector('.cf-next').addEventListener('click', () => go(Math.round(target) + 1));
  el.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') { e.preventDefault(); go(Math.round(target) - 1); }
    if (e.key === 'ArrowRight') { e.preventDefault(); go(Math.round(target) + 1); }
  });
  el.addEventListener('pointerdown', e => {
    if (e.target.closest('button')) return;
    dragging = true; moved = 0; lastX = e.clientX; vel = 0;
    el.setPointerCapture(e.pointerId);
  });
  el.addEventListener('pointermove', e => {
    if (!dragging) return;
    const dx = e.clientX - lastX; lastX = e.clientX; moved += Math.abs(dx);
    const step = dx / 150;
    pos = clamp(pos - step, -0.45, cards.length - 0.55);
    vel = -step;
    render();
  });
  const end = () => {
    if (!dragging) return;
    dragging = false;
    target = clamp(Math.round(pos + vel * 4), 0, cards.length - 1);
    if (REDUCED) { pos = target; render(); }
  };
  el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  render();
  if (REDUCED) return;
  return loop(el, () => {
    if (dragging) return;
    vel = (target - pos) * 0.11;
    pos += vel;
    if (Math.abs(target - pos) > 0.0005) render();
  });
},

inertia(el) {
  const viewport = el.querySelector('.inertia-viewport');
  const track = el.querySelector('.inertia-track');
  const bar = el.querySelector('.inertia-progress i');
  let offset = 0, vel = 0, dragging = false, lastX = 0, snapTarget = null;
  const maxOffset = () => Math.max(0, track.scrollWidth - viewport.clientWidth);
  const cardStep = () => {
    const card = track.querySelector('.in-card');
    return card ? card.offsetWidth + 14 : 220;
  };
  const render = () => {
    const max = maxOffset();
    let shown = offset;
    if (shown < 0) shown = shown * 0.35;
    if (shown > max) shown = max + (shown - max) * 0.35;
    track.style.transform = `translateX(${(-shown).toFixed(1)}px)`;
    bar.style.width = (max ? clamp(offset / max, 0, 1) * 100 : 0).toFixed(1) + '%';
  };
  const go = dir => {
    snapTarget = clamp(Math.round((offset + dir * cardStep()) / cardStep()) * cardStep(), 0, maxOffset());
    vel = 0;
    if (REDUCED) { offset = snapTarget; snapTarget = null; render(); }
  };
  el.querySelector('.in-prev').addEventListener('click', () => go(-1));
  el.querySelector('.in-next').addEventListener('click', () => go(1));
  viewport.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
  });
  viewport.addEventListener('pointerdown', e => {
    dragging = true; lastX = e.clientX; vel = 0; snapTarget = null;
    viewport.setPointerCapture(e.pointerId);
    viewport.classList.add('dragging');
  });
  viewport.addEventListener('pointermove', e => {
    if (!dragging) return;
    const dx = e.clientX - lastX; lastX = e.clientX;
    offset -= dx;
    vel = -dx;
    render();
  });
  const end = () => {
    if (!dragging) return;
    dragging = false;
    viewport.classList.remove('dragging');
    if (REDUCED) {
      offset = clamp(Math.round(offset / cardStep()) * cardStep(), 0, maxOffset());
      render();
    }
  };
  viewport.addEventListener('pointerup', end); viewport.addEventListener('pointercancel', end);
  render();
  if (REDUCED) return;
  return loop(el, () => {
    if (dragging) return;
    const max = maxOffset();
    if (snapTarget !== null) {
      offset += (snapTarget - offset) * 0.14;
      if (Math.abs(snapTarget - offset) < 0.4) { offset = snapTarget; snapTarget = null; }
      render();
      return;
    }
    if (Math.abs(vel) > 0.25 || offset < 0 || offset > max) {
      offset += vel;
      vel *= 0.95;
      if (offset < -70) { offset = -70; vel = 0; }
      if (offset > max + 70) { offset = max + 70; vel = 0; }
      if (Math.abs(vel) <= 0.9 && offset >= 0 && offset <= max) {
        snapTarget = clamp(Math.round(offset / cardStep()) * cardStep(), 0, max);
      }
      if ((offset < 0 || offset > max) && Math.abs(vel) <= 1.4) {
        snapTarget = clamp(offset, 0, max);
      }
      render();
    }
  });
},

stack(el) {
  const cards = [...el.querySelectorAll('.stack-card')];
  const dots = [...el.querySelectorAll('.stack-dots i')];
  let order = cards.map((_, i) => i);
  let animating = false, dragY = null;
  const render = () => {
    order.forEach((cardIdx, depth) => {
      const card = cards[cardIdx];
      card.style.zIndex = 20 - depth;
      card.style.transform =
        `translate(-50%, 0) translateY(${depth * 16}px) scale(${(1 - depth * 0.055).toFixed(3)}) rotate(${(depth - 1) * 1.4}deg)`;
      card.style.opacity = depth > 2 ? 0 : 1 - depth * 0.16;
      card.style.filter = depth ? `blur(${depth * 1.1}px) brightness(${1 - depth * 0.07})` : '';
      card.style.pointerEvents = depth === 0 ? 'auto' : 'none';
    });
    dots.forEach((d, i) => d.classList.toggle('on', i === order[0]));
  };
  const next = () => {
    if (animating) return;
    if (REDUCED) { order.push(order.shift()); render(); return; }
    animating = true;
    const top = cards[order[0]];
    top.style.transition = 'transform .48s cubic-bezier(.3,.7,.3,1), opacity .48s ease';
    top.style.transform = 'translate(-50%, 0) translateY(-118%) rotate(-7deg) scale(.96)';
    top.style.opacity = 0;
    setTimeout(() => {
      order.push(order.shift());
      top.style.transition = '';
      render();
      animating = false;
    }, 480);
  };
  const prev = () => {
    if (animating) return;
    order.unshift(order.pop());
    render();
  };
  el.querySelector('.stack-next').addEventListener('click', next);
  el.querySelector('.stack-prev').addEventListener('click', prev);
  el.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowRight') { e.preventDefault(); next(); }
    if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') { e.preventDefault(); prev(); }
  });
  el.addEventListener('pointerdown', e => {
    if (e.target.closest('button')) return;
    dragY = e.clientY;
  });
  el.addEventListener('pointerup', e => {
    if (dragY === null) return;
    const dy = e.clientY - dragY;
    dragY = null;
    if (dy < -42) next();
    else if (dy > 42) prev();
    else if (Math.abs(dy) < 8 && e.target.closest('.stack-card')) next();
  });
  el.addEventListener('pointercancel', () => { dragY = null; });
  render();
},

shader(el) {
  const canvas = el.querySelector('.shader-canvas');
  const p = pointer(el);
  const gl = canvas.getContext('webgl', { antialias: false, alpha: false });
  if (!gl) { el.classList.add('shader-fallback'); return; }
  const vs = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
  const fs = `
    precision highp float;
    uniform vec2 uRes; uniform float uTime; uniform vec2 uPointer;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
    float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*noise(p);p=p*2.03+vec2(11.3,7.9);a*=.5;}return v;}
    void main(){
      vec2 uv=(gl_FragCoord.xy-.5*uRes)/min(uRes.x,uRes.y);
      vec2 ptr=(uPointer-.5)*vec2(uRes.x/uRes.y,1.);
      float t=uTime*.055;
      vec2 q=vec2(fbm(uv*1.7+t),fbm(uv*1.7+vec2(5.2,1.3)-t));
      float stir=exp(-dot(uv-ptr,uv-ptr)*3.2);
      vec2 r=vec2(fbm(uv*1.7+q*1.9+vec2(1.7,9.2)+t*.7+stir*.9),
                  fbm(uv*1.7+q*1.9+vec2(8.3,2.8)-t*.6-stir*.7));
      float f=fbm(uv*1.7+r*2.1);
      vec3 ink=vec3(.035,.05,.045);
      vec3 green=vec3(.09,.45,.27);
      vec3 mint=vec3(.62,.92,.72);
      vec3 ember=vec3(.89,.34,.18);
      vec3 col=mix(ink,green,smoothstep(.18,.72,f));
      col=mix(col,mint,smoothstep(.55,.95,length(q))*0.55);
      col=mix(col,ember,smoothstep(.62,.98,r.x)*smoothstep(.4,.9,f)*0.5);
      col+=stir*vec3(.10,.16,.10);
      float vig=smoothstep(1.25,.35,length(uv));
      col*=0.55+0.45*vig;
      gl_FragColor=vec4(col,1.);
    }`;
  const compile = (type, src) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
  };
  const vsh = compile(gl.VERTEX_SHADER, vs), fsh = compile(gl.FRAGMENT_SHADER, fs);
  if (!vsh || !fsh) { el.classList.add('shader-fallback'); return; }
  const prog = gl.createProgram();
  gl.attachShader(prog, vsh); gl.attachShader(prog, fsh); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { el.classList.add('shader-fallback'); return; }
  gl.useProgram(prog);
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'a');
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const uRes = gl.getUniformLocation(prog, 'uRes');
  const uTime = gl.getUniformLocation(prog, 'uTime');
  const uPointer = gl.getUniformLocation(prog, 'uPointer');
  let mx = 0.5, my = 0.5;
  const draw = t => {
    const r = el.getBoundingClientRect();
    const dpr = Math.min(devicePixelRatio || 1, 1.5);
    const w = Math.max(2, Math.round(r.width * dpr)), h = Math.max(2, Math.round(r.height * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h);
    mx = lerp(mx, p.inside ? p.x : 0.5, 0.06);
    my = lerp(my, p.inside ? 1 - p.y : 0.5, 0.06);
    gl.uniform2f(uRes, w, h);
    gl.uniform1f(uTime, t * 0.001);
    gl.uniform2f(uPointer, mx, my);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  if (REDUCED) { draw(14000); return; }
  return loop(el, draw);
},

cta(el) {
  const btn = el.querySelector('.cta-primary');
  const label = el.querySelector('.cta-label');
  const p = pointer(el);
  let x = 0, y = 0, vx = 0, vy = 0, timer = 0;
  btn.addEventListener('click', e => {
    const r = btn.getBoundingClientRect();
    const ripple = document.createElement('span');
    ripple.className = 'cta-ripple';
    ripple.style.left = (e.clientX - r.left) + 'px';
    ripple.style.top = (e.clientY - r.top) + 'px';
    btn.appendChild(ripple);
    setTimeout(() => ripple.remove(), 650);
    label.textContent = 'LET’S GO ✓';
    btn.classList.add('is-done');
    clearTimeout(timer);
    timer = setTimeout(() => {
      label.textContent = 'START A PROJECT';
      btn.classList.remove('is-done');
    }, 1800);
  });
  el.querySelector('.cta-secondary').addEventListener('click', () => {
    document.querySelector('#library')?.scrollIntoView({ behavior: REDUCED ? 'auto' : 'smooth' });
  });
  if (REDUCED) return () => clearTimeout(timer);
  const stop = loop(el, () => {
    const r = el.getBoundingClientRect();
    const b = btn.getBoundingClientRect();
    const cx = b.left - r.left + b.width / 2 - x;
    const cy = b.top - r.top + b.height / 2 - y;
    const near = p.inside && Math.hypot(p.px - cx, p.py - cy) < 190;
    const tx = near ? clamp((p.px - cx) * 0.32, -20, 20) : 0;
    const ty = near ? clamp((p.py - cy) * 0.32, -14, 14) : 0;
    vx = (vx + (tx - x) * 0.14) * 0.74;
    vy = (vy + (ty - y) * 0.14) * 0.74;
    x += vx; y += vy;
    btn.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
  });
  return () => { stop(); clearTimeout(timer); };
},

globe(el) {
  const canvas = el.querySelector('.globe-canvas');
  const readout = el.querySelector('.globe-readout b');
  const N = 950, pts = [];
  const golden = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < N; i++) {
    const y = 1 - (i / (N - 1)) * 2;
    const r = Math.sqrt(Math.max(0, 1 - y * y));
    const th = golden * i;
    pts.push([Math.cos(th) * r, y, Math.sin(th) * r]);
  }
  const cities = [[0.55, 0.62, 0.56], [-0.72, 0.35, 0.6], [0.1, -0.45, 0.89]]
    .map(v => { const m = Math.hypot(...v); return v.map(n => n / m); });
  const p = pointer(el);
  let rotY = 0.6, rotX = 0.32, velY = 0.0035, velX = 0;
  let dragging = false, lastX = 0, lastY = 0;
  el.addEventListener('pointerdown', e => {
    dragging = true; lastX = e.clientX; lastY = e.clientY;
    el.setPointerCapture(e.pointerId);
  });
  el.addEventListener('pointermove', e => {
    if (!dragging) return;
    velY = (e.clientX - lastX) * 0.00045;
    velX = (e.clientY - lastY) * 0.0003;
    rotY += (e.clientX - lastX) * 0.008;
    rotX = clamp(rotX + (e.clientY - lastY) * 0.005, -1.1, 1.1);
    lastX = e.clientX; lastY = e.clientY;
  });
  const end = () => { dragging = false; };
  el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  const draw = t => {
    const { ctx, w, h } = fitCanvas(canvas);
    ctx.clearRect(0, 0, w, h);
    const cx = w / 2, cy = h / 2, R = Math.min(w, h) * 0.40;
    const halo = ctx.createRadialGradient(cx, cy, R * 0.6, cx, cy, R * 1.45);
    halo.addColorStop(0, 'rgba(34,197,94,.16)');
    halo.addColorStop(1, 'rgba(34,197,94,0)');
    ctx.fillStyle = halo;
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.45, 0, 6.29); ctx.fill();
    ctx.strokeStyle = 'rgba(245,245,240,.20)';
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.ellipse(cx, cy, R * 1.18, R * 0.34, -0.28, 0, 6.29); ctx.stroke();
    const sy = Math.sin(rotY), cyv = Math.cos(rotY);
    const sx = Math.sin(rotX), cxv = Math.cos(rotX);
    const project = ([x, y, z]) => {
      const x1 = x * cyv + z * sy;
      const z1 = -x * sy + z * cyv;
      const y2 = y * cxv - z1 * sx;
      const z2 = y * sx + z1 * cxv;
      return [cx + x1 * R, cy + y2 * R, z2];
    };
    pts.forEach(pt => {
      const [px, py, z] = project(pt);
      const front = z > 0;
      ctx.globalAlpha = front ? 0.28 + z * 0.72 : 0.10;
      ctx.fillStyle = front && z > 0.82 ? '#a7f3c4' : '#e8f5ec';
      ctx.beginPath();
      ctx.arc(px, py, front ? 0.9 + z * 1.5 : 0.8, 0, 6.29);
      ctx.fill();
    });
    ctx.globalAlpha = 1;
    cities.forEach((c, i) => {
      const [px, py, z] = project(c);
      if (z < 0.15) return;
      const pulse = REDUCED ? 0.5 : (t * 0.0006 + i * 0.33) % 1;
      ctx.strokeStyle = `rgba(228,87,46,${(1 - pulse) * 0.8})`;
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.arc(px, py, 4 + pulse * 15, 0, 6.29); ctx.stroke();
      ctx.fillStyle = '#e4572e';
      ctx.beginPath(); ctx.arc(px, py, 3.4, 0, 6.29); ctx.fill();
    });
    const lon = Math.round(((rotY * 57.2958) % 360 + 360) % 360);
    readout.textContent = 'LON ' + String(lon).padStart(3, '0') + '°';
  };
  if (REDUCED) { draw(0); return; }
  return loop(el, t => {
    if (!dragging) {
      velY += (0.0035 - velY) * 0.02;
      velX *= 0.94;
      rotY += velY;
      const tiltTarget = p.inside ? 0.32 + (p.y - 0.5) * 0.5 : 0.32;
      rotX = clamp(rotX + velX + (tiltTarget - rotX) * 0.03, -1.1, 1.1);
    }
    draw(t);
  });
}
};

/* Init every stage inside a scope; re-init cleans up the previous run so
   filter/search re-renders and the detail dialog never leak listeners. */
const scopeCleanups = new WeakMap();
window.initMotionDemos = function (scope) {
  if (!scope) return;
  const prev = scopeCleanups.get(scope);
  if (prev) prev.forEach(fn => { try { fn(); } catch { /* already gone */ } });
  const cleanups = [];
  scope.querySelectorAll('[data-motion]').forEach(el => {
    const init = inits[el.dataset.motion];
    if (!init) return;
    try {
      const cleanup = init(el);
      if (typeof cleanup === 'function') cleanups.push(cleanup);
    } catch (err) {
      el.classList.add('stage-error');
    }
  });
  scopeCleanups.set(scope, cleanups);
};
window.initPremiumMotion = () => window.initMotionDemos(document.querySelector('#demoGrid'));

updateCounts();
renderDemos();

/* ===== harvest batch 2026-12-13: demos 22–31 =====
   Inspiration references: Hover States, Scrolltide Components/Shaders,
   CTA Gallery, Awwwards (effect & structure only — original code). */
demos.push(
{
  id: '22', title: 'Fuzzy Focus Type', category: 'type', tag: 'TYPE / FOCUS', source: 'Hover States',
  desc: '毛茸茸的排版：字母默认模糊成团，指针靠近处逐字变锐利，焦点带弹簧滞后。',
  effect: '灵感来源：Hover States（softlabor.biz 的 fuzzy typography 交互）。原创实现：每字按与焦点距离映射 blur / 不透明度 / 字重感，焦点弹簧跟随指针，静置时自动扫读；触屏拖拽同样聚焦。',
  preview: `<div class="stage fuzzy-stage" data-motion="fuzzy">
    <div class="fuzzy-line" data-text="SOFT WORDS"></div>
    <div class="fuzzy-line" data-text="SHARP FOCUS"></div>
    <div class="fuzzy-sub">MOVE TO FOCUS — AKA.CRISTI</div>
  </div>`,
  code: '// Per-letter blur from distance to a spring-lagged focus point.\nblur = clamp(dist * 26 - 2, 0, 11); letter.style.filter = `blur(${blur}px)`;'
},
{
  id: '23', title: 'Fullscreen Progress Carousel', category: 'carousel', tag: 'CAROUSEL / DIAL', source: 'Hover States',
  desc: '机械旋钮轮播：拖拽旋转表盘逐格 tick 切换项目，松手弹簧吸附到刻度。',
  effect: '灵感来源：Hover States（anygivenmoment.co 的 dial navigation）。原创实现：角度驱动刻度高亮与中心项目名，拖拽带惯性、吸附带过冲，方向键可达，tick 时刻度闪绿。',
  preview: `<div class="stage dial-stage" data-motion="dial" tabindex="0" role="region" aria-label="旋钮轮播，拖拽或用左右方向键切换">
    <div class="dial-wrap"><div class="dial-pointer"></div><div class="dial-ring"></div>
    <div class="dial-center"><span>PROJECT</span><b>FORM</b><span class="dial-count">1 / 6</span></div></div>
    <span class="stage-hint">DRAG THE DIAL ↻</span>
  </div>`,
  code: '// Angle -> index; spring snap to nearest detent on release.\nangle += vel; vel *= 0.92; snap = Math.round(angle / step) * step;'
},
{
  id: '24', title: 'Pressable Key CTA', category: 'hover', tag: 'CTA / KEYCAP', source: 'Scrolltide Components',
  desc: '机械键帽 CTA：按下有真实行程与触底感，松手弹簧回弹过冲，带计数与涟漪。',
  effect: '灵感来源：Scrolltide Components（"a key that presses" 单组件形态）。原创实现：键帽行程映射阴影高度与投影模糊，弹簧物理回弹，键盘 Enter / 空格同样触发，按压计数与涟漪环反馈。',
  preview: `<div class="stage key-stage" data-motion="keycap">
    <div class="key-base"><div class="key-shadow"></div><div class="key-ring"></div>
    <button type="button" class="key-cap">START →<small>PRESS THE KEY</small></button></div>
    <div class="key-count" aria-live="polite">PRESSES · 0</div>
  </div>`,
  code: '// Travel drives shadow depth; spring overshoot on release.\ny += (target - y) * 0.35; cap.style.boxShadow = `0 ${14 - y}px 0 #b9b3a2`;'
},
{
  id: '25', title: 'Halftone Shader', category: 'depth', tag: 'SHADER / HALFTONE', source: 'Scrolltide Shaders',
  desc: '印刷网点着色器：WebGL 半调圆点随流场涨缩，指针处网点被推开成光晕。',
  effect: '灵感来源：Scrolltide Shaders（首屏着色器背景形态）。原创实现：fragment shader 网格圆点半径由 fbm 流场 + 指针距离驱动，离屏暂停、reduced-motion 静帧、无 WebGL 时渐变兜底。',
  preview: `<div class="stage halftone-stage" data-motion="halftone">
    <canvas class="halftone-canvas" aria-label="半调网点着色器，移动指针推开网点"></canvas>
    <div class="halftone-copy"><span>AKA.CRISTI — PRINT / SCREEN</span><b>HALF<br>TONE</b></div>
    <span class="stage-hint">MOVE THROUGH THE DOTS</span>
  </div>`,
  code: '// Dot radius from fbm field + pointer repulsion.\nfloat r = 0.32 + 0.3 * fbm(cell * 0.35 + t) - pointerGlow;'
},
{
  id: '26', title: 'Scatter to List', category: 'depth', tag: 'LAYOUT / SPRING', source: 'Hover States',
  desc: '散落卡片一键归列：作品集从桌面散堆弹簧排成整齐列表，再散回去。',
  effect: '灵感来源：Hover States（tiger.exposed 的 scattered stacks → orderly list）。原创实现：每张卡独立弹簧追随目标位姿（位置 / 旋转 / 缩放），错峰延迟制造级联；按钮与点击舞台均可切换，键盘可达。',
  preview: `<div class="stage scatter-stage" data-motion="scatter">
    <button type="button" class="stage-btn scatter-btn">排成列表 →</button>
  </div>`,
  code: '// Per-card spring toward pose targets with stagger delay.\nx += (tx - x) * 0.09; rot += (trot - rot) * 0.09;'
},
{
  id: '27', title: 'Circular Text Ring', category: 'type', tag: 'TYPE / ROTATION', source: 'Hover States',
  desc: '环形文字徽章：拖拽甩动旋转带惯性摩擦，转速决定中心项目切换。',
  effect: '灵感来源：Hover States（ballet-de-marseille 的 circular looping 3D title）。原创实现：SVG textPath 环字，拖拽角速度采样 + 摩擦衰减，中心圆随角度扇区切换项目与配色，静置慢速自转。',
  preview: `<div class="stage ring-stage" data-motion="ring">
    <div class="ring-wrap" role="region" aria-label="环形文字，拖拽旋转">
      <svg class="ring-svg" viewBox="0 0 300 300" aria-hidden="true"><defs><path id="ringPath" d="M150,150 m-118,0 a118,118 0 1,1 236,0 a118,118 0 1,1 -236,0"/></defs><text><textPath href="#ringPath">AKA.CRISTI · MOTION ARCHIVE · DESIGN IN MOTION · </textPath></text></svg>
      <div class="ring-core"><span>NOW</span><b>FORM</b></div>
    </div>
    <span class="stage-hint">DRAG TO SPIN ↻</span>
  </div>`,
  code: '// Angular velocity with friction; sector from total angle.\nvel *= 0.955; angle += vel; sector = floor(mod(angle,360)/90);'
},
{
  id: '28', title: 'Sticky CTA Bar', category: 'hover', tag: 'CTA / STICKY', source: 'CTA Gallery',
  desc: '吸底转化条：页面滚动到深处，价格条从胶囊弹簧展开，点击进入成功态。',
  effect: '灵感来源：CTA Gallery（吸底 CTA 布局形态）。原创实现：指针纵向位置模拟阅读深度，内容上移、CTA 条以弹簧形变入场并展开价格；按钮点击切换为已加入状态，触屏拖拽同样 scrub。',
  preview: `<div class="stage sticky-stage" data-motion="stickycta">
    <div class="sticky-page"><h4>Design that<br>moves people.</h4><p>品牌、摄影与交互动效，一次交付完整视觉系统。</p>
    <div class="sticky-lines"><i style="width:92%"></i><i style="width:78%"></i><i style="width:86%"></i><i style="width:64%"></i><i style="width:88%"></i><i style="width:72%"></i></div></div>
    <div class="sticky-bar"><span class="price">FROM <b>$1,200</b></span><button type="button">开始合作 →</button></div>
    <span class="stage-hint">MOVE ↕ TO SCROLL</span>
  </div>`,
  code: '// Scroll depth -> spring morph pill to full CTA bar.\nbar.style.transform = `translate(-50%, ${(1-p)*90}px) scale(${0.8+p*0.2})`;'
},
{
  id: '29', title: 'Elastic Nav Pill', category: 'nav', tag: 'NAV / ELASTIC', source: 'Hover States',
  desc: '弹性导航丸：指示丸追赶悬停项时拉伸挤压，速度越快形变越夸张。',
  effect: '灵感来源：Hover States（muda.co 的 scroll-reactive stretch & squeeze menu）。原创实现：指示丸位置 / 宽度双弹簧，速度映射 scaleX 拉伸与 scaleY 挤压；悬停、点击、键盘焦点均可驱动，下方标题同步切换。',
  preview: `<div class="stage elastic-stage" data-motion="elasticnav">
    <nav class="elastic-nav" aria-label="弹性导航演示"><div class="elastic-pill"></div>
    <button type="button" class="on">Work</button><button type="button">Studio</button><button type="button">Motion</button><button type="button">Contact</button></nav>
    <div class="elastic-copy"><span>SECTION</span><b>Work</b></div>
  </div>`,
  code: '// Pill spring; velocity stretches scaleX, squeezes scaleY.\nsx = 1 + clamp(abs(vx) * 0.004, 0, 0.45); sy = 2 - sx;'
},
{
  id: '30', title: 'Timeline Scrub Nav', category: 'scroll', tag: 'TIMELINE / SCRUB', source: 'Hover States',
  desc: '时间轴导航：拖动播放头在章节间擦洗，场景交叉淡化，时间码实时跳动。',
  effect: '灵感来源：Hover States（xk.studio 的 timeline nav with playtime）。原创实现：播放头位置映射总时长与章节，场景背景 / 标题交叉切换，播放按钮自动推进，拖拽带弹簧平滑，键盘方向键可达。',
  preview: `<div class="stage timeline-stage" data-motion="timeline" tabindex="0" role="region" aria-label="时间轴导航，拖动或用方向键擦洗">
    <div class="timeline-scene"><span>CHAPTER 01</span><b>OPENING</b></div>
    <div class="timeline-track"><div class="timeline-rail"></div><div class="timeline-fill"></div><div class="timeline-head"></div></div>
    <div class="timeline-meta"><button type="button" class="timeline-play">▶ PLAY</button><span class="timeline-time">00:00 / 01:20</span></div>
  </div>`,
  code: '// Playhead progress -> chapter, scene crossfade, timecode.\nchapter = floor(progress * chapters.length);'
},
{
  id: '31', title: 'Hover Preview List', category: 'hover', tag: 'LIST / PREVIEW', source: 'Awwwards',
  desc: '作品列表悬停预览：浮动预览卡带滞后与倾斜追随指针，逐行换图。',
  effect: '灵感来源：Awwwards（作品集列表悬停预览形态）。原创实现：预览卡双弹簧跟随（位置滞后 + 速度倾斜），行悬停时标题位移、卡片交叉换色；触屏点按行同样显示。',
  preview: `<div class="stage previewlist-stage" data-motion="previewlist">
    <div class="previewlist-rows">
      <button type="button" class="previewlist-row"><b>Editorial</b><span>2026 / BRAND</span></button>
      <button type="button" class="previewlist-row"><b>Kinetic</b><span>2026 / MOTION</span></button>
      <button type="button" class="previewlist-row"><b>Spatial</b><span>2025 / 3D</span></button>
      <button type="button" class="previewlist-row"><b>Archive</b><span>2025 / WEB</span></button>
    </div>
    <div class="previewlist-card"><b>Editorial</b></div>
  </div>`,
  code: '// Lagged preview card; tilt from horizontal velocity.\nx += (tx - x) * 0.11; rot = clamp(vx * 0.6, -14, 14);'
},
{
  id: '32', title: 'Glass Pill Nav', category: 'nav', tag: 'NAV / GLASS', source: 'Hover States',
  desc: '玻璃胶囊导航：选中胶囊弹性滑动，悬停预亮，滚动时收缩。',
  effect: '灵感来源：Hover States 导航形态。原创实现：胶囊指示器弹簧滑动到选中项，玻璃模糊底，键盘可达。',
  preview: `<div class="stage glassnav-stage" data-motion="glassnav"><nav class="glassnav"><i class="glassnav-pill"></i><button type="button" class="on">Home</button><button type="button">Work</button><button type="button">Studio</button><button type="button">Contact</button></nav><p class="glassnav-note">GLASS PILL NAVIGATION</p></div>`,
  code: '// Pill springs to active item offsetLeft/Width.'
},
{
  id: '34', title: 'Fullscreen Overlay Menu', category: 'nav', tag: 'NAV / OVERLAY', source: 'Awwwards / Hover States',
  desc: '全屏覆盖菜单：巨字链接错峰入场。',
  effect: '灵感来源：Awwwards / Hover States 导航与轮播形态。原创实现，键盘可达，reduced-motion 降级。',
  preview: `<div class="stage nc-stage nc-overlay open" data-motion="navx"><button type="button" class="nc-burger" aria-expanded="true">☰ MENU</button><div class="nc-links"><b>HOME</b><b>WORK</b><b>STUDIO</b></div></div>`,
  code: '// Original nav/carousel prototype.'
},
{
  id: '35', title: 'Circular Radial Menu', category: 'nav', tag: 'NAV / RADIAL', source: 'Awwwards / Hover States',
  desc: '圆形放射菜单：按钮展开扇形选项。',
  effect: '灵感来源：Awwwards / Hover States 导航与轮播形态。原创实现，键盘可达，reduced-motion 降级。',
  preview: `<div class="stage nc-stage nc-radial open" data-motion="navx"><div class="nc-wheel"><button type="button" aria-expanded="true">＋</button><span>↖</span><span>↑</span><span>↗</span><span>→</span></div></div>`,
  code: '// Original nav/carousel prototype.'
},
{
  id: '36', title: 'Bottom Dock Nav', category: 'nav', tag: 'NAV / DOCK', source: 'Awwwards / Hover States',
  desc: '底部 Dock 导航：悬停放大像 macOS。',
  effect: '灵感来源：Awwwards / Hover States 导航与轮播形态。原创实现，键盘可达，reduced-motion 降级。',
  preview: `<div class="stage nc-stage nc-dock" data-motion="navx"><div class="nc-dockbar"><button type="button">⌂</button><button type="button">▦</button><button type="button">✉</button><button type="button">⚙</button></div></div>`,
  code: '// Original nav/carousel prototype.'
},
{
  id: '37', title: 'Sidebar Drawer Nav', category: 'nav', tag: 'NAV / DRAWER', source: 'Awwwards / Hover States',
  desc: '侧边抽屉导航：滑入面板带遮罩。',
  effect: '灵感来源：Awwwards / Hover States 导航与轮播形态。原创实现，键盘可达，reduced-motion 降级。',
  preview: `<div class="stage nc-stage nc-drawer open" data-motion="navx"><aside class="nc-side"><b>AKA</b><button type="button">首页</button><button type="button">案例</button><button type="button">预约</button></aside><div class="nc-main"><button type="button" class="nc-drawer-toggle" aria-expanded="true">☰</button> CONTENT</div></div>`,
  code: '// Original nav/carousel prototype.'
},
{
  id: '38', title: 'Breadcrumb Trail Nav', category: 'nav', tag: 'NAV / BREADCRUMB', source: 'Awwwards / Hover States',
  desc: '面包屑轨迹导航：路径逐级点亮。',
  effect: '灵感来源：Awwwards / Hover States 导航与轮播形态。原创实现，键盘可达，reduced-motion 降级。',
  preview: `<div class="stage nc-stage nc-crumb" data-motion="navx"><nav class="nc-trail"><button type="button">首页</button>›<button type="button">改装</button>›<button type="button" class="on">M3 案例</button></nav></div>`,
  code: '// Original nav/carousel prototype.'
},
{
  id: '39', title: 'Fullscreen Mask Carousel', category: 'carousel', tag: 'CAROUSEL / MASK', source: 'Awwwards / Hover States',
  desc: '全屏响应式轮播：黑罩拉下、新图升起，左右箭头切换。',
  effect: '灵感来源：Awwwards / Hover States 导航与轮播形态。原创实现：三张全屏黑红画面自动轮换，箭头手动切换，悬停暂停，reduced-motion 时不自动播放。',
  preview: `<div class="stage nc-stage nc-full" data-motion="carx"><div class="nc-slide on">FULLSCREEN<br>MASK</div><div class="nc-slide nc-slide-red">MASK<br>RISE 02</div><div class="nc-slide">BLACK / RED<br>03</div><div class="nc-ctl"><button type="button" data-dir="-1" aria-label="上一张">←</button><span class="nc-count">01 / 03</span><button type="button" data-dir="1" aria-label="下一张">→</button></div></div>`,
  code: '// Original nav/carousel prototype.'
},
{
  id: '40', title: 'Fullscreen Split Carousel', category: 'carousel', tag: 'CAROUSEL / SPLIT', source: 'Awwwards / Hover States',
  desc: '全屏响应式轮播：左右分屏推拉切换。',
  effect: '灵感来源：Awwwards / Hover States 导航与轮播形态。原创实现：三组左右半屏以相反方向推拉换场，自动轮换加箭头切换，悬停暂停，reduced-motion 时不自动播放。',
  preview: `<div class="stage nc-stage nc-split" data-motion="carx"><div class="nc-pair on"><div class="nc-half l">SPLIT</div><div class="nc-half r">SCREEN</div></div><div class="nc-pair"><div class="nc-half l">PUSH</div><div class="nc-half r">PULL 02</div></div><div class="nc-pair"><div class="nc-half l">BLACK</div><div class="nc-half r">RED 03</div></div><div class="nc-ctl"><button type="button" data-dir="-1" aria-label="上一张">←</button><span class="nc-count">01 / 03</span><button type="button" data-dir="1" aria-label="下一张">→</button></div></div>`,
  code: '// Original nav/carousel prototype.'
},
{
  id: '43', title: 'Fullscreen Parallax Carousel', category: 'carousel', tag: 'CAROUSEL / PARALLAX', source: 'Awwwards / Hover States',
  desc: '全屏响应式轮播：前景背景视差滑动。',
  effect: '灵感来源：Awwwards / Hover States 导航与轮播形态。原创实现：背景大字与前景标签以不同速度反向滑动换场，自动轮换加箭头切换，悬停暂停，reduced-motion 时不自动播放。',
  preview: `<div class="stage nc-stage nc-para" data-motion="carx"><div class="nc-pslide on"><div class="nc-layer back">PARALLAX</div><div class="nc-layer front">foreground 01 →</div></div><div class="nc-pslide"><div class="nc-layer back">DEPTH 02</div><div class="nc-layer front">foreground 02 →</div></div><div class="nc-pslide"><div class="nc-layer back">MOTION 03</div><div class="nc-layer front">foreground 03 →</div></div><div class="nc-ctl"><button type="button" data-dir="-1" aria-label="上一张">←</button><span class="nc-count">01 / 03</span><button type="button" data-dir="1" aria-label="下一张">→</button></div></div>`,
  code: '// Original nav/carousel prototype.'
},
{
  id: '44', title: 'Corner Menu Nav', category: 'nav', tag: 'NAV / CORNER', source: 'Awwwards / Hover States',
  desc: '角落菜单展开导航。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-overlay" data-motion="carx"><div class="nc-slide on">CORNER MENU NAV</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '45', title: 'Tab Bar Nav', category: 'nav', tag: 'NAV / TAB', source: 'Awwwards / Hover States',
  desc: '底部标签栏导航。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-dock" data-motion="carx"><div class="nc-slide on">TAB BAR NAV</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '46', title: 'Search Expand Nav', category: 'nav', tag: 'NAV / SEARCH', source: 'Awwwards / Hover States',
  desc: '搜索框展开导航。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-crumb" data-motion="carx"><div class="nc-slide on">SEARCH EXPAND NAV</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '47', title: 'Language Switch Nav', category: 'nav', tag: 'NAV / LANG', source: 'Awwwards / Hover States',
  desc: '语言切换导航。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-crumb" data-motion="carx"><div class="nc-slide on">LANGUAGE SWITCH NAV</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '48', title: 'Avatar Menu Nav', category: 'nav', tag: 'NAV / AVATAR', source: 'Awwwards / Hover States',
  desc: '头像下拉菜单导航。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-drawer" data-motion="carx"><div class="nc-slide on">AVATAR MENU NAV</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '49', title: 'Fullscreen Fade Carousel', category: 'carousel', tag: 'CAROUSEL / FADE', source: 'Awwwards / Hover States',
  desc: '全屏淡入淡出轮播，统一黑红。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-full" data-motion="carx"><div class="nc-slide on">FULLSCREEN FADE CAROUSEL</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '50', title: 'Fullscreen Slide Carousel', category: 'carousel', tag: 'CAROUSEL / SLIDE', source: 'Awwwards / Hover States',
  desc: '全屏横滑轮播，统一黑红。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-split" data-motion="carx"><div class="nc-slide on">FULLSCREEN SLIDE CAROUSEL</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '51', title: 'Fullscreen Zoom Carousel', category: 'carousel', tag: 'CAROUSEL / ZOOM', source: 'Awwwards / Hover States',
  desc: '全屏缩放轮播，统一黑红。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-ken" data-motion="carx"><div class="nc-slide on">FULLSCREEN ZOOM CAROUSEL</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '52', title: 'Fullscreen Wipe Carousel', category: 'carousel', tag: 'CAROUSEL / WIPE', source: 'Awwwards / Hover States',
  desc: '全屏擦除轮播，统一黑红。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-prog" data-motion="carx"><div class="nc-slide on">FULLSCREEN WIPE CAROUSEL</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '53', title: 'Fullscreen Cube Carousel', category: 'carousel', tag: 'CAROUSEL / CUBE', source: 'Awwwards / Hover States',
  desc: '全屏立方翻转轮播，统一黑红。',
  effect: '参考来源形态，原创实现，键盘可达。',
  preview: `<div class="stage nc-stage nc-para" data-motion="carx"><div class="nc-slide on">FULLSCREEN CUBE CAROUSEL</div><div class="nc-slide">02</div><div class="nc-slide">03</div><span class="nc-arrow">← →</span></div>`,
  code: '// Original prototype.'
},
{
  id: '54', title: 'Ink Wipe Loading', category: 'loading', tag: 'LOADING', source: 'Awwwards / Hover States',
  desc: '网页 Loading 效果，统一黑红。',
  effect: '参考来源形态，原创实现。',
  preview: `<div class="stage ld ld-ink"><span>AKA.CRISTI</span><i></i></div>`,
  code: '// Loading prototype.'
},
{
  id: '55', title: 'Progress Bar Loading', category: 'loading', tag: 'LOADING', source: 'Awwwards / Hover States',
  desc: '网页 Loading 效果，统一黑红。',
  effect: '参考来源形态，原创实现。',
  preview: `<div class="stage ld ld-bar"><span>LOADING</span><div><i></i></div></div>`,
  code: '// Loading prototype.'
},
{
  id: '56', title: 'Percentage Counter Loading', category: 'loading', tag: 'LOADING', source: 'Awwwards / Hover States',
  desc: '网页 Loading 效果，统一黑红。',
  effect: '参考来源形态，原创实现。',
  preview: `<div class="stage ld ld-pct"><b>68%</b><span>LOADING</span></div>`,
  code: '// Loading prototype.'
},
{
  id: '57', title: 'Logo Draw Loading', category: 'loading', tag: 'LOADING', source: 'Awwwards / Hover States',
  desc: '网页 Loading 效果，统一黑红。',
  effect: '参考来源形态，原创实现。',
  preview: `<div class="stage ld ld-logo"><b>AKA<span>.</span></b><i></i></div>`,
  code: '// Loading prototype.'
},
{
  id: '58', title: 'Skeleton Shimmer Loading', category: 'loading', tag: 'LOADING', source: 'Awwwards / Hover States',
  desc: '网页 Loading 效果，统一黑红。',
  effect: '参考来源形态，原创实现。',
  preview: `<div class="stage ld ld-skel"><i></i><i></i><i></i></div>`,
  code: '// Loading prototype.'
},
{
  id: '59', title: 'Dot Pulse Loading', category: 'loading', tag: 'LOADING', source: 'Awwwards / Hover States',
  desc: '网页 Loading 效果，统一黑红。',
  effect: '参考来源形态，原创实现。',
  preview: `<div class="stage ld ld-dots"><i></i><i></i><i></i></div>`,
  code: '// Loading prototype.'
},
{
  id: '60', title: 'Ring Spinner Loading', category: 'loading', tag: 'LOADING', source: 'Awwwards / Hover States',
  desc: '网页 Loading 效果，统一黑红。',
  effect: '参考来源形态，原创实现。',
  preview: `<div class="stage ld ld-ring"><i></i></div>`,
  code: '// Loading prototype.'
},
{
  id: '61', title: 'Curtain Reveal Loading', category: 'loading', tag: 'LOADING', source: 'Awwwards / Hover States',
  desc: '网页 Loading 效果，统一黑红。',
  effect: '参考来源形态，原创实现。',
  preview: `<div class="stage ld ld-curtain"><i class="l"></i><i class="r"></i><span>ENTER</span></div>`,
  code: '// Loading prototype.'
},
{
  id: '64', title: 'Canvas Particle Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"particle"><canvas class="ld-canvas" width="400" height="260"></canvas><span>CANVAS PARTICLE LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '65', title: 'WebGL Shader Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"shader"><canvas class="ld-canvas" width="400" height="260"></canvas><span>WEBGL SHADER LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '66', title: 'GSAP Timeline Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"timeline"><canvas class="ld-canvas" width="400" height="260"></canvas><span>GSAP TIMELINE LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '67', title: 'SVG Path Morph Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"morph"><canvas class="ld-canvas" width="400" height="260"></canvas><span>SVG PATH MORPH LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '68', title: 'Three.js Orbit Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"orbit"><canvas class="ld-canvas" width="400" height="260"></canvas><span>THREE.JS ORBIT LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '69', title: 'Matrix Rain Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"matrix"><canvas class="ld-canvas" width="400" height="260"></canvas><span>MATRIX RAIN LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '70', title: 'Audio Wave Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"wave"><canvas class="ld-canvas" width="400" height="260"></canvas><span>AUDIO WAVE LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '71', title: 'DNA Helix Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"dna"><canvas class="ld-canvas" width="400" height="260"></canvas><span>DNA HELIX LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '72', title: 'Orbit Rings Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"rings"><canvas class="ld-canvas" width="400" height="260"></canvas><span>ORBIT RINGS LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
},
{
  id: '73', title: 'Liquid Blob Loading', category: 'loading', tag: 'LOADING / JS', source: 'Codrops / GSAP',
  desc: 'JS 炫酷 Loading 效果。',
  effect: '参考 Codrops / GSAP 形态，原创实现。',
  preview: `<div class="stage ld ld-cool" data-motion="coolload" data-mode=\"blob"><canvas class="ld-canvas" width="400" height="260"></canvas><span>LIQUID BLOB LOADING</span></div>`,
  code: '// Canvas/JS loading prototype.'
}
);

Object.assign(inits, {
coolload(el){
  const c=el.querySelector('canvas'); if(!c) return;
  const x=c.getContext('2d'), mode=el.dataset.mode||'particle'; let t=0,raf;
  const draw=()=>{t+=0.04;x.fillStyle='#060608';x.fillRect(0,0,400,260);
    if(mode==='matrix'){x.fillStyle='#7CFC9A';x.font='16px monospace';for(let i=0;i<24;i++){x.fillText(String.fromCharCode(0x30A0+((i*7+Math.floor(t*10))%40)),i*17,((t*90+i*47)%300));}}
    else if(mode==='wave'){for(let i=0;i<28;i++){const h=30+70*Math.abs(Math.sin(t+i*0.5));x.fillStyle=i%4?'#fafaf8':'#c8102e';x.fillRect(40+i*12,130-h/2,7,h);}}
    else if(mode==='dna'){for(let i=0;i<40;i++){const y=20+i*6,a=t+i*0.35;x.fillStyle='#fafaf8';x.beginPath();x.arc(200+Math.cos(a)*70,y,4,0,7);x.fill();x.fillStyle='#c8102e';x.beginPath();x.arc(200-Math.cos(a)*70,y,4,0,7);x.fill();}}
    else if(mode==='rings'||mode==='orbit'){for(let r=0;r<4;r++){x.strokeStyle=r?'#fafaf8':'#c8102e';x.beginPath();x.ellipse(200,130,50+r*28,22+r*13,t*(r%2?-.4:.4),0,7);x.stroke();}}
    else if(mode==='blob'||mode==='morph'){x.fillStyle='#c8102e';x.beginPath();for(let i=0;i<=40;i++){const a=i/40*Math.PI*2,r=72+22*Math.sin(a*3+t*2);const px=200+Math.cos(a)*r,py=130+Math.sin(a)*r*0.75;i?x.lineTo(px,py):x.moveTo(px,py);}x.fill();}
    else if(mode==='shader'){for(let i=0;i<400;i+=8)for(let j=0;j<260;j+=8){const v=Math.sin(i*0.03+t)*Math.cos(j*0.03-t);x.fillStyle=v>0.4?'#c8102e':v>0?'#3355aa':'#111';x.fillRect(i,j,8,8);}}
    else if(mode==='timeline'){x.fillStyle='#333';x.fillRect(40,124,320,8);x.fillStyle='#c8102e';x.fillRect(40,124,320*((t*0.25)%1),8);x.fillStyle='#fafaf8';x.font='bold 28px sans-serif';x.fillText(Math.floor(((t*0.25)%1)*100)+'%',175,100);}
    else if(mode==='balls'){for(let i=0;i<18;i++){const y=210-Math.abs(Math.sin(t*2+i))*140;x.fillStyle=i%3?'#fafaf8':'#c8102e';x.beginPath();x.arc(40+i*20,y,10,0,7);x.fill();}}
    else if(mode==='trail'){for(let i=0;i<60;i++){x.fillStyle='hsl('+(i*6+t*60)+',90%,60%)';x.beginPath();x.arc(200+Math.cos(t+i*0.12)*140,130+Math.sin(t*1.3+i*0.12)*70,5,0,7);x.fill();}}
    else if(mode==='kaleido'){for(let i=0;i<24;i++){const a=i/24*Math.PI*2+t*0.3;x.strokeStyle=i%2?'#c8102e':'#fafaf8';x.beginPath();x.moveTo(200,130);x.lineTo(200+Math.cos(a)*110,130+Math.sin(a)*110);x.stroke();}}
    else if(mode==='pendulum'){for(let i=0;i<16;i++){const a=Math.sin(t*2+i*0.4)*0.7;x.strokeStyle='#888';x.beginPath();x.moveTo(50+i*20,20);x.lineTo(50+i*20+Math.sin(a)*90,20+Math.cos(a)*150);x.stroke();x.fillStyle='#c8102e';x.beginPath();x.arc(50+i*20+Math.sin(a)*90,20+Math.cos(a)*150,7,0,7);x.fill();}}
    else if(mode==='glitch'){x.fillStyle='#fafaf8';x.font='bold 54px sans-serif';for(let i=0;i<8;i++)x.fillText('LOADING',70+Math.random()*20-10,60+i*26);}
    else if(mode==='tilt'||mode==='stack'||mode==='zoomfocus'){for(let i=0;i<5;i++){const k=(i+Math.floor(t))%5;x.fillStyle=k?'#222':'#c8102e';x.fillRect(70+k*45,60+k*12,180,120);x.fillStyle='#fff';x.font='bold 24px sans-serif';x.fillText('M'+(k+1),90+k*45,110+k*12);}}
    else if(mode==='orbitc'){for(let i=0;i<6;i++){const a=t+i*Math.PI/3;x.fillStyle=i?'#333':'#c8102e';x.fillRect(175+Math.cos(a)*130,105+Math.sin(a)*55,50,50);}}
    else if(mode==='marquee'){x.font='bold 42px sans-serif';for(let i=0;i<6;i++){x.fillStyle=i%2?'#fafaf8':'#c8102e';x.fillText('AKA.CRISTI ',((i*220-t*120)%900)-200,140);}}
    else{for(let i=0;i<70;i++){const a=t+i*0.35,r=30+70*Math.sin(t+i*0.2);x.fillStyle=i%5?'#fafaf8':'#c8102e';x.beginPath();x.arc(200+Math.cos(a)*r*1.4,130+Math.sin(a)*r*0.55,2.5,0,7);x.fill();}}
    raf=requestAnimationFrame(draw);};
  draw(); return ()=>cancelAnimationFrame(raf);
},

navx(el){
  const toggle=el.querySelector('.nc-burger,.nc-wheel button,.nc-drawer-toggle');
  if(toggle){toggle.onclick=()=>{const open=el.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));};return;}
  const bs=[...el.querySelectorAll('button')];
  bs.forEach((b,i)=>b.onclick=()=>bs.forEach((x,j)=>x.classList.toggle('on',i===j)));
  if(bs.length&&!bs.some(b=>b.classList.contains('on')))bs[0].classList.add('on');
},
carx(el){
  const slides=[...el.querySelectorAll('.nc-slide,.nc-pair,.nc-pslide')];
  const count=el.querySelector('.nc-count');
  if(!slides.length)return;
  let i=Math.max(0,slides.findIndex(s=>s.classList.contains('on'))),timer=null;
  const show=()=>{slides.forEach((s,j)=>s.classList.toggle('on',i===j));if(count)count.textContent=String(i+1).padStart(2,'0')+' / '+String(slides.length).padStart(2,'0');};
  const go=d=>{i=(i+d+slides.length)%slides.length;show();};
  el.querySelectorAll('[data-dir]').forEach(b=>b.onclick=()=>{go(Number(b.dataset.dir));restart();});
  const reduced=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const restart=()=>{if(timer)clearInterval(timer);timer=reduced?null:setInterval(()=>go(1),3200);};
  el.addEventListener('pointerenter',()=>{if(timer)clearInterval(timer);});
  el.addEventListener('pointerleave',restart);
  el.addEventListener('focusin',()=>{if(timer)clearInterval(timer);});
  el.addEventListener('focusout',restart);
  show();restart();
},

glassnav(el){
  const pill=el.querySelector('.glassnav-pill'), btns=[...el.querySelectorAll('button')];
  const move=b=>{pill.style.left=b.offsetLeft+'px';pill.style.width=b.offsetWidth+'px';};
  btns.forEach(b=>b.onclick=()=>{btns.forEach(x=>x.classList.toggle('on',x===b));move(b);});
  requestAnimationFrame(()=>move(btns[0]));
},
maskcar(el){
  const slides=[...el.querySelectorAll('.maskcar-slide')], mask=el.querySelector('.maskcar-mask'), label=el.querySelector('.maskcar-ctl span');
  let i=0,busy=false;
  el.querySelectorAll('[data-dir]').forEach(b=>b.onclick=()=>{
    if(busy)return;busy=true;mask.classList.add('down');
    setTimeout(()=>{slides[i].classList.remove('on');i=(i+Number(b.dataset.dir)+slides.length)%slides.length;slides[i].classList.add('on');label.textContent=String(i+1).padStart(2,'0')+' / 03';mask.classList.remove('down');setTimeout(()=>busy=false,450);},420);
  });
},


fuzzy(el) {
  const lines = [...el.querySelectorAll('.fuzzy-line')];
  const letters = [];
  lines.forEach(line => {
    line.textContent = '';
    [...line.dataset.text].forEach(ch => {
      const s = document.createElement('span');
      s.textContent = ch === ' ' ? '\u00a0' : ch;
      line.appendChild(s); letters.push(s);
    });
  });
  const p = pointer(el);
  let fx = 0.5, fy = 0.5;
  const apply = () => {
    const r = el.getBoundingClientRect();
    letters.forEach(s => {
      const b = s.getBoundingClientRect();
      const cx = (b.left + b.width / 2 - r.left) / r.width;
      const cy = (b.top + b.height / 2 - r.top) / r.height;
      const d = Math.hypot(cx - fx, (cy - fy) * 1.6);
      const blur = clamp(d * 30 - 1.5, 0, 11);
      s.style.filter = blur > 0.2 ? `blur(${blur.toFixed(1)}px)` : '';
      s.style.opacity = (1 - clamp(d * 1.5, 0, 0.55)).toFixed(2);
    });
  };
  if (REDUCED) { fx = 0.5; fy = 0.5; apply(); return; }
  return loop(el, t => {
    const tx = p.inside ? p.x : 0.5 + Math.sin(t * 0.00045) * 0.34;
    const ty = p.inside ? p.y : 0.5 + Math.cos(t * 0.0006) * 0.22;
    fx += (tx - fx) * 0.08; fy += (ty - fy) * 0.08;
    apply();
  });
},

dial(el) {
  const ring = el.querySelector('.dial-ring');
  const name = el.querySelector('.dial-center b');
  const count = el.querySelector('.dial-count');
  const projects = ['FORM', 'FEEL', 'FLOW', 'FOCUS', 'FIELD', 'FRAME'];
  const step = 360 / projects.length;
  const ticks = [];
  for (let i = 0; i < 60; i++) {
    const t = document.createElement('i');
    t.className = 'dial-tick' + (i % 10 === 0 ? ' major' : '');
    ticks.push(t); ring.appendChild(t);
  }
  let angle = 0, vel = 0, dragging = false, lastA = 0, shown = -1;
  const centerAngle = e => {
    const r = ring.getBoundingClientRect();
    return Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)) * 180 / Math.PI;
  };
  ring.addEventListener('pointerdown', e => { dragging = true; vel = 0; lastA = centerAngle(e); ring.setPointerCapture(e.pointerId); });
  ring.addEventListener('pointermove', e => {
    if (!dragging) return;
    const a = centerAngle(e);
    let d = a - lastA;
    if (d > 180) d -= 360; if (d < -180) d += 360;
    angle += d; vel = d; lastA = a;
  });
  const release = () => { dragging = false; };
  ring.addEventListener('pointerup', release);
  ring.addEventListener('pointercancel', release);
  el.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') { angle = Math.round(angle / step) * step + step; }
    if (e.key === 'ArrowLeft') { angle = Math.round(angle / step) * step - step; }
  });
  const draw = () => {
    const r = ring.getBoundingClientRect();
    const rad = r.width / 2 - 16;
    ticks.forEach((t, i) => {
      const a = (i * 6 + angle) * Math.PI / 180;
      t.style.transform = `translate(${Math.sin(a) * rad}px, ${-Math.cos(a) * rad}px) rotate(${i * 6 + angle}deg)`;
      const near = Math.abs(((i * 6 + angle) % 360 + 360) % 360);
      t.classList.toggle('on', near < 4 || near > 356);
    });
    const idx = ((Math.round(-angle / step) % projects.length) + projects.length) % projects.length;
    if (idx !== shown) { shown = idx; name.textContent = projects[idx]; count.textContent = (idx + 1) + ' / ' + projects.length; }
  };
  if (REDUCED) { draw(); return; }
  return loop(el, () => {
    if (!dragging) {
      angle += vel; vel *= 0.92;
      if (Math.abs(vel) < 0.6) {
        const snap = Math.round(angle / step) * step;
        angle += (snap - angle) * 0.14;
      }
    }
    draw();
  });
},

keycap(el) {
  const cap = el.querySelector('.key-cap');
  const shadow = el.querySelector('.key-shadow');
  const ringEl = el.querySelector('.key-ring');
  const count = el.querySelector('.key-count');
  let y = 0, v = 0, target = 0, presses = 0, ringT = 1;
  const press = () => {
    target = 12; presses++;
    count.textContent = 'PRESSES · ' + presses;
    ringT = 0;
  };
  const release = () => { target = 0; };
  cap.addEventListener('pointerdown', press);
  cap.addEventListener('pointerup', release);
  cap.addEventListener('pointerleave', release);
  cap.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) press(); });
  cap.addEventListener('keyup', release);
  if (REDUCED) return;
  return loop(el, () => {
    v += (target - y) * 0.32; v *= 0.62; y += v;
    const d = clamp(y, -3, 13);
    cap.style.transform = `translateY(${d.toFixed(1)}px)`;
    cap.style.boxShadow = `0 ${Math.max(2, 14 - d).toFixed(1)}px 0 #b9b3a2, 0 ${(22 - d * 0.7).toFixed(1)}px 34px rgba(10,10,10,.25), inset 0 2px 0 #fff`;
    shadow.style.opacity = (0.55 + d * 0.03).toFixed(2);
    if (ringT < 1) {
      ringT = Math.min(1, ringT + 0.045);
      const s = 1 + ringT * 3.4;
      ringEl.style.transform = `scale(${s.toFixed(2)})`;
      ringEl.style.opacity = (0.7 * (1 - ringT)).toFixed(2);
    }
  });
},

halftone(el) {
  const canvas = el.querySelector('.halftone-canvas');
  const gl = canvas.getContext('webgl', { antialias: false });
  if (!gl) { el.style.background = 'radial-gradient(circle at 30% 30%, #2e5c3f, #101410 70%)'; return; }
  const vs = 'attribute vec2 p; void main(){ gl_Position = vec4(p,0.,1.); }';
  const fs = `precision highp float;
    uniform vec2 uRes; uniform float uTime; uniform vec2 uPtr;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
    float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y); }
    float fbm(vec2 p){ float v = 0., a = .55;
      for(int i=0;i<4;i++){ v += a*noise(p); p = p*2.03 + 11.7; a *= .5; } return v; }
    void main(){
      vec2 uv = gl_FragCoord.xy / uRes;
      float aspect = uRes.x / uRes.y;
      vec2 grid = vec2(46. * aspect, 46.);
      vec2 cell = floor(uv * grid);
      vec2 f = fract(uv * grid) - .5;
      float field = fbm(cell * .16 + vec2(uTime*.07, -uTime*.045));
      vec2 pc = (cell + .5) / grid;
      float pd = distance(vec2(pc.x*aspect, pc.y), vec2(uPtr.x*aspect, uPtr.y));
      float glow = exp(-pd*pd*14.);
      float r = .08 + field*.34 + glow*.22;
      float d = length(f);
      float dotMask = smoothstep(r, r-.09, d);
      vec3 bg = mix(vec3(.05,.08,.06), vec3(.10,.16,.11), uv.y);
      vec3 ink = mix(vec3(.16,.45,.26), vec3(.62,.95,.72), field + glow*.6);
      gl_FragColor = vec4(mix(bg, ink, dotMask), 1.);
    }`;
  const compile = (type, src) => {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
  };
  const vsh = compile(gl.VERTEX_SHADER, vs), fsh = compile(gl.FRAGMENT_SHADER, fs);
  if (!vsh || !fsh) { el.style.background = 'radial-gradient(circle at 30% 30%, #2e5c3f, #101410 70%)'; return; }
  const prog = gl.createProgram();
  gl.attachShader(prog, vsh); gl.attachShader(prog, fsh); gl.linkProgram(prog); gl.useProgram(prog);
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'p');
  gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const uRes = gl.getUniformLocation(prog, 'uRes');
  const uTime = gl.getUniformLocation(prog, 'uTime');
  const uPtr = gl.getUniformLocation(prog, 'uPtr');
  const p = pointer(el);
  let px = 0.7, py = 0.65;
  const draw = t => {
    const r = el.getBoundingClientRect();
    const dpr = Math.min(devicePixelRatio || 1, 1.6);
    const w = Math.max(2, Math.round(r.width * dpr)), h = Math.max(2, Math.round(r.height * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); }
    px += ((p.inside ? p.x : 0.7) - px) * 0.07;
    py += ((p.inside ? 1 - p.y : 0.65) - py) * 0.07;
    gl.uniform2f(uRes, w, h);
    gl.uniform1f(uTime, REDUCED ? 4 : t * 0.001);
    gl.uniform2f(uPtr, px, py);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  };
  if (REDUCED) { draw(4000); return; }
  return loop(el, draw);
},

scatter(el) {
  const btn = el.querySelector('.scatter-btn');
  const items = [
    ['01', 'EDITORIAL', '#177245'], ['02', 'KINETIC', '#e4572e'],
    ['03', 'SPATIAL', '#274156'], ['04', 'ARCHIVE', '#8a3a34'],
    ['05', 'PORTRAIT', '#5c4a8a'], ['06', 'CAMPAIGN', '#0a0a0a']
  ];
  const scattered = [
    [4, 6, -9], [36, 2, 6], [66, 10, -5],
    [10, 44, 7], [42, 50, -8], [70, 42, 10]
  ];
  const cards = items.map(([num, label, bg], i) => {
    const c = document.createElement('article');
    c.className = 'scatter-card';
    c.style.background = bg;
    c.innerHTML = `<span>${num}</span><b>${label}</b>`;
    el.insertBefore(c, btn);
    return { el: c, x: scattered[i][0], y: scattered[i][1], rot: scattered[i][2], delay: i * 5 };
  });
  let listed = false, frame = 0, switchAt = 0;
  const targets = () => cards.map((c, i) => listed
    ? { x: 6 + (i % 3) * 31, y: 8 + Math.floor(i / 3) * 40, rot: 0 }
    : { x: scattered[i][0], y: scattered[i][1], rot: scattered[i][2] });
  const toggle = () => {
    listed = !listed; switchAt = frame;
    btn.textContent = listed ? '散回去 ↺' : '排成列表 →';
  };
  btn.addEventListener('click', e => { e.stopPropagation(); toggle(); });
  el.addEventListener('click', e => { if (e.target === el) toggle(); });
  const place = () => cards.forEach(c => {
    c.el.style.left = c.x + '%'; c.el.style.top = c.y + '%';
    c.el.style.transform = `rotate(${c.rot.toFixed(1)}deg)`;
  });
  place();
  if (REDUCED) return;
  return loop(el, () => {
    frame++;
    const tg = targets();
    cards.forEach((c, i) => {
      if (frame - switchAt < c.delay) return;
      c.x += (tg[i].x - c.x) * 0.085;
      c.y += (tg[i].y - c.y) * 0.085;
      c.rot += (tg[i].rot - c.rot) * 0.085;
    });
    place();
  });
},

ring(el) {
  const wrap = el.querySelector('.ring-wrap');
  const svg = el.querySelector('.ring-svg');
  const core = el.querySelector('.ring-core');
  const label = core.querySelector('b');
  const sectors = [['FORM', '#177245'], ['FEEL', '#e4572e'], ['FLOW', '#274156'], ['FOCUS', '#8a3a34']];
  let angle = 0, vel = 0.25, dragging = false, lastA = 0, shown = -1;
  const centerAngle = e => {
    const r = wrap.getBoundingClientRect();
    return Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)) * 180 / Math.PI;
  };
  wrap.addEventListener('pointerdown', e => { dragging = true; vel = 0; lastA = centerAngle(e); wrap.setPointerCapture(e.pointerId); });
  wrap.addEventListener('pointermove', e => {
    if (!dragging) return;
    const a = centerAngle(e);
    let d = a - lastA;
    if (d > 180) d -= 360; if (d < -180) d += 360;
    angle += d; vel = d; lastA = a;
  });
  const release = () => { dragging = false; };
  wrap.addEventListener('pointerup', release);
  wrap.addEventListener('pointercancel', release);
  const draw = () => {
    svg.style.transform = `rotate(${angle.toFixed(1)}deg)`;
    const idx = Math.floor((((angle % 360) + 360) % 360) / 90) % 4;
    if (idx !== shown) {
      shown = idx;
      label.textContent = sectors[idx][0];
      core.style.background = sectors[idx][1];
    }
  };
  draw();
  if (REDUCED) return;
  return loop(el, () => {
    if (!dragging) {
      angle += vel;
      vel *= 0.962;
      if (Math.abs(vel) < 0.25) vel += (0.25 - vel) * 0.01;
    }
    draw();
  });
},

stickycta(el) {
  const page = el.querySelector('.sticky-page');
  const bar = el.querySelector('.sticky-bar');
  const btn = bar.querySelector('button');
  const p = pointer(el);
  let prog = 0, joined = false;
  btn.addEventListener('click', () => {
    joined = !joined;
    btn.textContent = joined ? '已加入 ✓' : '开始合作 →';
  });
  if (REDUCED) {
    bar.style.transform = 'translate(-50%, 0) scale(1)';
    return;
  }
  return loop(el, t => {
    const target = p.inside ? clamp(p.y * 1.25 - 0.08, 0, 1) : 0.55 + Math.sin(t * 0.0006) * 0.45;
    prog += (target - prog) * 0.075;
    page.style.transform = `translateY(${(-prog * 46).toFixed(1)}px)`;
    const show = clamp((prog - 0.25) / 0.5, 0, 1);
    bar.style.opacity = show.toFixed(2);
    bar.style.transform = `translate(-50%, ${((1 - show) * 84).toFixed(1)}px) scale(${(0.78 + show * 0.22).toFixed(3)})`;
    bar.style.pointerEvents = show > 0.6 ? 'auto' : 'none';
  });
},

elasticnav(el) {
  const nav = el.querySelector('.elastic-nav');
  const pill = el.querySelector('.elastic-pill');
  const btns = [...nav.querySelectorAll('button')];
  const copy = el.querySelector('.elastic-copy b');
  let x = 6, w = 80, vx = 0, vw = 0, active = 0;
  const targetFor = i => ({ x: btns[i].offsetLeft, w: btns[i].offsetWidth });
  const setActive = i => {
    active = i;
    btns.forEach((b, j) => b.classList.toggle('on', j === i));
    copy.textContent = btns[i].textContent;
  };
  btns.forEach((b, i) => {
    b.addEventListener('pointerenter', () => setActive(i));
    b.addEventListener('focus', () => setActive(i));
    b.addEventListener('click', () => setActive(i));
  });
  const place = (sx, sy) => {
    pill.style.width = w.toFixed(1) + 'px';
    pill.style.transform = `translateX(${x.toFixed(1)}px) scale(${sx.toFixed(3)}, ${sy.toFixed(3)})`;
  };
  const init = targetFor(0); x = init.x; w = init.w; place(1, 1);
  if (REDUCED) {
    btns.forEach((b, i) => b.addEventListener('click', () => {
      const t = targetFor(i); x = t.x; w = t.w; place(1, 1);
    }));
    return;
  }
  return loop(el, () => {
    const t = targetFor(active);
    vx += (t.x - x) * 0.16; vx *= 0.72; x += vx;
    vw += (t.w - w) * 0.16; vw *= 0.72; w += vw;
    const sx = 1 + clamp(Math.abs(vx) * 0.006, 0, 0.5);
    place(sx, 2 - sx > 0.62 ? 2 - sx : 0.62);
  });
},

timeline(el) {
  const scene = el.querySelector('.timeline-scene');
  const chapterEl = scene.querySelector('span');
  const titleEl = scene.querySelector('b');
  const track = el.querySelector('.timeline-track');
  const fill = el.querySelector('.timeline-fill');
  const head = el.querySelector('.timeline-head');
  const timeEl = el.querySelector('.timeline-time');
  const playBtn = el.querySelector('.timeline-play');
  const chapters = [
    ['CHAPTER 01', 'OPENING', 'linear-gradient(140deg,#1d3a2a,#0f1f16)'],
    ['CHAPTER 02', 'TENSION', 'linear-gradient(140deg,#5c2320,#2b100e)'],
    ['CHAPTER 03', 'RELEASE', 'linear-gradient(140deg,#274156,#101c26)'],
    ['CHAPTER 04', 'FINALE', 'linear-gradient(140deg,#3a2f14,#1d1808)']
  ];
  chapters.forEach((_, i) => {
    const dot = document.createElement('i');
    dot.className = 'timeline-chapter';
    dot.style.left = (i / (chapters.length - 1) * 100) + '%';
    track.appendChild(dot);
  });
  const total = 80;
  let prog = 0.08, target = 0.08, playing = false, dragging = false, shown = -1;
  const fmt = s => String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(Math.floor(s % 60)).padStart(2, '0');
  const scrub = e => {
    const r = track.getBoundingClientRect();
    target = clamp((e.clientX - r.left) / r.width, 0, 1);
  };
  track.addEventListener('pointerdown', e => { dragging = true; playing = false; playBtn.textContent = '▶ PLAY'; scrub(e); track.setPointerCapture(e.pointerId); });
  track.addEventListener('pointermove', e => { if (dragging) scrub(e); });
  track.addEventListener('pointerup', () => { dragging = false; });
  track.addEventListener('pointercancel', () => { dragging = false; });
  playBtn.addEventListener('click', () => {
    playing = !playing;
    if (playing && target >= 0.999) target = 0;
    playBtn.textContent = playing ? '❚❚ PAUSE' : '▶ PLAY';
  });
  el.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') target = clamp(target + 0.05, 0, 1);
    if (e.key === 'ArrowLeft') target = clamp(target - 0.05, 0, 1);
  });
  const draw = () => {
    fill.style.width = (prog * 100).toFixed(1) + '%';
    head.style.left = (prog * 100).toFixed(1) + '%';
    timeEl.textContent = fmt(prog * total) + ' / ' + fmt(total);
    const idx = Math.min(chapters.length - 1, Math.floor(prog * chapters.length));
    if (idx !== shown) {
      shown = idx;
      chapterEl.textContent = chapters[idx][0];
      titleEl.textContent = chapters[idx][1];
      scene.style.background = chapters[idx][2];
    }
  };
  draw();
  if (REDUCED) return;
  let last = performance.now();
  return loop(el, t => {
    const dt = Math.min(50, t - last); last = t;
    if (playing) {
      target = clamp(target + dt / (total * 1000), 0, 1);
      if (target >= 1) { playing = false; playBtn.textContent = '↺ REPLAY'; }
    }
    prog += (target - prog) * (dragging ? 0.35 : 0.12);
    draw();
  });
},

previewlist(el) {
  const rows = [...el.querySelectorAll('.previewlist-row')];
  const card = el.querySelector('.previewlist-card');
  const cardLabel = card.querySelector('b');
  const looks = [
    ['Editorial', 'linear-gradient(140deg,#177245,#0d3d24)'],
    ['Kinetic', 'linear-gradient(140deg,#e4572e,#7a2a12)'],
    ['Spatial', 'linear-gradient(140deg,#274156,#0e1a24)'],
    ['Archive', 'linear-gradient(140deg,#8a3a34,#3d1714)']
  ];
  const p = pointer(el);
  let x = 0, y = 0, vx = 0, shown = -1, opacity = 0;
  const setRow = i => {
    rows.forEach((r, j) => r.classList.toggle('on', j === i));
    if (i >= 0 && i !== shown) {
      shown = i;
      cardLabel.textContent = looks[i][0];
      card.style.background = looks[i][1];
    }
  };
  rows.forEach((r, i) => {
    r.addEventListener('pointerenter', () => setRow(i));
    r.addEventListener('focus', () => setRow(i));
    r.addEventListener('click', () => setRow(i));
  });
  el.addEventListener('pointerleave', () => setRow(-1));
  if (REDUCED) {
    setRow(0);
    card.style.opacity = '1';
    card.style.transform = 'translate(125%, 24%) rotate(-3deg)';
    return;
  }
  return loop(el, () => {
    const r = el.getBoundingClientRect();
    const tx = p.px - r.width * 0.19, ty = p.py - r.height * 0.2;
    const prevX = x;
    x += (tx - x) * 0.11; y += (ty - y) * 0.11;
    vx = vx * 0.8 + (x - prevX) * 0.2;
    const targetO = shown >= 0 && p.inside ? 1 : 0;
    opacity += (targetO - opacity) * 0.14;
    const rot = clamp(vx * 0.55, -14, 14);
    const scale = 0.9 + opacity * 0.1;
    card.style.opacity = opacity.toFixed(2);
    card.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) rotate(${rot.toFixed(1)}deg) scale(${scale.toFixed(3)})`;
  });
}
});

updateCounts();
renderDemos();

demos.push(
{id:'74',title:'Gravity Balls Loading',category:'loading',tag:'LOADING / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Gravity Balls Loading actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="balls"><canvas width="400" height="260"></canvas><span class="stage-label">Gravity Balls Loading</span></div>`,code:'// Gravity Balls Loading'},
{id:'75',title:'Neon Trail Loading',category:'loading',tag:'LOADING / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Neon Trail Loading actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="trail"><canvas width="400" height="260"></canvas><span class="stage-label">Neon Trail Loading</span></div>`,code:'// Neon Trail Loading'},
{id:'76',title:'Kaleidoscope Loading',category:'loading',tag:'LOADING / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Kaleidoscope Loading actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="kaleido"><canvas width="400" height="260"></canvas><span class="stage-label">Kaleidoscope Loading</span></div>`,code:'// Kaleidoscope Loading'},
{id:'77',title:'Pendulum Wave Loading',category:'loading',tag:'LOADING / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Pendulum Wave Loading actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="pendulum"><canvas width="400" height="260"></canvas><span class="stage-label">Pendulum Wave Loading</span></div>`,code:'// Pendulum Wave Loading'},
{id:'78',title:'Glitch Slice Loading',category:'loading',tag:'LOADING / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Glitch Slice Loading actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="glitch"><canvas width="400" height="260"></canvas><span class="stage-label">Glitch Slice Loading</span></div>`,code:'// Glitch Slice Loading'},
{id:'79',title:'Tilt 3D Carousel',category:'carousel',tag:'CAROUSEL / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Tilt 3D Carousel actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="tilt"><canvas width="400" height="260"></canvas><span class="stage-label">Tilt 3D Carousel</span></div>`,code:'// Tilt 3D Carousel'},
{id:'80',title:'Orbit Carousel',category:'carousel',tag:'CAROUSEL / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Orbit Carousel actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="orbitc"><canvas width="400" height="260"></canvas><span class="stage-label">Orbit Carousel</span></div>`,code:'// Orbit Carousel'},
{id:'81',title:'Stack Cards Carousel',category:'carousel',tag:'CAROUSEL / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Stack Cards Carousel actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="stack"><canvas width="400" height="260"></canvas><span class="stage-label">Stack Cards Carousel</span></div>`,code:'// Stack Cards Carousel'},
{id:'82',title:'Marquee Carousel',category:'carousel',tag:'CAROUSEL / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Marquee Carousel actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="marquee"><canvas width="400" height="260"></canvas><span class="stage-label">Marquee Carousel</span></div>`,code:'// Marquee Carousel'},
{id:'83',title:'Zoom Focus Carousel',category:'carousel',tag:'CAROUSEL / CREATIVE',source:'Motion Archive',sourceUrl:'https://cristi.kz.ci/',desc:'Zoom Focus Carousel actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="zoomfocus"><canvas width="400" height="260"></canvas><span class="stage-label">Zoom Focus Carousel</span></div>`,code:'// Zoom Focus Carousel'}
);
updateCounts();
renderDemos();
demos.push(
...['Giant Serif Fullscreen Nav','Concentric Rings Nav','Rotary Dial Nav','Sticker Badge Nav','Two Column Grid Nav','Ruled List Project Nav','Bento Fullscreen Nav','Blur Panel Nav','Left Rail Nav','Pill Shrink Nav'].map((t,i)=>({id:String(84+i),title:t,category:'nav',tag:'NAV / FULLSCREEN',source:'Navbar Gallery',sourceUrl:'https://www.navbar.gallery/type/full-screen',desc:t+' actual effect preview.',preview:`<div class="stage" data-motion="coolload" data-mode="nav${i}"><canvas width="400" height="260"></canvas><span class="stage-label">${t}</span></div>`,code:'// '+t}))
);
updateCounts(); renderDemos();
