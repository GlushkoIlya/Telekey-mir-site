/* Inline playback for locally hosted camp video diaries and the homepage clip. */
(() => {
 const makePlayer=(src,poster,cls)=>{
   const v=document.createElement('video');v.className=cls||'camp-video-player';v.controls=true;v.preload='metadata';v.playsInline=true;
   v.setAttribute('controlsList','nodownload');v.src=src;if(poster)v.poster=poster;return v;
 };
 const loadJson=async path=>{try{const r=await fetch(path,{cache:'no-cache'});if(!r.ok)return [];const data=await r.json();return Array.isArray(data)?data:[];}catch(_){return [];}};
 const home=document.querySelector('#homepage-featured-video');
 if(home){
   const clip=makePlayer('videos/clips/season-highlight.mp4','videos/posters/season-highlight.jpg','camp-video-player camp-video-featured');
   clip.addEventListener('error',()=>{home.classList.add('video-not-ready');home.querySelector('.video-empty')?.removeAttribute('hidden');clip.remove();},{once:true});
   home.querySelector('.video-player-slot')?.appendChild(clip);
 }
 const list=document.querySelector('#video-diaries-list');
 if(list){
   loadJson('videos/diaries/manifest.json').then(items=>{
     if(!items.length){list.innerHTML='<p class="video-empty">Видео-дневники появятся здесь после загрузки роликов и заполнения списка публикаций.</p>';return;}
     list.replaceChildren();
     items.forEach(item=>{
       if(!item.file)return;
       const card=document.createElement('article');card.className='diary-video-card';
       const video=makePlayer(item.file,item.poster||'','diary-video-player');
       const title=document.createElement('h3');title.textContent=item.title||'Видео-дневник';
       const meta=document.createElement('p');meta.className='diary-video-meta';meta.textContent=item.shift||'Телекей КЭМП';
       card.append(title,meta,video);list.append(card);
     });
   });
 }
})();
