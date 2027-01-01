import base64
import json
import time
from pathlib import Path

import win32crypt
from PySide6.QtCore import Qt, QSize, QTimer, QUrl
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtNetwork import QNetworkProxy
from PySide6.QtWebSockets import QWebSocket
from PySide6.QtWidgets import (QWidget, QLineEdit, QVBoxLayout, QHBoxLayout, QPushButton,
    QCheckBox, QComboBox, QLabel, QTableWidget, QTableWidgetItem, QHeaderView)

BAGS = {'equipment': 'Equipment', 'main': 'Main', 'etc': 'Etc'}


def key(name):
    return ' '.join(name.casefold().split())


def compare(records, bags, selected, prices, fee, now):
    costs = {}
    for name, qty, price in records:
        if qty > 0 and price > 0:
            entry = costs.setdefault(key(name), [name, 0, 0])
            entry[1] += qty
            entry[2] += qty * price
    by_id, by_name = {}, {}
    for vid, name, old, last, stamp in prices:
        if not all(type(n) is int and n > 0 for n in (old, last, stamp)):
            continue
        if not -300000 <= now - stamp <= 10800000:
            continue
        by_id[str(vid)] = (name, old, last)
        k = key(name)
        by_name[k] = None if k in by_name else (name, old, last)
    stock = {}
    if bags is None:
        for name, qty, _ in costs.values():
            stock['Journal', key(name)] = [name, qty, by_name.get(key(name))]
    else:
        for bag in bags:
            kind = bag['type']
            if kind not in BAGS or selected and selected != kind:
                continue
            for item in bag['items']:
                vid = str(item['vnum'])
                qty = int(item['quantity'])
                if qty > 0:
                    row = stock.setdefault((BAGS[kind], vid),
                        [item.get('name') or '#' + vid, 0, by_id.get(vid)])
                    row[1] += qty
    result = []
    for (bag, vid), (name, qty, quote) in stock.items():
        aliases = {key(name)}
        if quote:
            aliases.add(key(quote[0]))
        count = sum(costs[a][1] for a in aliases if a in costs)
        total = sum(costs[a][2] for a in aliases if a in costs)
        avg = f'{total/count:,.2f}' if count else 'No cost'
        hit, price, move, gain = False, 'Pending', '—', '—'
        if quote:
            _, old, last = quote
            price = f'{last:,}'
            move = f'{100*(last-old)/old:+.2f}%'
            if total:
                net = last * (10000-fee) * count
                gain = f'{(net-10000*total)/(100*total):+.2f}%'
                hit = last*100 >= old*107 and net >= total*10700
        result.append((hit, (name, bag, str(qty), avg, price, move, gain), vid))
    return sorted(result, key=lambda x: (not x[0], x[1][0].casefold()))


