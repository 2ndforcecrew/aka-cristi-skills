/* AKA.CRISTI — premium motion prototypes
   Interactive SVG / pointer / scroll experiments. All demos are original implementations. */
demos.push(
{id:'11',title:'Ribbon Text Drift',category:'scroll',tag:'SVG / SCROLL / VELOCITY',desc:'文字沿曲線漂移，滾動速度驅動扭曲、偏移與慣性。',effect:'SVG textPath 沿 Bézier 曲線排列；滾動速度控制位移與模糊，指針控制波幅。此為原創研究實作，不複製參考站程式碼。',preview:'<div class="ribbon-stage"><svg viewBox="0 0 900 260" role="img" aria-label="沿曲線漂移的字帶"><defs><path id="ribbonPath" d="M-40 145 C130 -10 270 285 455 135 S760 -5 950 140"/></defs><text><textPath href="#ribbonPath">AKA.CRISTI — MOTION IS A LANGUAGE — AKA.CRISTI — MOTION IS A LANGUAGE — </textPath></text></svg><span class="ribbon-hint">SCROLL / MOVE POINTER</span></div>',code:'SVG textPath + requestAnimationFrame velocity smoothing + dynamic filter/transform. See premium.js.'},
{id:'12',title:'Magnetic Typography',category:'hover',tag:'POINTER / SPRING',desc:'標題受到游標吸引，帶有彈簧慣性與逐字回位。',effect:'每個字元以 pointer 座標計算吸引向量，使用阻尼彈簧回到原位；觸屏裝置保留靜態排版。',preview:'<div class="magnetic-stage"><div class="magnetic-title" data-magnetic>MOVE<br>THE TYPE.</div><span>MOVE YOUR POINTER</span></div>',code:'Pointer coordinates → per-letter attraction vector → damped spring interpolation.'},
{id:'13',title:'Liquid Image Reveal',category:'hover',tag:'MASK / DISTORTION',desc:'遮罩跟隨指針揭示圖層，邊緣以 SVG 位移濾鏡產生液態感。',effect:'以 CSS mask / clip-path 控制揭示區域，SVG displacement filter 製造微幅流體邊緣；不依賴外部圖片素材。',preview:'<div class="liquid-stage"><div class="liquid-back">FORM<br>FOLLOWS<br>FEELING.</div><div class="liquid-front">FORM<br>FOLLOWS<br>FEELING.</div><svg class="liquid-filter" aria-hidden="true"><filter id="liquidDistort"><feTurbulence type="fractalNoise" baseFrequency=".018 .035" numOctaves="2" seed="8" result="noise"/><feDisplacementMap in="SourceGraphic" in2="noise" scale="13" xChannelSelector="R" yChannelSelector="G"/></filter></svg><span>REVEAL / MOVE</span></div>',code:'Pointer-driven radial mask + SVG feTurbulence / feDisplacementMap. Respect reduced motion.'},
{id:'14',title:'Scroll Velocity Field',category:'scroll',tag:'SCROLL / FIELD',desc:'多層文字場根據捲動方向與速度產生錯位、拖尾和回彈。',effect:'以 requestAnimationFrame 平滑讀取 scroll velocity，將不同層套用不同阻尼與偏移，建立深度而非單純視差。',preview:'<div class="velocity-stage"><span>VELOCITY</span><span>VELOCITY</span><span>VELOCITY</span><i>SCROLL TO DISTURB</i></div>',code:'Scroll delta → velocity smoothing → layered translate / blur with independent damping.'}
);
function initPremiumMotion(){
 const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const ribbon=document.querySelector('.ribbon-stage');
 if(ribbon&&!reduce){
  const text=ribbon.querySelector('textPath');let target=0,current=0,blur=0,raf=0,lastY=scrollY;
  const move=e=>{const r=ribbon.getBoundingClientRect();target+=(e.clientX-r.left-r.width/2)*.0008};
  ribbon.addEventListener('pointermove',move);
  addEventListener('scroll',()=>{const y=scrollY;target+=(y-lastY)*.012;lastY=y;target=Math.max(-2.5,Math.min(2.5,target));if(!raf)raf=requestAnimationFrame(tick)},{passive:true});
  function tick(){current+=(target-current)*.075;blur+=(Math.min(7,Math.abs(target-current)*5)-blur)*.12;text.setAttribute('startOffset',(50+Math.sin(current)*19)+'%');ribbon.style.setProperty('--ribbon-blur',blur.toFixed(2)+'px');target*=.965;if(Math.abs(target-current)>.002){raf=requestAnimationFrame(tick)}else raf=0}
  ribbon.addEventListener('pointerleave',()=>{target=0;if(!raf)raf=requestAnimationFrame(tick)});
 }
 document.querySelectorAll('[data-magnetic]').forEach(el=>{
  const raw=el.textContent;el.innerHTML=raw.split('').map(c=>c===' '?' ':'<span>'+c+'</span>').join('');
  const spans=[...el.querySelectorAll('span')];let frame=0;
  el.addEventListener('pointermove',e=>{const r=el.getBoundingClientRect();const x=e.clientX-r.left,y=e.clientY-r.top;spans.forEach((s,i)=>{const b=s.getBoundingClientRect();const dx=x-(b.left-r.left+b.width/2),dy=y-(b.top-r.top+b.height/2);s.style.setProperty('--mx',(dx*.075)+'px');s.style.setProperty('--my',(dy*.075)+'px')})});
  el.addEventListener('pointerleave',()=>spans.forEach(s=>{s.style.setProperty('--mx','0px');s.style.setProperty('--my','0px')}));
 });
 const liquid=document.querySelector('.liquid-stage');
 if(liquid&&!reduce){liquid.addEventListener('pointermove',e=>{const r=liquid.getBoundingClientRect();liquid.style.setProperty('--lx',(e.clientX-r.left)+'px');liquid.style.setProperty('--ly',(e.clientY-r.top)+'px')});}
 let last=scrollY,velocity=0,raf=0;
 const field=document.querySelector('.velocity-stage');
 function updateField(){const y=scrollY;velocity+=(y-last-velocity)*.18;last=y;if(field){field.style.setProperty('--v',Math.max(-32,Math.min(32,velocity*1.8))+'px');field.style.setProperty('--blur',Math.min(3,Math.abs(velocity)*.12)+'px')}velocity*=.9;if(Math.abs(velocity)>.08)raf=requestAnimationFrame(updateField);else raf=0}
 addEventListener('scroll',()=>{if(!raf)raf=requestAnimationFrame(updateField)},{passive:true});
}
document.querySelector('#demoCount').textContent=demos.length;renderDemos();initPremiumMotion();
document.addEventListener('click',e=>{if(e.target.closest('[data-detail]'))setTimeout(initPremiumMotion,30)});
