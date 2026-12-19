/* Scrollable venue photo galleries with manual controls and gentle autoplay. */
(() => {
  document.querySelectorAll('[data-venue-carousel]').forEach((carousel) => {
    const track = carousel.querySelector('.venue-carousel-track');
    if (!track) return;
    const slides = [...track.querySelectorAll('figure')];
    const count = carousel.querySelector('[data-carousel-count]');
    const prev = carousel.querySelector('[data-carousel-prev]');
    const next = carousel.querySelector('[data-carousel-next]');
    if (!slides.length || !count || !prev || !next) return;
    let active = 0, timer = null;
    const update = () => {
      const center = track.scrollLeft + track.clientWidth * 0.25;
      let nearest = 0, distance = Infinity;
      slides.forEach((slide, index) => {
        const d = Math.abs(slide.offsetLeft - center);
        if (d < distance) { distance = d; nearest = index; }
      });
      active = nearest;
      count.textContent = (active + 1) + ' / ' + slides.length;
      prev.disabled = active === 0;
      next.disabled = active === slides.length - 1;
    };
    const go = (index) => {
      const target = (index + slides.length) % slides.length;
      track.scrollTo({left: slides[target].offsetLeft, behavior:'smooth'});
      active = target;
      count.textContent = (active + 1) + ' / ' + slides.length;
      prev.disabled = active === 0;
      next.disabled = active === slides.length - 1;
    };
    const stop = () => { if (timer) window.clearInterval(timer); timer = null; };
    const start = () => {
      stop();
      if (document.hidden || slides.length < 2 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      timer = window.setInterval(() => go(active + 1), 5000);
    };
    prev.addEventListener('click', () => { go(active - 1); start(); });
    next.addEventListener('click', () => { go(active + 1); start(); });
    track.addEventListener('scroll', update, {passive:true});
    carousel.addEventListener('mouseenter', stop);
    carousel.addEventListener('mouseleave', start);
    carousel.addEventListener('focusin', stop);
    carousel.addEventListener('focusout', start);
    window.addEventListener('resize', update);
    update();
    start();
    carousel._venueStop = stop;
    carousel._venueStart = start;
  });
  document.addEventListener('visibilitychange', () => {
    document.querySelectorAll('[data-venue-carousel]').forEach(carousel => {
      if (document.hidden) carousel._venueStop?.(); else carousel._venueStart?.();
    });
  });
})();
