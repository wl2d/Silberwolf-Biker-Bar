/* =========================================================
   SILBERWOLF — Scroll-Ebene

   Alles hier ist Zugabe: ohne JavaScript steht die Seite
   vollstaendig da. Die Klasse .js-anim wird inline im <head>
   gesetzt, damit nichts erst sichtbar wird und dann wegspringt.

   Wer im System reduzierte Bewegung eingestellt hat, bekommt
   die Seite ohne jede Animation.
   ========================================================= */
(() => {
  'use strict';

  const root = document.documentElement;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');

  if (reduced.matches) { root.classList.remove('js-anim'); return; }
  reduced.addEventListener('change', e => { if (e.matches) root.classList.remove('js-anim'); });

  const $$ = (sel, ctx = document) => Array.prototype.slice.call(ctx.querySelectorAll(sel));

  /* ---------------------------------------------------------
     1) Fortschrittslinie am oberen Rand
     --------------------------------------------------------- */
  const bar = document.createElement('div');
  bar.className = 'scroll-progress';
  bar.setAttribute('aria-hidden', 'true');
  document.body.appendChild(bar);

  /* ---------------------------------------------------------
     2) Ueberschriften bekommen eine Blende, aus der sie
        hochfahren — der Textinhalt bleibt unangetastet.
     --------------------------------------------------------- */
  const masked = [];
  $$('.hero h1, .wordmark, .section h2, .section--tight h1, .menu-section h3')
    .forEach(el => {
      if (el.dataset.masked) return;
      const inner = document.createElement('span');
      inner.className = 'rv-inner';
      while (el.firstChild) inner.appendChild(el.firstChild);
      el.appendChild(inner);
      el.classList.add('rv-mask');
      el.dataset.masked = '1';
      masked.push(el);
    });

  /* ---------------------------------------------------------
     3) Was ueberhaupt eingeblendet wird — im Markup steht dazu
        nichts, die Auswahl passiert hier.
     --------------------------------------------------------- */
  const GROUPS = [
    '.hero__kicker', '.wordmark', '.hero h1', '.hero__sub', '.hero__actions',
    '.section__head > *', '.eyebrow', '.lead',
    '.card', '.card--feature', '.event-row', '.room', '.gallery__item',
    '.menu-section', '.menu-item', '.info-block', '.form__field',
    '.section > .container > p', '.section > .container > h2',
    '.footer__grid > *',
  ];
  const seen = new Set();
  const targets = [];
  masked.forEach(el => { seen.add(el); targets.push(el); });
  GROUPS.forEach(sel => $$(sel).forEach(el => {
    if (seen.has(el) || el.closest('.nav')) return;
    seen.add(el); targets.push(el);
  }));

  // Staffelung innerhalb einer Reihe: Geschwister zaehlen mit.
  const counters = new Map();
  targets.forEach(el => {
    const key = el.parentElement || document.body;
    const i = counters.get(key) || 0;
    counters.set(key, i + 1);
    el.style.setProperty('--rv-i', Math.min(i, 7));
    el.classList.add('rv');
  });

  const io = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-in');
      io.unobserve(entry.target);
      if (entry.target.dataset.count) countUp(entry.target);
    });
  }, { rootMargin: '0px 0px -10% 0px', threshold: 0.06 });

  targets.forEach(el => io.observe(el));

  /* ---------------------------------------------------------
     4) Kennzahlen zaehlen hoch, sobald sie im Bild sind.
     --------------------------------------------------------- */
  const numbers = $$('.card .display').filter(el => /^\s*\d/.test(el.textContent));
  numbers.forEach(el => {
    const raw = el.textContent.trim();
    const m = raw.match(/^(\d+)(.*)$/);
    if (!m) return;
    if (m[1].length === 4 && Number(m[1]) > 1900) return;   // Jahreszahl
    el.dataset.count = m[1];
    el.dataset.suffix = m[2] || '';
    el.dataset.original = raw;
    io.observe(el);
    // Der Startwert wird erst gesetzt, wenn wirklich gezaehlt wird —
    // sonst stuende dort eine 0, falls die Animation nie ausloest.

  });

  function countUp(el) {
    if (el.dataset.counted) return;
    el.dataset.counted = '1';
    const to = Number(el.dataset.count);
    const suffix = el.dataset.suffix || '';
    const dur = 1100;
    el.textContent = '0' + suffix;
    const t0 = performance.now();
    const tick = (t) => {
      const p = Math.min(1, (t - t0) / dur);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(to * eased) + suffix;
      if (p < 1) requestAnimationFrame(tick);
      else el.textContent = el.dataset.original;
    };
    requestAnimationFrame(tick);
  }

  /* ---------------------------------------------------------
     5) Hero-Parallaxe, Navigation, Laufband-Tempo.
        Ein einziger rAF-Takt, nur Transform und Opacity.
     --------------------------------------------------------- */
  const hero      = document.querySelector('.hero');
  const heroBg    = document.querySelector('.hero__bg');
  const heroMark  = document.querySelector('.wordmark');
  const heroRight = document.querySelector('.hero__right') || document.querySelector('.hero__content');
  const nav       = document.querySelector('.nav');
  const marquee   = document.querySelector('.stripe__track');

  let marqueeAnim = null;
  if (marquee && marquee.getAnimations) {
    const a = marquee.getAnimations();
    if (a.length) marqueeAnim = a[0];
  }

  let lastY = window.scrollY;
  let ticking = false;

  function frame() {
    ticking = false;
    const y = window.scrollY;
    const dy = y - lastY;
    lastY = y;

    const docH = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.transform = `scaleX(${docH > 0 ? Math.min(1, y / docH) : 0})`;

    if (nav) nav.classList.toggle('nav--scrolled', y > 40);

    if (hero) {
      const h = hero.offsetHeight;
      const p = Math.max(0, Math.min(1, y / h));      // 0 … 1 durch den Hero
      // Das Objekt zieht nach oben aus dem Bild — nach unten wuerde es
      // an der Unterkante des Heros abgeschnitten.
      if (heroBg)    heroBg.style.transform    = `translate3d(0, ${p * -64}px, 0) scale(${1 + p * 0.04})`;
      if (heroMark)  heroMark.style.transform  = `translate3d(0, ${p * -70}px, 0)`;
      if (heroRight) heroRight.style.transform = `translate3d(0, ${p * -22}px, 0)`;
      if (heroMark)  heroMark.style.opacity    = String(1 - p * 0.7);
    }

    if (marqueeAnim) {
      // Das Band folgt der Scrollrichtung und zieht bei Tempo an.
      const speed = Math.max(-4, Math.min(4, dy / 6));
      const target = speed === 0 ? 1 : Math.sign(speed || 1) * (1 + Math.abs(speed));
      marqueeAnim.playbackRate += (target - marqueeAnim.playbackRate) * 0.12;
    }
  }

  function onScroll() {
    if (!ticking) { ticking = true; requestAnimationFrame(frame); }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  frame();
})();
