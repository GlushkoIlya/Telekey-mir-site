/* Video library: local MP4 files and externally hosted VK Video embeds. */
(() => {
 const makePlayer=(src,poster,cls)=>{
   const v=document.createElement('video');v.className=cls||'camp-video-player';v.controls=true;v.preload='metadata';v.playsInline=true;
   v.setAttribute('controlsList','nodownload');v.src=src;if(poster)v.poster=poster;return v;
 };
 const makeVkPlayer=(src,title)=>{
   const frame=document.createElement('iframe');
   frame.className='diary-video-embed';
   frame.src=src;
   frame.title=title;
   frame.loading='lazy';
   frame.allow='autoplay; encrypted-media; fullscreen; picture-in-picture; screen-wake-lock;';
   frame.setAttribute('allowfullscreen','');
   frame.setAttribute('frameborder','0');
   frame.setAttribute('referrerpolicy','strict-origin-when-cross-origin');
   return frame;
 };
 const loadJson=async path=>{try{const r=await fetch(path,{cache:'no-cache'});if(!r.ok)return [];const data=await r.json();return Array.isArray(data)?data:[];}catch(_){return [];}};
 const list=document.querySelector('#video-diaries-list');
 if(list){
   loadJson('videos/diaries/manifest.json').then(items=>{
     if(!items.length){list.innerHTML='<p class="video-empty">Видео-дневники появятся здесь после добавления публикаций в список.</p>';return;}
     list.replaceChildren();
     items.forEach(item=>{
       const isVk=item.type==='vk'&&typeof item.embed==='string'&&/^https:\/\/vk\.ru\/video_ext\.php\?/.test(item.embed);
       if(!isVk&&!item.file)return;
       const card=document.createElement('article');card.className='diary-video-card';
       const title=document.createElement('h3');title.textContent=item.title||'Видео-дневник';
       const meta=document.createElement('p');meta.className='diary-video-meta';meta.textContent=item.shift||'Телекей КЭМП';
       const player=isVk?makeVkPlayer(item.embed,title.textContent):makePlayer(item.file,item.poster||'','diary-video-player');
       card.append(title,meta,player);list.append(card);
     });
   });
 }
})();
