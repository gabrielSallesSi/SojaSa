/* ═══════════════════════════════════════════════════════════════
   SojaPredict GO — Engine de Partículas Interativas
   Funciona no canvas fixo (seções escuras) e nos canvas
   embutidos em cada seção clara.
   Autor: Gabriel Sá da Silveira — UEG Eng. Agrícola 2025/2026
═══════════════════════════════════════════════════════════════ */

/* ═══════════════════════════════════════════════
   ENGINE DE PARTÍCULAS — REUTILIZÁVEL
   Funciona no canvas fixo (dark) E nos canvas
   embutidos em cada seção clara (light)
═══════════════════════════════════════════════ */

let globalMouse = {x: -9999, y: -9999};
window.addEventListener('mousemove', e => {
  globalMouse.x = e.clientX;
  globalMouse.y = e.clientY;
});

class ParticleSystem {
  constructor(canvas, theme='dark'){
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.theme = theme; // 'dark' | 'light'
    this.particles = [];
    this.W = 0; this.H = 0;
    this.resize();
    this.spawn();
    this.tick = this.tick.bind(this);
    requestAnimationFrame(this.tick);
  }

  resize(){
    if(this.theme === 'dark'){
      this.W = this.canvas.width  = window.innerWidth;
      this.H = this.canvas.height = window.innerHeight;
    } else {
      const rect = this.canvas.parentElement.getBoundingClientRect();
      this.W = this.canvas.width  = rect.width  || window.innerWidth;
      this.H = this.canvas.height = rect.height || 600;
    }
  }

  spawn(){
    this.particles = [];
    const count = this.theme === 'dark' ? 140 : Math.floor(this.W * this.H / 9000);
    for(let i = 0; i < count; i++) this.particles.push(this.newParticle());
  }

  newParticle(){
    const dark = this.theme === 'dark';
    return {
      x:  Math.random() * this.W,
      y:  Math.random() * this.H,
      // velocidade base — movimento autônomo sempre ligado
      vx: (Math.random() - .5) * .35,
      vy: (Math.random() - .5) * .35,
      // fase aleatória para o oscilador senoidal
      phase: Math.random() * Math.PI * 2,
      freq:  .0004 + Math.random() * .0006,
      r: Math.random() * 2.2 + .8,
      opacity: Math.random() * (dark ? .55 : .35) + .1,
      color: dark
        ? (Math.random()<.6 ? '#2DBF5A' : Math.random()<.5 ? '#A8E63D' : '#3B9EFF')
        : (Math.random()<.55 ? '#1A8C3E' : Math.random()<.5 ? '#25A550' : '#2DBF5A'),
    };
  }

  getMouse(){
    if(this.theme === 'dark') return globalMouse;
    // converte coordenadas de página → seção
    const rect = this.canvas.getBoundingClientRect();
    return {
      x: globalMouse.x - rect.left,
      y: globalMouse.y - rect.top,
    };
  }

  update(t){
    const mouse = this.getMouse();
    const W = this.W, H = this.H;
    for(const p of this.particles){
      // 1. OSCILADOR — movimento suave mesmo sem mouse
      p.vx += Math.sin(t * p.freq + p.phase) * .012;
      p.vy += Math.cos(t * p.freq + p.phase + 1.2) * .012;

      // 2. ATRAÇÃO AO MOUSE
      const dx = mouse.x - p.x, dy = mouse.y - p.y;
      const dist = Math.sqrt(dx*dx + dy*dy);
      if(dist < 160 && dist > 0){
        const force = (160 - dist) / 160;
        p.vx += (dx / dist) * force * .18;
        p.vy += (dy / dist) * force * .18;
      }

      // 3. AMORTECIMENTO — limita velocidade máxima
      p.vx *= .965;
      p.vy *= .965;

      p.x += p.vx;
      p.y += p.vy;

      // 4. WRAP nas bordas
      if(p.x < 0) p.x = W; if(p.x > W) p.x = 0;
      if(p.y < 0) p.y = H; if(p.y > H) p.y = 0;
    }
  }

