/* AKA.CRISTI Motion Archive — demo registry (01–10, 15) + page logic.
   Premium demos (11–14) and Scrolltide-inspired originals (16–21) live in premium.js.
   Interaction engine: window.initMotionDemos(scope) from premium.js, called after every render. */
const demos = [
{
  id: '01', title: 'Kinetic Type', category: 'type', tag: 'TYPOGRAPHY / SPRING',
  desc: '海报式动态排版：逐字弹簧跟随指针靠近程度起伏倾斜，幽灵描边层反向视差。',
  effect: '升级版：背景网格 + 描边幽灵字（背景层）、逐字拆分的 SHIFT.（中景）、基线与坐标标尺（前景）。每个字母用阻尼弹簧追随指针距离，靠近时抬升、倾斜、变色；离开后带惯性回位。触屏点击同样触发波浪。',
  preview: `<div class="stage kinetic-stage" data-motion="kinetic">
    <div class="kinetic-ghost" aria-hidden="true">SHIFT</div>
    <div class="kinetic-grid" aria-hidden="true"></div>
    <div class="kinetic-word" aria-label="SHIFT."><span>S</span><span>H</span><span>I</span><span>F</span><span>T</span><span class="kinetic-dot">.</span></div>
    <div class="kinetic-rule"><i></i><span>MOVE ACROSS THE TYPE</span><i></i></div>
  </div>`,
  code: '// Per-letter damped spring toward pointer proximity.\nletter.v += (target - letter.y) * 0.12; letter.v *= 0.78; letter.y += letter.v;'
},
{
  id: '02', title: 'Scroll Reveal', category: 'scroll', tag: 'SCROLL / SCRUB',
  desc: '杂志内页揭幕：拖动或移动指针 scrub 揭幕进度，图层、标题行与图注错峰入场。',
  effect: '升级版：完整编辑版式场景（刊头、渐变山景图、标题行遮罩、图注、页码）。进入视口自动播放一次；指针纵向移动或拖拽可 scrub 进度并带弹簧平滑；REPLAY 按钮可重播，键盘可达。',
  preview: `<div class="stage reveal-stage" data-motion="reveal">
    <div class="reveal-page">
      <div class="reveal-mast"><span>AKA JOURNAL</span><span>ISSUE 01</span></div>
      <div class="reveal-art"><div class="reveal-sun"></div><div class="reveal-mtn m1"></div><div class="reveal-mtn m2"></div><div class="reveal-mtn m3"></div></div>
      <div class="reveal-lines"><span><b>DESIGN</b></span><span><b>IN MOTION</b></span></div>
      <div class="reveal-caption"><span>Cover story — spatial interfaces</span><span>04</span></div>
    </div>
    <button type="button" class="stage-btn reveal-replay">REPLAY ↻</button>
    <div class="reveal-progress"><i></i></div>
  </div>`,
  code: '// Scrub a single progress value; derive every layer from it.\nprogress += (target - progress) * 0.09; // spring smoothing\nart.style.clipPath = `inset(${(1-progress)*100}% 0 0 0)`;'
},
{
  id: '03', title: 'Infinite Marquee', category: 'loop', tag: 'LOOP / INERTIA',
  desc: '三层反向跑马灯：可拖拽甩出惯性，速度决定倾斜与模糊，边缘景深渐隐。',
  effect: '升级版：实心 / 描边 / 小字三排反向流动（背景到前景），指针横向位置控制速度，拖拽松手后带摩擦惯性滑行，速度映射 skew 与 motion blur。触屏可直接拖。',
  preview: `<div class="stage marquee-stage" data-motion="marquee">
    <div class="mq-row mq-outline" data-dir="-1"><div class="mq-track"><span>MOTION — FORM — FEELING —&nbsp;</span><span>MOTION — FORM — FEELING —&nbsp;</span></div></div>
    <div class="mq-row mq-solid" data-dir="1"><div class="mq-track"><span>AKA.CRISTI ✦ MOTION ARCHIVE ✦&nbsp;</span><span>AKA.CRISTI ✦ MOTION ARCHIVE ✦&nbsp;</span></div></div>
    <div class="mq-row mq-small" data-dir="-1"><div class="mq-track"><span>DRAG TO THROW · SCROLL · HOVER · LOOP ·&nbsp;</span><span>DRAG TO THROW · SCROLL · HOVER · LOOP ·&nbsp;</span></div></div>
    <div class="mq-fade mq-fade-l"></div><div class="mq-fade mq-fade-r"></div>
  </div>`,
  code: '// Velocity with friction; wrap offset modulo track width.\noffset = (offset + velocity) % halfWidth; velocity *= 0.94;'
},
{
  id: '04', title: 'Orbit Loader', category: 'loop', tag: 'LOOP / ORBITAL',
  desc: '太阳系式加载：三条椭圆轨道行星带拖尾，拖拽可甩动整个星系并带惯性。',
  effect: '升级版：发光核心（前景）、三条倾斜椭圆轨道与行星拖尾（中景）、星尘背景。拖拽改变角速度，松手惯性衰减回巡航速度；中心百分比随主行星圈数推进。',
  preview: `<div class="stage orbit-stage" data-motion="orbit">
    <canvas class="orbit-canvas" aria-label="轨道加载动画，可拖拽甩动"></canvas>
    <div class="orbit-readout"><b>00%</b><span>LOADING ORBIT</span></div>
  </div>`,
  code: '// Elliptical orbits on canvas; angular velocity has inertia.\nangle += speed; speed += (cruise - speed) * 0.01;'
},
{
  id: '05', title: 'Staggered Bars', category: 'type', tag: 'STAGGER / PHYSICS',
  desc: '物理均衡器：指针扫过激起柱体弹簧振荡，峰值帽缓落，带网格与数值读数。',
  effect: '升级版：数据可视化场景（网格背景、渐变柱体、峰值帽、数值标签）。每根柱是独立弹簧振子，指针靠近注入能量，邻柱耦合传导；静置时有低幅呼吸波。',
  preview: `<div class="stage bars-stage" data-motion="bars">
    <div class="bars-grid" aria-hidden="true"></div>
    <div class="bars-wrap"></div>
    <div class="bars-readout"><span>LEVEL</span><b>— dB</b></div>
  </div>`,
  code: '// Spring oscillator per bar + neighbour coupling.\nv += (rest - h) * 0.08; v *= 0.86; h += v;'
},
{
  id: '06', title: 'Perspective Card', category: 'depth', tag: '3D / GLASS / GLARE',
  desc: '三层玻璃卡堆叠：指针倾斜带弹簧，内层视差分离，眩光与投影实时跟随。',
  effect: '升级版：背景光晕、两张衬卡、主玻璃卡（backdrop blur + 全息描边），卡内标题 / 芯片 / 圆环分处不同 translateZ 深度。倾斜用弹簧平滑，眩光位置与投影偏移同步指针；触屏拖拽倾斜。',
  preview: `<div class="stage tilt-stage" data-motion="tilt">
    <div class="tilt-glow" aria-hidden="true"></div>
    <div class="tilt-stack">
      <div class="tilt-back tilt-back-2"></div>
      <div class="tilt-back tilt-back-1"></div>
      <div class="tilt-main">
        <div class="tilt-glare"></div>
        <div class="tilt-layer tilt-top"><span>AKA.CRISTI</span><span>01 / 31</span></div>
        <div class="tilt-layer tilt-mid"><b>DEPTH</b><span>SPATIAL CARD</span></div>
        <div class="tilt-layer tilt-bottom"><i class="tilt-chip"></i><span>MOVE TO TILT</span></div>
      </div>
    </div>
  </div>`,
  code: '// Spring-smoothed rotateX/rotateY; layers at different translateZ.\nrx += (targetRx - rx) * 0.1; card.style.transform =\n  `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg)`;'
},
{
  id: '07', title: 'SVG Line Draw', category: 'scroll', tag: 'SVG / SCRUB',
  desc: '等高线地形图上绘制路线：指针横移 scrub 描边，发光笔尖沿路径行进。',
  effect: '升级版：等高线背景（地形层）、虚线预告路径、主路径描边（中景）、发光笔尖与坐标读数（前景）。指针横向位置控制绘制进度并弹簧平滑；触屏拖拽同样 scrub。',
  preview: `<div class="stage draw-stage" data-motion="draw">
    <svg class="draw-svg" viewBox="0 0 640 400" role="img" aria-label="沿等高线绘制的路线">
      <g class="draw-contours" fill="none">
        <ellipse cx="320" cy="200" rx="300" ry="170"/><ellipse cx="320" cy="200" rx="240" ry="132"/>
        <ellipse cx="320" cy="200" rx="182" ry="96"/><ellipse cx="320" cy="200" rx="126" ry="62"/>
        <ellipse cx="320" cy="200" rx="72" ry="34"/>
      </g>
      <path class="draw-ghost" d="M40 330 C150 120 240 360 330 210 S520 60 600 150"/>
      <path class="draw-path" d="M40 330 C150 120 240 360 330 210 S520 60 600 150"/>
      <circle class="draw-tip-halo" r="16"/><circle class="draw-tip" r="6"/>
    </svg>
    <div class="draw-readout"><span>ROUTE / 07</span><b>0%</b></div>
  </div>`,
  code: '// stroke-dashoffset scrub + getPointAtLength for the pen tip.\nconst p = path.getPointAtLength(len * progress);'
},
{
  id: '08', title: 'Spotlight Surface', category: 'hover', tag: 'HOVER / LIGHT',
  desc: '暗墙探照：光束带滞后弹簧追随指针，照亮隐藏的彩色排版与漂浮尘埃。',
  effect: '升级版：深色粗糙墙面（背景）、隐藏的渐变大字只在光斑内显形（中景）、尘埃粒子与暗角（前景）。光斑位置用弹簧滞后跟随，带呼吸半径；触屏拖拽移动光束。',
  preview: `<div class="stage spot-stage" data-motion="spot">
    <div class="spot-hidden" aria-hidden="true">FOCUS<br>FINDS<br>FORM</div>
    <div class="spot-dim" aria-hidden="true">FOCUS<br>FINDS<br>FORM</div>
    <canvas class="spot-dust" aria-hidden="true"></canvas>
    <div class="spot-hint">MOVE THE LIGHT</div>
  </div>`,
  code: '// Lagged spotlight: spring toward pointer, reveal via mask.\nx += (tx - x) * 0.12; el.style.setProperty("--x", x + "px");'
},
{
  id: '09', title: 'Text Scramble', category: 'type', tag: 'TEXT / DECODE',
  desc: '解码终端：悬停或点击触发字符扰动逐字归位，词组轮换，带扫描线与光标。',
  effect: '升级版：终端面板场景（状态栏、扫描线、闪烁光标）。AKA → CRISTI → MOTION → DESIGN 轮换，每字经历随机字符池后按错峰时序锁定；悬停 / 点击 / 键盘按钮均可触发下一次解码。',
  preview: `<div class="stage scramble-stage" data-motion="scramble">
    <div class="scramble-panel">
      <div class="scramble-bar"><i></i><i></i><i></i><span>decode — aka.sh</span></div>
      <div class="scramble-word" aria-live="polite">AKA</div>
      <div class="scramble-sub"><span class="scramble-prompt">&gt; identity.resolve()</span><span class="scramble-caret"></span></div>
    </div>
    <button type="button" class="stage-btn scramble-next">DECODE NEXT →</button>
  </div>`,
  code: '// Each character resolves after its own stagger window.\nif (frame > start[i]) out += target[i]; else out += pool[rand];'
},
{
  id: '10', title: 'Staggered Reveal', category: 'scroll', tag: 'SEQUENCE / MOSAIC',
  desc: '马赛克图墙级联入场：瓷砖带旋转弹簧依次落位，悬停时邻居连锁抬升。',
  effect: '升级版：12 块渐变场景瓷砖（各自带图形与编号），进入视口时按对角线时序以弹簧缩放 + 旋转落位；指针悬停一块，邻居按距离连锁抬升；REPLAY 可重播。',
  preview: `<div class="stage mosaic-stage" data-motion="mosaic">
    <div class="mosaic-grid"></div>
    <button type="button" class="stage-btn mosaic-replay">REPLAY ↻</button>
  </div>`,
  code: '// Diagonal stagger: delay = (row + col) * 70ms, spring settle.\ntile.style.transitionDelay = (r + c) * 70 + "ms";'
},
{
  id: '15', title: 'Page Transition', category: 'depth', tag: 'VIEW TRANSITION / SCENE',
  desc: '双幕场景转场：点击切换，共享圆标跨幕形变，遮罩斜切推进、文字错峰。',
  effect: '升级版：FORM / FEEL 两幕完整版式（大字、副文、页码、进度点），点击或键盘按钮触发斜切遮罩转场，共享圆形标志在两幕间位移缩放（shared element），文字行错峰入场；自动轮播，悬停暂停。',
  preview: `<div class="stage transition-stage" data-motion="transition">
    <div class="trans-scene trans-a is-active">
      <div class="trans-meta"><span>SCENE</span><span>01 / 02</span></div>
      <b>FORM</b><p>Structure before decoration.</p>
    </div>
    <div class="trans-scene trans-b">
      <div class="trans-meta"><span>SCENE</span><span>02 / 02</span></div>
      <b>FEEL</b><p>Continuity in motion.</p>
    </div>
    <div class="trans-orb" aria-hidden="true">A</div>
    <div class="trans-controls">
      <span class="trans-dots"><i class="on"></i><i></i></span>
      <button type="button" class="stage-btn trans-next">NEXT SCENE →</button>
    </div>
  </div>`,
  code: '// Clip-path wipe + shared element morph between scenes.\nscene.style.clipPath = "polygon(0 0, 115% 0, 100% 100%, -15% 100%)";'
}
];

