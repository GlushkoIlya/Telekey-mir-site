/* Native-scroll photo carousels with keyboard/touch support and live counters. */
(() => {
  document.querySelectorAll('[data-venue-carousel]').forEach((carousel) => {
    const track = carousel.querySelector('.venue-carousel-track');
    const slides = [...track.querySelectorAll('figure')];
    const count = carousel.querySelector('[data-carousel-count]');
    const prev = carousel.querySelector('[data-carousel-prev]');
    const next = carousel.querySelector('[data-carousel-next]');
    if (!track || !slides.length || !count || !prev || !next) return;
    let active = 0;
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
      const target = Math.max(0, Math.min(slides.length - 1, index));
      track.scrollTo({left: slides[target].offsetLeft - track.offsetLeft, behavior:'smooth'});
    };
    prev.addEventListener('click', () => go(active - 1));
    next.addEventListener('click', () => go(active + 1));
    track.addEventListener('scroll', update, {passive:true});
    window.addEventListener('resize', update);
    update();
  });
})();
