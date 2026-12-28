(()=>{
if(window.llMobile)return;
if(/Nostar is updating/i.test(document.title))return;
window.llMobile=true;
const isChat=location.pathname==='/en/terminal';
const meta=document.querySelector('meta[name=viewport]')||document.head.appendChild(document.createElement('meta'));
meta.name='viewport';meta.content='width='+(isChat?'device-width':'850')+',user-scalable=yes,maximum-scale=4';

(()=>{
const speaker=location.pathname==='/en/terminal', id=speaker?'#gstar-os-window':'#nosbazar-page';
const style=document.createElement('style');style.dataset.compact='1';
style.textContent=`
html,body{background:#101b2a!important;overflow:auto!important;margin:0!important;padding:0!important;height:auto!important}
body *:not(${id}):not(${id} *):not(:has(${id})):not(:is(#os-carte-fond,#os-runes-fond,.os-cal,.c-window-item,.c-window-skill,.c-window-buff,.c-window-objet,.c-window-item-info,.c-window-item-details,.c-window-npc)):not(:is(#os-carte-fond,#os-runes-fond,.os-cal,.c-window-item,.c-window-skill,.c-window-buff,.c-window-objet,.c-window-item-info,.c-window-item-details,.c-window-npc) *),iframe,dialog,[role=dialog]:not(.os-carte):not(.os-runes):not(.nb-av):not(.os-cal),.os-tabs,.os-header,.os-resize-handle,#os-live-intro,.nb-tete,[id*="google_ads"],ins.adsbygoogle{display:none!important}
body *:has(${id}){display:contents!important}
body ${id}{position:relative!important;inset:auto!important;margin:0 auto!important;width:100%!important;max-width:none!important;max-height:none!important;transform:none!important;visibility:visible!important;opacity:1!important;box-sizing:border-box!important;pointer-events:auto!important}
html body #nosbazar-page.nb-fenetre.nb-dans-page{display:flex!important;flex-direction:column!important;height:99vh!important;min-height:92vh!important} body #gstar-os-window{display:flex!important;flex-direction:column!important;height:99dvh!important;max-height:99dvh!important;min-height:0!important}

#nosbazar-page .nbia,#nosbazar-page .nbar-boutons,#nosbazar-page .nb-avis{display:none!important}
#nosbazar-page .nb-onglets{order:-1!important;margin:4px 0 8px!important;display:flex!important;gap:6px}
#nosbazar-page .nb-onglet{background:#1e334b!important;color:#effaff!important;border:none!important;border-radius:6px!important;padding:7px 18px!important;height:auto!important}
#nosbazar-page .nb-onglet.is-actif{background:#65dec9!important;color:#102334!important}
#nosbazar-page .nb-ligne{background:#172639!important;border-bottom:1px solid #2b3c50!important}
#nosbazar-page .nb-ligne:hover{background:#23415b!important}
#nosbazar-page .nb-criteres,#nosbazar-page .nb-pied,#nosbazar-page .nb-entete{background:#1e334b!important}
.os-objet{cursor:pointer!important;text-decoration:underline dotted;text-underline-offset:3px} #os-chat-content{flex:1!important;min-height:0!important;overflow:auto!important}
`;
function setup(){if(!document.documentElement)return;document.documentElement.append(style);observer.disconnect()}
const observer=new MutationObserver(setup);observer.observe(document,{childList:true});setup();
if(speaker)(()=>{
let n=0;const t=setInterval(()=>{let tab=document.querySelector('[data-channel=speaker]');
if(tab&&!tab.classList.contains('active'))tab.click();
if(++n>20)clearInterval(t)},300)})()
})();
;
(()=>{
if(location.pathname!='/en/bazar')return;
const init=setInterval(()=>{
 const root=document.querySelector('#nosbazar-page'),category=root?.querySelector('.nb-criteres select'),body=root?.querySelector('.nb-corps');
 if(!category||!body)return;
 clearInterval(init);
 const css=document.createElement('style');
 css.textContent=`
#llbar{background:#1e334b;color:#e3edf8;padding:8px 12px;border-top:1px solid #375471;font:13px 'Segoe UI';flex:none}
#llbar[hidden],.ll-filtered .nb-corps,.ll-filtered .nb-pied,.ll-filtered .nb-avis{display:none!important}
#llbar .line{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
#llbar .line+.line{margin-top:7px}
#llbar label{display:flex;align-items:center;gap:5px}
#llbar input,#llbar select,#llbar button{font:13px 'Segoe UI';background:#102236;color:#e3edf8;border:1px solid #42627c;border-radius:4px;padding:4px 7px;box-sizing:border-box;height:29px}
#llbar input[type=number]{width:75px}
#llbar button{cursor:pointer;background:#2e4965}
#llbar button:hover{background:#426080}
#llbar .primary{background:#65dec9;color:#102334;font-weight:bold}
#llbar .status{color:#a7dfdd;font-size:12px}
#llbar .caption{width:100px;font-weight:600}
#llbar input:invalid{border-color:#ff8c90}
#llres{overflow-y:auto;min-height:0;flex:1;background:#101b2a}
#llres .nb-ligne{min-height:47px}
#llres .ll-empty{padding:24px;color:#c3d7ea;text-align:center}
#llres .nb-l-det{white-space:normal}
#llres .ll-val{color:#69f7cf;font-weight:600;padding-left:8px}
`;
 document.head.append(css);
 const bar=document.createElement('div');bar.id='llbar';bar.hidden=true;
 root.querySelector('.nb-criteres').after(bar);
 const results=document.createElement('div');results.id='llres';results.hidden=true;body.after(results);
 let cache=null,kind='',locked=false,applied=false,timer,status,extra,perfection,points=[],last='';
 const elem=(tag,p,cls='',txt='')=>{let e=document.createElement(tag);e.className=cls;e.textContent=txt;p.append(e);return e};
 const button=(p,txt,fn,cls='')=>{let b=elem('button',p,cls,txt);b.type='button';b.onclick=fn;return b};
 function range(p,label,max=99999){
   let l=elem('label',p,'',label);
   return ['Min','Max'].map((t,k)=>{let b=elem('input',l);b.type='number';b.min=0;b.max=max;b.placeholder=t;b.ariaLabel=label+' '+t;b.oninput=changed;return b})
 }
 function changed(){clear();status.textContent='Click Apply or press Enter'}
 function valid(r){return r.every(e=>e.validity.valid)&&(!r[0].value||!r[1].value||+r[0].value<=+r[1].value)}
 function used(r){return r.some(b=>b.value!=='')}
 function ok(r,v){return !used(r)||Number.isFinite(v)&&(!r[0].value||v>=+r[0].value)&&(!r[1].value||v<=+r[1].value)}
 function clear(){
    applied=false;root.classList.remove('ll-filtered');results.hidden=true;results.replaceChildren();
 }
 function rebuild(){
    bar.classList.remove('folded');clear();cache=null;kind=category.value;bar.replaceChildren();bar.hidden=kind!=='specialiste';points=[];
    if(bar.hidden)return;
    extra=elem('div',bar);
    let line;
      line=elem('div',extra,'line');perfection=range(line,'Perfection',200);
      let box=elem('div',bar,'line');box.style.display='none';box.id='llpoints';
      for(let x of ['Attack','Defence','Element','HP/MP'])points.push(range(box,x,200));
      button(line,'SP points ▾',()=>{box.style.display=box.style.display==='none'?'flex':'none'});
    button(line,'Apply',()=>{status.textContent='Filtering…';setTimeout(apply,50)},'primary');button(line,'Reset',rebuild);
    status=elem('span',line,'status','Search for cards, then apply ranges');
    button(line,'Hide',()=>bar.classList.add('folded'),'fold');
    if(!/Golden Specialist Card Holder/i.test(root.querySelector('.nb-nom')?.value||''))button(line,'Find cards',()=>{
      const u=new URL(location.href);
      u.searchParams.set('q','Golden Specialist Card Holder');
      u.hash='sp-filter';location.assign(u.href);
    },'cards');
 }
 function check(row){
   let level=row.querySelector('.nb-l-ct .nb-ct-nv');
      if(!level||!row.querySelector('.nb-l-ct b')||!row.querySelector('[skadid="4240"]'))return false;
      let plus=[...level.textContent.matchAll(/\+(\d+)/g)];
      let v=plus.length>1?Number(plus[1][1]):0;
      if(!ok(perfection,v))return false;
      let hits=['spattack','spdefence','spelement','sphpmp'].every((k,i)=>{
        let stat=row.querySelector('.nb-od img[src*="/'+k+'.png"]')?.parentElement.textContent.match(/\d+/);
        return ok(points[i],stat?Number(stat[0]):NaN)
      });
      return hits;
 }
 function apply(){
   if(locked||bar.hidden)return;
   let ranges=[perfection,...points];
   if(!ranges.every(valid)){status.textContent='Check Min and Max';return}
   if(!ranges.some(used)){clear();status.textContent='No limits';return}
   clear();applied=true;
   if(!body.querySelector('.nb-info')){status.textContent='Open individual offers first';return}
   locked=true;watch.disconnect();
   let data=[],pages=0,more=false,all=[];
   const nav=cls=>root.querySelector('.nb-pied .'+cls+':not(:disabled)');
   const start=root.querySelector('.nb-num.is-actif')?.textContent;
   try{
     if(!cache){
     nav('nb-debut')?.click();
     do{
       let rows=[...body.querySelectorAll('.nb-info')].map(b=>b.closest('.nb-ligne')).filter(Boolean);
       all.push(...rows);
       pages++;
       more=!!nav('nb-suiv');if(!more||pages>=500)break;
       nav('nb-suiv').click()
     }while(true);
     if(start&&pages>1){
       let field=root.querySelector('.nb-page-aller input');
       if(field){field.value=start;field.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))}
       else [...root.querySelectorAll('.nb-num')].find(e=>e.textContent===start)?.click()
     }

     cache={all,more};
     }
     data=cache.all.filter(check);more=cache.more;
     let render=n=>{
       results.replaceChildren();
       if(!data.length)elem('div',results,'ll-empty','No matching listings with these values. Try a wider range or a different item.');
       for(let row of data.slice(n,n+100)){
         let copy=row.cloneNode(true);
         if(kind==='specialiste'){
           let label=copy.querySelector('.nb-ct-nv'),n=[...label.textContent.matchAll(/\+(\d+)/g)];
           elem('span',label,'ll-val','Perfection +'+(n[1]?.[1]||0));
         }
         for(let b of copy.querySelectorAll('.nb-info,.nb-l-nom,.nb-l-icone'))b.onclick=ev=>{ev.stopPropagation();row.querySelector('.nb-info')?.click()};
         results.append(copy);
       }
       if(data.length>100){
          let l=elem('div',results,'ll-empty');
          if(n)button(l,'Previous',()=>render(n-100));
          elem('span',l,'','  '+(n+1)+'–'+Math.min(n+100,data.length)+'  ');
          if(n+100<data.length)button(l,'Next',()=>render(n+100));
       }
       results.scrollTop=0
     };
     render(0);results.hidden=false;root.classList.add('ll-filtered');
     status.textContent=data.length+' matches'+(more?' · first 500 pages':'');
   }finally{locked=false;observe()}
 }
 const watch=new MutationObserver(()=>{cache=null;if(locked||bar.hidden)return;clearTimeout(timer);timer=setTimeout(()=>{if(bar.hidden)return;if(applied)apply()},350)});
 function observe(){watch.observe(body,{childList:true,subtree:false})}
 observe();bar.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();e.stopPropagation();apply()}};
 category.addEventListener('change',()=>{try{rebuild()}catch(err){bar.textContent=String(err)}});
 setInterval(()=>{if(kind!==category.value)rebuild()},400);
 rebuild()
},300)
})();



