/* Lightweight media viewer for locally hosted camp photos and videos. */
(() => {
 const images=[...document.querySelectorAll('.gallery-mosaic img,.photo-story-grid img,.offer-photo-strip img,.team-photo-row img')];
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