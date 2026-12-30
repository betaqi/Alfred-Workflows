import sys
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

PANEL = Path(__file__).resolve().parents[1]/'src'/'frontend-toolkit/Developer.alfredui'
sys.path.insert(0, str(PANEL))
from devlib import transform


class DevTests(unittest.TestCase):
    def run_panel(self, *args):
        return json.loads(subprocess.check_output([str(PANEL/'run'), *args]))

    def test_auto(self):
        for raw, op in [
            ('  {"url":"%20","time":1735689600000}', 'json'),
            ('[1,\n  2]', 'json'), ('1735689600', 'time'), ('1735689600000', 'time'),
            ('2024-01-01T00:00:00Z', 'time'), ('#1677ff', 'color'),
            ('rgba(1,2,3,0.5)', 'color'), ('%E4%B8%AD', 'url_decode'),
        ]:
            with self.subTest(raw=raw):
                response = self.run_panel('auto', raw)
                self.assertEqual(response['variables']['output'], transform(op, raw))
                self.assertTrue(response['update']['ids']['copy']['enabled'])
                self.assertNotIn('finish', response)

    def test_auto_copy(self):
        for raw in ['', 'hello', '5Lit5paH', '{"url":"%20",}', '%FF', '%00']:
            with self.subTest(raw=raw):
                response = self.run_panel('auto', raw, 'copy', '旧结果')
                self.assertFalse(response['update']['ids']['copy']['enabled'])
                self.assertEqual(response['variables']['output'], '')
                self.assertNotIn('finish', response)
        for op, raw, expected in [('auto', '#1677ff', 'rgb(22, 119, 255)'),
                                  ('url_encode', '#1677ff', '%231677ff'),
                                  ('b64_decode', '5Lit5paH', '中文')]:
            response = self.run_panel(op, raw, 'copy', '旧结果')
            self.assertEqual(response['variables']['output'], expected)
            self.assertEqual(response['finish'], {'args':'{var:output}'})
        now = self.run_panel('time', '')['variables']
        stamp = now['clock']
        self.assertEqual(stamp, now['output'])
        self.assertEqual(self.run_panel('time', '', 'copy', stamp)['variables']['output'], stamp)

    def test_url(self):
        raw = "中 文+%/?#:=&!~*'()-._"
        encoded = "%E4%B8%AD%20%E6%96%87%2B%25%2F%3F%23%3A%3D%26!~*'()-._"
        self.assertEqual(transform('url_encode', raw), encoded)
        self.assertEqual(transform('url_decode', encoded), raw)
        self.assertEqual(transform('url_decode', 'x+y%20z'), 'x+y z')

    def test_base64(self):
        self.assertEqual(transform('b64_encode', '中文'), '5Lit5paH')
        self.assertEqual(transform('b64_decode', '5Lit\n5paH'), '中文')
        text = "  文本🙂\n"
        self.assertEqual(transform('b64_decode', transform('b64_encode', text)), text)

    def test_time(self):
        for value in ('1700000000', '1700000000123'):
            local = transform('time', value)
            self.assertTrue(local.endswith('.123') if len(value) == 13 else '.' not in local)
            self.assertIn('：' + value, transform('time', local))
        with patch('devlib.time.time_ns', return_value=1700000000123456000):
            self.assertEqual(transform('time', ''), '秒：1700000000\n毫秒：1700000000123')
        self.assertEqual(transform('time', '2024-01-01T00:00:00Z'), '秒：1704067200\n毫秒：1704067200000')

    def test_color(self):
        self.assertEqual(transform('color', '#0aF'), 'rgb(0, 170, 255)')
        self.assertEqual(transform('color', 'rgba(255, 0, 1, .5)'), '#FF000180')
        self.assertEqual(transform('color', 'rgb(0,0,255)'), '#0000FF')
        for alpha in range(256):
            hx = '#DEAF35%02X' % alpha
            self.assertEqual(transform('color', transform('color', hx)), hx)

    def test_json(self):
        raw = r'{"文": [{"a": "x\": { ]  [", "b": {}, "c": [ ]},null, true]}'
        self.assertEqual(transform('json', raw), json.dumps(json.loads(raw), indent=2, ensure_ascii=False))
        numbers = ["123456789012345678901", "1.234567890123456789e+20", "1e500", "-0.00"]
        for number in numbers:
            self.assertEqual(transform('json', '{"n":'+number+'}'), '{\n  "n": '+number+'\n}')
        self.assertEqual(transform('json', '"NaN"'), '"NaN"')
        for text in ['[\n  bad]', '[\n  NaN]', '[\n  Infinity]']:
            with self.assertRaisesRegex(ValueError, '2.*行.*3.*列'):
                transform('json', text)

    def test_invalid(self):
        for op, cases in {
            'url_decode': ['%', '%xx', '%e4', '%ff'],
            'b64_decode': ['%%%', 'xy', '/w==', '中文'],
            'time': ['123', '2024-02-30', '170000000001'],
            'color': ['#FF', '#ZZZ', 'rgba(0, 0, 0)', 'rgba(1,2,3,1.1)', 'rgb(256,1,0)', 'rgb(1,2,3,0)'],
            'json': ['', '{x}', '[1,]'],
            'other': ['x']
        }.items():
            for text in cases:
                with self.subTest(op=op, text=text), self.assertRaisesRegex(ValueError, '[一-鿿]'):
                    transform(op, text)


if __name__ == '__main__':
    unittest.main()
