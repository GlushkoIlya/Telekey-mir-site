/* Accessible horizontal photo carousel controls for the places page. */
(() => {
  const track = document.querySelector('[data-photo-carousel]');
  if (!track) return;
  const step = () => Math.min(track.clientWidth * 0.82, 380);
  document.querySelector('[data-carousel-prev]')?.addEventListener('click', () => track.scrollBy({left: -step(), behavior: 'smooth'}));
  document.querySelector('[data-carousel-next]')?.addEventListener('click', () => track.scrollBy({left: step(), behavior: 'smooth'}));
})();
