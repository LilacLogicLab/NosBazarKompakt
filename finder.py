import re,json,unicodedata
from datetime import datetime,timedelta
from PySide6.QtWidgets import *
from PySide6.QtCore import QTimer,QUrl,Qt
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtGui import QColor
from tracker import servers,table,gold

BAZAAR=r"""
(()=>{
const root=document.querySelector('#nosbazar-page');
if(!root)return null;
const server=root.querySelector('.nb-onglet.is-actif')?.innerText.trim();
let rows=[];
for(let e of root.querySelectorAll('.nb-ligne')){
 if(!e.querySelector('.nb-info')) continue;
 const get=k=>e.querySelector('.nb-l-'+k)?.innerText.trim()||'';
 let stats={},effects=[];
 for(let o of e.querySelectorAll('.nb-od')){
 let stat=o.querySelector('img')?.src.match(/\/(spattack|spdefence|spelement|sphpmp)\.png/);
 if(stat)stats[stat[1]]=o.innerText;
 else effects.push(o.innerText);
 }
 let pl=[...(e.querySelector('.nb-ct-nv')?.textContent||'').matchAll(/\+(\d+)/g)];
 let perf=e.querySelector('[skadid="4240"]')&&e.querySelector('.nb-ct-nv')?Number(pl[1]?.[1]||0):null;
 rows.push({perf,source:'Bazaar',server,name:(Object.keys(stats).length===4?e.querySelector('.nb-l-sous')?.innerText.split(' Level ')[0]:'')||get('nom-t')||get('nom').split('\n')[0],who:get('ve'),price:get('p'),age:e.querySelector('.nb-l-per')?.title||'',stats,effects,detail:e.innerText});
}
return {rows,server,query:root.querySelector('.nb-nom')?.value,page:root.querySelector('.nb-num.is-actif')?.innerText||'1',
sort:root.querySelector('.nb-criteres select:last-of-type')?.value};
})()
"""
ALLPAGES=r"""
(()=>{const read=()=>""" + BAZAAR + r""";
let start=read();if(!start||!start.rows.length)return [];
let pages=[start],next=()=>document.querySelector('.nb-suiv:not(:disabled)');
const move=button=>button.dispatchEvent(new MouseEvent('click',{bubbles:true}));
let back=0;
try{
while(next()&&pages.length<500){
 move(next());back++;
 let p=read();if(p.page===pages.at(-1).page)break;
 pages.push(p)
}
}finally{while(back-->0){let b=document.querySelector('.nb-prec:not(:disabled)');if(b)move(b)}}
return pages.flatMap(p=>p.rows);
})()
"""
SPEAK=r"""
(()=>{
const box=document.querySelector('#os-chat-content');
if(!box||!document.querySelector('.os-tab.active[data-channel=speaker]'))return null;
let msgs=[...box.querySelectorAll('.msg-speaker[data-id]')];
if(!msgs.length)return {empty:box.innerText.slice(0,100)};
let past=new URL(location.href).searchParams.get('jour')||'Live';
let rows=[];
for(let e of msgs){
 const done=window.llSeen||(window.llSeen=new Set());
 if(done.has(e.dataset.id))continue;
 done.add(e.dataset.id);
 e.dataset.llDone='1';
 let links=[...e.querySelectorAll('.os-objet')];
 if(!links.length)links=[null];
 for(let el of links){
 let stats={},effects=[],detail='',perf=null;
 if(el?.classList.contains('os-objet--carte')){
 el.click();
 let c=document.querySelector('#os-carte-fond');
 if(c){
 for(let g of c.querySelectorAll('.os-sp-jauge')){
 let k=g.querySelector('img')?.src.match(/\/(spattack|spdefence|spelement|sphpmp)\.png/);
 if(k)stats[k[1]]=g.querySelector('div div')?.innerText;
 }
 effects=[...c.querySelectorAll('[class*="os-ex-opt--"]')].map(o=>o.innerText);
 detail=c.innerText;
 let pp=c.querySelector('.os-sp-amel')?.textContent.match(/\+(\d+)/);if(pp)perf=Number(pp[1]);
 c.querySelector('.os-sp-fermer,.os-carte-fermer')?.click();
 }
 }
 rows.push({perf,source:'Speaker',id:e.dataset.id,server:e.querySelector('.os-pastille--serveur')?.title||'',age:past+' '+(e.querySelector('.time')?.innerText||''),who:e.querySelector('.text')?.innerText||'',name:el?.innerText||'',price:'',stats,effects,detail:e.innerText+'\n'+detail});
 }
}
return {rows,count:msgs.length,first:msgs[0].dataset.id,day:past}
})()
"""
def norm(x):
    return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',x.lower()).encode('ascii','ignore').decode()))
