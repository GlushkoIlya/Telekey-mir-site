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
     const valid=items.filter(item=>(item.type==='vk'&&typeof item.embed==='string'&&/^https:\/\/vk\.ru\/video_ext\.php\?/.test(item.embed))||typeof item.file==='string');
     if(!valid.length){list.innerHTML='<p class="video-empty">Видео-дневники появятся здесь после добавления публикаций в список.</p>';return;}
     const groups=new Map();
     valid.forEach(item=>{
       const isFinal=/финальн(ый|ого) клип/i.test(item.title||'')||/финальн(ый|ого) клип/i.test(item.shift||'');
       const key=isFinal?'Финальные клипы':(item.shift||'Телекей КЭМП');
       if(!groups.has(key))groups.set(key,[]);
       groups.get(key).push(item);
     });
     list.replaceChildren();
     groups.forEach((groupItems,groupName)=>{
       const section=document.createElement('section');section.className='diary-video-group';
       const heading=document.createElement('div');heading.className='diary-video-group-heading';
       const title=document.createElement('h3');title.textContent=groupName;
       const count=document.createElement('span');count.textContent=groupItems.length+' '+(groupItems.length===1?'видео':groupItems.length<5?'видео':'видео');
       heading.append(title,count);
       const grid=document.createElement('div');grid.className='diary-video-grid';
       groupItems.forEach(item=>{
         const card=document.createElement('article');card.className='diary-video-card';
         const cardTitle=document.createElement('h4');cardTitle.textContent=item.title||'Видео-дневник';
         const meta=document.createElement('p');meta.className='diary-video-meta';meta.textContent=item.type==='vk'?'VK Видео · встроенный плеер':'Видео-дневник · Телекей КЭМП';
         const player=item.type==='vk'?makeVkPlayer(item.embed,cardTitle.textContent):makePlayer(item.file,item.poster||'','diary-video-player');
         card.append(cardTitle,meta,player);grid.append(card);
       });
       section.append(heading,grid);list.append(section);
     });
   });
 }
})();
