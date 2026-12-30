import sys
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

PANEL = Path(__file__).resolve().parents[1]/'src'/'port-checker/Ports.alfredui'
sys.path.insert(0, str(PANEL))
import network


def interface(name, ip, status='active'):
    return f"""{name}: flags=8863<UP,BROADCAST,RUNNING,SIMPLEX,MULTICAST> mtu 1500
    inet {ip} netmask 0xffffff00 broadcast 192.168.1.255
    status: {status}
"""


class NetworkTests(unittest.TestCase):
    def test_local(self):
        for addr, host in [('*','127.0.0.1'),('0.0.0.0','127.0.0.1'),('[::1]','[::1]'),
                           ('::','[::1]'),('10.10.0.2','10.10.0.2')]:
            self.assertEqual(network.local_url(dict(address=addr,port=5173)),f'http://{host}:5173')
        self.assertEqual(network.local_url(dict(address='*',port=80,family='IPv6')),'http://[::1]:80')

    @patch('network.subprocess.check_output')
    def test_reject_loopback_and_ipv6(self, call):
        for addr in ('127.0.0.1','127.0.0.2','[::1]','[::ffff:127.0.0.1]'):
            with self.assertRaisesRegex(ValueError,'仅本机'):
                network.lan_url(dict(address=addr,port=5173))
        for addr in ('*','::','[2001:db8::10]'):
            with self.assertRaisesRegex(ValueError,'IPv4'):
                network.lan_url(dict(address=addr,port=80,family='IPv6'))
        call.assert_not_called()

    @patch('network.subprocess.check_output')
    def test_real_lan_only(self, call):
        call.return_value = (interface('utun1','10.0.0.4')+interface('bridge100','192.168.64.1')+
                             interface('en1','172.16.2.20','inactive')+interface('en2','203.0.113.2')+
                             interface('en3','169.254.2.4')+interface('en0','192.168.1.8'))
        for addr in ('*','0.0.0.0','192.168.1.8'):
            self.assertEqual(network.lan_url(dict(address=addr,port=5173)),'http://192.168.1.8:5173')
        for addr in ('10.0.0.4','192.168.1.3','172.16.2.20','203.0.113.2'):
            with self.assertRaises(ValueError):
                network.lan_url(dict(address=addr,port=5173))
        call.return_value = ''
        with self.assertRaises(ValueError):
            network.lan_url(dict(address='*',port=5173))

    @patch('network.subprocess.check_output')
    def test_multiple_interfaces(self, call):
        interfaces = interface('en0','172.23.7.1')+interface('en1','10.0.0.5')
        call.side_effect = [interfaces,'    interface: en1\n',interfaces,'    interface: utun2\n',interfaces]
        self.assertEqual(network.lan_url(dict(address='*',port=80)),'http://10.0.0.5:80')
        with self.assertRaisesRegex(ValueError,'多个'):
            network.lan_url(dict(address='*',port=80))
        self.assertEqual(network.lan_url(dict(address='172.23.7.1',port=80)),'http://172.23.7.1:80')

    @unittest.skipUnless(sys.platform == 'darwin', 'Requires macOS Core Image')
    def test_qr_round_trip(self):
        decoder = """
ObjC.import('CoreImage')
function run(args) {
    const img = $.CIImage.imageWithContentsOfURL($.NSURL.fileURLWithPath(args[0]))
    const detector = $.CIDetector.detectorOfTypeContextOptions($.CIDetectorTypeQRCode, $.CIContext.contextWithOptions({}), {})
    return ObjC.unwrap(detector.featuresInImage(img).objectAtIndex(0).messageString)
}
"""
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,{'alfred_workflow_cache':tmp}):
            for url in ('http://192.168.1.8:5173','http://172.30.211.200:65535'):
                target = Path(network.qr_png(url))
                self.assertIn(Path(tmp),target.parents)
                self.assertTrue(target.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))
                decoded = subprocess.check_output(['/usr/bin/osascript','-l','JavaScript','-e',decoder,str(target)], text=True)
                self.assertEqual(decoded.strip(),url)


if __name__ == '__main__':
    unittest.main()