def points(row):
    s=row.get('stats',{})
    if len(s)!=4:return [None]*4
    def val(k):
        n=re.search(r'\d+',str(s.get(k) or ''))
        return int(n[0]) if n else None
    return [val(k) for k in ['spattack','spdefence','spelement','sphpmp']]
def raw_options(row):
    for line in row['effects']:
        m=re.search(r'([0-9]+)\s*%?\s*(?:\(\+[^)]*\))?\s*[+\] .]*$',line.strip())
        if m:
            label=re.sub(r'^\s*[\[+ ]*[SCAB](?:\s*[-:]|\s+)\s*','',line[:m.start()]).strip(' +:[]').strip()
            if label:yield label,int(m[1])
def options(row):
    if '_options' not in row:row['_options']=list(raw_options(row))
    return row['_options']
def fits(v,b):
    return b==(None,None) or v is not None and (b[0] is None or v>=b[0]) and (b[1] is None or v<=b[1])
def match(r,e,b,sp):
    key=norm(e)
    if key in ['angriffsskillpunkte','angriffs skillpunkte','attack sl','sl attack','sl damage','attack skill points','angriffs sl','sl angriff']:key='attack statistics sp'
    if key or b!=(None,None):
        if not any(all(word in norm(label).split() for word in key.split()) and fits(n,b) for label,n in options(r)):return False
    return all(fits(v,rng) for v,rng in zip(points(r),sp))
def page_for(parent,path):
    from kompakt import Page,Block
    p=Page(parent);p.path=path;p.block=Block(p);p.setUrlRequestInterceptor(p.block)
    return p
def js(p,s,fn):
    p.runJavaScript('JSON.stringify('+s.strip()+')',lambda raw:fn(json.loads(raw) if raw else None))
