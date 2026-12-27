import sys,sqlite3,csv,io,os,json,base64
from datetime import date,timedelta
from urllib.parse import urlencode
from PySide6.QtWidgets import *
from PySide6.QtCore import QUrl,Qt
from PySide6.QtGui import QDesktopServices,QPainter,QPen,QColor
from PySide6.QtWebEngineWidgets import QWebEngineView

servers=['Dragonveil','Undercity']
folder=os.path.join(os.getenv('LOCALAPPDATA',os.path.expanduser('~')),'NosBasar')
os.makedirs(folder,exist_ok=True)
db=sqlite3.connect(os.path.join(folder,'preise.sqlite'))
db.execute('CREATE TABLE IF NOT EXISTS prices (server TEXT,item TEXT,day TEXT,gold INTEGER, PRIMARY KEY(server,item,day))')
def history(s,i):
    return db.execute('SELECT day,gold FROM prices WHERE server=? AND item=? AND day>=? ORDER BY day',(s,i.strip().casefold(),str(date.today()-timedelta(days=89)))).fetchall()
def gold(n):return f'{n:,}'
class Chart(QWidget):
    rows=[]
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(),QColor('#132438'))
        p.setPen(QColor('#b2c5de'))
        if not self.rows:
            p.drawText(self.rect(),Qt.AlignCenter,'No prices for this item on this server yet.');return
        values=[v for _,v in self.rows]
        lo,hi=min(values),max(values)
        w,h=self.width()-220,self.height()-94
        p.drawText(24,28,f'{len(values)} days tracked     Low {gold(lo)}     High {gold(hi)}     Ø {gold(round(sum(values)/len(values)))} Gold')
        for j in range(5):
            y=int(50+j*h/4)
            p.setPen(QColor('#294058'));p.drawLine(174,y,w+174,y)
            p.setPen(QColor('#a9c2de'))
            if hi!=lo or j==2:p.drawText(12,y+5,gold(hi-round((hi-lo)*j/4)))
        for j in [89,60,30,0]:
            p.drawText(int(155+w*(89-j)/89),h+79,(date.today()-timedelta(days=j)).strftime('%d.%m.'))
        prev=None
        p.setPen(QPen(QColor('#51dfc7'),3))
        for d,v in self.rows:
            x=int(174+w*(89-(date.today()-date.fromisoformat(d)).days)/89)
            y=int(50+h*((hi-v)/(hi-lo) if hi!=lo else .5))
            if prev:p.drawLine(*prev,x,y)
            p.drawEllipse(x-2,y-2,4,4);prev=x,y
