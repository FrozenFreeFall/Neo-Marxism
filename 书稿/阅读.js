(()=>{
'use strict';
const $=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s));
const root=document.documentElement, small=matchMedia('(max-width:1000px)'), body=document.body;
const set=(k,v)=>{try{localStorage.setItem('mbook-'+k,v)}catch{}}, get=k=>{try{return localStorage.getItem('mbook-'+k)}catch{return null}};
let fs=Number(get('font'))||parseFloat(getComputedStyle(root).getPropertyValue('--text'));
function font(change=0){
  fs=Math.max(16,Math.min(26,fs+change));root.style.setProperty('--text',fs+'px');
  $('#smaller').disabled=fs<=16;$('#larger').disabled=fs>=26;
  if(change)set('font',fs);
}
function dark(n){
  root.classList.toggle('night',n);
  $('#dark').textContent=n?'日间':'夜间';
  $('#dark').setAttribute('aria-pressed',n);
}
dark(get('night')==='1');font();
$('#dark').onclick=()=>{const n=!root.classList.contains('night');dark(n);set('night',n?'1':'0')};
$('#smaller').onclick=()=>font(-1);
$('#larger').onclick=()=>font(1);
$('#print').onclick=()=>window.print();
function toggle(v){body.classList.toggle('toggle',v);$('#menu').setAttribute('aria-expanded',String(small.matches?v:!v))}
toggle(false);
small.addEventListener('change',()=>toggle(false));
$('#menu').onclick=()=>toggle(!body.classList.contains('toggle'));
$('#scrim').onclick=()=>toggle(false);
let search=$('#search'), entries=all('.entry'), groups=all('#entries h4');
const targets=entries.map(e=>document.getElementById(e.hash.slice(1)));
const catalogue=targets.map((t,i)=>[entries[i].textContent,...Array.from(t.children).filter(c=>!t.matches('#sources')||c.matches('p')).map(c=>c.textContent)].join(' ').toLowerCase());
search.oninput=()=>{
 const q=search.value.trim().toLowerCase();
 let count=0;
 entries.forEach((e,i)=>{e.hidden=q!==''&&!catalogue[i].includes(q);if(!e.hidden)count++});
 groups.forEach(g=>g.hidden=!!q);
 $('#hits').textContent=q?'找到 '+count+' 项':'';
 $('#entries').scrollTop=0;
};
search.onkeydown=e=>{if(e.key==='Enter')$('.entry:not([hidden])')?.click()};
$('#rail').addEventListener('click',e=>{if(small.matches&&e.target.closest('a')){search.blur();toggle(false)}});
const dlg=$('dialog');
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!dlg.open&&small.matches)toggle(false)});
document.addEventListener('click',e=>{
 if(e.target.closest('.cite')&&dlg.showModal){
   const note=e.target.closest('.cite');e.preventDefault();
   const node=document.getElementById(note.hash.slice(1)).cloneNode(true);
   node.removeAttribute('id');$('#note').replaceChildren(node);dlg.showModal();dlg.scrollTop=0;
 } else if(e.target.closest('dialog a'))dlg.close();
});
dlg.addEventListener('click',e=>{if(e.target===dlg){const b=dlg.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dlg.close()}});
let current=-1,waiting=false;
function draw(){
 waiting=false;
 $('#bar').style.width=(100*scrollY/Math.max(1,root.scrollHeight-innerHeight))+'%';
 let i=0;
 for(let k=0;k<targets.length;k++){if(targets[k].getBoundingClientRect().top<innerHeight*.24+45)i=k;else break}
 if(i===current)return;
 if(current>=0){entries[current].classList.remove('active');entries[current].removeAttribute('aria-current')}
 current=i;let link=entries[i];link.classList.add('active');link.setAttribute('aria-current','location');
 if(!search.value&&$('#rail').offsetWidth){
  const r=link.getBoundingClientRect(),c=$('#entries'),b=c.getBoundingClientRect();
  if(r.top<b.top||r.bottom>b.bottom)c.scrollTop+=r.top-(b.top+b.bottom)/2;
 }
}
function repaint(){if(!waiting){requestAnimationFrame(draw);waiting=true}}
addEventListener('scroll',repaint,{passive:true});addEventListener('resize',repaint);addEventListener('load',repaint);
all('img').forEach(i=>i.addEventListener('load',repaint));draw();
if(!$('#model'))return;
$('#model').oninput=()=>{
 const n=+$('#wage').value;
 $('#price').textContent=n;
 $('#need').style.width=(n/4)+'%';
 $('#nh').textContent=n/50;$('#sh').textContent=(400-n)/50;
 $('#rate').textContent='剩余价值 '+(400-n)+' 元，剩余价值率 '+(+((400-n)*100/n).toFixed(1))+'%。';
};
const calc=()=>{
 const inputs=all('#cash input'), output=$('#balance');
 if(inputs.some(x=>!x.value||!x.validity.valid)){output.textContent='请填写 0 至 1000 万之间的金额。';return}
 const [p,n,d,l]=inputs.map(i=>Number(i.value));
 if(l>p){output.textContent='收入减少的金额不能超过到手收入。';return}
 const delta=n=>(n>=0?'结余 ':'缺口 ')+Math.abs(n).toLocaleString('zh-CN',{maximumFractionDigits:2})+' 元';
 output.textContent='平常'+delta(p-n-d)+'，收入减少后'+delta(p-n-d-l)+'。';
};
$('#cash').oninput=calc;
$('#cash').onreset=()=>setTimeout(calc,0);
const compare=$('#compare');
function comparePay(){
 const status=$('#change'),chart=$('#compareBars');
 const numbers=all('#compare input');
 chart.hidden=true;
 if(numbers.some(x=>x.value===''||!x.validity.valid)){
  status.textContent='请填写完整的非负数字，每项最多 1000 万。';return;
 }
 const [payA,hoursA,costA,payB,hoursB,costB]=numbers.map(n=>n.valueAsNumber);
 if(hoursA<0.01||hoursB<0.01){status.textContent='两个月的投入时间都要至少为 0.01 小时。';return}
 const a=(payA-costA)/hoursA,b=(payB-costB)/hoursB;
 const delta=b-a, unit=x=>x.toLocaleString('zh-CN',{minimumFractionDigits:2,maximumFractionDigits:2});
 const max=Math.max(a,b,0.000001);
 if(a>=0&&b>=0){
  chart.hidden=false;
  $('#prevRate').textContent=unit(a)+' 元';$('#nextRate').textContent=unit(b)+' 元';
  all('#compareBars i b').forEach((el,i)=>el.style.width=([a,b][i]/max*100)+'%');
 }
 const details=chart.hidden?'上月每小时 '+unit(a)+' 元，本月 '+unit(b)+' 元。负数表示自付成本超过到账收入。':'';
 let result=Math.abs(delta)<0.005?'每小时所得基本持平。':'每小时'+(delta>0?'多 ':'少 ')+unit(Math.abs(delta))+' 元';
 if(Math.abs(delta)>=0.005){
  if(a>0&&b>=0)result+='，'+(delta>0?'上升 ':'下降 ')+Number((Math.abs(delta)*100/a).toFixed(2)).toLocaleString('zh-CN')+'%';
  result+='。';
 }
 status.textContent=details+result;
}
compare.oninput=comparePay;compare.onreset=()=>setTimeout(comparePay,0);comparePay();
all('form:not([method])').forEach(f=>f.onsubmit=e=>e.preventDefault());
$('#save').onclick=()=>{
 const lines=all('#sheet textarea').map(t=>t.previousSibling.textContent+'\r\n'+t.value);
 const url=URL.createObjectURL(new Blob(['\uFEFF'+lines.join('\r\n\r\n')],{type:'text/plain;charset=utf-8'}));
 const a=document.createElement('a');a.href=url;a.download='我的实践记录.txt';a.click();
 setTimeout(()=>URL.revokeObjectURL(url),3000)
};
addEventListener('beforeprint',()=>{all('img').forEach(i=>i.loading='eager');all('textarea').forEach(t=>t.style.height=t.scrollHeight+4+'px')});
addEventListener('afterprint',()=>all('textarea').forEach(t=>t.style.height=''));
})();
