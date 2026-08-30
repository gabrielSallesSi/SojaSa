/* ═══════════════════════════════════════════════════════════════
   SojaPredict GO — Dashboard Analítico
   Conecta o painel Python (Flask API) à interface HTML.
   Autor: Gabriel Sá da Silveira — UEG 2025/2026
═══════════════════════════════════════════════════════════════ */

const API = "";   // mesmo servidor Flask
let dadosCarregados = false;
let modelosTreinados = [];
let darkMode = false;

/* ── Bootstrap automático dos modelos (usado pelo simulador da hero) ─── */
window.SP = {};
window.SP.ready = (async function bootstrapModelos() {
  try {
    const status = await apiFetch("/api/modelos/status");
    if (status.ok && status.modelos_treinados?.length) {
      dadosCarregados = true;
      modelosTreinados = status.modelos_treinados;
      return true;
    }

    const ds = await apiFetch("/api/dataset?modo=csv");
    if (!ds.ok) return false;
    dadosCarregados = true;

    const tr = await apiFetch("/api/treinar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        modelos: ["Regressão Linear", "Random Forest", "XGBoost", "MLP"],
        test_size: 0.2, seed: 42,
      }),
    });
    if (!tr.ok) return false;
    modelosTreinados = tr.modelos_treinados;
    return true;
  } catch (e) {
    console.error("Falha no bootstrap dos modelos:", e);
    return false;
  } finally {
    updateStatus();
  }
})();

/* ── Helpers ─────────────────────────────────────────────── */
function isDark() {
  return document.documentElement.getAttribute("data-theme") === "dark";
}

async function apiFetch(url, opts = {}) {
  const res = await fetch(API + url, opts);
  return res.json();
}

function showToast(msg, tipo = "ok") {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.className = `toast toast-${tipo} show`;
  setTimeout(() => el.classList.remove("show"), 3500);
}

function setLoading(btnId, loading) {
  const btn = document.getElementById(btnId);
  if (!btn) return;
  btn.disabled = loading;
  btn.dataset.orig = btn.dataset.orig || btn.innerHTML;
  btn.innerHTML = loading
    ? '<span class="spinner"></span> Processando...'
    : btn.dataset.orig;
}

function renderImg(containerId, b64) {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = `<img src="data:image/png;base64,${b64}" style="width:100%;border-radius:12px;" />`;
}

function abrirPainel() {
  document.getElementById("painel-overlay").classList.remove("hidden");
  showPainel("dados");
}

function updateStatus() {
  apiFetch("/api/modelos/status").then(data => {
    if (!data.ok) return;
    dadosCarregados = data.dados_carregados;
    modelosTreinados = data.modelos_treinados;

    const dot = document.getElementById("status-dot");
    const txt = document.getElementById("status-txt");
    if (!dot || !txt) return;

    if (modelosTreinados.length > 0) {
      dot.className = "status-dot ok";
      txt.textContent = `${modelosTreinados.length} modelos treinados · ${data.n_registros} registros`;
    } else if (dadosCarregados) {
      dot.className = "status-dot warn";
      txt.textContent = `Dados carregados · ${data.n_registros} registros · Modelos pendentes`;
    } else {
      dot.className = "status-dot idle";
      txt.textContent = "Aguardando dados";
    }

    // Popula select de modelos no painel de resíduos
    const sel = document.getElementById("sel-modelo-residuos");
    if (sel && modelosTreinados.length > 0) {
      sel.innerHTML = modelosTreinados
        .map(m => `<option value="${m}">${m}</option>`).join("");
    }
  });
}

