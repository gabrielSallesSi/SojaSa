/* SojaPredict GO: interações da página
   Efeitos inspirados em React Bits (BlurText, CountUp, Spotlight, Magnet),
   21st.dev (navbar, abas segmentadas) e Uiverse (botão de copiar), em JS puro.
   Autor: Gabriel Sá da Silveira, UEG Eng. Agrícola 2025/2026 */

(function () {
  const reduz = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fino = window.matchMedia("(pointer: fine)").matches;
  const THEME_KEY = "sojapredict-theme";

  /* Tema claro / escuro */
  function aplicarTema(t) {
    document.documentElement.setAttribute("data-theme", t);
    try { localStorage.setItem(THEME_KEY, t); } catch (e) {}
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", t === "dark" ? "#09090b" : "#fafafa");
  }
  function iniciarTema() {
    const btn = document.getElementById("theme-toggle");
    btn?.addEventListener("click", () => {
      const atual = document.documentElement.getAttribute("data-theme");
      aplicarTema(atual === "dark" ? "light" : "dark");
    });
  }

  /* BlurText: palavra por palavra */
  function iniciarBlurText() {
    document.querySelectorAll("[data-blur]").forEach(el => {
      let i = 0;
      const partir = node => {
        [...node.childNodes].forEach(n => {
          if (n.nodeType === 3) {
            const frag = document.createDocumentFragment();
            n.textContent.split(/(\s+)/).forEach(p => {
              if (!p) return;
              if (/^\s+$/.test(p)) { frag.appendChild(document.createTextNode(p)); return; }
              const s = document.createElement("span");
              s.className = "w";
              s.textContent = p;
              s.style.animationDelay = (120 + i++ * 70) + "ms";
              frag.appendChild(s);
            });
            n.replaceWith(frag);
          } else if (n.nodeType === 1) {
            if (n.classList.contains("grad")) {
              // mantém o gradiente contínuo: anima o bloco inteiro
              n.classList.add("w");
              n.style.animationDelay = (120 + i++ * 70) + "ms";
              i += 2;
            } else partir(n);
          }
        });
      };
      partir(el);
    });
  }

  /* CountUp */
  function contar(el) {
    const alvo = +el.dataset.to;
    if (reduz || !alvo) { el.textContent = alvo.toLocaleString("pt-BR"); return; }
    const dur = 1600; let t0 = null;
    const passo = ts => {
      if (!t0) t0 = ts;
      const p = Math.min((ts - t0) / dur, 1);
      el.textContent = Math.round((1 - Math.pow(1 - p, 4)) * alvo).toLocaleString("pt-BR");
      if (p < 1) requestAnimationFrame(passo);
    };
    el.textContent = "0";
    requestAnimationFrame(passo);
  }

  /* Entrada ao rolar, com escalonamento entre irmãos */
  function iniciarReveal() {
    document.querySelectorAll(".year-bars span").forEach((s, i) => s.style.setProperty("--i", i));
    const els = document.querySelectorAll(".reveal, .timeline li, .region");
    if (!("IntersectionObserver" in window)) { els.forEach(e => e.classList.add("in")); return; }
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        const el = en.target;
        const irmaos = [...el.parentElement.children].filter(c => c.classList.contains("reveal"));
        const idx = Math.max(irmaos.indexOf(el), 0);
        el.style.transitionDelay = Math.min(idx * 80, 400) + "ms";
        el.classList.add("in");
        el.querySelectorAll(".count").forEach(contar);
        setTimeout(() => { el.style.transitionDelay = ""; }, 1300);
        io.unobserve(el);
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
    els.forEach(e => io.observe(e));
  }

  /* Spotlight nos cartões */
  function iniciarSpotlight() {
    if (!fino) return;
    document.querySelectorAll(".spotlight").forEach(card => {
      card.addEventListener("pointermove", e => {
        const r = card.getBoundingClientRect();
        card.style.setProperty("--mx", (e.clientX - r.left) + "px");
        card.style.setProperty("--my", (e.clientY - r.top) + "px");
      });
    });
  }

  /* Botão magnético */
  function iniciarMagnet() {
    if (!fino || reduz) return;
    document.querySelectorAll(".magnet").forEach(b => {
      b.addEventListener("pointermove", e => {
        const r = b.getBoundingClientRect();
        const x = (e.clientX - r.left - r.width / 2) * 0.18;
        const y = (e.clientY - r.top - r.height / 2) * 0.28;
        b.style.transform = `translate(${x}px, ${y}px)`;
      });
      b.addEventListener("pointerleave", () => { b.style.transform = ""; });
    });
  }

  /* Navbar: sombra ao rolar e menu do celular */
  function iniciarNav() {
    const nav = document.querySelector(".nav");
    const onScroll = () => nav?.classList.toggle("scrolled", window.scrollY > 12);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    const burger = document.getElementById("nav-burger");
    const menu = document.getElementById("nav-mobile");
    if (!burger || !menu) return;
    const fechar = () => { menu.classList.remove("open"); burger.setAttribute("aria-expanded", "false"); };
    burger.addEventListener("click", () => {
      const aberto = menu.classList.toggle("open");
      burger.setAttribute("aria-expanded", String(aberto));
    });
    menu.querySelectorAll("a").forEach(a => a.addEventListener("click", fechar));
    document.addEventListener("click", e => { if (!nav.contains(e.target)) fechar(); });
  }

  /* Abas segmentadas: teste x validação cruzada */
  function iniciarAbasModelos() {
    const seg = document.querySelector(".seg");
    if (!seg) return;
    const tabs = [...seg.querySelectorAll("button")];
    const thumb = seg.querySelector(".seg-thumb");
    const mover = t => {
      thumb.style.width = t.offsetWidth + "px";
      thumb.style.transform = `translateX(${t.offsetLeft}px)`;
    };
    const ativar = t => {
      tabs.forEach(x => x.setAttribute("aria-selected", String(x === t)));
      mover(t);
      const m = t.dataset.metric;
      document.querySelectorAll(".model").forEach(card => {
        card.classList.add("swap");
        setTimeout(() => {
          card.querySelector('[data-k="r2"]').textContent = card.dataset[m + "R2"];
          card.querySelector('[data-k="rmse"]').textContent = card.dataset[m + "Rmse"];
          card.querySelector('[data-k="extra"]').textContent = card.dataset[m + "Extra"];
          card.classList.remove("swap");
        }, reduz ? 0 : 180);
      });
    };
    tabs.forEach(t => t.addEventListener("click", () => ativar(t)));
    requestAnimationFrame(() => mover(tabs.find(t => t.getAttribute("aria-selected") === "true") || tabs[0]));
    window.addEventListener("resize", () => mover(tabs.find(t => t.getAttribute("aria-selected") === "true")));
    document.fonts?.ready.then(() => mover(tabs.find(t => t.getAttribute("aria-selected") === "true")));
  }

  /* Copiar a referência */
  function iniciarCopiar() {
    document.querySelectorAll("[data-copy]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const alvo = document.querySelector(btn.dataset.copy);
        const label = btn.querySelector(".copy-label");
        try {
          await navigator.clipboard.writeText(alvo.innerText.trim());
          btn.classList.add("done"); if (label) label.textContent = "Copiado";
        } catch (e) {
          if (label) label.textContent = "Selecione e copie";
        }
        setTimeout(() => { btn.classList.remove("done"); if (label) label.textContent = "Copiar"; }, 2000);
      });
    });
  }

  /* Preenchimento dos sliders */
  function iniciarSliders() {
    document.querySelectorAll(".range input").forEach(inp => {
      const pintar = () => {
        const p = (inp.value - inp.min) / (inp.max - inp.min) * 100;
        inp.style.setProperty("--p", p + "%");
      };
      inp.addEventListener("input", pintar);
      pintar();
    });
  }

  iniciarBlurText();
  document.addEventListener("DOMContentLoaded", () => {
    iniciarTema();
    iniciarReveal();
    iniciarSpotlight();
    iniciarMagnet();
    iniciarNav();
    iniciarAbasModelos();
    iniciarCopiar();
    iniciarSliders();
  });
})();
