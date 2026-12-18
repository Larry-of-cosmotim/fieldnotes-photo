const $=s=>document.querySelector(s), el=id=>$('#'+id),dialog=$('dialog')
let offset=0, eventName='', current, sequence=0, timer
function options(id,first,items){const x=el(id),v=x.value;x.replaceChildren(new Option(first,''),...items.map(a=>new Option(a,a)));x.value=v}
async function post(url,data){let r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});if(!r.ok)throw Error();return r.json()}
function detail(x){
 current=x;el('path').textContent=x.path;el('large').src='/image?large=1&id='+x.id
 el('original').textContent=[x.caption||'No caption yet',x.genre,x.flag].filter(Boolean).join(' · ')
 for(let k of ['star','checked'])el(k).checked=!!x[k]
 for(let k of ['manual','edit'])el(k).value=x[k]
 dialog.showModal()
}
async function load(start=0){
 const n=++sequence;offset=start
 let p=new URLSearchParams({offset,event:eventName})
 for(let k of ['q','year','tag','mode'])p.set(k,el(k).value)
 let d=await (await fetch('/list?'+p)).json();if(n!==sequence)return
 el('stats').textContent=d.stats.map((v,i)=>v.toLocaleString()+[' images',' captioned',' tagged'][i]).join('   ·   ')+(d.online?'   ·   Library connected':'   ·   Offline catalog')
 options('year','All years',d.years);options('tag','All genres',d.genres);if(!dialog.open)options('manual','Use automatic tag',d.genres)
 el('count').textContent=(eventName?eventName+' · ':'')+(d.items.length?(start+1)+'–'+(start+d.items.length)+' of '+d.count:'No matches')
 const grid=$('main');grid.replaceChildren()
 for(let x of d.items){
 let b=document.createElement('button'),im=new Image(),h=document.createElement('strong'),t=document.createElement('span')
 im.loading='lazy';im.alt='Preview unavailable';if(d.online)im.src='/image?id='+x.id
 h.textContent=(x.star?'★ ':'')+x.event;t.textContent=[x.tag,x.description||x.path.split('/').pop()].filter(Boolean).join(' · ')
 b.append(im,h,t);b.onclick=()=>detail(x);grid.append(b)
 }
 el('prev').disabled=!start;el('next').disabled=start+24>=d.count&&el('mode').value!='random'
}
el('next').onclick=()=>{load(el('mode').value=='random'?0:offset+24);scrollTo(0,0)}
el('prev').onclick=()=>{load(Math.max(offset-24,0));scrollTo(0,0)}
el('close').onclick=()=>dialog.close()
function reset(name=''){eventName=name;for(let k of ['year','tag','mode','q'])el(k).value='';load()}
el('event').onclick=()=>{dialog.close();reset(current.event)}
el('reset').onclick=()=>reset()
el('q').oninput=()=>{clearTimeout(timer);timer=setTimeout(()=>load(),350)}
for(let k of ['year','tag','mode'])el(k).onchange=()=>load()
el('save').onclick=async()=>{try{await post('/save',{id:current.id,edit:el('edit').value.trim(),manual:el('manual').value,star:el('star').checked,checked:el('checked').checked});dialog.close();load(offset)}catch{alert('Save failed')}}
el('batch').onclick=async()=>{el('batch').disabled=true;el('info').textContent='Sending captions only to Ollama…';try{let n=await post('/tag',{});el('info').textContent=n+' captions classified';load(offset)}catch{el('info').textContent='Local model busy or unavailable. Try later.'}finally{el('batch').disabled=false}}
load()
