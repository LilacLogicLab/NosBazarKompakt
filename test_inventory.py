import json
import sqlite3
import sys
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import patch

from PySide6.QtCore import QUrl
from PySide6.QtNetwork import QHostAddress
from PySide6.QtWebSockets import QWebSocketServer
from PySide6.QtWidgets import QApplication, QDoubleSpinBox
from inventory import compare, InventoryPanel

now = int(time.time()*1000)
bags = [dict(type=kind, items=[dict(name='Blume', vnum=42, quantity=2, icon=17)])
        for kind in ('equipment', 'main', 'etc', 'costumes')]
records = [('Flower', 1, 97), ('Blume', 3, 101)]


def check(old=100, last=107, fee=0, age=0):
    return compare(records, bags, 'main', [['42', 'Flower', old, last, now-age]], fee, now)[0][0]


def test_thresholds():
    assert check()
    assert not check(101, 107)
    assert not check(90, 106)
    assert not check(fee=1)
    assert not check(age=10800001)
    assert len(compare([], bags, None, [], 0, now)) == 3
    assert not compare([], bags, 'etc', [['42','Flower',100,120,now]],0,now)[0][0]


def test_local():
    app = QApplication.instance() or QApplication([])
    server = QWebSocketServer('mock', QWebSocketServer.NonSecureMode)
    assert server.listen(QHostAddress.LocalHost, 0)
    peers, requests = [], []

    def accept():
        peer = server.nextPendingConnection()
        peers.append(peer)

        def reply(raw):
            req = json.loads(raw)
            requests.append(req)
            result = {'tool.register': dict(permissions=['game.read'], token='demo'),
                      'clients.list': [dict(id='abc', status='connected')],
                      'images.get': dict(png='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII='),
                      'inventory.get': bags}[req['method']]
            peer.sendTextMessage(json.dumps(dict(id=req['id'], result=result)))
        peer.textMessageReceived.connect(reply)
        peer.sendTextMessage('{"type":"welcome","api":2}')

    def wait_for(condition):
        deadline = time.monotonic()+5
        while not condition():
            app.processEvents()
            assert time.monotonic() < deadline, panel.status.text()

    server.newConnection.connect(accept)
    db = sqlite3.connect(':memory:')
    db.execute('create table purchases(server,item,qty,gold)')
    db.execute("insert into purchases values('A','Flower',3,100)")
    db.execute("insert into purchases values('B','Flower',3,900)")
    market = ['A', [['42','Flower',100,107,now]]]
    page = SimpleNamespace(runJavaScript=lambda code, world, cb: cb(json.dumps(market)))
    with tempfile.TemporaryDirectory() as folder, patch.dict(sys.modules, main=SimpleNamespace(db=db,folder=folder)):
        panel = InventoryPanel(page, 1, QDoubleSpinBox())
        panel.show()
        panel.poll()
        with patch('inventory.QUrl', lambda _: QUrl(server.serverUrl())):
            panel.connect_button.click()
            wait_for(lambda: panel.client.count()==2)
            assert requests[0]['params']['permissions']==['game.read']
            panel.client.setCurrentIndex(1)
            panel.refresh.click()
            wait_for(lambda: panel.table.rowCount()==3)
            assert requests[2]['params']=={'client':'abc'}
            wait_for(lambda: 17 in panel.icons)
            assert requests[-1]['params']==dict(client='abc', kind='icon', id=17)
            assert panel.table.item(0,0).icon().cacheKey()==panel.icons[17].cacheKey()
            panel.search.setText('missing')
            assert panel.table.rowCount()==0
            panel.search.setText('BLUM')
            assert panel.table.rowCount()==3
            panel.bag.setCurrentIndex(2)
            panel.only.click()
            assert panel.table.rowCount()==1
            panel.fee.setValue(1)
            assert panel.table.rowCount()==0
            panel.only.click()
            market[0]='B'
            panel.poll()
            assert panel.table.rowCount()==0
            panel.connect_button.click()
            assert panel.snapshot is None
            panel.connect_button.click()
            wait_for(lambda: panel.client.count()==2)
            assert requests[-2]['params']['token']=='demo'
            panel.poll()
            panel.close()


if __name__ == '__main__':
    test_thresholds()
    test_local()
    print('Inventory tests passed')
