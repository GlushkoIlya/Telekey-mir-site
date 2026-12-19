/* Independent accessible photo carousels in homepage venue cards, with gentle autoplay. */
(() => {
  document.querySelectorAll('[data-home-venue-carousel]').forEach((card) => {
    const slides = [...card.querySelectorAll('.home-venue-slide')];
    const prev = card.querySelector('[data-home-venue-prev]');
    const next = card.querySelector('[data-home-venue-next]');
    const count = card.querySelector('[data-home-venue-count]');
    if (slides.length < 2 || !prev || !next || !count) return;
    let active = 0, timer = null;
    const show = (index) => {
      active = (index + slides.length) % slides.length;
      slides.forEach((slide, i) => {
        slide.hidden = i !== active;
        slide.classList.toggle('is-active', i === active);
      });
      count.textContent = (active + 1) + ' / ' + slides.length;
    };
    const stop = () => { if (timer) window.clearInterval(timer); timer = null; };
    const start = () => {
      stop();
      if (document.hidden || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      timer = window.setInterval(() => show(active + 1), 5000);
    };
    prev.addEventListener('click', () => { show(active - 1); start(); });
    next.addEventListener('click', () => { show(active + 1); start(); });
    card.addEventListener('mouseenter', stop);
    card.addEventListener('mouseleave', start);
    card.addEventListener('focusin', stop);
    card.addEventListener('focusout', start);
    show(0);
    start();
    card._homeVenueStop = stop;
    card._homeVenueStart = start;
  });
  document.addEventListener('visibilitychange', () => {
    document.querySelectorAll('[data-home-venue-carousel]').forEach(card => {
      if (document.hidden) card._homeVenueStop?.(); else card._homeVenueStart?.();
    });
  });
})();
