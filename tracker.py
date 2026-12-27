from main import db,history,Chart,gold,folder
from PySide6.QtWidgets import *
from PySide6.QtGui import QColor
from PySide6.QtCore import Qt,QDate
from datetime import date
from statistics import median
import csv,re,os
servers=['Dragonveil','Undercity','FrosTale']
db.execute('CREATE TABLE IF NOT EXISTS purchases(id INTEGER PRIMARY KEY, server TEXT,item TEXT,day TEXT,qty INTEGER,gold INTEGER)')
def signal(rows):
    if not rows or rows[-1][0]!=str(date.today()):return 'No price today',None,None
    if len(rows)<8:return 'Collecting data',None,None
    ref=median([p for d,p in rows[:-1]])
    diff=100*(rows[-1][1]-ref)/ref
    return ('Consider buying' if diff<=-15 else 'Consider selling' if diff>=15 else 'Neutral'),ref,diff
def num(s):
    if not re.fullmatch(r'(?:[0-9]+|[0-9]{1,3}(?:[.,][0-9]{3})+)',s.strip()):raise ValueError('Enter whole numbers.')
    n=int(s.replace('.','').replace(',',''))
    if not 0<n<10**16:raise ValueError('Invalid amount.')
    return n
def record(s,i,d,p,q=None):
    i=i.strip().casefold()
    if not i or s not in servers or date.fromisoformat(d)>date.today() or str(date.fromisoformat(d))!=d:raise ValueError('Check server, date and item.')
    if q is None:db.execute('INSERT OR REPLACE INTO prices VALUES(?,?,?,?)',(s,i,d,num(p)))
    else:db.execute('INSERT INTO purchases(server,item,day,qty,gold) VALUES(?,?,?,?,?)',(s,i,d,num(q),num(p)))
def table(labels):
    t=QTableWidget(0,len(labels));t.setHorizontalHeaderLabels(labels)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.verticalHeader().hide();t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows);t.setSelectionMode(QAbstractItemView.SingleSelection)
    return t
def fill(t,rows):
    t.setRowCount(0);t.setRowCount(len(rows))
    for j,row in enumerate(rows):
        for k,x in enumerate(row):
            a=QTableWidgetItem(str(x));a.setToolTip(str(x))
            if x in ('Consider buying','Consider selling'):a.setForeground(QColor('#62e7bc' if x=='Consider buying' else '#ffbf63'))
            t.setItem(j,k,a)
