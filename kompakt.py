import sys
from PySide6.QtWidgets import QApplication,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QLabel,QStackedWidget
from PySide6.QtCore import QUrl,Qt
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineScript,QWebEngineSettings,QWebEngineUrlRequestInterceptor
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtGui import QColor
script="""
(()=>{
const speaker=location.pathname==='/en/terminal', id=speaker?'#gstar-os-window':'#nosbazar-page';
const style=document.createElement('style');style.dataset.compact='1';
style.textContent=`
html,body{background:#101b2a!important;overflow:auto!important;margin:0!important;padding:0!important;height:auto!important}
body *:not(${id}):not(${id} *):not(:has(${id})):not(:is(#os-carte-fond,#os-runes-fond,.os-cal,.c-window-item,.c-window-skill,.c-window-buff,.c-window-objet,.c-window-item-info,.c-window-item-details,.c-window-npc)):not(:is(#os-carte-fond,#os-runes-fond,.os-cal,.c-window-item,.c-window-skill,.c-window-buff,.c-window-objet,.c-window-item-info,.c-window-item-details,.c-window-npc) *),iframe,dialog,[role=dialog]:not(.os-carte):not(.os-runes):not(.nb-av):not(.os-cal),.os-tabs,.os-header,.os-resize-handle,#os-live-intro,.nb-tete,[id*="google_ads"],ins.adsbygoogle{display:none!important}
body *:has(${id}){display:contents!important}
body ${id}{position:relative!important;inset:auto!important;margin:0 auto!important;width:100%!important;max-width:none!important;max-height:none!important;transform:none!important;visibility:visible!important;opacity:1!important;box-sizing:border-box!important;pointer-events:auto!important}
html body #nosbazar-page.nb-fenetre.nb-dans-page{display:flex!important;flex-direction:column!important;height:99vh!important;min-height:92vh!important} body #gstar-os-window{display:flex!important;flex-direction:column!important;height:99dvh!important}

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
if(speaker)window.addEventListener('load',()=>{
let n=0;const t=setInterval(()=>{let tab=document.querySelector('[data-channel=speaker]');
if(tab&&!tab.classList.contains('active'))tab.click();
if(++n>20)clearInterval(t)},300)})
})();
"""
from pathlib import Path
script=Path(__file__).with_name('start.js').read_text('utf8')+'\n'+script
script+= '\n'+Path(__file__).with_name('inline.js').read_text(encoding='utf-8-sig')
script+='\n;'+Path(__file__).with_name('speaker.js').read_text('utf8')
class Block(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self,info):
        host=info.requestUrl().host()
        if any(s in host for s in ('doubleclick','googlesyndication','googleadservices','googletagmanager','adservice','adtraffic','adnxs','adserver','google-analytics')):info.block(True)
class Page(QWebEnginePage):
    def createWindow(self,*args):return None
    def javaScriptAlert(self,*args):pass
    def javaScriptConfirm(self,*args):return False
    def javaScriptPrompt(self,*args):return False,''
    def acceptNavigationRequest(self,url,kind,main):
        return not main or (url.host() in ('nostar.fr','www.nostar.fr') and url.path()==self.path)
from PySide6.QtWidgets import QLineEdit,QSpinBox
from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtCore import QRegularExpression
class Sale(QWidget):
    def __init__(self):
        super().__init__()
        layout=QVBoxLayout(self)
        layout.setContentsMargins(0,4,0,4)
        line=QHBoxLayout();layout.addLayout(line)
        self.item=QLineEdit();self.item.setPlaceholderText('Item and upgrade');self.item.setMaxLength(100)
        self.qty=QSpinBox();self.qty.setRange(1,999999);self.qty.setSuffix(' units')
        self.price=QLineEdit();self.price.setPlaceholderText('Gold per unit')
        self.price.setValidator(QRegularExpressionValidator(QRegularExpression('[0-9]{0,15}'),self))
        self.price.setMaximumWidth(185)
        self.total=QLabel()
        line.addWidget(self.item,1)
        for widget in (self.qty,self.price,self.total):line.addWidget(widget)
        self.setStyleSheet('QLineEdit,QSpinBox{background:#1e334b;border:1px solid #426078;border-radius:5px;padding:7px} QLabel{color:#65dec9}')
        row=QHBoxLayout();layout.addLayout(row)
        self.note=QLabel();row.addWidget(self.note,1)
        self.copyPrice=QPushButton('Copy unit price')
        self.copyText=QPushButton('Copy Speaker message')
        for b in (self.copyPrice,self.copyText):row.addWidget(b)
        self.copyPrice.clicked.connect(lambda:self.copy(False))
        self.copyText.clicked.connect(lambda:self.copy(True))
        self.item.textChanged.connect(self.updateSale)
        self.qty.valueChanged.connect(self.updateSale)
        self.price.textChanged.connect(self.updateSale)
        self.updateSale()
    def updateSale(self):
        price=int(self.price.text() or 0)
        self.total.setText('Total before fees  '+format(price*self.qty.value(),',')+' Gold')
        self.copyPrice.setEnabled(price>0)
        self.copyText.setEnabled(price>0 and bool(self.item.text().strip()))
        self.note.setText('Draft only · List the item or paste the message in the game.')
    def copy(self,speaker):
        price=int(self.price.text())
        msg=f'Selling {self.qty.value()}x {self.item.text().strip()} for {price} Gold per unit.'
        QApplication.clipboard().setText(msg if speaker else str(price))
        self.note.setText('Message copied · Paste in the game.' if speaker else 'Price copied · Paste in the Bazaar.')