class Finder(QWidget):
    def __init__(self,app):
        super().__init__();self.app=app;self.baz=[];self.chat={};self.token=0
        self.setStyleSheet('QLineEdit,QComboBox,QSpinBox,QHeaderView::section,QPlainTextEdit{padding:5px;background:#1e334b;color:#eff8ff;border:none} QPushButton{padding:7px 10px} QTableWidget{gridline-color:#304762;font:10pt "Segoe UI";selection-background-color:#234b68}')
        v=QVBoxLayout(self)
        def line():
            l=QHBoxLayout();v.addLayout(l);return l
        l=line()
        def btn(name,f):
            a=QPushButton(name);a.clicked.connect(f);l.addWidget(a);return a
        self.q=QLineEdit();self.q.setPlaceholderText('Item, seller or message');l.addWidget(self.q,1)
        self.server=QComboBox();self.server.addItems(['All servers']+servers);l.addWidget(self.server)
        self.src=QComboBox();self.src.addItems(['Both','Bazaar','Speaker']);l.addWidget(self.src)
        btn('Read Bazaar',self.browse)
        btn('Search both',self.both)
        self.days=QComboBox();self.days.addItems(['Live','1 day','3 days','7 days','14 days']);l.addWidget(self.days)
        self.scan=btn('Read Speaker',self.start)
        btn('Stop',self.stop)
        l=line()
        self.mode=QComboBox();self.mode.addItems(['No stat filters','Weapon / armour','Specialist']);l.addWidget(self.mode)
        def panel():
            nonlocal l
            widget=QWidget();v.addWidget(widget);l=QHBoxLayout(widget);l.setContentsMargins(0,0,0,0);widget.hide();return widget
        top=l
        self.gear=panel();l.addWidget(QLabel('Effect'))
        self.effect=QComboBox();self.effect.setEditable(True);self.effect.setMinimumWidth(280)
        self.effect.addItems(['','Attack statistics (SP) increase','Attack increased','Damage increases','Critical hit probability increases','Increases critical damage','Elemental skill points (SP) increase'])
        self.effect.lineEdit().setPlaceholderText('Type an effect or choose one');l.addWidget(self.effect,1)
        self.boxes=[]
        def bounds():
            for a in ['Min','Max']:
                b=QLineEdit();b.setPlaceholderText(a);b.setMaxLength(6);b.setFixedWidth(61);self.boxes.append(b);l.addWidget(b);b.returnPressed.connect(self.apply)
        bounds();btn('+ Effect',self.require)
        self.special=panel()
        for label in ['Attack','Defence','Element','HP/MP']:
            l.addWidget(QLabel(label));bounds()
        l.addWidget(QLabel('Perfection'));bounds()
        l=top;btn('Apply',self.apply);btn('Reset',self.reset);l.addStretch()
        self.mode.currentIndexChanged.connect(self.switch)
        self.extra=[]
        self.more=QLabel();self.more.setWordWrap(True);self.more.setTextFormat(Qt.PlainText);self.more.hide();v.addWidget(self.more)
        self.status=QLabel('Search for a specific item in Bazaar first. Read Speaker adds linked cards and messages. All set limits must match the same item.')
        self.status.setWordWrap(True);v.addWidget(self.status)
        self.result=table(['Source','Server','Checked / date','Item','Price','SP A/D/E/H','Seller or message'])
        self.result.horizontalHeader().setSectionResizeMode(6,QHeaderView.Stretch)
        v.addWidget(self.result,3)
        self.detail=QPlainTextEdit();self.detail.setReadOnly(True);self.detail.setPlaceholderText('Select a row for the full listing or Speaker card. Base points exclude bracketed bonuses.');v.addWidget(self.detail,1)
        self.result.currentCellChanged.connect(self.select)
        self.q.returnPressed.connect(self.apply);self.effect.lineEdit().returnPressed.connect(self.apply)
        l=line();self.progress=QLabel();l.addWidget(self.progress,1)
        btn('Previous',lambda:self.turn(-300));btn('Next',lambda:self.turn(300))
        self.q.setClearButtonEnabled(True)
        self.effect.completer().setFilterMode(Qt.MatchContains)
        self.effect.setToolTip('Attack statistics (SP) increase = Angriffsskillpunkte. + Require combines multiple effects on the same listing.')
        self.p=page_for(self,'/en/terminal')
        self.p.setVisible(True)
        self.days.setToolTip('Today and earlier calendar days, including today. Archive scans can take several minutes. Stop keeps partial results.')
        self.q.setToolTip('First search for an item in Bazaar. This field filters the loaded results and messages.')
        self.scan.setToolTip('Read the selected period from Nostar. Live reads a snapshot of recent messages.')
    def switch(self,n):
        self.gear.setVisible(n==1);self.special.setVisible(n==2)
        for b in self.boxes:b.clear()
        self.extra.clear();self.more.hide();self.effect.setCurrentIndex(0);self.effect.setEditText('');self.apply()
    def require(self):
        e=self.effect.currentText().strip()
        if not e:return
        try:
            a,b=[int(x.text()) if x.text().strip() else None for x in self.boxes[:2]]
            if min(a or 0,b or 0)<0 or (a is not None and b is not None and a>b):raise ValueError()
        except ValueError:self.status.setText('Check the effect range.');return
        self.extra.append((e,(a,b)))
        self.more.setText('Required: '+' + '.join(f'{name} [{x if x!=None else "..."}-{y if y!=None else "..."}]' for name,(x,y) in self.extra));self.more.show()
        self.effect.setCurrentIndex(0);self.effect.setEditText('')
        for x in self.boxes[:2]:x.clear()
        self.apply()
    def reset(self):
        self.extra.clear();self.more.hide()
        for b in self.boxes:b.clear()
        self.mode.setCurrentIndex(0);self.q.clear();self.effect.setCurrentIndex(0);self.effect.setEditText('');self.src.setCurrentIndex(0);self.server.setCurrentIndex(0);self.apply()
    def browse(self):
        self.status.setText('Reading current Bazaar search…')
        js(self.app.stack.widget(0).page(),ALLPAGES,self.receive)
    def receive(self,rows):
        self.baz=rows or [];self.apply()
        if not self.baz:self.status.setText('No individual listings. In Bazaar, select one server and search for an item or use Advanced search. Wait for prices, then read again.')
    def apply(self):
        try:
            ns=[int(b.text()) if b.text().strip() else None for b in self.boxes]
            ranges=list(zip(ns[::2],ns[1::2]))
            if any(n is not None and n<0 for n in ns) or any(x is not None and y is not None and x>y for x,y in ranges):raise ValueError()
        except ValueError:
            self.status.setText('Use non-negative numbers. Min must not exceed Max.');return
        q=self.q.text().strip().casefold();e=self.effect.currentText().strip()
        shown=[];labels=set()
        for r in self.baz+list(self.chat.values()):
            if self.server.currentIndex() and r['server']!=self.server.currentText():continue
            if self.src.currentIndex() and self.src.currentText()!=r['source']:continue
            if q and q not in (r['name']+' '+r['who']+' '+r['detail']).casefold():continue
            labels.update(l for l,n in options(r))
            if fits(r.get('perf'),ranges[-1]) and match(r,e,ranges[0],ranges[1:5]) and all(match(r,k,b,[]) for k,b in self.extra):shown.append(r)
        for label in sorted(labels):
            if self.effect.findText(label)<0:self.effect.addItem(label)
        self.shown=shown;self.offset=0;self.display()
    def display(self):
        self.detail.clear();self.result.setRowCount(0);rows=self.shown[self.offset:self.offset+300];self.result.setRowCount(len(rows))
        for i,r in enumerate(rows):
            pts=points(r)
            for j,text in enumerate([r['source'],r['server'],r['age'],r['name'],r['price'],'/'.join(map(str,pts)) if None not in pts else '',r['who']]):
                x=QTableWidgetItem(text);x.setToolTip(text);self.result.setItem(i,j,x)
        self.status.setText(f'{len(self.shown)} matches · showing {self.offset+1 if rows else 0}–{self.offset+len(rows)} · {len(self.baz)} listings (max 500 pages) and {len(self.chat)} Speaker entries. Missing stats excluded from ranges.')
        if rows:self.result.setCurrentCell(0,0)
    def turn(self,delta):
        if 0<=self.offset+delta<len(self.shown):self.offset+=delta;self.display()
    def select(self,i,*args):
        if i>=0 and i+self.offset<len(self.shown):
            r=self.shown[self.offset+i];prefix=f"Perfection +{r['perf']}\n" if r.get('perf') is not None else ''
            self.detail.setPlainText(prefix+r['detail'])
    def both(self):
        self.src.setCurrentIndex(0);self.browse();self.start()
    def start(self):
        self.stop();self.chat.clear();self.apply()
        n=[0,1,3,7,14][self.days.currentIndex()]
        self.queue=[str(datetime.now().date()-timedelta(days=i)) for i in range(n)] or ['Live']
        self.done=0;self.missed=0;self.scan.setEnabled(False);self.nextday()
    def stop(self):
        self.token+=1;self.p.triggerAction(QWebEnginePage.Stop);self.scan.setEnabled(True);self.apply()
        self.progress.setText('Stopped. Partial results retained.')
    def nextday(self):
        self.token+=1;self.apply()
        if not self.queue:
            self.scan.setEnabled(True);self.progress.setText(f'Finished · {self.done} views read, {self.missed} empty or incomplete. Coverage depends on Nostar.');return
        self.day=self.queue.pop(0);self.tries=0;self.same=0;self.first='';self.seen=set()
        self.progress.setText('Loading '+self.day+' · Stop keeps partial results')
        self.p.load(QUrl('https://www.nostar.fr/en/terminal?onglet=speaker'+('&jour='+self.day if self.day!='Live' else '')))
        self.poll(3500)
    def poll(self,ms):
        t=self.token
        QTimer.singleShot(ms,lambda:js(self.p,SPEAK,lambda r:self.got(r) if t==self.token else None) if t==self.token else None)
    def got(self,data):
        if not data or data.get('day')!=self.day:
            self.tries+=1
            if self.tries>=12:self.missed+=1;self.nextday()
            else:self.poll(1500)
            return
        for r in data['rows']:
            key=(r['id'],r['name'],r['detail'])
            self.chat[key]=r
        if data['rows'] and self.isVisible() and (data['count']<=300 or data['count']%3000==0):self.apply()
        self.progress.setText(f"{self.day} · {data['count']} messages · {len(self.chat)} total entries · {len(self.queue)} more days")
        self.same=self.same+1 if self.first==data['first'] else 0;self.first=data['first']
        if self.day=='Live' or self.same>=5:
            self.done+=1;self.nextday();return
        if data['count']>=30000:self.missed+=1;self.nextday();return
        self.p.runJavaScript("(()=>{let b=document.querySelector('#os-chat-content');if(b){b.scrollTop=0;b.dispatchEvent(new Event('scroll'))}})()")
        self.poll(1800)
