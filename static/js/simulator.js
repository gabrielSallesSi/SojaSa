/* ═══════════════════════════════════════════════════════════════
   SojaPredict GO — Lógica do Simulador de Produtividade
   Calcula derivadas climáticas localmente (feedback instantâneo) e
   consulta a API Flask (/api/prever) para a previsão real dos 4
   modelos treinados — nada de números inventados.
   Autor: Gabriel Sá da Silveira — UEG Eng. Agrícola 2025/2026
═══════════════════════════════════════════════════════════════ */

let simModelosProntos = false;
let simDebounceTimer = null;

function simDerivadas() {
  const tm = +document.getElementById('sl-tm').value;
  const tx = +document.getElementById('sl-tx').value;
  const tn = +document.getElementById('sl-tn').value;
  const p  = +document.getElementById('sl-p').value;
  const u  = +document.getElementById('sl-u').value;

  document.getElementById('val-tm').textContent = tm.toFixed(1);
  document.getElementById('val-tx').textContent = tx.toFixed(1);
  document.getElementById('val-tn').textContent = tn.toFixed(1);
  document.getElementById('val-p').textContent  = Math.round(p);
  document.getElementById('val-u').textContent  = u.toFixed(1);

  const amp = Math.abs(tx - tn);
  // Hargreaves-Samani (FAO-56), Ra médio de Goiás — mesma constante do backend
  const Ra_mm_d = 37.5 * 0.408;
  const pet = 0.0023 * (tm + 17.8) * Math.sqrt(Math.max(tx - tn, 0)) * Ra_mm_d * 365;
  const ia  = pet > 0 ? p / pet : 0;

  document.getElementById('d-amp').textContent = amp.toFixed(1);
  document.getElementById('d-pet').textContent = Math.round(pet);
  document.getElementById('d-ia').textContent  = ia.toFixed(3);

  return { tm, tx, tn, p, u };
}

function simStatus(msg) {
  const el = document.getElementById('sim-status');
  if (el) el.innerHTML = msg;
}

async function simPrever() {
  const { tm, tx, tn, p, u } = simDerivadas();

  if (!simModelosProntos) {
    simStatus('⏳ Carregando modelos de IA…');
    return;
  }

  try {
    const res = await fetch('/api/prever', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        temp_media: tm, temp_max: tx, temp_min: tn,
        precipitacao: p, umidade: u,
      }),
    });
    const data = await res.json();
    if (!data.ok) { simStatus(`⚠️ ${data.erro || 'Erro ao calcular previsão.'}`); return; }

    const map = {
      'Regressão Linear Múltipla': 'r-ridge',
      'Random Forest':             'r-rf',
      'XGBoost':                   'r-xgb',
      'Rede Neural (MLP)':         'r-mlp',
    };
    Object.entries(map).forEach(([nome, id]) => {
      const el = document.getElementById(id);
      if (!el) return;
      const v = data.previsoes[nome];
      el.textContent = v?.kg_ha ? (v.kg_ha / 1000).toFixed(3) : '—';
    });

    document.getElementById('media-display').textContent =
      data.media_kg_ha.toLocaleString('pt-BR', { maximumFractionDigits: 0 }) + ' kg/ha';

    const pct   = Math.min(Math.max((data.media_kg_ha - 2000) / 3000, 0), 1);
    const barEl = document.getElementById('sim-bar');
    barEl.style.width = (pct * 100).toFixed(1) + '%';
    barEl.style.background = pct > 0.55
      ? 'linear-gradient(90deg,#1A8C3E,#2DBF5A)'
      : pct > 0.3
      ? 'linear-gradient(90deg,#CC9900,#FFD600)'
      : 'linear-gradient(90deg,#993300,#FF6B2B)';

    const al = data.alertas;
    simStatus(
      `🌧️ Precipitação: <strong>${al.precipitacao === 'ok' ? 'adequada ✅' : 'atenção ⚠️'}</strong> &nbsp;·&nbsp;
       🌡️ Temperatura: <strong>${al.temperatura === 'ok' ? 'ideal ✅' : 'marginal ⚠️'}</strong> &nbsp;·&nbsp;
       💧 Umidade: <strong>${al.umidade === 'ok' ? 'boa ✅' : 'baixa ⚠️'}</strong><br>
       <span style="color:#9DCFAA">Previsão real dos 4 modelos treinados nos dados CONAB/INMET.</span>`
    );
  } catch (e) {
    simStatus('⚠️ Erro ao conectar com o servidor.');
    console.error(e);
  }
}

function simCalcDebounced() {
  simDerivadas();
  clearTimeout(simDebounceTimer);
  simDebounceTimer = setTimeout(simPrever, 250);
}

document.addEventListener('DOMContentLoaded', () => {
  ['sl-tm', 'sl-tx', 'sl-tn', 'sl-p', 'sl-u'].forEach(id =>
    document.getElementById(id).addEventListener('input', simCalcDebounced)
  );

  simDerivadas();
  simStatus('⏳ Carregando modelos de IA…');

  if (window.SP?.ready) {
    window.SP.ready.then(ok => {
      simModelosProntos = ok;
      if (ok) simPrever();
      else simStatus('⚠️ Não foi possível carregar os modelos. Tente novamente mais tarde.');
    });
  }
});
