// Vorio premium prototype: quiet motion only.
requestAnimationFrame(()=>document.documentElement.classList.add('loaded'));
const hd=document.querySelector('.hd');
addEventListener('scroll',()=>hd&&hd.classList.toggle('scrolled',scrollY>8),{passive:true});
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);
  e.target.querySelectorAll('[data-count]').forEach(countUp);}}),{threshold:.15});
document.querySelectorAll('.rv,.month').forEach(el=>io.observe(el));
function countUp(el){const end=+el.dataset.count,pre=el.dataset.pre||'',suf=el.dataset.suf||'',t0=performance.now(),d=1400;
  const f=t=>{const k=Math.min(1,(t-t0)/d),v=Math.round(end*(1-Math.pow(1-k,3)));el.textContent=pre+v.toLocaleString('en-US')+suf;if(k<1)requestAnimationFrame(f)};requestAnimationFrame(f)}