class App(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('NosBasar Compact 1.8 RC4 EN')
        self.resize(1160,780)
        self.setStyleSheet("""QWidget{background:#101b2a;color:#cee0ef;font:11pt 'Segoe UI'}
        QPushButton{border:none;background:#1e334b;border-radius:7px;padding:8px 12px}
        QPushButton:hover{background:#34516b} QPushButton:checked{background:#65dec9;color:#102334;font-weight:bold}""")
        v=QVBoxLayout(self);h=QHBoxLayout();v.addLayout(h)
        h.addWidget(QLabel('<b style="color:#65dec9;font-size:16pt">NosBasar</b>   '))
        self.stack=QStackedWidget();v.addWidget(self.stack)
        self.buttons=[];self.block=Block(self)
        for i,(name,path) in enumerate([('Bazaar','/en/bazar'),('Speaker','/en/terminal')]):
            btn=QPushButton(name);btn.setCheckable(True);self.buttons.append(btn);h.addWidget(btn)
            btn.clicked.connect(lambda _,j=i:self.showtab(j))
            view=QWebEngineView();self.stack.addWidget(view)
            page=Page(view);page.path=path;view.setPage(page)
            page.setBackgroundColor(QColor('#101b2a'))
            page.setUrlRequestInterceptor(self.block)
            page.settings().setAttribute(QWebEngineSettings.JavascriptCanOpenWindows,False)
            view.setContextMenuPolicy(Qt.NoContextMenu)
            js=QWebEngineScript();js.setSourceCode(script);js.setInjectionPoint(QWebEngineScript.DocumentCreation);page.scripts().insert(js)
            view.setZoomFactor(.95)
            view.loadFinished.connect(lambda ok,p=page:self.loaded(p,ok))
        from tracker import Tracker
        self.tracker=Tracker(self.stack.widget(0));self.stack.addWidget(self.tracker)
        t=QPushButton('Market && Purchases');t.setCheckable(True);self.buttons.append(t);h.addWidget(t)
        t.clicked.connect(lambda:self.showtab(2))
        from finder import Finder
        self.finder=Finder(self);self.stack.addWidget(self.finder)
        f=QPushButton('Archive');f.setCheckable(True);self.buttons.append(f);h.addWidget(f)
        f.clicked.connect(lambda:self.showtab(3))
        btn=QPushButton('24h Movers');btn.setCheckable(True);self.buttons.append(btn);h.addWidget(btn)
        btn.clicked.connect(lambda _:self.showtab(4))
        view=QWebEngineView();self.stack.addWidget(view)
        from PySide6.QtWebEngineCore import QWebEngineProfile
        self.moverProfile=QWebEngineProfile('NosBazarMovers',QApplication.instance())
        self.moverProfile.setHttpCacheType(QWebEngineProfile.MemoryHttpCache)
        self.moverProfile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)
        page=Page(self.moverProfile,view);page.path='/en/bazar';view.setPage(page)
        page.setUrlRequestInterceptor(self.block);page.setBackgroundColor(QColor('#101b2a'))
        js=QWebEngineScript();js.setSourceCode(script+'\n;'+Path(__file__).with_name('movers.js').read_text('utf8'));js.setInjectionPoint(QWebEngineScript.DocumentCreation);page.scripts().insert(js)
        view.loadFinished.connect(lambda ok,p=page:self.loaded(p,ok))
        self.sale=Sale();v.insertWidget(1,self.sale);self.sale.hide()
        self.toggle=QPushButton('Prepare sale');self.toggle.setCheckable(True)
        self.toggle.toggled.connect(self.sale.setVisible);h.addWidget(self.toggle)
        h.addStretch();self.info=QLabel();h.addWidget(self.info)
        b=QPushButton('Refresh');b.clicked.connect(lambda:self.inventory.poll() if self.stack.currentIndex()==5 else self.finder.browse() if self.stack.currentIndex()==3 else self.tracker.refresh() if self.stack.currentIndex()==2 else self.stack.currentWidget().reload());h.addWidget(b)
        from watch import Watch
        self.watch=Watch(self);self.tracker.watch=self.watch;v.addWidget(self.watch)
        from inventory import InventoryPanel
        self.inventory=InventoryPanel(page,js.worldId(),self.watch.fee)
        self.stack.addWidget(self.inventory)
        inv=QPushButton('Inventory');inv.setCheckable(True);inv.setMinimumWidth(110)
        self.buttons.append(inv);h.insertWidget(6,inv)
        inv.clicked.connect(lambda _:self.showtab(5))
        self.inventory.market.clicked.connect(lambda _:self.showtab(4))
        self.showtab(0)
    def loaded(self,p,ok):
        if self.stack.currentIndex() in (0,1,4) and self.stack.currentWidget().page()==p:
            p.runJavaScript("!!document.querySelector('"+('#nosbazar-page' if p.path.endswith('bazar') else '#os-chat-content')+"')",lambda found:self.info.setText('Nostar.fr' if found else 'Nostar unavailable · Refresh'))
    def showtab(self,j):
        for i,b in enumerate(self.buttons):b.setChecked(i==j)

        self.stack.setCurrentIndex(j);w=self.stack.currentWidget()
        if j==5:
            self.info.setText('Local')
            market=self.stack.widget(4)
            if market.url().isEmpty():
                market.load(QUrl('https://www.nostar.fr/en/bazar?serveur=Dragonveil'))
            self.inventory.poll()
            return
        if j==3:
            self.info.setText('Speaker + Bazaar');self.finder.browse();return
        if j==2:
            self.info.setText('Local');w.refresh();return
        if w.url().isEmpty():
            self.info.setText('Loading …');w.load(QUrl('https://www.nostar.fr'+w.page().path+('?serveur=Dragonveil' if j==4 else '')))
        else:self.loaded(w.page(),True)
if __name__=='__main__':
    app=QApplication(sys.argv);window=App();window.show();app.exec()








