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

const loadedAt=Date.now();
document.querySelectorAll('[data-print]').forEach(b=>b.addEventListener('click',()=>window.print()));
// Every form posts to FormSubmit, which emails elijah@vorioadvisory.com.
document.querySelectorAll('form.js-send').forEach(form=>{
  form.addEventListener('submit',async e=>{
    e.preventDefault();
    const note=form.querySelector('.form-status');
    const btn=form.querySelector('button[type="submit"]');
    const show=(msg,err)=>{if(note){note.textContent=msg;note.hidden=false;note.classList.toggle('err',!!err);}};
    // Spam guards: a hidden honeypot, a minimum fill time, and at most 5 sends an hour from one browser.
    const hp=form.querySelector('input[name="_honey"]');
    if(hp&&hp.value){show(form.dataset.ok||'Received.');form.reset();return;}
    if(Date.now()-loadedAt<3000){show('Please take a moment to check your details, then send again.',true);return;}
    let log=[];try{log=JSON.parse(localStorage.getItem('vorio_sends')||'[]').filter(t=>Date.now()-t<3600000)}catch(_){}
    if(log.length>=5){show('You have sent several messages already. Please email elijah@vorioadvisory.com or book a call.',true);return;}
    try{log.push(Date.now());localStorage.setItem('vorio_sends',JSON.stringify(log))}catch(_){}
    const label=btn?btn.innerHTML:'';
    if(btn){btn.disabled=true;btn.classList.add('sending');btn.innerHTML='<span class="spin" aria-hidden="true"></span>Sending…';}
    const fail='Something went wrong and your message was not sent. Please email elijah@vorioadvisory.com or call (540) 242-2647.';
    const reset=()=>{if(btn&&btn.isConnected){btn.disabled=false;btn.classList.remove('sending');btn.innerHTML=label;}};
    // FormSubmit can take 20+ seconds to answer. The request is sent with keepalive, so it finishes even if the visitor
    // leaves the page; we show the confirmation as soon as it is safely on its way and only fall back if it fails.
    const body=new FormData(form);
    const sending=fetch(form.action.replace('formsubmit.co/','formsubmit.co/ajax/'),{method:'POST',headers:{'Accept':'application/json'},body,keepalive:true})
      .then(r=>r.json().catch(()=>({})).then(d=>{if(!r.ok||String(d.success)==='false')throw new Error(d.message||('HTTP '+r.status));return true}));
    let early;
    try{early=await Promise.race([sending,new Promise(r=>setTimeout(()=>r('pending'),1200))]);}
    catch(err){
      console.warn('Form not sent:',err.message);
      if(err instanceof TypeError){ // network blocked (for example inside an embedded preview): classic submit in a new tab
        try{form.target='_blank';HTMLFormElement.prototype.submit.call(form);show('Almost there: confirm your message on the page that just opened in a new tab.');reset();return;}catch(e2){}
      }
      show(fail,true);reset();return;
    }
    form.reset();
    const h=form.offsetHeight;const done=document.createElement('div');done.className='form-done';done.setAttribute('role','status');done.tabIndex=-1;
    done.style.minHeight=Math.min(h,420)+'px';
    done.innerHTML='<svg viewBox="0 0 52 52" aria-hidden="true"><circle cx="26" cy="26" r="24"/><path d="M15 27l7 7 15-15"/></svg><h2>Message sent</h2><p></p><p class="fd-sub">Need us sooner? Call <a href="tel:+15402422647">(540) 242-2647</a>.</p>';
    done.querySelector('p').textContent=(form.dataset.ok||'We will reply within one business day.').replace(/^(Received|Done)\.\s*/,'');
    form.replaceWith(done);done.focus({preventScroll:true});
    const rr=done.getBoundingClientRect();if(rr.top<80||rr.bottom>innerHeight)done.scrollIntoView({block:'center',behavior:reduce?'auto':'smooth'});
    if(early==='pending')sending.catch(err=>{console.warn('Form not sent:',err.message);done.classList.add('err');
      done.innerHTML='<h2>Message not sent</h2><p></p>';done.querySelector('p').textContent=fail;});
  });
});

