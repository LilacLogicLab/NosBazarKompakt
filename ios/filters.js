(()=>{
if(location.pathname!='/en/bazar'||window.llOpen)return;
const d=s=>document.querySelector(s);
const style=document.createElement('style');
style.textContent=`
#llbar.folded{display:none!important}
#llbar{padding:16px!important;max-height:53dvh;overflow:auto}
#llbar .line{gap:14px}
#llbar label,#llbar .status,#llbar button,#llbar input[type=number]{font:normal 30px sans-serif!important}
#llbar button,#llbar input[type=number]{min-height:80px!important;border-radius:12px!important;padding:10px 16px!important;box-sizing:border-box}
#llbar input[type=number]{width:175px!important}
#llbar label{width:100%;display:grid;grid-template-columns:1fr 175px 175px;gap:12px;}
#llbar .status{order:10;width:100%;line-height:1.3!important}
#llbar .cards{color:#7df6da}
#llres .ll-val{font-size:20px}
#nosbazar-page .nb-av{width:100%!important;max-width:none!important;max-height:99dvh!important;box-sizing:border-box!important}
.nb-av:has(.ll-find) .nb-av-grille:has(input[data-s=c]){display:block!important;overflow:auto!important}
.nb-av .nb-av-col{width:100%!important;box-sizing:border-box!important}
.nb-av .nb-av-col .nb-av-opt{min-height:84px!important;height:auto!important;gap:14px!important;padding:10px 12px!important;box-sizing:border-box!important}
.nb-av .nb-av-col .nb-av-opt .t,.nb-av .nb-av-gr,.nb-av .nb-av-col .nb-av-opt{font-size:30px!important;line-height:1.25!important;white-space:normal!important}
.nb-av .nb-av-col input[type=checkbox]{width:44px!important;height:44px!important;flex-shrink:0}
.nb-av .nb-av-b-champs{font-size:28px!important;min-height:75px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.nb-av .nb-av-b-champs input{font-size:30px!important;width:145px!important;height:72px!important}
.nb-av .nb-av-ok,.nb-av .nb-av-x,.nb-av .nb-av-raz,.nb-av .nb-av-sorte{font-size:26px!important;min-height:64px!important;min-width:72px!important;line-height:1.1!important}
.nb-av .nb-av-tete,.nb-av .nb-av-haut,.nb-av .nb-av-sortes{height:auto!important;flex:none!important;min-height:65px!important}
.nb-av .ll-find{padding:15px 20px!important;background:#1e334b!important;color:white!important;border:2px solid #65dec9!important;border-radius:10px!important;font:30px sans-serif!important;width:98%!important;box-sizing:border-box!important;min-height:76px!important;margin:8px auto!important;flex:none!important}
.nb-av .nb-av-col .nb-av-b-sous,.nb-av .nb-av-col .nb-av-pastille,.nb-av .nb-av-haut .nb-av-compte{font-size:22px!important;line-height:1.2!important;height:auto!important}
.nb-av .nb-av-b{height:auto!important;max-height:none!important;overflow:visible!important}
.nb-av .nb-av-col .nb-av-opt input[type=checkbox]{appearance:auto!important;opacity:1!important;position:static!important;min-width:40px!important;min-height:40px!important;accent-color:#65dec9}
.nb-av .ll-skip{display:none!important}
`;
document.head.append(style);
function shell(){
 const av=d('.nb-av');if(!av)return;
 av.querySelector('.nb-av-sorte')?.click();
 const grid=av.querySelector('.nb-av-grille');if(!grid)return;
 let input=av.querySelector('.ll-find');
 if(input){input.value='';input.oninput();return}
 input=document.createElement('input');input.type='search';input.className='ll-find';input.placeholder='Find effect · e.g. Attack statistics';
 grid.before(input);
 function filter(){
  let q=input.value.trim().toLowerCase();
  if(['angriffsskillpunkte','sl attack','attack skill points'].includes(q))q='attack statistics';
  input.hidden=!!grid.querySelector('input[data-s]:not([data-s=c])');
  for(const label of grid.querySelectorAll('.nb-av-col .nb-av-opt')){
   const skip=!label.textContent.toLowerCase().includes(q)&&!label.querySelector(':checked');
   label.classList.toggle('ll-skip',skip);
   if(label.nextElementSibling?.classList.contains('nb-av-b'))label.nextElementSibling.classList.toggle('ll-skip',skip);
  }
 }
 input.oninput=filter;new MutationObserver(filter).observe(grid,{childList:true,subtree:true});filter()
}
window.llOpen=k=>{
 const cat=d('.nb-criteres select'),bar=d('#llbar');
 if(!cat||!bar)return false;
 const close=d('.nb-av-x');if(close?.offsetWidth)close.click();
 const choose=value=>{cat.value=value;cat.dispatchEvent(new Event('change',{bubbles:true}))};
 if(k===1){
  if(cat.value!=='specialiste')choose('specialiste');
  bar.classList.remove('folded');bar.scrollIntoView({block:'nearest'});return !bar.hidden
 }
 if(cat.value==='specialiste')choose(cat.options[0].value);
 const open=d('.nb-avance');if(!open||open.disabled)return false;
 open.click();shell();return true
};
if(location.hash==='#sp-filter'){
 const timer=setInterval(()=>{if(window.llOpen(1))clearInterval(timer)},500)
}
})()
