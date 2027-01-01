import json
import time
from pathlib import Path

import win32crypt
from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QColor
from PySide6.QtNetwork import QNetworkProxy
from PySide6.QtWebSockets import QWebSocket
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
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
    for (bag, _), (name, qty, quote) in stock.items():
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
        result.append((hit, (name, bag, str(qty), avg, price, move, gain)))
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
        self.toggle = QCheckBox('Inventory comparison')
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
        for w in [self.toggle] + self.controls:
            bar.addWidget(w)
        bar.addStretch()
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(['Item', 'Source', 'Qty', 'Avg. cost', 'Market', '24h', 'Net est.'])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setMaximumHeight(175)
        self.table.verticalHeader().hide()
        layout.addWidget(self.table)
        self.summary = QLabel()
        layout.addWidget(self.summary)
        self.toggle.toggled.connect(self.expand)
        self.connect_button.clicked.connect(self.open_or_close)
        self.refresh.clicked.connect(self.read)
        self.client.currentIndexChanged.connect(self.reset)
        self.bag.currentIndexChanged.connect(self.poll)
        self.only.toggled.connect(self.poll)
        fee.valueChanged.connect(self.poll)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(2500)
        self.expand(False)

    def expand(self, on):
        for w in self.controls + [self.table, self.summary]:
            w.setVisible(on)
        if not on:
            self.stop('')
        self.poll()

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
        self.refresh.setEnabled(bool(self.client.currentData()))
        self.bag.setEnabled(bool(self.client.currentData()))
        self.clear()
        self.poll()

    def clear(self):
        self.previous = None
        self.table.setRowCount(0)
        self.summary.clear()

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
            if not self.pending or data.get('id') != self.seq:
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
        if self.isVisible() and self.toggle.isChecked():
            self.page.runJavaScript('JSON.stringify(window.llMarketSnapshot?.()||null)', self.world, self.render)

    def render(self, raw):
        if not raw or not self.isVisible() or not self.toggle.isChecked():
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
        hits = sum(hit for hit, _ in rows)
        source = 'Purchased quantities' if bags is None else 'Snapshot'
        self.summary.setText(f'{self.server} · {source} · {hits}/{len(rows)} meet both thresholds · Estimates by base item, excluding upgrade differences')
        if self.only.isChecked():
            rows = [r for r in rows if r[0]]
        if rows == self.previous:
            return
        self.previous = rows
        self.table.setRowCount(len(rows))
        for i, (hit, values) in enumerate(rows):
            for j, value in enumerate(values):
                cell = QTableWidgetItem(('✓ ' if hit and not j else '') + value)
                if hit:
                    cell.setBackground(QColor('#14543e'))
                    cell.setForeground(QColor('#edfff5'))
                self.table.setItem(i, j, cell)