const $ = s => document.querySelector(s);
let active = 'all';
const PAGE_SIZE = 12;
let page = 1;

function updateCounts() {
  $('#demoCount').textContent = demos.length;
  document.querySelectorAll('[data-count-for]').forEach(el => {
    const f = el.dataset.countFor;
    el.textContent = f === 'all' ? demos.length : demos.filter(d => d.category === f).length;
  });
  $('#observedCount').textContent = (window.MOTION_SOURCES || []).length;
  $('#verifiedCount').textContent = demos.filter(d => d.verified).length;
}

function renderDemos() {
  const q = $('#demoSearch').value.toLowerCase();
  const featured = ['02', '06', '01', '15'];
  const rows = demos
    .filter(d => (active === 'all' || d.category === active) &&
      [d.title, d.desc, d.tag, d.category, d.source || ''].join(' ').toLowerCase().includes(q))
    .sort((a, b) => {
      const ai = featured.indexOf(a.id), bi = featured.indexOf(b.id);
      return (ai < 0 ? 99 : ai) - (bi < 0 ? 99 : bi);
    });
  const pages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  if (page > pages) page = pages;
  const pageRows = rows.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);
  $('#demoGrid').innerHTML = pageRows.map(d =>
    '<article class="demo-card"><div class="demo-preview" data-index="' + d.id + '">' + d.preview +
    '<span class="preview-label">' + d.tag + '</span></div>' +
    '<div class="demo-info"><div class="demo-copy"><div class="demo-meta">' + d.id + ' / ORIGINAL PROTOTYPE' +
    (d.source ? ' · 灵感：' + d.source : '') + '</div><h3>' + d.title + '</h3><p>' + d.desc + '</p>' +
    '<span class="demo-status">原型可预览 · 待 cristi 验收</span></div>' +
    '<button class="small-btn" data-sample="' + d.id + '">看样品 ▶</button><button class="small-btn" data-detail="' + d.id + '">查看研究 ↗</button></div></article>'
  ).join('') || '<p class="empty">没有匹配的动效。</p>';
  document.querySelectorAll('[data-detail]').forEach(b => b.onclick = () => showDetail(b.dataset.detail));
  document.querySelectorAll('[data-sample]').forEach(b => b.onclick = () => showSample(b.dataset.sample));
  renderPagination(pages, rows.length);
  updateCounts();
  if (window.initMotionDemos) window.initMotionDemos($('#demoGrid'));
}

