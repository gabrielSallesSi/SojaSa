/* SojaPredict GO: simulador da página
   Calcula as derivadas climáticas localmente (resposta instantânea) e consulta
   /api/prever para a previsão real dos quatro modelos treinados no servidor.
   Nenhum número é inventado no navegador.
   Autor: Gabriel Sá da Silveira, UEG Eng. Agrícola 2025/2026 */

let simModelosProntos = false;
let simTimer = null;
let simPedido = 0;

const fmt = (v, d = 0) => Number(v).toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });

function simDerivadas() {
  const val = id => +document.getElementById(id).value;
  const tm = val("sl-tm"), tx = val("sl-tx"), tn = val("sl-tn"), p = val("sl-p"), u = val("sl-u");

  document.getElementById("val-tm").textContent = fmt(tm, 1);
  document.getElementById("val-tx").textContent = fmt(tx, 1);
  document.getElementById("val-tn").textContent = fmt(tn, 1);
  document.getElementById("val-p").textContent  = fmt(p);
  document.getElementById("val-u").textContent  = fmt(u, 1);

  const amp = Math.abs(tx - tn);
  // Hargreaves-Samani (FAO-56), Ra médio de Goiás: mesma constante do backend
  const Ra_mm_d = 37.5 * 0.408;
  const pet = 0.0023 * (tm + 17.8) * Math.sqrt(Math.max(tx - tn, 0)) * Ra_mm_d * 365;
  const ia  = pet > 0 ? p / pet : 0;

  document.getElementById("d-amp").textContent = fmt(amp, 1) + " °C";
  document.getElementById("d-pet").textContent = fmt(pet) + " mm";
  document.getElementById("d-ia").textContent  = fmt(ia, 3);
  return { tm, tx, tn, p, u };
}

function simStatus(html) {
  const el = document.getElementById("sim-status");
  if (el) el.innerHTML = html;
}

async function simPrever() {
  const { tm, tx, tn, p, u } = simDerivadas();
  if (!simModelosProntos) { simStatus("Carregando os modelos..."); return; }

  const meu = ++simPedido;
  try {
    const res = await fetch("/api/prever", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ temp_media: tm, temp_max: tx, temp_min: tn, precipitacao: p, umidade: u }),
    });
    const data = await res.json();
    if (meu !== simPedido) return;               // resposta antiga: ignora
    if (!data.ok) { simStatus(data.erro || "Erro ao calcular a previsão."); return; }

    const mapa = {
      "Regressão Linear Múltipla": "r-linear",
      "Random Forest":             "r-rf",
      "XGBoost":                   "r-xgb",
      "Rede Neural (MLP)":         "r-mlp",
    };
    Object.entries(mapa).forEach(([nome, id]) => {
      const el = document.getElementById(id);
      const bar = document.getElementById(id.replace("r-", "b-"));
      const v = data.previsoes[nome];
      if (el) el.textContent = v && v.kg_ha ? fmt(v.kg_ha) + " kg/ha" : "-";
      if (bar) bar.style.width = v && v.kg_ha ? (Math.min(Math.max((v.kg_ha - 2000) / 3000, 0), 1) * 100).toFixed(1) + "%" : "0";
    });

    document.getElementById("media-display").textContent = fmt(data.media_kg_ha) + " kg/ha";
    const pct = Math.min(Math.max((data.media_kg_ha - 2000) / 3000, 0), 1);
    document.getElementById("sim-bar").style.width = (pct * 100).toFixed(1) + "%";

    const al = data.alertas;
    simStatus(
      `Precipitação <strong>${al.precipitacao === "ok" ? "adequada" : "em atenção"}</strong>, ` +
      `temperatura <strong>${al.temperatura === "ok" ? "ideal" : "marginal"}</strong>, ` +
      `umidade <strong>${al.umidade === "ok" ? "boa" : "baixa"}</strong>. ` +
      `${fmt(data.media_sc_ha, 1)} sacas por hectare na média dos modelos.`
    );
  } catch (e) {
    if (meu === simPedido) simStatus("Não foi possível falar com o servidor.");
    console.error(e);
  }
}

function simAgendar() {
  simDerivadas();
  clearTimeout(simTimer);
  simTimer = setTimeout(simPrever, 220);
}

document.addEventListener("DOMContentLoaded", () => {
  ["sl-tm", "sl-tx", "sl-tn", "sl-p", "sl-u"].forEach(id =>
    document.getElementById(id)?.addEventListener("input", simAgendar)
  );
  simDerivadas();
  simStatus("Carregando os modelos. Na primeira visita o servidor treina os quatro, o que leva alguns segundos.");

  if (window.SP && window.SP.ready) {
    window.SP.ready.then(ok => {
      simModelosProntos = ok;
      if (ok) simPrever();
      else simStatus("Não foi possível carregar os modelos. Tente de novo em instantes.");
    });
  }
});