// Reveal sections as they scroll into view
const io=('IntersectionObserver' in window)?new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const t=e.target;t.classList.add('in');io.unobserve(t);setTimeout(()=>t.classList.add('done'),1400);}}),{threshold:.12}):null;
document.querySelectorAll('.reveal').forEach(el=>io?io.observe(el):el.classList.add('in'));

const reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// Book page: switch between the 15- and 30-minute Cal.com calendars
// Book page: Cal.com official inline embed, one calendar per call length (loaded on first view)
(()=>{const box=document.getElementById('cal-inline');if(!box)return;const base=box.dataset.calBase;
  (function(C,A,L){const p=(a,ar)=>{a.q.push(ar)};const d=C.document;C.Cal=C.Cal||function(){const cal=C.Cal,ar=arguments;
    if(!cal.loaded){cal.ns={};cal.q=cal.q||[];d.head.appendChild(d.createElement('script')).src=A;cal.loaded=true}
    if(ar[0]===L){const api=function(){p(api,arguments)};const ns=ar[1];api.q=api.q||[];
      if(typeof ns==='string'){cal.ns[ns]=cal.ns[ns]||api;p(cal.ns[ns],ar);p(cal,['initNamespace',ns])}else p(cal,ar);return}
    p(cal,ar)}})(window,'https://app.cal.com/embed/embed.js','init');
  const open=document.getElementById('cal-open');const made={};
  const show=slug=>{box.querySelectorAll('.cal-pane').forEach(x=>x.hidden=x.dataset.slug!==slug);
    if(made[slug])return;made[slug]=1;const el=document.createElement('div');el.className='cal-pane';el.dataset.slug=slug;el.id='cal-'+slug;box.appendChild(el);
    const ns='v'+slug;Cal('init',ns,{origin:'https://app.cal.com'});
    Cal.ns[ns]('inline',{elementOrSelector:'#cal-'+slug,calLink:base+'/'+slug,config:{layout:'month_view',theme:'light'}});
    Cal.ns[ns]('ui',{theme:'light',hideEventTypeDetails:false,layout:'month_view',cssVarsPerTheme:{light:{'cal-brand':'#0B1D36'}}});
    Cal.ns[ns]('on',{action:'linkReady',callback:()=>box.classList.add('ready')});};
  show(box.dataset.calSlug);
  document.querySelectorAll('.bk-opt').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.bk-opt').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b?'true':'false')});
    const slug=b.dataset.cal.split('/').pop();show(slug);if(open)open.href=b.dataset.cal;if(innerWidth<900)box.scrollIntoView({block:'start',behavior:reduce?'auto':'smooth'});}));})();

// CIDK recordings: load and play only on screen; reduced motion keeps the still poster with a play button
(()=>{const vs=[...document.querySelectorAll('.cvid video')];if(!vs.length)return;
  const load=v=>{if(!v.src){v.src=v.dataset.src}};
  const set=(b,p)=>{b.classList.toggle('paused',p);b.setAttribute('aria-label',(p?'Play':'Pause')+' the CIDK recording')};
  vs.forEach(v=>{const b=v.parentNode.querySelector('.vbtn');v.userPaused=reduce;if(b){b.hidden=false;set(b,reduce);
    b.addEventListener('click',()=>{if(v.paused){v.userPaused=false;load(v);v.play().catch(()=>{});set(b,false)}else{v.userPaused=true;v.pause();set(b,true)}})}});
  if(!('IntersectionObserver' in window)){if(!reduce)vs.forEach(v=>{load(v);v.play().catch(()=>{})});return}
  const vio=new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;if(e.isIntersecting){if(!v.userPaused){load(v);v.play().catch(()=>{})}}else if(!v.paused)v.pause()}),{rootMargin:'200px 0px',threshold:.1});
  vs.forEach(v=>vio.observe(v));})();
requestAnimationFrame(()=>document.documentElement.classList.add('loaded'));
// Count-up numbers, started when they scroll into view
const runCount=el=>{const end=+el.dataset.count,pre=el.dataset.pre||'',post=el.dataset.post||'';const t0=performance.now(),d=700;
  const step=t=>{const k=Math.min(1,(t-t0)/d),v=Math.round(end*(1-Math.pow(1-k,3)));el.textContent=pre+(end>=10000?v.toLocaleString('en-US'):v)+post;if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)};