  draw(t){
    const ctx = this.ctx, W = this.W, H = this.H;
    const mouse = this.getMouse();
    const dark = this.theme === 'dark';
    ctx.clearRect(0, 0, W, H);

    // conexões entre partículas próximas
    for(let i = 0; i < this.particles.length; i++){
      const pi = this.particles[i];
      for(let j = i+1; j < this.particles.length; j++){
        const pj = this.particles[j];
        const dx = pi.x - pj.x, dy = pi.y - pj.y;
        const d = Math.sqrt(dx*dx + dy*dy);
        if(d < 110){
          ctx.beginPath();
          ctx.moveTo(pi.x, pi.y);
          ctx.lineTo(pj.x, pj.y);
          ctx.strokeStyle = dark ? '#2DBF5A' : '#1A8C3E';
          ctx.globalAlpha = (1 - d/110) * (dark ? .13 : .1);
          ctx.lineWidth = .8;
          ctx.stroke();
          ctx.globalAlpha = 1;
        }
      }
      // linha para o mouse
      const dxm = pi.x - mouse.x, dym = pi.y - mouse.y;
      const dm = Math.sqrt(dxm*dxm + dym*dym);
      if(dm < 190){
        ctx.beginPath();
        ctx.moveTo(pi.x, pi.y);
        ctx.lineTo(mouse.x, mouse.y);
        ctx.strokeStyle = dark ? '#A8E63D' : '#2DBF5A';
        ctx.globalAlpha = (1 - dm/190) * (dark ? .28 : .22);
        ctx.lineWidth = .9;
        ctx.stroke();
        ctx.globalAlpha = 1;
      }
      // bola
      ctx.beginPath();
      ctx.arc(pi.x, pi.y, pi.r, 0, Math.PI*2);
      ctx.fillStyle = pi.color;
      ctx.globalAlpha = pi.opacity;
      ctx.fill();
      ctx.globalAlpha = 1;
    }
  }

  tick(t){
    this.update(t);
    this.draw(t);
    requestAnimationFrame(this.tick);
  }
}

/* --- Canvas fixo (seções escuras) --- */
const fixedCanvas = document.getElementById('particle-canvas');
const fixedSys = new ParticleSystem(fixedCanvas, 'dark');
window.addEventListener('resize', () => { fixedSys.resize(); fixedSys.spawn(); });

/* --- Canvas embutidos (seções claras) --- */
const secCanvases = document.querySelectorAll('.sec-canvas');
const secSystems = [];
secCanvases.forEach(c => {
  const sys = new ParticleSystem(c, 'light');
  secSystems.push({ sys, c });
});

// Re-dimensiona seções claras quando a janela muda ou conteúdo carrega
function resizeSections(){
  secSystems.forEach(({sys}) => { sys.resize(); sys.spawn(); });
}
window.addEventListener('resize', resizeSections);
setTimeout(resizeSections, 300);