class Tracker(QWidget):
    def __init__(self,web):
        super().__init__();self.web=web
        self.setStyleSheet("""QLineEdit,QComboBox,QDateEdit,QSpinBox,QHeaderView::section{background:#203650;color:#ecf5ff;padding:7px;border:0}
        QTableWidget{background:#132438;gridline-color:#294058;selection-background-color:#305472;font-size:10pt}
        QLabel{color:#a7c7df;font-size:10pt} QPushButton{padding:7px 11px}""")
        v=QVBoxLayout(self)
        def bar(*widgets):
            b=QHBoxLayout();v.addLayout(b)
            for x in widgets:
                if isinstance(x,tuple):
                    btn=QPushButton(x[0]);btn.clicked.connect(x[1]);b.addWidget(btn)
                else:b.addWidget(x)
        self.server=QComboBox();self.server.addItems(servers)
        self.item=QLineEdit();self.item.setPlaceholderText('Item or variant')
        self.day=QDateEdit(QDate.currentDate());self.day.setDisplayFormat('dd.MM.yyyy');self.day.setMaximumDate(QDate.currentDate())
        self.price=QLineEdit();self.price.setPlaceholderText('Gold per unit')
        self.qty=QSpinBox();self.qty.setRange(1,99999999);self.qty.setSuffix(' units')
        bar(self.server,self.item,self.day,self.price,self.qty,('Record purchase',lambda:self.add(True)),('Set daily price',lambda:self.add(False)))
        self.reader=Reader(self)
        bar(self.reader.live,('Load receipt',self.reader.load),('Capture prices',self.capture),('Import prices',self.read),('Export prices',lambda:self.export(False)),('Export purchases',lambda:self.export(True)))
        self.note=QLabel('Capture prices saves visible listings up to 60 minutes old. One price per item and day.')
        self.note.setWordWrap(True);v.addWidget(self.note)
        self.tabs=QTabWidget();v.addWidget(self.tabs)
        m=QWidget();self.tabs.addTab(m,'Market  ·  90 days');b=QVBoxLayout(m)
        self.rank=table(['Item','Last seen','Gold / unit','Prior median','Change','Signal'])
        b.addWidget(self.rank,3)
        tip=QLabel('After 7 prior observations, green means at least 15% below the median and orange at least 15% above. Based on asking prices.')
        tip.setWordWrap(True);b.addWidget(tip)
        self.title=QLabel();b.addWidget(self.title)
        self.chart=Chart();self.chart.setMinimumHeight(190);b.addWidget(self.chart,4)
        self.chart.setToolTip('Dots show recorded daily prices. Lines also span missing days.')
        p=QWidget();self.tabs.addTab(p,'Purchases');u=QVBoxLayout(p)
        self.book=table(['Date','Item','Quantity','Gold / unit','Total','Today / unit','Total difference'])
        u.addWidget(self.book)
        self.sum=QLabel();self.sum.setWordWrap(True);u.addWidget(self.sum)
        delete=QPushButton('Remove selected purchase');delete.clicked.connect(self.remove);u.addWidget(delete)
        self.rank.currentCellChanged.connect(self.choose)
        self.book.cellClicked.connect(self.fromBook)
        self.server.currentIndexChanged.connect(self.refresh)
        self.item.textChanged.connect(self.plot)
        self.refresh()
    def s(self):return self.server.currentText()
    def choose(self,r,*args):
        if r>=0 and self.rank.item(r,0):self.item.setText(self.rank.item(r,0).text())
    def fromBook(self,r,c):
        self.item.setText(self.buys[r][2]);self.tabs.setCurrentIndex(0)
    def plot(self):
        i=self.item.text().strip().casefold()
        self.chart.rows=history(self.s(),i);self.chart.update()
        self.title.setTextFormat(Qt.PlainText)
        self.title.setText((i+'   ·   '+self.s()+'   ·   Gold per unit') if i else 'Select an item or enter a price above')
    def refresh(self):
        self.day.setMaximumDate(QDate.currentDate())
        items=db.execute('SELECT DISTINCT item FROM prices WHERE server=?',(self.s(),)).fetchall()
        data=[];today={}
        for i, in items:
            rows=history(self.s(),i)
            if not rows:continue
            d,g=rows[-1];status,ref,diff=signal(rows)
            if d==str(date.today()):today[i]=g
            data.append((abs(diff or 0),[i,d,gold(g),gold(round(ref)) if ref else '–',f'{diff:+.1f} %' if diff!=None else '–',status]))
        fill(self.rank,[row for _,row in sorted(data,reverse=True)])
        self.buys=db.execute('SELECT * FROM purchases WHERE server=? ORDER BY day DESC,id DESC',(self.s(),)).fetchall()
        fill(self.book,[[d,i,gold(q),gold(p),gold(q*p),gold(today[i]) if i in today else '–',gold((today[i]-p)*q) if i in today else '–'] for _,s,i,d,q,p in self.buys])
        self.sum.setText('Total spent on '+self.s()+': '+gold(sum(q*p for _,s,i,d,q,p in self.buys))+' Gold. Difference from today’s asking price before fees. Click a purchase for its history.')
        if data and not self.item.text():self.rank.setCurrentCell(0,0)
        self.plot()
    def add(self,buy):
        try:
            with db:record(self.s(),self.item.text(),self.day.date().toString('yyyy-MM-dd'),self.price.text(),str(self.qty.value()) if buy else None)
            if not buy and self.day.date()==QDate.currentDate() and hasattr(self,'watch') and self.watch.enabled.isChecked():
                self.watch.evaluate(self.s(),self.item.text().strip().casefold(),num(self.price.text()))
            self.refresh();self.tabs.setCurrentIndex(int(buy));self.price.clear()
            self.note.setText('Purchase saved.' if buy else 'Daily price saved. Another entry for this day replaces it.')
        except ValueError as e:self.note.setText(str(e))
    def remove(self):
        j=self.book.currentRow()
        if j>=0 and QMessageBox.question(self,'Purchases','Delete this purchase?')==QMessageBox.Yes:
            with db:db.execute('DELETE FROM purchases WHERE id=?',(self.buys[j][0],))
            self.refresh()
    def capture(self):
        self.reader.live.setChecked(False)
        self.web.page().runJavaScript("""JSON.stringify((()=>{const root=document.querySelector('#nosbazar-page');if(!root)return [];
        return [root.querySelector('.nb-onglet.is-actif')?.innerText,...[...root.querySelectorAll('.nb-ligne')].filter(e=>e.offsetWidth).map(e=>[(e.querySelector('.nb-l-nom-t')||e.querySelector('.nb-l-nom'))?.innerText.split('\\n')[0]||'',e.querySelector('.nb-l-p')?.innerText||'',e.querySelector('.nb-l-per')?.title||''])]})())""",lambda raw:self.take(__import__("json").loads(raw or "[]")))
    def take(self,result):
        if not result or result[0] not in servers:
            self.note.setText('Select one server in the Bazaar and wait for listings to load.');return
        s=result[0];values={}
        for name,p,age in result[1:]:
            name=" ".join(name.split())
            if not name or not re.match(r'(?i)^(?:checked )?(?:[0-9]|[1-5][0-9]|60)\s*(?:[Mm]in(?:utes?)?|m)\.?',age):continue
            try:g=num(p)
            except ValueError:continue
            values[name]=min(values.get(name,g),g)
        with db:
            for i,g in values.items():record(s,i,str(date.today()),str(g))
        if hasattr(self,'watch') and self.watch.enabled.isChecked():
            for i,g in values.items():
                from watch import fresh
                if any(n==i and fresh(age) and num(p)==g for n,p,age in result[1:] if p.replace(',','').isdigit()):self.watch.evaluate(s,i.casefold(),g)
        self.server.setCurrentText(s)
        if values:self.item.setText(next(iter(values)))
        self.tabs.setCurrentIndex(0);self.refresh()
        self.note.setText(f'{len(values)} daily prices saved for {s}. Lowest visible unit price up to 60 minutes old. Variants with the same name are grouped.')
    def read(self):
        f=QFileDialog.getOpenFileName(self,'Server;Item;Date;Gold (YYYY-MM-DD)','','CSV (*.csv)')[0]
        if not f:return
        try:
            with db,open(f,encoding='utf-8-sig',newline='') as fp:
                rows=csv.reader(fp,delimiter=';')
                if next(rows,None) not in (['Server','Item','Date','Gold'],['Server','Item','Datum','Gold']):raise ValueError('Expected: Server;Item;Date;Gold')
                for s,i,d,p in rows:record(s,i,d,p)
            self.refresh();self.note.setText('Price history imported.')
        except (ValueError,OSError,csv.Error) as e:self.note.setText(str(e))
    def export(self,buy):
        f=QFileDialog.getSaveFileName(self,'Export','Purchases.csv' if buy else 'Prices.csv','CSV (*.csv)')[0]
        if not f:return
        try:
            with open(f,'w',encoding='utf-8-sig',newline='') as fp:
                w=csv.writer(fp,delimiter=';');w.writerow(['Server','Item','Date']+(['Quantity'] if buy else [])+['Gold'])
                w.writerows(db.execute('SELECT server,item,day,qty,gold FROM purchases' if buy else 'SELECT * FROM prices'))
            self.note.setText('All servers exported.')
        except OSError as e:self.note.setText(str(e))


