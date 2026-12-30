from io import BytesIO
import json
import plistlib
import unittest
from zipfile import ZipFile

from build import build, PACKAGES


def nodes(value):
    if isinstance(value, dict):
        yield value
        value = value.values()
    elif not isinstance(value, list):
        return
    for item in value:
        yield from nodes(item)


class PackageTests(unittest.TestCase):
    def test_public_workflows(self):
        for slug in PACKAGES:
            with self.subTest(slug=slug), ZipFile(BytesIO(build(slug))) as archive:
                self.assertIsNone(archive.testzip())
                self.assertFalse(any(name.endswith(('prefs.plist', 'recent-projects.json', '.pyc'))
                                     for name in archive.namelist()))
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
                        self.assertFalse(any(ui.get('variables', {}).values()))
                        scripts = {n['src'] for n in nodes(ui) if n.get('type') == 'script'}
                        self.assertTrue(scripts)
                        for script in scripts:
                            self.assertTrue(archive.getinfo(panel + '/' + script).external_attr >> 16 & 0o111)
                defaults = {c['variable']: c['config']['default'] for c in info['userconfigurationconfig']}
                if slug == 'frontend-toolkit':
                    self.assertEqual(defaults, {'project_roots': '~/Desktop\n~/Projects'})
                    self.assertTrue(archive.getinfo('projects.py').external_attr >> 16 & 0o111)
                elif slug == 'simple-diff':
                    self.assertEqual(defaults, {'diff_keyword': 'diff'})
                    self.assertIn(b'Running with Crayons Ltd', archive.read('LICENSE'))
                elif slug == 'port-checker':
                    self.assertIn('Stephen Millard', info['readme'])
                    self.assertIn('Legal Stuff', info['readme'])
                    self.assertIn('Ports.alfredui/qr.js', archive.namelist())
                else:
                    self.assertNotIn('modelKey', defaults)
                    self.assertNotIn('modelKey', ui['variablesconfig'])
                    self.assertIn(info['bundleid'], info['readme'])
                    for key in ('modelEndpoint', 'modelName'):
                        self.assertEqual(defaults[key], '')
                        self.assertEqual(ui['variablesconfig'][key], {'src': 'variable', 'scriptenv': True})

    def test_shared_modules(self):
        with ZipFile(BytesIO(build('frontend-toolkit'))) as kit, ZipFile(BytesIO(build('port-checker'))) as ports:
            for name in ('listeners.py', 'network.py'):
                self.assertEqual(kit.read('Projects.alfredui/' + name), ports.read('Ports.alfredui/' + name))

    def test_panel_shortcuts(self):
        for slug, panel, shortcuts in [
            ('frontend-toolkit', 'Projects', '↑ ↓ ⌘F ⌘R ↩ ⌘↩ ⌥↩ ⌘B'),
            ('frontend-toolkit', 'Developer', '⌘↩ ⇧⌘C'),
            ('port-checker', 'Ports', '↑ ↓ ⌘R ⌘C ⌘L'),
            ('simple-diff', 'Compare', '↩'),
        ]:
            with self.subTest(panel=panel), ZipFile(BytesIO(build(slug))) as archive:
                ui = json.loads(archive.read(panel + '.alfredui/ui.json'))
                self.assertCountEqual([n['shortcut'] for n in nodes(ui) if 'shortcut' in n], shortcuts.split())
                # Return in these two panels belongs to the input field, not a second global binding.
                if panel in ('Ports', 'Developer'):
                    controls = {n['id']: n for n in nodes(ui) if 'id' in n}
                    field = controls['search' if panel == 'Ports' else 'source']
                    action, = [e['action'] for e in field['events'] if e['triggers'] == 'actioned']
                    if panel == 'Ports':
                        self.assertEqual(action, controls['web']['events'][0]['action'])
                    else:
                        self.assertIn('copy', action['args'])