/* ── Painel: Carregar Dados ──────────────────────────────── */
async function carregarDados(modo) {
  try {
    const data = await apiFetch(`/api/dataset?modo=${modo}`);
    if (!data.ok) { showToast(data.erro, "erro"); return; }

    dadosCarregados = true;
    document.getElementById("info-registros").textContent = data.registros.toLocaleString("pt-BR");
    document.getElementById("info-municipios").textContent = data.n_municipios || "—";
    document.getElementById("info-anos").textContent = data.n_anos || "—";
    document.getElementById("info-produt").textContent = data.produt_media.toLocaleString("pt-BR", { maximumFractionDigits: 0 }) + " kg/ha";

    // Preview da tabela
    renderTabela("tabela-preview", data.preview);
    document.getElementById("painel-dados-info").classList.remove("hidden");
    showToast(`✅ ${data.registros} registros carregados`, "ok");
    updateStatus();

    // Carrega gráficos automáticos
    await carregarGrafico("distribuicao");
    await carregarGrafico("evolucao");
  } catch (e) {
    showToast("Erro ao conectar com o servidor Flask.", "erro");
    console.error(e);
  }
}

async function uploadArquivo() {
  const input = document.getElementById("input-upload");
  if (!input?.files?.length) { showToast("Selecione um arquivo.", "warn"); return; }

  const form = new FormData();
  form.append("file", input.files[0]);
  setLoading("btn-upload", true);
  try {
    const data = await apiFetch("/api/upload", { method: "POST", body: form });
    if (!data.ok) { showToast(data.erro, "erro"); return; }

    dadosCarregados = true;
    document.getElementById("info-registros").textContent = data.registros.toLocaleString("pt-BR");
    document.getElementById("info-municipios").textContent = data.stats.n_municipios || "—";
    document.getElementById("info-produt").textContent = data.stats.produt_media.toLocaleString("pt-BR", { maximumFractionDigits: 0 }) + " kg/ha";
    renderTabela("tabela-preview", data.preview);
    document.getElementById("painel-dados-info").classList.remove("hidden");
    showToast(`✅ ${data.arquivo} — ${data.registros} registros`, "ok");
    updateStatus();
    await carregarGrafico("distribuicao");
  } catch (e) {
    showToast("Erro no upload.", "erro");
  } finally {
    setLoading("btn-upload", false);
  }
}

/* ── Painel: Gráficos EDA ────────────────────────────────── */
async function carregarGrafico(tipo, containerId, extra = "") {
  const id = containerId || `grafico-${tipo}`;
  const el = document.getElementById(id);
  if (!el) return;
  el.innerHTML = `<div class="grafico-loading"><span class="spinner"></span> Gerando gráfico...</div>`;
  try {
    const dark = isDark() ? "1" : "0";
    const data = await apiFetch(`/api/grafico/${tipo}?dark=${dark}${extra}`);
    if (!data.ok) { el.innerHTML = `<div class="grafico-erro">${data.erro}</div>`; return; }
    el.innerHTML = `<img src="data:image/png;base64,${data.imagem}" style="width:100%;border-radius:12px;" />`;
  } catch (e) {
    el.innerHTML = `<div class="grafico-erro">Erro ao gerar gráfico.</div>`;
  }
}