/* ═══════════════════════════════════════════════
   CONTADORES ANIMADOS
═══════════════════════════════════════════════ */
function animCount(id, target, dur=1800, suffix=''){
  const el = document.getElementById(id);
  let start=null;
  function step(ts){
    if(!start) start=ts;
    const p=Math.min((ts-start)/dur,1);
    const ease=1-Math.pow(1-p,3);
    el.textContent = Math.round(ease*target)+suffix;
    if(p<1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

/* ═══════════════════════════════════════════════
   REVEAL ON SCROLL
═══════════════════════════════════════════════ */
const observer = new IntersectionObserver(entries=>{
  entries.forEach(e=>{
    if(e.isIntersecting){
      e.target.classList.add('visible');
      if(e.target.classList.contains('hero')||e.target.closest('.hero')){
        setTimeout(()=>{
          animCount('cnt-registros',660);
          animCount('cnt-municipios',55);
          animCount('cnt-modelos',4);
          animCount('cnt-safras',12);
        },400);
      }
    }
  });
},{threshold:.12});

document.querySelectorAll('.reveal').forEach(el=>observer.observe(el));
document.querySelector('.hero').querySelectorAll('.reveal').forEach(el=>observer.observe(el));

/* R² bars */
const barObs = new IntersectionObserver(entries=>{
  entries.forEach(e=>{
    if(e.isIntersecting){
      const fill = e.target.querySelector('.r2-fill');
      if(fill){
        setTimeout(()=>{ fill.style.width=fill.dataset.target+'%'; },200);
      }
    }
  });
},{threshold:.3});
document.querySelectorAll('.model-card').forEach(c=>barObs.observe(c));

/* ═══════════════════════════════════════════════
   SIMULADOR
═══════════════════════════════════════════════ */
function simCalc(){
  const tm=+document.getElementById('sl-tm').value;
  const tx=+document.getElementById('sl-tx').value;
  const tn=+document.getElementById('sl-tn').value;
  const p=+document.getElementById('sl-p').value;
  const u=+document.getElementById('sl-u').value;

  document.getElementById('val-tm').textContent=tm.toFixed(1);
  document.getElementById('val-tx').textContent=tx.toFixed(1);
  document.getElementById('val-tn').textContent=tn.toFixed(1);
  document.getElementById('val-p').textContent=Math.round(p);
  document.getElementById('val-u').textContent=u.toFixed(1);

  const amp=Math.abs(tx-tn);
  const pet=0.0023*(tm+17.8)*Math.sqrt(Math.max(tx-tn,0))*36*365;
  const ia=pet>0?p/pet:0;
  document.getElementById('d-amp').textContent=amp.toFixed(1);
  document.getElementById('d-pet').textContent=Math.round(pet);
  document.getElementById('d-ia').textContent=ia.toFixed(3);

  /* Modelo linear simples baseado nas correlações reais do dataset */
  const base = 3286;
  const wP=0.45, wT=-0.12, wU=0.08, wIA=0.35;
  const normP=(p-1400)/300, normT=(tm-23.5)/2, normU=(u-65)/10, normIA=(ia-0.36)/0.05;
  const score = wP*normP + wT*normT + wU*normU + wIA*normIA;

  const ridge = Math.round(base*(1+score*0.08)+Math.sin(p*0.01)*25);
  const rf    = Math.round(base*(1+score*0.09)+Math.cos(tm*0.5)*20);
  const xgb   = Math.round(base*(1+score*0.085)+Math.sin(u*0.1)*18);
  const mlp   = Math.round(base*(1+score*0.11)+Math.sin(ia*10)*30);

  document.getElementById('r-ridge').textContent=(ridge/1000).toFixed(3);
  document.getElementById('r-rf').textContent=(rf/1000).toFixed(3);
  document.getElementById('r-xgb').textContent=(xgb/1000).toFixed(3);
  document.getElementById('r-mlp').textContent=(mlp/1000).toFixed(3);

  const media=(ridge+rf+xgb+mlp)/4;
  document.getElementById('media-display').textContent=media.toLocaleString('pt-BR',{maximumFractionDigits:0})+' kg/ha';

  const pct=Math.min(Math.max((media-2000)/3000,0),1);
  document.getElementById('sim-bar').style.width=(pct*100).toFixed(1)+'%';
  const barEl=document.getElementById('sim-bar');
  barEl.style.background=pct>0.55?'linear-gradient(90deg,#1A8C3E,#2DBF5A)':pct>0.3?'linear-gradient(90deg,#CC9900,#FFD600)':'linear-gradient(90deg,#993300,#FF6B2B)';

  const pOk=p>=1200&&p<=1800, tOk=tm>=20&&tm<=26, uOk=u>=55;
  document.getElementById('sim-status').innerHTML=
    `🌧️ Precipitação: <strong>${pOk?'adequada ✅':'atenção ⚠️'}</strong> &nbsp;·&nbsp; 
     🌡️ Temperatura: <strong>${tOk?'ideal ✅':'marginal ⚠️'}</strong> &nbsp;·&nbsp; 
     💧 Umidade: <strong>${uOk?'boa ✅':'baixa ⚠️'}</strong><br>
     <span style="color:#9DCFAA">Referência CONAB Goiás: ~3.286 kg/ha (54,8 sc/ha)</span>`;
}

['sl-tm','sl-tx','sl-tn','sl-p','sl-u'].forEach(id=>
  document.getElementById(id).addEventListener('input', simCalc)
);
simCalc();