if(!reduce&&'IntersectionObserver' in window){const cio=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){cio.unobserve(e.target);runCount(e.target)}}),{threshold:.6});
  document.querySelectorAll('[data-count]').forEach(el=>cio.observe(el));}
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
// ---------------- GovCon Readiness Score quiz
(()=>{const box=document.getElementById('quiz'),dataEl=document.getElementById('quiz-data');if(!box||!dataEl)return;
  const Q=JSON.parse(dataEl.textContent).q,stage=box.querySelector('.quiz-stage'),bar=box.querySelector('.quiz-bar span'),
    cnt=box.querySelector('.quiz-count b'),back=box.querySelector('.quiz-back'),res=document.getElementById('quiz-result');
  let i=0,ans=[];
  const show=dir=>{const q=Q[i];cnt.textContent=i+1;bar.style.width=(i/Q.length*100)+'%';back.hidden=i===0;
    stage.innerHTML='<div class="qq '+(dir<0?'from-left':'')+'"><h2>'+q.t+'</h2><div class="qo">'+q.o.map((o,k)=>'<button type="button" data-k="'+k+'"'+(ans[i]===k?' class="sel"':'')+'><i>'+String.fromCharCode(65+k)+'</i>'+o[0]+'</button>').join('')+'</div></div>';
    stage.querySelectorAll('.qo button').forEach(b=>b.addEventListener('click',()=>{ans[i]=+b.dataset.k;b.classList.add('sel');
      setTimeout(()=>{if(i<Q.length-1){i++;show(1)}else finish()},260)}));};
  back.addEventListener('click',()=>{if(i>0){i--;show(-1)}});
  const finish=()=>{bar.style.width='100%';
    const pts=Q.map((q,k)=>q.o[ans[k]][1]),score=pts.reduce((a,b)=>a+b,0);
    const start=pts[0]<10||pts[6]===0;
    const weak=Q.map((q,k)=>({q,p:pts[k],k})).sort((a,b)=>a.p-b.p||a.k-b.k).filter(x=>x.p<10).slice(0,3);
    const [title,text]=score>=80?['You are ready to scale.','The foundations are in place. The gains now come from volume, contract vehicles and teaming.']
      :score>=50?['You are in the game. Now win more of it.','You can bid today. A few gaps are costing you bids you could win.']
      :score>=25?['The foundation is half built.','Finish the basics and you will be able to bid with confidence within weeks, not months.']
      :['You are at the starting line.','Good news: every step from here is clear, and we can do most of the paperwork for you.'];
    res.querySelector('.qr-title').textContent=title;res.querySelector('.qr-text').textContent=text;
    res.querySelector('.qr-moves').innerHTML=(weak.length?weak:[{q:{fix:'Add volume with a monthly proposal pack',s:'',name:'Monthly proposal packs',price:'custom quote'}}]).map(w=>'<li><a href="'+(w.q.s?'/services/'+w.q.s:'/pricing')+'"><b>'+w.q.fix+'</b><span>'+w.q.name+' · '+w.q.price+'</span></a></li>').join('');
    const pl=res.querySelector('.qr-path');pl.href=start?'/start':'/grow';pl.innerHTML=(start?'See the just-starting roadmap':'See the ready-to-grow roadmap')+'&nbsp;→';
    const f=document.getElementById('quiz-form');if(f){f.querySelector('[name=readiness_score]').value=score+'/100';
      f.querySelector('[name=answers]').value=Q.map((q,k)=>q.t+' → '+q.o[ans[k]][0]).join(' | ');}
    box.hidden=true;res.hidden=false;res.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});
    const num=res.querySelector('.qr-num b'),ring=res.querySelector('.qr-fill'),C=2*Math.PI*86;ring.style.strokeDasharray=C;ring.style.strokeDashoffset=C;
    requestAnimationFrame(()=>{ring.style.strokeDashoffset=C*(1-score/100)});
    if(reduce){num.textContent=score}else{const t0=performance.now();const st=t=>{const k=Math.min(1,(t-t0)/1400);num.textContent=Math.round(score*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(st)};requestAnimationFrame(st)}};
  res.querySelector('.quiz-again').addEventListener('click',()=>{i=0;ans=[];res.hidden=true;box.hidden=false;show(1);box.scrollIntoView({block:'center'})});
  show(1);})();