function renderPagination(pages, total) {
  const nav = $('#demoPagination');
  if (!nav) return;
  let html = '<button type="button" class="page-btn" data-page="prev"' + (page <= 1 ? ' disabled' : '') + ' aria-label="上一页">← 上一页</button>';
  for (let i = 1; i <= pages; i++) {
    html += '<button type="button" class="page-btn' + (i === page ? ' active' : '') + '" data-page="' + i + '"' +
      (i === page ? ' aria-current="page"' : '') + ' aria-label="第 ' + i + ' 页">' + i + '</button>';
  }
  html += '<button type="button" class="page-btn" data-page="next"' + (page >= pages ? ' disabled' : '') + ' aria-label="下一页">下一页 →</button>';
  html += '<span class="page-info">第 ' + page + ' / ' + pages + ' 页 · 共 ' + total + ' 个 · 每页 ' + PAGE_SIZE + ' 个</span>';
  nav.innerHTML = html;
  nav.querySelectorAll('[data-page]').forEach(b => b.onclick = () => {
    const v = b.dataset.page;
    page = v === 'prev' ? page - 1 : v === 'next' ? page + 1 : Number(v);
    renderDemos();
    $('#library').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
}

function showSample(id) {
  const d = demos.find(x => x.id === id);
  const isLoading = d.category === 'loading';
  // Loading 样品：图片先藏在 Loading 底下，播完才淡入显示（不是一打开就摆在下面，也不用统一向上收起）
  const reveal = isLoading
    ? '<img class="sample-reveal-img" src="https://images.unsplash.com/photo-1555215695-3004980ad54e?w=1600" alt="Loading 完成后显示的图片" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .8s ease;pointer-events:none">'
    : '';
  $('#detailContent').innerHTML = '<div class="kicker">样品 / SAMPLE</div><h2>' + d.title + '</h2><div class="demo-preview sample-full" style="position:relative;overflow:hidden">' + d.preview + reveal + '</div><p>实际调用该动效的样品预览，全屏响应式。</p>';
  $('#detailDialog').showModal();
  if (window.initMotionDemos) window.initMotionDemos($('#detailContent'));
  if (isLoading) {
    const img = $('#detailContent .sample-reveal-img');
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    setTimeout(() => { if (img && img.isConnected) img.style.opacity = '1'; }, reduced ? 0 : 2800);
  }
}
function showDetail(id) {
  const d = demos.find(x => x.id === id);
  $('#detailContent').innerHTML =
    '<div class="kicker">' + d.id + ' / ' + d.tag + ' / ORIGINAL PROTOTYPE</div><h2>' + d.title + '</h2><p>' + d.effect + '</p>' +
    '<div class="demo-preview">' + d.preview + '</div>' +
    '<p>实现提示：原创演示代码，仅供学习与二次开发。正式使用前需进行浏览器、移动端、性能及无障碍验收。</p><pre></pre>' +
    '<button class="small-btn" id="copyCode">COPY SNIPPET ↗</button>';
  $('#detailContent pre').textContent = d.code;
  $('#copyCode').onclick = async () => {
    try { await navigator.clipboard.writeText(d.code); $('#copyCode').textContent = 'COPIED ✓'; }
    catch { $('#copyCode').textContent = 'COPY UNAVAILABLE'; }
  };
  $('#detailDialog').showModal();
  if (window.initMotionDemos) window.initMotionDemos($('#detailContent'));
}

$('#filters').addEventListener('click', e => {
  const b = e.target.closest('[data-filter]');
  if (!b) return;
  active = b.dataset.filter;
  page = 1;
  document.querySelectorAll('.filter').forEach(x => x.classList.toggle('active', x === b));
  renderDemos();
});
$('#demoSearch').addEventListener('input', () => { page = 1; renderDemos(); });
$('#dialogClose').onclick = () => $('#detailDialog').close();
$('#themeToggle').onclick = () => document.body.classList.toggle('dark');

function renderSources() {
  const q = $('#sourceSearch').value.toLowerCase();
  const items = (window.MOTION_SOURCES || []).filter(s =>
    [s.title, s.category, s.url].join(' ').toLowerCase().includes(q));
  $('#sourceTotal').textContent = items.length + ' / ' + (window.MOTION_SOURCES || []).length + ' SOURCES';
  $('#sourceList').innerHTML = items.map((s, i) =>
    '<div class="source-row"><span class="num">' + String(i + 1).padStart(2, '0') + '</span><strong><a href="' + s.url + '" target="_blank" rel="noreferrer">' + s.title + ' ↗</a>' +
    '</strong><span class="category">' + s.category + '</span><a class="url" href="' + s.url +
    '" target="_blank" rel="noreferrer">' + new URL(s.url).hostname + ' ↗</a><span class="state">参考源</span></div>'
  ).join('') || '<p class="empty">没有匹配的来源。</p>';
}
$('#sourceSearch').addEventListener('input', renderSources);

updateCounts();
renderDemos();
renderSources();