from PySide6.QtCore import QTimer
from PIL import Image,ImageGrab
import receipt, time
class Reader:
    def __init__(self,t):
        self.t=t
        self.live=QCheckBox('Live receipts')
        self.live.setToolTip('Scans the main screen locally every 0.7 seconds. Select the server first. German game receipts only.')
        self.timer=QTimer(t);self.timer.setInterval(700);self.timer.timeout.connect(self.tick)
        self.live.toggled.connect(self.toggle)
        self.seen=False;self.last=None;self.last_time=0
    def toggle(self,on):
        self.t.server.setEnabled(not on)
        self.seen=False
        if on:
            self.timer.start()
            self.t.note.setText('Active for '+self.t.s()+' · Show only one Bazaar on your main screen. Keep the German purchase receipt visible for 2 seconds.')
        else:
            self.timer.stop();self.t.note.setText('Live capture off.')
    def tick(self):
        try:
            a=receipt.locate(ImageGrab.grab())
            if a is None:
                self.seen=False;return
            if self.seen:return
            self.seen=True
            name,q,p=receipt.decode(a)
            key=(self.t.s(),name,q,p)
            if key==self.last and time.monotonic()-self.last_time<8:
                self.t.note.setText('Duplicate within 8 seconds. Check purchases.');return
            with db:record(self.t.s(),name,str(date.today()),str(p),str(q))
            self.last=key;self.last_time=time.monotonic()
            self.t.refresh()
            self.t.note.setTextFormat(Qt.PlainText)
            self.t.note.setText(f'Saved on {self.t.s()} · {q} × {name} at {gold(p)} Gold · Live capture on')
        except Exception as e:
            self.live.setChecked(False)
            self.t.note.setText('Capture stopped. Check manually. '+str(e))
    def load(self):
        self.live.setChecked(False)
        path=QFileDialog.getOpenFileName(self.t,'German purchase receipt','','Images (*.png *.bmp)')[0]
        if not path:return
        try:
            with Image.open(path) as im:a=receipt.locate(im)
            if a is None:raise ValueError('No original-size German purchase receipt detected.')
            name,q,p=receipt.decode(a)
            self.t.qty.setValue(q);self.t.item.setText(name);self.t.price.setText(str(p))
            self.t.tabs.setCurrentIndex(1)
            self.t.note.setText('Receipt detected · Check server and date, then click Record purchase.')
        except Exception as e:self.t.note.setText('Not imported. '+str(e))



