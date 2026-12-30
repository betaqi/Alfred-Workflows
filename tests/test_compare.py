import sys
from pathlib import Path
import json
import subprocess
import tempfile
import unittest

PANEL = Path(__file__).resolve().parents[1]/'src'/'simple-diff/Compare.alfredui'
sys.path.insert(0, str(PANEL))
import compare


class DifferenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def invoke(self, before, after):
        for index, entry in ((1,before), (0,after)):
            (self.folder/f'clip{index}.txt').write_text(entry+'\n')
        result = compare.run(self.folder)
        ids = result['update']['ids']
        return result['variables']['difftext'], ids['view']['text'], ids

    def test_reordered_objects(self):
        old = '{"中文":1,"value":[{"a":false,"b":42.25}]}'
        new = '{"value":[{"b":42.250,"a":false}],"中文":1}'
        value, html, ui = self.invoke(old, new)
        self.assertEqual(value, '')
        self.assertIn('相同', html)
        self.assertFalse(ui['copy']['enabled'])

    def test_structure_types_and_colours(self):
        old = '{"a":true,"b":[1,2],"keep":"ok","del":null}'
        new = '{"keep":"ok","b":[2,1],"a":1,"add":{"n":3,"id":"新"}}'
        text, html, ui = self.invoke(old, new)
        self.assertIn('$.a\n- true\n+ 1', text)
        self.assertIn('$.b[0]\n- 1\n+ 2', text)
        self.assertIn('$.b[1]\n- 2\n+ 1', text)
        self.assertIn('$.del\n- null', text)
        self.assertIn('$.add\n+ {\n+   "id": "新",', text)
        self.assertNotIn('keep', text)
        self.assertTrue(ui['copy']['enabled'])
        for kind in ['add','del','edit']:
            self.assertIn('class="'+kind+'"', html)
        self.assertIn('修改 3', ui['title']['text'])

    def test_lossless_and_unambiguous(self):
        text, _, _ = self.invoke('[{"a.b":123456789012345678901.10000000001}]',
                                 '[{"a.b":123456789012345678901.10000000002}]')
        self.assertIn('$[0]["a.b"]', text)
        self.assertIn('- 123456789012345678901.10000000001', text)
        self.assertIn('+ 123456789012345678901.10000000002', text)

    def test_plain_malformed_or_duplicate_keys(self):
        for old,new in [('line\nold','line\nnew'), ('[]','broken'), ('{"a":0,"a":1}','{"a":1}'),
                        ('{"x":NaN}','{"x":null}'), ('true','false')]:
            text, html, ui = self.invoke(old, new)
            self.assertIn('文本', ui['title']['text'])
            self.assertIn('-'+old.splitlines()[-1], text)
            self.assertIn('+'+new.splitlines()[-1], text)
            self.assertNotIn(str(self.folder), html)
        self.assertFalse(self.invoke('hello','hello')[2]['copy']['enabled'])

    def test_html_is_data(self):
        raw = '<script>alert(1)</script><img src="https://example.org">{var:folder}'
        for val in [raw, json.dumps({'a':raw})]:
            text, html, _ = self.invoke('{}', val)
            self.assertIn('<script>', text)
            self.assertIn('&lt;script&gt;', html)
            self.assertNotIn('<img', html)
            self.assertNotIn('{var:folder}', html)
            self.assertIn("default-src 'none'", html)

    def test_missing_input(self):
        ids = compare.run(self.folder)['update']['ids']
        self.assertFalse(ids['copy']['enabled'])

    def test_large_output(self):
        big = '长'*160000 + 'END_OF_DATA'
        self.invoke('{}', json.dumps({'big':big},ensure_ascii=False))
        response = json.loads(subprocess.check_output([str(PANEL/'compare.py'),
                                                      str(self.folder)]))
        self.assertIn('END_OF_DATA', response['variables']['difftext'])
        self.assertIn('END_OF_DATA', response['update']['ids']['view']['text'])
