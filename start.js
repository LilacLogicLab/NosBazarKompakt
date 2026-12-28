(()=>{
if(window.__llGuard)return;
window.__llGuard=true;
const style=document.createElement('style');
style.textContent=`
html{background:#101b2a!important}
html:not(.ll-ready) body{opacity:0!important;pointer-events:none!important}
html:not(.ll-ready)::after{content:"Loading…";display:grid!important;place-items:center;position:fixed;inset:0;background:#101b2a;color:#87decf;font:16px system-ui;z-index:2147483647}
html.ll-offline:not(.ll-ready)::after{content:"Market unavailable · Refresh to retry"}
html body :is(.popup-overlay,.rp-overlay,.rp-select-overlay,.cd-overlay,#gstar-fullscreen-overlay,#os-jour-intro,#os-live-intro,#os-pause-intro,#os-maint-intro,.nb-avis,ins.adsbygoogle,iframe){display:none!important;visibility:hidden!important;pointer-events:none!important}
`;
const attach=()=>{if(document.documentElement){document.documentElement.append(style);obs.disconnect()}};
const obs=new MutationObserver(attach);obs.observe(document,{childList:true});attach();
let tries=0;
const timer=setInterval(()=>{
 const html=document.documentElement;
 if(!html)return;
 const target=window.llWatch24?'#ll24':location.pathname==='/en/terminal'?'.os-tab.active[data-channel=speaker]':'#nosbazar-page .nb-rechercher';
 if(location.pathname==='/en/terminal'&&document.readyState!=='loading'&&++tries<=100&&tries%5===1&&!document.querySelector(target))document.querySelector('.os-tab[data-channel=speaker]')?.click();
 if(document.readyState==='loading'||!document.querySelector(target)||!document.querySelector('style[data-compact]'))return;
 clearInterval(timer);
 setTimeout(()=>html.classList.add('ll-ready'),120)
},100);
setTimeout(()=>{if(!document.documentElement.classList.contains('ll-ready'))document.documentElement.classList.add('ll-offline')},18000)
})();