/* ── Painel: Treinar Modelos ─────────────────────────────── */
async function treinarModelos() {
  if (!dadosCarregados) { showToast("Carregue os dados primeiro.", "warn"); return; }

  const modelos = [...document.querySelectorAll(".check-modelo:checked")].map(c => c.value);
  if (!modelos.length) { showToast("Selecione ao menos um modelo.", "warn"); return; }

  const testSize = parseFloat(document.getElementById("sl-test-size")?.value || 0.2);
  const seed     = parseInt(document.getElementById("inp-seed")?.value || 42);

  setLoading("btn-treinar", true);
  document.getElementById("resultado-treino").classList.add("hidden");

  try {
    const data = await apiFetch("/api/treinar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ modelos, test_size: testSize, seed }),
    });

    if (!data.ok) { showToast(data.erro, "erro"); return; }

    modelosTreinados = data.modelos_treinados;
    showToast(`✅ ${modelosTreinados.length} modelos treinados!`, "ok");

    // Exibe tabela de métricas
    renderTabelaMetricas(data.metricas);

    // Banner melhor modelo
    document.getElementById("melhor-modelo-nome").textContent = data.melhor_modelo;
    document.getElementById("melhor-modelo-r2").textContent   = data.melhor_r2.toFixed(4);
    document.getElementById("resultado-treino").classList.remove("hidden");

    updateStatus();

    // Gráficos automáticos pós-treino
    await carregarGrafico("metricas",      "grafico-metricas");
    await carregarGrafico("real_previsto", "grafico-real-previsto");
    await carregarGrafico("importancia",   "grafico-importancia");

    // Popula select de resíduos
    const sel = document.getElementById("sel-modelo-residuos");
    if (sel) {
      sel.innerHTML = modelosTreinados.map(m => `<option value="${m}">${m}</option>`).join("");
    }
  } catch (e) {
    showToast("Erro ao treinar modelos.", "erro");
    console.error(e);
  } finally {
    setLoading("btn-treinar", false);
  }
}

/* ── Painel: Previsão ────────────────────────────────────── */
async function fazerPrevisao() {
  if (!modelosTreinados.length) { showToast("Treine os modelos primeiro.", "warn"); return; }

  const tm     = parseFloat(document.getElementById("prev-tm")?.value     || 23.5);
  const tx     = parseFloat(document.getElementById("prev-tx")?.value     || 29.0);
  const tn     = parseFloat(document.getElementById("prev-tn")?.value     || 17.5);
  const precip = parseFloat(document.getElementById("prev-precip")?.value || 1400);
  const umid   = parseFloat(document.getElementById("prev-umid")?.value   || 65.0);

  setLoading("btn-prever", true);
  try {
    const data = await apiFetch("/api/prever", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ temp_media: tm, temp_max: tx, temp_min: tn,
                             precipitacao: precip, umidade: umid }),
    });
    if (!data.ok) { showToast(data.erro, "erro"); return; }

    // Atualiza derivadas
    document.getElementById("prev-amp").textContent = data.derivadas.amplitude_C.toFixed(2) + " °C";
    document.getElementById("prev-pet").textContent = data.derivadas.pet_mm.toLocaleString("pt-BR", {maximumFractionDigits:0}) + " mm";
    document.getElementById("prev-ia").textContent  = data.derivadas.indice_aridez.toFixed(3);

    // Cards por modelo
    const container = document.getElementById("resultado-previsao");
    container.innerHTML = Object.entries(data.previsoes).map(([nome, v]) => {
      const cor = { "Regressão Linear Múltipla":"#3B9EFF","Random Forest":"#2DBF5A",
                    "XGBoost":"#FFD600","Rede Neural (MLP)":"#9B51E0" }[nome] || "#2DBF5A";
      return `
        <div class="prev-card" style="border-top:4px solid ${cor}">
          <div class="prev-card-label">${nome}</div>
          <div class="prev-card-val" style="color:${cor}">${v.kg_ha?.toLocaleString("pt-BR") || "—"}</div>
          <div class="prev-card-unit">kg/ha</div>
          <div class="prev-card-sc">${v.sc_ha || "—"} sc/ha</div>
        </div>`;
    }).join("");

    // Barra de progresso
    const pct = Math.min(Math.max((data.media_kg_ha - 2000) / 3000, 0), 1);
    document.getElementById("prev-media-val").textContent =
      data.media_kg_ha.toLocaleString("pt-BR") + " kg/ha";
    document.getElementById("prev-barra").style.width = (pct * 100).toFixed(1) + "%";

    // Alertas
    const al = data.alertas;
    document.getElementById("prev-alerta-p").innerHTML =
      `🌧️ Precipitação: <strong>${al.precipitacao === "ok" ? "adequada ✅" : "atenção ⚠️"}</strong>`;
    document.getElementById("prev-alerta-t").innerHTML =
      `🌡️ Temperatura: <strong>${al.temperatura === "ok" ? "ideal ✅" : "marginal ⚠️"}</strong>`;
    document.getElementById("prev-alerta-u").innerHTML =
      `💧 Umidade: <strong>${al.umidade === "ok" ? "boa ✅" : "baixa ⚠️"}</strong>`;

    document.getElementById("painel-resultado-previsao").classList.remove("hidden");
    showToast("✅ Previsão calculada!", "ok");
  } catch (e) {
    showToast("Erro na previsão.", "erro");
    console.error(e);
  } finally {
    setLoading("btn-prever", false);
  }
}

