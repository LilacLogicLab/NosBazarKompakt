(()=>{
if(window.llWatch24)return;
window.llWatch24=true;
const hour=3600000, sleep=ms=>new Promise(r=>setTimeout(r,ms));
function parsePoint(text,price,count){
 const a=text.match(/(\d{1,2})\/(\d{1,2})\/(\d{2,4}),?\s+(\d{1,2}):(\d\d)\s*(AM|PM)/i);
 if(!a)return null;
 const time=+new Date(+a[3]+(a[3].length===2?2000:0),a[1]-1,+a[2],a[4]%12+(/PM/i.test(a[6])?12:0),+a[5]);
 const gold=Number(price.replace(/,/g,''));
 return Number.isSafeInteger(gold)&&gold>0&&count>=3?{time,gold,count}:null
}
function compare(points,now){
 const list=points.filter(Boolean).sort((a,b)=>b.time-a.time),last=list[0];
 if(!last||now-last.time>3*hour||last.time>now+5*60000)return null;
 const diff=p=>Math.abs(last.time-p.time-24*hour);
 const old=list.reduce((a,b)=>diff(a)<=diff(b)?a:b);
 if(!old||diff(old)>3*hour)return null;
 return {last,old,pct:100*(last.gold-old.gold)/old.gold}
}
function read(svg){
 const box=svg.getBoundingClientRect(),line=svg.querySelector('polyline');
 if(!box.width||!line)return null;
 const pts=Array.from(line.points),arr=[];
 try{
 for(const pt of pts.reverse()){
  svg.dispatchEvent(new PointerEvent('pointermove',{clientX:box.left+pt.x/svg.viewBox.baseVal.width*box.width,bubbles:true,pointerType:'mouse'}));
  const tip=document.querySelector('.nb-ref-bulle:not([hidden])');
  if(!tip)continue;
  const count=Number(([...tip.children].map(c=>c.textContent).join(' ').match(/([\d,]+) listings?\b/i)?.[1]||'').replace(/,/g,''));
  const point=parsePoint(tip.querySelector('.nb-ref-b-date')?.textContent||'',tip.querySelector('.nb-ref-b-l b')?.textContent||'',count);
  if(point){arr.push(point);if(arr[0].time-point.time>27*hour)break}
 }
 }finally{svg.dispatchEvent(new PointerEvent('pointerleave',{pointerType:'mouse'}))}
 return compare(arr,Date.now())
}
const init=setInterval(()=>{
 const root=document.querySelector('#nosbazar-page'),q=s=>root?.querySelector(s);
 if(!q('.nb-rechercher')||!q('.nb-onglet.is-actif'))return;
 clearInterval(init);
 const phone=!!window.llMobile;
 if(phone)document.querySelector('meta[name=viewport]').content='width=device-width, initial-scale=1, maximum-scale=4';
 const panel=document.createElement('section');panel.id='ll24';root.append(panel);
 panel.innerHTML=`<style>
 #ll24{position:fixed;inset:0;z-index:2147483645;background:#0e1929;color:#edf6ff;font:15px/1.45 system-ui,sans-serif;overflow:auto;padding:16px;box-sizing:border-box;text-align:left;overscroll-behavior:contain}
 #ll24 main{max-width:980px;margin:auto;display:block}
 #ll24 h2,#ll24 h3{background:none!important;border:none!important;text-transform:none!important;box-shadow:none!important;padding:0!important}#ll24 h2{color:#f3f6ff;font:700 24px system-ui;margin:0 0 10px}
 #ll24 .tools{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:10px 0}
 #ll24 :is(button,input,select){border-radius:8px;border:1px solid #39536d;background:#1a3047;color:white;font:15px system-ui;padding:9px;min-height:42px;width:auto;box-sizing:border-box}
 #ll24 button{cursor:pointer}#ll24 input{min-width:100px;flex:1}
 #ll24 .go{background:#65dec9;color:#0d2430;font-weight:700}
 #ll24 .muted,#ll24 small{font:13px/1.5 system-ui;color:#aec4d9;display:block}
 #ll24 .pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(310px,100%),1fr));gap:16px;margin:16px 0}
 #ll24 article{background:#17283d;padding:12px;border-radius:12px;min-width:0}
 #ll24 .row{padding:12px 0;border-top:1px solid #344962;overflow-wrap:anywhere}
 #ll24 strong{float:right;margin-left:6px;color:#67ebc4}#ll24 .down strong{color:#ff979e}
 #ll24 h3{margin:0 0 12px;font:700 17px system-ui;color:#dfeafa}
 #ll24 .state{color:#88e4d7;white-space:normal}
 #ll24 details{margin-top:12px;color:#b8cce1}#ll24 summary{cursor:pointer}
 #ll24 progress{width:100%;accent-color:#65dec9;height:8px}
 </style><main><h2>24h movers</h2>
 <div class="tools"><select aria-label="Server" id="srv"></select><select id="threshold" aria-label="Minimum change"><option value="0">All moves</option><option value="5">5% or more</option><option value="10">10% or more</option><option value="20">20% or more</option></select><button class="go">Check all</button></div>
 <div class="tools"><input placeholder="Prioritize an item" maxlength="80"><button id="add">Check first</button><button id="recent">Refresh catalog</button></div>
 <div class="muted" id="coverage"></div><div class="state" role="status"></div><progress value="0" max="1"></progress>
 <div class="pair"><article><h3>▲ Biggest gains</h3><div class="up"></div></article><article><h3>▼ Biggest drops</h3><div class="down"></div></article></div>
 <div class="muted">Nostar.fr · Reference prices per unit, not completed sales. Latest usable check within 3 hours versus 24 ± 3 hours earlier. At least 3 listings per check. Times are local. Every item on all available Bazaar pages is included. Stale checks, too few units, ambiguous names and missing prices are excluded from the ranking. Results update as histories load. Variants may share a price.</div>
 <details><summary>Coverage &amp; skipped items</summary><div id="skips"></div></details></main>`;
 const ui=s=>panel.querySelector(s),server=ui('#srv'),go=ui('.go'),state=ui('.state'),field=ui('input'),meter=ui('progress');
 const getTabs=()=>[...root.querySelectorAll('.nb-onglet')].filter(e=>!e.disabled&&/^(Dragonveil|Undercity|FrosTale)$/i.test(e.innerText.trim()));
 function syncServers(){
  const tabs=getTabs(),values=tabs.map(t=>t.innerText.trim()),old=server.value;
  if(JSON.stringify(values)===JSON.stringify([...server.options].map(o=>o.value)))return;
  server.replaceChildren(...values.map(v=>new Option(v,v)));
  if(values.includes(old))server.value=old;
 }
 syncServers();setInterval(syncServers,2000);
 function current(){return q('.nb-onglet.is-actif')?.innerText.trim()}
 if(getTabs().some(t=>t.innerText.trim()===current()))server.value=current();

 const storage=s=>'ll24.catalog.2.'+s;
 const title=t=>t.trim().replace(/\s+/g,' ').toLowerCase();
 let items=[],seq=0,running=false,stamp=0,storageOK=true,loaded='',note='';
 window.llMarketSnapshot=()=>[loaded===server.value?loaded:'',items.filter(r=>r.status==='Verified'&&r.old&&r.last).map(r=>[r.id,r.name,r.old.gold,r.last.gold,r.last.time])];
 function save(){
  if(!loaded||!stamp)return;
  try{localStorage.setItem(storage(loaded),JSON.stringify({stamp,items}));storageOK=true}catch{storageOK=false}
 }
 function restore(){
  items=[];stamp=0;loaded=server.value;note='';
  try{
   const data=JSON.parse(localStorage.getItem(storage(loaded)));
   if(data&&Array.isArray(data.items)&&data.stamp>Date.now()-24*hour){items=data.items;stamp=data.stamp}
  }catch{storageOK=false}
 }
 const fmt=n=>n.toLocaleString('en-US'),time=t=>new Date(t).toLocaleString('en-GB',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});
 function draw(){
  const valid=items.filter(r=>r.last&&Date.now()-r.last.time<=3*hour);
  const done=items.filter(r=>r.status).length;
  ui('#coverage').textContent=items.length?done.toLocaleString('en-US')+' / '+fmt(items.length)+' checked · '+fmt(valid.length)+' comparable · '+fmt(done-valid.length)+' skipped'+(done<items.length?' · Partial ranking':'')+(storageOK?'':' · Session only'):'Reading all Bazaar pages…';
  for(const sign of [1,-1]){
   const box=ui(sign===1?'.up':'.down');box.replaceChildren();
   const matches=valid.filter(r=>sign*r.pct>0&&Math.abs(r.pct)>=+ui('#threshold').value).sort((a,b)=>Math.abs(b.pct)-Math.abs(a.pct));
   if(!matches.length)box.textContent=running?'Checking…':'No matching changes';
   for(const r of matches){
    const row=document.createElement('div');row.className='row';
    row.innerHTML='<strong></strong><b></b><div></div><small></small>';
    row.children[0].textContent=(sign>0?'+':'')+r.pct.toFixed(2)+'%';
    row.children[1].textContent=r.name;
    row.children[2].textContent=fmt(r.old.gold)+' → '+fmt(r.last.gold)+' Gold';
    row.children[3].textContent=time(r.old.time)+' → '+time(r.last.time)+' · '+fmt(r.last.count)+' listings';
    box.append(row)
   }
  }

  meter.max=items.length||1;meter.value=done;
  if(!running){
   go.textContent=items.length&&done<items.length?'Resume':'Check all';
   state.textContent=note||(done===items.length&&done?'Scan complete · '+loaded:'Paused');
  }
  if(ui('details').open)coverage()
 }
 function coverage(){
  const stats=new Map();const expanded=[...ui('#skips').querySelectorAll('details[open]')].map(e=>e.dataset.key);
  for(const item of items){
   const key=item.last&&Date.now()-item.last.time>3*hour?'Expired':item.status||'Pending';
   if(!stats.has(key))stats.set(key,[]);
   stats.get(key).push(item.name)
  }
  const box=ui('#skips');box.replaceChildren();
  for(const [key,names] of stats){
   const group=document.createElement('details'),head=document.createElement('summary');
   group.dataset.key=key;group.open=expanded.includes(key);head.textContent=key+' · '+fmt(names.length);group.append(head,document.createTextNode(names.join(' · ')));box.append(group)
  }
 }
 ui('details').ontoggle=coverage;
 function stop(message='Paused'){seq++;running=false;note=message;save();draw()}
 async function catalog(guard){
  const search=q('.nb-nom'),btn=q('.nb-rechercher');
  state.textContent='Loading all items on '+loaded+'…';
  const first=q('.nb-corps .nb-ligne');
  q('.nb-pied .nb-debut:not(:disabled)')?.click();
  if(search.value||!q('.nb-voir')){
   search.value='';
   if(first||!q('.nb-corps')?.innerText.match(/searching/i))btn.click();
  }
  for(let i=0;!q('.nb-corps .nb-voir');i++){
   guard();if(i===100)throw Error('Catalog unavailable · Retry');await sleep(300)
  }
  guard();
  q('.nb-pied .nb-debut:not(:disabled)')?.click();
  const total=Number(q('.nb-page-total')?.textContent.replace(/\D/g,'')||0);
  const expected=Number(q('.nb-pied')?.innerText.match(/([\d,]+) items? checked/i)?.[1].replace(/,/g,'')||0);
  const map=new Map(),seen=new Set();
  for(let n=1;;n++){
   guard();
   const page=q('.nb-num.is-actif')?.textContent.trim()||'1';
   if(seen.has(page)||Number(page)!==n)throw Error('Unexpected page · Refresh catalog');
   seen.add(page);
   const lines=[...root.querySelectorAll('.nb-corps .nb-ligne')].filter(e=>e.querySelector('.nb-voir'));
   if(!lines.length)throw Error('Empty page · Refresh catalog');
   for(const line of lines){
    const name=line.querySelector('.nb-l-nom-t')?.textContent.trim();
    const id=line.querySelector('[skadid]')?.getAttribute('skadid');
    if(!name||!id)throw Error('Missing item ID or name on page '+n);
    const age=line.querySelector('.nb-l-per')?.title||'';
    const checked=parsePoint(age,'1',3)?.time||0;
    const quantity=Number(line.querySelector('.nb-l-q')?.textContent.replace(/[^0-9]/g,'')||0);
    map.set(id,{id,name,checked,quantity})
   }
   state.textContent='Page '+n+(total?' / '+total:'')+' · '+fmt(map.size)+' items';
   const next=q('.nb-pied .nb-suiv:not(:disabled)');
   if(!next||n===total)break;
   next.click();
   for(let j=0;q('.nb-num.is-actif')?.textContent.trim()===page;j++){
    guard();if(j===40)throw Error('Page unavailable · Refresh catalog');await sleep(100)
   }
   if(n%4===0)await sleep(25)
  }
  if((total&&seen.size!==total)||(expected&&expected!==map.size))throw Error('Incomplete catalog · '+map.size+' of '+expected+' items. Retry');
  const all=[...map.values()],counts=new Map();
  for(const item of all)counts.set(title(item.name),(counts.get(title(item.name))||0)+1);
  const priority=new Set();
  try{for(const name of JSON.parse(localStorage.getItem('ll24.names')||'[]'))priority.add(title(name))}catch{}
  for(const item of all){
   if(counts.get(title(item.name))>1)item.status='Ambiguous name';
   else if(item.checked&&Date.now()-item.checked>3*hour)item.status='Stale catalog price';
   else if(item.quantity>0&&item.quantity<3)item.status='Fewer than 3 units'
  }
  return all.sort((a,b)=>Number(priority.has(title(b.name)))-Number(priority.has(title(a.name)))||b.quantity-a.quantity||b.checked-a.checked)
 }
 async function historyFor(item,guard){
  const name=title(item.name),input=q('.nb-nom'),button=q('.nb-rechercher');
  if(!input||!button||button.disabled)throw Error('Search unavailable · Resume later');
  input.value=item.name;button.click();
  let present=false;
  for(let i=0;i<90;i++){
   await sleep(500);guard();
   const body=q('.nb-corps'),msg=body?.innerText||'';
   if(/too many requests|rate limit|slow down|try again later|temporarily unavailable/i.test(msg.slice(0,200)))throw Error('Nostar unavailable · Resume later');
   if(!msg||/^searching/i.test(msg.trim())){
    if(i===40)state.textContent='Waiting for Nostar · '+item.name;
    continue
   }
   present=true;
   const matches=[...body.querySelectorAll('.nb-ligne-objet')].filter(e=>title(e.querySelector('.nb-l-nom-t')?.textContent||'')===name);
   if(matches.length>1)return 'Ambiguous name';
   const row=matches[0];
   let svg;
   if(row){
    if(!row.classList.contains('is-ouvert')){
     if(!row.dataset.llExpand){row.dataset.llExpand='1';row.querySelector('button')?.click()}
     continue
    }
    svg=row.nextElementSibling?.querySelector('.nb-ref-courbe svg')
   }else{
    const lines=[...body.querySelectorAll('.nb-ligne .nb-l-nom-t')];
    if(lines.length&&lines.every(e=>title(e.textContent)===name))svg=body.querySelector(':scope > .nb-ref .nb-ref-courbe svg')
   }
   if(svg){
    const result=read(svg);
    if(!result)return 'No reliable 24h pair';
    Object.assign(item,result);return 'Verified'
   }
   if(i>=6&&(!body.querySelector('.nb-ref[hidden]')||i>=18))return 'No exact history'
  }
  if(!present)throw Error('Nostar timed out · Resume later');
  return 'History unavailable'
 }
 async function scan(refresh=false){
  if(running){stop();return}
  if(!server.value)return;
  const token=++seq,s=server.value;
  const guard=()=>{if(token!==seq||s!==server.value||current()!==s)throw Error('Server changed')};
  running=true;note='';go.textContent='Stop';draw();
  try{
   if(current()!==s){getTabs().find(t=>t.innerText.trim()===s)?.click();await sleep(1500)}
   guard();
   if(refresh||!items.length||Date.now()-stamp>=24*hour){
    const all=await catalog(guard);guard();items=all;stamp=Date.now();save();draw();await sleep(1300)
   }
   while(true){
    guard();
    const item=items.find(r=>!r.status);if(!item)break;
    state.textContent='Checking '+item.name+' · '+s;
    const result=await historyFor(item,guard);guard();
    item.status=result;save();draw();await sleep(2000)
   }
   stop('')
  }catch(e){if(token===seq)stop(e.message)}
 }
 function change(){stop();restore();draw();if(!items.length||items.some(r=>!r.status))scan();else if(Date.now()-stamp>=3*hour)scan(true);else{note='Saved scan · '+time(stamp);draw()}}
 server.onchange=change;
 go.onclick=()=>scan(items.length>0&&items.every(r=>r.status));
 ui('#recent').onclick=()=>{stop();scan(true)};
 ui('#threshold').onchange=draw;
 ui('#add').onclick=()=>{
  const idx=items.findIndex(i=>title(i.name)===title(field.value));
  if(idx<0){state.textContent='Use an exact English name from the current catalog';return}
  const item=items[idx];
  if(item.status==='Ambiguous name'){state.textContent='Several items share this name';return}
  if(item.status==='Verified'&&Date.now()-item.last.time<=3*hour){state.textContent=item.name+' · '+item.pct.toFixed(2)+'%';return}
  items.splice(idx,1);delete item.status;delete item.last;delete item.old;delete item.pct;items.unshift(item);field.value='';save();if(!running)scan()
 };
 field.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')ui('#add').click()};
 change();setInterval(draw,60000);
},400)
})()
