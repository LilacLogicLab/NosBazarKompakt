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
 for(const pt of pts.slice(-36).reverse()){
  svg.dispatchEvent(new PointerEvent('pointermove',{clientX:box.left+pt.x/svg.viewBox.baseVal.width*box.width,bubbles:true,pointerType:'mouse'}));
  const tip=document.querySelector('.nb-ref-bulle:not([hidden])');
  if(!tip)continue;
  const count=Number(([...tip.children].map(c=>c.textContent).join(' ').match(/([\d,]+) listings?\b/i)?.[1]||'').replace(/,/g,''));
  const point=parsePoint(tip.querySelector('.nb-ref-b-date')?.textContent||'',tip.querySelector('.nb-ref-b-l b')?.textContent||'',count);
  if(point){arr.push(point);if(arr[0].time-point.time>26*hour)break}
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
 <div class="tools"><select aria-label="Server" id="srv"></select><select id="threshold" aria-label="Minimum change"><option value="0">All moves</option><option value="5">5% or more</option><option value="10">10% or more</option><option value="20">20% or more</option></select><button class="go">Check prices</button></div>
 <div class="tools"><input placeholder="Exact English item name" maxlength="80"><button id="add">Add item</button><button id="recent">Check recent 25</button></div>
 <div class="state" role="status"></div><progress value="0" max="1"></progress>
 <div class="pair"><article><h3>▲ Biggest gains</h3><div class="up"></div></article><article><h3>▼ Biggest drops</h3><div class="down"></div></article></div>
 <div class="muted">Nostar.fr · Reference prices per unit, not completed sales. Latest usable check within 3 hours versus 24 ± 3 hours earlier. At least 3 listings per check. Times are local. Checks the watchlist. “Check recent 25” adds up to 25 names from the latest Bazaar page. Variants may share a price.</div>
 <details><summary>Watchlist &amp; skipped items</summary><div id="skips"></div></details></main>`;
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
 const defaults=["Angel's Feather","Full Moon Crystal","Soul Gem","Cellon (Level 8)","Wing of Friendship","Divine Recovery Potion","Shining Blue Soul","Shining Red Soul","Shining Green Soul","Fairy Booster","Power Seed","Ancelloan’s Blessing","Huge Recovery Potion","Gold Coin","Rainbow Pearl","Gillion Stone","Seed of Power","Cella","Soulstone Blessing","Small Ruby of Completion","Small Sapphire of Completion"];
 function load(key,d){try{return JSON.parse(localStorage.getItem('ll24.'+key))||d}catch{return d}}
 function save(key,v){try{localStorage.setItem('ll24.'+key,JSON.stringify(v))}catch{}}
 let names=load('names',defaults),rows=[],seq=0,running=false,done=0;
 const fmt=n=>n.toLocaleString('en-US'),time=t=>new Date(t).toLocaleString('en-GB',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});
 function draw(){
  let valid=rows.filter(r=>Date.now()-r.last.time<=3*hour);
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
  ui('#skips').replaceChildren();
  names.forEach((name,i)=>{
    const line=document.createElement('div');line.className='tools';
    const b=document.createElement('button');b.textContent='Remove';b.disabled=running;b.onclick=()=>{names.splice(i,1);rows=rows.filter(r=>r.name!==name);save('names',names);draw()};
    const hit=valid.find(r=>r.name===name);
    line.append(b,name+' · '+(hit?(hit.pct===0?'unchanged':'verified'):i<done?'no reliable pair':'not checked'));ui('#skips').append(line)
  });
  meter.max=names.length||1;meter.value=done;
  if(!running)state.textContent=valid.length+' comparable / '+names.length+' tracked · '+done+' checked this run'
 }
 function stop(){seq++;running=false;go.textContent='Check prices';draw()}
 async function scan(recent=false){
  if(running){stop();return}
  if(!names.length||!server.value)return;
  const token=++seq,s=server.value;running=true;done=0;rows=[];go.textContent='Stop';draw();
  try{
   if(current()!==s){getTabs().find(t=>t.innerText.trim()===s)?.click();await sleep(1500)}
   if(recent===true){
    const input=q('.nb-nom');input.value='';q('.nb-rechercher').click();
    for(let i=0;i<24;i++){
     await sleep(500);
     if(seq!==token)return;
     const latest=[...root.querySelectorAll('.nb-corps .nb-ligne')].filter(e=>e.querySelector('.nb-voir')).map(e=>e.querySelector('.nb-l-nom-t')?.textContent.trim()).filter(Boolean).slice(0,25);
     if(latest.length&&current()===s){
      names=[...new Set([...latest,...names])];save('names',names);break
     }
     if(i===23)throw Error('Recent items unavailable')
    }
   }
   for(const name of names){
    if(seq!==token)return;
    if(current()!==s)throw Error('Server unavailable');
    state.textContent=(done+1)+' / '+names.length+' · '+name;
    const input=q('.nb-nom');input.value=name;q('.nb-rechercher').click();
    for(let i=0;i<24;i++){
     await sleep(500);
     if(seq!==token)return;
     if(current()!==s)throw Error('Server changed');
     const found=[...root.querySelectorAll('.nb-ligne-objet')].filter(e=>e.querySelector('.nb-l-nom-t')?.textContent.trim().toLowerCase()===name.toLowerCase());
     if(!found.length){
      const simple=q('.nb-corps > .nb-ref .nb-ref-courbe svg');
      const items=[...root.querySelectorAll('.nb-corps .nb-ligne .nb-l-nom-t')];
      if(simple&&items.length&&items.every(e=>e.textContent.trim().toLowerCase()===name.toLowerCase())){
       const res=read(simple);if(res)rows.push({...res,name});break
      }
      if(i>=6&&q('.nb-corps')?.innerText&&!/searching/i.test(q('.nb-corps').innerText)&&!q('.nb-ref[hidden]'))break;
      continue
     }
     if(found.length!==1)break;
     const item=found[0];
     if(!item.classList.contains('is-ouvert')){if(!item.dataset.llExpand){item.dataset.llExpand='1';item.querySelector('button')?.click()}continue}
     const svg=item.nextElementSibling?.querySelector('.nb-ref-courbe svg');
     if(!svg)continue;
     const result=read(svg);
     if(result)rows.push({...result,name});
     break
    }
    done++;save(s,rows);draw();await sleep(1600)
   }
   if(seq===token)stop()
  }catch(e){if(token===seq){stop();state.textContent='Could not finish · '+e.message}}
 }
 function change(){stop();done=0;rows=load(server.value,[]).filter(r=>names.includes(r.name));draw()}
 server.onchange=()=>{change();scan()};go.onclick=()=>scan();ui('#recent').onclick=()=>{stop();scan(true)};ui('#threshold').onchange=draw;
 ui('#add').onclick=()=>{const name=field.value.trim();if(!name||names.some(n=>n.toLowerCase()===name.toLowerCase()))return;stop();names.unshift(name);save('names',names);field.value='';draw();scan()};
 field.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')ui('#add').click()};
 change();setInterval(draw,60000);
 if(!rows.some(r=>Date.now()-r.last.time<=3*hour))scan()
},400)
})()