// ---------------- Certification fit checker
(()=>{const cc=document.querySelector('.cc');if(!cc)return;const a={},out=cc.querySelector('.cc-out');
  const C={'8a':['8(a) Business Development','/services/8a-business-development'],wosb:['WOSB / EDWOSB','/services/wosb-edwosb'],vosb:['VOSB','/services/vosb-sdvosb'],sdvosb:['SDVOSB','/services/vosb-sdvosb'],hub:['HUBZone','/services/hubzone']};
  const render=()=>{const hit=[],maybe=[];const add=(k,key)=>{if(a[k]==='y')hit.push(key);else if(a[k]==='u')maybe.push(key)};
    add('woman','wosb');add('dis','8a');add('hub','hub');
    if(a.vet==='y'&&a.sdv==='y')hit.push('sdvosb');else if(a.vet==='y'){hit.push('vosb');if(a.sdv==='u')maybe.push('sdvosb')}else if(a.vet==='u')maybe.push('vosb');
    const n=Object.keys(a).length;if(!n){return}
    const li=(arr,cls)=>arr.map(k=>'<a class="cc-hit '+cls+'" href="'+C[k][1]+'">'+C[k][0]+' →</a>').join('');
    out.innerHTML=(hit.length?'<p class="eyebrow">WORTH A CLOSER LOOK</p>'+li(hit,'y'):'')+(maybe.length?'<p class="eyebrow">CHECK WITH US</p>'+li(maybe,'u'):'')+
      (!hit.length&&!maybe.length?'<p class="muted">'+(n<5?'Keep going…':'No SBA program matches yet. You can still win full-and-open and small business set-asides. ')+'</p>':'')+
      '<a class="btn btn-primary" href="/free-analysis" style="margin-top:14px">Confirm it in a free company analysis&nbsp;→</a>';};
  cc.querySelectorAll('.cc-opts').forEach(g=>g.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{a[g.dataset.k]=b.dataset.v;
    g.querySelectorAll('button').forEach(x=>x.classList.toggle('sel',x===b));render()})));})();
// ---------------- Bid checklist counter
(()=>{const bc=document.querySelector('.bidcheck');if(!bc)return;const boxes=bc.querySelectorAll('input[type=checkbox]'),b=bc.querySelector('.bc-score b'),v=bc.querySelector('.bc-verdict');
  const upd=()=>{const n=[...boxes].filter(x=>x.checked).length;b.textContent=n;v.textContent=n>=12?' · Bid':n>=9?' · Bid with care':n?' · Think hard':'';v.className='bc-verdict '+(n>=12?'go':n>=9?'mid':'no')};
  boxes.forEach(x=>x.addEventListener('change',upd));})();

// Home stage tabs
document.querySelectorAll('.px-tabs').forEach(t=>{const bs=[...t.querySelectorAll('[role=tab]')],ps=[...t.querySelectorAll('.st-panel')];
  const go=i=>{bs.forEach((b,k)=>b.setAttribute('aria-selected',k===i?'true':'false'));ps.forEach((p,k)=>p.classList.toggle('on',k===i))};
  bs.forEach((b,i)=>{b.addEventListener('click',()=>go(i));b.addEventListener('mouseenter',()=>{if(matchMedia('(hover:hover)').matches)go(i)});
    b.addEventListener('keydown',ev=>{if(ev.key==='ArrowDown'||ev.key==='ArrowUp'){ev.preventDefault();const n=(i+(ev.key==='ArrowDown'?1:4))%5;bs[n].focus();go(n)}})});});
document.querySelectorAll('.st-mob').forEach(b=>b.addEventListener('click',()=>{const p=b.closest('.st-panel'),o=!p.classList.contains('open');p.classList.toggle('open',o);b.setAttribute('aria-expanded',o)}));
// Phone booking bar: shows once the visitor scrolls past the first screen
(()=>{const bar=document.querySelector('.m-bar');if(!bar)return;const up=()=>bar.classList.toggle('show',scrollY>innerHeight*.8);up();addEventListener('scroll',up,{passive:true});})();
