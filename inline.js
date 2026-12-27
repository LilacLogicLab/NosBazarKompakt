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
#llbar .effect{width:clamp(195px,26vw,400px)}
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
 let cache=null,kind='',locked=false,applied=false,filters=[],timer,menu,status,extra,perfection,points=[],last='';
 const names={arme:'Weapon',armure:'Armour',specialiste:'Specialist'};
 const elem=(tag,p,cls='',txt='')=>{let e=document.createElement(tag);e.className=cls;e.textContent=txt;p.append(e);return e};
 const button=(p,txt,fn,cls='')=>{let b=elem('button',p,cls,txt);b.type='button';b.onclick=fn;return b};
 const clean=s=>s.replace(/\s+/g,' ').trim();
 const norm=s=>clean(s.toLowerCase().replace(/[^a-z0-9]+/g,' '));
 function range(p,label,max=99999){
   let l=elem('label',p,'',label);
   return ['Min','Max'].map((t,k)=>{let b=elem('input',l);b.type='number';b.min=0;b.max=max;b.placeholder=t;b.ariaLabel=label+' '+t;b.oninput=changed;return b})
 }
 function changed(){clear();status.textContent='Click Apply or press Enter'}
 function valid(r){return r.every(e=>e.validity.valid)&&(!r[0].value||!r[1].value||+r[0].value<=+r[1].value)}
 function used(r){return r.some(b=>b.value!=='')}
 function ok(r,v){return !used(r)||Number.isFinite(v)&&(!r[0].value||v>=+r[0].value)&&(!r[1].value||v<=+r[1].value)}
 function effect(o){
    let m=clean(o.textContent).match(/^(.+?)\s*:?\s+(\d+)\s*%?\s*(?:\(\+[^)]*\))?\s*\+*$/);
    if(!m)return null;
    return [clean(m[1].replace(/^[SCAB]\s+/, '').replace(/\s*:$/,'')),Number(m[2])]
 }
 function options(){
    if(!menu)return;
    let items=new Set(kind==='arme'?['Attack statistics (SP) increase','Attack increased','Damage increases','Critical hit probability increases','Increases critical damage','Elemental skill points (SP) increase','Increases SP HP/MP']:['All defence powers are increased','All resistances are increased','Close attack dodge in PvP','Dodge of all PvP attacks']);
    for(let o of root.querySelectorAll('.nb-corps .nb-od,.nb-av-nom')){let m=effect(o);if(m)items.add(m[0]);else if(o.matches('.nb-av-nom'))items.add(clean(o.textContent))}
    if(cache)for(let row of cache.all)for(let o of row.querySelectorAll('.nb-od')){let m=effect(o);if(m)items.add(m[0])}
    menu.keys=new Set([...items].map(norm));menu.replaceChildren();for(let x of [...items].sort())elem('option',menu).value=x;
 }
 function addEffect(){
    let line=elem('div',extra,'line');elem('span',line,'caption',names[kind]+' effect');
    let input=elem('input',line,'effect');input.onfocus=()=>{try{input.showPicker()}catch{}};input.setAttribute('list','lloptions');input.placeholder='Choose or type an effect';input.oninput=changed;
    let r=range(line,'Value');let spec={input,r};filters.push(spec);
    if(filters.length>1)button(line,'Remove',()=>{filters=filters.filter(f=>f!==spec);line.remove();changed()});
    return line
 }
 function clear(){
    applied=false;root.classList.remove('ll-filtered');results.hidden=true;results.replaceChildren();
 }
 function rebuild(){
    clear();cache=null;kind=category.value;bar.replaceChildren();bar.hidden=!names[kind];menu=null;filters=[];points=[];
    if(bar.hidden)return;
    extra=elem('div',bar);
    let line;
    if(kind==='specialiste'){
      line=elem('div',extra,'line');perfection=range(line,'Perfection',200);
      let box=elem('div',bar,'line');box.style.display='none';
      for(let x of ['Attack','Defence','Element','HP/MP'])points.push(range(box,x,200));
      button(line,'SP points ▾',()=>{box.style.display=box.style.display==='none'?'flex':'none'});
    }else{
      menu=elem('datalist',bar);menu.id='lloptions';line=addEffect();options();
      button(line,'+ Effect',()=>{addEffect();changed()});
    }
    button(line,'Apply',()=>{status.textContent='Filtering…';setTimeout(apply,50)},'primary');button(line,'Reset',rebuild);
    status=elem('span',line,'status','Search first, then apply ranges');
 }
 function check(row){
   if(kind==='specialiste'){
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
   let effects=[...row.querySelectorAll('.nb-od')].map(effect).filter(Boolean);
   return filters.every(f=>{
      let key=norm(f.input.value);
      if(!key)return true;
      if(['angriffsskillpunkte','angriffs skillpunkte','attack skill points','sl attack','sl damage'].includes(key))key='attack statistics sp increase';
      let exact=menu.keys.has(key);
      return effects.some(([name,v])=>(exact?norm(name)===key:norm(name).includes(key))&&ok(f.r,v))
   })
 }
 function apply(){
   if(locked||bar.hidden)return;
   let ranges=kind==='specialiste'?[perfection,...points]:filters.map(f=>f.r);
   if(!ranges.every(valid)){status.textContent='Check Min and Max';return}
   if(kind!=='specialiste'&&filters.some(f=>!f.input.value.trim()&&used(f.r))){status.textContent='Choose an effect';return}
   if(!ranges.some(used)&&!filters.some(f=>f.input.value.trim())){clear();status.textContent='No limits';return}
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
     
     cache={all,more};options();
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
 const watch=new MutationObserver(()=>{cache=null;if(locked||bar.hidden)return;clearTimeout(timer);timer=setTimeout(()=>{if(bar.hidden)return;options();if(applied)apply()},350)});
 function observe(){watch.observe(body,{childList:true,subtree:false})}
 observe();bar.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();e.stopPropagation();apply()}};
 category.addEventListener('change',()=>{try{rebuild()}catch(err){bar.textContent=String(err)}});
 setInterval(()=>{if(kind!==category.value)rebuild()},400);
 rebuild()
},300)
})();