/* ── Painel: Estatísticas ────────────────────────────────── */
async function carregarEstatisticas() {
  if (!dadosCarregados) { showToast("Carregue os dados primeiro.", "warn"); return; }
  setLoading("btn-estatisticas", true);
  try {
    const data = await apiFetch("/api/estatisticas");
    if (!data.ok) { showToast(data.erro, "erro"); return; }

    renderTabela("tabela-descritivas", data.descritivas);
    renderTabela("tabela-correlacoes", data.correlacoes);

    if (data.shapiro_wilk?.length) renderTabela("tabela-shapiro", data.shapiro_wilk);

    if (data.anova_r2) {
      const av = data.anova_r2;
      document.getElementById("anova-f").textContent     = av["F-estatística"];
      document.getElementById("anova-p").textContent     = av["p-valor"];
      document.getElementById("anova-sig").textContent   = av["significativo (α=5%)"] ? "✅ Sim" : "❌ Não";
      document.getElementById("anova-concl").textContent = av["conclusão"];
      document.getElementById("painel-anova").classList.remove("hidden");
    }
    if (data.kruskal_wallis_r2) {
      const kw = data.kruskal_wallis_r2;
      document.getElementById("kw-h").textContent   = kw["H-estatística"];
      document.getElementById("kw-p").textContent   = kw["p-valor"];
      document.getElementById("kw-sig").textContent = kw["significativo (α=5%)"] ? "✅ Sim" : "❌ Não";
    }
    if (data.tukey_rmse?.length) renderTabela("tabela-tukey", data.tukey_rmse);
    if (data.diebold_mariano?.length) renderTabela("tabela-dm", data.diebold_mariano);
    if (data.importancia_permutacao?.length) renderTabela("tabela-permutacao", data.importancia_permutacao);

    if (data.diagnostico_linear) {
      const dl = data.diagnostico_linear;
      document.getElementById("diag-sw").textContent   = `W=${dl.shapiro_W} (p=${dl.shapiro_p})`;
      document.getElementById("diag-bp").textContent   = `LM=${dl.bp_lm} (p=${dl.bp_p})`;
      document.getElementById("diag-dw").textContent   = dl.dw;
      document.getElementById("diag-homo").textContent = dl.homoscedastico ? "✅ Sim" : "❌ Não";
    }

    await carregarGrafico("correlacao", "grafico-correlacao");
    showToast("✅ Análise estatística completa!", "ok");
  } catch (e) {
    showToast("Erro na análise.", "erro");
  } finally {
    setLoading("btn-estatisticas", false);
  }
}

/* ── Renderizadores de tabela ────────────────────────────── */
function renderTabela(id, rows) {
  const el = document.getElementById(id);
  if (!el || !rows?.length) return;
  const cols = Object.keys(rows[0]);
  el.innerHTML = `
    <div class="tabela-wrap">
      <table class="data-table">
        <thead><tr>${cols.map(c => `<th>${c}</th>`).join("")}</tr></thead>
        <tbody>${rows.map(row =>
          `<tr>${cols.map(c => `<td>${row[c] ?? "—"}</td>`).join("")}</tr>`
        ).join("")}</tbody>
      </table>
    </div>`;
}

