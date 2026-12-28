(()=>{
if(location.pathname!='/en/terminal'||window.llShell)return;
window.llShell=true;
const timer=setInterval(()=>{
 const box=document.querySelector('#os-chat-content'),frame=document.querySelector('#gstar-os-window');
 if(!box||!frame||!document.querySelector('.os-tab.active[data-channel=speaker]'))return;
 clearInterval(timer);
 const area=document.createElement('section');area.id='llShell';
 area.innerHTML=`<style>
 #llShell{flex:none;padding:6px 9px;background:#15273d;color:#eef6ff;font:14px system-ui;max-height:46dvh;overflow:auto;box-sizing:border-box;position:relative}
 #llShell .tools24{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:3px 0}
 #llShell :is(button,input,select){min-height:36px;font:14px system-ui!important;color:#eef6ff;background:#213953;border:1px solid #446181;border-radius:6px;padding:5px 8px;box-sizing:border-box;width:auto;max-width:100%}
 #llShell input[type=number]{width:75px}
 #llShell input[type=search]{flex:1;min-width:145px}
 #llShell .llactive{background:#65dec9;color:#102334}
 #llShell .shellStatus{font-size:13px;color:#93e5d7}
 #llShell [hidden],#os-chat-content .llNoMatch,html.ll-reading #os-carte-fond{display:none!important}
 #llShell .llRule{border-top:1px solid #39536d;padding:5px 0}
 #llShell button{cursor:pointer}
 #llShell .llHint{font-size:12px;color:#bed3e4}
 #os-chat-content .llMatched{outline:1px solid #65dec9;outline-offset:1px}
 @media(max-width:600px){#llShell :is(button,input,select){font-size:16px!important;min-height:41px}#llShell .llRule input[type=search]{min-width:100%}}
 </style><div class="tools24"><button id="llMore" aria-expanded="false">Advanced Search</button><span class="shellStatus" role="status"></span><button id="llClear" hidden>Clear</button></div>
 <div id="llEditor" hidden><div class="tools24"><select id="llType" aria-label="Shell type"><option value="">All shells</option><option value="weapon">Weapon</option><option value="armour">Armour</option></select><button id="llAdd">+ Effect</button><button class="llactive" id="llApply">Apply</button></div>
 <div id="llRules"></div><datalist id="llNames"></datalist>
 <div class="llHint">Loaded Speaker links only · All effects on one item · Base values before bonuses · Tap the item for details</div></div>`;
 box.before(area);
 const $=s=>area.querySelector(s),rules=$('#llRules'),editor=$('#llEditor'),stat=$('.shellStatus'),clear=$('#llClear'),more=$('#llMore');
 const norm=s=>s.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g,' ').trim();
 const clean=s=>s.replace(/\s+/g,' ').trim();
 const cache=new WeakMap(),names=new Set(['Attack statistics (SP) increase','Increases critical damage','Damage increases','Increases SP HP/MP','All resistances are increased']);
 let active=null,wait,lastSize=0;
 function add(){
  const row=document.createElement('div');row.className='tools24 llRule';
  row.innerHTML=`<input type="search" list="llNames" placeholder="Shell effect" aria-label="Shell effect"><select aria-label="Minimum rank"><option value="">Any rank</option><option>C+</option><option>B+</option><option>A+</option><option>S</option></select><input type="number" min="0" placeholder="Min" aria-label="Minimum"><input type="number" min="0" placeholder="Max" aria-label="Maximum"><button aria-label="Remove effect">×</button>`;
  row.querySelector('button').onclick=()=>{row.remove();if(!rules.children.length)add();resize()};rules.append(row);resize()
 }
 function resize(){
  if(window.llMobile)box.style.setProperty('max-height',Math.max(90,innerHeight-box.getBoundingClientRect().top-10)+'px','important')
 }
 function read(link){
  if(cache.has(link))return cache.get(link);
  const c0=document.querySelector('#os-carte-fond');
  if(c0&&c0.offsetWidth&&getComputedStyle(c0).visibility==='visible')return null;
  let card;
  document.documentElement.classList.add('ll-reading');
  try{
   link.click();card=document.querySelector('#os-carte-fond');
   if(!card)return null;
   const opts=[];
   for(const node of card.querySelectorAll('[class*="os-ex-opt--"]:not(.os-ex-opt--rune)')){
    const m=clean(node.textContent).match(/^[\[+ ]*([CBAS])\s*-\s*(.+?)\s*:\s*([0-9]+)\s*%?\s*(?:\(\+[^)]*\))?\s*\]?$/i);
    if(!m)continue;
    names.add(m[2]);opts.push({key:norm(m[2]),rank:'CBAS'.indexOf(m[1].toUpperCase()),value:+m[3]})
   }
   const desc=[...card.querySelectorAll('.os-carte-l:not([class*="os-ex-opt--"])')].map(e=>e.textContent).join(' ');
   const type=/melee\s*defen[cs]e|ranged\s*defen[cs]e|armour shell/i.test(desc)?'armour':/damage\s*:|weapon shell/i.test(desc)?'weapon':'';
   const result={opts,type};cache.set(link,result);return result
  }finally{card?.querySelector('.os-sp-fermer,.os-carte-fermer')?.click();document.documentElement.classList.remove('ll-reading')}
 }
 function matches(card){
  if(!card||!card.opts.length||active.type&&card.type!==active.type)return false;
  return active.rules.every(r=>card.opts.some(o=>o.rank>=r.rank&&o.value>=r.min&&o.value<=r.max&&(r.exact?r.key===o.key:r.key.split(' ').every(word=>o.key.includes(word)))))
 }
 function scan(){
  const msgs=[...box.querySelectorAll('.msg-speaker[data-id]')];
  let hits=0,checked=0;
  for(const msg of msgs){
   let ok=false;
   for(const link of msg.querySelectorAll('.os-objet--carte')){
    const data=active||!editor.hidden?read(link):null;
    const match=!!active&&matches(data);
    if(data?.opts.length)checked++;
    link.classList.toggle('llMatched',match);ok=ok||match
   }
   msg.classList.toggle('llNoMatch',!!active&&!ok);if(ok)hits++
  }
  if(names.size!==lastSize){lastSize=names.size;$('#llNames').replaceChildren(...Array.from(names).sort().map(n=>new Option(n,n)))}
  stat.textContent=active?hits+' messages · '+checked+' shell items':editor.hidden?'':checked+' shell items';
  clear.hidden=!active&&editor.hidden;more.classList.toggle('llactive',!!active);resize()
 }
 function toggle(open){
  editor.hidden=!open;more.setAttribute('aria-expanded',String(open));scan()
 }
 function apply(){
  const filters=[];
  for(const row of rules.children){
   const [input,rank,min,max]=row.querySelectorAll('input,select');
   let key=norm(input.value);
   if(['angriffsskillpunkte','angriffs skillpunkte','attack skill points','sl attack','sl damage'].includes(key))key='attack statistics sp';
   if(!min.validity.valid||!max.validity.valid||min.value&&max.value&&+min.value>+max.value){stat.textContent='Check Min and Max';return}
   filters.push({key,exact:[...names].some(n=>norm(n)===key),rank:rank.selectedIndex-1,min:+min.value,max:max.value===''?Infinity:+max.value})
  }
  active={type:$('#llType').value,rules:filters};toggle(false);box.scrollTop=box.scrollHeight
 }
 add();more.onclick=()=>toggle(editor.hidden);$('#llAdd').onclick=add;$('#llApply').onclick=apply;
 clear.onclick=()=>{active=null;rules.replaceChildren();$('#llType').value='';add();toggle(false)};
 area.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter'&&e.target.matches('input')){e.preventDefault();apply()}};
 new MutationObserver(()=>{if(!active&&editor.hidden)return;clearTimeout(wait);wait=setTimeout(scan,200)}).observe(box,{childList:true,subtree:true});
 new ResizeObserver(resize).observe(area);
},350)
})();
