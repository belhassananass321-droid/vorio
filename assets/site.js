// Mobile menu
const toggle=document.querySelector('.mobile-toggle');
const links=document.querySelector('.navlinks');
if(toggle&&links){
  const setOpen=open=>{
    links.classList.toggle('open',open);
    document.body.classList.toggle('nav-open',open);
    toggle.setAttribute('aria-expanded',open?'true':'false');
    toggle.setAttribute('aria-label',open?'Close menu':'Open menu');
  };
  setOpen(false);
  toggle.addEventListener('click',()=>setOpen(!links.classList.contains('open')));
  links.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>setOpen(false)));
  window.addEventListener('resize',()=>{if(window.matchMedia('(min-width:961px)').matches)setOpen(false)});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')setOpen(false)});
}
document.querySelectorAll('[data-year]').forEach(el=>el.textContent=new Date().getFullYear());

// Pre-select a form option from ?topic= (e.g. /contact?topic=team)
const topic=new URLSearchParams(location.search).get('topic');
if(topic){document.querySelectorAll('select[name="help_with"] option').forEach(o=>{if(o.dataset.topic===topic)o.selected=true;});}

// Every form posts to FormSubmit, which emails anass@vorioadvisory.com.
document.querySelectorAll('form.js-send').forEach(form=>{
  form.addEventListener('submit',async e=>{
    e.preventDefault();
    const note=form.querySelector('.form-status');
    const btn=form.querySelector('button[type="submit"]');
    const show=(msg,err)=>{if(note){note.textContent=msg;note.hidden=false;note.classList.toggle('err',!!err);}};
    if(btn)btn.disabled=true;
    try{
      const res=await fetch(form.action.replace('formsubmit.co/','formsubmit.co/ajax/'),{method:'POST',headers:{'Accept':'application/json'},body:new FormData(form)});
      const data=await res.json().catch(()=>({}));
      if(!res.ok||String(data.success)==='false')throw new Error('send failed');
      show(form.dataset.ok||'Received. We will reply within one business day.');
      form.reset();
    }catch(err){
      show('Something went wrong and your message was not sent. Please email anass@vorioadvisory.com.',true);
    }finally{if(btn)btn.disabled=false;}
  });
});

// Reveal sections as they scroll into view
const io=('IntersectionObserver' in window)?new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}}),{threshold:.12}):null;
document.querySelectorAll('.reveal').forEach(el=>io?io.observe(el):el.classList.add('in'));