if(isChat){
 const timer=setInterval(()=>{
 const box=document.querySelector('#os-chat-content');
 if(!box)return;
 clearInterval(timer);
 for(let p=box.parentElement;p&&p.id!=='gstar-os-window';p=p.parentElement)p.style.setProperty('min-height','0','important');const input=document.createElement('input');input.placeholder='Filter loaded Speakers…';
 input.style.cssText='display:block;width:100%;padding:12px;background:#1e334b;color:white;font-size:16px;border:0;box-sizing:border-box';
 box.before(input);
 const frame=document.getElementById('gstar-os-window');
 function sizeChat(){for(const prop of ['height','max-height'])frame.style.setProperty(prop,window.innerHeight+'px','important');frame.style.setProperty('min-height','0','important');box.style.setProperty('max-height',Math.max(100,window.innerHeight-box.getBoundingClientRect().top-10)+'px','important')}
 sizeChat();window.addEventListener('resize',sizeChat);setTimeout(sizeChat,1000);
 function filter(){const q=input.value.trim().toLowerCase();for(const m of box.querySelectorAll('.msg-speaker'))m.style.setProperty('display',m.textContent.toLowerCase().includes(q)?'':'none','important')}
 input.oninput=filter;new MutationObserver(filter).observe(box,{childList:true,subtree:true});
 },350);
}
})()
