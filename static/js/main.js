/* ═══════════════════════════════════════════════════════════════
   SojaPredict GO — Inicialização Geral
   Contadores animados, reveal on scroll, barras de R², dark mode
   Autor: Gabriel Sá da Silveira — UEG Eng. Agrícola 2025/2026
═══════════════════════════════════════════════════════════════ */

/* ── Dark Mode ────────────────────────────────────────────── */
const THEME_KEY = 'sojapredict-theme';

function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem(THEME_KEY, theme);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  applyTheme(current === 'dark' ? 'light' : 'dark');
}

// Carrega tema salvo (ou preferência do sistema)
(function initTheme() {
  const saved = localStorage.getItem(THEME_KEY);
  if (saved) {
    applyTheme(saved);
  } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
    applyTheme('dark');
  } else {
    applyTheme('light');
  }
})();

/* ── Contador animado ─────────────────────────────────────── */
function animCount(id, target, dur = 1800) {
  const el = document.getElementById(id);
  if (!el) return;
  let start = null;
  function step(ts) {
    if (!start) start = ts;
    const progress = Math.min((ts - start) / dur, 1);
    const ease = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.round(ease * target);
    if (progress < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

/* ── Reveal on scroll ─────────────────────────────────────── */
const revealObserver = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.classList.add('visible');
      if (e.target.closest('.hero')) {
        setTimeout(() => {
          animCount('cnt-registros',  660);
          animCount('cnt-municipios',  55);
          animCount('cnt-modelos',      4);
          animCount('cnt-safras',       12);
        }, 400);
      }
    }
  });
}, { threshold: 0.12 });

/* ── Barras de R² ─────────────────────────────────────────── */
const barObserver = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      const fill = e.target.querySelector('.r2-fill');
      if (fill) {
        setTimeout(() => { fill.style.width = fill.dataset.target + '%'; }, 200);
      }
    }
  });
}, { threshold: 0.3 });

/* ── DOMContentLoaded ─────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  // Botão toggle
  const btn = document.getElementById('theme-toggle');
  if (btn) btn.addEventListener('click', toggleTheme);

  document.querySelectorAll('.reveal').forEach(el => revealObserver.observe(el));
  document.querySelectorAll('.model-card').forEach(c => barObserver.observe(c));

  // Menu mobile (hambúrguer)
  const burger = document.getElementById('nav-burger');
  const mobileMenu = document.getElementById('nav-mobile-menu');
  if (burger && mobileMenu) {
    const closeMenu = () => {
      mobileMenu.classList.remove('open');
      burger.setAttribute('aria-expanded', 'false');
    };
    burger.addEventListener('click', () => {
      const open = mobileMenu.classList.toggle('open');
      burger.setAttribute('aria-expanded', String(open));
    });
    mobileMenu.querySelectorAll('a').forEach(a => a.addEventListener('click', closeMenu));
    document.addEventListener('click', e => {
      if (!mobileMenu.classList.contains('open')) return;
      if (!mobileMenu.contains(e.target) && e.target !== burger && !burger.contains(e.target)) {
        closeMenu();
      }
    });
  }
});
