(()=>{'use strict';
const $=id=>document.getElementById(id),frame=$('site-frame');
const pages=[['index.html','Главная'],['about.html','О нас'],['places.html','Площадки'],['offers.html','Смены'],['team.html','Команда'],['gallery.html','Медиа'],['projects.html','Проекты'],['parents.html','Родителям'],['faq.html','FAQ'],['contacts.html','Контакты']];
let entries=[],selected=null,generated='';
const styleProps=['display','position','box-sizing','width','min-width','max-width','height','min-height','max-height','margin','padding','flex','flex-direction','flex-wrap','flex-grow','flex-shrink','flex-basis','align-items','align-content','align-self','justify-content','gap','grid-template-columns','grid-template-rows','grid-column','grid-row','overflow','overflow-x','overflow-y','background','background-color','background-image','background-position','background-size','background-repeat','color','font-family','font-size','font-weight','font-style','line-height','letter-spacing','text-align','text-transform','text-decoration','white-space','word-break','border','border-top','border-right','border-bottom','border-left','border-radius','box-shadow','opacity','object-fit','object-position','aspect-ratio','transform','vertical-align','list-style','cursor'];
function auth(){if(sessionStorage.getItem('telekey-admin-authenticated')!=='1'){location.replace('admin.html');return false}return true}
function loadPage(){selected=null;entries=[];$('export').disabled=true;$('section').disabled=true;$('section').innerHTML='<option>Загрузка страницы…</option>';$('selected-title').textContent='Ничего не выбрано';$('selected-meta').textContent='Нажмите на секцию в окне предпросмотра.';$('preview-status').textContent='Загрузка…';$('code').value='';$('copy').disabled=true;$('download').disabled=true;generated='';frame.src=$('page').value+'?tilda-export-preview='+Date.now()}
function labelFor(el,i){const heading=el.querySelector('h1,h2,h3,.section-title,.inner-hero h1');const text=(heading?.textContent||el.getAttribute('aria-label')||el.className||el.tagName).replace(/\s+/g,' ').trim();return (i+1)+'. '+text.slice(0,64)}
function collect(){const doc=frame.contentDocument;if(!doc)return;const main=doc.querySelector('main')||doc.body;let nodes=[...main.children].filter(el=>!['SCRIPT','STYLE','NOSCRIPT'].includes(el.tagName));if(nodes.length===1&&nodes[0].tagName==='MAIN')nodes=[...nodes[0].children];const chrome=[...doc.querySelectorAll('.site-header,.site-footer')];nodes=[...new Set([...chrome,...nodes])];nodes=nodes.filter(el=>{const r=el.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(el).display!=='none'});entries=nodes;$('section').innerHTML='';nodes.forEach((el,i)=>{const op=document.createElement('option');op.value=String(i);op.textContent=labelFor(el,i);$('section').append(op)});$('section').disabled=!nodes.length;$('preview-status').textContent=nodes.length+' блоков доступно для выбора';if(!nodes.length)$('section').innerHTML='<option>На странице не найдены секции</option>';installPicker()}
function installPicker(){const doc=frame.contentDocument;if(!doc)return;const style=doc.createElement('style');style.id='tilda-export-picker-style';style.textContent='[data-tilda-export-hover]{outline:3px dashed #eb7722!important;outline-offset:-3px;cursor:crosshair!important}[data-tilda-export-selected]{outline:4px solid #583786!important;outline-offset:-4px}';doc.head.append(style);
doc.addEventListener('mouseover',e=>{const el=topNode(e.target);if(el){doc.querySelectorAll('[data-tilda-export-hover]').forEach(x=>x.removeAttribute('data-tilda-export-hover'));el.setAttribute('data-tilda-export-hover','1')}},true);
doc.addEventListener('click',e=>{const el=topNode(e.target);if(!el)return;e.preventDefault();e.stopPropagation();e.stopImmediatePropagation();choose(entries.indexOf(el))},true)}
function topNode(target){let node=target;while(node&&node.parentElement&&node.parentElement!==frame.contentDocument.body&&node.parentElement!== (frame.contentDocument.querySelector('main')||frame.contentDocument.body))node=node.parentElement;const main=frame.contentDocument.querySelector('main')||frame.contentDocument.body;if(node&&node.parentElement===main)return node;return entries.find(el=>el===target||el.contains(target))||null}
function choose(i){if(i<0||!entries[i])return;selected=entries[i];$('section').value=String(i);entries.forEach(el=>el.removeAttribute('data-tilda-export-selected'));selected.setAttribute('data-tilda-export-selected','1');$('selected-title').textContent=labelFor(selected,i).replace(/^\d+\.\s*/,'');$('selected-meta').textContent=selected.tagName.toLowerCase()+' · '+(selected.className&&typeof selected.className==='string'?selected.className:'секция')+' · '+Math.round(selected.getBoundingClientRect().width)+' px по ширине';$('export').disabled=false}
function cleanClone(root){const clone=root.cloneNode(true);const originals=[root,...root.querySelectorAll('*')],copies=[clone,...clone.querySelectorAll('*')];originals.forEach((el,i)=>{const cp=copies[i];if(!cp)return;if(['SCRIPT','STYLE','NOSCRIPT'].includes(el.tagName)||(el.tagName==='LINK'&&el.rel==='stylesheet')){cp.remove();return}[...cp.attributes].forEach(a=>{if(/^on/i.test(a.name)||a.name.startsWith('data-tilda-export'))cp.removeAttribute(a.name)});if(el.hasAttribute('src')){try{cp.setAttribute('src',new URL(el.getAttribute('src'),frame.contentWindow.location.href).href)}catch(_){}}if(el.hasAttribute('href')){try{const href=el.getAttribute('href');if(href&&!href.startsWith('#'))cp.setAttribute('href',new URL(href,frame.contentWindow.location.href).href)}catch(_){}}cp.removeAttribute('srcset');const cs=frame.contentWindow.getComputedStyle(el);const decl=styleProps.map(p=>{const v=cs.getPropertyValue(p);return v?p+':'+v+';':''}).join('');if(decl)cp.setAttribute('style',(cp.getAttribute('style')||'')+';'+decl)});return clone}
function exportMarkup(){if(!selected)return '';
const win=frame.contentWindow,root=selected,originalFrameWidth=frame.style.width;
frame.style.width='1440px';
const originals=[root,...root.querySelectorAll('*')];
const base=originals.map(el=>{const cs=win.getComputedStyle(el);return Object.fromEntries(styleProps.map(p=>[p,cs.getPropertyValue(p)]))});
originals.forEach((el,i)=>el.setAttribute('data-tk-responsive-id',String(i)));
const clone=cleanClone(root),fontFamilies=new Set();
originals.forEach(el=>{const f=win.getComputedStyle(el).fontFamily;if(f)fontFamilies.add(f)});
const imports=[];
if([...fontFamilies].some(f=>/Manrope/i.test(f)))imports.push('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
if([...fontFamilies].some(f=>/Montserrat Alternates/i.test(f)))imports.push('https://fonts.googleapis.com/css2?family=Montserrat+Alternates:wght@500;600;700;800&display=swap');
const fonts=imports.length?'<style>'+imports.map(u=>'@import url("'+u+'");').join('')+'</style>':'';
const wrapper=document.createElement('div');
wrapper.className='telekey-zero-import';
wrapper.setAttribute('style','width:100%;max-width:100%;box-sizing:border-box;');
wrapper.append(clone);
const rules=[];
[1200,980,640,480,360].forEach(width=>{
 frame.style.width=width+'px';
 const changes=[];
 originals.forEach((el,i)=>{
  const cs=win.getComputedStyle(el);
  const decl=styleProps.map(p=>{const v=cs.getPropertyValue(p);return v&&v!==base[i][p]?p+':'+v+' !important;':''}).join('');
  if(decl)changes.push('[data-tk-responsive-id="'+i+'"]{'+decl+'}');
 });
 if(changes.length)rules.push('@media (max-width:'+width+'px){'+changes.join('')+'}');
});
frame.style.width=originalFrameWidth;
originals.forEach(el=>el.removeAttribute('data-tk-responsive-id'));
const responsive=rules.length?'<style>'+rules.join('\n')+'</style>':'';
return '<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+fonts+'</head><body>'+wrapper.outerHTML+responsive+'</body></html>';
}
function guide(){const list=$('guide-list');list.innerHTML='';const steps=['Добавьте на страницу Tilda блок Zero Block.','Откройте Zero Block → меню с тремя точками → «Импорт из HTML».','Нажмите «Скачать HTML» и загрузите файл либо скопируйте весь документ и вставьте его в окно импорта. Стили уже встроены внутрь файла.','Нажмите «Подготовить к импорту». В настройках импорта используйте брейкпоинты из файла или добавьте контрольные ширины 1200, 980, 640, 480 и 360 px.','Выберите импорт как артборд, включите «Уменьшить вложенность групп» и импортируйте. Просмотрите каждый брейкпоинт, затем проверьте опубликованную страницу на реальных устройствах.'];steps.forEach(t=>{const li=document.createElement('li');li.textContent=t;list.append(li)});$('guide-title').textContent='Как импортировать в Zero Block';$('code-label').textContent='HTML + встроенный CSS для Zero Block'}
function build(){if(!selected)return;generated=exportMarkup();$('code').value=generated;$('copy').disabled=false;$('download').disabled=false;$('code-status').textContent='Готово: '+generated.length.toLocaleString('ru-RU')+' символов. Адаптивные состояния сформированы для 1200, 980, 640, 480 и 360 px.';guide()}
$('page').addEventListener('change',loadPage);$('reload').onclick=loadPage;$('section').addEventListener('change',()=>choose(Number($('section').value)));$('export').onclick=build;
$('copy').onclick=async()=>{if(!generated)return;try{await navigator.clipboard.writeText(generated);$('copy').textContent='Скопировано ✓';setTimeout(()=>$('copy').textContent='Копировать код',1800)}catch(_){$('code').focus();$('code').select();document.execCommand('copy');$('copy').textContent='Скопировано ✓'}};
$('download').onclick=()=>{if(!generated)return;const blob=new Blob([generated],{type:'text/html;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='telekey-zero-block.html';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000)};
frame.addEventListener('load',()=>{try{collect()}catch(e){$('preview-status').textContent='Не удалось прочитать страницу: '+e.message}});
if(auth())loadPage();
})();