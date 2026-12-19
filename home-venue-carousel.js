/* Independent, accessible photo carousels inside each homepage venue card. */
(() => {
  document.querySelectorAll('[data-home-venue-carousel]').forEach((card) => {
    const slides = [...card.querySelectorAll('.home-venue-slide')];
    const prev = card.querySelector('[data-home-venue-prev]');
    const next = card.querySelector('[data-home-venue-next]');
    const count = card.querySelector('[data-home-venue-count]');
    if (slides.length < 5 || !prev || !next || !count) return;
    let active = 0;
    const show = (index) => {
      active = (index + slides.length) % slides.length;
      slides.forEach((slide, i) => {
        slide.hidden = i !== active;
        slide.classList.toggle('is-active', i === active);
      });
      count.textContent = (active + 1) + ' / ' + slides.length;
    };
    prev.addEventListener('click', () => show(active - 1));
    next.addEventListener('click', () => show(active + 1));
    show(0);
  });
})();
