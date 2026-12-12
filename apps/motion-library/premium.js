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
  id: '18', title: 'Vertical Stack Carousel', category: 'carousel', tag: 'CAROUSEL / STACK', source: 'Scrolltide Components',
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