class InventoryPanel(QWidget):
    def __init__(self, page, world, fee):
        super().__init__()
        from main import folder
        self.token = Path(folder) / 'inventory.dpapi'
        self.page, self.world, self.fee = page, world, fee
        self.ws = QWebSocket(parent=self)
        self.ws.setProxy(QNetworkProxy(QNetworkProxy.NoProxy))
        self.ws.textMessageReceived.connect(self.receive)
        self.ws.disconnected.connect(self.closed)
        self.ws.errorOccurred.connect(lambda *_: self.stop('NosVibe unavailable'))
        self.timeout = QTimer(self, singleShot=True)
        self.timeout.timeout.connect(lambda: self.stop('Request timed out'))
        self.seq, self.pending, self.snapshot, self.previous = 0, '', None, None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        bar = QHBoxLayout()
        layout.addLayout(bar)
        self.market = QPushButton('Choose server in Movers')
        self.search = QLineEdit()
        self.search.setPlaceholderText('Find an item…')
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.poll)
        self.icons = {}
        self.icon_ids = {}
        self.icon_requests = {}
        self.icon_queue = []
        self.initials = {}
        self.title = QLabel('Inventory')
        self.title.setStyleSheet('font: bold 19pt "Segoe UI";color:#eff7ff')
        bar.addWidget(self.title)
        bar.addStretch()
        bar.addWidget(self.market)
        bar = QHBoxLayout()
        layout.addLayout(bar)
        self.connect_button = QPushButton('Connect NosVibe')
        self.client = QComboBox()
        self.client.addItem('Purchase journal')
        self.bag = QComboBox()
        self.bag.addItem('All bags')
        for k, label in BAGS.items():
            self.bag.addItem(label, k)
        self.refresh = QPushButton('Read inventory')
        self.only = QCheckBox('Both ≥ 7%')
        self.status = QLabel()
        self.status.setTextFormat(Qt.PlainText)
        self.controls = [self.connect_button, self.client, self.bag, self.refresh, self.only, self.status]
        bar.addWidget(self.search, 1)
        for w in self.controls:
            bar.addWidget(w)
        bar.addStretch()
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(['Item', 'Source', 'Qty', 'Avg. cost', 'Market', '24h', 'Net est.'])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setIconSize(QSize(34,34))
        self.table.verticalHeader().setDefaultSectionSize(52)
        self.table.setShowGrid(False)
        self.table.setSelectionMode(QTableWidget.NoSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet('''
            QTableWidget {border:1px solid #29415b;background:#142438;alternate-background-color:#182c42}
            QTableWidget::item {padding: 0 8px;}
            QHeaderView::section {background:#233b55;color:#d9e8f7;padding:10px;border:none;font-weight:bold}
        ''')
        for i,width in enumerate([0,125,70,130,130,110,115]):
            if i:
                self.table.setColumnWidth(i,width)
        self.table.verticalHeader().hide()
        layout.addWidget(self.table)
        self.summary = QLabel()
        layout.addWidget(self.summary)
        self.summary.setTextFormat(Qt.PlainText)
        self.connect_button.clicked.connect(self.open_or_close)
        self.refresh.clicked.connect(self.read)
        self.client.currentIndexChanged.connect(self.reset)
        self.bag.currentIndexChanged.connect(self.poll)
        self.only.toggled.connect(self.poll)
        fee.valueChanged.connect(self.poll)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(2500)
        self.reset()

    def load_icon(self):
        if not self.icon_queue or self.icon_requests or not self.ws.isValid():
            return
        number = self.icon_queue.pop()
        self.seq += 1
        self.icon_requests[self.seq] = number
        self.ws.sendTextMessage(json.dumps(dict(id=self.seq, method='images.get',
            params=dict(client=self.client.currentData(), kind='icon', id=number))))
        QTimer.singleShot(5000, self, lambda i=self.seq: self.finish_icon(i, None))

    def finish_icon(self, request, encoded):
        number = self.icon_requests.pop(request, None)
        if number is None:
            return
        if isinstance(encoded, str) and len(encoded)<500000:
            pix = QPixmap()
            try:
                if pix.loadFromData(base64.b64decode(encoded), 'PNG'):
                    self.icons[number] = QIcon(pix)
                    for i in range(self.table.rowCount()):
                        cell = self.table.item(i,0)
                        if cell.data(Qt.UserRole)==number:
                            cell.setIcon(self.icons[number])
            except ValueError:
                pass
        self.load_icon()

    def fallback(self, name):
        letters = ''.join(word[0] for word in name.split()[:2]).upper()
        if letters not in self.initials:
            pix = QPixmap(34,34)
            pix.fill(Qt.transparent)
            painter = QPainter(pix)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor('#304965'))
            painter.drawRoundedRect(0,0,34,34,8,8)
            painter.setPen(QColor('#bfdeff'))
            painter.drawText(pix.rect(), Qt.AlignCenter, letters)
            painter.end()
            self.initials[letters] = QIcon(pix)
        return self.initials[letters]

    def closed(self):
        self.timeout.stop()
        self.pending = ''
        self.connect_button.setText('Connect NosVibe')
        self.client.setEnabled(True)
        while self.client.count() > 1:
            self.client.removeItem(self.client.count()-1)
        self.reset()
        self.status.setText('Disconnected')

    def stop(self, reason):
        self.ws.abort()
        self.closed()
        self.status.setText(reason)

    def reset(self):
        self.snapshot = None
        self.icons.clear()
        self.icon_ids.clear()
        self.icon_queue.clear()
        self.icon_requests.clear()
        self.refresh.setEnabled(bool(self.client.currentData()))
        self.bag.setEnabled(bool(self.client.currentData()))
        self.clear()
        self.poll()

    def clear(self):
        self.previous = None
        self.table.setRowCount(0)
        self.title.setText('Inventory')
        self.summary.setText('Waiting for Movers. Choose the correct server in 24h Movers before reading inventory.')

    def open_or_close(self):
        if self.pending or self.ws.isValid():
            self.stop('')
            return
        self.pending = 'welcome'
        self.connect_button.setText('Disconnect')
        self.status.setText('Connecting…')
        self.timeout.start(8000)
        self.ws.open(QUrl('ws://127.0.0.1:47800'))

    def request(self, method, params):
        self.seq += 1
        self.active_id = self.seq
        self.pending = method
        self.timeout.start(125000 if method == 'tool.register' else 10000)
        self.ws.sendTextMessage(json.dumps(dict(id=self.seq, method=method, params=params)))

    def receive(self, message):
        try:
            data = json.loads(message)
            if self.pending == 'welcome' and data.get('type') == 'welcome':
                if data.get('api') != 2:
                    return self.stop('Requires Tool API v2')
                params = dict(id='nosbazarkompakt', name='NosBazarKompakt',
                              version='1.8.0', permissions=['game.read'])
                if self.token.exists():
                    params['token'] = win32crypt.CryptUnprotectData(
                        self.token.read_bytes(), None, None, None, 1)[1].decode()
                self.status.setText('Approve game.read in NosVibe')
                self.request('tool.register', params)
                return
            if data.get('id') in self.icon_requests:
                self.finish_icon(data['id'], (data.get('result') or {}).get('png'))
                return
            if not self.pending or data.get('id') != getattr(self,'active_id',-1):
                return
            method, self.pending = self.pending, ''
            self.timeout.stop()
            if 'error' in data:
                return self.stop('Request denied or failed')
            result = data['result']
            if method == 'tool.register':
                if 'game.read' not in result['permissions']:
                    return self.stop('Missing game.read')
                if result.get('token'):
                    self.token.write_bytes(win32crypt.CryptProtectData(
                        result['token'].encode(), 'NosBazarKompakt', None, None, None, 1))
                self.request('clients.list', {})
            elif method == 'clients.list':
                for client in result:
                    if client.get('status') == 'connected':
                        name = ((client.get('game') or {}).get('player') or {}).get('name')
                        self.client.addItem(name or 'Client '+str(self.client.count()), client['id'])
                self.status.setText('Select character' if self.client.count()>1 else 'No clients')
            elif method == 'inventory.get':
                if not isinstance(result, list):
                    raise ValueError()
                self.snapshot = (self.read_server, result)
                self.icon_ids = {str(item['vnum']): item['icon'] for bag in result
                    if bag['type'] in BAGS for item in bag['items'] if item.get('icon')}
                self.icon_queue = list(set(self.icon_ids.values()) - self.icons.keys())
                self.load_icon()
                self.client.setEnabled(True)
                self.refresh.setEnabled(True)
                self.status.setText(time.strftime('Read %H:%M:%S'))
                self.poll()
        except Exception:
            self.stop('Check Tool API or authorization')

    def read(self):
        if self.pending or not self.client.currentData() or not self.server:
            self.status.setText('Select Movers server first')
            return
        self.read_server = self.server
        self.snapshot = None
        self.clear()
        self.client.setEnabled(False)
        self.refresh.setEnabled(False)
        self.status.setText('Reading…')
        self.request('inventory.get', {'client': self.client.currentData()})

    server = ''

    def poll(self):
        if self.isVisible():
            self.page.runJavaScript('JSON.stringify(window.llMarketSnapshot?.()||null)', self.world, self.render)

    def render(self, raw):
        if not raw or not self.isVisible():
            self.server = ''
            self.clear()
            return
        from main import db
        try:
            self.server, prices = json.loads(raw) or ('', [])
            if not self.server:
                self.clear()
                return
            bags = None
            if self.client.currentData():
                if not self.snapshot or self.snapshot[0] != self.server:
                    self.clear()
                    self.summary.setText('Confirm the Movers server matches your character, then read inventory.')
                    return
                bags = self.snapshot[1]
            records = db.execute('SELECT item,qty,gold FROM purchases WHERE server=?',(self.server,)).fetchall()
            rows = compare(records, bags, self.bag.currentData(), prices,
                           round(self.fee.value()*100), int(time.time()*1000))
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
            self.clear()
            self.summary.setText('Cannot match inventory data')
            return
        hits = sum(hit for hit, _, _ in rows)
        self.title.setText(f'Inventory   ·   {self.server}    |    {hits} of {len(rows)} meet both targets')
        source = 'Purchased quantities' if bags is None else 'Snapshot'
        self.summary.setText(f'{self.server} · {source} · {hits}/{len(rows)} meet both thresholds · Estimates by base item, excluding upgrade differences')
        if self.only.isChecked():
            rows = [r for r in rows if r[0]]
        query = key(self.search.text())
        rows = [r for r in rows if query in key(r[1][0])]
        if not rows:
            self.summary.setText('No matches. Check your filters, journal entries and Movers scan on '+self.server+'.')
        if rows == self.previous:
            return
        self.previous = rows
        self.table.setRowCount(len(rows))
        for i, (hit, values, vid) in enumerate(rows):
            for j, value in enumerate(values):
                cell = QTableWidgetItem(('✓ ' if hit and not j else '') + value)
                if not j:
                    icon_id = self.icon_ids.get(vid)
                    cell.setData(Qt.UserRole,icon_id)
                    cell.setIcon(self.icons.get(icon_id) or self.fallback(value))
                elif j >= 2:
                    cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                if hit:
                    cell.setBackground(QColor('#14543e'))
                    cell.setForeground(QColor('#edfff5'))
                if j >= 5 and value.endswith('%'):
                    number = float(value[:-1])
                    cell.setForeground(QColor('#70f6c3' if number>0 else '#ff899c' if number<0 else '#a7bcd1'))
                self.table.setItem(i, j, cell)
