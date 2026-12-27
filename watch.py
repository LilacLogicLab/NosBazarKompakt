import time,re
from urllib.parse import urlencode
from PySide6.QtWidgets import *
from PySide6.QtCore import QTimer,QUrl,Qt,QSettings
from finder import BAZAAR,page_for,js
from tracker import db,num,gold
def qualifies(cost,price,bps):
    return price*(10000-bps)>=cost*10700
def fresh(age):
    m=re.match(r'^(?:Checked\s+)?(\d+)\s*(min(?:ute)?s?|m|seconds?|sec|s)\b',age.strip(),re.I)
    return bool(m and (m[2].lower().startswith('s') or int(m[1])<=15)) or age.lower().startswith(('just now','checked just now'))
def quote(data,s,item):
    if not data or data.get('server')!=s or data.get('query','').strip().casefold()!=item:return None
    rows=data['rows']
    if not rows or data.get('page')!='1':return None
    if any(r['name'].strip().casefold()!=item or not fresh(r['age']) for r in rows):return None
    try:return min(num(r['price']) for r in rows)
    except ValueError:return None
class Watch(QWidget):
    def __init__(self,parent):
        super().__init__();self.host=parent;self.p=page_for(self,'/en/bazar')
        self.p.loadFinished.connect(self.loaded)
        self.active=set();self.checked={};self.pending=None;self.seq=0
        self.setStyleSheet('QLabel{font-size:10pt} QDoubleSpinBox{padding:4px;background:#1e334b}')
        l=QHBoxLayout(self);l.setContentsMargins(3,0,3,0)
        self.enabled=QCheckBox('7% alerts');l.addWidget(self.enabled)
        self.enabled.setToolTip('While open, look up purchases by name on Nostar, one per minute. Name matches cannot distinguish upgrades. Estimates based on asking prices.')
        l.addWidget(QLabel('Sale fee'));self.fee=QDoubleSpinBox();self.fee.setRange(0,99);self.fee.setSuffix(' %');l.addWidget(self.fee)
        self.label=QLabel();self.label.setTextFormat(Qt.PlainText);l.addWidget(self.label,1)
        self.note=QLabel();self.note.setTextFormat(Qt.PlainText);self.note.setStyleSheet('color:#62e7bc');l.addWidget(self.note)
        self.note.setMaximumWidth(490);self.label.setMinimumWidth(90)
        self.tray=QSystemTrayIcon(self.style().standardIcon(QStyle.SP_MessageBoxInformation),self)
        self.tray.setToolTip('NosBasar · 7% alerts')
        self.settings=QSettings('NosBasar','PriceAlerts')
        self.fee.setValue(float(self.settings.value('fee',0)))
        self.timer=QTimer(self);self.timer.timeout.connect(self.tick);self.timer.start(15000)
        self.next=0;self.enabled.toggled.connect(self.reset);self.fee.valueChanged.connect(self.reset)
        self.enabled.setChecked(self.settings.value('enabled',True,type=bool))
        if not self.enabled.isChecked():self.reset()
    def reset(self):
        self.seq+=1;self.pending=None;self.next=0;self.checked.clear();self.active.clear();self.note.clear()
        on=self.enabled.isChecked()
        self.settings.setValue('enabled',on);self.settings.setValue('fee',self.fee.value())
        self.label.setText('Checks fresh asks by item name · fee 0% = gross' if on else 'Price checks paused')
        self.tray.setVisible(on)
    def tick(self):
        now=time.monotonic()
        if not self.enabled.isChecked() or now<self.next:return
        if self.pending:self.pending=None;self.seq+=1
        pairs=db.execute('SELECT DISTINCT server,item FROM purchases ORDER BY server,item').fetchall()
        if not pairs:self.label.setText('No purchases yet · fee 0% = gross');return
        pair=min(pairs,key=lambda k:self.checked.get(k,-10000))
        if now-self.checked.get(pair,-10000)<300:return
        self.checked[pair]=now;self.next=now+60;self.seq+=1;self.pending=pair
        s,i=pair
        self.label.setText('Checking '+s+' · '+i[:38])
        self.p.load(QUrl('https://www.nostar.fr/en/bazar?'+urlencode({'serveur':s,'q':i})))
    def loaded(self,ok):
        if self.pending:
            seq=self.seq
            QTimer.singleShot(5000,lambda:self.check(seq,0))
    def check(self,seq,retry):
        if seq!=self.seq or not self.pending:return
        js(self.p,BAZAAR,lambda d:self.receive(seq,retry,d))
    def receive(self,seq,retry,d):
        if seq!=self.seq or not self.pending:return
        s,i=self.pending
        price=quote(d,s,i)
        if price is None and retry<2:
            QTimer.singleShot(4800,lambda:self.check(seq,retry+1));return
        self.pending=None
        if price is None:self.label.setText(i[:32]+' · no exact quote checked within 15 min');return
        self.label.setText(s+' · '+i[:28]+' · '+gold(price)+' Gold · ≤15 min old at check')
        self.evaluate(s,i,price)
    def evaluate(self,s,i,price):
        bps=round(self.fee.value()*100)
        hits=[]
        for key,cost in db.execute('SELECT id,gold FROM purchases WHERE server=? AND item=?',(s,i)):
            k=(key,s,i,cost)
            if qualifies(cost,price,bps):
                if k not in self.active:hits.append(cost)
                self.active.add(k)
            else:self.active.discard(k)
        if hits:
            cost=min(hits)
            msg=f'{i} · {s} · {gold(cost)} → {gold(price)} Gold · +{(price*(10000-bps)/cost/100-100):.1f}% est.'
            self.note.setText(time.strftime('%H:%M')+'  '+msg);self.note.setToolTip('Latest alert · '+msg+' · Check variants and actual fees in game.')
            self.tray.showMessage('NosBasar · Potential profit',msg,QSystemTrayIcon.Information,10000)
            QApplication.alert(self.host,5000)
