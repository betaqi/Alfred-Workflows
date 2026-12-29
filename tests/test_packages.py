from io import BytesIO
import json
import plistlib
import unittest
from zipfile import ZipFile

from build import build, PACKAGES


class PackageTests(unittest.TestCase):
    def test_public_workflows(self):
        for slug in PACKAGES:
            with self.subTest(slug=slug), ZipFile(BytesIO(build(slug))) as archive:
                self.assertIsNone(archive.testzip())
                self.assertFalse(any(name.endswith('prefs.plist') for name in archive.namelist()))
                info = plistlib.loads(archive.read('info.plist'))
                ids = {obj['uid'] for obj in info['objects']}
                self.assertEqual(set(info['uidata']), ids)
                for source, edges in info['connections'].items():
                    self.assertIn(source, ids)
                    for edge in edges:
                        self.assertIn(edge['destinationuid'], ids)
                for obj in info['objects']:
                    if obj['type'].endswith('.hotkey'):
                        self.assertFalse(obj['config'].get('hotmod'))
                    if obj['type'].endswith('.alfredui'):
                        panel = obj['config']['path']
                        ui = json.loads(archive.read(panel + '/ui.json'))
                        self.assertFalse(any(ui['variables'].values()))
                        self.assertTrue(archive.getinfo(panel + '/run').external_attr >> 16 & 0o111)
                defaults = {c['variable']: c['config']['default'] for c in info['userconfigurationconfig']}
                if slug == 'frontend-toolkit':
                    self.assertEqual(defaults, {'project_roots': '~/Desktop\n~/Projects'})
                    self.assertTrue(archive.getinfo('projects.py').external_attr >> 16 & 0o111)
                else:
                    for key in ('modelEndpoint', 'modelName', 'modelKey'):
                        self.assertEqual(defaults[key], '')
                        self.assertEqual(ui['variablesconfig'][key], {'src': 'variable', 'scriptenv': True})
