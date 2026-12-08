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
const io=('IntersectionObserver' in window)?new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const t=e.target;t.classList.add('in');io.unobserve(t);setTimeout(()=>t.classList.add('done'),1400);}}),{threshold:.12}):null;
document.querySelectorAll('.reveal').forEach(el=>io?io.observe(el):el.classList.add('in'));

const reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
// Count-up numbers
const counters=document.querySelectorAll('[data-count]');
const runCount=el=>{const end=+el.dataset.count,pre=el.dataset.pre||'',post=el.dataset.post||'';const t0=performance.now(),d=1600;
  const step=t=>{const k=Math.min(1,(t-t0)/d),v=Math.round(end*(1-Math.pow(1-k,3)));el.textContent=pre+v+post;if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)};
if(!reduce)counters.forEach(el=>{el.textContent=(el.dataset.pre||'')+'0'+(el.dataset.post||'');setTimeout(()=>runCount(el),900)});
// Cursor spotlight on cards
document.querySelectorAll('.card').forEach(c=>c.addEventListener('pointermove',e=>{const r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px')}));
// Twinkling sparks in dark sections
if(!reduce)document.querySelectorAll('.dark,.pagehero,.rhero').forEach(sec=>{for(let i=0;i<14;i++){const s=document.createElement('i');s.className='spark';s.style.left=Math.random()*100+'%';s.style.top=Math.random()*100+'%';s.style.animationDelay=(-Math.random()*5)+'s';s.style.animationDuration=(3+Math.random()*4)+'s';sec.appendChild(s)}});
// Nav shadow on scroll
const navEl=document.querySelector('.nav');
if(navEl)window.addEventListener('scroll',()=>navEl.classList.toggle('scrolled',scrollY>8),{passive:true});
// Services hub filter (Everything / Just starting / Ready to grow)
document.querySelectorAll('.lm-filters button').forEach(b=>b.addEventListener('click',()=>{
  const map=document.querySelector('.lifemap');if(!map)return;map.dataset.filter=b.dataset.f;
  b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'));}));
const qf=new URLSearchParams(location.search).get('path');
if(qf){const b=document.querySelector('.lm-filters button[data-f="'+qf+'"]');if(b)b.click();}
// Journey roadmap: fill the line and light up steps as you scroll
const rm=document.querySelector('.jmap');
if(rm){const line=rm.querySelector('.rm-line'),steps=[...rm.querySelectorAll('.rm-step')];
  const upd=()=>{const r=rm.getBoundingClientRect(),mid=innerHeight*.6;
    line.style.setProperty('--p',Math.max(0,Math.min(1,(mid-r.top)/r.height)));
    steps.forEach(s=>s.classList.toggle('on',reduce||s.getBoundingClientRect().top<mid));};
  upd();addEventListener('scroll',upd,{passive:true});addEventListener('resize',upd);}