function renderTabelaMetricas(metricas) {
  const el = document.getElementById("tabela-metricas");
  if (!el || !metricas?.length) return;
  const cols = Object.keys(metricas[0]);
  const corR2 = v => {
    if (typeof v !== "number") return "";
    if (v >= 0.8) return "style='background:rgba(45,191,90,.15);color:#1A8C3E;font-weight:700'";
    if (v >= 0.6) return "style='background:rgba(255,214,0,.12);color:#CC9900;font-weight:600'";
    if (v < 0)    return "style='background:rgba(224,85,85,.12);color:#CC2200'";
    return "";
  };
  el.innerHTML = `
    <div class="tabela-wrap">
      <table class="data-table">
        <thead><tr>${cols.map(c => `<th>${c}</th>`).join("")}</tr></thead>
        <tbody>${metricas.map(row =>
          `<tr>${cols.map(c =>
            `<td ${c === "R²" ? corR2(row[c]) : ""}>${typeof row[c] === "number" ? row[c].toLocaleString("pt-BR", {maximumFractionDigits:4}) : (row[c] ?? "—")}</td>`
          ).join("")}</tr>`
        ).join("")}</tbody>
      </table>
    </div>`;
}

/* ── Sliders dinâmicos ───────────────────────────────────── */
function initSliders() {
  const sliders = [
    ["prev-tm", "prev-tm-val", v => v + " °C"],
    ["prev-tx", "prev-tx-val", v => v + " °C"],
    ["prev-tn", "prev-tn-val", v => v + " °C"],
    ["prev-precip", "prev-precip-val", v => parseFloat(v).toLocaleString("pt-BR") + " mm"],
    ["prev-umid",   "prev-umid-val",   v => v + " %"],
    ["sl-test-size","sl-test-val",     v => Math.round(v*100) + "%"],
  ];
  sliders.forEach(([slId, valId, fmt]) => {
    const sl  = document.getElementById(slId);
    const out = document.getElementById(valId);
    if (!sl || !out) return;
    out.textContent = fmt(sl.value);
    sl.addEventListener("input", () => { out.textContent = fmt(sl.value); });
  });
}

/* ── Exportar ────────────────────────────────────────────── */
function exportar(tipo) {
  window.location.href = `/api/exportar?tipo=${tipo}`;
}

/* ── Navegação das abas do painel ────────────────────────── */
function showPainel(id) {
  document.querySelectorAll(".painel-section").forEach(el => el.classList.add("hidden"));
  document.querySelectorAll(".painel-tab-btn").forEach(el => el.classList.remove("active"));
  const sec = document.getElementById(`painel-${id}`);
  const btn = document.querySelector(`[data-painel="${id}"]`);
  if (sec) sec.classList.remove("hidden");
  if (btn) btn.classList.add("active");
}

/* ── Observa mudança de tema para regenerar gráficos ─────── */
const themeObserver = new MutationObserver(() => {
  const graficosVisiveis = document.querySelectorAll("[id^='grafico-'] img");
  if (graficosVisiveis.length === 0) return;
  const tipo = ["distribuicao","evolucao","metricas","real_previsto","importancia","correlacao"];
  tipo.forEach(t => {
    const el = document.getElementById(`grafico-${t}`);
    if (el?.querySelector("img")) carregarGrafico(t);
  });
});
themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

/* ── Init ────────────────────────────────────────────────── */
document.addEventListener("DOMContentLoaded", () => {
  initSliders();
  updateStatus();
  setInterval(updateStatus, 30000);

  // Fecha o painel
  const btnFechar = document.getElementById("btn-fechar-painel");
  if (btnFechar) {
    btnFechar.addEventListener("click", () => {
      document.getElementById("painel-overlay").classList.add("hidden");
    });
  }

  // Fecha clicando fora
  const overlay = document.getElementById("painel-overlay");
  if (overlay) {
    overlay.addEventListener("click", e => {
      if (e.target === overlay) overlay.classList.add("hidden");
    });
  }
});
