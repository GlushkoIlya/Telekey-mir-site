/* Lightweight media viewer for locally hosted camp photos and videos. */
(() => {
 const images=[...document.querySelectorAll('.gallery-mosaic img,.photo-story-grid img,.offer-photo-strip img,.team-photo-row img,.team-department-media img')];
 if(!images.length)return;
 const layer=document.createElement('div');layer.className='media-lightbox';layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','Просмотр фотографии');
 layer.innerHTML='<button class="media-close" type="button" aria-label="Закрыть">×</button><button class="media-prev" type="button" aria-label="Предыдущее фото">‹</button><img alt=""><button class="media-next" type="button" aria-label="Следующее фото">›</button><p class="media-caption"></p>';
 document.body.appendChild(layer);
 const image=layer.querySelector('img'),caption=layer.querySelector('.media-caption');let current=0;
 const show=i=>{current=(i+images.length)%images.length;const item=images[current];image.src=item.currentSrc||item.src;image.alt=item.alt||'';caption.textContent=(item.alt||'')+' · '+(current+1)+' / '+images.length;layer.classList.add('open');document.body.style.overflow='hidden';layer.querySelector('.media-close').focus();};
 const close=()=>{layer.classList.remove('open');document.body.style.overflow='';image.removeAttribute('src');};
 images.forEach((item,i)=>{item.tabIndex=0;item.setAttribute('role','button');item.setAttribute('aria-label','Открыть фото: '+(item.alt||'фотография'));item.addEventListener('click',()=>show(i));item.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();show(i);}});});
 layer.querySelector('.media-close').addEventListener('click',close);
 layer.querySelector('.media-prev').addEventListener('click',()=>show(current-1));
 layer.querySelector('.media-next').addEventListener('click',()=>show(current+1));
 layer.addEventListener('click',e=>{if(e.target===layer)close();});
 document.addEventListener('keydown',e=>{if(!layer.classList.contains('open'))return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(current-1);if(e.key==='ArrowRight')show(current+1);});
})();

/* Shift photo carousels: autoplay on cards, manual fullscreen viewer on demand. */
(() => {
  const carousels = [...document.querySelectorAll('[data-shift-carousel]')];
  if (!carousels.length) return;
  const overlay = document.createElement('div');
  overlay.className = 'shift-gallery-viewer';
  overlay.setAttribute('role', 'dialog');
  overlay.setAttribute('aria-modal', 'true');
  overlay.setAttribute('aria-label', 'Фотографии смены');
  overlay.innerHTML = '<button class="shift-viewer-close" type="button" aria-label="Закрыть просмотр">×</button><button class="shift-viewer-prev" type="button" aria-label="Предыдущее фото">‹</button><figure><img alt=""><figcaption></figcaption></figure><button class="shift-viewer-next" type="button" aria-label="Следующее фото">›</button><div class="shift-viewer-count" aria-live="polite"></div>';
  document.body.appendChild(overlay);
  const viewerImage = overlay.querySelector('figure img');
  const caption = overlay.querySelector('figcaption');
  const count = overlay.querySelector('.shift-viewer-count');
  let activeCarousel = null, activeIndex = 0, returnFocus = null, touchStartX = 0;
  const imagesFor = carousel => [...carousel.querySelectorAll('.shift-carousel-image')];
  const paint = (carousel, index) => {
    const images = imagesFor(carousel);
    const next = (index + images.length) % images.length;
    carousel.dataset.activeIndex = String(next);
    images.forEach((img, i) => img.classList.toggle('is-active', i === next));
    carousel.querySelectorAll('.shift-carousel-dots span').forEach((dot, i) => dot.classList.toggle('is-active', i === next));
    if (carousel === activeCarousel) showViewerImage(next);
  };
  const showViewerImage = index => {
    if (!activeCarousel) return;
    const images = imagesFor(activeCarousel);
    activeIndex = (index + images.length) % images.length;
    const source = images[activeIndex];
    viewerImage.src = source.currentSrc || source.src;
    viewerImage.alt = source.alt || '';
    caption.textContent = source.alt || '';
    count.textContent = (activeIndex + 1) + ' / ' + images.length;
  };
  const closeViewer = () => {
    overlay.classList.remove('is-open');
    document.body.classList.remove('shift-viewer-open');
    viewerImage.removeAttribute('src');
    if (returnFocus) returnFocus.focus();
    activeCarousel = null;
  };
  carousels.forEach(carousel => {
    const images = imagesFor(carousel);
    if (!images.length) return;
    carousel.dataset.activeIndex = '0';
    let timer = null;
    const start = () => {
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || images.length < 2) return;
      stop();
      timer = window.setInterval(() => {
        if (!overlay.classList.contains('is-open') || activeCarousel !== carousel) {
          paint(carousel, Number(carousel.dataset.activeIndex || 0) + 1);
        }
      }, Number(carousel.dataset.interval || 4200));
    };
    const stop = () => { if (timer) window.clearInterval(timer); timer = null; };
    carousel.addEventListener('mouseenter', stop);
    carousel.addEventListener('mouseleave', start);
    carousel.addEventListener('focusin', stop);
    carousel.addEventListener('focusout', start);
    carousel.querySelector('.shift-carousel-open').addEventListener('click', event => {
      returnFocus = event.currentTarget;
      activeCarousel = carousel;
      showViewerImage(Number(carousel.dataset.activeIndex || 0));
      overlay.classList.add('is-open');
      document.body.classList.add('shift-viewer-open');
      overlay.querySelector('.shift-viewer-close').focus();
      stop();
    });
    carousel.addEventListener('keydown', event => {
      if (event.key === 'ArrowRight') paint(carousel, Number(carousel.dataset.activeIndex || 0) + 1);
      if (event.key === 'ArrowLeft') paint(carousel, Number(carousel.dataset.activeIndex || 0) - 1);
    });
    carousel._shiftStart = start;
    carousel._shiftStop = stop;
    start();
  });
  overlay.querySelector('.shift-viewer-close').addEventListener('click', closeViewer);
  overlay.querySelector('.shift-viewer-prev').addEventListener('click', () => showViewerImage(activeIndex - 1));
  overlay.querySelector('.shift-viewer-next').addEventListener('click', () => showViewerImage(activeIndex + 1));
  overlay.addEventListener('click', event => { if (event.target === overlay) closeViewer(); });
  overlay.addEventListener('touchstart', event => { touchStartX = event.changedTouches[0].screenX; }, {passive:true});
  overlay.addEventListener('touchend', event => {
    const delta = event.changedTouches[0].screenX - touchStartX;
    if (Math.abs(delta) > 45) showViewerImage(activeIndex + (delta < 0 ? 1 : -1));
  }, {passive:true});
  document.addEventListener('keydown', event => {
    if (!overlay.classList.contains('is-open')) return;
    if (event.key === 'Escape') closeViewer();
    if (event.key === 'ArrowRight') showViewerImage(activeIndex + 1);
    if (event.key === 'ArrowLeft') showViewerImage(activeIndex - 1);
  });
  document.addEventListener('visibilitychange', () => {
    carousels.forEach(carousel => document.hidden ? carousel._shiftStop() : carousel._shiftStart());
  });
})();
