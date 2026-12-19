/* Inquiry form: prepares an email; no payment or booking is processed on this static demo site. */
(() => {
 const form=document.getElementById('inquiry-form');if(!form)return;
 form.addEventListener('submit',event=>{
  event.preventDefault();
  const data=new FormData(form);
  const subject=encodeURIComponent('Заявка на смену — Телекей КЭМП');
  const body=encodeURIComponent([
   'Имя родителя: '+(data.get('parent')||''),
   'Телефон для связи: '+(data.get('phone')||''),
   'Имя и возраст ребёнка: '+(data.get('child')||''),
   'Интересующая смена: '+(data.get('shift')||''),
   'Комментарий: '+(data.get('message')||'')
  ].join('\n'));
  window.location.href='mailto:info@telekeymir.ru?subject='+subject+'&body='+body;
 });
})();