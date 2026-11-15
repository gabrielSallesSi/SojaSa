/* SojaPredict GO: interações da página
   Entradas ao rolar, contadores, chaves dos modelos, abas das fontes e acordeão do método.
   Autor: Gabriel Sá da Silveira, UEG Eng. Agrícola 2025/2026 */

(function () {
  const reduz = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Contador animado */
  function contar(el) {
    const alvo = +el.dataset.to;
    if (reduz || !alvo) { el.textContent = alvo.toLocaleString("pt-BR"); return; }
    const dur = 1400;
    let t0 = null;
    function passo(ts) {
      if (!t0) t0 = ts;
      const p = Math.min((ts - t0) / dur, 1);
      el.textContent = Math.round((1 - Math.pow(1 - p, 3)) * alvo).toLocaleString("pt-BR");
      if (p < 1) requestAnimationFrame(passo);
    }
    requestAnimationFrame(passo);
  }

  /* Entradas escalonadas: cada parte da seção entra com 70 ms de atraso */
  function iniciarEntradas() {
    const els = document.querySelectorAll(".rise, .shutter");
    if (!("IntersectionObserver" in window)) { els.forEach(e => e.classList.add("in")); return; }
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        const el = en.target;
        const irmaos = [...el.parentElement.querySelectorAll(":scope > .rise")];
        const i = Math.max(irmaos.indexOf(el), 0);
        el.style.transitionDelay = (i * 70) + "ms";
        el.classList.add("in");
        el.querySelectorAll(".count").forEach(contar);
        io.unobserve(el);
      });
    }, { threshold: 0.15, rootMargin: "0px 0px -6% 0px" });
    els.forEach(e => io.observe(e));
  }

  /* Chaves dos modelos */
  function iniciarChaves() {
    document.querySelectorAll("[data-band]").forEach(band => {
      const sw = band.querySelector(".switch");
      if (!sw) return;
      const alternar = () => {
        const on = sw.getAttribute("aria-checked") !== "true";
        sw.setAttribute("aria-checked", String(on));
        band.classList.toggle("is-on", on);
      };
      sw.addEventListener("click", e => { e.stopPropagation(); alternar(); });
      band.querySelector(".band-text")?.addEventListener("click", alternar);
    });
  }

  /* Abas das fontes de dados (conteúdo fiel ao dataset e aos scripts) */
  const FONTES = {
    inmet: {
      titulo: "Clima de oito estações",
      texto: "Normais climatológicas INMET 1991-2020 com anomalias anuais. Cada município é associado à estação automática mais próxima entre oito estações de Goiás (A001, A002, A041, A043, A044, A045, A046 e A048).",
    },
    ibge: {
      titulo: "Produção Agrícola Municipal",
      texto: "IBGE/SIDRA, tabela 1612, rendimento médio da soja em kg/ha. Os scripts de coleta consultam a API do SIDRA para os municípios produtores de Goiás.",
    },
    conab: {
      titulo: "Levantamentos de safra",
      texto: "Série histórica estadual da CONAB, de 2013/14 a 2024/25, com área plantada, produção e produtividade. Base da produtividade, ajustada por fator regional da SEAPA/GO.",
    },
  };
  function iniciarAbas() {
    const tabs = [...document.querySelectorAll("[data-fonte]")];
    const painel = document.getElementById("fonte-panel");
    const tit = document.querySelector("[data-fonte-title]");
    const desc = document.querySelector("[data-fonte-desc]");
    if (!tabs.length || !painel) return;
    function ativar(tab, foco) {
      tabs.forEach(t => { t.setAttribute("aria-selected", "false"); t.tabIndex = -1; });
      tab.setAttribute("aria-selected", "true"); tab.tabIndex = 0;
      if (foco) tab.focus();
      painel.setAttribute("aria-labelledby", tab.id);
      const f = FONTES[tab.dataset.fonte];
      painel.classList.add("is-swapping");
      setTimeout(() => { tit.textContent = f.titulo; desc.textContent = f.texto; painel.classList.remove("is-swapping"); }, reduz ? 0 : 200);
    }
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => ativar(t));
      t.addEventListener("keydown", e => {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        const n = (i + (e.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
        ativar(tabs[n], true);
      });
    });
  }

  /* Acordeão do método */
  function iniciarAcordeao() {
    const acc = document.querySelector("[data-accordion]");
    if (!acc) return;
    const etapas = [...acc.querySelectorAll(".stage")];
    etapas.forEach(st => {
      const btn = st.querySelector(".stage-name");
      const abrir = () => {
        etapas.forEach(o => { o.classList.remove("is-open"); o.querySelector(".stage-name").setAttribute("aria-expanded", "false"); });
        st.classList.add("is-open");
        btn.setAttribute("aria-expanded", "true");
      };
      btn.addEventListener("click", abrir);
      st.addEventListener("click", e => { if (!st.classList.contains("is-open") && e.target === st) abrir(); });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    iniciarEntradas();
    iniciarChaves();
    iniciarAbas();
    iniciarAcordeao();
  });
})();
