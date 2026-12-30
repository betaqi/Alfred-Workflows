import sys
from pathlib import Path
import os
import unittest
from unittest.mock import patch

PANEL = Path(__file__).resolve().parents[1]/'src'/'port-checker/Ports.alfredui'
sys.path.insert(0, str(PANEL))
import listeners


class ListenerTests(unittest.TestCase):
    def test_wildcard_family(self):
        raw = (b'p123\0cnode\0u501\0\nf1\0tIPv6\0n*:3000\0\n'
               b'f2\0tIPv4\0n*:3000\0\nf3\0tIPv6\0n*:3001\0\n')
        with patch('listeners._lsof', return_value=raw), patch('listeners._cwd', return_value=''), \
             patch('listeners.start_token', return_value=''):
            self.assertEqual([(r['port'],r['family']) for r in listeners.scan()],[(3000,'IPv4'),(3001,'IPv6')])

    def test_merge_per_process_and_port(self):
        raw = (b'p123\0cnode\0u501\0\np456\0cpython3\0u502\0\n'
               b'f3\0n[::1]:3000\0\nf4\0n127.0.0.1:3000\0\nf5\0n*:8080\0\n'
               b'p789\0cnode\0u501\0\nf1\0n[::1]:3000\0\n')
        with patch('listeners._lsof', return_value=raw), \
             patch('listeners._cwd', side_effect=lambda pid: '/tmp/我的 项目' if pid==456 else ''), \
             patch('listeners.start_token', side_effect=lambda pid: '10.000001' if pid==456 else ''):
            rows = listeners.scan()
        self.assertEqual([(r['port'],r['pid']) for r in rows], [(3000,456), (3000,789), (8080,456)])
        self.assertEqual(rows[0], dict(port=3000, pid=456, name='python3', uid=502,
                                      address='127.0.0.1', cwd='/tmp/我的 项目',
                                      project='我的 项目', start='10.000001'))
        self.assertEqual(rows[1]['start'], '')
        self.assertEqual(rows[1]['project'], '')
        self.assertEqual(rows[1]['address'], '[::1]')
        self.assertEqual(rows[2]['address'], '*')

    def test_empty(self):
        with patch('listeners._lsof', return_value=b''):
            self.assertEqual(listeners.scan(), [])
